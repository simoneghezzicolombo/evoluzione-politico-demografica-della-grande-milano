from pathlib import Path
import json

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

here = Path(__file__).resolve().parent
repo = here.parent.parent
atlas = json.loads((repo / 'src/dati.json').read_text(encoding='utf-8'))
codes = [town[0] for town in atlas['towns']]
names = pd.Series({town[0]: town[1] for town in atlas['towns']})
camera = pd.DataFrame({
    date['year']: pd.Series({codes[int(i)]: value - atlas['orientation'][date['key']]['province']
                             for i, value in atlas['orientation'][date['key']]['towns'].items()})
    for date in atlas['dates'] if date['family'] == 'camera'
}).dropna()
features = pd.DataFrame({
    'base_1983_1992': camera.loc[:, 1983:1992].mean(axis=1),
    'salto_1992_1994': camera[1994] - camera[1992],
    'consolidamento_1994_2001': camera[2001] - camera[1994],
})
split = features.drop(columns='consolidamento_1994_2001').assign(
    **{'variazione_1994_1996': camera[1996]-camera[1994], 'variazione_1996_2001': camera[2001]-camera[1996]})
# Each of the two subperiods receives half the total weight of the consolidation phase.
train = pd.DataFrame(StandardScaler().fit_transform(features), index=features.index, columns=features.columns)
split_scaled = pd.DataFrame(StandardScaler().fit_transform(split), index=split.index, columns=split.columns)
split_scaled.iloc[:, 2:] /= 2 ** .5
samples = {'storia': camera, 'svolta': train, 'svolta_con_1996': split_scaled}

def fit(frame, k):
    return KMeans(n_clusters=k, n_init=25, random_state=42).fit(frame)

fits, diagnostics = {}, []
with threadpool_limits(limits=1):
    for name, matrix in samples.items():
        for k in range(2, 7):
            model = fit(matrix, k)
            full = model.labels_
            stability = []
            for seed in range(20):
                sample = matrix.sample(frac=.8, random_state=seed)
                stability.append(adjusted_rand_score(full, fit(sample, k).predict(matrix)))
            fits[name, k] = pd.Series(full, index=matrix.index)
            diagnostics.append({'specifica':name,'k':k,'silhouette':silhouette_score(matrix,full),
                                'ari_ricampionamento_medio':sum(stability)/len(stability)})
profile = features.join(camera[[1992,1994,1996,2001,2006,2008,2013,2018,2022]])
profile['media_2006_2022'] = camera.loc[:,2006:].mean(axis=1)
membership = pd.DataFrame(index=camera.index)
tables=[]
for spec,k in [('storia',2),('storia',4),('svolta',2),('svolta',3),('svolta',4),('svolta_con_1996',4)]:
    groups = fits[spec,k]
    ordering = 'base_1983_1992' if spec == 'storia' else 'salto_1992_1994'
    order = profile.groupby(groups).mean().sort_values(ordering).index
    group = groups.map({cluster: i for i,cluster in enumerate(order,1)})
    membership[f'{spec}_{k}']=group
    table = profile.groupby(group).mean()
    table['comuni'] = group.value_counts()
    table['quota_sopra_rif_2022'] = camera[2022].gt(0).groupby(group).mean()
    table['mediana_2022'] = camera[2022].groupby(group).median()
    tables.append(table.assign(specifica=spec, k=k, gruppo=table.index))
print(pd.DataFrame(diagnostics).round(3).to_string(index=False))
all_profiles=pd.concat(tables)
print(all_profiles[['specifica','k','gruppo','comuni','base_1983_1992','salto_1992_1994',
                    'consolidamento_1994_2001',2001,2022,'quota_sopra_rif_2022']].round(2).to_string(index=False))
print(membership.join(names.rename('comune')).loc[lambda t:t.comune.isin(['Vimercate','Ornago','Merate','Olgiate Molgora','Milano','Agrate Brianza','Gorgonzola','Cernusco sul Naviglio','Monza'])].to_string())
print('ARI tra profili a quattro, con e senza 1996:',adjusted_rand_score(membership.svolta_4,membership.svolta_con_1996_4))
print('ARI storia vs svolta (4):',adjusted_rand_score(membership.storia_4,membership.svolta_4))
pd.DataFrame(diagnostics).to_csv(here/'diagnostica-cluster-rivisti.csv',index=False,float_format='%.6f')
all_profiles.to_csv(here/'profili-svolta-rivisti.csv',index=False,float_format='%.6f')
membership.join(names.rename('comune')).to_csv(here/'assegnazioni-svolta-riviste.csv',index_label='istat')
