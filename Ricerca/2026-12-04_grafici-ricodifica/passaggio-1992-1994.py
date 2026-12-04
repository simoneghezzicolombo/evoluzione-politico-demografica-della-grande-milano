from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

here = Path(__file__).resolve().parent
source = here.parent.parent/'Basi di lavoro/Mosaico10PV/voti-di-lista-1946-2024.csv'
votes = pd.read_csv(source, sep=';')
keys = {
    'camera_1992': [['Pds','Rifondazione Comunista'], ['Psi'], ['Dc'],
                    ['Lega Lombarda'], ['Msi-Dn'], []],
    'camera_1994': [['PDS','RIFONDAZIONE COMUNISTA'], ['PSI'],
                    ['P.POPOLARE ITALIANO','PATTO SEGNI'], ['LEGA NORD'],
                    ['ALLEANZA NAZIONALE'], ['FORZA ITALIA']],
}
groups = ['PDS + Rifondazione','PSI','DC / PPI + Patto Segni','Lega Lombarda / Nord',
          'MSI / AN','Forza Italia','Altre liste']
rows = {}
for key,lists in keys.items():
    totals=votes[votes.elezione.eq(key)].groupby('lista').voti.sum()
    assert all(label in totals.index for names in lists for label in names)
    values=[100*totals.reindex(names).sum()/totals.sum() for names in lists]
    rows[key]=values+[100-sum(values)]
table=pd.DataFrame.from_dict(rows,orient='index',columns=groups)
table.to_csv(here/'liste-ponte-1992-1994.csv',index_label='elezione',float_format='%.6f')

ink,paper,muted='#233632','#f6f2e8','#5a675e'
palette=['#8c3d4c','#ca7180','#b68b53','#4e7856','#465175','#336285','#d9d3c6']
fig,ax=plt.subplots(figsize=(12.5,5.2))
fig.patch.set_facecolor(paper)
ax.set_facecolor(paper)
fig.subplots_adjust(left=.113,right=.945,top=.67,bottom=.29)
fig.text(.065,.903,'1992 → 1994. Cambia la scheda.',fontsize=32,fontfamily='DejaVu Serif',color=ink)
fig.text(.067,.81,'Dieci province · Camera · Quote dei voti validi di lista',fontsize=11.5,color=muted)
names=[
    ['PDS + PRC','PSI','DC','Lega Lombarda','MSI','','Altre liste'],
    ['PDS + PRC','PSI','PPI + Patto Segni','Lega Nord','AN','Forza Italia','Altre liste'],
]
for i,(date,row) in enumerate(table.iterrows()):
    y=1-i
    pos=0
    for j,amount in enumerate(row):
        if amount<=0:
            continue
        ax.barh(y,amount,left=pos,height=.53,color=palette[j],edgecolor=paper,linewidth=.9)
        if amount>=8:
            label=f'{names[i][j]}\n{amount:.1f}%'.replace('.',',')
            ax.text(pos+amount/2,y,label,ha='center',va='center',fontsize=9.4,color=ink if j in (2,6) else 'white',weight='bold')
        elif j in (1,4):
            ax.annotate(f'{names[i][j]} {amount:.1f}%'.replace('.',','),(pos+amount/2,y+.268),
                        xytext=(0,7),textcoords='offset points',ha='center',fontsize=8.7,color=ink)
        pos+=amount
ax.set(xlim=(0,100),ylim=(-.53,1.58),yticks=[1,0],yticklabels=['1992','1994'])
ax.set_xticks([])
ax.tick_params(axis='y',length=0,labelsize=14,pad=10,colors=ink)
ax.spines[:].set_visible(False)
fig.text(.113,.145,'PDS e Rifondazione restano attorno al 18%. Il PSI si riduce e Forza Italia entra con il 27%.',
         color=ink,fontsize=11.1,weight='bold')
fig.text(.113,.083,'Le quote sono confronti fra liste. Il grafico non rappresenta flussi di elettori.',
         color=muted,fontsize=9.5)
fig.savefig(here/'il-passaggio-1992-1994.png',dpi=190)
