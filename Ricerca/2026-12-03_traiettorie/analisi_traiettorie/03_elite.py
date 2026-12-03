import os
import pandas as pd,numpy as np,re,unicodedata,json
from pathlib import Path
BASE=Path(os.environ.get('MOSAICO_DATA',Path(__file__).resolve().parent.parent));out=BASE/'analisi_traiettorie';R=pd.read_csv(out/'comuni_traiettorie.csv',dtype={'codice_istat':str}).set_index('codice_istat'); lab=R.cluster
# Reuse documented geographic matching (exact code+name; unique normalized name otherwise).
def norm(s):return re.sub(r'[^A-Z0-9]','',unicodedata.normalize('NFKD',str(s).upper()).encode('ascii','ignore').decode())
t=R.reset_index().rename(columns={'codice_istat':'code','Comune':'name','Provincia':'province'});t['norm']=t.name.map(norm)
files={1990:'storico_amministratori_comuni31121990_0.csv',1995:'storico_amministratori_comuni31121995_0.csv',1997:'storico_amministratori_comuni31121997.csv'}
fields=['CODICE_REGIONE','ISTAT_CODICE_COMUNE','DESCRIZIONE_COMUNE','NOME','COGNOME','DATA_NASCITA','PARTITO_LISTA_COALIZIONE','DESCRIZIONE_CARICA','DATA_ELEZIONE','SESSO','TITOLO_DI_STUDIO','PROFESSIONE']
frames={};coverage={}
for year,f in files.items():
 x=pd.read_csv(BASE/f,sep=';',encoding='latin1',dtype=str,usecols=fields,keep_default_na=False)
 x=x[x.CODICE_REGIONE.isin(['01','03'])].copy();x['historic_code']=x.ISTAT_CODICE_COMUNE.str.strip().str.zfill(6);x['norm']=x.DESCRIZIONE_COMUNE.map(norm)
 places=x[['historic_code','norm']].drop_duplicates(); counts=places.groupby('norm').historic_code.nunique(); unique=places[places.norm.map(counts).eq(1)].set_index('norm').historic_code;exact=set(zip(places.historic_code,places.norm)); tc=t.norm.value_counts()
 mapping={r.code:(r.code if (r.code,r.norm) in exact else unique.get(r.norm) if tc[r.norm]==1 else None) for r in t.itertuples()};inv={v:k for k,v in mapping.items() if v is not None};assert len(inv)==sum(v is not None for v in mapping.values());x['code']=x.historic_code.map(inv);x=x[x.code.notna()].copy();coverage[year]=set(x.code)
 x['birth']=pd.to_datetime(x.DATA_NASCITA,format='%d/%m/%Y',errors='coerce');x['namekey']=x.NOME.map(norm)+'|'+x.COGNOME.map(norm);x['valid_id']=x.birth.notna()&x.NOME.str.strip().ne('')&x.COGNOME.str.strip().ne('');x['party']=x.PARTITO_LISTA_COALIZIONE.str.strip().str.upper();x['sex']=x.SESSO.str.strip().str.upper();x['election_year']=pd.to_datetime(x.DATA_ELEZIONE,format='%d/%m/%Y',errors='coerce').dt.year
 def uniq(a):return a.iloc[0] if a.nunique()==1 else 'AMBIGUO'
 z=x[x.valid_id].groupby(['code','namekey','birth']).agg(party=('party',uniq),sex=('sex',uniq),election_year=('election_year','max'),is_mayor=('DESCRIZIONE_CARICA',lambda a:a.str.strip().str.upper().eq('SINDACO').any())).reset_index();z['age']=year-z.birth.dt.year;frames[year]=z
 print(year,len(coverage[year]),len(x),len(z),'invalid',(~x.valid_id).sum(),'election year',z.election_year.describe().to_dict(),'sex',z.sex.value_counts().head(5).to_dict(),'parties',z.party.value_counts().head(25).to_dict())
common=set.intersection(*coverage.values()); keys=['code','namekey','birth'];a=frames[1990];b=frames[1995];c=frames[1997];a=a[a.code.isin(common)];b=b[b.code.isin(common)];c=c[c.code.isin(common)];a=a.merge(c[keys+['party','election_year']].rename(columns={'party':'party97','election_year':'election97'}),on=keys,how='left',validate='1:1');a['retained']=a.party97.notna();a['post93']=a.retained&a.election97.ge(1993);a['dc']=a.party.eq('DC');a['left_old']=a.party.isin(['PCI','PSI','PSDI','PRI','PLI','MSI-DN','MSI','PDS']) # only exact labels used in matrix below
c=c.merge(a[keys].assign(seen90=True),on=keys,how='left',validate='1:1').merge(b[keys].assign(seen95=True),on=keys,how='left',validate='1:1');c['new_local']=c.seen90.isna()&c.seen95.isna();
# Exclude people observed in other towns in the 10 province dataset from new-in-panel flag.
prior=set(zip(frames[1990].namekey,frames[1990].birth))|set(zip(frames[1995].namekey,frames[1995].birth));c['new_panel']=[(n,d) not in prior for n,d in zip(c.namekey,c.birth)];c['post93']=c.election_year.ge(1993);c['female']=np.where(c.sex.isin(['F','M']),c.sex.eq('F').astype(float),np.nan);c['new_age']=c.age.where(c.new_panel);c['new_female']=c.female.where(c.new_panel)
# only 1997 officials elected from 1993; clearly define denominator
r=a.groupby('code').agg(n90=('party','size'),ret90_97=('retained','sum'),ret90_97_post93=('post93','sum'));r=r.join(c[c.post93].groupby('code').agg(n97_post93=('party','size'),new97_panel=('new_panel','sum'),new97_local=('new_local','sum'),age97=('age','mean'),new_age97=('new_age','mean'),female97=('female','mean'),new_female97=('new_female','mean')));r['retention_pct']=100*r.ret90_97_post93/r.n90;r['new_pct']=100*r.new97_panel/r.n97_post93;r['cluster']=lab;r.to_csv(out/'indicatori_elite_1990_1997.csv',index_label='codice_istat');print('common',len(common),'classified',r.cluster.notna().sum());print('elite by clusters weighted',r.groupby('cluster')[['n90','ret90_97','ret90_97_post93','n97_post93','new97_panel']].sum().to_string());print('elite mean',r.groupby('cluster')[['retention_pct','new_pct','age97','new_age97','female97','new_female97']].agg(['mean','count']).round(2).to_string())
# all major exact prior labels, no infer civics
labels=['DC','PCI','PSI','PSDI','PRI','PLI','MSI-DN','MSI','LEGA NORD','LISTA CIVICA','PDS'];aa=a[a.party.isin(labels)].join(lab.rename('cluster'),on='code');print('exact labels count/retained',aa.groupby('party')[['retained','post93']].agg(['size','sum']).to_string());
print('same targets',r.loc[['097048','097058']].to_string());
# group changes: public aggregate tables only
D=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',(BASE/'atlante-mosaico10pv.html').read_text(),re.S)[1]);groups={k:v for k,v in D['groups'].items() if k in ['Meratese · 24','Nucleo meratese · 6','Brianza centrale · 31','Vimercatese · 30']};print('groups',pd.DataFrame({k:r.reindex(v)[['n90','ret90_97_post93','n97_post93','new97_panel']].sum() for k,v in groups.items()}).T.to_string())
