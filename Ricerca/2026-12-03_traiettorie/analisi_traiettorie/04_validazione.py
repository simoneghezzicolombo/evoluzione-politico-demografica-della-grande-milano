import os
import pandas as pd,numpy as np,statsmodels.formula.api as smf
from scipy.stats import spearmanr
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from pathlib import Path
BASE=Path(os.environ.get('MOSAICO_DATA',Path(__file__).resolve().parent.parent));out=BASE/'analisi_traiettorie';R=pd.read_csv(out/'comuni_traiettorie.csv',dtype={'codice_istat':str}).set_index('codice_istat');I=pd.read_csv(BASE/'mosaico_con_elite_e_censimenti.csv',dtype={'code':str});I['code']=I.code.str.zfill(6);I=I.set_index('code'); L=pd.read_csv(out/'indicatori_elite_1990_1997.csv',dtype={'codice_istat':str}).set_index('codice_istat');
A=R.filter(regex='^camera_rel_');E=R.filter(regex='^europee_rel_');P=R.filter(regex='^distanza_profilo_');
# Independent alternative profile rank change: atlas distances from Brianza full-party mean, no directional classification.
print('profile ranks',[(p,round(spearmanr(P.dropna().iloc[:,j-1],P.dropna().iloc[:,j]).statistic,3)) for j,p in enumerate(P.columns) if j>0]);
# Comparable window to European series
X=A.loc[:,[c for c in A if int(c[-4:])>=1979]];both=X.dropna().index.intersection(E.dropna().index);a=KMeans(n_clusters=4,n_init=50,random_state=42).fit_predict(X.loc[both]);e=KMeans(n_clusters=4,n_init=50,random_state=42).fit_predict(E.loc[both]);print('matched window n ARI',len(both),adjusted_rand_score(a,e));
print('european centroid for Camera clusters',E.groupby(R.cluster).mean().round(1).to_string());print('change quantiles',R.change.quantile([.03,.1,.25,.5,.75,.9,.95,.97]).round(2).to_dict());print('cluster2 change quantiles',R[R.cluster.eq(2)].change.quantile([.25,.5,.75,.9,.95]).round(2).to_dict());
# full party profiles and demographic variables present; analysis of long-run continuous change, not causal
r=R.join(I[['match_method','dc1992','lega1992','pop91']],how='left').join(L.drop(columns='cluster'),how='left');r['logpop91']=np.log(r.pop91);r['new_pct']=r.new_pct;r['retention_pct']=r.retention_pct
formula0='change ~ pre + dc1992 + lega1992 + C(Provincia)';f1=formula0+' + edu_pct_1991 + ceti_medi + autonomi_impr + manif + commute91 + growth81_91 + logpop91';f2=f1+' + retention_pct + new_pct';
cols=['change','pre','dc1992','lega1992','Provincia','edu_pct_1991','ceti_medi','autonomi_impr','manif','commute91','growth81_91','logpop91','retention_pct','new_pct'];
for tag,subset in [('all',r.dropna(subset=cols)),('certain',r[r.match_method.eq('code+population')].dropna(subset=cols))]:
 print('MODELS',tag,len(subset));
 for f in [formula0,f1,f2]:
  m=smf.ols(f,data=subset).fit(cov_type='HC3'); print('r2',m.rsquared,'adj',m.rsquared_adj);print(pd.DataFrame({'b10':m.params*10,'lo':m.conf_int()[0]*10,'hi':m.conf_int()[1]*10}).loc[lambda x:~x.index.str.contains('Provincia|Intercept|logpop')].round(2).to_string())
# corrected rates by focal territories for original referenda
import json,re
D=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',(BASE/'atlante-mosaico10pv.html').read_text(),re.S)[1]);
for g in ['Meratese · 24','Nucleo meratese · 6','Brianza centrale · 31','Vimercatese · 30']:
 s=I.reindex(D['groups'][g]);print('ref',g,[(yr,round(100*s[f'{yr}_NUMVOTINO'].sum()/(s[f'{yr}_NUMVOTINO'].sum()+s[f'{yr}_NUMVOTISI'].sum()),2)) for yr in ['r1974_1','r1981_4','r1981_5']]);
print('retention weighted',L.groupby('cluster')[['n90','ret90_97_post93','n97_post93','new97_panel']].sum().assign(retention_pct=lambda x:100*x.ret90_97_post93/x.n90,new_pct=lambda x:100*x.new97_panel/x.n97_post93).round(2).to_string());
