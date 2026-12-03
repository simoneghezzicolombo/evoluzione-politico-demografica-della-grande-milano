# Analisi esplorativa Mosaico10PV, censimento 1991 e riallineamento elettorale.
# Eseguire nella cartella con atlante-mosaico10pv.html e censimento_1991_lombardia_piemonte_comuni.csv.
# Dipendenze: pandas, numpy, statsmodels. Raccordi via popolazione non sono convalidati.
import json,re,pandas as pd,numpy as np
from pathlib import Path
D=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',Path('atlante-mosaico10pv.html').read_text(),re.S)[1]);t=pd.DataFrame(D['towns'],columns=D['townColumns']);t['i']=t.index.astype(str);t=t.rename(columns={'Codice Istat':'code','Comune':'name','Provincia':'province','Residenti al censimento 1991':'pop91','Residenti al censimento 1981':'pop81','Verso Milano per lavoro (%) 1991':'commute91'});c=pd.read_csv('censimento_1991_lombardia_piemonte_comuni.csv',dtype={'codice_istat_1991':str}).set_index('codice_istat_1991');
# exact code and population first; unique population among remaining old municipalities in historical parent provinces, and unique reciprocal candidate
matches={}; methods={}; used=set()
for r in t.itertuples():
 if r.code in c.index and c.loc[r.code,'P1']==r.pop91: matches[r.code]=r.code;methods[r.code]='code+population';used.add(r.code)
parents={'Lecco':['013','016'],'Lodi':['015'],'Monza e Brianza':['015']}
options={}
for r in t.itertuples():
 if r.province not in parents: continue
 poss=c[(c.P1==r.pop91)&c.index.str[:3].isin(parents[r.province])&~c.index.isin(used)].index.tolist();options[r.code]=poss
from collections import Counter
counts=Counter(a for v in options.values() for a in v)
for code,opts in options.items():
 if len(opts)==1 and counts[opts[0]]==1: matches[code]=opts[0];methods[code]='unique population in historical province (provisional)';used.add(opts[0])

import statsmodels.formula.api as smf
# matching only; add same code not exactly pop as sensitivity? no
m=t[['code','name','province','i','pop91','pop81','commute91']].copy();m['oldcode']=m.code.map(matches);m['match_method']=m.code.map(methods);m=m.merge(c,left_on='oldcode',right_index=True,how='left');
for yr in [1987,1992,1994,1996,2001,2022]:
 k=f'camera_{yr}';e=pd.DataFrame.from_dict(D['elections'][k],orient='index',columns=D['electionColumns']);
 for col in ['dc','lega','destre','sinistre','forza_italia','ppi_margherita','destra_nazionale']:
  m[f'{col}{yr}']=m.i.map(e[col]/e.validi*100)
 m[f'saldo{yr}']=m.i.map(D['orientation'][k]['towns']);m[f'validi{yr}']=m.i.map(e.validi)
 m[f'gap{yr}']=m[f'saldo{yr}']-D['orientation'][k]['province']
m['delta']=m.gap1994-m.gap1992;m['growth']=100*(m.pop91/m.pop81-1);m['logpop']=np.log(m.pop91);m['postotal']=m.P96+m.P97+m.P98+m.P101
pairs={'laurea':('P47','P46'),'diploma':('P48','P46'),'manif':('P74','P63'),'autonomi':('P97','postotal'),'imprenditori':('P96','postotal'),'impiegati':('P100','postotal'),'dirigenti':('P99','postotal'),'proprieta':('A8','A2'),'nuove_case':('A16','A2')}
for a,(num,den) in pairs.items():m[a]=100*m[num]/m[den]
m['servizi']=100*m[[f'P{i}' for i in range(76,84)]].sum(axis=1,min_count=8)/m.P63;m['dip_ind']=100*m.P113/m.postotal;m['anziani']=100*(m.P27+m.P28+m.P29)/m.P1;m['istruzione']=m.laurea+m.diploma;m['ceti_medi']=m.impiegati+m.dirigenti;m['autonomi_impr']=m.autonomi+m.imprenditori+100*m.P98/m.postotal;m['disocc']=100*(m.P62+m.P64)/m.P60
v=['laurea','diploma','istruzione','manif','servizi','autonomi_impr','ceti_medi','dip_ind','proprieta','nuove_case','anziani','disocc','commute91','growth','gap1992','gap1994','delta','ppi_margherita1994','sinistre1994','destre1994']
for g in ['Brianza centrale · 31','Vimercatese · 30','Meratese · 24','Nucleo meratese · 6','all','Olgiate']:
 s=m if g=='all' else m[m.name.eq('Olgiate Molgora')] if g=='Olgiate' else m[m.code.isin(D['groups'][g])]; s=s[s.oldcode.notna()]; print(g,len(s),s[v].mean().round(2).to_dict())
# sample fixed, predictors scaled in 10 pp units except logpop
features=['gap1992','dc1992','lega1992','commute91','growth','logpop','istruzione','manif','autonomi_impr','ceti_medi','proprieta','nuove_case','anziani']
q=m.dropna(subset=['delta']+features).copy();print('N',len(q),'exact',q.match_method.eq('code+population').sum());
for f in features:
 if f!='logpop':q[f+'_10']=q[f]/10
base='gap1992_10+dc1992_10+lega1992_10+commute91_10+growth_10+logpop';social='istruzione_10+manif_10+autonomi_impr_10+ceti_medi_10+proprieta_10+nuove_case_10+anziani_10'
for name,form in [('base','delta~'+base),('social','delta~'+base+'+'+social),('FEbase','delta~'+base+'+C(province)'),('FEsocial','delta~'+base+'+'+social+'+C(province)')]:
 fit=smf.ols(form,q).fit(cov_type='HC3'); print(name,fit.nobs,fit.rsquared,fit.rsquared_adj);print(pd.concat([fit.params,fit.conf_int()],axis=1).round(2).to_string())
# holdout brianzoli
codes=set(sum([D['groups'][g] for g in ['Brianza centrale · 31','Vimercatese · 30','Meratese · 24']],[])); train=q[~q.code.isin(codes)]; test=q[q.code.isin(codes)].copy();print('holdout',len(train),len(test));
for name,formula in [('base','delta~'+base+'+C(province)'),('social','delta~'+base+'+'+social+'+C(province)')]:
 fit=smf.ols(formula,train).fit();test['res_'+name]=test.delta-fit.predict(test)
for g in ['Brianza centrale · 31','Vimercatese · 30','Meratese · 24','Nucleo meratese · 6','Olgiate']:
 s=test[test.name.eq('Olgiate Molgora')] if g=='Olgiate' else test[test.code.isin(D['groups'][g])];print('holdout',g,len(s),s[['delta','res_base','res_social']].mean().round(2).to_dict())
# exact code only sensitivity
fit=smf.ols('delta~'+base+'+'+social+'+C(province)',q[q.match_method.eq('code+population')]).fit(cov_type='HC3');print('exact sensitivity',fit.nobs,fit.rsquared);print(pd.concat([fit.params,fit.conf_int()],axis=1).round(2).to_string())
# safe output all raw matching and features
out=m[['code','name','province','oldcode','match_method','pop91','pop81','P1']+v+['dc1992','lega1992']].copy();out.to_csv('mosaico1991_raccordo_esplorativo.csv',index=False)

for g in ['Brianza centrale · 31','Vimercatese · 30','Meratese · 24','Nucleo meratese · 6','Olgiate']:
 s=m[m.name.eq('Olgiate Molgora')] if g=='Olgiate' else m[m.code.isin(D['groups'][g])]; s=s[s.oldcode.notna()]; print(g, s[['dc1992','lega1992','ppi_margherita1994','sinistre1994','destre1994','forza_italia1994','lega1994','sinistre1996','ppi_margherita1996','sinistre2001','ppi_margherita2001']].mean().round(2).to_dict())
# separate PPI outcome and non-popolare left outcomes; PPI is not in left 1994.
features=['gap1992','dc1992','lega1992','commute91','growth','logpop','istruzione','manif','autonomi_impr','ceti_medi','proprieta','nuove_case','anziani']
q=m.dropna(subset=['delta']+features).copy();
for f in features:
 if f!='logpop':q[f+'_10']=q[f]/10
base='gap1992_10+dc1992_10+lega1992_10+commute91_10+growth_10+logpop';social='istruzione_10+manif_10+autonomi_impr_10+ceti_medi_10+proprieta_10+nuove_case_10+anziani_10'
for outcome in ['ppi_margherita1994','sinistre1994','destre1994']:
 fit=smf.ols(outcome+'~'+base+'+'+social+'+C(province)',q).fit(cov_type='HC3'); print(outcome,fit.nobs,fit.rsquared); print(pd.concat([fit.params,fit.conf_int()],axis=1).loc[['dc1992_10','lega1992_10','commute91_10','istruzione_10','manif_10','ceti_medi_10','autonomi_impr_10','anziani_10']].round(2).to_string())
