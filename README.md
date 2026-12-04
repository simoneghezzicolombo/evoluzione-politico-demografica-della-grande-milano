# Evoluzione politico-demografica della Grande Milano

Atlante elettorale e demografico di 1.243 comuni nelle dieci province della Grande Milano. Comprende 30 elezioni dal 1946 al 2024, tre consultazioni referendarie, serie demografiche, pendolarismo e indicatori comunali.

- [Apri l’atlante](https://simoneghezzicolombo.github.io/evoluzione-politico-demografica-della-grande-milano/)
- [CSV pronti per l’analisi](Basi%20di%20lavoro/Mosaico10PV)
- [Registro di provenienza](fonti.csv)
- [Archivi delle fonti originali](https://github.com/simoneghezzicolombo/evoluzione-politico-demografica-della-grande-milano/releases/latest)

L’atlante funziona offline da `index.html`. Per rigenerarlo dai dati e dai sorgenti inclusi, esegui `python build.py`.

Fonti principali: Istat, Ministero dell’Interno e archivi Eligendo, Electio Italia, Dipartimento delle Finanze e Regione Lombardia. I dati originari mantengono le condizioni di riutilizzo dei rispettivi enti. Il perimetro segue le dieci province di MetroMosaic.

## Documentazione e verifica

- [METROmosaic · Primo rapporto, febbraio 2025](https://www.metromosaic.polimi.it/documents/primo_report_metromosaic-07_02_2025.pdf)
- [METROmosaic · Secondo rapporto, ottobre 2025](https://www.metromosaic.polimi.it/documents/secondo_report_metromosaic-27_10_2025.pdf)
- [SHA-256 degli archivi allegati](SHA256SUMS)

I quattro ZIP si possono estrarre nella stessa cartella. I nomi e le posizioni dei file corrispondono al registro delle fonti.

Il saldo storico dell’atlante usa la classificazione rivista del 4 dicembre 2026. Il [dossier di confronto](Ricerca/2026-12-04_grafici-ricodifica/) documenta la codifica precedente e i risultati della revisione.
