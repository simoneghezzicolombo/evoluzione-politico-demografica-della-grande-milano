"""Render a static figure using the municipal geometry embedded in the atlas."""
from pathlib import Path
import json
import re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch
from matplotlib.path import Path as PlotPath
import pandas as pd

folder = Path(__file__).resolve().parent
repo = folder.parent.parent
page = (repo / 'index.html').read_text(encoding='utf-8-sig')
geometry = json.loads(re.search(
    r'<script id="data" type="application/json">(.*?)</script>', page, re.S)[1])['territory']
source = pd.read_csv(folder / 'comuni.csv', dtype={'istat': str}).set_index('istat')
centers = pd.read_csv(folder.parent / '2026-12-03_traiettorie/analisi_traiettorie/centroidi_camera.csv',
                      index_col='cluster')
palette = {1: '#284978', 2: '#007f70', 3: '#b67629', 4: '#af4c66'}
labels = {1: 'Debolezza relativa persistente', 2: 'Recupero relativo',
          3: 'Riallineamento verso destra', 4: 'Vantaggio storico in erosione'}
ink, paper = '#18292e', '#f7f5ef'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': ink, 'axes.labelcolor': ink,
                     'xtick.color': ink, 'ytick.color': ink, 'axes.facecolor': paper,
                     'savefig.facecolor': paper})
fig, (ax_map, ax_curve) = plt.subplots(1, 2, figsize=(13.2, 7.4), gridspec_kw={'width_ratios': [1.1, 1]})
fig.subplots_adjust(left=.06, right=.95, top=.78, bottom=.16, wspace=.23)
fig.text(.06, .92, 'La stessa crisi, quattro traiettorie', fontsize=27, weight='bold')
fig.text(.06, .865, 'Dieci province della Grande Milano  ·  Camera, 1948–2022  ·  1.242 comuni classificati', fontsize=11)

def add_shape(ax, svg, **style):
    points, codes = [], []
    for group in re.findall(r'[Mm]([^MmZz]+)', svg):
        vertices = [tuple(map(float, xy)) for xy in re.findall(r'(-?[\d.]+),(-?[\d.]+)', group)]
        if len(vertices) >= 3:
            points.extend([*vertices, vertices[0]])
            codes.extend([PlotPath.MOVETO, *[PlotPath.LINETO] * (len(vertices) - 1), PlotPath.CLOSEPOLY])
    if points:
        ax.add_patch(PathPatch(PlotPath(points, codes), **style))

for code, (svg, _, _) in geometry['shapes'].items():
    assert code in source.index
    fill = palette.get(source.at[code, 'cluster'], '#d7d2c8')
    add_shape(ax_map, svg, facecolor=fill, edgecolor=paper, linewidth=.23)
for svg in geometry['boundary'].values():
    add_shape(ax_map, svg, facecolor='none', edgecolor=ink, linewidth=.48, alpha=.7)
ax_map.set(xlim=(0, geometry['width']), ylim=(geometry['height'], 0), aspect='equal')
ax_map.axis('off')
ax_map.set_title('Dove si ritrovano le traiettorie', fontsize=14, loc='left', pad=12, weight='bold')
ax_map.legend(handles=[Patch(facecolor=palette[c], label=f'C{c}  {labels[c]}') for c in labels],
              ncol=2, loc='upper center', bbox_to_anchor=(.5, -.038), frameon=False, fontsize=8.5,
              columnspacing=1.3, handlelength=1.1)

years = centers.columns.astype(int)
ax_curve.axvspan(1992, 2001, color='#e5ded2', alpha=.7, zorder=0)
ax_curve.axhline(0, color='#596769', lw=1.0)
ax_curve.grid(axis='y', color='#d7d2c8', linewidth=.65)
ax_curve.set_axisbelow(True)
for cluster, values in centers.iterrows():
    color = palette[cluster]
    ax_curve.plot(years, values, color=color, lw=2.8 if cluster == 2 else 1.65,
                  marker='o', ms=3.5 if cluster == 2 else 2.7)
for cluster, delta in [(1, 0), (2, -1.05), (3, 0), (4, 1.4)]:
    ax_curve.annotate(f'C{cluster}', (2022, centers.loc[cluster, '2022'] + delta), xytext=(5, 0),
                      textcoords='offset points', color=palette[cluster], va='center', weight='bold')
ax_curve.set(xlim=(1946, 2027), ylim=(-34, 20), xticks=[1948, 1963, 1979, 1992, 2001, 2013, 2022],
             ylabel='Saldo sinistre–destre rispetto alle dieci province (pp)')
ax_curve.set_title('Come cambia il voto relativo', fontsize=14, loc='left', pad=12, weight='bold')
ax_curve.spines[['right', 'top', 'left']].set_visible(False)
ax_curve.spines['bottom'].set_color('#aaa598')
ax_curve.tick_params(axis='y', length=0)
fig.text(.06, .045, 'Centroidi stimati su 1.131 serie complete. Fascia ombreggiata: 1992–2001. I colori distinguono le traiettorie.',
         color='#435658', fontsize=8.5)
fig.savefig(folder / 'mappa-e-traiettorie.png', dpi=200)
