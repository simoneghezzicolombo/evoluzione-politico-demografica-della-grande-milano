# Dopo la DC, la genealogia dei partiti e i flussi del 1994

## Le liste nel Meratese e in Brianza centrale

![Genealogia DC, PPI, Margherita e PD con le quote delle liste](01-dc-ppi-margherita-pd.png)

I nastri di uguale spessore indicano scissioni, alleanze e confluenze. Il ramo del PPI che sceglie il centrosinistra partecipa alla lista dei Popolari per Prodi nel 1996, alla Margherita nel 2001 e alla lista comune dell’Ulivo con i DS nel 2006. Margherita e DS confluiscono nel PD, che nasce nel 2007 e si presenta alle politiche del 2008. Il ramo CCD–CDU porta all’UDC, nata nel 2002 anche con Democrazia Europea.

Le barre misurano il voto effettivo alle liste, sommato sui 24 comuni del Meratese e sui 31 della Brianza centrale allargata, esclusi i comuni meratesi. Il denominatore è la somma dei voti validi di lista di ciascun territorio per ciascuna tornata. Il PPI ottiene il 15,5% nel Meratese contro l’11,1% in Brianza centrale nel 1994. Nel 2001 la Margherita ha il 19,8% contro il 15,4%. Nel 2006 si usa il Senato, dove il suo simbolo era distinto da quello dei DS. La Margherita, le altre liste comuni e il PD comprendono più componenti, quindi le loro quote si riferiscono all’intera lista. Le corrispondenze tra organizzazioni lasciano aperta la destinazione dei singoli elettori.

[Tabella delle quote](quote-storiche.csv), con le dieci province, Vimercate e Olgiate Molgora e, per il Senato 2006, anche DS e UDC. Il raccordo del Senato 2006 ai codici comunali attuali include tre correzioni esplicite per Triuggio, Costa Serina e Torre de’ Busi.

Fonti elettorali: [Eligendo, archivio storico](https://elezionistorico.interno.gov.it/), [Ministero dell’Interno, Senato 2006](https://dait.interno.gov.it/documenti/opendata/senato/senato-20060409.zip) e [base armonizzata delle dieci province](../../Basi%20di%20lavoro/Mosaico10PV/). Fonti sulla genealogia: [Istituto Luigi Sturzo, fondo dei Democratici per l’Ulivo](https://archivi.sturzo.it/sturzo-web/inventari/item/IT-STURZO-HIST079-000001/movimento-democratici-l-ulivo.html), [Camera, cronologia 2007](https://storia.camera.it/cronologia/leg-repubblica-XV/2007/14-ottobre), [Senato, costituzione del CDU nel 1995](https://www.senato.it/legislature/12/composizione/gruppi-parlamentari/riepilogo-della-composizione/composizione?did=42) e [Archivio del Movimento Cattolico Lucchese, fondo CDU](https://www.archiviomovimentocattolicolucchese.it/fondi-archivistici/Guida-ASMCL.pdf#page=30).

## I voti dichiarati alla Camera e alle Europee nel 1994

![Sankey dei voti dichiarati a marzo e giugno 1994](02-flussi-dichiarati-1994.png)

Il diagramma segue il voto dichiarato alle due consultazioni dalla stessa persona. Si usano le due rilevazioni italiane EES (codici 411 e 420), i rispondenti maggiorenni del campione nazionale (`country=5`, `migrants=0`) e il peso `v3`. I campi `v91_ita` e `v17_ita` riportano rispettivamente il voto di marzo e giugno. Il campione analitico comprende 1.009 intervistati con una scelta partitica codificata in entrambe le elezioni. Astensione e mancata risposta sono fuori dal denominatore. «Patto» comprende Patto per l’Italia e Patto Segni. Le etichette residue, comprese quelle di coalizione senza una lista identificata separatamente, vanno in «Altre scelte».

Dei 111 intervistati che indicano il PPI a marzo nel sottocampione, il 77,5% ponderato lo indica di nuovo a giugno, il 7,3% passa a Forza Italia e il 6,0% al Patto. Sono percentuali descrittive dei rispondenti che hanno indicato entrambi i voti. Il sondaggio copre l’Italia e le dichiarazioni sono retrospettive. I dati pubblicati qui sono aggregati per coppia di scelte.

[Matrice dei flussi](flussi-ees-1994.csv) · [European Election Study 1994, GESIS ZA2865](https://doi.org/10.4232/1.2865)

## Riproduzione

Con Python, pandas, NumPy e Matplotlib, lanciare i due comandi dalla radice del repository. Il primo richiede una copia locale del file Stata ZA2865 e l’archivio ministeriale del Senato indicato sopra. Il secondo può partire dai due CSV pubblicati qui.

```text
python Ricerca/2026-12-05_grafici-voto-popolare/dati.py /percorso/ZA2865.dta /percorso/senato-20060409.zip
python Ricerca/2026-12-05_grafici-voto-popolare/grafici.py
```
