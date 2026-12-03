import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

from dati import OUT, AREAS, ALL_FAMILIES, YEARS, CULTURE, read, save

POL=["dc_1992","dc_media_1972_1987","dc_erosione_87_92","pci_1987","psi_1992","lega_storica_1992"]
SOC=["log_pop_1991","densita_1991","laurea","autonomi","manif_residenti","log_addetti_ul_manif"]
DIM=["micro_1991","grandi_1991","artigiani_1991"]
DEFAULT="base, tre vicini"
TARGET_AREAS=["Meratese","Nucleo meratese","Olgiate Molgora","Vimercatese"]


def match(source,treated,donors,cols,k=3,unique=False,radius=None,dc=5,league=8,maxdist=1):
    sub=source.dropna(subset=cols+["est_km","nord_km"])
    lhs=sub.loc[sub.index.intersection(treated)]
    rhs=sub.loc[sub.index.intersection(donors)]
    if not len(lhs) or not len(rhs):
        return pd.DataFrame()
    std=sub[cols].std().replace(0,1).to_numpy()
    dist=cdist(lhs[cols].to_numpy()/std,rhs[cols].to_numpy()/std)/np.sqrt(len(cols))
    geography=cdist(lhs[["est_km","nord_km"]],rhs[["est_km","nord_km"]])
    dc_delta=np.abs(lhs.dc_1992.to_numpy()[:,None]-rhs.dc_1992.to_numpy())
    league_delta=np.abs(lhs.lega_storica_1992.to_numpy()[:,None]-rhs.lega_storica_1992.to_numpy())
    permitted=(dist<=maxdist)&(dc_delta<=dc)&(league_delta<=league)
    if radius is not None:
        permitted &= geography<=radius
    rows=[]
    if unique:
        blocked=np.where(permitted,dist,2000)
        # One dummy for each target permits maximum-cardinality matching before minimizing distance.
        cost=np.column_stack([blocked,np.full((len(lhs),len(lhs)),1000)])
        r,c=linear_sum_assignment(cost)
        for i,j in zip(r,c):
            if j<len(rhs) and permitted[i,j]:
                rows.append((lhs.index[i],rhs.index[j],1.0,dist[i,j],geography[i,j]))
    else:
        for i in range(len(lhs)):
            options=np.flatnonzero(permitted[i])
            chosen=options[np.argsort(dist[i,options],kind="stable")[:k]]
            if len(chosen)<(2 if k>1 else 1):
                continue
            for j in chosen:
                rows.append((lhs.index[i],rhs.index[j],1/len(chosen),dist[i,j],geography[i,j]))
    return pd.DataFrame(rows,columns=["target","controllo","peso","distanza","distanza_km"])


def differences(source,pairs,measures):
    targets=pairs.target.tolist()
    controls=pairs.controllo.tolist()
    a=source.loc[targets,measures].to_numpy()
    b=source.loc[controls,measures].to_numpy()
    return pd.Series(np.average(a-b,axis=0,weights=pairs.peso),index=measures)


def diagnostics(source,area,donor,pool,treated,batch,cols):
    scale=source[cols].std().replace(0,np.nan)
    initial=(source.loc[treated,cols].mean()-source.loc[donor,cols].mean())/scale
    result=[]
    if len(batch):
        after=differences(source,batch,cols)/scale
    else:
        after=pd.Series(np.nan,index=cols)
    for k in cols:
        result.append((area,pool,k,initial[k],after[k]))
    return result


def make_specs(source):
    combos={
        DEFAULT:(POL+SOC,{}),
        "solo storia politica":(POL,{}),
        "con referendum":(POL+SOC+CULTURE,{}),
        "con classi dimensionali":(POL+SOC+DIM,{}),
        "referendum e classi dimensionali":(POL+SOC+DIM+CULTURE,{}),
        "supporto stretto":(POL+SOC,{"dc":3,"league":5,"maxdist":.65}),
        "un vicino con riuso":(POL+SOC,{"k":1}),
        "un vicino senza riuso":(POL+SOC,{"k":1,"unique":True}),
        "entro 15 km":(POL+SOC,{"radius":15}),
        "entro 25 km":(POL+SOC,{"radius":25}),
        "entro 45 km":(POL+SOC,{"radius":45}),
    }
    core=set.union(*(set(v) for v in AREAS.values()))
    pools={
        "Brianza centrale 31":source.comune.isin(AREAS["Brianza centrale allargata"]),
        "Brianza centrale 9":source.comune.isin(AREAS["Brianza centrale (9)"]),
        "resto della provincia MB":source.provincia.eq("Monza e Brianza")&~source.comune.isin(AREAS["Vimercatese"]+["Monza"]),
        "fuori dalle tre aree":~source.comune.isin(core),
    }
    outcomes=[f"saldo_totale_{y}" for y in YEARS]
    required=outcomes+[f"quota_{family}_{year}" for family in ALL_FAMILIES for year in YEARS]
    d=source.dropna(subset=required).copy()
    pairs, summary, balance=[],[],[]
    compare_cols=list(dict.fromkeys(POL+SOC+CULTURE))
    for name in TARGET_AREAS:
        treated=d.index[d.comune.isin(AREAS[name])]
        for pool,mask in pools.items():
            donors=d.index[mask.reindex(d.index)&~d.index.isin(treated)]
            results={}
            by_target=[]
            for spec,(cols,options) in combos.items():
                m=match(d,treated,donors,cols,**options)
                results[spec]=m
                if len(m) and spec in (DEFAULT,"con referendum","supporto stretto","con classi dimensionali",
                                      "un vicino con riuso","un vicino senza riuso","entro 25 km"):
                    by_target.append(set(m.target))
            intersection=set.intersection(*by_target) if by_target else set()
            for spec,m in results.items():
                cols=combos[spec][0]
                for scope,batch in (("tutti con supporto",m),
                                    ("supporto comune alle sensibilità",m[m.target.isin(intersection)] if len(m) else m)):
                    row=dict(area=name,donatori=pool,specifica=spec,campione=scope,n_totale=len(treated),n=0)
                    if len(batch):
                        dw=batch.groupby("controllo").peso.sum()
                        differences_y=differences(d,batch,outcomes)
                        gap_1994,gap_1996,gap_2001=differences_y
                        row.update(n=batch.target.nunique(),controlli=batch.controllo.nunique(),
                                   controlli_effettivi=dw.sum()**2/np.sum(dw**2),
                                   distanza_km=np.average(batch.distanza_km,weights=batch.peso),
                                   dist_massima_km=batch.distanza_km.max(),massimo_riuso=batch.controllo.value_counts().max(),
                                   max_smd=differences(d,batch,cols).div(d[cols].std()).abs().max(),
                                   delta_1994=gap_1994,delta_1996=gap_1996,delta_2001=gap_2001,
                                   variazione_94_01=gap_2001-gap_1994)
                        if scope=="tutti con supporto":
                            pairs.append(batch.assign(area=name,donatori=pool,specifica=spec))
                    if scope=="tutti con supporto":
                        b=diagnostics(d,name,donors,pool,treated,batch,compare_cols)
                        balance.extend((*x,spec) for x in b)
                    summary.append(row)
    paired=pd.concat(pairs,ignore_index=True)
    save(paired,"coppie-matching")
    save(pd.DataFrame(summary),"robustezza-matching")
    save(pd.DataFrame(balance,columns=["area","donatori","indicatore","smd_prima","smd_dopo","specifica"]),"bilanciamento-matching")
    return paired


def political_parts(d):
    # Common convention holds Lega negative and all popular lists neutral.
    signs={"popolari":0,"ccd_cdu":-1,"democrazia_europea":0,"patto_segni":0,"lega":-1,"forza_italia":-1,
           "pds_ds":1,"prc_pdci":1,"destra_post_msi":-1,"altre_sinistra":1,"altre_destra":-1,"altre_neutrali":0}
    columns={}
    for p in ALL_FAMILIES:
        for y in YEARS:
            columns[f"{p}_{y}_voti"]=d[f"quota_{p}_{y}"]
            columns[f"{p}_{y}_saldo"]=d[f"saldo_{p}_{y}"]
        for a,b in [(1994,1996),(1996,2001),(1994,2001)]:
            delta=d[f"quota_{p}_{b}"]-d[f"quota_{p}_{a}"]
            actual=d[f"saldo_{p}_{b}"]-d[f"saldo_{p}_{a}"]
            constant=delta*signs[p]
            columns[f"{p}_{a}_{b}_delta_quota"]=delta
            columns[f"{p}_{a}_{b}_delta_saldo"]=actual
            columns[f"{p}_{a}_{b}_saldo_segno_fisso"]=constant
            columns[f"{p}_{a}_{b}_scarto_di_classificazione"]=actual-constant
    out=pd.DataFrame(columns,index=d.index)
    for a,b in [(1994,1996),(1996,2001),(1994,2001)]:
        reconstructed=out[[f"{p}_{a}_{b}_delta_saldo" for p in ALL_FAMILIES]].sum(axis=1,min_count=len(ALL_FAMILIES))
        expected=d[f"saldo_totale_{b}"]-d[f"saldo_totale_{a}"]
        compare=pd.concat([reconstructed,expected],axis=1).dropna()
        assert np.allclose(compare.iloc[:,0],compare.iloc[:,1])
    save(out,"scomposizione-comunale",True)
    return out


def detail(d,paired):
    party=political_parts(d)
    case=read(OUT/"casi-universo.csv").set_index("istat2026")
    summaries=[]
    for group,names in AREAS.items():
        s=d.index[d.comune.isin(names)]
        summaries.append((group,"livello area",party.loc[s].mean()))
    for group,frame in case[case.tipo.ne("altri")].groupby("tipo"):
        s=d.index.intersection(frame.index)
        summaries.append((group,"livello gruppo",party.loc[s].mean()))
    default=paired[paired.specifica.eq(DEFAULT)&paired.donatori.isin(["Brianza centrale 31","fuori dalle tre aree"])]
    for (area,pool),m in default.groupby(["area","donatori"]):
        summaries.append((area,pool,differences(party,m,party.columns.tolist())))
    rows=[]
    for group,pool,means in summaries:
        for family in ALL_FAMILIES:
            for a,b in [(1994,1996),(1996,2001),(1994,2001)]:
                rows.append((group,pool,family,a,b,
                    *[means[f"{family}_{a}_{b}_{metric}"] for metric in ("delta_quota","delta_saldo","saldo_segno_fisso","scarto_di_classificazione")]))
    save(pd.DataFrame(rows,columns=["area","confronto","famiglia","da","a","delta_quota","delta_saldo",
                                    "saldo_segno_fisso","scarto_di_classificazione"]),"scomposizione-aree-e-matching")


if __name__=="__main__":
    d=read(OUT/"pannello-comunale.csv").set_index("istat2026")
    m=make_specs(d)
    detail(d,m)
    print("Coppie prodotte",len(m),flush=True)
