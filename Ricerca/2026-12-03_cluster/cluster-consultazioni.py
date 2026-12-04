"""Cluster the same towns using progressively more electoral series."""
from pathlib import Path
import json
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as PlotPath
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
atlas = json.loads((REPO/'src/dati.json').read_text(encoding='utf-8'))
towns = pd.DataFrame(atlas['towns'], columns=atlas['townColumns']).set_index('Codice Istat')
old = pd.read_csv(HERE/'assegnazioni-svolta-riviste.csv', dtype={'istat':str}).set_index('istat').storia_4
assert atlas['classificazioneSaldo']=='rivista-2026-12-04'
blocks = {}
for family in ('camera','europee'):
    scores = {}
    for date in (d for d in atlas['dates'] if d['family']==family):
        data = atlas['orientation'][date['key']]
        scores[date['key']] = pd.Series({
            towns.index[int(i)]: value-data['province'] for i,value in data['towns'].items()
        })
    blocks[family] = pd.DataFrame(scores).reindex(towns.index)

def referendum_score(item, row):
    if item['factor']:
        yes,no = row[:2]
        return 100*item['factor']*(yes-no)/(yes+no)-item['province'] if yes is not None and no is not None and yes+no else np.nan
    electors,voters = row[2:4]
    return 100*voters/electors-item['province'] if electors else np.nan

blocks['referendum'] = pd.DataFrame({
    key:pd.Series({towns.index[int(i)]:referendum_score(item,row) for i,row in item['towns'].items()})
    for key,item in atlas['referenda'].items()
}).reindex(towns.index)
assert [len(x.columns) for x in blocks.values()]==[19,10,3]
raw = pd.concat(blocks.values(),axis=1)
complete = raw.dropna().index
standardized = {}
for family, block in blocks.items():
    center = block.loc[complete]
    standardized[family]=(block-center.mean())/center.std(ddof=0)

# Keep the fit sample constant. A block's total weight is split among its dates.
specs = {
    'camera':{'camera':1},
    'camera_europee':{'camera':.5,'europee':.5},
    'tutte_20':{'camera':.4,'europee':.4,'referendum':.2},
    'tutte_33':dict.fromkeys(blocks,1/3),
}

def align_to_anchor(labels, anchor):
    cross = pd.crosstab(labels, anchor.loc[labels.index])
    a,b = linear_sum_assignment(-cross.to_numpy())
    return dict(zip(cross.index[a],cross.columns[b]))

def observed_for_projection(family, block):
    if family=='camera':
        return (block.count(axis=1)>=10)&(block.iloc[:,:11].count(axis=1)>=3)&(block.iloc[:,11:].count(axis=1)>=3)
    if family=='europee':
        return (block.count(axis=1)>=6)&(block.iloc[:,:4].count(axis=1)>=2)&(block.iloc[:,4:].count(axis=1)>=2)
    return block.notna().all(axis=1)

assignments = pd.DataFrame({'serie_complete':towns.index.isin(complete)},index=towns.index)
centroid_rows, checks, transitions = [],[],[]
with threadpool_limits(limits=1):
    for name, weights in specs.items():
        fit = pd.concat([
            standardized[family].loc[complete]*np.sqrt(weight/len(blocks[family].columns))
            for family,weight in weights.items()
        ],axis=1)
        model = KMeans(n_clusters=4,n_init=50,random_state=42).fit(fit)
        label = pd.Series(model.labels_,index=complete)
        anchor = old if name=='camera' else assignments.camera
        mapping = align_to_anchor(label,anchor)
        fit_labels = label.map(mapping)
        loss = np.zeros((len(towns),4))
        eligible = pd.Series(True,index=towns.index)
        for family, weight in weights.items():
            block = standardized[family]
            eligible &= observed_for_projection(family,block)
            positions = fit.columns.get_indexer(block.columns)
            centers = model.cluster_centers_[:,positions]/np.sqrt(weight/len(positions))
            values = block.to_numpy()
            squared = (values[:,None,:]-centers[None,:,:])**2
            count = np.isfinite(values).sum(axis=1)
            mean = np.divide(np.nansum(squared,axis=2),count[:,None],
                             out=np.zeros_like(loss),where=count[:,None]>0)
            loss += weight*mean
        assigned = pd.Series(loss.argmin(axis=1),index=towns.index).map(mapping).where(eligible)
        assert assigned.loc[complete].eq(fit_labels).all()
        assignments[name]=assigned
        profiles = raw.loc[complete].groupby(fit_labels).mean()
        profiles['comuni_stima'] = fit_labels.value_counts()
        profiles['comuni_mappa'] = assigned.value_counts()
        centroid_rows.append(profiles.assign(specifica=name,cluster=profiles.index))
        checks.append({
            'specifica':name,'stima':len(complete),'mappa':int(eligible.sum()),
            'silhouette':silhouette_score(fit,label),
            'ari_vs_camera':adjusted_rand_score(assignments.loc[complete,'camera'],fit_labels),
            'ari_vs_camera_europee': (adjusted_rand_score(assignments.loc[complete,'camera_europee'],fit_labels)
                                      if 'camera_europee' in assignments else np.nan),
            'cambi_vs_camera':int(assigned.loc[complete].ne(assignments.loc[complete,'camera']).sum()),
            'cambi_vs_camera_europee':(int(assigned.loc[complete].ne(assignments.loc[complete,'camera_europee']).sum())
                                      if 'camera_europee' in assignments else np.nan),
        })
        if name != 'camera':
            cross=pd.crosstab(assignments.loc[complete,'camera'],fit_labels).stack().rename('comuni').reset_index()
            cross.columns=['cluster_camera','cluster_scenario','comuni']
            transitions.append(cross.assign(specifica=name))

towns[['Comune','Provincia']].join(assignments).to_csv(HERE/'assegnazioni-camera-europee-referendum.csv',index_label='istat')
pd.DataFrame(checks).to_csv(HERE/'diagnostica-camera-europee-referendum.csv',index=False,float_format='%.6f')
profiles=pd.concat(centroid_rows)
profiles.to_csv(HERE/'profili-camera-europee-referendum.csv',index=False,float_format='%.6f')
pd.concat(transitions).to_csv(HERE/'transizioni-camera-europee-referendum.csv',index=False)
print(pd.DataFrame(checks).round(3).to_string(index=False))
print(towns[['Comune']].join(assignments).loc[lambda t:t.Comune.isin(['Milano','Monza','Vimercate','Ornago','Agrate Brianza','Merate','Olgiate Molgora','Busto Arsizio','Seregno','Bergamo'])].to_string(index=False))
print(profiles[['specifica','cluster','camera_1992','camera_2022','europee_2024',*blocks['referendum'].columns]].round(2).to_string(index=False))

INK, PAPER, MUTED, MISSING = '#21302d','#f6f3eb','#54645c','#d8d6cc'
PALETTE = {1:'#395479',2:'#087c72',3:'#bd8338',4:'#a45470'}
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':INK,
                     'axes.facecolor':PAPER,'figure.facecolor':PAPER,'savefig.facecolor':PAPER})
geometry = atlas['territory']

def patch(svg):
    points, codes = [], []
    for group in re.findall(r'M([^MZz]+)',svg):
        vertices = [tuple(map(float,xy)) for xy in re.findall(r'(-?[\d.]+),(-?[\d.]+)',group)]
        if len(vertices)>=3:
            points.extend([*vertices,vertices[0]])
            codes.extend([PlotPath.MOVETO,*[PlotPath.LINETO]*(len(vertices)-1),PlotPath.CLOSEPOLY])
    return PathPatch(PlotPath(points,codes))

shapes = {k:patch(v[0]) for k,v in geometry['shapes'].items()}
outlines = [patch(v) for v in geometry['boundary'].values()]
places = {name:geometry['shapes'][towns.index[towns.Comune.eq(name)].item()][1:]
          for name in ['Milano','Vimercate','Merate','Bergamo']}
titles = [
    ('camera','Camera','19 politiche · 100% Camera'),
    ('camera_europee','Camera + europee','19 politiche e 10 europee · 50% ciascuna famiglia'),
    ('tutte_20','Aggiunta dei referendum','40% Camera · 40% europee · 20% referendum'),
    ('tutte_33','Stesso peso alle tre famiglie','Un terzo ciascuna · prova di sensibilità'),
]
fig,axes=plt.subplots(2,2,figsize=(13.2,12.4))
fig.subplots_adjust(left=.06,right=.954,top=.805,bottom=.158,wspace=.10,hspace=.235)
fig.text(.065,.95,'Quando allarghiamo il voto, cambiano i cluster?',fontfamily='DejaVu Serif',fontsize=28)
fig.text(.067,.903,'Quattro gruppi su ogni carta. I colori sono abbinati alla soluzione della Camera per rendere leggibili i passaggi.',
         fontsize=10.6,color=MUTED)
fig.text(.067,.871,f'{len(complete):,}'.replace(',','.')+' comuni con dati completi usati per stimare tutte le mappe. Le serie parziali ammissibili sono assegnate dopo.',
         fontsize=10.1,color=MUTED)
for ax,(key,title,subtitle) in zip(axes.flat,titles):
    labels=assignments[key].reindex(shapes.keys())
    ax.add_collection(PatchCollection(list(shapes.values()),facecolors=[PALETTE.get(i,MISSING) for i in labels],
                                     edgecolors=PAPER,linewidths=.22))
    ax.add_collection(PatchCollection(outlines,facecolors='none',edgecolors=INK,linewidths=.51,alpha=.61))
    ax.set(xlim=(0,geometry['width']),ylim=(geometry['height'],0),aspect='equal')
    ax.axis('off')
    ax.set_title(title,loc='left',pad=23,fontsize=14.5,weight='bold')
    ax.text(0,1.016,subtitle,transform=ax.transAxes,color=MUTED,fontsize=9.4)
    for name,(offset,align) in {
        'Milano':((-5,-4),'right'),'Vimercate':((5,-4),'left'),'Merate':((5,5),'left'),'Bergamo':((5,1),'left')
    }.items():
        x,y=places[name]
        ax.scatter(x,y,s=17 if name=='Vimercate' else 12,facecolor=INK,edgecolor=PAPER,linewidths=.7,zorder=4)
        ax.annotate(name,(x,y),xytext=offset,textcoords='offset points',ha=align,va='center',fontsize=7.6,
                    weight='bold' if name=='Vimercate' else 'normal',
                    bbox={'facecolor':PAPER,'edgecolor':'none','alpha':.88,'pad':1.1},zorder=5)
fig.legend(handles=[Patch(facecolor=PALETTE[i],label=label) for i,label in [
    (1,'C1 · Debolezza persistente'),(2,'C2 · Recupero relativo'),
    (3,'C3 · Riallineamento verso destra'),(4,'C4 · Vantaggio storico in erosione'),
]]+[Patch(facecolor=MISSING,label='Dati insufficienti')],
           loc='lower center',bbox_to_anchor=(.51,.075),ncol=3,fontsize=9.4,
           frameon=False,handlelength=1.1,columnspacing=1.65)
fig.text(.066,.041,'Referendum: Sì 2016, affluenza sulla cittadinanza 2025 e No sulla giustizia 2026.',
         fontsize=9.3,color=MUTED)
fig.savefig(HERE/'cluster-camera-europee-referendum.png',dpi=180)
plt.close(fig)
