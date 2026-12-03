import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit

from dati import OUT, AREAS, CULTURE, read, save
from matching import POL, SOC


def weighted_comparison(frame,cols,group):
    x=frame[cols].to_numpy(float)
    center=x.mean(axis=0)
    scale=x.std(axis=0)
    scale[scale==0]=1
    x=np.c_[np.ones(len(frame)),(x-center)/scale]
    y=group.to_numpy(float)

    def loss(b):
        score=x@b
        return float(np.sum(np.logaddexp(0,score)-y*score))

    def gradient(b):
        return x.T@(expit(x@b)-y)

    fit=minimize(loss,np.zeros(x.shape[1]),jac=gradient,method="BFGS",
                 options={"maxiter":700,"gtol":1e-8})
    p=expit(x@fit.x)
    a=y.astype(bool)
    wa,wb=1-p[a],p[~a]
    if min(wa.sum(),wb.sum())<1e-6:
        return None
    def weights(w):
        return w.sum()**2/np.sum(w*w)
    effective=[weights(w) for w in (wa,wb)]
    mean_diff=np.average(x[a,1:],axis=0,weights=wa)-np.average(x[~a,1:],axis=0,weights=wb)
    balanced=float(np.abs(mean_diff).max())
    outcomes=frame[[f"saldo_totale_{year}" for year in (1994,1996,2001)]].to_numpy()
    delta=np.average(outcomes[a],axis=0,weights=wa)-np.average(outcomes[~a],axis=0,weights=wb)
    return list(effective)+[balanced,int(((p>.05)&(p<.95)).sum()),*delta,delta[-1]-delta[0]]


def main():
    d=read(OUT/"pannello-comunale.csv").dropna(subset=[f"saldo_totale_{year}" for year in (1994,1996,2001)])
    core=set.union(*(set(v) for v in AREAS.values()))
    pools={"Brianza centrale 31":d.comune.isin(AREAS["Brianza centrale allargata"]),
           "Brianza centrale 9":d.comune.isin(AREAS["Brianza centrale (9)"]),
           "fuori dalle tre aree":~d.comune.isin(core)}
    rows=[]
    for a in ("Meratese","Vimercatese"):
        target=d.comune.isin(AREAS[a])
        for name,donor in pools.items():
            for spec,features in (("solo storia",POL),("storia e società",POL+SOC),("con referendum",POL+SOC+CULTURE)):
                f=d[target|donor].dropna(subset=features)
                group=target.reindex(f.index)
                answer=weighted_comparison(f,features,group)
                status="sovrapposizione stimabile" if answer is not None else "sovrapposizione numericamente nulla"
                rows.append((a,name,spec,int(group.sum()),int((~group).sum()),status,
                             *(answer if answer is not None else [np.nan]*8)))
    save(pd.DataFrame(rows,columns=["area","donatori","specifica","target","controlli","stato",
          "ess_target","ess_controlli","max_smd","n_propensione_005_095","delta_1994","delta_1996","delta_2001",
          "variazione_94_01"]),"pesi-di-sovrapposizione")


if __name__=="__main__":
    main()
