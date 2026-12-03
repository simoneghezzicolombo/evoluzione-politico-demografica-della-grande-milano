import os
import pandas as pd,numpy as np,zipfile,glob,os,io,geopandas as gpd
from scipy.stats import chi2_contingency,spearmanr
from sklearn.metrics import adjusted_rand_score
from pathlib import Path
BASE=Path(os.environ.get('MOSAICO_DATA',Path(__file__).resolve().parent.parent)); out=BASE/'analisi_traiettorie'
R=pd.read_csv(out/'comuni_traiettorie.csv',dtype={'codice_istat':str}).set_index('codice_istat'); lab=R.cluster
# label vector from verified raw full-list file, exact coverage and sorted code order
# corrected referendum question
I=pd.read_csv(BASE/'mosaico_con_elite_e_censimenti.csv',dtype={'code':str});I['code']=I.code.str.zfill(6);I=I.set_index('code'); R['r1981_5_no']=I.r1981_5_no;print('referenda',R.groupby('cluster')[['r1974_1_no','r1981_4_no','r1981_5_no']].agg(['mean','count']).round(2).to_string())
# geographical coherence province
ct=pd.crosstab(R.Provincia,lab); chi,n,p,_=0,0,0,0
chi,p,df,_=chi2_contingency(ct); print('cramers v',np.sqrt(chi/(ct.values.sum()*min(ct.shape[0]-1,ct.shape[1]-1))))
z=zipfile.ZipFile(BASE/'Analisi Socio-Politica Storica Meratese.zip'); name=next(n for n in z.namelist() if n.endswith('Limiti01012026_g.zip')); inner=zipfile.ZipFile(io.BytesIO(z.read(name))); print('shape files',inner.namelist()[:20]); inner.extractall('/tmp/trajshape'); shp=next(f for f in Path('/tmp/trajshape').rglob('*.shp') if 'Com' in f.name);g=gpd.read_file(shp);print('shape cols',g.columns.tolist());
codecol='PRO_COM_T' if 'PRO_COM_T' in g else 'PRO_COM';g['code']=g[codecol].astype(str).str.zfill(6);g=g[g.code.isin(R.index)].copy().set_index('code').join(R[['cluster','change','Provincia']]);g=g.to_crs(32632);print('geo N',len(g));
# adjacency shared boundaries or point contact, excludes missing classes
import shapely
sel=g[g.cluster.notna()].copy();idx=sel.sindex.query(sel.geometry,predicate='touches');pairs=np.array([(a,b) for a,b in idx.T if a<b]);cl=sel.cluster.to_numpy();same=(cl[pairs[:,0]]==cl[pairs[:,1]]).mean();rng=np.random.default_rng(42); pv=sel.Provincia.to_numpy();sim=[];sim2=[]
for j in range(999):
 c=rng.permutation(cl);sim.append((c[pairs[:,0]]==c[pairs[:,1]]).mean());c=cl.copy();
 for p in np.unique(pv):
  ix=np.flatnonzero(pv==p);c[ix]=rng.permutation(c[ix])
 sim2.append((c[pairs[:,0]]==c[pairs[:,1]]).mean())
print('adjacency',len(pairs),same,np.mean(sim),np.mean(sim2),(1+sum(np.array(sim2)>=same))/1000)
# map and line figure
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
colors=['#bc7650','#248878','#65559c','#497aa5'];labels=['1 · Debolezza persistente','2 · Recupero relativo','3 · Riallineamento verso destra','4 · Vantaggio in erosione'];fig,ax=plt.subplots(figsize=(11,9));g.plot(column='cluster',cmap=ListedColormap(colors),vmin=1,vmax=4,ax=ax,linewidth=.15,edgecolor='#ffffff',missing_kwds={'color':'#ddd'});g.dissolve(by='Provincia').boundary.plot(ax=ax,color='#414141',linewidth=.5);ax.axis('off');ax.set_title('Traiettorie elettorali della Camera, 1948–2022\n1.242 comuni classificati · K-means, k=4',loc='left',fontsize=15);ax.legend(handles=[Patch(facecolor=c,label=l) for c,l in zip(colors,labels)]+[Patch(facecolor='#ddd',label='Non classificato')],loc='lower left',frameon=False);fig.text(.05,.035,'Fonte: atlante Mosaico10PV; confini ISTAT 2026. Tipologia esplorativa, non classificazione ideologica assoluta.',fontsize=9);fig.savefig(out/'mappa_cluster.png',dpi=180,bbox_inches='tight');plt.close(fig)
C=pd.read_csv(out/'centroidi_camera.csv',index_col=0);fig,ax=plt.subplots(figsize=(11,5.8));forplot=zip(C.iterrows(),colors,labels)
for (i,row),c,l in forplot:ax.plot(C.columns.astype(int),row,color=c,label=l,marker='o',ms=3)
ax.axhline(0,color='#777',lw=.8);ax.axvline(1994,color='#777',ls='--',lw=.9);ax.set_ylabel('Scarto dal saldo delle dieci province (pp)');ax.set_xlabel('Anno');ax.legend(frameon=False,ncol=2);ax.set_title('Quattro traiettorie elettorali della Camera',loc='left');ax.grid(axis='y',alpha=.15);fig.tight_layout();fig.savefig(out/'cluster_camera.png',dpi=180);plt.close(fig)
R.to_csv(out/'comuni_traiettorie.csv');
