# Diario di ricerca | 3 dicembre 2026

## Titolo e domanda

**Similar Places, Divergent Political Paths: Electoral Realignment in the Greater Milan Metropolitan Region, 1946–2024**

Why do municipalities with comparable historical, socioeconomic and demographic characteristics develop divergent electoral trajectories following the collapse of an established party system?

Perimetro: 1.243 comuni nelle dieci province di Milano, Monza e Brianza, Lecco, Como, Varese, Bergamo, Lodi, Pavia, Cremona e Novara. Il periodo del titolo è più ampio della serie utilizzata per il clustering originale della Camera (1948–2022). Questo diario sintetizza le conversazioni fornite il 3 dicembre 2026; i valori sono risultati esplorativi riportati nelle conversazioni, non nuove elaborazioni replicate durante l'archiviazione.

## 1. Come si è evoluta la domanda

La ricerca nasce dalla divergenza elettorale tra Meratese e Brianza centrale. Le prime analisi hanno cercato spiegazioni composizionali: istruzione, struttura professionale e produttiva, urbanizzazione, pendolarismo, dinamiche demografiche, religiosità e migrazioni interne. Le variabili osservate non sembrano sufficienti a spiegare interamente la divergenza, pur avendo valore predittivo. La comparabilità non equivale a identità sociale e restano possibili variabili omesse.

La domanda passa da «che cosa rende diverso il Meratese?» a «attraverso quali processi comuni comparabili sviluppano traiettorie politiche divergenti?». Le aree convenzionali diventano casi di approfondimento; le categorie principali sono empiriche, costruite sulle traiettorie dei comuni e, separatamente, sulle loro condizioni iniziali.

## 2. Risultati esplorativi da conservare e replicare

- Nel confronto territoriale iniziale, il divario Meratese–Brianza centrale del saldo sinistre-destre alla Camera passa da circa 4,5 pp nel 1994 a 6,4 nel 1996 e 10,1 nel 2001. Il Vimercatese è già relativamente più a sinistra nel 1994.
- La quota media di amministratori già osservati entro il 1992 al primo rinnovo successivo alla riforma è simile: 26,9% Meratese, 27,9% Brianza centrale e 29,8% Vimercatese. Olgiate Molgora mostra ricambio personale molto più forte (1/19 e 1/17 dopo i rinnovi del 1993 e 1997). Le etichette delle civiche non sono uniformi fra province; non interpretarle come orientamenti politici verificati.
- Il voto alla Lega è simile nel Meratese e nella Brianza centrale nel 1992 e nel 2001, mentre nel 1996 è maggiore nel Meratese. Il voto a Forza Italia nel Meratese è inferiore di 2,99 pp nel 1994, 4,92 nel 1996 e 4,25 nel 2001 (Camera; medie comunali). Le europee mostrano un andamento coerente.
- Nel confronto delle medie territoriali, sottraendo la componente popolare dal voto alle sinistre, il vantaggio meratese si riduce da 3,33 a 0,53 pp nel 1996 e da 4,17 a 0,46 nel 2001; ponderando per voti validi diviene pressoché nullo. Non equivale a flussi individuali dalla DC al PPI. Il PPI nel 1994 e le liste popolari nel 1996/2001 sono trattati diversamente nella classificazione dell'atlante: testare ricodifiche coerenti.
- Un confronto distinto di Codex, con comuni abbinati (22 meratesi e 25 vimercatesi), mostra nel Meratese maggiore conservatorismo referendario pre-1994 rispetto ai controlli (+3,2 pp sul divorzio 1974 e +4,5 sull'aborto 1981). Il saldo relativo meratese rispetto ai controlli passa da +5,2 pp nel 1994 a +10,0 nel 2001; escludendo Lega e liste popolari a sinistra rimane +3,0 e +6,4. Non è in contraddizione con il confronto precedente, che usa un'altra popolazione e un altro indicatore. Risultati Codex non replicati in questa sessione.
- La composizione sociale aggiunge informazione predittiva nei modelli riportati su 1.204 comuni, mentre i referendum e le classi dimensionali degli stabilimenti hanno un contributo aggiuntivo più limitato. I residui presentano concentrazione geografica. Le coalizioni comunali possono essere antecedenti o successive allo scarto nazionale: Vimercate diverge già prima dell'alleanza locale del 1997, Merate prima della vittoria civica di centrosinistra del 2004, Seregno offre un controesempio con vittoria del centrosinistra nel 1995.

## 3. Tipologia empirica delle traiettorie

Origine indicata nelle conversazioni: `Ricerca/2026-12-03_traiettorie/analisi_traiettorie/`, in particolare `comuni_traiettorie.csv`, `centroidi_camera.csv` e script `01_traiettorie.py`–`05_profili_liste.py`. Verificare effettiva presenza e versione nel repository.

| Cluster | N | Variazione media del saldo relativo (pp) |
|---|---:|---:|
| C1: debolezza relativa persistente | 276 | −5,49 |
| C2: recupero relativo | 287 | +4,68 |
| C3: riallineamento relativo verso destra | 365 | −15,29 |
| C4: vantaggio storico in erosione | 314 | −8,43 |

1.242 comuni assegnati su 1.243; centroidi sulle 1.131 serie complete della Camera. Variazioni medie fra 1948–1987 e 1996–2022. C2 è l'unico gruppo con recupero relativo medio positivo; solo 194 dei 287 comuni C2 hanno effettivamente variazione positiva. Non equivale necessariamente a una maggioranza di sinistra.

| Area | C1 | C2 | C3 | C4 | Totale |
|---|---:|---:|---:|---:|---:|
| Meratese | 1 | 20 | 0 | 3 | 24 |
| Nucleo meratese | 0 | 6 | 0 | 0 | 6 |
| Vimercatese | 1 | 16 | 0 | 13 | 30 |
| Brianza centrale | 4 | 14 | 10 | 3 | 31 |

Eccezioni meratesi: Sirtori (C1), Imbersago, Paderno d'Adda e Verderio (C4). Vimercate stessa è C4. Il C2 è diffuso nell'intero perimetro, con 73 comuni a Bergamo, 45 a Lecco, 29 a Monza e Brianza, 27 a Como, 25 a Milano, 25 a Pavia, 23 a Cremona, 15 a Varese, 14 a Novara e 11 a Lodi. Lecco e Monza e Brianza hanno le quote provinciali maggiori nel perimetro (53,6% e 52,7%).

### Confronto C2/C3

Medie comunali non ponderate riportate per il 1991: diplomati e laureati 19,1%/17,4%; manifattura 42,0%/40,5%; servizi 43,9%/41,7%; autonomi e imprenditori 28,1%/27,7%; pendolarismo verso Milano 11,0%/9,3%. Restano differenze politiche iniziali (DC 1992: 31,1%/25,6%; Lega: 16,3%/23,0%).

Matching esplorativo entro provincia, 12 covariate antecedenti al 1994: 88 comuni C2 abbinati a 55 controlli distinti C3, con riutilizzo. Divario medio relativo C2−C3: +0,61 pp nel 1992, +5,10 nel 1994, +6,67 nel 1996, +7,84 nel 2001. Rimangono squilibrio nella storia elettorale, esclusioni per raccordo censuario e assenza di stima dell'incertezza. Il clustering usa anche esiti successivi alla crisi: la divergenza è descrittiva, non prova causale né validazione indipendente.

## 4. Ipotesi esplicative concorrenti

1. **Composizione e migrazioni.** Provenienze migratorie, età, istruzione, professioni, struttura produttiva, mobilità verso poli diversi da Milano. I dati censuari comunali per luogo di nascita e residenza precedente (1971, 1981, 1991) restano prioritari; una richiesta ISTAT risulta inviata nella conversazione, non verificata nuovamente qui.
2. **Cattolicesimo politico.** Distinguere appartenenza, pratica religiosa, adesione rituale, reti comunitarie e orientamenti politici. La DC potrebbe avere aggregato forme diverse di cattolicesimo, ricomposte in modo differenziale dopo il 1992–1994. Non assumere un nesso lineare fra secolarizzazione e voto progressista. Separare PPI, CCD, CDU, Patto Segni, Margherita, Lega, FI, sinistra postcomunista e altre liste.
3. **Reti e organizzazioni.** Cercare ACLI, Azione Cattolica, oratori, cooperative, CISL/CGIL, preferenze interne DC, sezioni di partito, stampa locale, club FI, parrocchie e decanati storici. Ricostruire alleanze, candidature e confini dei collegi. Dati G.S.C. documentati dal 1995; verificare disponibilità e copertura precedente, senza assumere che parrocchia e comune coincidano. Misure dei sacramenti con denominatori appropriati, separando calo demografico e pratica religiosa.
4. **Media e contesto.** Valutare copertura delle televisioni commerciali negli anni Ottanta attraverso i materiali di replicazione di Durante, Pinotti e Tesei; verificare variazione interna al perimetro. Esaminare reti interpersonali, diffusione spaziale, poli di pendolarismo e sistemi locali di welfare.
5. **Giuntura critica.** La dissoluzione del sistema partitico può avere ampliato le alternative locali e avviato percorsi auto-rinforzanti. Per sostenere il meccanismo servono evidenze su scelte effettive, alternative plausibili, tempi e consolidamento, non soltanto un cambiamento visibile nel 1994.

## 5. Mandato operativo per Codex

- Riprodurre il clustering originale e confrontare numero di cluster, standardizzazione, ponderazione, trattamento dei mancanti, algoritmo e periodo. La silhouette riportata per quattro gruppi è 0,260 rispetto a 0,363 per due: quattro gruppi scelti per interpretabilità.
- Distinguere (a) traiettorie complessive 1948–2022, (b) risposta alla crisi 1992–2001, (c) variazione continua del saldo relativo e (d) famiglie di comuni classificate esclusivamente sulle condizioni precedenti alla crisi. Separare livello, forma e variazione delle traiettorie.
- Mappare cluster, componenti territoriali contigue, enclavi ed eccezioni; confrontare comuni confinanti appartenenti a gruppi diversi e comuni distanti con esiti simili. Non assumere lo stesso meccanismo per tutti i membri di un cluster.
- Ripetere i confronti censuari, produttivi, amministrativi e referendari per cluster; matching su covariate pre-crisi, controllando supporto comune, bilanciamento, riutilizzo dei controlli, dipendenza spaziale, qualità dei raccordi e sensibilità delle specifiche. Evitare interpretazioni causali da gruppi selezionati sugli esiti.
- Scomporre il saldo per famiglie politiche, verificare classificazione delle liste e ricostruire storicamente i meccanismi dei casi selezionati, con particolare attenzione a 1989–2001. Distinguere meccanismi antecedenti dalla riproduzione successiva.
- Produrre mappe, profili, tabelle, diagnostica, codice riproducibile, fonti e diario. Mantenere separati dati, risultati esplorativi, ipotesi e verifiche. Non modificare atlante o sito e non sovrascrivere analisi precedenti; commit e push solo dopo revisione.

## 6. Stato e limiti

La ricerca non ha ancora dimostrato che i comuni siano identici né che gli effetti contestuali causino la divergenza. I dati migratori e religiosi storici, la ricostruzione delle reti politiche e le verifiche di robustezza sono ancora aperti. Le trascrizioni delle conversazioni sono conservate nella cartella `conversazioni/` con omissione degli indirizzi email personali. Le copie PDF originali non sono ancora caricate nel repository. La bibliografia è nella cartella `letteratura/`. Questo documento non contiene le comunicazioni personali presenti nelle trascrizioni.
