from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

here = Path(__file__).resolve().parent
repo = here.parent.parent
source = repo/'Basi di lavoro/Mosaico10PV'
atlas = json.loads((repo/'src/dati.json').read_text(encoding='utf-8'))
labels = pd.read_csv(source/'classificazione-saldo-storico-rivista.csv',sep=';')
labels.columns = ['elezione','lista','segno']
votes = pd.read_csv(source/'voti-di-lista-1946-2024.csv',sep=';')
vote = votes.merge(labels, how='left', validate='many_to_one')
assert vote.segno.notna().all()
totals = vote.groupby(['elezione','segno']).voti.sum().unstack(fill_value=0)
shares = (100*totals.div(totals.sum(axis=1),axis=0)).rename(columns={-1:'destra',0:'altre',1:'sinistra'})
dates = pd.DataFrame(atlas['dates']).set_index('key')[['year','family']]
data = dates.join(shares)
data['saldo_dieci_province'] = data.sinistra-data.destra
data['saldo_italia'] = pd.Series({k:r['italia'] for k,r in atlas['orientation'].items()})
expected = pd.Series({k:r['province'] for k,r in atlas['orientation'].items()})
assert (data.saldo_dieci_province-expected).abs().max()<1e-8
data['scarto_dall_italia'] = data.saldo_dieci_province-data.saldo_italia
data.to_csv(here/'serie-dieci-province.csv',index_label='elezione',float_format='%.6f')
print(data.round(2).to_string())
print('Camera 1992 matters:')
a=vote[vote.elezione.eq('camera_1992')]
print((100*a.groupby('lista').voti.sum()/a.voti.sum()).nlargest(7).round(2).to_string())

ink, paper, muted = '#253531','#f5f2e9','#53625b'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':ink,
                     'axes.facecolor':paper,'figure.facecolor':paper,'savefig.facecolor':paper,
                     'xtick.color':muted,'ytick.color':muted})
fig,axes=plt.subplots(2,2,figsize=(13.5,9),gridspec_kw={'width_ratios':[1.2,1]})
fig.subplots_adjust(left=.077,right=.965,top=.785,bottom=.15,hspace=.38,wspace=.16)
fig.text(.065,.946,'La traiettoria delle dieci province',fontfamily='DejaVu Serif',fontsize=33)
fig.text(.067,.898,'Il cambio di sistema del 1994 e il divario con l’Italia',fontsize=12,color=muted)
left_color, right_color, other_color = '#a04437','#315c86','#82734d'
for j,(family,name) in enumerate([('camera','Camera · 1948–2022'),('europee','Europee · 1979–2024')]):
    d=data[data.family.eq(family)]
    ax, balance = axes[:,j]
    ax.set_title(name,loc='left',weight='bold',fontsize=14,pad=11)
    balance.set_title('Saldo sinistra meno destra',loc='left',weight='bold',fontsize=12,pad=11)
    for panel in (ax,balance):
        panel.grid(axis='y',color='#d9d4c7',lw=.7)
        panel.set_axisbelow(True)
        panel.axvline(1994,color='#a08053',lw=1,ls=(0,(3,3)),alpha=.75,zorder=1)
        panel.spines[['left','right','top']].set_visible(False)
        panel.spines['bottom'].set_color('#d9d4c7')
        panel.tick_params(length=0)
        panel.set_xticks([1948,1963,1979,1994,2006,2022] if family=='camera' else [1979,1989,1994,2004,2014,2024])
    def line(panel, column, **style):
        for later, segment in d.groupby(d.year.ge(1994)):
            panel.plot(segment.year, segment[column], **(style if not later else dict(style, label='_nolegend_')))

    for key,color,label in [('sinistra',left_color,'Sinistra e centrosinistra'),
                            ('destra',right_color,'Destra e centrodestra'),('altre',other_color,'Liste fuori dal saldo')]:
        line(ax,key,color=color,lw=2,ls=(0,(3,2)) if key=='altre' else '-',marker='o',ms=3.5,label=label)
    ax.set(ylim=(0,66),yticks=[0,20,40,60])
    balance.axhline(0,color='#748077',lw=.85)
    line(balance,'saldo_dieci_province',color='#155b50',lw=2.5,marker='o',ms=4,label='Dieci province')
    line(balance,'saldo_italia',color='#596474',lw=1.6,ls=(0,(3,3)),label='Italia')
    balance.set(ylim=(-42,51),yticks=[-40,-20,0,20,40])
axes[0,0].set_ylabel('Quota dei voti validi (%)',fontsize=10)
axes[1,0].set_ylabel('Punti percentuali',fontsize=10)
fig.legend(handles=axes[0,0].get_legend_handles_labels()[0],loc='upper left',bbox_to_anchor=(.062,.86),ncol=3,fontsize=9.6,frameon=False)
fig.legend(handles=axes[1,0].get_legend_handles_labels()[0],loc='lower left',bbox_to_anchor=(.065,.068),ncol=2,fontsize=9.8,frameon=False)
fig.text(.077,.044,'Prima del 1994 i colori indicano famiglie politiche. La DC e le prime liste della Lega restano fuori dal saldo.',
         fontsize=9.2,color=muted)
fig.savefig(here/'traiettoria-dieci-province.png',dpi=180)
