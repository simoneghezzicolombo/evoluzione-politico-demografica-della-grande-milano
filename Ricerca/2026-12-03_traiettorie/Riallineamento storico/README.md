# Riallineamento storico: élite locali e censimenti (versione esplorativa)

Destinazione proposta: `Basi di lavoro/Riallineamento storico/` nel repository Evoluzione politico-demografica della Grande Milano. Non sostituisce le basi già esistenti.

## Fonti e perimetro
- Ministero dell’Interno, DAIT: archivi amministratori comunali al 31 dicembre 1990, 1995 e 1997: https://dait.interno.gov.it/elezioni/open-data/dati-amministratori-locali-in-carica-al-31-dicembre-1990 ; analoghe pagine 1995 e 1997. File originali: `storico_amministratori_comuni31121990_0.csv`, `storico_amministratori_comuni31121995_0.csv`, `storico_amministratori_comuni31121997.csv`. Non redistribuiti qui: contengono dati nominativi.
- ISTAT, basi territoriali e variabili censuarie: https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/ ; `dati-cpa_1991`, `dati-cpa_2001.zip`, `dati-cpa_2011.zip`. Sezioni Lombardia/Piemonte aggregate al comune.
- Referendum storici, Ministero dell’Interno, Eligendo: `referendum-19740512.zip`, `referendum-19810517.zip`; dati elaborati nella fase precedente, da convalidare indipendentemente.
- Atlante Mosaico10PV: geografia 2026, 1243 comuni; gruppi territoriali dalla base dell’atlante, non ridefiniti.

## File
- `mosaico_elite_comunali_1990_1997.csv`: conteggi comunali, copertura e destinazioni degli amministratori con etichetta DC nel 1990, osservati nello stesso comune nel 1995/1997.
- `mosaico_elite_riepilogo_1990_1997.csv`: aggregati territoriali. I gruppi sono in parte sovrapposti; non sommarli.
- `mosaico_censimenti_1991_2011.csv`: indicatori censuari e codici storici validati tramite popolazione censuaria uguale a quella dell’atlante. Nessuna imputazione; fusioni non risolte escluse.
- `mosaico_censimenti_riepilogo_1991_2011.csv`: medie comunali semplici sui 1199 comuni con copertura triennale; denominatori non perfettamente armonizzati.
- `mosaico_con_elite_e_censimenti.csv`: base integrata, 1243 righe, 189 colonne (rimosse 6 colonne amministrative pilota). Conserva i campi delle analisi precedenti, anche quelli a raccordo provvisorio. Usare le nuove colonne code_1991, code_2001, code_2011 per analisi censuarie più restrittive.
- `mosaico1991_esteso_traiettorie.csv`, `mosaico1991_referendum_1974_1981.csv`: basi intermedie precedenti, ancora esplorative.
- `censimento_1991_lombardia_piemonte_comuni.csv`, `censimento_1991_dizionario.csv`: aggregazione comunale e definizioni originali delle variabili.
- due script Python: ricostruzione delle nuove elaborazioni. Installare pandas, numpy, xlrd; collocare le fonti originali nella stessa cartella degli script. In alternativa alla struttura repo `src/dati.json`, collocare nella stessa directory `atlante-mosaico10pv.html`. Eseguire prima `analisi_amministratori_1990_1997.py`, poi `integra_censimenti_1991_2011.py`. I file ZIP censuari originali e i CSV nominativi sono necessari e non sono inclusi. L’estrazione effettuata in questa sessione del 2001 ha usato FreeXL; il percorso alternativo xlrd nel codice non è stato eseguito qui.

## Limiti
Raccordo individuale esatto per nome e cognome normalizzati, data di nascita e comune; duplicazioni per cariche eliminate, etichette discordanti conservate come ambigue. La coorte è composta da persone con etichetta DC esatta (non tutte le etichette composite); non osservato non significa uscita dalla politica. Le rilevazioni sono snapshot, non storie complete. Etichette generiche CENTRO, LISTA CIVICA e IND non attribuite a schieramenti nazionali. Comuni storici associati per codice e nome o nome univoco; fusioni non ricostruite. 1995 e 1997 sono successivi al 1994, dunque non sono predittori antecedenti del riallineamento. Nessuna inferenza individuale sul voto.

Istruzione = (P47+P48)/P46; laureati = P47/P46. Il titolo terziario comprende alcuni diplomi non universitari secondo anno. Definizioni di attività professionale 1991 e occupazione 2001 non identiche. P101 del 1991 comprende i dipendenti, non sommare di nuovo dirigenti e impiegati al denominatore. Le variabili 2011 disponibili non consentono il confronto delle categorie professionali dettagliate. Fonti precedenti con raccordi provvisori non equivalgono a dati validati. Prima di pubblicazione scientifica: verificare cambi di confine e liste civiche, trattare autocorrelazione spaziale e controllare i risultati rispetto alle fonti originali.

Solo dati aggregati, nessun microdato METROmosaic o archivio nominativo.
