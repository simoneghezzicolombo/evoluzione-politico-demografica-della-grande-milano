# Quanti cluster dopo la ricodifica?

Test sul saldo rivisto dell’atlante. Il campione comune comprende 1.131 comuni con 19 elezioni della Camera osservate. Le alternative usano K-means con k da 2 a 6. La silhouette misura la separazione fra gruppi. La stabilità è l’Adjusted Rand Index (ARI) medio rispetto alla soluzione completa dopo 20 ristime, ciascuna su un sottocampione casuale dell’80%. A ogni ristima si riassegnano tutti i comuni e si confrontano le etichette al netto della numerazione. È una prova di stabilità interna, senza inferenza spaziale.

| Specifica | k | Silhouette | ARI medio |
| --- | ---: | ---: | ---: |
| Storia 1948–2022 | 2 | 0,360 | 0,973 |
| Storia 1948–2022 | 3 | 0,294 | 0,967 |
| Storia 1948–2022 | 4 | 0,259 | 0,908 |
| Svolta 1992–2001 | 2 | 0,262 | 0,960 |
| Svolta 1992–2001 | 3 | 0,246 | 0,922 |
| Svolta 1992–2001 | 4 | 0,253 | 0,828 |
| Svolta separando il 1996 | 3 | 0,269 | 0,945 |
| Svolta separando il 1996 | 4 | 0,217 | 0,756 |

La specifica della svolta usa tre variabili standardizzate, il livello medio 1983–1992, il salto 1992–1994 e la variazione 1994–2001. La seconda versione divide l’ultima variazione per passaggi 1994–1996 e 1996–2001 assegnando a ciascuno metà del peso quadratico originale. Le elezioni dal 2006 in poi sono escluse dai modelli della svolta. I saldi successivi si usano per descrivere come proseguono i gruppi, senza inferenza causale.

Nella soluzione a quattro della svolta appaiono 282 comuni che partono in media a −11,26 pp, si spostano di +0,43 nel 1994 e guadagnano +4,64 fino al 2001. Un gruppo di 344 parte a +7,46 pp, guadagna +6,08 nel 1994 e perde 4,65 punti entro il 2001. Con il 1996 separato cambiano parecchie assegnazioni (ARI 0,454). I due ritmi sono leggibili come profili descrittivi. I confini delle classi dipendono dalla specifica.

Vimercate resta C4 sul lungo periodo. Nella specifica con tre variabili ricade nella stessa classe di Merate e Olgiate, mentre distinguendo il 1996 si sposta nella classe di Ornago e Agrate. Il suo profilo individuale evidenzia un miglioramento nel 1994, ulteriore consolidamento nel 1996 e nel 2001 e una tenuta molto più forte del gruppo medio nel 2022. La classe temporale non basta a rappresentare quella traiettoria.

Conclusione operativa. Quattro gruppi come mappa storica, due come controllo grossolano. Per studiare la svolta usare le tre variazioni e il livello iniziale direttamente, mantenendo visibili le date del 1996 e del 2001. Per mappare i casi vicini confrontare punteggi e persistenza con gli stessi criteri e mostrare le assegnazioni sensibili.

[Dati diagnostici](diagnostica-cluster-rivisti.csv) · [Profili dei gruppi](profili-svolta-rivisti.csv) · [Assegnazioni](assegnazioni-svolta-riviste.csv) · [Script](svolta-rivista.py)

## Chi divide il modello storico a due gruppi

Sulle 1.131 serie complete, il primo gruppo comprende 486 comuni e ha uno scarto medio di −13,5 punti nella Camera 1948–1987, −18,5 nel 1996–2022 e −21,2 nel 2022. Il secondo comprende 645 comuni, con +7,0, −1,7 e −9,1 nelle stesse finestre. Sono medie per comune e, nelle finestre, per elezione. Il modello separa soprattutto livelli storici e relativi di sostegno alla sinistra.

Il primo gruppo comprende tutti i 231 C1, 145 C3 e 110 C2. Il secondo comprende tutti i 310 C4, 223 C2 e 112 C3. Milano, Monza, Vimercate e Ornago sono nel secondo gruppo. Merate, Olgiate Molgora, Seregno e Busto Arsizio sono nel primo. Il Vimercatese ha 28 comuni su 30 nel secondo. Il Meratese ha 9 comuni su 15 nel primo tra quelli con l’intera serie. Bergamo ha 198 comuni su 215 nel primo e la provincia di Milano 113 su 129 nel secondo. Le appartenenze si trovano nella colonna `storia_2` del CSV.
