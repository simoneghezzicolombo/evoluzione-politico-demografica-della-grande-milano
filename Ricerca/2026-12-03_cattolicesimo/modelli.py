import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
from scipy.stats import norm

from dati import OUT, HIST, SOCIAL, MAIN, CULTURE, YEARS, AREAS, read, save


FAMILIES=["popolari","lega","forza_italia","pds_ds","prc_pdci","ccd_cdu",
          "democrazia_europea","patto_segni","destra_post_msi"]
MODIFIERS=["autonomi","impiegati","dirigenti","manif_residenti","micro_1991",
           "grandi_1991","dc_media_1972_1987","dc_vicini_8"]


def targets(year):
    families=[f for f in FAMILIES if f!="democrazia_europea" or year==2001]
    if year!=1994:
        families.remove("patto_segni")
    if year==1994:
        families.remove("ccd_cdu")
    return [f"quota_{family}_{year}" for family in families]+[f"saldo_totale_{year}"]


def spatial_weights(df,km):
    pos=df[["est_km","nord_km"]].to_numpy()
    dist=cKDTree(pos).sparse_distance_matrix(cKDTree(pos),km,output_type="coo_matrix")
    return csr_matrix((np.maximum(0,1-dist.data/km),(dist.row,dist.col)),shape=dist.shape)


def regression(frame,design,ys,fe,km,weight,columns):
    x=frame[design].to_numpy(float)
    y=frame[ys].to_numpy(float)
    w=frame[weight].to_numpy().astype(float) if weight else np.ones(len(frame))
    w=w/w.mean()
    # Applying fixed effects through weighted within-group centering prevents arbitrary block intercepts.
    groups=frame.groupby(fe,sort=False).ngroup().to_numpy()
    z=np.column_stack([x,y])
    m=np.bincount(groups,weights=w)
    totals=np.zeros((len(m),z.shape[1]))
    np.add.at(totals,groups,w[:,None]*z)
    z=z-totals[groups]/m[groups,None]
    x,y=z[:,:len(design)],z[:,len(design):]
    root=np.sqrt(w)
    wx,wy=root[:,None]*x,root[:,None]*y
    inv=np.linalg.pinv(wx.T@wx,hermitian=True)
    coef=np.linalg.lstsq(wx,wy,rcond=None)[0]
    errors=wy-wx@coef
    weights=spatial_weights(frame,km)
    ranks=np.linalg.matrix_rank(wx)
    correction=len(frame)/max(1,len(frame)-len(m)-ranks)
    output=[]
    for j,target in enumerate(ys):
        score=wx*errors[:,j,None]
        cov=inv@(score.T@(weights@score))@inv*correction
        for term in columns:
            index=design.index(term)
            variance=cov[index,index]
            stderr=variance**.5 if variance>0 else np.nan
            value=coef[index,j]
            output.append(dict(termine=term,esito=target,beta_pp=value,se_spaziale=stderr,
                               bassa=value-1.96*stderr,alta=value+1.96*stderr,
                               p=2*norm.sf(abs(value/stderr)),n=len(frame),fe=fe,km=km,
                               r2_within=1-(errors[:,j]@errors[:,j])/(wy[:,j]@wy[:,j])))
    return pd.DataFrame(output)


def main(d):
    rows, xs, persistence=[],[],[]
    all_outcomes=set(sum((targets(y) for y in YEARS), []))
    strict=d.dropna(subset=[*MAIN,*CULTURE,"si_aborto_1981_radicale","dc_vicini_8",*all_outcomes]).copy()
    strict["etica_10pp"]=strict[CULTURE].mean(axis=1)/10
    strict["div_10pp"]=strict.si_divorzio_1974/10
    strict["mpv_10pp"]=strict.si_aborto_1981_mpv/10
    strict["rad_10pp"]=strict.si_aborto_1981_radicale/10
    for yr in YEARS:
        for spec,frame,geo,radius,wt,control,terms in (
            ("storia",strict,"provincia",30,None,HIST,["etica_10pp"]),
            ("storia e società",strict,"provincia",30,None,HIST+SOCIAL,["etica_10pp"]),
            ("completo",strict,"provincia",30,None,MAIN,["etica_10pp"]),
            ("completo, blocchi 25 km",strict,"blocco25",30,None,MAIN,["etica_10pp"]),
            ("completo, buffer HAC 15 km",strict,"provincia",15,None,MAIN,["etica_10pp"]),
            ("completo, buffer HAC 50 km",strict,"provincia",50,None,MAIN,["etica_10pp"]),
            ("completo, ponderato",strict,"provincia",30,f"validi_{yr}",MAIN,["etica_10pp"]),
            ("completo, enti storici stabili",strict[strict.raccordo_un_ente.eq(True)],"provincia",30,None,MAIN,["etica_10pp"]),
            ("completo, inquadramento industriale verificato",strict[strict.cis_esatto_1991.eq(True)],"provincia",30,None,MAIN,["etica_10pp"]),
            ("completo, esclusa la Brianza",strict[~strict.comune.isin(set.union(*(set(v) for v in AREAS.values())))],
             "provincia",30,None,MAIN,["etica_10pp"]),
            ("quesiti distinti, simultanei",strict,"provincia",30,None,MAIN,["div_10pp","mpv_10pp","rad_10pp"]),
        ):
            y=targets(yr)
            rows.append(regression(frame,control+terms,y,geo,radius,wt,terms).assign(anno=yr,specifica=spec))
        for moderator in MODIFIERS:
            subset=strict.copy()
            lo,hi=subset[moderator].quantile([.25,.75])
            if hi<=lo:
                hi=subset[moderator].quantile(.90)
            assert hi>lo, moderator
            midpoint=(lo+hi)/2
            subset["moderatore_iqr"]=(subset[moderator]-midpoint)/(hi-lo)
            subset["etica_x_moderatore"]=(subset.etica_10pp-subset.etica_10pp.mean())*subset.moderatore_iqr
            cols=[v for v in MAIN if v!=moderator]+["moderatore_iqr","etica_10pp","etica_x_moderatore"]
            y=[f"quota_{f}_{yr}" for f in ("popolari","lega","forza_italia","pds_ds")]
            for fe in ("provincia","blocco25"):
                g=regression(subset,cols,y,fe,30,None,["etica_x_moderatore"])
                xs.append(g.assign(moderatore=moderator,p25=lo,p75=hi,anno=yr))
        if yr>1994:
            y=[f"quota_popolari_{yr}"]
            for geo in ("provincia","blocco25"):
                persistence.append(regression(strict,MAIN+["quota_popolari_1994","etica_10pp"],y,
                                  geo,30,None,["etica_10pp"]).assign(anno=yr))
    save(pd.concat(rows,ignore_index=True),"associazioni-condizionate")
    interaction=pd.concat(xs,ignore_index=True)
    interaction["q_bh"]=np.nan
    for fe,sub in interaction.groupby("fe"):
        order=sub.p.dropna().sort_values().index
        if not len(order):
            continue
        pvalues=interaction.loc[order,"p"].to_numpy()
        correction=np.minimum.accumulate((pvalues*len(order)/np.arange(1,len(order)+1))[::-1])[::-1]
        interaction.loc[order,"q_bh"]=np.minimum(correction,1)
    save(interaction,"interazioni-controllate")
    save(pd.concat(persistence,ignore_index=True),"tenuta-popolare-condizionata-1994")
    print("Campione modelli",len(strict),flush=True)


if __name__=="__main__":
    d=read(OUT/"pannello-comunale.csv").set_index("istat2026")
    main(d)
