from pathlib import Path
import pandas as pd, numpy as np, json
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits
d=json.loads(Path('src/dati.json').read_text(encoding='utf8'))
towns=pd.DataFrame(d['towns'],columns=d['townColumns'])
old=pd.read_csv('Ricerca/2026-12-03_traiettorie/analisi_traiettorie/comuni_traiettorie.csv',dtype={'codice_istat':str}).set_index('codice_istat')
Y={e['year']:pd.Series({towns.at[int(i),'Codice Istat']:value-d['orientation'][e['key']]['province'] for i,value in d['orientation'][e['key']]['towns'].items()}) for e in d['dates'] if e['family']=='camera'}
A=pd.DataFrame(Y)
Z=A.dropna()
with threadpool_limits(limits=1):
    m=KMeans(n_clusters=4,n_init=50,random_state=42).fit(Z)
C=pd.DataFrame(m.cluster_centers_,columns=Z.columns)
order=C.loc[:,:1992].mean(axis=1).sort_values().index
C=C.loc[order].reset_index(drop=True)
dist=np.sqrt(np.nanmean((A.to_numpy()[:,None,:]-C.to_numpy()[None,:,:])**2,axis=2))
ok=A.count(axis=1).ge(10)&A.loc[:,:1992].count(axis=1).ge(3)&A.loc[:,1994:].count(axis=1).ge(3)
labels=pd.Series(dist.argmin(axis=1)+1,index=A.index).where(ok)
v='108050'
print('stability',adjusted_rand_score(old.loc[labels.dropna().index,'cluster'],labels.dropna()),'swaps',int(labels[ok].ne(old.cluster.reindex(labels[ok].index)).sum()))
print('vim distances',dist[A.index.get_loc(v)], 'new',labels[v])
print('means/rank', A.loc[v,:1987].mean(), A.loc[v,1996:].mean(),(A[1994]-A[1992]).rank(pct=True)[v],(A[2001]-A[1992]).rank(pct=True)[v], A[2022].rank(pct=True)[v])
family=pd.read_csv('Ricerca/2026-12-03_cattolicesimo/risultati/pannello-comunale.csv',dtype={'istat2026':str}).set_index('istat2026')
cols=['quota_popolari','quota_lega','quota_forza_italia','quota_pds_ds','quota_destra_post_msi','relativo']
print(family.loc[['108050','097048','097058','108036'],[f'{fam}_{y}' for fam in cols for y in (1994,1996,2001)]].T.round(1).to_string())
print('baseline',A.loc[[v,'097048','097058','108036'],[1987,1992,1994,1996,2001,2022]].round(2).to_string())
