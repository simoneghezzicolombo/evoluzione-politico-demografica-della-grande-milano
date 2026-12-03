import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from dati import OUT, SHAPE, MEMBER, read

BG="#f7f3e9"
INK="#26333d"
MUTED="#5c6e76"
RED="#b84348"
BLUE="#315985"
PALE="#abada1"
YEARS=[1994,1996,2001]


def clean(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0,colors=INK,labelsize=9)


def main():
    loc=read(OUT/"casi-universo.csv")
    f=read(OUT/"associazioni-condizionate.csv")
    data=gpd.read_file(f"zip://{SHAPE.as_posix()}!{MEMBER}",columns=["PRO_COM_T"])
    universe=read(OUT/"pannello-comunale.csv").istat2026
    data=data[data.PRO_COM_T.isin(universe)].merge(loc,left_on="PRO_COM_T",right_on="istat2026",how="left")
    left="conservatore, consolidamento a sinistra"
    right="conservatore, consolidamento a destra"
    high=data.forte_dc.eq(True)&data.conservatore.eq(True)

    fig=plt.figure(figsize=(13,7.2),facecolor=BG)
    fig.text(.06,.930,"Stessa tradizione democristiana, esiti diversi",fontsize=25,fontweight="bold",color=INK)
    fig.text(.06,.886,"Referendum del 1974 e 1981 · Camera 1994–2001 · dieci province della Grande Milano",
             fontsize=10.5,color=MUTED)
    gs=fig.add_gridspec(1,2,left=.064,right=.957,bottom=.18,top=.795,wspace=.31,width_ratios=[1.11,1])
    ax=fig.add_subplot(gs[0]); clean(ax)
    data.plot(ax=ax,color="#ede9df",edgecolor="#d5d4cb",linewidth=.22)
    data[high].plot(ax=ax,color=PALE,edgecolor="#f5f2e9",linewidth=.26)
    data[data.tipo.eq(left)].plot(ax=ax,color=RED,edgecolor=BG,linewidth=.32)
    data[data.tipo.eq(right)].plot(ax=ax,color=BLUE,edgecolor=BG,linewidth=.32)
    marks=data[data.comune.isin(["Civate","Levate","Aicurzio","Cremosano","Calcinate"])].copy()
    offsets={"Civate":(7,10),"Levate":(20,1),"Calcinate":(15,-13),"Cremosano":(12,-10),"Aicurzio":(-48,-14)}
    for _,row in marks.iterrows():
        p=row.geometry.representative_point()
        ax.annotate(row.comune,(p.x,p.y),xytext=offsets[row.comune],textcoords="offset points",
                    fontsize=8,color=INK,arrowprops={"arrowstyle":"-","color":MUTED,"lw":.6})
    ax.set_title("Comuni con forte DC e voto etico conservatore",loc="left",color=INK,fontweight="bold",fontsize=12,pad=11)
    ax.set_axis_off()
    handles=[Line2D([],[],marker="s",ls="",color=col,label=label) for col,label in
             [(RED,"Verso sinistra, 9"),(BLUE,"Verso destra, 40"),(PALE,"Altri percorsi, 251")]]
    ax.legend(handles=handles,ncol=1,loc="lower left",bbox_to_anchor=(0,-.165),frameon=False,
              fontsize=8.5,labelcolor=INK,columnspacing=.8,handletextpad=.2)

    ax=fig.add_subplot(gs[1]); clean(ax)
    families=[("popolari","PPI e liste popolari"),("lega","Lega"),("forza_italia","Forza Italia"),
              ("pds_ds","PDS / DS"),("ccd_cdu","CCD / CDU")]
    anchored=f[f.specifica.eq("completo")].set_index("esito")
    ax.axvline(0,color="#697a81",lw=.8)
    colors=["#9e7a5a","#487d79","#345b8b"]
    for i,year in enumerate(YEARS):
        for j,(family,name) in enumerate(families):
            key=f"quota_{family}_{year}"
            if key not in anchored.index:
                continue
            row=anchored.loc[key]
            y=j+(i-1)*.19
            ax.errorbar(row.beta_pp,y,xerr=[[row.beta_pp-row.bassa],[row.alta-row.beta_pp]],fmt="o",
                        color=colors[i],markersize=4,lw=1.2,capsize=2)
    ax.set_yticks(range(len(families)),labels=[n for _,n in families])
    ax.invert_yaxis()
    ax.set_xlim(-2.8,2.7)
    ax.set_xlabel("Punti di voto per +10 punti nell’indice referendario",fontsize=9.5,color=INK,labelpad=9)
    ax.grid(axis="x",color="#dcdbd0",linewidth=.7)
    ax.set_title("Associazioni a condizioni iniziali comparabili",loc="left",color=INK,fontweight="bold",fontsize=12,pad=11)
    handles=[Line2D([],[],marker="o",ls="",color=col,label=str(y)) for col,y in zip(colors,YEARS)]
    ax.legend(handles=handles,ncol=3,loc="upper center",bbox_to_anchor=(.5,-.129),frameon=False,
              fontsize=8.5,labelcolor=INK)
    fig.text(.064,.037,"Modelli su 1.212 comuni, effetti fissi di provincia e intervalli spaziali al 95%. Fonti Ministero dell’Interno e ISTAT.",
             color=MUTED,fontsize=8.8)
    fig.savefig(OUT/"cattolicesimo-e-riallineamento.png",dpi=165,facecolor=BG)
    plt.close(fig)


if __name__=="__main__":
    main()
