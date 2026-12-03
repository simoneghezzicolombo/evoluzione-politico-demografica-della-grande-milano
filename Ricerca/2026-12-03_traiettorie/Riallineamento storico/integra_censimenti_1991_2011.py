"""Comparazione censuaria 1991-2011: raccordo conservativo con verifica P1.
Dipendenze: pandas, numpy, xlrd (per XLS 2001). Fonti: ZIP ISTAT 2001/2011,
CSV censimento 1991 e atlante HTML. Non aggrega comuni fusi; lascia NA.
"""
from pathlib import Path
import pandas as pd, numpy as np, zipfile, re, json, unicodedata, io
B=Path(__file__).resolve().parent
atlas_json=next((x/'src'/'dati.json' for x in (B, *B.parents) if (x/'src'/'dati.json').exists()), None)
D=json.loads(atlas_json.read_text()) if atlas_json else json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',(B/'atlante-mosaico10pv.html').read_text(),re.S)[1])
t=pd.DataFrame(D['towns'],columns=D['townColumns']);print(t.columns.tolist()); t=t.rename(columns={'Codice Istat':'code','Comune':'name','Provincia':'province'})
def norm(s):return re.sub(r'[^A-Z0-9]','',unicodedata.normalize('NFKD',str(s).upper()).encode('ascii','ignore').decode())
# 1990/1997 DAIT historical code and name: source for candidate code only; census population must match.
places=[]
for f in ['storico_amministratori_comuni31121990_0.csv','storico_amministratori_comuni31121997.csv']:
 x=pd.read_csv(B/f,sep=';',encoding='latin1',dtype=str,usecols=['CODICE_REGIONE','ISTAT_CODICE_COMUNE','DESCRIZIONE_COMUNE'],keep_default_na=False)
 x=x[x.CODICE_REGIONE.isin(['01','03'])];x['norm']=x.DESCRIZIONE_COMUNE.map(norm);x['historical']=x.ISTAT_CODICE_COMUNE.str.strip().str.zfill(6);places.append(x[['norm','historical']].drop_duplicates())
places=pd.concat(places).drop_duplicates();lookup=places.groupby('norm').historical.agg(set).to_dict()
fields=['P1','P46','P47','P48','P60','P61','P62','P68','P70','P72','P81','P96','P97','P98','P99']
z=zipfile.ZipFile(B/'dati-cpa_2001.zip')
c01=pd.concat([pd.read_excel(io.BytesIO(z.read(next(n for n in z.namelist() if 'R'+r+'_DatiCPA' in n))),sheet_name=0,usecols=['PRO_COM']+fields,engine='xlrd') for r in ['01','03']])
c01['code']=c01.PRO_COM.astype('Int64').astype(str).str.zfill(6);c01=c01.groupby('code')[fields].sum(min_count=1)
z=zipfile.ZipFile(B/'dati-cpa_2011.zip');f11=['P1','P46','P47','P48','P60','P61','P62','P128','P137','P138'];c11=pd.concat([pd.read_csv(z.open('Sezioni di Censimento/R'+r+'_indicatori_2011_sezioni.csv'),sep=';',encoding='latin1',usecols=['PROCOM','COMUNE']+f11,dtype={'PROCOM':str}) for r in ['01','03']]);c11['code']=c11.PROCOM.str.zfill(6);places11=c11[['code','COMUNE']].drop_duplicates();places11['norm']=places11.COMUNE.map(norm);lookup11=places11.groupby('norm').code.agg(set).to_dict();c11=c11.groupby('code')[f11].sum(min_count=1)
c91=pd.read_csv(B/'censimento_1991_lombardia_piemonte_comuni.csv',dtype={'codice_istat_1991':str});c91['code']=c91.codice_istat_1991.str.zfill(6);c91=c91.set_index('code')
prior=pd.read_csv(B/'mosaico1991_esteso_traiettorie.csv',dtype={'code':str,'oldcode':str});prior['code']=prior.code.str.zfill(6);prior=prior.set_index('code');
# Atlas census populations are explicitly on current geography.
print('census cols',[x for x in t.columns if 'cens' in str(x).lower()])
rows=[]
for r in t[['code','name','province']].itertuples(index=False):
 a={'code':r.code,'name':r.name,'province':r.province}; n=norm(r.name)
 for y,c,ls in [(1991,c91,lookup),(2001,c01,lookup),(2011,c11,lookup11)]:
  pop=prior.loc[r.code,'census_pop_'+str(y)] if r.code in prior.index else np.nan
  cand=set(ls.get(n,set()))|{r.code}
  # 1991 oldcode from provisional linkage is not accepted unless name-code verified by DAIT or current code.
  valid=[k for k in cand if k in c.index and pd.notna(pop) and c.loc[k,'P1']==pop]
  if len(valid)!=1: continue
  k=valid[0];s=c.loc[k];a[f'code_{y}']=k;a[f'pop_{y}']=int(s.P1);a[f'edu_base_{y}']=int(s.P46);a[f'graduate_{y}']=int(s.P47);a[f'diploma_{y}']=int(s.P48);a[f'edu_pct_{y}']=100*(s.P47+s.P48)/s.P46 if s.P46>0 else np.nan
  a[f'graduate_pct_{y}']=100*s.P47/s.P46 if s.P46>0 else np.nan
  if y==1991:
   a[f'manufacturing_pct_{y}']=100*s.P74/s.P63 if s.P63>0 else np.nan;a[f'service_pct_{y}']=100*sum(s[f'P{i}'] for i in range(76,84))/s.P63 if s.P63>0 else np.nan
   a[f'selfemployed_pct_{y}']=100*sum(s[f'P{i}'] for i in range(96,99))/sum(s[f'P{i}'] for i in [96,97,98,101]) if sum(s[f'P{i}'] for i in [96,97,98,101])>0 else np.nan
  if y==2001:
   a[f'manufacturing_pct_{y}']=100*s.P70/s.P61 if s.P61>0 else np.nan;a[f'service_pct_{y}']=100*s.P81/s.P61 if s.P61>0 else np.nan;a[f'selfemployed_pct_{y}']=100*sum(s[f'P{i}'] for i in range(96,99))/s.P61 if s.P61>0 else np.nan
 rows.append(a)
out=pd.DataFrame(rows);out.to_csv(B/'mosaico_censimenti_1991_2011.csv',index=False);print(out.filter(regex='^code_').notna().sum());print('complete',out[['code_1991','code_2001','code_2011']].notna().all(axis=1).sum());
groups={k:v for k,v in D['groups'].items() if k in ['Meratese · 24','Nucleo meratese · 6','Brianza centrale · 31','Vimercatese · 30']};groups['Olgiate Molgora']=['097058'];groups['Dieci province']=t.code.tolist()
res=[]
for g,codes in groups.items():
 s=out[out.code.isin(codes)];c=s[s[['code_1991','code_2001','code_2011']].notna().all(axis=1)];d={'territorio':g,'comuni':len(c),'totale':len(codes)};d.update(c.filter(regex='^(edu_pct|graduate_pct|manufacturing_pct|service_pct|selfemployed_pct)').mean().to_dict());res.append(d)
r=pd.DataFrame(res);r.to_csv(B/'mosaico_censimenti_riepilogo_1991_2011.csv',index=False);print(r.round(2).to_string(index=False));
p=B/'mosaico1991_con_elite_1990_1997.csv'
if p.exists():
 d=pd.read_csv(p,dtype={'code':str});d['code']=d.code.str.zfill(6);d.merge(out.drop(columns=['name','province']),on='code',how='left',validate='1:1').to_csv(B/'mosaico_con_elite_e_censimenti.csv',index=False)
