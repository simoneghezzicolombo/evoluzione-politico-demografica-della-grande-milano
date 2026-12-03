# Cattolicesimo, voto etico e riallineamento

Ricerca esplorativa, 3 dicembre 2026. Approfondimento del lavoro in
2026-12-03_meccanismi. L’universo è quello delle dieci province dell’atlante,
1.243 comuni nella geografia 2026. Il dossier pubblica i risultati aggregati della ricerca esplorativa.

## Tre dimensioni da misurare separatamente

| Dimensione | Indicatore o fonte | Uso in questa fase |
| --- | --- | --- |
| Pratica religiosa | Frequenza dei luoghi di culto, matrimoni per rito o altri comportamenti osservabili, con livelli territoriali diversi | La Multiscopo ISTAT mostra pratica e associazionismo separatamente. Le tavole utilizzabili per il 1993 sono sovracomunali. La tavola 2.11 Matrimoni 1993 distingue provincia, capoluogo e altri comuni in aggregato. Nessuna serie comunale comparabile delle dieci province è stata inserita nel modello. |
| Conservatorismo etico | Sì all’abrogazione del divorzio nel 1974 e Sì al quesito restrittivo del Movimento per la Vita nel 1981 | Media delle due quote sui voti validi, usata a passi di 10 punti. Sensibilità con i due quesiti simultanei e con il quesito radicale del 1981 mantenuto separato. |
| Cattolicesimo sociale | Circoli ACLI, gruppi di Azione Cattolica, cooperative e associazioni assistenziali con affiliazione documentata | Gli inventari dell’Archivio Mario Romani, di Isacem e della Fondazione Achille Grandi sono piste per una serie comunale di circoli o soci. La densità delle parrocchie ambrosiane 1986 misura una rete istituzionale distinta, con cui è stato eseguito un controllo pilota. |

Pratica, orientamento etico e associazionismo non sono intercambiabili. Nemmeno
la DC storica e il voto DC dei comuni vicini sono misure di pratica religiosa.
I referendum osservano scelte di un elettorato aggregato. La densità delle sedi
ecclesiastiche risente della dimensione dei comuni e della loro storia
amministrativa. La stima controlla popolazione e densità. La correlazione di rango
fra numero di parrocchie per 10.000 residenti e popolazione è circa −0,84 nel
campione ambrosiano completo.

Fonti primarie e inventari:
- [Corte costituzionale, sentenza 26/1981](https://www.cortecostituzionale.it/scheda-pronuncia/1981/26) e [Ministero dell’Interno, quesiti e risultati complessivi](https://dait.interno.gov.it/documenti/referendum_risultati_complessivi_1946_2011_0.pdf).
- [Cartocci, Geografia dell’Italia cattolica](https://cris.unibo.it/handle/11585/104800), studio originale sulla differenza fra pratica, comportamenti e reti.
- [ISTAT, Multiscopo 1993–2002, partecipazione sociale e pratica religiosa per ripartizione](https://lipari.istat.it/digibib/Indagine%20Multiscopo%20Famiglie/IST0035064Cultura_socialita_tempolibero2002.pdf#page=45).
- [ISTAT, Matrimoni 1993, tavola 2.11](https://ebiblio.istat.it/digibib/Matrimoni%20Separazioni%20Divorzi/VEA0018064Matrsepdiv1993.pdf#page=52).
- [Decreto ambrosiano 29 agosto 1986](https://www.gazzettaufficiale.it/eli/id/1986/10/06/086A6875/sg). Articolo 1, sedi legali delle parrocchie riconosciute. Articolo 3, chiese parrocchiali con perdita della personalità, escluso dall’estrazione.
- [Archivio Mario Romani, ACLI provinciali di Milano 1943–1989 e altri fondi](https://centridiricerca.unicatt.it/archivio-mario-romani-Elenco_fondi_relativi_a_istituzioni_e_associazioni_cattoliche.pdf) · [Fondazione Achille Grandi, fondi ACLI](https://fondazionegrandi.it/archivio-storico-fondi/) · [Isacem, censimento degli archivi locali di Azione Cattolica](https://www.isacem.it/it/attivita/gli-archivi-locali-dellazione-cattolica).

## Associazioni elettorali

Campione comune di 1.212 comuni per le stime principali. Controlli antecedenti
al 1994 per DC 1992, media DC 1972–1987, erosione 1987–1992, PCI/PSI/PDS–PRC,
Lega e altre precedenti formazioni, affluenza e volatilità, istruzione, posizione
professionale, densità, età, occupazione, composizione produttiva e classi
dimensionali osservate. OLS entro provincia oppure entro griglia UTM da 25 km.
La covarianza spaziale usa un kernel triangolare su distanza di 30 km. I test
di sensibilità usano 15 e 50 km, pesi per voti validi, raccordi stabili, industria
verificata contro altra fonte e esclusione delle tre aree brianzole. Gli
intervalli al 95% sono approssimazioni. I valori riportati sono associazioni
comunali e non flussi individuali.

Specificazione entro provincia. Punti percentuali di voto associati a +10
punti nella media dei due Sì etici, con gli altri elementi tenuti fissi:

| Famiglia | 1994 | 1996 | 2001 |
| --- | ---: | ---: | ---: |
| PPI e successive liste popolari | +1,52 | +1,05 | +0,84 |
| CCD–CDU | assente come quota comparabile locale | +0,51 | +0,29 |
| Lega | −0,95 | −1,04 | −0,21 |
| Forza Italia | −0,18 | −0,61 | −1,21 |
| PDS–DS | −0,09 | −0,03 | −0,18 |

Il 1994 fornisce il segnale più stabile per il PPI. Nei quesiti simultanei è
soprattutto il Sì al Movimento per la Vita a essere associato al PPI (+1,14
nel 1994). Il voto alle liste popolari nel 1996 o 2001, una volta inclusa la
quota PPI del 1994, ha un’associazione aggiuntiva con il conservatorismo molto
piccola nel modello per blocchi. Il 2001 riguarda la Margherita, una lista con
composizione più ampia. L’associazione positiva con CCD–CDU mostra che la
continuità elettorale di matrice cattolica poteva attraversare gli
schieramenti. Il dato della Lega cambia sensibilmente passando dalla provincia
alla griglia. Quello di Forza Italia è più chiaramente negativo nel 2001. Patto
Segni e Democrazia Europea restano separati. Nel 1994 la scheda proporzionale
non separa il consenso degli esponenti CCD collegati ad altre liste.

### Interazioni

Le interazioni confrontano la pendenza del voto etico tra il 25º e il 75º
percentile della variabile moderatrice (90º se l’intervallo interquartile è
zero). È stata applicata la correzione di Benjamini–Hochberg separatamente per
i due disegni geografici. Con molti impiegati, l’associazione con la Lega si
sposta in direzione più negativa e quella con FI in direzione più positiva.
Dove la DC storica era più forte, l’associazione con la Lega è più positiva
nel 1996 e nel 2001. Per la quota di addetti delle micro-unità produttive il
test congiunto non mostra un segnale analogo. L’interazione con le grandi
unità emerge per la Lega 2001 nel test singolo. Queste interazioni sono
associazioni tra caratteristiche comunali. Le stime congiunte riducono la
precisione di alcune pendenze.

Nel sottocampione ambrosiano, 1.103 numeri di parrocchia su 1.103 recuperati dal
decreto con OCR e correzioni tracciate. Il raccordo assegna le sedi a 437
comuni 2026, 428 con covariate complete. Si usano solo comuni osservati nella
diocesi, senza trasformare le assenze delle altre diocesi in zeri. Nel 1994
l’associazione tra indice etico e voto popolare resta positiva. Nel 1996 la
pendenza fra voto etico e lista popolare si riduce di circa 0,30 punti per
raddoppio della densità di parrocchie; per la Lega aumenta di circa 0,43
punti nello schema per blocchi. È un riscontro esplorativo nell’archivio
ambrosiano. La densità parrocchiale indica la presenza di sedi di culto,
mentre l’attività associativa richiede serie proprie su circoli, soci e
reti di servizi.

## Selezione di casi nell’intero universo

1.238 comuni hanno entrambi i referendum e il saldo alle tre tornate. Il
gruppo storico di partenza usa terzo superiore della DC media 1972–1987
(soglia 48,64%) e quarto superiore della media dei due Sì (54,80%), con
entrambi i Sì sopra le rispettive mediane. Risultano 300 comuni. Per la
traiettoria stretta si richiedono un saldo sempre crescente o sempre
decrescente rispetto alla media ponderata delle dieci province, variazione
dal 1994 di almeno 4 punti e segno finale concorde. Si trovano 9 casi verso
sinistra e 40 verso destra. Con almeno mille voti validi nel 2001 restano 5 e
20. Contiguità definita come almeno 100 metri di confine comune nella
geografia 2026.

- Verso sinistra: Civate, Levate, Roncobello, Oltressenda Alta, Averara,
  Ambivere, Ossona, Roncaro e Aicurzio. Civate passa da +4,3 a +7,2 e +16,4
  punti relativi. Levate da +3,2 a +4,3 e +15,6.
- Verso destra: un gruppo contiguo di 13 comuni tra Cremasco e pianura
  bergamasca, con Cremosano, e casi come Calcinate e Cavargna. Calcinate
  passa da −15,1 a −30,0 e −33,7 punti.
- Merate resta appena sotto il taglio etico (+53,14% sull’indice; recupero
  +7,13 pp). Olgiate supera le soglie storiche ma recupera 3,77, sotto i 4
  punti della selezione stretta. La tabella di sensibilità mostra come cambia
  la classificazione lasciando variare soglie e taglia.

## Matching e scomposizione

Storia politica e dati sociali sono misurati prima del 1994. Caliper base
±5 punti DC 1992 e ±8 punti Lega 1992. Matching su media quadratica delle
distanze standardizzate, con geografia UTM in chilometri. Sensibilità su
covariate, lista dei donatori, soglie più strette, raggio 15/25/45 km, 1:1
con e senza riutilizzo e campioni comuni. Nel 1:1 senza riutilizzo si
massimizza prima il numero di coppie ammissibili. Il miglior bilanciamento
condizionale non è garantito. Si riporta il numero effettivo di controlli,
il riuso massimo e lo scarto standardizzato prima e dopo.

Per Meratese e Brianza centrale allargata, i 22 comuni del matching base
hanno un vantaggio relativo di +5,22 / +7,14 / +9,96 punti. I controlli
effettivi sono 9,27 e lo scarto standardizzato massimo residuo è 0,54.
L’allargamento dal 1994 al 2001 resta tra circa 4,7 e 5,7 punti per i cambi
principali di covariate, riuso, distanza e supporto nella stessa area.
Cambia sensibilmente il confronto scelto. Con il nucleo centrale di 9
comuni lo scarto cresce di 7,37 punti, con bilanciamento peggiore e solo 17
comuni meratesi abbinati. Con i donatori esterni, cresce di 0,99 nel
matching base. I pesi di sovrapposizione danno anch’essi circa un punto
di crescita con i donatori esterni se si includono i referendum. Per la
Brianza centrale il supporto comune pienamente bilanciato si riduce
drasticamente aggiungendo le covariate sociali al modello di propensione.
I risultati descrivono estimandi e campioni diversi.

Nel confronto base con la Brianza centrale allargata, i +4,74 punti di
crescita del saldo relativo del Meratese si scompongono in:

| Famiglia | Contributo al saldo 1994–2001 |
| --- | ---: |
| PPI e liste popolari | +2,78 |
| Forza Italia | +2,44 |
| Lega | −1,42 |
| PDS–DS | +0,35 |
| CCD–CDU | +0,45 |
| Destra post-MSI | +0,81 |
| PRC–PdCI e altre formazioni | −0,67 |

Il saldo originale attribuisce segno zero al PPI 1994, segno positivo alla
lista dei Popolari del 1996 e a La Margherita 2001. Per la componente popolare
i +2,78 sono quindi il contributo aritmetico sotto la codifica d’epoca. Lo
scarto relativo della quota popolare aumenta di +1,69. A segno sempre neutro
per le liste popolari, e tenendo fisso anche il trattamento della destra
post-MSI, l’allargamento netto scende a circa +1,62. Alcune liste minori
post-MSI hanno codifica diversa tra tornate. La scomposizione separa quote,
contributi firmati e differenze rispetto alla convenzione fissa, senza
attribuire trasferimenti tra persone o partiti.

## File e riproduzione

- pannello-comunale.csv e quote-e-contributi.csv: base comunale e conto
  elettorale per famiglia e tornata, verificato sui totali di lista e sul saldo
  pubblicato.
- associazioni-condizionate.csv, interazioni-controllate.csv,
  interazioni-congiunte-e-pendenze.csv: specifiche, coefficienti, intervalli
  e test di sensibilità.
- casi-universo.csv, adiacenze contiguita-100m.csv e sensibilita-casi*.csv:
  soglie, casi opposti, numerosità e progressione.
- coppie-matching.csv, bilanciamento-matching.csv, robustezza-matching.csv e
  pesi-di-sovrapposizione.csv: controlli, supporto, otto misure di
  sovrapposizione, peso e traiettorie.
- scomposizione-comunale.csv e scomposizione-aree-e-matching.csv: identità
  contabile per famiglia, periodo e gruppo.
- parrocchie-milano-1986-verifica-ocr.csv e parrocchie-milano-1986-comuni.csv:
  numeri, pagina, testata del luogo e conteggi. Conservano gli estremi per
  verifica, senza indirizzi o dati personali. I file Modelli e correlazioni
  riportano le analisi ambrosiane.

Dalla cartella, con Python, pandas, numpy, scipy, geopandas e matplotlib:

    python dati.py
    python modelli.py
    python matching.py
    python sovrapposizione.py
    python parrocchie.py
    python approfondimenti.py
    python grafico.py

La base proviene dal lavoro locale meccanismi. Per la cartografia il percorso
predefinito è fonti-locali/Limiti01012026_g.zip. È possibile indicare un'altra
collocazione dell'archivio ISTAT con MOSAICO_CONFINI_2026.
Il sorgente PDF ufficiale del decreto e le immagini temporanee sono in
fonti-locali, escluse dallo staging. Per riprodurre le colonne OCR, usare
pdftocairo a 200 dpi, x 75 e 828, y 192, larghezze 753 e 750, altezza 1970,
quindi ocr-parrocchie.ps1 con OCR italiano WinRT e Windows PowerShell.
