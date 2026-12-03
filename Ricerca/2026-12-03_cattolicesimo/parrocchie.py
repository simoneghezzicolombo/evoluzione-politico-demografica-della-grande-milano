from collections import defaultdict
from difflib import get_close_matches
import re

import pandas as pd

from dati import OUT, ROOT, REPO, norm, read, save


def dictionaries():
    route=read(REPO/"Basi di lavoro/Amministratori locali/elaborati/raccordo-territoriale.csv")
    route=route.dropna(subset=["istat2026"])
    names=defaultdict(set)
    historical=defaultdict(set)
    for row in route.itertuples(index=False):
        n=norm(row.DESCRIZIONE_COMUNE)
        region={"MB":"MI","LC":"CO","LO":"MI"}.get(row.SIGLA_PROVINCIA,row.SIGLA_PROVINCIA)
        names[n].add(row.istat2026)
        historical[region,n].add(row.istat2026)
    return names,historical


def parish_ocr():
    names, historical=dictionaries()
    provinces={"BERGAMO":"BG","COMO":"CO","MILANO":"MI","PAVIA":"PV","VARESE":"VA"}
    files=ROOT/"fonti-locali/ocr"
    entries=[]
    province=None
    header=None
    possible=None
    previous=0
    # Corrigenda compare the damaged OCR line with the sequence in the decree.
    fixes={(4,"a",42):110,(5,"a",41):148,(10,"b",30):335,(22,"a",6):839,
           (22,"a",8):840,(22,"a",33):850,(28,"a",18):1071,(28,"a",32):1078}
    for page in range(1,29):
        for col in ("a","b"):
            path=files/f"{col}-{page:02}.txt"
            for i,line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(),1):
                line=line.strip()
                nk=norm(line)
                if re.match(r"^ART 2\b",nk):
                    return pd.DataFrame(entries,columns=["numero","pagina_pdf","colonna","riga_ocr",
                                                       "provincia_1986","luogo_ocr","istat2026","qualita_ocr"])
                if nk.startswith("PROVINCIA") and nk.split()[-1] in provinces:
                    province=provinces[nk.split()[-1]]
                    header,possible=None,None
                    continue
                m=re.match(r"^([0-9lIOo]{1,5})[.,)]?\s*(?:\s+)?Parrocchi",line,re.I)
                corrected=fixes.get((page,col,i))
                if m or corrected is not None:
                    value=corrected if corrected is not None else int(m[1].translate(
                        str.maketrans({"I":"1","l":"1","O":"0","o":"0","i":"1","L":"1"})))
                    if value<1 or value>1103:
                        continue
                    if possible is not None:
                        header=possible
                        possible=None
                    if header is None:
                        continue
                    location,codes,quality=header
                    code=next(iter(codes)) if len(codes)==1 else None
                    if corrected is not None:
                        quality += ", numero verificato"
                    if value<=previous:
                        quality += ", numero fuori sequenza"
                    entries.append((value,page,col,i,province,location,code,quality))
                    previous=value
                    continue
                if len(nk)>1 and len(nk)<50 and not any(c.isdigit() for c in nk):
                    text=norm(line)
                    if text in names and re.match(r"^[A-ZÀ-Ú]",line) and (line.endswith(":") or len(line.split())<=4):
                        codes=historical.get((province,text),names[text])
                        possible=(line,codes,"testata esatta" if line.endswith(":") else "testata senza due punti")
                    elif line.endswith(":") and len(line.split())<=6:
                        options=get_close_matches(text,[key for prov,key in historical if prov==province],n=2,cutoff=.85)
                        codes=historical.get((province,options[0]),set()) if len(options)==1 else set()
                        possible=(line,codes,"testata OCR simile" if codes else "testata senza raccordo")
    raise RuntimeError("Fine dell'articolo 1 non trovata")


def main():
    data=parish_ocr()
    assert data.numero.tolist()==list(range(1,1104))
    assert data.istat2026.notna().all()
    save(data,"parrocchie-milano-1986-verifica-ocr")
    known=data[data.istat2026.notna()]
    town=known.groupby("istat2026").size().rename("parrocchie_riconosciute_ocr").to_frame()
    town["righe_testata_esatta"]=known[known.qualita_ocr.eq("testata esatta")].groupby("istat2026").size()
    panel=read(OUT/"pannello-comunale.csv").set_index("istat2026")
    town=town.join(panel[["comune","pop_censimento_1991"]])
    town["parrocchie_10mila"]=10000*town.parrocchie_riconosciute_ocr/town.pop_censimento_1991
    save(town,"parrocchie-milano-1986-comuni",True)
    residual=sorted(set(range(1,1104))-set(data.numero))
    print("OCR",len(data),data.numero.nunique(),"mancanti",len(residual),residual[:120],
          "municipalità",len(town),"senza raccordo",data.istat2026.isna().sum(),
          "duplicati",data.numero.duplicated().sum())
    print(town[town.comune.isin(["Merate","Olgiate Molgora","Vimercate","Seregno","Milano"])].to_string())


if __name__=="__main__":
    main()
