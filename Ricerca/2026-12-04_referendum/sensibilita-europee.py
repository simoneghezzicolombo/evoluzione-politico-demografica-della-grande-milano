from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
DATA = REPO / 'Basi di lavoro/Mosaico10PV'
results = pd.read_csv(DATA / 'voti-di-lista-1946-2024.csv', sep=';', dtype={'Codice Istat': str})
taxonomy = pd.read_csv(DATA / 'classificazione-saldo-storico.csv', sep=';')
taxonomy.columns = ['elezione', 'lista', 'segno']
revisions = pd.read_csv(HERE.parent / '2026-12-04_grafici-ricodifica/ricodifiche-applicate.csv')
taxonomy = taxonomy.merge(revisions[['elezione', 'lista', 'dopo']], on=['elezione', 'lista'], how='left', validate='one_to_one')
taxonomy['segno'] = taxonomy.dopo.fillna(taxonomy.segno)
keys = {'europee_2019': '+EUROPA - ITALIA IN COMUNE - PDE ITALIA',
        'europee_2024': "STATI UNITI D'EUROPA"}
votes = results[results.elezione.isin(keys)].merge(taxonomy[['elezione', 'lista', 'segno']], on=['elezione','lista'], validate='many_to_one')
assert len(votes) == results.elezione.isin(keys).sum()
europe = votes.lista.eq(votes.elezione.map(keys))
m5s = votes.elezione.eq('europee_2024') & votes.lista.eq('MOVIMENTO 5 STELLE')
assert europe.groupby(votes.elezione).any().all() and (votes.loc[europe|m5s,'segno'] == 0).all()
votes['saldo'] = votes.voti * votes.segno
votes['lista_europeista'] = votes.voti.where(europe, 0)
votes['m5s'] = votes.voti.where(m5s, 0)
metrics = ['voti','saldo','lista_europeista','m5s']
municipal = votes.groupby(['elezione','Codice Istat'])[metrics].sum()
reference = municipal.groupby(level='elezione').sum()
groups = pd.read_csv(HERE.parent / '2026-12-03_cluster/comuni.csv', dtype={'istat':str}).set_index('istat')
controls = pd.read_csv(HERE.parent / '2026-12-04_grafici-ricodifica/serie-confronto.csv')
masks = {'Meratese · 24':groups.Meratese, 'Brianza centrale · 31':groups['Brianza centrale allargata'],
         'Vimercatese · 30':groups.Vimercatese}
codes = {name: flag[flag].index for name, flag in masks.items()}
for name in ['Milano','Monza','Vimercate','Olgiate Molgora','Merate']:
    codes[name] = groups.index[groups.Comune.eq(name)]
for name, n in [('Meratese · 24',24),('Brianza centrale · 31',31),('Vimercatese · 30',30)]:
    assert len(codes[name])==n

summary=[]
for date in keys:
    table = municipal.loc[date]
    ref = reference.loc[date]
    for name, members in codes.items():
        local = table.reindex(members).sum()
        original = 100*(local.saldo/local.voti-ref.saldo/ref.voti)
        added = 100*(local.lista_europeista/local.voti-ref.lista_europeista/ref.voti)
        summary.append({'elezione':date, 'territorio':name, 'scarto_base':original,
                        'scarto_con_lista':original+added,'effetto_scarto':added,
                        'quota_lista_locale':100*local.lista_europeista/local.voti,
                        'quota_lista_dieci_province':100*ref.lista_europeista/ref.voti})
summary=pd.DataFrame(summary)
published = summary.merge(controls[['elezione','gruppo','dopo']],left_on=['elezione','territorio'],right_on=['elezione','gruppo'])
assert (published.scarto_base-published.dopo).abs().max()<1e-5
summary.to_csv(HERE/'sensibilita-liste-liberal-europeiste.csv',index=False,float_format='%.6f')

refvotes = pd.read_csv(DATA / 'referendum-2016-2025-2026.csv',sep=';',dtype={'Codice Istat':str}).set_index('Codice Istat')
a = refvotes.query('anno == 2025 and quesito == 5')
b = refvotes.query('anno == 2026 and quesito == 1')
v = municipal.loc['europee_2024']
model = pd.DataFrame({
    'saldo_rivisto':100*v.saldo/v.voti,
    'con_lista_europeista':100*(v.saldo+v.lista_europeista)/v.voti,
    'con_m5s':100*(v.saldo+v.m5s)/v.voti,
    'con_entrambi':100*(v.saldo+v.lista_europeista+v.m5s)/v.voti,
    'affluenza_25':100*a.votanti/a.elettori,
    'no_26':100*b.no/(b.si+b.no),
}).dropna()
correlations = model.corr(method='spearman').loc[['saldo_rivisto','con_lista_europeista','con_m5s','con_entrambi'],['affluenza_25','no_26']]
correlations['comuni']=len(model)
correlations.to_csv(HERE/'correlazioni-scenari-2024.csv',float_format='%.6f')
print(summary.round(3).to_string(index=False))
print(correlations.round(4).to_string())
base = controls[controls.famiglia.eq('europee')].pivot(index='anno',columns='gruppo',values='dopo')
alt = base.copy()
for row in summary.itertuples():
    if row.territorio in alt.columns:
        alt.loc[int(row.elezione[-4:]),row.territorio] = row.scarto_con_lista
for w in (base,alt):
    m=w['Meratese · 24']
    gap=m-w['Brianza centrale · 31']
    print('pre/post 1979-1989 / 1999-2024', m.loc[1999:].mean()-m.loc[:1989].mean(),
          gap.loc[1999:].mean()-gap.loc[:1989].mean(), 'gap 2019/2024', gap.loc[2019:].to_dict())
