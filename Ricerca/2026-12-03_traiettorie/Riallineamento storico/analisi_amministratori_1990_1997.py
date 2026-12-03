"""Mosaico10PV: link exact within same municipality, no personal identifiers exported.
Run in directory containing atlante-mosaico10pv.html and three DAIT CSVs.
Outputs communal counts and territorial summaries; historical mergers excluded.
"""
from pathlib import Path
import pandas as pd, numpy as np, re, json, unicodedata
from collections import Counter
BASE=Path(__file__).resolve().parent
atlas_json=next((x/'src'/'dati.json' for x in (BASE, *BASE.parents) if (x/'src'/'dati.json').exists()), None)
D=json.loads(atlas_json.read_text()) if atlas_json else json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',(BASE/'atlante-mosaico10pv.html').read_text(),re.S)[1])
t=pd.DataFrame(D['towns'],columns=D['townColumns']).iloc[:,:3].set_axis(['code','name','province'],axis=1)
def norm(s):
 return re.sub(r'[^A-Z0-9]','',unicodedata.normalize('NFKD',str(s).upper()).encode('ascii','ignore').decode())
t['norm']=t.name.map(norm)
files={1990:'storico_amministratori_comuni31121990_0.csv',1995:'storico_amministratori_comuni31121995_0.csv',1997:'storico_amministratori_comuni31121997.csv'}
fields=['CODICE_REGIONE','ISTAT_CODICE_COMUNE','DESCRIZIONE_COMUNE','NOME','COGNOME','DATA_NASCITA','PARTITO_LISTA_COALIZIONE','DESCRIZIONE_CARICA']
def classify(s):
 s=s.strip().upper()
 if s=='DC':return 'DC'
 if s in {'P.POPOLARE ITALIANO','PART.POPOLARE ITALIANO','PPI (POP)','POPOLARI','TENDENTI PARTITO POPOLARE ITALIANO','PPI'}:return 'popolare'
 if s in {'CENTRO'}:return 'centro_non_specificato'
 if s.startswith('LEGA '):return 'lega'
 if s in {'CEN-SIN(LS.CIVICHE)','PDS','T.PDS','SINISTRA','RIFONDAZIONE COMUNISTA',"L'ULIVO",'PROGRESSISTI (1994)','VERDI','ALL.PROGRESSISTA','ALLEANZA DEMOCRATICA','UNIONE DEMOCRATICA','LA RETE-MOV.DEM.','IND.SIN.'}:return 'sinistra_centrosinistra'
 if s in {'CEN-DES(LS.CIVICHE)','FORZA ITALIA','ALLEANZA NAZIONALE','ALLEANZA NAZ.','FI-CCD','CCD','CDU','CCD-CDU','FI-CDU',"POLO PER LE LIBERTA'",'FORZA IT-CCD-ALL.NAZ','DESTRA','MSI-DN'}:return 'destra_centrodestra'
 if s in {'LISTA CIVICA','IND',''}:return 'civica_ind_non_nota'
 return 'altro_non_classificato'
frames={};maps={};coverage={}
for year,f in files.items():
 x=pd.read_csv(BASE/f,sep=';',encoding='latin1',dtype=str,usecols=fields,keep_default_na=False)
 x=x[x.CODICE_REGIONE.isin(['01','03'])].copy()
 x['historic_code']=x.ISTAT_CODICE_COMUNE.str.strip().str.zfill(6);x['norm']=x.DESCRIZIONE_COMUNE.map(norm)
 places=x[['historic_code','norm']].drop_duplicates(); counts=places.groupby('norm').historic_code.nunique(); unique=places[places.norm.map(counts).eq(1)].set_index('norm').historic_code
 # exact historic code + normalized name, otherwise uniquely named in both source and target
 exact=set(zip(places.historic_code,places.norm)); tc=t.norm.value_counts()
 mapping={r.code:(r.code if (r.code,r.norm) in exact else unique.get(r.norm) if tc[r.norm]==1 else None) for r in t.itertuples()}
 inv={v:k for k,v in mapping.items() if v is not None};assert len(inv)==sum(v is not None for v in mapping.values())
 maps[year]=mapping; x['code']=x.historic_code.map(inv);x=x[x.code.notna()].copy();coverage[year]=x.code.nunique()
 x['birth']=pd.to_datetime(x.DATA_NASCITA,format='%d/%m/%Y',errors='coerce');x['namekey']=x.NOME.map(norm)+'|'+x.COGNOME.map(norm)
 x['valid_id']=x.birth.notna()&x.NOME.str.strip().ne('')&x.COGNOME.str.strip().ne('');x['category']=x.PARTITO_LISTA_COALIZIONE.map(classify)
 # deduplicate office rows. Multi-label records are not assigned an orientation.
 z=x[x.valid_id].groupby(['code','namekey','birth']).agg(category=('category',lambda a: a.iloc[0] if a.nunique()==1 else 'ambiguo'),is_mayor=('DESCRIZIONE_CARICA',lambda a:a.str.strip().eq('Sindaco').any())).reset_index()
 frames[year]=z
 print(year,'municipalities',coverage[year],'rows',len(x),'unique complete identities',len(z),'invalid rows',(~x.valid_id).sum())
print('all matched',sum(all(maps[y][c] is not None for y in files) for c in t.code))
base=frames[1990]; base=base[base.category.eq('DC')].copy();keys=['code','namekey','birth'];cats=['DC','popolare','centro_non_specificato','lega','sinistra_centrosinistra','destra_centrodestra','civica_ind_non_nota','altro_non_classificato','ambiguo','non_osservato']
for y in [1995,1997]:
 base=base.merge(frames[y][keys+['category']].rename(columns={'category':f'dest{y}'}),on=keys,how='left',validate='1:1');base[f'dest{y}']=base[f'dest{y}'].fillna('non_osservato')
rows=[]
for r in t.itertuples():
 a={'code':r.code,'name':r.name,'province':r.province};sel=base[base.code.eq(r.code)];a['dc1990_n']=len(sel) if maps[1990][r.code] is not None else np.nan
 for y in [1995,1997]:
  ok=maps[1990][r.code] is not None and maps[y][r.code] is not None;a[f'coverage_{y}']=int(ok)
  for c in cats:a[f'dc90_{y}_{c}']=int(sel[f'dest{y}'].eq(c).sum()) if ok else np.nan
  a[f'dc90_{y}_retained']=int(sel[f'dest{y}'].ne('non_osservato').sum()) if ok else np.nan
 rows.append(a)
out=pd.DataFrame(rows);out.to_csv(BASE/'mosaico_elite_comunali_1990_1997.csv',index=False)
res=[]
groups={k:v for k,v in D['groups'].items() if k in ['Meratese · 24','Nucleo meratese · 6','Brianza centrale · 31','Vimercatese · 30','Vimercatese · 3']};groups['Olgiate Molgora']=['097058'];groups['Dieci province']=t.code.tolist()
for g,codes in groups.items():
 for y in [1995,1997]:
  s=out[out.code.isin(codes)&out[f'coverage_{y}'].eq(1)];tot=int(s.dc1990_n.sum());ret=int(s[f'dc90_{y}_retained'].sum());row={'territorio':g,'anno':y,'comuni_coperti':len(s),'comuni_totali':len(codes),'dc1990_n':tot,'ritrovati':ret}
  for c in cats:row[c]=int(s[f'dc90_{y}_{c}'].sum())
  res.append(row)
s=pd.DataFrame(res);s.to_csv(BASE/'mosaico_elite_riepilogo_1990_1997.csv',index=False);print(s.to_string(index=False))
# Merge counts only, leave original file unchanged.
p=BASE/'mosaico1991_esteso_traiettorie.csv'
if p.exists():
 prior=pd.read_csv(p,dtype={'code':str});prior['code']=prior.code.str.zfill(6);prior.merge(out.drop(columns=['name','province']),on='code',how='left',validate='1:1').to_csv(BASE/'mosaico1991_con_elite_1990_1997.csv',index=False)
