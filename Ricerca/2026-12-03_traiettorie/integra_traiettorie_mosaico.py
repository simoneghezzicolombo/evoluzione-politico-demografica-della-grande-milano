"""Enrich the existing exploratory dataset from atlas data; no imputation.
Run in the directory containing the atlas and previous integrated CSV.
Pilot municipal election records are transcribed from Tuttitalia (not verified with DAIT).
"""
from pathlib import Path
import pandas as pd, numpy as np, json, re
P=Path(__file__).resolve().parent
D=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',(P/'atlante-mosaico10pv.html').read_text(),re.S)[1])
b=pd.read_csv(P/'mosaico1991_referendum_1974_1981.csv',dtype={'code':str,'oldcode':str})
t=pd.DataFrame(D['towns'],columns=D['townColumns']);t=t.rename(columns={'Codice Istat':'code','Comune':'name','Provincia':'province'})
assert t.code.is_unique and b.code.is_unique and set(t.code)==set(b.code)
x=t[['code']].copy()
for y in [1951,1961,1971,1981,1991,2001,2011]:
 x[f'census_pop_{y}']=t[f'Residenti al censimento {y}']
for a,z in [(1951,1961),(1961,1971),(1971,1981),(1981,1991),(1991,2001),(2001,2011),(1971,1991),(1991,2011)]:
 x[f'pop_change_pct_{a}_{z}']=100*(x[f'census_pop_{z}']/x[f'census_pop_{a}'].replace(0,np.nan)-1)
for y in [1991,2001,2011]:x[f'work_commute_milan_pct_{y}']=t[f'Verso Milano per lavoro (%) {y}']
x['work_commute_milan_pct_2021']=t['% diretti a Milano fra quelli fuori comune']
for a,z in [(1991,2001),(2001,2011),(1991,2011),(2011,2021)]:x[f'work_commute_milan_change_pp_{a}_{z}']=x[f'work_commute_milan_pct_{z}']-x[f'work_commute_milan_pct_{a}']
for k,v in {'mig_internal_net_2021':'Saldo migratorio interno 2021','mig_internal_net_per1000_2021':'Saldo interno 2021 per mille','mig_italian_graduates_net_2021':'Saldo migratorio interno laureati italiani 2021','mig_italian_graduates_net_per1000_2021':'Saldo laureati italiani 2021 per mille','mig_arrivals_from_own_capital_2021':'Iscritti dal proprio capoluogo 2021','mig_arrivals_from_milan_per1000_2021':'Da Milano 2021 per mille','road_minutes_milan':'Minuti stradali verso Milano'}.items():x[k]=t[v]
# Directly transcribed public election results, selected pilot only; preserve label and no inference about civic alignment.
records={
'Olgiate Molgora':('https://www.tuttitalia.it/lombardia/90-olgiate-molgora/storico-elezioni-comunali/',[(1993,'Gabriele Mandelli','Lega Lomb-Lega Nord'),(1997,'Renato Sala','Centrosinistra (Liste Civiche)'),(2001,'Alessandro Brambilla','Centrosinistra (Liste Civiche)'),(2006,'Alessandro Brambilla',"L’Ulivo")]),
'Merate':('https://www.tuttitalia.it/lombardia/12-merate/storico-elezioni-comunali/',[(1995,'Dario Luigi Perego','Coalizione di Centro'),(1999,'Dario Luigi Perego','Coalizione di Centro'),(2004,'Giovanni Battista Albani','Lista civica')]),
'Vimercate':('https://www.tuttitalia.it/lombardia/33-vimercate/storico-elezioni-comunali/',[(1993,'Andrea Flumiani','Lega Lomb-Lega Nord'),(1997,'Enrico Brambilla','Lista civica'),(2001,'Enrico Brambilla','Centrosinistra (Liste Civiche)'),(2006,'Paolo Brambilla','Centrosinistra (Liste Civiche)')]),
'Seregno':('https://www.tuttitalia.it/lombardia/28-seregno/storico-elezioni-comunali/',[(1993,'Evita Bovolato','Lega Lomb-Lega Nord'),(1995,'Gianluigi Perego','Lista civica'),(2000,'Gianluigi Perego','Lista civica'),(2005,'Giacinto Mariani','Centrodestra (Liste Civiche)')])}
rows=[]
for town,(url,rs) in records.items():
 code=t.loc[t.name.eq(town),'code'].item()
 for y,n,label in rs:rows.append(dict(code=code,name=town,election_year=y,elected_mayor=n,list_label=label,source_url=url,verification='secondary source; DAIT verification pending'))
pilot=pd.DataFrame(rows);pilot.to_csv(P/'mosaico_amministrative_pilota.csv',index=False)
first=pilot.sort_values('election_year').drop_duplicates('code').rename(columns={'election_year':'pilot_first_election_year','elected_mayor':'pilot_first_elected_mayor','list_label':'pilot_first_list_label','source_url':'pilot_source_url'})
x=x.merge(first[['code','pilot_first_election_year','pilot_first_elected_mayor','pilot_first_list_label','pilot_source_url']],on='code',how='left',validate='one_to_one')
last=pilot[pilot.election_year.le(2001)].sort_values('election_year').drop_duplicates('code',keep='last').rename(columns={'election_year':'pilot_last_election_by2001_year','list_label':'pilot_last_list_by2001'})
x=x.merge(last[['code','pilot_last_election_by2001_year','pilot_last_list_by2001']],on='code',how='left',validate='one_to_one')
out=b.merge(x,on='code',how='left',validate='one_to_one');out.to_csv(P/'mosaico1991_esteso_traiettorie.csv',index=False)
cols=['pop_change_pct_1971_1981','pop_change_pct_1981_1991','pop_change_pct_1991_2001','pop_change_pct_2001_2011','work_commute_milan_pct_1991','work_commute_milan_pct_2001','work_commute_milan_pct_2011','work_commute_milan_pct_2021','mig_internal_net_per1000_2021','mig_italian_graduates_net_per1000_2021']
summary=[]
for g in ['Brianza centrale · 31','Vimercatese · 30','Meratese · 24','Nucleo meratese · 6','Olgiate Molgora','Dieci province']:
 s=out if g=='Dieci province' else out[out.name.eq(g)] if g=='Olgiate Molgora' else out[out.code.isin(D['groups'][g])]
 for c in cols: summary.append(dict(group=g,indicator=c,n=s[c].count(),mean=s[c].mean(),total=len(s)))
s=pd.DataFrame(summary);s.to_csv(P/'mosaico_traiettorie_riepilogo.csv',index=False)
print('original, new, added:',b.shape,out.shape,len(out.columns)-len(b.columns));print(s.pivot(index='group',columns='indicator',values='mean').round(2).to_string());print(x.notna().sum().to_string())
