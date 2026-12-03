import json

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix

from dati import OUT, ADMIN, DATES, read, save

HISTORY = ["dc_media_1972_1987","dc_1992","dc_erosione_87_92","pci_1987","pds_prc_1992",
           "psi_1992","lega_storica_1987","lega_storica_1992","msi_1992","laici_1987",
           "volatilita_83_87","affluenza_1992"]
REFS = ["si_divorzio_1974","si_aborto_1981_mpv","si_aborto_1981_radicale"]
SOCIAL = ["log_pop_1991","densita_1991","laurea","diploma","anziani","proprieta",
          "autonomi","impiegati","dirigenti","amministrazione_residenti"]
PROD = ["manif_residenti","manif_sul_lavoro","log_addetti_ul","log_addetti_ul_manif",
        "manif_concentrazione","quota_tessile","quota_legno_mobili","quota_meccanica","occupazione_locale"]
MOBILITY = ["pendolari_milano_1991","saldo_interno_91_92_per_mille"]
COAL = ["comunali_precedenti","orientamento_noto","sinistra_verificabile",
        "lega_senza_sinistra","ppi_e_sinistra","coorti_osservate","coorti_pre1993"]
OUTCOMES = ["popolari","lega","fi","destra","sinistre","affluenza","saldo","saldo_senza_lega","saldo_senza_lega_popolari"]
AREA_NAMES = ["Meratese","Nucleo meratese","Olgiate Molgora","Brianza centrale allargata","Vimercatese"]
AREAS = json.loads((ADMIN / "perimetri.json").read_text(encoding="utf-8-sig"))
TARGETS = ["Meratese","Vimercatese"]
CORE = set.union(*(set(AREAS[n]) for n in ["Meratese","Brianza centrale allargata","Vimercatese"]))


def design(year, conditional=False):
    first = HISTORY.copy()
    if conditional and year > 1994:
        previous = 1994 if year == 1996 else 1996
        first += [f"{v}_{previous}" for v in ("popolari","lega","fi","destra","sinistre","affluenza")]
    all_pre = first+SOCIAL+PROD+MOBILITY
    return {
        "storia": first,
        "storia + referendum": first + REFS,
        "storia + referendum + società": first + REFS + SOCIAL,
        "storia + referendum + società + produzione": first + REFS + SOCIAL + PROD,
        "pre-riforma": all_pre + REFS,
        "pre-riforma senza referendum": all_pre,
        "pre-riforma senza produzione": first + SOCIAL + MOBILITY + REFS,
        "pre-riforma senza società": first + PROD + MOBILITY + REFS,
        "pre-riforma senza mobilità": first + SOCIAL + PROD + REFS,
        "pre-riforma + coalizioni anteriori": all_pre + REFS + [f"{c}_{year}" for c in COAL],
    }


def split_by_province(frame):
    for province in frame.provincia.unique():
        test = frame.provincia.eq(province).to_numpy()
        yield ~test, test


def split_blocks(frame, tile, offset, buffer=24):
    xy = frame[["x","y"]].to_numpy()
    cells = np.floor((xy + offset) / tile).astype(int)
    # Merge non-contiguous cells into six groups, keeping all members of each cell together.
    ids = (cells[:,0] + 2*cells[:,1]) % 6
    for fold in np.unique(ids):
        test = ids == fold
        distance, _ = cKDTree(xy[test]).query(xy,k=1)
        train = (~test) & (distance > buffer)
        if train.sum() > 35 and test.sum():
            yield train,test


def predict(frame, cols, y, splits, alpha, weight):
    X = frame[cols].to_numpy()
    Y = frame[y].to_numpy()
    result = np.full(Y.shape,np.nan)
    for tr, te in splits:
        assert not (tr & te).any()
        mean = np.average(X[tr], axis=0, weights=weight[tr])
        scale = np.sqrt(np.average((X[tr]-mean)**2,axis=0,weights=weight[tr]))
        scale[scale < 1e-10] = 1
        ztr = (X[tr]-mean)/scale
        zte = (X[te]-mean)/scale
        center = np.average(Y[tr],axis=0,weights=weight[tr])
        normal = weight[tr]/weight[tr].mean()
        weighted = ztr * np.sqrt(normal)[:,None]
        response = (Y[tr]-center) * np.sqrt(normal)[:,None]
        ridge = np.eye(weighted.shape[1])*np.sqrt(alpha)
        coef = np.linalg.lstsq(np.vstack([weighted,ridge]), np.vstack([response,np.zeros((ridge.shape[0],Y.shape[1]))]), rcond=None)[0]
        result[te] = center + zte@coef
    return result


def spatial_index(frame):
    xy = frame[["x","y"]].to_numpy()
    n = len(xy)
    _, nearest = cKDTree(xy).query(xy, k=9)
    W = csr_matrix((np.ones(n*8), (np.repeat(np.arange(n),8), nearest[:,1:].ravel())), shape=(n,n))
    return W.maximum(W.T)


def moran(x, w):
    centered=x-x.mean()
    return len(centered)*(centered@(w@centered))/((centered@centered)*w.sum())


def fit(data):
    evaluation, area_rows, tests, mixing, predictions = [], [], [], [], []
    rng = np.random.default_rng(20261203)
    strict_cols = set().union(*(set(cols) for y in DATES for cond in (False,True)
                               for cols in design(y,cond).values()))
    strict_cols.update(f"{m}_{y}" for y in DATES for m in OUTCOMES)
    strict = data.dropna(subset=list(strict_cols)).copy()
    print("Campione comune",len(strict),flush=True)
    for year in DATES:
        outcomes = [f"{i}_{year}" for i in OUTCOMES]
        for conditional in (False,True) if year>1994 else (False,):
            blocks = design(year,conditional)
            for spec, d, suffixes in (
                ("base", strict, ["provincia","blocchi A","blocchi B"]),
                ("raccordo un ente", strict[strict.raccordo_un_ente.eq(True)], ["blocchi A"]),
                ("ponderato validi", strict, ["blocchi A"]),
                ("OLS", strict, ["blocchi A"]),
            ):
                target = d[outcomes].to_numpy()
                weight = d[f"validi_di_lista_{year}"].to_numpy() if spec=="ponderato validi" else np.ones(len(d))
                alpha=0 if spec=="OLS" else 8
                for kind in suffixes:
                    split = list(split_by_province(d)) if kind=="provincia" else list(
                        split_blocks(d,180,0 if kind=="blocchi A" else 90))
                    selected_blocks = blocks if spec=="base" else {
                        k:v for k,v in blocks.items() if k in ("storia","pre-riforma","pre-riforma senza referendum","pre-riforma + coalizioni anteriori")}
                    for name,variables in selected_blocks.items():
                        pred = predict(d,variables,outcomes,split,alpha,weight)
                        keep = np.isfinite(pred).all(axis=1)
                        if not keep.any():
                            raise ValueError(f"Nessun comune fuori campione: {kind}")
                        err=target[keep]-pred[keep]
                        weights=weight[keep]
                        base=np.average(target[keep],axis=0,weights=weights)
                        mse=np.average(err**2,axis=0,weights=weights)
                        sst=np.average((target[keep]-base)**2,axis=0,weights=weights)
                        for i,role in enumerate(OUTCOMES):
                            evaluation.append((year,conditional,spec,kind,name,role,int(keep.sum()),
                                               np.sqrt(mse[i]),1-mse[i]/sst[i]))
                        if spec=="base" and name in ("storia","pre-riforma","pre-riforma + coalizioni anteriori"):
                            for area_name in AREA_NAMES+["Dieci province"]:
                                mask = d.comune.isin(AREAS[area_name]).to_numpy() if area_name!="Dieci province" else np.ones(len(d),bool)
                                a=keep&mask
                                if a.any():
                                    for i,outcome in enumerate(OUTCOMES):
                                        area_rows.append((year,conditional,kind,name,area_name,outcome,a.sum(),
                                                         target[a,i].mean(),pred[a,i].mean(),(target[a,i]-pred[a,i]).mean()))
                            if kind=="blocchi A":
                                frame = pd.DataFrame(pred,index=d.index,columns=OUTCOMES)
                                frame["anno"],frame["condizionato"],frame["blocco"]=year,conditional,name
                                predictions.append(frame.loc[keep])
                                w=spatial_index(d.iloc[np.flatnonzero(keep)])
                                for role in ("saldo","popolari","lega"):
                                    j=OUTCOMES.index(role)
                                    z=err[:,j]
                                    value=moran(z,w)
                                    p=(1+sum(moran(rng.permutation(z),w)>=value for _ in range(199)))/200
                                    tests.append((year,conditional,name,role,len(z),value,p))
                if spec=="base":
                    fields=blocks["pre-riforma + coalizioni anteriori"]
                    c=d[fields].corr().replace([np.inf,-np.inf],np.nan).fillna(0)
                    c=c.loc[d[fields].std().gt(1e-8),d[fields].std().gt(1e-8)]
                    for i,var in enumerate(c.columns):
                        mixing.append((year,conditional,var,np.linalg.pinv(c.to_numpy())[i,i]))
    def send(items,names,filename):
        pd.DataFrame(items,columns=names.split()).to_csv(OUT/(filename+".csv"),index=False)
    send(evaluation,"anno condizionato specifica validazione blocco esito n rmse r2","validazione-geografica")
    send(area_rows,"anno condizionato validazione blocco area esito n media osservata_attesa residuo","residui-territoriali")
    send(tests,"anno condizionato blocco esito n moran_I p_permutazione_descrittiva","moran-residui")
    send(mixing,"anno condizionato indicatore vif_pseudoinversa","collinearita")
    save(pd.concat(predictions),"predizioni-fuori-campione")
    return strict


def compare(data):
    features = ["dc_media_1972_1987","dc_1992","dc_erosione_87_92","pci_1987","psi_1992",
                "lega_storica_1992","log_pop_1991","densita_1991","laurea","autonomi",
                "manif_residenti","log_addetti_ul_manif"]
    metrics = ["dc_1992","lega_storica_1992",*REFS,"ref_1978_finanziamento","ref_1985_scala_mobile",
               "autonomi","log_addetti_ul_manif","manif_residenti","pendolari_milano_1991",
               "saldo_interno_91_92_per_mille"]+[f"{y}_{t}" for y in OUTCOMES for t in DATES]
    summary, balance, pairs = [],[],[]
    for name in TARGETS + ["Olgiate Molgora","Nucleo meratese"]:
        for pool in ["Brianza centrale allargata","Fuori dalle tre aree"]:
            donors = data.comune.isin(AREAS[pool]) if pool in AREAS else ~data.comune.isin(CORE)
            target = data.comune.isin(AREAS[name])
            for variant, columns in (
                ("DC e storia politica",features[:6]),
                ("Storia, società e produzione",features),
                ("Storia, società, produzione e referendum",features+REFS),
            ):
                pop = data.dropna(subset=columns)
                scale=pop[columns].std()
                donors_in_pool = pop.loc[donors.reindex(pop.index)]
                total_targets=int(target.sum())
                match_indices=[]
                for code,row in pop.loc[target.reindex(pop.index)].iterrows():
                    eligible=donors_in_pool.loc[donors_in_pool.dc_1992.sub(row.dc_1992).abs().le(5) &
                                                 donors_in_pool.lega_storica_1992.sub(row.lega_storica_1992).abs().le(8)]
                    dis=eligible[columns].sub(row[columns].astype(float)).div(scale).pow(2).mean(axis=1)**.5
                    closest=dis[dis.le(1)].nsmallest(3)
                    if len(closest)>=2:
                        match_indices.extend((code, control, distance, 1/len(closest)) for control,distance in closest.items())
                if not match_indices:
                    continue
                m=pd.DataFrame(match_indices,columns=["target","controllo","distanza","peso"])
                pairs.append(m.assign(area=name,donatori=pool,specifica=variant))
                for metric in dict.fromkeys(metrics+columns):
                    m["a"]=m.target.map(data[metric])
                    m["b"]=m.controllo.map(data[metric])
                    valid=m.dropna(subset=["a","b"])
                    if valid.empty:
                        continue
                    weights=valid.groupby("target").peso.transform("sum")
                    w=valid.peso/weights
                    delta=np.average(valid.a-valid.b,weights=w)
                    if metric in metrics:
                        summary.append((name,pool,variant,metric,total_targets,valid.target.nunique(),
                                        valid.controllo.nunique(),np.average(valid.a,weights=w),np.average(valid.b,weights=w),delta))
                    if metric in columns:
                        balance.append((name,pool,variant,metric,delta/scale[metric]))
    pd.concat(pairs,ignore_index=True).to_csv(OUT/"comuni-comparabili.csv",index=False)
    pd.DataFrame(summary,columns=["area","donatori","specifica","indicatore","n_area","n_abbinati",
                                 "n_controlli_distinti","target","confronto","scarto"]).to_csv(OUT/"confronti-abbinati.csv",index=False)
    pd.DataFrame(balance,columns=["area","donatori","specifica","indicatore","differenza_standardizzata"]).to_csv(
        OUT/"bilanciamento.csv",index=False)


def profile(data):
    outcomes=[f"{y}_{t}" for y in OUTCOMES for t in DATES]
    rows=[]
    for group in AREA_NAMES+["Dieci province"]:
        scope=data if group=="Dieci province" else data[data.comune.isin(AREAS[group])]
        for variable in HISTORY+REFS+SOCIAL+PROD+MOBILITY+outcomes:
            d=scope[variable]
            rows.append((group,variable,d.count(),d.mean(),d.std()))
    pd.DataFrame(rows,columns=["area","indicatore","n","media","deviazione_standard"]).to_csv(OUT/"profili-area.csv",index=False)


def main():
    data=read(OUT/"base-comunale.csv").set_index("istat2026").replace([np.inf,-np.inf],np.nan)
    compare(data)
    profile(data)
    matched=fit(data)
    print("Modelli completati",len(matched),flush=True)


if __name__=="__main__":
    main()
