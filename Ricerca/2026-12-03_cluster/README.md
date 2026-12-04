# Similar Places, Divergent Political Paths

*Electoral Realignment in the Greater Milan Metropolitan Region, 1946–2024*
Titolo di lavoro. Questa analisi usa le elezioni della Camera 1948–2022 e mette a fuoco il 1992–2001. Universo delle dieci province, geografia comunale 2026. Per riprodurre le assegnazioni di partenza si usa il saldo storico già archiviato. La [proposta di ricodifica v2](../PROPOSTA_RICODIFICA_SALDO_STORICO_V2.md) resta una sensibilità da valutare.

![Mappa dei quattro cluster e traiettorie dei centroidi](mappa-e-traiettorie.png)

## Quando si apre la differenza

Nel 1992 il cluster 2 partiva più a destra del cluster 3 rispetto al riferimento delle dieci province. Nel 1994 lo supera di circa 6 punti. Il sorpasso nasce soprattutto dal calo del cluster 3, con un contributo più piccolo del miglioramento del cluster 2. Nel 1996 entrambi arretrano. Il cluster 2 recupera nel 2001, mentre il cluster 3 resta vicino al livello del 1996.

| Gruppo | Comuni | 1987 | 1992 | 1994 | 1996 | 2001 | 2022 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cluster 1 | 276 | −17,4 | −16,2 | −21,3 | −29,5 | −23,6 | −26,4 |
| Cluster 2 | 287 | −6,0 | −5,4 | −4,1 | −5,9 | −2,2 | −6,7 |
| Cluster 3 | 365 | −0,6 | −2,7 | −10,0 | −12,2 | −11,5 | −16,7 |
| Cluster 4 | 314 | +9,6 | +7,6 | +12,1 | +12,2 | +9,1 | −5,5 |

Valori in punti percentuali, medie comunali dello scarto dal saldo sinistre–destre delle dieci province. Un valore positivo indica un saldo locale più favorevole alla sinistra del riferimento. Le medie della tabella usano i comuni disponibili per ciascuna data. Il grafico usa i centroidi delle sole serie complete.

Fra i 287 comuni C2, 194 migliorano confrontando le medie 1948–1987 e 1996–2022, 185 migliorano tra 1994 e 2001, 58 migliorano a entrambe le transizioni 1994→1996→2001 e 112 superano il riferimento nel 2001. Per l'analisi della svolta usiamo i saldi e le variazioni in continuo. L'etichetta C2 è una sintesi dell'intera storia elettorale.

## Dove si ritrovano percorsi simili

| Area usata nelle analisi precedenti | Comuni nel C2 |
| --- | ---: |
| Meratese | 20/24 |
| Nucleo meratese, perimetro nel repository | 6/7 |
| Vimercatese | 16/30 |
| Brianza centrale allargata | 14/31 |
| Brianza centrale a nove comuni | 3/9 |

Il perimetro del nucleo archivato include Verderio, che è C4. Il riepilogo della chat riportava 6/6. Nel Meratese le altre eccezioni sono Imbersago e Paderno d'Adda (C4) e Sirtori (C1). Anche Vimercate è C4, con un saldo relativo che sale da +2,3 nel 1992 a +21,5 nel 2001. Olgiate Molgora è C2 e sale da −7,9 a +1,5, con un miglioramento a ogni elezione intermedia. Le appartenenze territoriali in tabella possono sovrapporsi.

Il grafo della contiguità comunale, costruito sull'elenco esistente dei tratti di confine di almeno 100 metri, individua tre concentrazioni C2 maggiori:

| Componente | Comuni | DC 1972–87 | Voto etico | 1992 | 1994 | 1996 | 2001 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Brianza–Lecchese, fino all'est milanese | 78 | 48,2 | 52,5 | −3,9 | −2,4 | −3,9 | −0,2 |
| Bergamo e pianura verso Treviglio | 53 | 53,0 | 55,6 | −9,0 | −6,8 | −11,1 | −3,1 |
| Legnanese–Saronnese | 27 | 44,8 | 47,4 | −2,0 | −6,7 | −7,5 | −3,4 |

L'arco Legnano–Saronno, pur rientrando nel C2, peggiora fra il 1992 e il 1994. Il gruppo bergamasco scende molto nel 1996. Sono confronti utili proprio perché l'esito di lungo periodo convive con sequenze differenti. Il grafo misura adiacenza amministrativa e offre una selezione riproducibile di casi. Collegamenti di trasporto, circuiti associativi e bacini di lavoro richiedono dati propri.

Una seconda regola usa l'intero universo e i quartili superiori della DC storica (52,3%) e del voto etico (54,85%). Dei 263 comuni con entrambe le soglie e serie 1992–2001 completa, 8 migliorano a ogni passaggio 1994→1996→2001 e finiscono sopra il riferimento nel 2001. Sono Olgiate Molgora, Aicurzio, Roncaro e cinque bergamaschi (Ambivere, Averara, Levate, Oltressenda Alta e Roncobello). Per la regola speculare, 37 arretrano a entrambi i passaggi e finiscono sotto, fra cui Martinengo, Cologno al Serio e Calcinate. L'intensità religiosa e il cattolicesimo sociale richiedono misure distinte da questi due indicatori.

## Quanto reggono la tipologia e il confronto C2–C3

- Il K-means a quattro gruppi sulle 19 serie complete riproduce le assegnazioni originali (indice di Rand corretto, ARI = 1). La silhouette è 0,26 a quattro gruppi e 0,36 a due. Con date standardizzate l'ARI è 0,82, con periodi di uguale peso è 0,41, con Ward 0,39 e con serie centrate per comune 0,17. I quattro gruppi sono una descrizione sensibile alla metrica.
- Con i soli cambiamenti 1992→1994→1996→2001, l'ARI scende a 0,16. La classe C2 originale si distribuisce in tutti i quattro gruppi della crisi. Con i soli livelli fino al 1992, un gruppo di 308 comuni comprende 187 futuri C2 e 58 futuri C3. Per il 10º e il 90º percentile della variazione 1992–2001 si veda la tabella dei profili. La classificazione pre-1994 usa soltanto il voto passato.
- Il matching C2–C3 usa 14 covariate antecedenti al 1994, entro provincia, con più soglie di distanza, con e senza riutilizzo dei controlli, e con limiti geografici di 15 e 30 km. Nella specifica a distanza standardizzata 0,50, senza riutilizzo né limite in km, restano 64 coppie. Il divario C2 meno C3 passa da +1,1 nel 1992 a +5,6 nel 1994, +6,5 nel 1996 e +7,3 nel 2001. Nelle specifiche esaminate il divario nel 2001 va da +5,7 a +8,6. La massima differenza standardizzata residua varia da 0,59 a 1,00. La composizione dei gruppi dipende dagli esiti storici, il supporto è limitato e queste differenze restano descrittive. Il matching non stima errori standard spaziali.

## Come cambia il contributo dei partiti

Le medie del 1994 mostrano un C2 più democristiano del C3 nella storia precedente (48,8% contro 39,8% nel 1972–1987) e più conservatore nei due referendum (50,6% contro 42,1%). Nel 1994 il PPI vale 15,3% nel C2 contro 11,2% nel C3 e FI 24,6% contro 28,4%. La Lega è più vicina: 24,3% contro 25,9%.

Per il 1994–2001, il cambiamento del contributo dei popolari al saldo favorisce C2 rispetto a C3 di circa 3,6 punti. Questo è in gran parte aritmetica della codifica: il PPI è al centro nel 1994 e la Margherita è a sinistra nel 2001 e include altre formazioni. La quota delle liste popolari passa da 15,3% a 16,3% nel C2 e da 11,2% a 12,7% nel C3. Il calo della Lega migliora il saldo di entrambi i gruppi, più nel C3 (+11,5 punti di contributo contro +9,7). La crescita di FI lo riduce in entrambi, più nel C3 (−7,7 contro −6,7). Il contributo PDS–DS cala di 0,8 punti nel C2 e di 1,5 nel C3. Il file conserva distinti sia il contributo con segno sia la quota di voto di ogni famiglia. Per CCD–CDU la voce di quota del 1994 non è comparabile separatamente. Le variazioni delle quote aggregate non identificano passaggi individuali fra partiti.

## File e riproduzione

Eseguire da questa cartella, con Python, pandas, NumPy, SciPy, scikit-learn, threadpoolctl e matplotlib, nello stesso ordine: `python analisi.py`, `python sensibilita.py`, `python figura.py`.

- [Comuni e appartenenze](comuni.csv) · [Confronti territoriali](confronti.csv) · [Componenti contigue C2](componenti.csv)
- [Sensibilità della classificazione](sensibilita-cluster.csv) · [Assegnazioni alternative](assegnazioni-alternative.csv) · [Profili pre-crisi e della svolta](profili-alternativi.csv)
- [Casi con DC e voto etico elevati](casi-dc-etica.csv) · [Famiglie politiche](famiglie-politiche.csv)
- [Diagnostica del matching](diagnostica-matching.csv) · [Bilanciamento](bilanciamento.csv) · [Coppie](coppie.csv)
- [Dossier originale delle traiettorie](../2026-12-03_traiettorie/analisi_traiettorie/) · [Dossier su voto etico e riallineamento](../2026-12-03_cattolicesimo/) · [Note teoriche e fonti](letteratura.md)

Il materiale disponibile qui descrive quando e dove divergono le traiettorie. Per verificare un ruolo storico delle reti occorrono serie anteriori alla svolta su circoli, parrocchie, amministratori e mobilità, oltre a ricostruzioni locali capaci di datare scelte organizzative e alleanze.

Contesto della ricerca: [diario del 3 dicembre](../2026-12-03_traiettorie/DIARIO_RICERCA_2026-12-03.md) e [conversazione sull'analisi dei cluster](../2026-12-03_traiettorie/conversazioni/conversazione_01_cluster.txt).
