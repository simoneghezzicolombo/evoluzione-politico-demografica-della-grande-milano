from pathlib import Path
import os
BASE=Path(os.environ.get("MOSAICO_DATA",Path(__file__).resolve().parent.parent))
import json,re,pandas as pd,numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score,adjusted_rand_score
from sklearn.metrics.pairwise import euclidean_distances
D=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',open(BASE/'atlante-mosaico10pv.html').read(),re.S)[1]); T=pd.DataFrame(D['towns'],columns=D['townColumns']); T.index=T['Codice Istat'];
def frame(fam,kind='orientation'):
 dates=[(z['key'],z['year']) for z in D['dates'] if z['family']==fam]; out={}
 for k,y in dates:
  if kind=='orientation': dd=D[kind][k]; vals={int(i):v-dd['province'] for i,v in dd['towns'].items()}
  else: vals={int(i):v[0] for i,v in D[kind][k]['values'].items()}
  out[y]=pd.Series(vals).reindex(range(len(T))).values
 return pd.DataFrame(out,index=T.index)
A=frame('camera'); E=frame('europee'); P=frame('camera','profiles');
from scipy.stats import spearmanr
from scipy.spatial.distance import cdist
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import confusion_matrix
from scipy.optimize import linear_sum_assignment
import statsmodels.formula.api as smf
import os
os.environ['OMP_NUM_THREADS']='1'
# k means on complete series, no interpolation, label missing with observed-only rms, exclude <3 pre or <3 post
complete=A.dropna(); results=[]
for k in range(2,9):
 km=KMeans(n_clusters=k,n_init=40,random_state=42).fit(complete)
 results.append((k,silhouette_score(complete,km.labels_),km.inertia_))
print('k selection',results)
# 4,5,6 comparison
for k in [3,4,5,6]:
 km=KMeans(n_clusters=k,n_init=50,random_state=42).fit(complete)
 centers=pd.DataFrame(km.cluster_centers_,columns=A.columns)
 print('k',k,'counts',np.bincount(km.labels_));print(pd.DataFrame({'pre':centers.loc[:,1948:1992].mean(axis=1),'post':centers.loc[:,1994:2022].mean(axis=1),'2022':centers[2022],'early':centers.loc[:,1948:1968].mean(axis=1)}).round(2).to_string())
# change features baseline and shape: early 1948–87, 1992, 1994,1996-2008,2013–22 (equal weight), compare main later
# main k4, sorted by pre mean
k=4; km=KMeans(n_clusters=k,n_init=50,random_state=42).fit(complete)
cent=pd.DataFrame(km.cluster_centers_,columns=A.columns); order=cent.loc[:,1948:1992].mean(axis=1).sort_values().index; cent=cent.loc[order].reset_index(drop=True); cent.index=np.arange(1,k+1)
def assign(X,C,minobs=1):
 X=X.to_numpy(); C=C.to_numpy(); n=np.isfinite(X).sum(1); dist=np.sqrt(np.nansum((X[:,None,:]-C[None,:,:])**2,axis=2)/n[:,None]); return pd.Series(np.where(n>=minobs,dist.argmin(1)+1,np.nan),index=A.index if len(X)==len(A) else complete.index)
lab=assign(A,cent,10); lab[(A.loc[:,1948:1992].count(axis=1)<3)|(A.loc[:,1994:2022].count(axis=1)<3)]=np.nan
print('cluster counts',lab.value_counts(dropna=False).sort_index());print('centroids',cent.round(2).to_string());print('groups',pd.DataFrame({g:lab.reindex(codes).value_counts().reindex(range(1,5),fill_value=0) for g,codes in D['groups'].items()}).T.to_string());
print('missing',T.loc[lab.isna(),['Comune','Provincia']].to_string());print('proto means',A.groupby(lab).mean().round(2).to_string())
# alternative 1972-2022, standardized dates, and separate Europee
for name,X in [('1972+',A.loc[:,1972:]),('std', (A-complete.mean())/complete.std()),('europee',E),('profile_distance',P)]:
 tr=X.dropna(); fit=KMeans(n_clusters=4,n_init=50,random_state=42).fit(tr); cross=pd.crosstab(lab.reindex(tr.index),pd.Series(fit.labels_,index=tr.index)); use=lab.reindex(tr.index).notna(); print(name,'N',len(tr),'ARI',round(adjusted_rand_score(lab.reindex(tr.index)[use],fit.labels_[use]),3));print(cross.to_string())
# early and late mean (all available; strict common data for comparison)
pre=A.loc[:,1948:1987].mean(axis=1); post=A.loc[:,1996:2022].mean(axis=1); recent=A.loc[:,2013:2022].mean(axis=1); delta=post-pre
stats=pd.DataFrame({'pre':pre,'post':post,'change':delta,'recent':recent,'1992':A[1992],'1994':A[1994],'delta92_94':A[1994]-A[1992],'cluster':lab})
print('cluster stats',stats.groupby('cluster').mean().round(2).to_string()); print('area stats',pd.DataFrame({g:stats.reindex(codes).mean() for g,codes in D['groups'].items()}).T.round(2).to_string())
# shape matches: full level rmse across all 19 dates, min 17; centered shape RMSE; not compare to self
for name in ['Merate','Olgiate Molgora']:
 code=T.index[T.Comune==name][0]; print('TARGET',name,code,stats.loc[code].round(2).to_dict(),'pctile delta',round(100*(delta<=delta.loc[code]).mean(),1)); x=A.loc[code]; diff=A-x; rmse=np.sqrt((diff**2).mean(axis=1)); shape=np.sqrt((diff.sub(diff.mean(axis=1),axis=0)**2).mean(axis=1)); rank=pd.DataFrame({'rmse':rmse,'shape':shape,'name':T.Comune,'prov':T.Provincia,'pre':pre,'post':post,'change':delta,'cluster':lab}).drop(index=code);rank=rank[A.count(axis=1).reindex(rank.index)>=17]; print('levels',rank.nsmallest(12,'rmse').round(2).to_string());print('shape',rank.nsmallest(10,'shape').round(2).to_string())
# changes from same 1131 complete cohort
chg=complete.diff(axis=1).iloc[:,1:]; print('discontinuity',pd.DataFrame({'rms':np.sqrt((chg**2).mean()),'medianabs':chg.abs().median(),'meanabs':chg.abs().mean(),'spearman_prev':[spearmanr(complete.iloc[:,j-1],complete.iloc[:,j]).statistic for j in range(1,len(complete.columns))]}).round(3).to_string());
# best one level shift, min three dates each segment, compare model to no break, not causal
x=complete.to_numpy(); total=((x-x.mean(axis=1,keepdims=True))**2).sum(axis=1); ss=[]
for j in range(3,x.shape[1]-2):
 u,v=x[:,:j],x[:,j:];ss.append(((u-u.mean(axis=1,keepdims=True))**2).sum(1)+((v-v.mean(axis=1,keepdims=True))**2).sum(1))
ss=np.array(ss).T; year=np.array(complete.columns)[ss.argmin(1)+3]; reduction=1-ss.min(1)/total; breaks=pd.Series(year,index=complete.index); print('breaks',breaks.value_counts().sort_index().to_dict());print('breaks strong (>50% variance)',breaks[reduction>=.5].value_counts().sort_index().to_dict(), 'strongN',sum(reduction>=.5)); print('target breaks',[(n,breaks.loc[T.index[T.Comune==n][0]],reduction[complete.index.get_loc(T.index[T.Comune==n][0])]) for n in ['Merate','Olgiate Molgora']]);
# covariates
I=pd.read_csv(BASE/'mosaico_con_elite_e_censimenti.csv',dtype={'code':str});I['code']=I.code.str.zfill(6);I=I.set_index('code'); I['growth81_91']=100*(I.pop91/I.pop81-1); I['growth91_11']=100*(I.pop_2011/I.pop_1991-1); I['educhange']=I.edu_pct_2011-I.edu_pct_1991; I['retain']=100*I.dc90_1997_retained/I.dc1990_n.replace(0,np.nan); I['center']=100*(I.dc90_1997_popolare+I.dc90_1997_centro_non_specificato)/I.dc90_1997_retained.replace(0,np.nan); I['right']=100*I.dc90_1997_destra_centrodestra/I.dc90_1997_retained.replace(0,np.nan);I['civic']=100*I.dc90_1997_civica_ind_non_nota/I.dc90_1997_retained.replace(0,np.nan)
cols=['growth81_91','growth91_11','edu_pct_1991','educhange','ceti_medi','autonomi_impr','manif','commute91','r1974_1_no','r1981_4_no','retain','center','right','civic'];print('covariate n',I[cols].groupby(lab).count().to_string());print('covariates',I[cols].groupby(lab).mean().round(2).to_string()); print('elite coverage',I.coverage_1997.value_counts(dropna=False).to_dict()); print('target variables',I.loc[T.index[T.Comune.isin(['Merate','Olgiate Molgora'])],cols].round(2).to_string())
# 1946 as independent validation
z=D['orientation']['assemblea_costituente_1946']; Z=pd.Series({T.index[int(i)]:v-z['province'] for i,v in z['towns'].items()});print('1946 validation',Z.groupby(lab).agg(['count','mean']).round(2).to_string());
# extra analysis: average share relative each year alternative all-party profile distance changes
print('profile distances by cluster',P.groupby(lab).mean().round(2).to_string()); print('profile changes med/rms',pd.DataFrame({'medianabs':P.dropna().diff(axis=1).abs().median(),'rms':np.sqrt((P.dropna().diff(axis=1)**2).mean())}).round(2).to_string());
# output files
out=str(BASE/'analisi_traiettorie');os.makedirs(out,exist_ok=True)
res=T[['Comune','Provincia']].join(stats).join(A.add_prefix('camera_rel_')).join(E.add_prefix('europee_rel_')).join(P.add_prefix('distanza_profilo_')).join(Z.rename('costituente_rel_1946')).join(breaks.rename('break_year')).join(pd.Series(reduction,index=complete.index,name='break_R2')).join(I[cols]);res['n_camera']=A.count(axis=1);res.to_csv(out+'/comuni_traiettorie.csv',index_label='codice_istat'); cent.to_csv(out+'/centroidi_camera.csv',index_label='cluster');
