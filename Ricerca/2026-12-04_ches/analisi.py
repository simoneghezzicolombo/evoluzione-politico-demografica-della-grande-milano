"""Pilot using the Italian CHES waves that coincide with elections in the atlas."""
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
from io import BytesIO
import argparse

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
URL = 'https://github.com/chesdata/chesdata.github.io/releases/download/ches-trend/1999-2024_CHES_dataset_meansV2.csv'
SHA = '254384ab9f542bbaa62ec7e0dc36f2d0cc0471629c2c9587d0ecaed34914a033'
parser = argparse.ArgumentParser()
parser.add_argument('--ches', type=Path, help='Local copy of the official trend CSV')
args = parser.parse_args()
raw = args.ches.read_bytes() if args.ches else urlopen(URL,timeout=30).read()
if sha256(raw).hexdigest() != SHA:
    raise ValueError('CHES file differs from the verified release; review the mapping before use.')
axes = ['lrgen','lrecon','galtan','eu_position']
ches = pd.read_csv(BytesIO(raw))
ches = ches[ches.country.eq(8)].set_index(['year','party_id'],verify_integrity=True)
direct = {
    'europee_1999': {'FORZA ITALIA':815,'DEMOCRATICI SINISTRA':802,'LEGA NORD':811,'LISTA EMMA BONINO':820,
                     'I DEMOCRATICI':819,'RIFONDAZIONE COMUNISTA':803,'PPI (POP)':823,'CDU':818,
                     'COMUNISTI ITALIANI':836,'FED.DEI VERDI':808,'SDI':807,'MOV.SOC.TRICOLORE':821,
                     'CENTRO CRIST.DEM.':814,'RINNOVAMENTO IT-DINI':825,'SVP':827},
    'camera_2006': {'Forza Italia':815,'Lega Nord':811,'Alleanza Nazionale':805,'Rifondazione Comunista':803,
                    'Unione di Centro':814,'Federazione dei Verdi':808,'Di Pietro Italia dei Valori':828,
                    'Comunisti Italiani':836,'Partito Pensionati':830,'U.D.Eur Popolari':829,'Svp':827},
    'europee_2014': {'PARTITO DEMOCRATICO':837,'FORZA ITALIA':815,'MOVIMENTO 5 STELLE BEPPEGRILLO.IT':845,
                     'FRATELLI D’ITALIA - ALLEANZA NAZIONALE':844,'SVP':827},
    'europee_2019': {'LEGA SALVINI PREMIER':811,'PARTITO DEMOCRATICO':837,'MOVIMENTO 5 STELLE':845,
                     'FORZA ITALIA':815,'FRATELLI D’ITALIA':844,'SVP':827},
    'europee_2024': {'FRATELLI D’ITALIA':844,'PARTITO DEMOCRATICO':837,'LEGA SALVINI PREMIER':811,
                     'MOVIMENTO 5 STELLE':845,'SÜDTIROLER VOLKSPARTEI (SVP)':827},
}
proxy = {
    'europee_1999': {'AN - P.SEGNI':([805,826],'Media AN e Patto Segni'),
                     'PRI-LIB-ELDR.':([806],'PRI come proxy')},
    'camera_2006': {'L’Ulivo':([802,819],'Media DS e Margherita'),
                    'La Rosa Nel Pugno':([807,813],'Media SDI e Radicali'),
                    'Dem.Crist.-Nuovo Psi':([835],'Nuovo PSI come proxy')},
    'europee_2014': {'LEGA NORD-DIE FREIHEITLICHEN-BASTA EURO':([811],'Lega come proxy'),
                     'NUOVO CENTRO DESTRA - UDC':([848,814],'Media NCD e UDC'),
                     'L’ALTRA EUROPA CON TSIPRAS':([838,803],'Media SEL e Rifondazione'),
                     'SCELTA EUROPEA':([846,843],'Media Scelta Civica e Centro Democratico')},
    'europee_2019': {'+EUROPA - ITALIA IN COMUNE - PDE ITALIA':([813],'Radicali Italiani, componente di +Europa, come proxy'),
                     'LA SINISTRA':([838],'Sinistra Italiana come proxy')},
    'europee_2024': {'FORZA ITALIA - NOI MODERATI - PPE':([815],'Forza Italia come proxy'),
                     'ALLEANZA VERDI E SINISTRA':([850,838],'Media Europa Verde e Sinistra Italiana'),
                     'AZIONE - SIAMO EUROPEI':([849],'Azione come proxy'),
                     'STATI UNITI D’EUROPA':([832],'+Europa come proxy')},
}
def normalize(name):
    return ' '.join(name.replace('’',"'").casefold().split())

votes = pd.read_csv(REPO/'Basi di lavoro/Mosaico10PV/voti-di-lista-1946-2024.csv',sep=';',dtype={'Codice Istat':str})
votes = votes[votes.elezione.isin(direct)].copy()
links=[]
for election, frame in votes.groupby('elezione'):
    year=int(election[-4:])
    mappings={normalize(k):([v],'Diretta') for k,v in direct[election].items()}
    mappings.update({normalize(k):v for k,v in proxy[election].items()})
    counts=frame.groupby('lista').voti.sum()
    keys = {normalize(label) for label in counts.index}
    for key in mappings.keys()-keys:
        print('Voce definita senza voti nel perimetro:',election,key)
    for label,valid in counts.items():
        ids,method=mappings.get(normalize(label),([], 'Senza collegamento'))
        position=ches.loc[[(year,party) for party in ids],axes].mean() if ids else pd.Series(index=axes,dtype=float)
        links.append({'elezione':election,'lista':label,'quota_dieci_province':100*valid/counts.sum(),
                      'metodo':method, 'id_ches':'+'.join(map(str,ids)), **position.to_dict()})
crosswalk=pd.DataFrame(links)
crosswalk.to_csv(HERE/'raccordo-liste-ches.csv', index=False,float_format='%.6f')
votes=votes.merge(crosswalk,on=['elezione','lista'],validate='many_to_one')
for name in axes:
    votes[name+'_pesi']=votes.voti.where(votes[name].notna(),0)
    votes[name+'_somma']=votes.voti*votes[name].fillna(0)
votes['diretti']=votes.voti.where(votes.metodo.eq('Diretta'),0)
votes['diretti_lrgen']=(votes.voti*votes.lrgen).where(votes.metodo.eq('Diretta'),0)
counts=['voti','diretti','diretti_lrgen',*[a+s for a in axes for s in ('_pesi','_somma')]]
municipal=votes.groupby(['elezione','Codice Istat','Comune','Provincia'])[counts].sum()
def index(frame):
    out=pd.DataFrame(index=frame.index)
    out['copertura_diretta_pct']=100*frame.diretti/frame.voti
    out['lrgen_solo_dirette']=frame.diretti_lrgen/frame.diretti
    for axis in axes:
        out[axis]=frame[axis+'_somma']/frame[axis+'_pesi']
        out['copertura_'+axis+'_pct']=100*frame[axis+'_pesi']/frame.voti
    return out

local_index=index(municipal)
local_index.to_csv(HERE/'profili-ches-comuni.csv',float_format='%.6f')
groups=pd.read_csv(REPO/'Ricerca/2026-12-03_cluster/comuni.csv',dtype={'istat':str}).set_index('istat')
regions={'Dieci province':groups.index}
for name in ('Meratese','Brianza centrale allargata','Vimercatese'):
    regions[name]=groups.index[groups[name]]
for name in ('Merate','Olgiate Molgora','Vimercate','Milano'):
    regions[name]=groups.index[groups.Comune.eq(name)]
summary=[]
for name, members in regions.items():
    data=municipal[municipal.index.get_level_values('Codice Istat').isin(members)].groupby('elezione').sum()
    summary.append(index(data).assign(territorio=name))
summary=pd.concat(summary).reset_index()
summary['anno']=summary.elezione.str[-4:].astype(int)
summary.to_csv(HERE/'profili-ches-territori.csv',index=False,float_format='%.6f')
print(summary.round(2).to_string(index=False))

ink, paper, muted = '#233632','#f6f2e8','#5a675e'
fig,plots=plt.subplots(2,2,figsize=(12.2,8.5))
fig.patch.set_facecolor(paper)
fig.subplots_adjust(left=.085,right=.954,top=.739,bottom=.158,wspace=.22,hspace=.46)
fig.text(.065,.941,'Il voto europeo su quattro assi',fontfamily='DejaVu Serif',fontsize=31,color=ink)
fig.text(.067,.891,'CHES · Posizioni dei partiti votati, ponderate per i voti di lista',fontsize=11.8,color=muted)
palette={'Dieci province':'#5d6772','Meratese':'#16796c','Brianza centrale allargata':'#ae7332','Vimercate':'#963c58'}
for ax,axis,title,foot in zip(plots.flat,axes,
        ['Sinistra–destra generale','Sinistra–destra economica','Valori socioculturali','Integrazione europea'],
        ['Più alto = più a destra','Più alto = più orientato al mercato',
         'Più alto = più tradizionalista o autoritario','Più alto = più favorevole all’integrazione']):
    ax.set_facecolor(paper)
    ax.set_title(title,loc='left',fontweight='bold',fontsize=13.5,color=ink,pad=21)
    ax.text(0,1.016,foot,transform=ax.transAxes,color=muted,fontsize=9.1)
    ax.grid(axis='y',color='#d9d3c5',lw=.8)
    ax.set_axisbelow(True)
    ax.spines[['left','right','top']].set_visible(False)
    ax.spines['bottom'].set_color('#d9d3c5')
    ax.tick_params(length=0,colors=muted)
    ax.set_xticks([1999,2014,2019,2024])
    for name,color in palette.items():
        d=summary[summary.territorio.eq(name)&summary.elezione.str.startswith('europee')].sort_values('anno')
        label='Brianza centrale' if name=='Brianza centrale allargata' else name
        ax.plot(d.anno,d[axis],color=color,lw=2.2,marker='o',ms=4,
                ls=(0,(3,2)) if name=='Dieci province' else '-',label=label)
    ax.set_ylim((3.2,6) if axis=='eu_position' else (3.6,7))
fig.legend(handles=plots[0,0].get_legend_handles_labels()[0],loc='upper left',bbox_to_anchor=(.06,.856),
           ncol=4,frameon=False,fontsize=10.4,columnspacing=1.6)
fig.text(.086,.048,'Scale originali CHES: 0–10 per i primi tre assi e 1–7 per l’integrazione europea. Le linee uniscono soltanto le tornate osservate.',
         color=muted,fontsize=8.75)
fig.savefig(HERE/'ches-europee-quattro-assi.png',dpi=180)
