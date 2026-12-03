"""Controllo sulle distribuzioni complete, a partire dal CSV originale del repository.
Uso: python 05_profili_liste.py /percorso/voti-di-lista-1946-2024.csv
Il k-means Python (50 partenze) può differire dalla implementazione JavaScript (20 partenze)
usata nella prima esplorazione; le distanze TV sono deterministiche.
"""
import sys,pandas as pd,numpy as np
from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
out=Path(__file__).resolve().parent
v=pd.read_csv(sys.argv[1],sep=';',encoding='utf-8-sig',dtype={'Codice Istat':str});v=v[v.elezione.str.startswith('camera_')].copy();v['Codice Istat']=v['Codice Istat'].str.zfill(6)
assert not v.duplicated(['elezione','Codice Istat','lista']).any()
name=v.drop_duplicates('Codice Istat').set_index('Codice Istat')[['Comune','Provincia']]
blocks={}
for key,s in v.groupby('elezione'):
 w=s.pivot(index='Codice Istat',columns='lista',values='voti').fillna(0);w=w.div(w.sum(axis=1),axis=0)*100;blocks[key]=w
assert len(blocks)==19
codes=sorted(set.intersection(*(set(w.index) for w in blocks.values())));print('N complete:',len(codes))
X=pd.concat([w.reindex(codes) for w in blocks.values()],axis=1);km=KMeans(n_clusters=4,n_init=50,random_state=42).fit(X);lab=pd.Series(km.labels_,index=codes,name='cluster_liste');lab.to_csv(out/'cluster_liste.csv',index_label='codice_istat')
R=pd.read_csv(out/'comuni_traiettorie.csv',dtype={'codice_istat':str}).set_index('codice_istat');a=R.cluster.reindex(codes);print('ARI:',adjusted_rand_score(a,lab));print(pd.crosstab(a,lab))
for target in ['097048','097058']:
 d=pd.DataFrame({k:w.sub(w.loc[target]).abs().sum(axis=1)/2 for k,w in blocks.items()});df=pd.DataFrame({'n':d.count(axis=1),'tv_mean':d.mean(axis=1),'tv_pre':d.loc[:,:'camera_1992'].mean(axis=1),'tv_post':d.loc[:,'camera_1994':].mean(axis=1)}).join(name);df=df[df.n.ge(17)].drop(index=target).sort_values('tv_mean');df.to_csv(out/f'gemelli_liste_{target}.csv',index_label='codice_istat');print(target,df.head(12).to_string())
