from pathlib import Path
import json
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

here = Path(__file__).resolve().parent
research = here.parent
elections = pd.read_csv(research / '2026-12-03_traiettorie/analisi_traiettorie/comuni_traiettorie.csv', dtype={'codice_istat': str}).rename(columns={'codice_istat': 'istat'})
base = research / '2026-12-03_cattolicesimo/risultati'
panel = pd.read_csv(base / 'pannello-comunale.csv', dtype={'istat2026': str}).rename(columns={'istat2026': 'istat'})
for frame in (elections, panel):
    frame['istat'] = frame.istat.str.zfill(6)
perimeters = json.loads((research.parent / 'Basi di lavoro/Amministratori locali/perimetri.json').read_text(encoding='utf-8-sig'))
profile = ['etico_media_pp', 'dc_media_1972_1987', 'autonomi', 'impiegati', 'manif_residenti', 'quota_popolari_1994', 'quota_lega_1994', 'quota_forza_italia_1994']
data = elections.merge(panel[['istat', *profile]], on='istat', how='left', validate='one_to_one')
years = [1987, 1992, 1994, 1996, 2001, 2022]
scores = [f'camera_rel_{year}' for year in years]
data['var_92_94'] = data.camera_rel_1994 - data.camera_rel_1992
data['var_94_01'] = data.camera_rel_2001 - data.camera_rel_1994
data['completo'] = data.n_camera.eq(19)
groups = {f'Cluster {int(c)}': data.cluster.eq(c) for c in sorted(data.cluster.dropna().unique())}
for name, towns in perimeters.items():
    missing = set(towns) - set(data.Comune)
    if missing:
        print(name, 'comuni assenti', sorted(missing))
    groups[name] = data.Comune.isin(towns)
    data[name] = groups[name]

def summarize(frame):
    result = {'n': len(frame), 'n_completi': int(frame.completo.sum())}
    result.update({f'n_cluster_{c}': int(frame.cluster.eq(c).sum()) for c in range(1, 5)})
    for column in [*scores, *profile, 'var_92_94', 'var_94_01']:
        result[column] = frame[column].mean()
        result[f'n_{column}'] = int(frame[column].count())
    return result

summary = pd.DataFrame([{'gruppo': name, **summarize(data[mask])} for name, mask in groups.items()])
summary.to_csv(here / 'confronti.csv', index=False, float_format='%.4f')

# Induced graph on cluster 2, using the existing municipal adjacency table.
cluster = data[data.cluster.eq(2)].copy().reset_index(drop=True)
edges = pd.read_csv(base / 'contiguita-100m.csv', dtype=str)
positions = {code: i for i, code in enumerate(cluster.istat)}
left = edges.comune_a.map(positions)
right = edges.comune_b.map(positions)
valid = left.notna() & right.notna()
graph = coo_matrix(([1] * int(valid.sum()), (left[valid].astype(int), right[valid].astype(int))), shape=(len(cluster), len(cluster)))
_, cluster['componente'] = connected_components(graph, directed=False)
components = [{'componente': key, 'province': ', '.join(sorted(set(frame.Provincia))), 'comuni': ' | '.join(sorted(frame.Comune)), **summarize(frame)} for key, frame in cluster.groupby('componente')]
pd.DataFrame(components).sort_values(['n', 'componente'], ascending=[False, True]).to_csv(here / 'componenti.csv', index=False, float_format='%.4f')
data = data.merge(cluster[['istat', 'componente']], on='istat', how='left', validate='one_to_one')
data[['istat', 'Comune', 'Provincia', 'cluster', 'completo', 'componente', *perimeters, *scores, 'var_92_94', 'var_94_01', *profile]].to_csv(here / 'comuni.csv', index=False, float_format='%.4f')
print(summary[['gruppo', 'n', 'n_cluster_2', *scores, 'var_94_01']].round(1).to_string(index=False))
