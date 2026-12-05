# Dopo l’ultimo voto alla DC

## Che cosa dichiarano gli intervistati ITANES

![Sankey del voto dichiarato alla Camera nel 1992 e nel 1994](flussi-itanes-1992-1994.png)

Dei 2.600 intervistati nel 1994, 424 dichiarano un voto DC nel 1992. Tra questi il **28,8% ponderato** indica Forza Italia nel 1994 e l’**11,4%** il PPI. Il 17,1% indica una coalizione o dà una risposta generica e il 22,1% non ricorda o non dichiara una scelta. L’astensione dichiarata è il 4,4% e le schede bianche o nulle l’1,6%. Il denominatore include tutti i 424. Le percentuali ai lati del Sankey hanno invece al denominatore tutti i 2.600 intervistati ponderati.

| Area | Intervistati che indicano DC | Forza Italia | PPI | Risposta generica o mancante |
| --- | ---: | ---: | ---: | ---: |
| Italia | 424 | 28,8% | 11,4% | 39,2% |
| Nord-Ovest | 98 | 24,5% | 15,6% | 45,0% |
| Lombardia | 54 | 25,5% | 21,0% | 40,8% |

La quota di PPI tra chi indica la DC è più alta nelle risposte lombarde, con un intervallo indicativo ampio, dall’11,8% al 34,6%. I tre campioni sono annidati. Il sondaggio non consente stime per il Meratese e l’intervallo non misura gli errori di ricordo, selezione o mancata risposta. Il 41,1% ponderato del campione complessivo manca di un’informazione utilizzabile sul voto del 1992. I tassi dichiarati riguardano chi ricorda la DC e le risposte che abbiamo potuto codificare.

La base usa `q34` per il voto passato, `q27` per il proporzionale del 1994 e `q14` per distinguere l’astensione. Si applica il peso `weight` descritto nell’introduzione, calibrato su età, genere e titolo di studio. Gli intervalli indicativi sono Wilson al 95% con numerosità effettiva di Kish. Il file per area conserva anche le quote senza pesi. I nomi di leader chiaramente associabili vengono attribuiti alla lista (ad esempio Berlusconi a FI e Martinazzoli al PPI). Con i soli nomi espliciti delle liste, in Italia le due quote sono rispettivamente 25,5% e 10,6%. Le risposte come «Patto per l’Italia», «Progressisti» e le etichette generiche restano visibili senza assegnazione a una lista. In Lombardia si usa `reg=LOM`. Per il Nord-Ovest si usa `zgg=1`.

[Matrice aggregata](matrice-itanes.csv) · [Quote degli ex elettori DC per area](ex-dc-per-area.csv) · [Portale ITANES](https://www.itanes.it/data-portal/)

## Che cosa permettono i risultati comunali

I risultati verificati coprono 24 comuni del Meratese, 31 della Brianza centrale allargata escluso il Meratese e 1.231 comuni nelle dieci province. Per ogni comune, con `D` voti DC nel 1992, `P` voti PPI nel 1994 e `U` persone nell’unione degli iscritti alle due elezioni, il numero di persone presenti in entrambi i conteggi può andare da `max(0, D + P − U)` a `min(D, P)`. Si sommano i limiti comunali e si divide per i voti DC del 1992. Si misura così la possibile continuità entro lo stesso comune.

| Area | Voti DC nel 1992 | Voti PPI nel 1994 | Quota DC → PPI compatibile con i totali |
| --- | ---: | ---: | ---: |
| Meratese | 21.920 | 11.395 | 0–52,0% |
| Brianza centrale | 77.756 | 35.429 | 0–45,6% |

Una tenuta del 25% in entrambe le aree è compatibile con i conteggi. Lo sono anche una tenuta maggiore nel Meratese e una tenuta maggiore in Brianza centrale. I limiti dei due gruppi restano identici anche aggiungendo ricambio oltre alla differenza netta degli iscritti. Nel calcolo si usa come unione minima il maggiore dei due elettorati, con scenari che aggiungono il 5 o il 10% del minore. Questi sono intervalli di compatibilità matematica, non intervalli di confidenza. Il dato aggiuntivo di Monticello Brianza nel 1994 viene dal raccordo già verificato della scheda di collegio e del proporzionale.

[Limiti dei flussi comunali](limiti-comunali.csv) · [Raccordo delle schede del 1994](../2026-12-05_mattarellum/README.md) · [Base elettorale e affluenza](../2026-12-03_meccanismi/README.md)

## Che cosa succede quando conosciamo i flussi

Il pilota Monte Carlo usa gli iscritti e i voti DC effettivi del 1992 come base per simulare il voto PPI nei 55 comuni delle due aree. Il tasso di passaggio degli ex DC al PPI in Brianza centrale è fissato al 24% come parametro illustrativo. Nel Meratese se ne prova uno uguale o superiore da 2,5 a 20 punti. Per i non DC del 1992, inclusi gli iscritti che non hanno espresso un voto valido, il tasso medio di partenza è 5,5%. Varia da comune a comune e, nei due scenari alternativi, cresce o cala nel Meratese di 0,8 punti per una deviazione standard in più della quota DC. I due gruppi generano conteggi binomiali. Il pilota mantiene fissi numero e composizione iniziale degli iscritti e tratta le estrazioni comunali come indipendenti.

Per ciascuno dei 27 scenari si simulano 3.000 repliche. Il metodo in prova è una regressione ecologica lineare distinta per area, con varianza HC3. Riceve soltanto il voto PPI complessivo, la quota DC e il numero degli iscritti. Il suo intervallo nominale al 95% è calcolato sulla differenza tra le due stime.

| Scenario con identica tenuta reale DC → PPI | Divario medio stimato | Falsi positivi | Copertura dell’intervallo |
| --- | ---: | ---: | ---: |
| Passaggio degli altri elettori indipendente dalla quota DC | +0,0 pp | 4,7% | 95,3% |
| Passaggio degli altri elettori più alto nei comuni meratesi con più DC | +12,0 pp | 54,9% | 45,1% |
| Passaggio degli altri elettori più basso nei comuni meratesi con più DC | −12,1 pp | 55,6% | 44,4% |

Nel primo scenario, un divario reale di 10 punti emerge nella direzione corretta in circa il 40% delle repliche. La prima differenza della griglia riconosciuta in almeno l’80% delle repliche è 17,5 punti. Con un divario reale di 10 punti e la correlazione negativa, il divario medio stimato diventa circa −2,2 punti. Questi valori dipendono dal modello e dalle condizioni simulate. Il pilota riguarda il flusso verso il PPI. Un modello congiunto dei flussi verso FI, Lega, altre liste e astensione, con dipendenza spaziale e sensibilità all’informazione iniziale ITANES, è un passo successivo.

[Griglia con bias, errore, copertura e potenza](monte-carlo.csv) · [Scaletta della ricerca](../2026-12-05_scaletta-riallineamento/README.md)

## Riproduzione

Gli script richiedono Python, NumPy, pandas, pyreadstat e Matplotlib. Si usa il file ITANES in italiano dentro l’archivio ufficiale del 1994. Gli output pubblicati sono aggregati.

```text
python Ricerca/2026-12-05_itanes-flussi/analisi.py /percorso/Itanes-1994.zip
python Ricerca/2026-12-05_itanes-flussi/grafico.py
```
