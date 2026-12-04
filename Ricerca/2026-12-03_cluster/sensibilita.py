"""Sensitivity of the original labels and the electoral transition."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from threadpoolctl import threadpool_limits

folder = Path(__file__).resolve().parent
research = folder.parent
data = pd.read_csv(research / '2026-12-03_traiettorie/analisi_traiettorie/comuni_traiettorie.csv',
                   dtype={'codice_istat': str}).set_index('codice_istat')
panel = pd.read_csv(research / '2026-12-03_cattolicesimo/risultati/pannello-comunale.csv',
                    dtype={'istat2026': str}).set_index('istat2026')
data.index = data.index.str.zfill(6)
panel.index = panel.index.str.zfill(6)
camera = data.filter(regex=r'^camera_rel_').rename(columns=lambda c: int(c[-4:]))
complete = camera.dropna()
early = [1992, 1994, 1996, 2001]
pre = camera.loc[:, :1992].dropna()
transition = camera[early].dropna().diff(axis=1).iloc[:, 1:]
original = data.cluster
results = []
assignments = pd.DataFrame({'originale': original})
period_profiles = []

with threadpool_limits(limits=1):
    for name, matrix, k, algorithm in [
        *[(f'livello_k{k}', complete, k, 'kmeans') for k in (2, 3, 4, 5, 6)],
        ('livello_ward', complete, 4, 'ward'),
        ('date_standardizzate', (complete - complete.mean()) / complete.std(), 4, 'kmeans'),
        ('forma', complete.sub(complete.mean(axis=1), axis=0), 4, 'kmeans'),
        ('cinque_periodi_peso_uguale', pd.DataFrame({
            '1948–1987': complete.loc[:, :1987].mean(axis=1),
            '1992': complete[1992], '1994': complete[1994],
            '1996–2008': complete.loc[:, 1996:2008].mean(axis=1),
            '2013–2022': complete.loc[:, 2013:].mean(axis=1),
        }), 4, 'kmeans'),
        ('1972–2022', camera.loc[:, 1972:].dropna(), 4, 'kmeans'),
        ('crisi_soli_cambiamenti', transition, 4, 'kmeans'),
        ('solo_fino_al_1992', pre, 4, 'kmeans'),
    ]:
        model = KMeans(n_clusters=k, n_init=50, random_state=42) if algorithm == 'kmeans' else AgglomerativeClustering(n_clusters=k)
        fitted = pd.Series(model.fit_predict(matrix), index=matrix.index)
        ordered = matrix.groupby(fitted).mean().iloc[:, 0].sort_values().index
        labels = fitted.map({label: rank for rank, label in enumerate(ordered, 1)})
        assignments[name] = labels
        overlap = original.reindex(labels.index).dropna()
        results.append({
            'specifica': name, 'n': len(matrix), 'k': k, 'algoritmo': algorithm,
            'silhouette': silhouette_score(matrix, labels),
            'n_con_label_originale': len(overlap),
            'ari_con_originale': adjusted_rand_score(overlap, labels.loc[overlap.index]),
        })
        if name in ('crisi_soli_cambiamenti', 'solo_fino_al_1992'):
            for group, towns in labels.groupby(labels):
                observations = camera.loc[towns.index, [1987, *early, 2022]]
                change = (observations[2001] - observations[1992]).dropna()
                period_profiles.append({
                    'specifica': name, 'gruppo': group, 'n': len(towns),
                    'n_c2': int(original.reindex(towns.index).eq(2).sum()),
                    'n_c3': int(original.reindex(towns.index).eq(3).sum()),
                    **{f'saldo_{yr}': val for yr, val in observations.mean().items()},
                    'n_var_92_01': len(change),
                    'q10_var_92_01': change.quantile(.1), 'q90_var_92_01': change.quantile(.9),
                })

pd.DataFrame(results).to_csv(folder / 'sensibilita-cluster.csv', index=False, float_format='%.4f')
pd.DataFrame(period_profiles).to_csv(folder / 'profili-alternativi.csv', index=False, float_format='%.4f')
assignments.to_csv(folder / 'assegnazioni-alternative.csv', index_label='istat', float_format='%.0f')

# Fixed cohorts for all three elections. The classification and selection are descriptive.
period = camera[early].dropna()
period['crescita_94_01'] = period[2001] > period[1994]
period['crescita_monotona'] = period[1994].lt(period[1996]) & period[1996].lt(period[2001])
period['sopra_riferimento_2001'] = period[2001] > 0
period['crescita_lungo_periodo'] = data.change.gt(0)
family_names = ['popolari', 'lega', 'forza_italia', 'pds_ds', 'prc_pdci', 'ccd_cdu',
                'destra_post_msi', 'patto_segni', 'democrazia_europea',
                'altre_sinistra', 'altre_destra', 'altre_neutrali']
family_rows = []
for name, mask in [('dieci province', pd.Series(True, index=original.index)), *[(f'C{c}', original.eq(c)) for c in range(1, 5)]]:
    group = period.loc[period.index.intersection(mask[mask].index)]
    if not group.empty:
        print(name, len(group), group.iloc[:, 4:].sum().to_dict())
    for family in family_names:
        for kind in ('quota', 'saldo'):
            columns = [f'{kind}_{family}_{year}' for year in (1994, 1996, 2001)]
            values = panel.reindex(group.index)[columns]
            if kind == 'quota' and family == 'ccd_cdu':
                values[columns[0]] = np.nan  # No separately comparable list in 1994.
            common = values.iloc[:, [0, 2]].dropna()
            family_rows.append({
                'gruppo': name, 'famiglia': family, 'misura': kind,
                **{f'n_{year}': values[column].count()
                   for year, column in zip((1994, 1996, 2001), columns)},
                **{f'media_{year}': values[column].mean()
                   for year, column in zip((1994, 1996, 2001), columns)},
                'n_var_94_01': len(common),
                'var_94_01': (common.iloc[:, 1] - common.iloc[:, 0]).mean(),
            })
pd.DataFrame(family_rows).to_csv(folder / 'famiglie-politiche.csv', index=False, float_format='%.4f')

# Compare C2 and C3 inside the same province. Scaling uses the eligible pooled sample.
baseline = pd.DataFrame({
    'saldo_1948_1968': camera.loc[:, :1968].mean(axis=1),
    'saldo_1972_1987': camera.loc[:, 1972:1987].mean(axis=1),
    'saldo_1992': camera[1992],
}).join(panel[['dc_1992', 'lega_storica_1992', 'etico_media_pp', 'diploma', 'laurea',
                'autonomi', 'impiegati', 'manif_residenti', 'pendolari_milano_1991',
                'log_pop_1991', 'crescita_81_91']])
eligible = baseline.loc[baseline.index.intersection(period.index)].loc[original.isin([2, 3])].dropna()
scaled = (eligible - eligible.mean()) / eligible.std(ddof=0)
pairs = []
balance = []
diagnostics = []
specs = [(threshold, reuse, np.inf) for threshold in (.50, .75, 1.) for reuse in (True, False)]
specs += [(.50, reuse, km) for km in (15, 30) for reuse in (True, False)]
locations = panel[['est_km', 'nord_km']]
for threshold, reuse, radius in specs:
    spec = f'{threshold:.2f} ' + ('con riutilizzo' if reuse else 'senza riutilizzo')
    if np.isfinite(radius):
        spec += f' entro {radius} km'
    matched = []
    for _, province in data.loc[scaled.index].groupby('Provincia'):
        treated = province.index[province.cluster.eq(2)]
        controls = province.index[province.cluster.eq(3)]
        distances = cdist(scaled.loc[treated], scaled.loc[controls]) / np.sqrt(scaled.shape[1])
        allowed = distances <= threshold
        if np.isfinite(radius):
            km = cdist(locations.loc[treated], locations.loc[controls])
            allowed &= km <= radius
        rows, cols = np.where(allowed)
        candidates = sorted((distances[i, j], treated[i], controls[j]) for i, j in zip(rows, cols))
        used_treated, used_control = set(), set()
        for distance, town, control in candidates:
            if town in used_treated or (not reuse and control in used_control):
                continue
            used_treated.add(town)
            used_control.add(control)
            matched.append((town, control, distance))
            pairs.append({'specifica': spec, 'istat_c2': town, 'istat_c3': control, 'distanza': distance})
    left, right, _ = zip(*matched)
    before = scaled.loc[original.eq(2)].mean() - scaled.loc[original.eq(3)].mean()
    after = scaled.loc[list(left)].mean() - scaled.loc[list(right)].mean()
    eligible_sd = eligible.groupby(original).std().pow(2).mean().pow(.5)
    pooled_factor = eligible.std(ddof=0) / eligible_sd
    before, after = before * pooled_factor, after * pooled_factor
    balance.extend({'specifica': spec, 'covariata': key, 'smd_prima': before[key], 'smd_dopo': after[key]} for key in before.index)
    gaps = camera.loc[list(left), early].mean() - camera.loc[list(right), early].mean()
    diagnostics.append({
        'specifica': spec, 'n_c2_eleggibili': int(original.loc[eligible.index].eq(2).sum()),
        'n_c3_eleggibili': int(original.loc[eligible.index].eq(3).sum()), 'coppie': len(left),
        'controlli_distinti': len(set(right)), 'max_smd_dopo': after.abs().max(),
        'max_smd_prima': before.abs().max(), **{f'divario_{y}': gaps[y] for y in early},
    })
for name, rows in [('coppie', pairs), ('bilanciamento', balance), ('diagnostica-matching', diagnostics)]:
    pd.DataFrame(rows).to_csv(folder / f'{name}.csv', index=False, float_format='%.4f')
print(pd.DataFrame(results).round(3).to_string(index=False))
print(pd.DataFrame(diagnostics).round(3).to_string(index=False))

# A rule independent of the historical labels, for case selection only.
historical = panel[['dc_media_1972_1987', 'etico_media_pp']].dropna()
thresholds = historical.quantile(.75)
selected = historical.ge(thresholds).all(axis=1)
cases = period.join(historical).join(data[['Comune', 'Provincia', 'cluster']])
cases = cases.loc[selected[selected].index.intersection(cases.index)].copy()
cases['var_92_01'] = cases[2001] - cases[1992]
cases['profilo'] = np.select(
    [cases.crescita_monotona & cases.sopra_riferimento_2001,
     (cases[1994] > cases[1996]) & (cases[1996] > cases[2001]) & (cases[2001] < 0)],
    ['recupero monotono e saldo relativo positivo nel 2001',
     'calo monotono e saldo relativo negativo nel 2001'],
    default='altro',
)
cases.to_csv(folder / 'casi-dc-etica.csv', index_label='istat', float_format='%.4f')
print('Soglie DC ed etica', thresholds.round(2).to_dict())
print(cases.groupby('profilo').size())
print(cases.loc[cases.profilo.ne('altro'), ['Comune', 'Provincia', 'cluster', 'var_92_01', 'profilo']]
      .sort_values('var_92_01', ascending=False).round(2).to_string(index=False))
