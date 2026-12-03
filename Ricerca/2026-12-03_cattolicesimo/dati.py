from pathlib import Path
import json
import os
import re
import unicodedata

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent.parent
OUT=ROOT/"risultati"
OUT.mkdir(exist_ok=True)
PREVIOUS=ROOT.parent/"2026-12-03_meccanismi"/"risultati"
ATLAS=REPO/"Basi di lavoro"/"Mosaico10PV"
AREAS=json.loads((REPO/"Basi di lavoro/Amministratori locali/perimetri.json").read_text(encoding="utf-8-sig"))
SHAPE=Path(os.environ.get("MOSAICO_CONFINI_2026", ROOT/"fonti-locali/Limiti01012026_g.zip"))
MEMBER="Limiti01012026_g/Com01012026_g/Com01012026_g_WGS84.shp"
YEARS=[1994,1996,2001]
FAMILIES={
    "popolari":{"P POPOLARE ITALIANO","POP SVP PRI UD PRODI","LA MARGHERITA"},
    "ccd_cdu":{"CENTRO CRIST DEM","CCD CDU","CCD","CDU"},
    "democrazia_europea":{"DEMOCRAZIA EUROPEA"},
    "patto_segni":{"PATTO SEGNI"},
    "lega":{"LEGA NORD"},
    "forza_italia":{"FORZA ITALIA"},
    "pds_ds":{"PDS","DEMOCRATICI SINISTRA"},
    "prc_pdci":{"RIFONDAZIONE COMUNISTA","COMUNISTI ITALIANI"},
    "destra_post_msi":{"ALLEANZA NAZIONALE","FIAMMA TRICOLORE","MOV SOC TRICOLORE"},
}
MAPPING={alias: family for family, aliases in FAMILIES.items() for alias in aliases}
ALL_FAMILIES=[*FAMILIES,"altre_sinistra","altre_destra","altre_neutrali"]
CULTURE=["si_divorzio_1974","si_aborto_1981_mpv"]
HIST=["dc_1992","dc_media_1972_1987","dc_erosione_87_92","pci_1987","pds_prc_1992","psi_1992",
      "lega_storica_1987","lega_storica_1992","laici_1987","msi_1992","affluenza_1992","volatilita_83_87"]
SOCIAL=["log_pop_1991","densita_1991","laurea","diploma","anziani","proprieta","autonomi",
        "impiegati","dirigenti","amministrazione_residenti"]
PROD=["manif_residenti","manif_sul_lavoro","log_addetti_ul","log_addetti_ul_manif","manif_concentrazione",
      "occupazione_locale","micro_1991","grandi_1991","artigiani_1991"]
MAIN=HIST+SOCIAL+PROD


def norm(s):
    v=unicodedata.normalize("NFKD",str(s).upper())
    return re.sub(r"[^A-Z0-9]+"," ","".join(x for x in v if not unicodedata.combining(x))).strip()


def read(path, code="istat2026", **kwargs):
    return pd.read_csv(path,dtype={code:str},**kwargs)


def save(d,name,index=False):
    d.to_csv(OUT/f"{name}.csv",index=index)


def geography(codes):
    path=f"zip://{SHAPE.as_posix()}!{MEMBER}"
    geo=gpd.read_file(path,columns=["PRO_COM_T"]).rename(columns={"PRO_COM_T":"istat2026"}).set_index("istat2026")
    geo=geo.loc[codes].to_crs(32632)
    center=geo.geometry.representative_point()
    xy=pd.DataFrame({"est_km":center.x/1000,"nord_km":center.y/1000},index=geo.index)
    relations=geo.sindex.query(geo.geometry,predicate="touches")
    pairs=list(zip(relations[0],relations[1]))
    keep=[(i,j) for i,j in pairs if i<j and geo.geometry.iloc[i].boundary.intersection(
          geo.geometry.iloc[j].boundary).length>100]
    neighbors=pd.DataFrame([(codes[i],codes[j]) for i,j in keep],columns=["comune_a","comune_b"])
    save(neighbors,"contiguita-100m")
    return xy,neighbors


def vote_shares():
    lines=read(ATLAS/"voti-di-lista-1946-2024.csv","Codice Istat",sep=";").rename(columns={"Codice Istat":"istat2026"})
    lines=lines[lines.elezione.isin(f"camera_{y}" for y in YEARS)].copy()
    taxonomy=read(ATLAS/"classificazione-saldo-storico.csv",sep=";")
    taxonomy.columns=["elezione","lista","segno"]
    lines=lines.merge(taxonomy,on=["elezione","lista"],how="left",validate="m:1")
    assert lines.segno.notna().all()
    lines["anno"]=lines.elezione.str[-4:].astype(int)
    lines["famiglia"]=lines.lista.map(norm).map(MAPPING)
    df=lines.famiglia.isna()
    lines.loc[df,"famiglia"]=lines.loc[df,"segno"].map({1:"altre_sinistra",0:"altre_neutrali",-1:"altre_destra"})
    save(lines[["anno","lista","famiglia","segno"]].drop_duplicates().sort_values(["anno","famiglia","lista"]),
         "classificazione-liste")
    totals=lines.groupby(["istat2026","anno"]).voti.sum()
    grouped=lines.assign(punti=lambda x:x.voti*x.segno).groupby(["istat2026","anno","famiglia"])[["voti","punti"]].sum()
    shares=grouped.div(totals.reindex(grouped.index.droplevel("famiglia")).to_numpy(),axis=0).mul(100)
    wide=pd.concat([shares.voti.unstack(fill_value=0).add_prefix("quota_"),
                    shares.punti.unstack(fill_value=0).add_prefix("saldo_")],axis=1)
    wide["saldo_totale"]=wide.filter(regex="^saldo_").sum(axis=1)
    wide["validi"]=totals
    assert np.allclose(wide.filter(regex="^quota_").sum(axis=1),100)
    official=read(ATLAS/"voto-comunale-1946-2024.csv","Codice Istat",sep=";").rename(columns={"Codice Istat":"istat2026"})
    official=official[official.elezione.isin(f"camera_{y}" for y in YEARS)].copy()
    official["anno"]=official.elezione.str[-4:].astype(int)
    check=official.set_index(["istat2026","anno"]).join(wide[["validi","saldo_totale"]],rsuffix="_ricostruiti")
    assert check.validi.eq(check.validi_ricostruiti).all()
    assert np.allclose(check.saldo_totale,(check.sinistre-check.destre).div(check.validi)*100)
    save(wide,"quote-e-contributi",True)
    return wide,lines


def panel():
    d=read(PREVIOUS/"base-comunale.csv").set_index("istat2026")
    prod=read(PREVIOUS/"base-classi-dimensionali.csv").set_index("istat2026")
    xy,edges=geography(d.index.to_list())
    v,lines=vote_shares()
    d=d.join([xy,prod[["micro_1991","grandi_1991","artigiani_1991","cis_esatto_1991"]]])
    w=v.unstack("anno")
    w.columns=[f"{col}_{year}" for col,year in w.columns]
    d=d.join(w)
    for yr in YEARS:
        t=v.xs(yr,level="anno")
        ref=(t.saldo_totale*t.validi).sum()/t.validi.sum()
        d[f"relativo_{yr}"]=d[f"saldo_totale_{yr}"]-ref
    d["etico_media_pp"]=d[CULTURE].mean(axis=1,skipna=False)
    dc=d.dc_media_1972_1987.to_numpy()
    idx=cKDTree(d[["est_km","nord_km"]]).query(d[["est_km","nord_km"]],k=9)[1][:,1:]
    d["dc_vicini_8"]=np.nanmean(dc[idx],axis=1)
    d["blocco25"]=((d.est_km//25).astype(str)+"_"+(d.nord_km//25).astype(str))
    d["regione"]=np.where(d.provincia.eq("Novara"),"Piemonte","Lombardia")
    d=d.replace([np.inf,-np.inf],np.nan)
    save(d,"pannello-comunale",True)
    return d,v,lines,edges


def cases(d,edges):
    d=d.dropna(subset=[*CULTURE,"dc_media_1972_1987",*[f"relativo_{yr}" for yr in YEARS]]).copy()
    eth_high=d.etico_media_pp.quantile(.75)
    dchigh=d.dc_media_1972_1987.quantile(2/3)
    d["forte_dc"]=d.dc_media_1972_1987.ge(dchigh)
    d["conservatore"]=d.etico_media_pp.ge(eth_high)&d[CULTURE].ge(d[CULTURE].median()).all(axis=1)
    d["poco_conservatore"]=d.etico_media_pp.le(d.etico_media_pp.quantile(.25))
    d["incremento_94_01"]=d.relativo_2001-d.relativo_1994
    p=d.relativo_1994.le(d.relativo_1996)&d.relativo_1996.le(d.relativo_2001)&(
        d.incremento_94_01.ge(4))&d.relativo_2001.gt(0)
    n=d.relativo_1994.ge(d.relativo_1996)&d.relativo_1996.ge(d.relativo_2001)&(
        d.incremento_94_01.le(-4))&d.relativo_2001.lt(0)
    h=d.forte_dc&d.conservatore
    d["tipo"]=np.select([h&p,h&n,h&d.relativo_2001.gt(0)&d.incremento_94_01.ge(4),
                         h&d.relativo_2001.lt(0)&d.incremento_94_01.le(-4),d.forte_dc&d.poco_conservatore&p],
                        ["conservatore, consolidamento a sinistra","conservatore, consolidamento a destra",
                         "conservatore, recupero a sinistra non monotono","conservatore, arretramento non monotono",
                         "poco conservatore, consolidamento a sinistra"],default="altri")
    d["cluster_contigui"]=""
    for label,group in d[d.tipo.ne("altri")].groupby("tipo"):
        order={code:i for i,code in enumerate(group.index)}
        e=edges[edges.comune_a.isin(order)&edges.comune_b.isin(order)]
        graph=csr_matrix((np.ones(len(e)),(e.comune_a.map(order),e.comune_b.map(order))),shape=(len(order),len(order)))
        _,cluster=connected_components(graph,directed=False)
        sizes=np.bincount(cluster)[cluster]
        d.loc[group.index,"cluster_contigui"]=[f"{label} / {i+1} ({n})" if n>1 else "" for i,n in zip(cluster,sizes)]
    keep=["comune","provincia","tipo","forte_dc","conservatore","etico_media_pp",*CULTURE,"dc_media_1972_1987",
          "relativo_1994","relativo_1996","relativo_2001","incremento_94_01","cluster_contigui"]
    save(d[keep].sort_values(["tipo","incremento_94_01"],ascending=[True,False]),"casi-universo",True)
    rows=[]
    for q in (.65,.7,.75,.8):
        for dcq in (.6,2/3,.75):
            mask=d.etico_media_pp.ge(d.etico_media_pp.quantile(q))&d[CULTURE].ge(d[CULTURE].median()).all(axis=1)&(
                d.dc_media_1972_1987.ge(d.dc_media_1972_1987.quantile(dcq)))
            rows.append((q,dcq,int(mask.sum()),int((mask&p).sum()),int((mask&n).sum())))
    save(pd.DataFrame(rows,columns=["quantile_etico","quantile_dc","comuni","sinistra","destra"]),"sensibilita-casi")
    sizes=d.validi_2001
    steps_up=d.relativo_1996-d.relativo_1994
    steps_later=d.relativo_2001-d.relativo_1996
    filters=[]
    for min_votes in (0,250,1000):
        for min_step in (0,1,2):
            subset=h & sizes.ge(min_votes)
            filters.append((min_votes,min_step,subset.sum(),
                 (subset&p&steps_up.ge(min_step)&steps_later.ge(min_step)).sum(),
                 (subset&n&steps_up.le(-min_step)&steps_later.le(-min_step)).sum()))
    save(pd.DataFrame(filters,columns=["validi_2001_min","delta_min_per_intervallo","comuni","sinistra","destra"]),
         "sensibilita-casi-taglia-e-traiettoria")
    print("Soglie",eth_high,dchigh,"n",len(d),d.tipo.value_counts().to_dict(),flush=True)


if __name__=="__main__":
    d,_,_,e=panel()
    cases(d,e)
