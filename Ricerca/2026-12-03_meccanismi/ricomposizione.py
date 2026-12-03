import pandas as pd

from dati import ADMIN, REFORM, save

ROLE = {"sindaco":0,"assessore":1,"consigliere":2}
FAMILY = {"DC":"ex DC", "PPI":"ex DC", "CCD":"ex DC","CDU":"ex DC","UDC":"ex DC",
          "Margherita":"ex DC", "CENTRO CRISTIANO DEMOCRATICO":"ex DC",
          "PCI":"linea PCI-PDS-DS","PCI/PDS":"linea PCI-PDS-DS","PDS":"linea PCI-PDS-DS","DS":"linea PCI-PDS-DS",
          "MSI":"linea MSI-AN","AN":"linea MSI-AN"}


def main():
    cols = ["istat2026","sede_storica","id_persona","anno","ambito","ruolo","partito","data_elezione"]
    raw=pd.read_parquet(ADMIN/"elaborati/cariche-annuali.parquet",columns=cols)
    raw=raw[raw.id_persona.notna()&raw.ruolo.isin(ROLE)].copy()
    raw["priorita"]=raw.ruolo.map(ROLE)
    before=raw[raw.anno.le(1992)].sort_values(["anno","priorita"],ascending=[False,True]).drop_duplicates("id_persona")
    prior=before.set_index("id_persona").partito
    post=raw[raw.ambito & raw.data_elezione.ge(REFORM) & raw.data_elezione.dt.year.le(2001)]
    dates=post[["sede_storica","data_elezione"]].drop_duplicates().sort_values("data_elezione")
    dates["ordine"]=dates.groupby("sede_storica").cumcount()+1
    dates=dates[dates.ordine.le(2)]
    soon=post.merge(dates,on=["sede_storica","data_elezione"],validate="m:1")
    key=["istat2026","sede_storica","data_elezione","ordine"]
    soon=soon[soon.anno.eq(soon.groupby(key).anno.transform("min"))].sort_values("priorita")
    soon=soon.drop_duplicates(key+["id_persona"])
    soon["partito_precedente"]=soon.id_persona.map(prior).fillna("prima osservazione dal 1993")
    soon["famiglia_precedente"]=soon.partito_precedente.map(FAMILY).fillna(soon.partito_precedente)
    soon["famiglia_successiva"]=soon.partito.map(FAMILY).fillna(soon.partito)
    table=soon.groupby(key+["ruolo","partito_precedente","partito","famiglia_precedente","famiglia_successiva"]).size()
    save(table.rename("persone"),"ricomposizione-primi-due-rinnovi")
    print("Rinnovi amministratori",len(dates),"righe aggregate",len(table))


if __name__=="__main__":
    main()
