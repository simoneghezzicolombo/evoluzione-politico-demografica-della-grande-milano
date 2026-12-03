# Meccanismi della divergenza elettorale nella Grande Milano

Indagine esplorativa del 3 dicembre 2026. Universo di 1.243 comuni nelle dieci province dell’atlante, geografia 2026. Base documentale di partenza: il diario di ricerca e gli script conservati in 2026-12-03_traiettorie (Git 103bd57), la nota sulle migrazioni interne e il pannello comunale degli amministratori 1986–2010. Sono pubblicati i risultati aggregati del lavoro esplorativo.

## Risultato in breve

Fra comuni che partono con una storia elettorale e una composizione sociale simili, il Meratese e il Vimercatese seguono tempi diversi. Le differenze referendarie precedono la svolta, ma hanno un potere predittivo aggiuntivo limitato. I profili sociali sono il blocco che più spesso riduce l’errore fuori campione rispetto alla storia politica. Le classi dimensionali effettive degli stabilimenti manifatturieri evidenziano differenze anche molto grandi tra i singoli comuni, con guadagni predittivi trascurabili dopo l’inclusione della struttura sociale ed economica. La cronologia mostra ricomposizioni locali rilevanti e diverse fra loro. La copertura delle coalizioni consiliare/amministrativa e delle provenienze migratorie limita ciò che si può attribuire a tali meccanismi.

## Confronti disegnati prima di guardare l’esito

La specifica principale usa dimensione e densità 1991, laureati, autonomi, occupazione residente nella manifattura, dimensione media delle unità locali manifatturiere, DC storica e nel 1992, erosione 1987–1992, PCI 1987, PSI e Lega 1992. Si abbinano fino a tre controlli con ripetizione, almeno due per target. Per ciascun comune, le differenze ammesse sono 5 punti per la DC 1992, 8 per la Lega 1992 e distanza massima pari a uno scarto standard medio quadratico sui predittori. I comuni sono ponderati ugualmente, poi i loro controlli ripartiti in quote uguali. L’estensione fuori dalla Brianza cerca in tutto il resto delle dieci province. Un’alternativa aggiunge i referendum all’abbinamento e un’altra usa solo storia politica. Il bilanciamento resta parziale, soprattutto sull’insediamento della Lega nel Vimercatese. I confronti sono diagnostici, senza interpretazione causale e senza errore standard per abbinamenti riusati e spazialmente correlati.

Contro la Brianza centrale allargata, nella specifica principale:

| Differenza media, punti | Meratese (22/24) | Vimercatese (25/30) |
| --- | ---: | ---: |
| DC 1992 | +0,4 | −0,1 |
| Lega 1992 | −1,0 | −3,9 |
| Sì all’abrogazione del divorzio, 1974 | +3,2 | −1,0 |
| Sì al quesito Movimento per la Vita, 1981 | +4,5 | −2,4 |
| Sì al quesito radicale, 1981 | +0,5 | −0,4 |
| Saldo sinistre − destre 1994 | +5,2 | +12,1 |
| Saldo 1996 | +7,1 | +13,9 |
| Saldo 2001 | +10,0 | +14,4 |
| Lista popolare 1994 / 1996 / 2001 | +1,1 / +1,5 / +2,8 | +1,5 / +1,3 / +1,7 |
| Lega 1994 / 1996 / 2001 | −2,2 / +1,0 / −0,8 | −5,0 / −6,4 / −3,9 |

Con i donatori esterni al confronto brianzolo, il Sì al quesito restrittivo rimane di circa 4 punti più alto nel Meratese e 2,7 più basso nel Vimercatese. I punti di partenza, soprattutto l’intensità della Lega nel 1992 e la composizione sociale, restano da considerare. Le differenze di affluenza rispetto ai donatori centrali sono sotto il mezzo punto nelle tre tornate principali. Il voto popolare segue il PPI nel 1994, la lista Popolari–SVP–PRI–UD–Prodi nel 1996 e La Margherita nel 2001. I nomi conservano le differenze di composizione. Il saldo alternativo esclude la Lega e sottrae le liste popolari quando comprese nel lato sinistro dell’indice (1996 e 2001).

## Validazione geografica

Modelli lineari regolarizzati con penalità fissa pari a 8 e standardizzazione stimata solo nel training. Campione comune di 1.204 comuni, identico per i blocchi principali e per le tre tornate. Dieci province lasciate fuori a turno. Due griglie traslate a maglia 180 unità della cartografia dell’atlante, accorpate in sei gruppi di celle, lasciando fuori dal training i punti a meno di 24 unità dai punti di test. Le coordinate sono le posizioni dei centri sulla cartografia dell’atlante e i parametri non sono distanze in chilometri. Controlli ulteriori con ponderazione per voti validi, OLS e restrizione a enti con un solo nome storico osservato. Per 1996/2001 c’è una specifica condizionata alla tornata immediatamente precedente. Nelle tabelle l’RMSE misura punti percentuali; l’R² è fuori campione rispetto alla media osservata del campione valutato.

Per il saldo, l’errore della sola storia elettorale scende indicativamente da 7,2 a 6,2 punti per il 1994 e da 9,4 a 7,8 per il 1996 aggiungendo tutti gli antecedenti. Togliendo a turno i blocchi, quello sociale contribuisce di circa 0,4–0,6 punti al 1994 e 0,9 al 1996 nelle tre validazioni. Con il voto precedente già noto, i margini sono inferiori. I referendum migliorano la previsione del PPI 1994 di circa 0,08–0,12 punti, ma incidono poco sul saldo generale. Le caratteristiche industriali hanno maggiore contributo nel 2001 rispetto al 1994. Dopo dimensione media, settore e covariate sociali, aggiungere micro-unità, grandi unità e artigianato modifica l’RMSE di pochi centesimi. L’interazione mirata fra il quesito restrittivo e il peso delle micro-unità non migliora la previsione del saldo. I residui presentano ancora autocorrelazione spaziale, Moran I intorno a 0,23, 0,24 e 0,37 per il saldo nei tre anni con il primo schema a blocchi; permutazioni solo diagnostiche. Non sono intervalli di confidenza per effetti causali.

## Ricomposizione e ordine degli eventi

- **Merate.** Merate al Centro vince nel 1995 e compare ancora come Centro nel 1999. La cronaca locale documenta il sostegno popolare iniziale, la successiva frattura tra correnti del PPI e la distinzione tra Merate al Centro e il Polo locale. L’etichetta Centro non è codificata come centrosinistra. La ricostruzione retrospettiva individua nel 2004 la prima vittoria civica di centrosinistra in città. La distanza elettorale del 2001 è dunque antecedente a quella vittoria. [Campagna del 1995](https://www.merateonline.it/notizie/146086/accadeva-30-anni-fa-155-febbraio-1995-elezioni-a-merate-l-rsquo-incognita-ppi-presentato-il-progetto-del-raddoppio-f-s) · [Risultati e liste del 1995](https://www.merateonline.it/notizie/148377/accadeva-30-anni-fa-157-aprile-1995-tutti-i-risultati-delle-elezioni-comunali-e-del-primo-consiglio-provinciale-lecco) · [Ricostruzione del passaggio al 2004](https://www.merateonline.it/notizie/148776/merate-se-n-rsquo-e-andato-l-rsquo-ex-sindaco-mario-nbsp-gallina-un-pilastro-politico-della-citt-a)
- **Vimercate.** Lega nel 1993, poi PDS, PPI e civiche di centrosinistra collegati allo stesso sindaco eletto nel 1997. Il vantaggio relativo alla Camera era già presente nel 1994. La coalizione del 1997 può essere studiata come consolidamento, non come antecedente di quel voto. [Profilo istituzionale e composizione della giunta](https://www.consiglio.regione.lombardia.it/wps/portal/crl/home/istituzione/I-Consiglieri/elenco-consiglieri/Dettaglio-consigliere/consiglieri-X-Legislatura/enrico-brambilla/enrico-brambilla)
- **Olgiate Molgora.** Lega nel 1993, centrosinistra con civiche nel 1997, quando solo 1 dei 17 amministratori era già osservato entro il 1992. L’articolo dell’8 maggio 2001 mostra un sostegno intercomunale all’Ulivo nel collegio e segnala attori di Olgiate, Merate e altri comuni. Le comunali del 13 maggio non entrano fra i predittori della Camera dello stesso giorno. [Cronaca coeva](https://www.merateonline.it/notizie/24835/i-sindaci-e-amministratori-a-cena-con-mauro-guerra)
- **Seregno.** Lega nel 1993 e coalizione di centrosinistra con civiche nel 1995 nell’archivio ufficiale. È un caso della Brianza centrale in cui l’alternanza locale si verifica comunque.
- Le date sono disponibili per 1.277 primi rinnovi e 1.260 secondi rinnovi in Eligendo, contando separatamente gli enti storici. Nel riepilogo, 448 primi rinnovi e 322 secondi hanno un orientamento esplicito o una prova documentale utilizzabile. I collegamenti nominali PPI/area popolare con la sinistra sono 3 al primo rinnovo e 28 al secondo, da leggere come minimi osservati. Le liste senza documentazione puntuale rimangono indeterminate. Le matrici di carriera sono distinte dalle composizioni delle liste vincenti. Le prime contano anche opposizioni e liste con etichette ambigue.

## Fonti e dati

- Camera e Costituente per lista 1946–2001: base dell’atlante. Nei file della Camera le percentuali di affluenza vengono pubblicate nel pannello solo se i voti validi di lista coincidono e i conteggi sono coerenti. La fonte dell’affluenza qui parte dalla Camera 1948. Il Fronte democratico popolare del 1948 e il PSU del 1968 si conservano come liste comuni, senza ripartire artificialmente i voti. PSIUP è distinto dal PSI dove si tratta di partiti separati. Nel 1992 PDS e PRC sono una serie distinta dal PCI. Volatilità 1983–1987 calcolata come metà della somma degli scarti assoluti delle quote per etichetta. Variazioni di denominazione possono entrare nella misura.
- Referendum. Sì 1974 per abrogare la legge sul divorzio. Sì 1981, quesito 4, favorevole alla proposta radicale di abrogazione parziale di vincoli e procedure della legge 194. Sì, quesito 5, favorevole alla proposta restrittiva promossa dal Movimento per la Vita. Tenere separati i due segnali. Risultati supplementari anche per 1978 (ordine pubblico e finanziamento pubblico dei partiti) e 1985 (scala mobile); non sono indicatori diretti di conservatorismo cattolico e restano fuori dal modello principale. [Risultati complessivi del Ministero](https://dait.interno.gov.it/documenti/referendum_risultati_complessivi_1946_2011_0.pdf) · [Corte costituzionale, sentenza 26/1981](https://www.cortecostituzionale.it/scheda-pronuncia/1981/26)
- Censimento 1991 per sezione: dati aggregati di popolazione e posizione professionale riutilizzati dalla cartella storica. Le quote professionali distinguono imprenditori, autonomi e coadiuvanti da dipendenti, senza contare due volte dirigenti, quadri e impiegati. Il settore dell’amministrazione pubblica nel censimento non misura tutto l’impiego pubblico. Per i luoghi di lavoro, estrazione indipendente del tracciato 34G ISTAT per divisione ATECO. [Basi territoriali ISTAT](https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/)
- Atlante statistico dei comuni, ASC 3.0. Dalle tabelle UL di Industria1971, Industria1981, Industria1991 e, come controllo distinto, IMP di Industria1981 e Industria1991. Ogni cella indica sede, settore ATECO, classe di addetti e tipo. Gli indicatori si riferiscono agli addetti manifatturieri delle unità locali di impresa. Micro 0–9; grandi almeno 200; artigiane solo nel 1981 e nel 1991. UL misura la sede di lavoro e IMP la sede dell’impresa, perciò le due distribuzioni vanno mantenute separate. Nel pannello 1991 ci sono 1.241 comuni e 1.149 corrispondenze esatte con il conteggio da sezioni sia per addetti sia per unità locali. La corrispondenza esatta viene usata come sensibilità, a causa delle differenze residue tra fonti. Le classi rispettano le somme compatibili con le soglie. [Atlante statistico dei comuni](https://www.istat.it/notizia/atlante-statistico-dei-comuni/)
- Id territoriale ottenuto dal raccordo storico della base amministrativa. Il pannello conserva le fusioni documentate; la verifica di un solo nome storico è una chiamata di sensibilità, non prova dell’immutabilità di ogni confine.

## Guida ai file

| File in risultati | Unità e contenuto |
| --- | --- |
| serie-camera.csv, affluenza-verifica.csv | Comune × anno, quote e conteggi di lista, affluenza controllata. |
| referendum-verificati.csv | Comune × data × quesito, conteggi, quota del Sì e affluenza. |
| structure-sociale-1991.csv e struttura-produttiva-1991.csv | Comune, composizione sociale, dimensione media, quote industriali. |
| asc-classi-dimensionali.csv e asc-indicatori-industria.csv | Comune, anno, unità di osservazione UL/IMP, classi dimensionali, addetti, classificazione artigiana. |
| asc-verifica-cis1991.csv e verifica-classi-dimensionali.csv | Confronto indipendente col tracciato 34G e limiti di addetti per classe. |
| base-comunale.csv e base-classi-dimensionali.csv | Base di lavoro per codice ISTAT 2026. Quote elettorali e referendarie 0–100; molte quote socioeconomiche e occupazionali 0–1. |
| comuni-comparabili.csv, confronti-abbinati.csv e bilanciamento.csv | Identità dei controlli, distanza, peso, differenze nelle quote e differenze standardizzate. |
| validazione-geografica.csv, validazione-classi-dimensionali.csv, collinearita.csv e moran-residui.csv | Specifiche fuori campione, accuratezza, collinearità e dipendenza spaziale residua. |
| primi-due-rinnovi.csv e ricomposizione-primi-due-rinnovi.csv | Date locali ufficiali e composizione di liste; transizioni aggregate per ruolo e sede storica. |
| meccanismi-a-confronto.png | Figura di lavoro sui confronti e sul profilo dei luoghi di lavoro. |

## Riproduzione

    python acquisisci.py
    python dati.py
    python ricomposizione.py
    python confronta.py
    python asc.py
    python dimensioni.py
    python grafico.py

Per la base comunale e le carriere servono gli elaborati locali in Basi di lavoro/Amministratori locali. La componente ASC legge i file .mdb in fonti-locali/asc/app/Databases, senza installare l’applicazione. Estrarli dallo zip pubblico dell’Atlante con innoextract. Sono necessari JPype1, Java 17 e i JAR Jackcess 4.0.7, Commons Lang 3.10 e Commons Logging 1.2 in fonti-locali/jackcess. Gli archivi originali rimangono in fonti-locali, esclusa dallo staging automatico. Gli output di questa cartella sono aggregati e non incorporano dati nominativi degli amministratori o il questionario METROmosaic.
