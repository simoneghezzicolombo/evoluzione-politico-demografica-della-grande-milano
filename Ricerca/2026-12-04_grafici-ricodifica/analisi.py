"""Reproduce the atlas group series and compare a documented recoding of list votes."""
from pathlib import Path
import json
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MultipleLocator
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
INPUT = REPO / 'Basi di lavoro/Mosaico10PV'
page = (REPO / 'index.html').read_text(encoding='utf-8-sig')
atlas = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S)[1])
dates = {item['key']: item for item in atlas['dates']}
towns = pd.DataFrame(atlas['towns'], columns=atlas['townColumns'])
groups = {
    'Olgiate Molgora': towns.loc[towns.Comune.eq('Olgiate Molgora'), 'Codice Istat'].tolist(),
    'Meratese · 24': atlas['groups']['Meratese · 24'],
    'Brianza centrale · 31': atlas['groups']['Brianza centrale · 31'],
}
assert [len(group) for group in groups.values()] == [1, 24, 31]
colors = dict(zip(groups, ['#124e47', '#a5402d', '#677d3c']))

taxonomy = pd.read_csv(INPUT / 'classificazione-saldo-storico.csv', sep=';')
taxonomy.columns = ['elezione', 'lista', 'prima']
taxonomy = taxonomy.set_index(['elezione', 'lista'], verify_integrity=True)
proposal = (HERE.parent / 'PROPOSTA_RICODIFICA_SALDO_STORICO_V2.md').read_text(encoding='utf-8')
parsed = re.findall(r'^\| ((?:camera|europee|assemblea)\S+) \| (.*?) \| 0 \| ([+−]1) \|$', proposal, re.M)
assert len(parsed) == len({(e, l) for e, l, _ in parsed}) == 48

# Keep liberal-European lists and M5S separate at the European elections.
# Leave three minor lists pending documentary review of their identity.
keep_separate = {
    ('europee_2019', '+EUROPA - ITALIA IN COMUNE - PDE ITALIA'),
    ('europee_2024', 'MOVIMENTO 5 STELLE'), ('europee_2024', "STATI UNITI D'EUROPA"),
    ('camera_2006', 'Destra Nazionale'), ('camera_2013', 'Progetto Nazionale'),
    ('camera_2013', 'Rifondazione Missina Italiana'),
}
override = {
    ('camera_1996', 'Mov.Soc.Tricolore'): (-1, 'Destra radicale, lista distinta dal Polo'),
    ('europee_1999', 'MOV.SOC.TRICOLORE'): (-1, 'Destra radicale'),
    ('europee_2024', 'ALTERNATIVA POPOLARE'): (-1, 'Centrodestra popolare europeo'),
}
taxonomy['dopo'] = taxonomy.prima
taxonomy['motivo'] = ''
for election, label, sign in parsed:
    key = election, label
    assert taxonomy.at[key, 'prima'] == 0
    if key in keep_separate:
        continue
    taxonomy.loc[key, ['dopo', 'motivo']] = [int(sign.replace('−', '-')), 'Ricodifica dalla proposta v2']
for key, (sign, reason) in override.items():
    assert key in taxonomy.index
    taxonomy.loc[key, ['dopo', 'motivo']] = [sign, reason]
changes = taxonomy[taxonomy.prima.ne(taxonomy.dopo)]
changes.to_csv(HERE / 'ricodifiche-applicate.csv')

# The sensitivities change one decision at a time relative to the main proposal.
taxonomy['lega1996_autonoma'] = taxonomy.dopo
taxonomy.at[('camera_1996', 'Lega Nord'), 'lega1996_autonoma'] = 0
taxonomy['lega1992_destra'] = taxonomy.dopo
taxonomy.at[('camera_1992', 'Lega Lombarda'), 'lega1992_destra'] = -1
taxonomy['popolari_separati'] = taxonomy.dopo
for key in [('camera_1996', 'Pop-Svp-Pri-Ud-Prodi'), ('camera_2001', 'La Margherita')]:
    taxonomy.at[key, 'popolari_separati'] = 0

# Follow the Lombard branch and the federated list, keeping rival list names
# and the earlier autonomous Liga Veneta outside this historical series.
early_league = [
    ('camera_1987', 'Lega Lombarda'),
    ('europee_1989', 'LEGA LOMBARDA-A.NORD'),
    ('camera_1992', 'Lega Lombarda'),
]
federated_labels = {
    'lega nord', 'lega', 'lega per salvini premier', 'lega salvini premier',
    'lega nord-die freiheitlichen-basta euro',
}
league_keys = taxonomy.index[taxonomy.index.get_level_values('lista').str.casefold().isin(federated_labels)]
league_keys = league_keys.union(pd.MultiIndex.from_tuples(early_league, names=taxonomy.index.names))
assert league_keys.difference(taxonomy.index).empty
assert (taxonomy.loc[league_keys, 'dopo'].loc[lambda r: r.index.difference(early_league)] == -1).all()
taxonomy['lega_continua'] = taxonomy.dopo
taxonomy.loc[early_league, 'lega_continua'] = -1
taxonomy.loc[league_keys, ['prima', 'dopo', 'lega_continua']].to_csv(HERE / 'liste-lega.csv')
scenarios = ['prima', 'dopo', 'lega1996_autonoma', 'lega1992_destra', 'popolari_separati', 'lega_continua']
votes = pd.read_csv(INPUT / 'voti-di-lista-1946-2024.csv', sep=';', dtype={'Codice Istat': str})
votes = votes.join(taxonomy[scenarios], on=['elezione', 'lista'], validate='many_to_one')
assert votes[scenarios].notna().all().all()
votes[scenarios] = votes[scenarios].multiply(votes.voti, axis=0)
is_league = pd.MultiIndex.from_frame(votes[['elezione', 'lista']]).isin(league_keys)
dates_with_league = set(votes.loc[is_league, 'elezione'])
votes['voti_lega'] = votes.voti.where(is_league, 0)
local = votes.groupby(['elezione', 'Codice Istat'])[['voti', 'voti_lega', *scenarios]].sum()
reference = local.groupby(level='elezione').sum()
reference[scenarios] = 100 * reference[scenarios].div(reference.voti, axis=0)
published_scenario = 'dopo' if atlas.get('classificazioneSaldo') == 'rivista-2026-12-04' else 'prima'
for key, orientation in atlas['orientation'].items():
    assert abs(reference.at[key, published_scenario] - orientation['province']) < 1e-5, key
    actual = local.loc[key]
    expected = pd.Series({towns.at[int(idx), 'Codice Istat']: val
                          for idx, val in orientation['towns'].items()})
    assert actual.index.difference(expected.index).empty, key
    assert np.allclose(100 * actual[published_scenario] / actual.voti, expected.reindex(actual.index),
                       atol=0.00001, rtol=0), key

rows = []
for name, members in groups.items():
    data = local[local.index.get_level_values('Codice Istat').isin(members)]
    grouped = data.groupby(level='elezione').sum()
    observed = data.groupby(level='elezione').size()
    grouped[scenarios] = 100 * grouped[scenarios].div(grouped.voti, axis=0)
    for key, row in grouped.iterrows():
        record = {'gruppo': name, 'elezione': key, 'anno': dates[key]['year'],
                  'famiglia': dates[key]['family'], 'comuni_con_dato': observed[key],
                  'denominatore': row.voti}
        if key in dates_with_league:
            record['quota_lega'] = 100 * row.voti_lega / row.voti
            record['quota_lega_dieci_province'] = 100 * reference.at[key, 'voti_lega'] / reference.at[key, 'voti']
        for scenario in scenarios:
            record[scenario] = row[scenario] - reference.at[key, scenario]
        rows.append(record)

# Replicate the atlas referendum markers on both panels, with their own denominators.
for key, item in atlas['referenda'].items():
    dates[key] = item
    for name, members in groups.items():
        numerator = denominator = observed = 0
        for index in towns.index[towns['Codice Istat'].isin(members)]:
            row = item['towns'].get(str(index))
            if row is None:
                continue
            if item['factor']:
                if row[0] is None or row[1] is None or not row[0] + row[1]:
                    continue
                numerator += item['factor'] * (row[0] - row[1])
                denominator += row[0] + row[1]
            elif row[2]:
                numerator += row[3]
                denominator += row[2]
            else:
                continue
            observed += 1
        if denominator:
            score = 100 * numerator / denominator - item['province']
            rows.append({'gruppo': name, 'elezione': key, 'anno': dates[key]['year'],
                         'famiglia': 'referendum', 'comuni_con_dato': observed,
                         'denominatore': denominator, **dict.fromkeys(scenarios, score)})

series = pd.DataFrame(rows).sort_values(['anno', 'elezione', 'gruppo'])
series['differenza_dopo_meno_prima'] = series.dopo - series.prima
series['effetto_lega_continua'] = series.lega_continua - series.dopo
series.to_csv(HERE / 'serie-confronto.csv', index=False, float_format='%.6f')
print(f'{len(changes)} ricodifiche applicate. Serie verificate rispetto alla codifica attiva nell’atlante.')
key_dates = ['camera_1992', 'camera_1994', 'camera_1996', 'camera_2001', 'europee_2024']
print(series.loc[series.elezione.isin(key_dates),
                 ['gruppo', 'elezione', *scenarios, 'differenza_dopo_meno_prima']].round(2).to_string(index=False))

INK, MUTED, PAPER, PANEL, GRID = '#20302d', '#52615b', '#f0eee3', '#faf8ef', '#dbd8cb'
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': INK,
    'axes.labelcolor': INK, 'axes.facecolor': PANEL, 'figure.facecolor': PAPER,
    'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.unicode_minus': True,
    'savefig.facecolor': PAPER,
})

def fmt(number, decimals=1):
    return f'{number:+.{decimals}f}'.replace('.', ',').replace('-', '−')


def axes_style(ax, interval):
    ax.yaxis.set_major_locator(MultipleLocator(interval))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:g}'.replace('-', '−')))
    ax.grid(axis='y', color=GRID, linewidth=.75, zorder=0)
    ax.axhline(0, color='#7a8980', lw=1.05, zorder=1)
    ax.spines[['left', 'top', 'right']].set_visible(False)
    ax.spines['bottom'].set_color(GRID)
    ax.tick_params(axis='both', length=0, pad=6)
    ax.set_axisbelow(True)


territory_key = [Line2D([], [], color=color, marker='o', lw=2, label=name)
                 for name, color in colors.items()]
election_key = [
    Line2D([], [], color=MUTED, lw=2, label='Camera'),
    Line2D([], [], color=MUTED, ls=(0, (3, 2)), lw=1.7, label='Europee'),
    Line2D([], [], color=MUTED, ls='none', marker='o', label='Costituente'),
    Line2D([], [], color=MUTED, ls='none', marker='D', label='Proxy referendari'),
]
fig, panels = plt.subplots(2, 1, figsize=(12, 9.5), sharex=True, sharey=True)
fig.subplots_adjust(left=.095, right=.963, top=.795, bottom=.16, hspace=.30)
fig.text(.065, .938, 'Quando si apre lo scarto?', fontfamily='DejaVu Serif', fontsize=34)
fig.text(.068, .89, 'Stessi comuni, stessi voti. Cambiano le liste che entrano nel saldo.',
         fontsize=12.4, color=MUTED)
fig.legend(handles=territory_key, loc='upper left', bbox_to_anchor=(.063, .861),
           ncol=3, frameon=False, handlelength=2.1, columnspacing=2, fontsize=11)
ticks = [1946, 1963, 1979, 1992, 1996, 2001, 2014, 2024]
for ax, scenario, title in zip(panels, ('prima', 'dopo'),
                               ('Prima  ·  Codifica dell’atlante', 'Dopo  ·  Lega a destra nel 1994, 1996 e 2001')):
    axes_style(ax, interval=10)
    ax.set(ylim=(-29, 13), xlim=(1944, 2028), xticks=ticks)
    ax.set_title(title, fontsize=14, fontweight='bold', loc='left', pad=12)
    ax.axvspan(1992, 2001, color='#e8dfcd', alpha=.64, zorder=0)
    for name, data in series.groupby('gruppo', sort=False):
        for family, frame in data.groupby('famiglia'):
            marker = 'D' if family == 'referendum' else 'o'
            style = {'camera': '-', 'europee': (0, (3, 2))}.get(family, 'none')
            ax.plot(frame.anno, frame[scenario], color=colors[name], marker=marker,
                    markersize=4.5 if family == 'referendum' else 4,
                    lw=1.7 if family == 'europee' else 2, ls=style,
                    alpha=.87 if family == 'europee' else 1, zorder=4)
fig.supylabel('Scarto dal saldo delle dieci province (pp)', x=.028, y=.48, fontsize=10.6)
fig.legend(handles=election_key, loc='lower left', bbox_to_anchor=(.082, .078),
           ncol=4, frameon=False, fontsize=10.3, columnspacing=1.6)
fig.text(.097, .051, 'Aree aggregate per voti validi. Fascia ombreggiata: 1992–2001. I proxy referendari hanno valori identici nei due pannelli.',
         color=MUTED, fontsize=9.1)
fig.savefig(HERE / '01-prima-dopo-1946-2026.png', dpi=200)
plt.close(fig)


window = series.loc[series.elezione.isin(key_dates[:4])]
fig, (gap_ax, league_ax) = plt.subplots(1, 2, figsize=(13.6, 6.6), gridspec_kw={'width_ratios': [1, 1]})
fig.subplots_adjust(left=.071, right=.963, top=.69, bottom=.197, wspace=.23)
fig.text(.056, .921, 'Il 1996 visto dai voti di lista', fontfamily='DejaVu Serif', fontsize=32)
fig.text(.058, .855, 'Camera dei deputati  ·  La Lega si presenta da sola nel 1996 e torna in coalizione nel 2001.',
         fontsize=11.6, color=MUTED)
fig.legend(handles=[*territory_key,
                    Line2D([], [], color='#58606b', lw=1.6, ls=(0, (3, 2)), label='Dieci province')],
           loc='upper left', bbox_to_anchor=(.05, .825), ncol=4, frameon=False, handlelength=2.2,
           columnspacing=1.9, fontsize=10.4)

axes_style(gap_ax, interval=5)
axes_style(league_ax, interval=10)
gap_ax.set(xlim=(1991.2, 2002.0), ylim=(-12, 4), xticks=[1992, 1994, 1996, 2001])
league_ax.set(xlim=(1993, 2002.05), ylim=(0, 40), xticks=[1994, 1996, 2001])
gap_ax.set_title('Lo scarto sinistra–destra (pp)', loc='left', pad=12, fontsize=14, weight='bold')
league_ax.set_title('La quota di voto della Lega (%)', loc='left', pad=12, fontsize=14, weight='bold')
for ax in (gap_ax, league_ax):
    ax.axvspan(1995.74, 1996.26, color='#e8dfcd', alpha=.67, zorder=0)
for name, paint in colors.items():
    data = window[window.gruppo.eq(name)]
    gap_ax.plot(data.anno, data.dopo, color=paint, lw=2.3, marker='o', ms=6, zorder=4)
    gap_ax.scatter(data.anno, data.prima, facecolors='none', edgecolors=paint,
                   linewidths=1, s=90, zorder=5)
    valid = data[data.anno.ge(1994)].dropna(subset=['quota_lega'])
    league_ax.plot(valid.anno, valid.quota_lega, color=paint, lw=2.3, marker='o', ms=6, zorder=4)
    if name.startswith('Meratese'):
        peak = valid[valid.anno.eq(1996)].iloc[0]
        league_ax.annotate(f'{peak.quota_lega:.1f}% nel Meratese'.replace('.', ','),
                           (peak.anno, peak.quota_lega), xytext=(15, 21), textcoords='offset points',
                           color=paint, fontsize=10, weight='bold',
                           arrowprops={'arrowstyle': '-', 'color': paint, 'lw': .9})
league_ref = reference.loc[key_dates[1:4]]
league_pct = 100 * league_ref.voti_lega / league_ref.voti
league_ax.plot([1994, 1996, 2001], league_pct, color='#58606b', lw=1.5, ls=(0, (3, 2)), zorder=3)
print('Quota Lega (dieci province):', league_pct.round(2).to_dict())
print(window.pivot(index='gruppo', columns='anno', values='quota_lega').round(2).to_string())
fig.text(.071, .108, 'Cerchio esterno: codifica precedente. Punto pieno: codifica rivista. I valori quasi coincidono.',
         fontsize=10, color=MUTED)
fig.text(.071, .062, 'Nel saldo, Lega a destra in tutte e tre le elezioni. Popolari per Prodi e Margherita nel centrosinistra.',
         fontsize=9.6, color=MUTED)
fig.savefig(HERE / '02-dettaglio-1992-2001.png', dpi=200)
plt.close(fig)

# Plot both election families on their own calendar. The constituent election
# provides an isolated point alongside the parliamentary series.
for chart_family, title, filename in [
    ('camera', 'Politiche dal 1946 al 2022', '03-simulazione-tutte-le-politiche.png'),
    ('europee', 'Europee dal 1979 al 2024', '04-simulazione-tutte-le-europee.png'),
]:
    families = [chart_family, 'assemblea_costituente'] if chart_family == 'camera' else [chart_family]
    observed = series[series.famiglia.isin(families)]
    election_years = sorted(observed.anno.unique())
    fig, (score_ax, vote_ax) = plt.subplots(2, 1, figsize=(12.8, 8.6), sharex=True)
    fig.subplots_adjust(left=.085, right=.954, top=.755, bottom=.143, hspace=.30)
    fig.text(.064, .931, title, fontfamily='DejaVu Serif', fontsize=34)
    fig.text(.066, .882, 'Come cambia lo scarto se il voto leghista entra a destra fin dalle prime liste lombarde',
             color=MUTED, fontsize=11.8)
    fig.legend(handles=territory_key, loc='upper left', bbox_to_anchor=(.058, .855),
               ncol=3, frameon=False, handlelength=2.1, columnspacing=2, fontsize=11)
    axes_style(score_ax, interval=10)
    axes_style(vote_ax, interval=10)
    score_ax.set(ylim=(-30, 12), xlim=(min(election_years)-2, max(election_years)+2))
    vote_ax.set(ylim=(0, 50), xticks=election_years)
    vote_ax.tick_params(axis='x', labelrotation=55 if chart_family == 'camera' else 0, labelsize=10)
    score_ax.set_title('Scarto dal saldo sinistra–destra delle dieci province (pp)',
                       fontsize=13.2, fontweight='bold', loc='left', pad=11)
    vote_ax.set_title('Quota di voto delle liste della Lega (%)',
                      fontsize=13.2, fontweight='bold', loc='left', pad=11)
    for name, paint in colors.items():
        area = observed[observed.gruppo.eq(name)]
        trend = area[area.famiglia.eq(chart_family)]
        score_ax.plot(trend.anno, trend.dopo, color=paint, lw=2.3, marker='o', ms=4.5, zorder=4)
        deviates = trend.effetto_lega_continua.abs().gt(1e-8)
        # Plot the alternative only across the interval where it differs,
        # with boundary observations to show where it joins the main series.
        changed = trend.loc[deviates, 'anno']
        if not changed.empty:
            years = trend.anno.to_list()
            start = max(0, years.index(changed.min()) - 1)
            end = min(len(years), years.index(changed.max()) + 2)
            altered = trend.iloc[start:end]
            score_ax.plot(altered.anno, altered.lega_continua, color=paint,
                          lw=1.6, ls=(0, (3, 2)), zorder=5)
            score_ax.scatter(trend.loc[deviates, 'anno'], trend.loc[deviates, 'lega_continua'],
                             edgecolors=paint, facecolors=PANEL, linewidths=1.2, s=35, zorder=6)
        constituent = area[area.famiglia.eq('assemblea_costituente')]
        if not constituent.empty:
            score_ax.scatter(constituent.anno, constituent.dopo, color=paint, marker='s', s=36, zorder=5)
        share = trend.dropna(subset=['quota_lega'])
        vote_ax.plot(share.anno, share.quota_lega, color=paint, lw=2.15, marker='o', ms=4.5, zorder=4)
    baseline = observed[observed.gruppo.eq(next(iter(groups)))].dropna(subset=['quota_lega_dieci_province'])
    vote_ax.plot(baseline.anno, baseline.quota_lega_dieci_province, color='#58606b',
                 lw=1.6, ls=(0, (3, 2)), marker='o', ms=3, zorder=3)
    score_ax.legend(handles=[
        Line2D([], [], color=INK, lw=1.9, label='Saldo rivisto'),
        Line2D([], [], color=INK, lw=1.5, ls=(0, (3, 2)), marker='o', mfc=PANEL,
               label='Variante con le prime liste a destra'),
    ], loc='upper left', fontsize=9.4, frameon=False, ncol=2)
    vote_ax.legend(handles=[Line2D([], [], color='#58606b', lw=1.6, ls=(0, (3, 2)), label='Dieci province')],
                   loc='upper left', fontsize=9.4, frameon=False)
    footer = ('Il quadrato indica la Costituente. ' if chart_family == 'camera' else '') + \
        'La quota della Lega parte dalla prima lista osservata del filone lombardo o federale.'
    fig.text(.086, .05, footer, color=MUTED, fontsize=9.4)
    fig.savefig(HERE / filename, dpi=185)
    plt.close(fig)
