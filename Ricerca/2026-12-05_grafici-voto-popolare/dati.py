"""Build aggregate vote shares and observed 1994 transitions for the figures."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ADMIN = REPO / "Basi di lavoro/Amministratori locali"
sys.path.insert(0, str(ADMIN))
from base import geographic  # noqa: E402

STAGES = {
    1992: ("camera_1992", "Dc"), 1994: ("camera_1994", "P.POPOLARE ITALIANO"),
    1996: ("camera_1996", "Pop-Svp-Pri-Ud-Prodi"), 2001: ("camera_2001", "La Margherita"),
    2006: ("senato_2006", "DL.LA MARGHERITA"), 2008: ("camera_2008", "Partito Democratico"),
    2024: ("europee_2024", "PARTITO DEMOCRATICO"),
}
PARTIES = {1: "Forza Italia", 2: "PDS", 3: "PPI", 4: "AN", 5: "Rifondazione", 6: "Lega Nord",
           7: "Verdi", 9: "Patto", 16: "Patto", 28: "Verdi"}
ORDER = ["PDS", "Rifondazione", "Verdi", "PPI", "Patto", "Forza Italia", "Lega Nord", "AN", "Altre scelte"]
SENATE_CROSSWALK = {
    ("MONZA", "TRUGGIO"): "108043",
    ("BERGAMO", "COSTA DI SERINA"): "016247",
    ("LECCO", "TORRE DE' BUSI"): "016215",
}


def historical(senate):
    if sha256(senate.read_bytes()).hexdigest() != "f56ca3ac325265d82b809386fe104c00c0cf7e5eb0c07cbb45d79d1b738e3fd7":
        raise ValueError("Versione dell’archivio del Senato diversa da quella verificata")
    areas = pd.read_csv(REPO / "Ricerca/2026-12-03_cluster/comuni.csv", dtype={"istat": str}).set_index("istat")
    groups = {"Meratese": areas.index[areas.Meratese],
              "Brianza centrale": areas.index[areas["Brianza centrale allargata"] & ~areas.Meratese],
              "Dieci province": areas.index}
    for town in ["Vimercate", "Olgiate Molgora"]:
        groups[town] = areas.index[areas.Comune.eq(town)]
    source = REPO / "Basi di lavoro/Mosaico10PV/voti-di-lista-1946-2024.csv"
    raw = pd.read_csv(source, sep=";", dtype={"Codice Istat": str}).rename(columns={"Codice Istat": "istat"})
    with ZipFile(senate) as archive:
        sen = pd.read_csv(archive.open("senato_italia-20060409.txt"), sep=";", dtype=str, encoding="cp1252")
    sen = sen[sen.REGIONE.isin(["LOMBARDIA", "PIEMONTE"])].copy()
    sen = sen.join(geographic(sen, "COMUNE", "PROVINCIA"))
    for (province, town), istat in SENATE_CROSSWALK.items():
        sen.loc[sen.PROVINCIA.eq(province) & sen.COMUNE.eq(town), "istat2026"] = istat
    assert areas.index.isin(sen.istat2026).all()
    sen["voti"] = pd.to_numeric(sen.VOTI_LISTA.str.strip())
    sen["lista"] = sen.LISTA.str.strip()
    sen = sen.rename(columns={"istat2026": "istat"}).assign(elezione="senato_2006")
    ballots = pd.concat([raw[["istat", "elezione", "lista", "voti"]], sen[["istat", "elezione", "lista", "voti"]]])
    series = []
    for year, (election, party) in STAGES.items():
        records = ballots[ballots.elezione.eq(election)]
        for area, members in groups.items():
            data = records[records.istat.isin(members)]
            total = data.voti.sum()
            items = [party, "DEMOCRATICI SINISTRA", "UNIONE DI CENTRO"] if year == 2006 else [party]
            for label in items:
                votes = data.loc[data.lista.eq(label), "voti"].sum()
                assert 0 < votes <= total
                series.append(dict(anno=year, elezione=election, area=area, lista=label, voti=votes,
                                   valido=total, comuni=data.istat.nunique(), quota=100 * votes / total))
    return pd.DataFrame(series)


def survey(ees):
    if sha256(ees.read_bytes()).hexdigest() != "86a304267ee6f39864680cedfa1a4fdbea67c9e99eff39e0466acbf283ab5a85":
        raise ValueError("Versione EES diversa da quella verificata")
    fields = "country migrants survey v3 v347 v91_ita v17_ita".split()
    a = pd.read_stata(ees, columns=fields, convert_categoricals=False)
    a = a.query("country == 5 and migrants == 0 and v347 >= 18 and survey in [411, 420]").copy()
    for variable, contest in [("v91_ita", "camera"), ("v17_ita", "europee")]:
        votes = a[variable]
        a[contest] = votes.map(PARTIES).fillna("Altre scelte").where(votes.between(1, 33) | votes.eq(94))
    paired = a.dropna(subset=["camera", "europee"])
    assert len(paired) == 1009 and paired.v3.gt(0).all()
    rows = paired.groupby(["camera", "europee"]).v3.agg(peso="sum", n="size").reindex(
        pd.MultiIndex.from_product([ORDER, ORDER], names=["camera", "europee"]), fill_value=0)
    rows["quota_del_campione_pct"] = 100 * rows.peso / rows.peso.sum()
    rows["quota_del_partito_di_marzo_pct"] = 100 * rows.peso / rows.groupby(level="camera").peso.transform("sum")
    assert np.isclose(rows.quota_del_campione_pct.sum(), 100)
    return rows.reset_index()


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("ees", type=Path)
    cli.add_argument("senato", type=Path)
    args = cli.parse_args()
    historical(args.senato).to_csv(HERE / "quote-storiche.csv", index=False, float_format="%.6f")
    survey(args.ees).to_csv(HERE / "flussi-ees-1994.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
