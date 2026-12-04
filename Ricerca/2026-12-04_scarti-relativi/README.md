# Scarti dalle dieci province su scale confrontabili

Per ogni consultazione lo zero è il valore aggregato delle dieci province. Per l'atlante si pesano i comuni con i voti validi di lista. Per CHES, Barnes e Ray si pesano i punteggi per i voti alle liste raccordate. Per il referendum 2025 si usano gli elettori, per i risultati 2016 e 2026 i voti validi. Si divide lo scarto dalla media ponderata per la **deviazione standard non ponderata dei risultati comunali osservati** nello stesso indicatore e nella stessa tornata. Per esempio, +1 indica uno scarto di una deviazione standard comunale sopra il riferimento nel verso esplicitato.

Il verso nella colonna standardizzata è positivo verso sinistra per il saldo, CHES generale, CHES economico e Barnes, verso valori socialmente più liberali per CHES valori e verso maggiore integrazione per CHES Europa e Ray. Nei referendum il positivo significa più affluenza, più Sì nel 2016 o più No nel 2026. La standardizzazione rende leggibile l'ampiezza relativa entro le distribuzioni territoriali. Gli assi, i campioni e i comportamenti osservati restano diversi. Un valore vicino a zero indica vicinanza al riferimento. La misura non è un intervallo di confidenza.

## Confronto recente

Scarti in deviazioni standard comunali. Il riferimento, dieci province, è zero in tutte le colonne.

| Territorio | Europee 2024 saldo | CHES generale | CHES economia | CHES valori | CHES Europa |
| --- | ---: | ---: | ---: | ---: | ---: |
| Milano | +1,99 | +1,94 | +1,77 | +2,05 | +1,86 |
| Vimercate | +1,70 | +1,60 | +1,56 | +1,63 | +1,52 |
| Vimercatese | +0,48 | +0,51 | +0,50 | +0,49 | +0,48 |
| Merate | +0,33 | +0,33 | +0,18 | +0,40 | +0,56 |
| Olgiate Molgora | +0,44 | +0,41 | +0,40 | +0,41 | +0,45 |
| Meratese | +0,06 | +0,06 | +0,04 | +0,05 | +0,15 |
| Brianza centrale allargata | −0,52 | −0,41 | −0,51 | −0,41 | −0,25 |

La scala relativa cambia la lettura del confronto fra assi. A Vimercate nel 2024 lo scarto nativo rispetto alle dieci province è di 0,47 punti su economia e 0,90 sui valori. Una volta rapportati alla variabilità comunale, i due scarti sono **+1,56 e +1,63**. Si tratta di distanze territoriali comparabili come ordine di grandezza. Sul CHES generale usando solo i raccordi diretti, Vimercate sale a +1,93, il Meratese resta a +0,02 e la Brianza centrale è a −0,42.

Le altre consultazioni danno un controllo distinto. Nel **2025** l'affluenza al quesito cittadinanza è +0,24 nel Meratese, −0,29 in Brianza centrale e +1,51 a Vimercate. Nel **2026** la quota No sulla giustizia è −0,01 nel Meratese, −0,49 in Brianza centrale e +1,32 a Vimercate. Sono unità di dispersione del quesito e del suo denominatore.

## Che cosa cambia nel tempo

Scarto CHES sinistra–destra generale, orientato verso sinistra e standardizzato entro ciascuna tornata.

| Consultazione | Vimercate | Meratese | Brianza centrale |
| --- | ---: | ---: | ---: |
| Europee 1999 | +1,15 | +0,02 | −0,59 |
| Camera 2006 | +1,03 | −0,04 | −0,63 |
| Europee 2014 | +1,37 | +0,12 | −0,35 |
| Europee 2019 | +1,84 | +0,04 | −0,52 |
| Europee 2024 | +1,60 | +0,06 | −0,41 |

Vimercate è distinta dal riferimento già nel 1999. Alle Europee la distanza relativa cresce fino al 2019 e si attenua nel 2024. Il saldo dell'atlante mostra lo stesso ordine generale e un distacco simile. Il Meratese nel suo insieme resta vicino a zero con CHES, mentre il confronto con la Brianza centrale dà sempre uno scarto a suo favore. Le politiche sono riportate come verifica a sé stante.

In prospettiva storica, Barnes 1968 dà al Meratese **−0,76** sul sinistra–destra standardizzato e a Vimercate **+0,04**. Ray dà al Meratese **+1,16 nel 1984, +0,86 nel 1992 e +0,97 nel 1996** sulla sola integrazione europea. Le valutazioni storiche di Ray sono retrospettive. In quei casi l'indice grezzo meratese supera la media delle dieci province di +0,14, +0,14 e +0,25 su scala 1–7. I valori Ray si leggono nel quadro di una dispersione comunale più ridotta per quelle tornate e non formano una serie continua con Barnes o CHES.

## File

[Scarti nativi e standardizzati per tutte le consultazioni elaborate](scarti-dalle-dieci-province.csv) · [Confronti CHES e referendum](../2026-12-04_ches-confronti/) · [Dossier Prima Repubblica](../2026-12-04_prima-repubblica/) · [Documentazione CHES-Europe](https://www.chesdata.eu/ches-europe/)

Eseguire `python Ricerca/2026-12-04_scarti-relativi/analisi.py` con pandas e NumPy. I dati del 1968 e CHES sono stime della posizione dei partiti votati, ponderate con i voti locali.
