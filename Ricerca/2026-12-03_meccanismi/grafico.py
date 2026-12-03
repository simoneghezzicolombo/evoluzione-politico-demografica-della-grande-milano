import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dati import OUT, read

BG="#f7f4ec"
INK="#273642"
MUTED="#5c6e75"
GRID="#dadbd2"
COLORS={"Meratese":"#0b746b","Vimercatese":"#3f5d96"}
YEARS=[1994,1996,2001]


def style(ax):
    ax.set_facecolor(BG)
    for edge in ax.spines.values():
        edge.set_visible(False)
    ax.tick_params(length=0,colors=INK,labelsize=10)
    ax.set_axisbelow(True)


def comparison():
    d=read(OUT/"confronti-abbinati.csv")
    d=d[d.donatori.eq("Brianza centrale allargata") &
        d.specifica.eq("Storia, società e produzione") &
        d.area.isin(COLORS)].set_index(["area","indicatore"])
    cls=read(OUT/"profili-classi-dimensionali.csv")
    cls=cls[cls.anno.eq(1991)].set_index("area_o_comune")
    fig=plt.figure(figsize=(12,8),facecolor=BG)
    fig.text(.075,.945,"La svolta vista da comuni comparabili",fontsize=25,fontweight="bold",color=INK)
    fig.text(.075,.905,"Abbinamenti con comuni della Brianza centrale allargata, scelti su dati antecedenti al 1994",
             fontsize=10.5,color=MUTED)
    gs=fig.add_gridspec(2,2,left=.118,right=.95,top=.815,bottom=.12,wspace=.31,hspace=.61,height_ratios=[1,1.08])
    ax=fig.add_subplot(gs[0,0]); style(ax)
    ax.set_title("Referendum precedenti alla svolta",loc="left",fontweight="bold",color=INK,fontsize=12,pad=14)
    measures=["si_divorzio_1974","si_aborto_1981_mpv","si_aborto_1981_radicale"]
    labels=["Divorzio\n1974","Quesito MpV\n1981","Quesito radicale\n1981"]
    for i,(name,col) in enumerate(COLORS.items()):
        z=d.loc[name].scarto
        ax.bar(np.arange(3)+(.17 if i else -.17),z.reindex(measures),.32,color=col,label=name)
    ax.axhline(0,color="#7c8a8b",lw=.8)
    ax.set_xticks(np.arange(3),labels)
    ax.set_ylim(-3.3,6)
    ax.set_ylabel("Scarto del Sì, punti %",color=INK,fontsize=9.5)
    ax.grid(axis="y",color=GRID,linewidth=.7)

    ax=fig.add_subplot(gs[0,1]); style(ax)
    ax.set_title("Saldo sinistre − destre alla Camera",loc="left",fontweight="bold",color=INK,fontsize=12,pad=14)
    for name,color in COLORS.items():
        z=d.loc[name].scarto
        ax.plot(YEARS,[z[f"saldo_{y}"] for y in YEARS],"o-",lw=2.4,color=color,
                label=f"{name} · {int(d.loc[name].n_abbinati.max())} comuni")
        ax.plot(YEARS,[z[f"saldo_senza_lega_popolari_{y}"] for y in YEARS],"o--",lw=1.2,
                color=color,alpha=.72,markersize=3)
    ax.set_xticks(YEARS)
    ax.set_ylim(0,16.5)
    ax.set_ylabel("Punti sul confronto abbinato",color=INK,fontsize=9.5)
    ax.grid(axis="y",color=GRID,linewidth=.7)
    ax.legend(loc="lower right",frameon=False,fontsize=9,labelcolor=INK)
    ax.text(.02,-.26,"Tratteggio · Escluse Lega e liste popolari già nel saldo",transform=ax.transAxes,
            color=MUTED,fontsize=8.5)

    ax=fig.add_subplot(gs[1,:]); style(ax)
    towns=["Olgiate Molgora","Merate","Seregno","Vimercate"]
    ax.set_title("Addetti manifatturieri per dimensione del luogo di lavoro, 1991",
                 loc="left",fontweight="bold",fontsize=12,color=INK,pad=34)
    profile=cls.loc[towns]
    small=profile.quota_micro_media.to_numpy()*100
    large=profile.quota_grandi_media.to_numpy()*100
    middle=100-small-large
    y=np.arange(4)
    for values,left,label,col in [(small,0,"0–9 addetti","#669d88"),(middle,small,"10–199 addetti","#c3d0c8"),
                                  (large,small+middle,"200+ addetti","#3f5f76")]:
        ax.barh(y,values,left=left,color=col,height=.6,label=label)
        positions=np.broadcast_to(left,values.shape)
        for yi, w, start in zip(y,values,positions):
            if w>=6:
                ax.text(start+w/2,yi,f"{w:.0f}%",va="center",ha="center",color="white" if col=="#3f5f76" else INK,
                        fontweight="bold",fontsize=9)
    ax.set_yticks(y,towns)
    ax.set_xlim(0,100)
    ax.set_xticks([0,25,50,75,100],["0%","25%","50%","75%","100%"])
    ax.invert_yaxis()
    ax.legend(ncol=3,loc="lower left",bbox_to_anchor=(0,1.01),frameon=False,fontsize=8.7,labelcolor=INK)
    fig.text(.075,.033,"Fonti · Eligendo, ISTAT (Atlante statistico dei comuni), basi Mosaico10PV",fontsize=9,color=MUTED)
    fig.savefig(OUT/"meccanismi-a-confronto.png",dpi=170,facecolor=BG)
    plt.close(fig)


if __name__=="__main__":
    comparison()
