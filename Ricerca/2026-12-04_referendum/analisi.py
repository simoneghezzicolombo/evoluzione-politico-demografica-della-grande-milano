from pathlib import Path
import pandas as pd
import json,re
import os
out = Path(__file__).resolve().parent
os.chdir(out.parent.parent)
d=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',Path('index.html').read_text(encoding='utf-8-sig'),re.S)[1])
towns=pd.DataFrame(d['towns'],columns=d['townColumns'])
r=pd.read_csv('Basi di lavoro/Mosaico10PV/referendum-2016-2025-2026.csv',sep=';',dtype={'Codice Istat':str})
a=r.query('anno == 2025 and quesito == 5').set_index('Codice Istat')
b=r.query('anno == 2026 and quesito == 1').set_index('Codice Istat')
names=['Milano','Monza','Vimercate','Merate','Olgiate Molgora','Busto Arsizio','Seregno']
memb={name:towns.loc[towns.Comune.eq(name),'Codice Istat'].to_list() for name in names}
memb.update({k:v for k,v in d['groups'].items() if k.startswith(('Meratese','Brianza centrale','Nucleo meratese','Vimercatese','Asse'))})
memb['Dieci province']=towns['Codice Istat'].to_list()
def summarize(codes):
    x,y=a.reindex(codes),b.reindex(codes)
    return {'aff25':100*x.votanti.sum()/x.elettori.sum(), 'aff26':100*y.votanti.sum()/y.elettori.sum(),
            'no26':100*y.no.sum()/(y.no.sum()+y.si.sum()), 'maggioranze_no':(y.no>y.si).sum(),
            'n26':y.no.count(),'no_elettori26':100*y.no.sum()/y.elettori.sum()}
g = pd.DataFrame({name:summarize(codes) for name,codes in memb.items()}).T
g.to_csv(out / 'territori.csv', float_format='%.4f')
# Reproduce the original 2024 comparison after the atlas adopts a revised saldo.
source = Path('Basi di lavoro/Mosaico10PV')
classification = pd.read_csv(source/'classificazione-saldo-storico.csv', sep=';')
classification.columns = ['elezione','lista','segno']
vote = pd.read_csv(source/'voti-di-lista-1946-2024.csv', sep=';', dtype={'Codice Istat':str})
vote = vote[vote.elezione.eq('europee_2024')].merge(classification, validate='many_to_one')
vote['netto'] = vote.voti * vote.segno
totals = vote.groupby('Codice Istat')[['voti','netto']].sum()
ori = 100 * totals.netto / totals.voti
c=pd.concat({'aff25':100*a.votanti/a.elettori,'aff26':100*b.votanti/b.elettori,'no26':100*b.no/(b.si+b.no),'saldo24':ori},axis=1).dropna()
c.corr(method='spearman').to_csv(out / 'correlazioni.csv', float_format='%.4f')
