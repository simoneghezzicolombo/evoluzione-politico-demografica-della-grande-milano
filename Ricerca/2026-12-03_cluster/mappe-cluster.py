"""Map the fitted typologies and the continuous phases of the transition."""
from pathlib import Path
import json
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.collections import PatchCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as PlotPath
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
atlas = json.loads((REPO/'src/dati.json').read_text(encoding='utf-8'))
territory = atlas['territory']
towns = pd.DataFrame(atlas['towns'], columns=atlas['townColumns']).set_index('Codice Istat')
groups = pd.read_csv(HERE/'assegnazioni-svolta-riviste.csv', dtype={'istat':str}).set_index('istat')
assert len(groups) == 1131 and groups.index.difference(towns.index).empty
scores = pd.DataFrame({
    date['year']: pd.Series({towns.index[int(i)]: value - atlas['orientation'][date['key']]['province']
                             for i, value in atlas['orientation'][date['key']]['towns'].items()})
    for date in atlas['dates'] if date['family']=='camera'
}).reindex(towns.index)
phases = pd.DataFrame({
    'livello_1983_1992': scores[[1983,1987,1992]].mean(axis=1, skipna=False),
    'salto_1992_1994': scores[1994]-scores[1992],
    'variazione_1994_1996': scores[1996]-scores[1994],
    'variazione_1996_2001': scores[2001]-scores[1996],
    'consolidamento_1994_2001': scores[2001]-scores[1994],
    'tenuta_2001_2022': scores[2022]-scores[2001],
    'livello_2022':scores[2022],
})
towns[['Comune','Provincia']].join(phases).join(groups.drop(columns='comune')).to_csv(
    HERE/'profili-per-fase-comuni.csv', index_label='istat', float_format='%.4f')

def path_from_svg(svg):
    points, codes = [], []
    for group in re.findall(r'M([^MZz]+)', svg):
        vertices = [tuple(map(float, xy)) for xy in re.findall(r'(-?[\d.]+),(-?[\d.]+)', group)]
        if len(vertices) >= 3:
            points.extend([*vertices, vertices[0]])
            codes.extend([PlotPath.MOVETO, *[PlotPath.LINETO]*(len(vertices)-1), PlotPath.CLOSEPOLY])
    return PlotPath(points, codes)

patches = {code:PathPatch(path_from_svg(value[0])) for code,value in territory['shapes'].items()}
boundaries = [PathPatch(path_from_svg(svg)) for svg in territory['boundary'].values()]
assert set(patches) == set(towns.index)
points = {towns.at[code,'Comune']:value[1:] for code,value in territory['shapes'].items()}
INK, MUTED, PAPER, MISSING = '#1e302f', '#52635d', '#f7f5ed', '#dad7ce'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':INK,
                     'axes.labelcolor':INK,'xtick.color':MUTED,'ytick.color':MUTED,
                     'axes.facecolor':PAPER,'figure.facecolor':PAPER,'savefig.facecolor':PAPER})

def base_map(ax, fills, *, zoom=False):
    ax.add_collection(PatchCollection(list(patches.values()), facecolors=fills, edgecolors=PAPER,
                                      linewidths=.22 if not zoom else .46))
    ax.add_collection(PatchCollection(boundaries, facecolors='none', edgecolors=INK, linewidths=.55, alpha=.62))
    if zoom:
        ax.set(xlim=(318,413),ylim=(351,241),aspect='equal')
    else:
        ax.set(xlim=(0,territory['width']),ylim=(territory['height'],0),aspect='equal')
    ax.axis('off')

def mark(ax, label, offset, *, strong=False, size=7.6):
    x,y=points[label]
    ax.scatter([x],[y],s=22 if strong else 9,c=INK,edgecolors=PAPER,linewidths=.8,zorder=4)
    if label:
        ax.annotate(label,(x,y),xytext=offset,textcoords='offset points',fontsize=size,
                    weight='bold' if strong else 'normal',ha='left' if offset[0]>0 else 'right',
                    va='center',color=INK,zorder=5,
                    bbox={'facecolor':PAPER,'alpha':.88,'pad':1.1,'edgecolor':'none'})

hist4 = {1:'#395479',2:'#187e72',3:'#b77a32',4:'#a3506b'}
shift4 = {1:'#5b537c',2:'#a55942',3:'#097e76',4:'#c29446'}
layouts = [
    ('storia_2','Lungo periodo · 2 gruppi',
     {1:'#3f6185',2:'#bf8750'},['Sinistra storicamente più debole','Sinistra storicamente più forte']),
    ('storia_4','Lungo periodo · 4 gruppi',hist4,
     ['Debolezza persistente','Recupero relativo','Riallineamento verso destra','Vantaggio storico in erosione']),
    ('svolta_4','Svolta 1992–2001 · 4 gruppi',shift4,
     ['Calo nel 1994','Debolezza in peggioramento','Recupero dopo il 1994','Balzo nel 1994, poi calo']),
    ('svolta_con_1996_4','Svolta con il 1996 distinto · 4 gruppi',shift4,
     ['Calo nel 1994','Debolezza persistente','Recupero parziale nel 1994','Balzo nel 1994, poi calo']),
]
fig,axes=plt.subplots(2,2,figsize=(13.1,13.2))
fig.subplots_adjust(left=.06,right=.954,top=.835,bottom=.092,hspace=.39,wspace=.10)
fig.text(.064,.946,'Quattro modi di leggere la stessa mappa',fontsize=31,fontfamily='DejaVu Serif')
fig.text(.066,.906,'Camera · Dieci province · 1.131 comuni con 19 elezioni osservate',fontsize=12,color=MUTED)
fig.text(.066,.876,'In alto conta l’intera serie. In basso contano il punto di partenza e i passaggi degli anni Novanta.',
         fontsize=10.4,color=MUTED)
for ax,(column,title,palette,labels) in zip(axes.flat,layouts):
    assignment=groups[column].reindex(patches.keys())
    counts=assignment.value_counts()
    base_map(ax,[palette.get(number,MISSING) for number in assignment])
    ax.set_title(title,loc='left',pad=10,fontsize=14.1,weight='bold')
    for town,offset in [('Milano',(-5,5)),('Bergamo',(5,2)),('Vimercate',(5,3))]:
        mark(ax,town,offset,strong=(town=='Vimercate'))
    handles=[Patch(facecolor=palette[i],label=f'{label} · {int(counts[i])}')
             for i,label in enumerate(labels,1)]
    ax.legend(handles=handles,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.042),fontsize=8.2,
              frameon=False,handlelength=1.05,columnspacing=1.1)
fig.text(.066,.036,'Grigio: almeno una tornata mancante. Le palette delle mappe storiche e delle mappe della svolta sono distinte.',
         fontsize=9.6,color=MUTED)
fig.savefig(HERE/'mappe-cluster-a-confronto.png',dpi=180)
plt.close(fig)

fig=plt.figure(figsize=(13.9,10.2))
grid=fig.add_gridspec(2,3,left=.066,right=.95,top=.805,bottom=.13,hspace=.48,wspace=.16,height_ratios=(1.03,1))
fig.text(.065,.945,'Vimercate cambia con i vicini. Poi si stacca.',fontsize=29,fontfamily='DejaVu Serif')
fig.text(.067,.891,'Camera · Variazione dello scarto dal saldo sinistra–destra delle dieci province',fontsize=12,color=MUTED)
cmap=colors.LinearSegmentedColormap.from_list('relativo',['#285787','#f4f0e2','#a33840'])
norm=colors.TwoSlopeNorm(vmin=-20,vcenter=0,vmax=20)
map_axes=[]
for i,(column,title) in enumerate([
    ('salto_1992_1994','1992–1994 · La svolta'),
    ('consolidamento_1994_2001','1994–2001 · Il consolidamento'),
    ('tenuta_2001_2022','2001–2022 · La tenuta'),
]):
    ax=fig.add_subplot(grid[0,i])
    map_axes.append(ax)
    base_map(ax,[cmap(norm(val)) if pd.notna(val) else MISSING for val in phases[column].reindex(patches.keys())],zoom=True)
    ax.set_title(title,fontsize=12.4,loc='left',pad=10,weight='bold')
    for name,offset in [
        ('Olgiate Molgora',(-4,4)), ('Merate',(5,4)), ('Vimercate',(-5,4)),
        ('Ornago',(5,2)), ('Agrate Brianza',(-5,-1)), ('Monza',(-5,3))
    ]:
        mark(ax,name,offset,strong=name=='Vimercate',size=7.1)
mappable=plt.cm.ScalarMappable(norm=norm,cmap=cmap)
bar=fig.colorbar(mappable,ax=map_axes,orientation='horizontal',fraction=.075,pad=.06,shrink=.64,
                 ticks=[-20,-10,0,10,20],extend='both',aspect=38)
bar.ax.tick_params(labelsize=8.8,length=0)
bar.set_label('Variazione in punti percentuali · blu verso destra, rosso verso sinistra',fontsize=9.3,color=MUTED)
bar.outline.set_visible(False)

ax=fig.add_subplot(grid[1,:])
ax.set_title('La traiettoria dietro ai colori',fontsize=14,loc='left',weight='bold',pad=12)
ax.axhline(0,color='#687970',linewidth=.9)
ax.axvspan(1992,2001,color='#e9e1d1',alpha=.64,zorder=0)
ax.grid(axis='y',color='#d9d5c9',linewidth=.7)
ax.set_axisbelow(True)
ax.spines[['left','top','right']].set_visible(False)
ax.spines['bottom'].set_color('#d9d5c9')
ax.tick_params(length=0)
ax.set(xlim=(1982,2026),ylim=(-13,25),xticks=[1983,1987,1992,1994,1996,2001,2006,2008,2013,2018,2022],
       ylabel='Scarto dal riferimento (pp)')
comparison={'Vimercate':('#8d344b',3.1),'Ornago':('#bb802c',1.8),'Agrate Brianza':('#476788',1.8),
            'Merate':('#177e70',1.8),'Olgiate Molgora':('#697b48',1.8)}
for name,(color,width) in comparison.items():
    code=towns.index[towns.Comune.eq(name)].item()
    trend=scores.loc[code,1983:]
    ax.plot(trend.index,trend,color=color,lw=width,marker='o',ms=4.8 if width>2 else 3.5,label=name)
ax.legend(loc='upper left',bbox_to_anchor=(0,-.17),ncol=5,frameon=False,fontsize=9.5)
ax.annotate('+20,0 pp',xy=(2022,20),xytext=(8,0),textcoords='offset points',va='center',
            fontsize=10,weight='bold',color=comparison['Vimercate'][0])
fig.savefig(HERE/'vimercate-tre-fasi.png',dpi=185)
plt.close(fig)

print(phases.loc[['108050','108036','108001','097048','097058']].round(2).to_string())
print('comuni con saldo >15 pp nel 2001:', int(scores[2001].gt(15).sum()))
print('di questi con saldo >15 pp anche nel 2022:', int((scores[2001].gt(15)&scores[2022].gt(15)).sum()))
