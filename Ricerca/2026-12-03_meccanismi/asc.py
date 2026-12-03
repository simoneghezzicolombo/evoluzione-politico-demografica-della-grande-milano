from collections import defaultdict

import jpype
import numpy as np
import pandas as pd

from dati import OUT, ROOT, historical_map, read, save

LOCAL = ROOT / "fonti-locali"
DB = LOCAL / "asc/app/Databases"
CLASSES = ["0","1","2","3–5","6–9","10–19","20–49","50–99","100–199","200–499","500–999","1000+"]
MICRO = set(CLASSES[:5])
BIG = set(CLASSES[9:])


def load_jvm():
    runtime = next((LOCAL / "jre").rglob("jvm.dll"), None)
    if runtime:
        jpype.startJVM(str(runtime), classpath=list(map(str, (LOCAL / "jackcess").glob("*.jar"))),
                       convertStrings=True)
    else:
        jpype.startJVM(classpath=list(map(str, (LOCAL / "jackcess").glob("*.jar"))), convertStrings=True)


def op(name):
    builder = jpype.JClass("com.healthmarketscience.jackcess.DatabaseBuilder")
    file = jpype.JClass("java.io.File")(str(DB / f"{name}.mdb"))
    return builder(file).setReadOnly(True).open()


def extract():
    _, codes = historical_map()
    codes_int = {int(code): value for code,value in codes.items() if code.isdigit()}
    batches, audit = [], []
    for year in (1971,1981,1991):
        audit_name = f"Industria{year}.mdb"
        with op(f"Industria{year}") as database:
            for grain in ("UL","IMP") if year != 1971 else ("UL",):
                table = database.getTable(grain)
                by_cell = defaultdict(lambda: [0,0])
                columns = {c.getName().upper():c.getName() for c in table.getColumns()}
                counts = columns[f"{grain}_{year%100}"]
                jobs = columns[f"ADD_{grain}_{year%100}"]
                for row in table:
                    old = row.get("N_ISTAT")
                    if old is None:
                        continue
                    code = codes_int.get(int(old))
                    if code is None:
                        continue
                    size = row.get("CLA_ADD")
                    sector = row.get(columns["ATECO3"])
                    legal = row.get("IMP_IST")
                    art = row.get("ARTIG")
                    if size is None or sector is None or legal is None:
                        continue
                    dimension = int(size)
                    if dimension < 1 or dimension > len(CLASSES):
                        continue
                    add = int(row.get(jobs) or 0)
                    qty = int(row.get(counts) or 0)
                    by_cell[(code,int(old),int(sector),int(legal),int(art) if art is not None else -1,dimension)][0] += qty
                    by_cell[(code,int(old),int(sector),int(legal),int(art) if art is not None else -1,dimension)][1] += add
                rows = [(year,grain,c,str(o).zfill(6),a,l,h,CLASSES[s-1],qty,add)
                        for (c,o,a,l,h,s),(qty,add) in by_cell.items()]
                batches.extend(rows)
                audit.append((audit_name,grain,int(table.getRowCount()),len(rows)))
                print(year,grain,len(rows),flush=True)
    frame = pd.DataFrame(batches, columns=["anno","base","istat2026","istat_fonte","ateco3","imp_ist",
                                          "artig","classe","unita","addetti"])
    frame["manifattura"] = frame.ateco3.floordiv(10).between(15,37)
    save(frame.groupby(["anno","base","istat2026","imp_ist","artig","classe","manifattura"])[["unita","addetti"]]
        .sum(), "asc-classi-dimensionali")
    pd.DataFrame(audit,columns=["archivio","tabella","righe_nazionali","celle_perimetro"]).to_csv(
        OUT/"asc-audit.csv",index=False)
    return frame


def indicators(frame):
    base = frame[frame.imp_ist.eq(1)]
    total = base.groupby(["anno","base","istat2026"])[["addetti","unita"]].sum()
    mfg = base[base.manifattura]
    by_manif = mfg.groupby(["anno","base","istat2026"])[["addetti","unita"]].sum()
    profile = total.join(by_manif.add_suffix("_manif"))
    for name, mask in (
        ("micro",mfg.classe.isin(MICRO)),
        ("grandi",mfg.classe.isin(BIG)),
        ("artigiani",mfg.artig.eq(1)),
    ):
        jobs = mfg[mask].groupby(["anno","base","istat2026"]).addetti.sum()
        profile[f"addetti_manif_{name}"] = jobs.reindex(profile.index).fillna(0)
        profile[f"quota_manif_{name}"] = profile[f"addetti_manif_{name}"].div(profile.addetti_manif)
    profile["addetti_ul_manif"] = profile.addetti_manif.div(profile.unita_manif)
    save(profile,"asc-indicatori-industria")

    # Independent check: compare workplace counts against the 1991 Census sections.
    current = read(OUT/"struttura-produttiva-1991.csv").set_index("istat2026")
    test = profile.xs((1991,"UL")).join(current[["tot_addetti","tot_ul"]])
    test["scarto_addetti"] = test.addetti-test.tot_addetti
    test["scarto_ul"] = test.unita-test.tot_ul
    save(test[["addetti","tot_addetti","scarto_addetti","unita","tot_ul","scarto_ul"]],"asc-verifica-cis1991")
    print("Corrispondenza 1991",len(test),test.scarto_addetti.eq(0).sum(),test.scarto_ul.eq(0).sum(),flush=True)
    return profile


if __name__ == "__main__":
    load_jvm()
    indicators(extract())
