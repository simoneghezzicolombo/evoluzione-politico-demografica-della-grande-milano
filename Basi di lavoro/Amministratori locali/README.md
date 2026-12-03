# Amministratori locali, 1986–2010

Materiali di ricerca per le dieci province dell’atlante. L’unità territoriale di
confronto è il comune del perimetro 2026. Per cariche, mandati e consultazioni si
mantiene anche la sede storica. I perimetri analitici sono in perimetri.json. Le
aree si sovrappongono per costruzione e le loro righe non vanno sommate.

## Fonti e riproduzione

- Anagrafe DAIT, 25 fotografie al 31 dicembre dal 1986 al 2010. I CSV nazionali
  originali rimangono in originali/amministratori. Il manifesto
  fonti-amministratori.csv conserva URL, dimensioni e SHA-256.
- Catalogo Eligendo, 117 ZIP comunali dal 1985 al 2010 e due ZIP referendari.
  fonti-eligendo.csv contiene i 119 link e le impronte. Il catalogo ha lacune
  per le tornate minori. Alcuni allegati sono legende o vuoti. Le amministrative
  del 1985 e del 1990 riportano risultati di lista, coerentemente con l’elezione
  indiretta del sindaco. Nelle altre tornate l’informazione sui candidati è
  quella esposta da Eligendo per il sindaco. Non è un elenco completo di tutti i
  candidati consiglieri.
- Censimenti della popolazione e dell’industria e servizi Istat, basi per
  sezione 1991 e 2001. I quattro ZIP dati-cpa_*.zip e dati-cis_*.zip in originali
  sono copie dei download pubblici già raccolti nell’archivio locale.
  I tracciati nelle fonti indicano le posizioni del codice comunale, del gruppo
  ATECO e degli addetti delle unità locali. Fonte
  https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/
- Le serie dell’atlante sono lette da Mosaico10PV. Vengono usati il voto di lista,
  il saldo migratorio interno Istat, i censimenti di popolazione e il
  pendolarismo. Il saldo migratorio 1991–1992 richiede entrambi gli anni e viene
  rapportato alla popolazione censuaria 1991. I valori 2001 e 2021 rimangono
  descrittivi quando l’esito di interesse è precedente.
- Raccordi territoriali. Prima si applicano fusioni e cambi di nome espliciti in
  raccordi-storici.csv, poi codice e denominazione concordanti, poi nome
  univoco nella provincia compatibile con le scissioni storiche. Il raccordo
  è riproducibile riga per riga in elaborati/raccordo-territoriale.csv. Le
  fusioni conservano gli enti costituenti. Gli alias storici sono una
  ricostruzione esplicita da sottoporre a convalida puntuale con SITUAS in
  caso di analisi di piccoli comuni. Le rettifiche minori di confine non sono
  scomposte per sezione. Fonte Istat https://situas.istat.it/web/
- Il repository pubblica le tabelle aggregate, i manifesti e il codice. I CSV
  nominativi originali, le carriere individuali e le tabelle con nominativi
  restano locali. Le tabelle elettorali pubbliche sono disponibili anche nelle
  versioni comune-elezione-eligendo-aggregata.csv e coalizioni-liste-aggregate.csv.
  Nessun input proviene dal questionario METROmosaic.

Installare le dipendenze in requirements.txt, quindi dalla cartella eseguire:

    python acquisisci.py
    python acquisisci_eligendo.py
    python -c "from base import load_panel, OUT; load_panel().to_parquet(OUT / 'cariche-annuali.parquet', index=False)"
    python risultati_comunali.py
    python analisi.py
    python verifiche.py
    python contesto.py
    python sintesi.py

Per riprodurre contesto.py servono anche i quattro ZIP Istat indicati sopra.
I dati già scaricati vengono riusati. I file e il sito fuori da questa cartella
rimangono invariati.

## Dizionario delle elaborazioni

| Tabella | Grana e campi essenziali |
| --- | --- |
| cariche-annuali.parquet | Riga fonte × anno. Conserva le colonne originali, numero di riga, sede storica, codice attuale, data di elezione, classe di carica, classe di etichetta e qualità del linkage. |
| persone.csv | Una riga per ID. Anno iniziale e finale, numero di anni osservati, sedi e ritorni osservati. |
| persona-anno.parquet | Una riga per ID e anno. Carica primaria per rango, numero di sedi, tipi di carica ed etichette osservate, prima presenza, ritorno, dati di profilo. |
| intervalli-osservati-per-sede.csv | Una riga per persona, sede e sequenza di fotografie annuali consecutive. |
| comune-anno.csv | Una riga per comune 2026 e anno. Copertura, numero di cariche e amministratori collegati, prime osservazioni, ritorni, profilo sociale. |
| comune-elezione-anagrafe.csv | Comune 2026 × sede storica × data di elezione registrata. Prima fotografia disponibile, composizione, centro/civica e continuità. |
| comune-elezione-eligendo.csv | Comune 2026 × sede storica × data × turno. Affluenza, elettori, candidati, eletti e flag di incoerenza delle ripetizioni. |
| candidati-sindaco.csv e liste-comunali.csv | Candidatura per turno e lista collegata con voti e seggi, quando presenti. Le ripetizioni dei voti del candidato in ogni lista non si sommano. |
| coalizioni-sindaci-eletti.csv e civiche-e-liste-con-evidenza.csv | Liste ufficialmente collegate al candidato, etichetta dichiarata della coalizione quando esplicita, fonti del controllo manuale, informazione mancante distinta. |
| transizioni-individuali.csv | Persona × comune d’origine. Ultima carica vista entro il 1992, primo incarico attribuito a un’elezione dopo la riforma osservato entro il 2005, ultima apparizione nell’intero periodo. |
| matrice-transizioni*.csv e tenuta-coorte-1992.csv | Matrici per territorio, famiglia o etichetta d’origine, carica, destinazione. Controllo con solo amministratori in carica nel 1992. |
| profili-prime-osservazioni.csv e prime-osservazioni-*.csv | Cohort della prima presenza negli archivi, con denominatori disponibili, distribuzioni per carica, professione, titolo, sede di nascita ed etichetta. |
| censimento-popolazione.csv e censimento-industria.csv | Indicatori per comune attuale e anno. Donne, residenti, titoli terziari e attività manifatturiere. Addetti delle unità locali d’impresa e addetti manifatturieri in sede di lavoro. |
| comune-analisi-integrata.csv | Una riga per comune attuale. Date del primo rinnovo e caratteristiche delle amministrazioni, voto, referendum, mobilità, pendolarismo, industria e demografia. |
| verifiche e qualità | qualità-annuale e qualità-eligendo (file qualita-*.csv), verifica-linkage, verifica-eletti-anagrafe e lessico provinciale delle etichette. |

## Regole analitiche e limiti

- L’ID è un hash deterministico di cognome e nome normalizzati e data di
  nascita valida. Comune e carica sono esclusi dalla chiave. Il collegamento è
  nazionale per chi ha almeno una presenza nelle dieci province. In caso di
  conflitto su genere registrato o nome del luogo di nascita, le righe restano
  nella fonte e sono escluse dal linkage analitico. Lo stesso nome e la stessa
  data con informazioni coerenti possono ancora nascondere omonimi. Le
  varianti ortografiche rimangono possibili mancati legami. Il luogo di nascita
  non è un indicatore di provenienza residenziale. La data di nascita rimane
  negli originali, mentre l’ID è una chiave tecnica di unione.
- La prima data è circoscritta a ciò che gli archivi mostrano. Il 1986 e il
  1987 hanno copertura più bassa. Un rientro è una ricomparsa dopo almeno una
  fotografia mancante. L’ultima apparizione non prova un’uscita definitiva.
  L’assenza di un nuovo incarico riportato dopo la riforma è distinta dalla
  mancata ricomparsa in qualunque carica, comprese quelle del mandato precedente.
- La riforma è entrata in vigore il 28 marzo 1993. La data di rinnovo varia per
  comune. Le classi di taglia usano la popolazione legale riportata a quel
  rinnovo. Un primo rinnovo osservato può seguire un rinnovo precedente
  sfuggito alle rilevazioni di fine anno. Il confronto con Eligendo verifica
  anche lo scarto di un giorno tra fonti.
- La classificazione delle formazioni conserva il lessico originale e
  separa PPI e altre filiazioni della DC da coalizioni esplicite. Un
  collegamento in Eligendo prova una candidatura comune in quella tornata.
  Una lista civica connessa a un candidato resta da qualificare quando
  l’orientamento della coalizione è incerto. Le note puntuali sono in
  fonti-civiche-casi.csv. I nomi delle liste possono cambiare da un archivio
  all’altro e tra province. Diverse combinazioni esplicite di partiti
  rimangono non classificate nel riepilogo.
- Prime osservazioni, genere e titolo si riferiscono agli incarichi registrati.
  Il riferimento censuario usa tutti i residenti (per il titolo, la popolazione
  in età censita per il quesito). Il confronto è descrittivo e include effetti
  di età e selezione delle cariche. La manifattura sul luogo di lavoro usa le
  divisioni ATECO 15–37 e unità locali d’impresa. Per il 1991 la manifattura
  dei residenti è rapportata agli attivi in condizione professionale, per
  il 2001 agli occupati, perciò le due misure non sono pienamente omogenee.
- Gli scarti del voto nazionale sono saldi di quote di voti di lista
  (sinistre meno destre) centrati sulle dieci province, a ciascuna tornata.
  Il 1992 viene presentato con le quote originali di DC e Lega, dato che
  la composizione delle famiglie di partito cambia. La classificazione del
  voto ha quindi una sensibilità alle tornate e alle liste di centro.
- Le regressioni sono descrittive. Ciascun rinnovo precede la finestra
  successiva del voto. Le pendenze sono punti di saldo associati a una
  deviazione standard, con covariate del periodo precedente, saldo iniziale
  ed effetti fissi di provincia. La sensibilità esclude ciascuna provincia
  a turno e i capoluoghi in una specifica separata. Gli intervalli
  riportati sono intervalli di sensibilità, non intervalli di confidenza.
  L’analisi non corregge per dipendenza spaziale.
