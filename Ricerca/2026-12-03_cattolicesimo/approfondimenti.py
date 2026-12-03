import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from dati import OUT, MAIN, CULTURE, YEARS, read, save
from modelli import regression

OUTCOMES=("popolari","lega","forza_italia","pds_ds")


def conditional_slopes(d):
    rows=[]
    common=[f"quota_{family}_{year}" for family in OUTCOMES for year in YEARS]
    subset=d.dropna(subset=[*MAIN,*CULTURE,"dc_vicini_8",*common]).copy()
    subset["etica_10pp"]=subset[CULTURE].mean(axis=1)/10
    dimensions=["impiegati","dc_vicini_8","micro_1991","autonomi"]
    controls=[m for m in MAIN if m not in dimensions]
    products=[]
    for col in dimensions:
        p25,p75=subset[col].quantile([.25,.75])
        scale=(p75-p25)
        label=f"m_{col}"
        product=f"interazione_{col}"
        subset[label]=(subset[col]-p25)/scale
        subset[product]=(subset.etica_10pp-subset.etica_10pp.mean())*subset[label]
        controls.append(label)
        products.append(product)
    for yr in YEARS:
        y=[f"quota_{f}_{yr}" for f in OUTCOMES]
        for fe in ("provincia","blocco25"):
            for focus in dimensions:
                label=f"m_{focus}"
                old=subset[label].copy()
                for where,shift in (("25",0),("75",1)):
                    subset["m_focus"]=old-shift
                    subset["term_focus"]=(subset.etica_10pp-subset.etica_10pp.mean())*subset.m_focus
                    cols=[c for c in controls if c!=label]+["m_focus","etica_10pp","term_focus"]+[
                        c for c in products if c!=f"interazione_{focus}"]
                    result=regression(subset,cols,y,fe,30,None,["etica_10pp","term_focus"])
                    rows.append(result.assign(anno=yr,moderatore=focus,quartile=where))
    save(pd.concat(rows,ignore_index=True),"interazioni-congiunte-e-pendenze")


def parish(d):
    counts=read(OUT/"parrocchie-milano-1986-comuni.csv").set_index("istat2026")
    source=d.join(counts[["parrocchie_10mila","parrocchie_riconosciute_ocr"]])
    cats=[f"quota_{family}_{yr}" for family in OUTCOMES for yr in YEARS]
    base=source.dropna(subset=[*MAIN,*CULTURE,*cats,"parrocchie_10mila"]).copy()
    base["etica_10pp"]=base[CULTURE].mean(axis=1)/10
    grams=np.log(base.parrocchie_10mila)
    base["parrocchie_doppio"]=(grams-grams.mean())/np.log(2)
    base["interazione_parrocchie"]=(base.etica_10pp-base.etica_10pp.mean())*base.parrocchie_doppio
    out=[]
    for yr in YEARS:
        y=[f"quota_{f}_{yr}" for f in OUTCOMES]
        for window,restriction in (("Ambrosiana osservata",base.parrocchie_10mila.gt(0)),
                                    ("Ambrosiana senza Milano",base.comune.ne("Milano")),
                                    ("Ambrosiana, almeno 1000 residenti",base.pop_censimento_1991.ge(1000))):
            a=base[restriction]
            for fe in ("provincia","blocco25"):
                cols=["etica_10pp","parrocchie_doppio","interazione_parrocchie"]
                out.append(regression(a,MAIN+cols,y,fe,30,None,cols).assign(anno=yr,campione=window))
    save(pd.concat(out,ignore_index=True),"modelli-parrocchie")
    cov=[]
    for term in [*CULTURE,"dc_1992","dc_media_1972_1987","log_pop_1991","densita_1991"]:
        rank=spearmanr(base[term],base.parrocchie_10mila)
        cov.append((term,rank.statistic,len(base)))
    save(pd.DataFrame(cov,columns=["termine","spearman","n"]),"correlazioni-parrocchie")
    print("Parrocchie, campione completo",len(base),flush=True)


if __name__=="__main__":
    d=read(OUT/"pannello-comunale.csv").set_index("istat2026")
    parish(d)
    conditional_slopes(d)
