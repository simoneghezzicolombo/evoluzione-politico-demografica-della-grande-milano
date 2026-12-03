import numpy as np
import pandas as pd

from dati import OUT, DATES, read, save
from confronta import AREA_NAMES, AREAS, design, split_by_province, split_blocks, predict

SIZES = ["micro_1991","grandi_1991","artigiani_1991"]
THRESHOLDS = {
    "0":(0,0), "1":(1,1), "2":(2,2), "3–5":(3,5), "6–9":(6,9), "10–19":(10,19),
    "20–49":(20,49), "50–99":(50,99), "100–199":(100,199), "200–499":(200,499),
    "500–999":(500,999), "1000+":(1000,np.inf),
}


def join():
    d=read(OUT/"base-comunale.csv").set_index("istat2026").replace([np.inf,-np.inf],np.nan)
    src=read(OUT/"asc-indicatori-industria.csv")
    samples=read(OUT/"asc-verifica-cis1991.csv").set_index("istat2026")
    d["cis_esatto_1991"]=d.index.map(samples.scarto_addetti.eq(0)&samples.scarto_ul.eq(0))
    for year in (1971,1981,1991):
        block=src[(src.anno.eq(year)) & src.base.eq("UL")].set_index("istat2026")
        for key in ("micro","grandi","artigiani"):
            if year==1971 and key=="artigiani":
                continue
            d[f"{key}_{year}"]=d.index.map(block[f"quota_manif_{key}"])
        d[f"manif_addetti_{year}"]=d.index.map(block.addetti_manif)
    d["micro_81_91"]=d.micro_1991-d.micro_1981
    d["grandi_81_91"]=d.grandi_1991-d.grandi_1981
    d["cultura_x_micro"]=(d.si_aborto_1981_mpv-d.si_aborto_1981_mpv.mean())*(d.micro_1991-d.micro_1991.mean())
    save(d[[c for c in d if c.startswith(("micro_","grandi_","artigiani_","manif_addetti","cis_esatto","cultura_x"))]],
         "base-classi-dimensionali")
    return d


def fit(d):
    rows=[]
    for yr in DATES:
        base=design(yr)["pre-riforma"]
        exposure=base+[f"{s}_{yr}" for s in ("comunali_precedenti","orientamento_noto","sinistra_verificabile",
                                            "lega_senza_sinistra","ppi_e_sinistra","coorti_osservate","coorti_pre1993")]
        blocks={"pre-riforma":base,"più classi dimensionali":base+SIZES,
                "più evoluzione 1981–1991":base+SIZES+["micro_81_91","grandi_81_91"],
                "più interazione cultura × micro":base+SIZES+["cultura_x_micro"],
                "classi dimensionali e coalizioni anteriori":exposure+SIZES}
        outcomes=[f"{target}_{yr}" for target in ("popolari","lega","fi","destra","sinistre","affluenza","saldo","saldo_senza_lega")]
        common=d.dropna(subset=list(set(outcomes).union(*(set(cols) for cols in blocks.values()))))
        for key,source in (("tutti",common),("verifica esatta CIS91",common[common.cis_esatto_1991.eq(True)])):
            y=source[outcomes].to_numpy()
            for validation,splits in (("provincia",list(split_by_province(source))),
                                      ("blocchi A",list(split_blocks(source,180,0))),
                                      ("blocchi B",list(split_blocks(source,180,90)))):
                for name,cols in blocks.items():
                    raw=predict(source,cols,outcomes,splits,8,np.ones(len(source)))
                    valid=np.isfinite(raw).all(axis=1)
                    assert valid.all()
                    result=np.sqrt(np.mean((y[valid]-raw[valid])**2,axis=0))
                    rows.extend((yr,key,validation,name,target.split("_")[0] if "saldo_senza" not in target else "saldo_senza_lega",len(source),e)
                                for target,e in zip(outcomes,result))
    pd.DataFrame(rows,columns=["anno","universo","validazione","blocco","esito","n","rmse"]).to_csv(
        OUT/"validazione-classi-dimensionali.csv",index=False)


def profile(d):
    considered=["Merate","Olgiate Molgora","Vimercate","Seregno","Biassono","Albiate","Gerenzano","Castellanza","Erba"]
    rows=[]
    for group in dict.fromkeys(AREA_NAMES+considered):
        members=AREAS[group] if group in AREAS else [group]
        sample=d[d.comune.isin(members)]
        for year in (1971,1981,1991):
            vals=[sample[f"{k}_{year}"] for k in ("micro","grandi")]
            rows.append((group,year,vals[0].count(),*[v.mean() for v in vals],sample[f"manif_addetti_{year}"].sum(min_count=1)))
    pd.DataFrame(rows,columns=["area_o_comune","anno","n","quota_micro_media","quota_grandi_media","addetti_manifattura"]).to_csv(
        OUT/"profili-classi-dimensionali.csv",index=False)
    x=read(OUT/"asc-classi-dimensionali.csv")
    x["minimo"]=x.classe.map({k:v[0] for k,v in THRESHOLDS.items()})
    x["massimo"]=x.classe.map({k:v[1] for k,v in THRESHOLDS.items()})
    x["ammissibile"]=x.addetti.ge(x.unita*x.minimo)&(x.addetti.le(x.unita*x.massimo)|x.massimo.eq(np.inf))
    audit=x.groupby(["anno","base","classe"]).ammissibile.agg(["size","sum"]).reset_index()
    audit.to_csv(OUT/"verifica-classi-dimensionali.csv",index=False)


if __name__=="__main__":
    d=join()
    profile(d)
    fit(d)
