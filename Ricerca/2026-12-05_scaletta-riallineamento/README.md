# Dopo la DC. Scaletta di ricerca e prove sperimentali

## Domanda

Perché territori con un radicamento democristiano comparabile hanno seguito traiettorie diverse dopo il 1992? Vogliamo distinguere la tenuta del voto popolare, la risposta alla nuova offerta politica, la formazione di coalizioni locali e il mutamento dell’elettorato. La finestra principale va dal 1987 al 2001. Il dopoguerra serve a ricostruire i punti di partenza e le elezioni dopo il 2001 a verificare la durata delle traiettorie.

Il Meratese e la Brianza centrale divergono già nel 1994. Nel 2001 una parte del divario dipende dalla collocazione della Margherita nel centrosinistra, e il quadro cambia usando le dieci province come riferimento. Olgiate Molgora e Vimercate presentano inoltre profili diversi tra voto di lista e voto di collegio. Questi sono i fatti che ogni spiegazione deve riuscire a tenere insieme. [Scomposizione del divario](../2026-12-04_anatomia-riallineamento/README.md) · [Liste e candidature](../2026-12-05_mattarellum/README.md)

## Ordine di lavoro

| Passo | Cosa fare | Cosa produce o decide |
| --- | --- | --- |
| 1. Voto dichiarato nel 1992 e nel 1994 | In ITANES 1994, verificare la domanda 34 sul voto alla Camera nel 1992 e la 27 sulla lista proporzionale nel 1994. Controllare universo delle domande, astensione, mancata risposta, pesi, geografia e confronto con i risultati ufficiali. | Una matrice aggregata con numerosità e incertezza, più un Sankey per l’Italia. Una lettura separata per il Nord dipende dalla precisione delle stime. |
| 2. Cosa permettono i voti comunali | Calcolare i limiti dei flussi compatibili con i totali. Considerare chi entra o esce dall’elettorato, astensione e schede senza voto valido. Confrontare Meratese, Brianza centrale e altri comuni comparabili sulla base di dati anteriori al 1994. | Una tabella distingue le conclusioni che reggono nei diversi scenari da quelle che dipendono da ipotesi sui flussi. Un modello ecologico si prova se aggiunge informazione stabile rispetto a questi limiti. |
| 3. Confronto di meccanismi in simulazione | Costruire tre scenari minimi con gli stessi punti di partenza. Fissare vincoli, dati esclusi dalla calibrazione e criteri di confronto prima di stimare. | Un grafico confronta previsioni e dati per lista, affluenza e scheda. Se più scenari fanno le stesse previsioni, si esplicita quale dato servirebbe a distinguerli. |
| 4. Cronologie locali | Ricostruire, per Merate, Olgiate Molgora, Vimercate e almeno un comune comparabile orientatosi diversamente, i passaggi tra liste, gli accordi fra gruppi, le candidature e le date dei rinnovi. | Cronologie basate su fonti datate. Una rete o un’alleanza nata dopo il 1994 può contribuire alla tenuta successiva. Per il passaggio iniziale servono tracce anteriori o coeve. |
| 5. Incentivi istituzionali | Valutare se i dati sulle comunali degli anni Novanta consentano un confronto attorno alla soglia dei 15.000 abitanti. Misurare prima il numero di candidati e la presenza di alleanze popolari già al primo turno. | Un bilancio della fattibilità del quasi-esperimento, con eventuale estensione geografica per avere osservazioni sufficienti ai due lati. La domanda riguarda la formazione delle coalizioni comunali. |

[Questionari ITANES](https://www.cnes.community/index.php/questionnaires/italy-questionnaires/) · [Dati ITANES](https://www.itanes.it/data-portal/) · [Registro delle ipotesi e delle fonti locali](../2026-12-03_meccanismi/fonti-e-ipotesi.md)

## Il primo esperimento da costruire

Far partire gli stessi comuni simulati dalle quote di voto e dai profili sociali osservati entro il 1992. Confrontare tre ipotesi, introducendole una alla volta.

| Ipotesi | Cosa varia | Osservazione che può distinguerla |
| --- | --- | --- |
| Riallineamento dell’offerta | Cambiano liste e alleanze disponibili, mantenendo stabili le preferenze dei gruppi iniziali. | Il modello riesce a riprodurre sia la tenuta del PPI sia le quote di FI e Lega nel 1994? Spiega anche la distribuzione osservata dell’affluenza? |
| Reti e candidature locali | A parità di offerta nazionale, candidature e alleanze già documentate modificano la mobilitazione o la scelta di scheda. | A parità di candidati di collegio, il modello riproduce i comuni in cui il vantaggio si concentra sull’uninominale e quelli in cui compare già sulle liste? |
| Ricambio dell’elettorato | In due simulazioni distinte variano il peso delle coorti o le entrate e uscite per mobilità residenziale. Le preferenze di ciascun gruppo restano stabili. | Il cambiamento richiesto dal modello è compatibile con i volumi demografici osservabili? Compare nei tempi previsti in comuni con dinamiche demografiche analoghe? |

Cominciare con un modello semplice di gruppi di elettori. Consentire combinazioni di meccanismi dopo aver confrontato i tre scenari elementari. Un parametro sulla conversione ideologica richiede misure individuali uguali o comparabili tra le rilevazioni. Le posizioni CHES, Ray o Barnes descrivono l’offerta o le sue percezioni e vanno interpretate sul proprio piano di misura.

Impostare lo scenario iniziale sui dati fino al 1992, usando i flussi dichiarati del 1994 per circoscrivere le transizioni plausibili. Impiegare la Camera 1996 per una prima verifica e tenere il 2001 e blocchi di comuni fuori dalla calibrazione. Le tornate storiche sono già note e questa è una verifica su dati esclusi dalla stima. Ripetere i confronti con Brianza centrale, dieci province e comuni abbinati. Sulle schede di collegio, aggiungere il confronto fra comuni con gli stessi candidati. Valutare insieme PPI e successive liste popolari, Lega, FI, sinistra postcomunista, altre liste e affluenza. Un modello che riproduce il saldo ma fallisce su queste componenti viene rivisto. Il calendario e i documenti locali servono a verificare che gli eventi invocati precedano gli esiti che dovrebbero spiegare.

Prima di usare l’inferenza ecologica per leggere i comuni reali, provarla su comuni simulati in cui conosciamo i flussi. Generare anche uno scenario in cui la tenuta del PPI è identica tra zone ma la provenienza del voto a FI cambia. Dare al modello solo i totali per lista e misurare quante volte trova un divario del PPI dove la simulazione non ne contiene. Ripetere con flussi e tassi di astensione diversi per zona.

Nel passaggio a un modello gerarchico, provare pesi diversi per l’informazione nazionale ITANES. Verificare anche la dipendenza fra comuni vicini, simulando scenari in cui il comportamento varia per gruppi di comuni contigui e tenendo interi blocchi territoriali fuori dalla stima.

## Una prova separata sulle regole comunali

La riforma del 1993 introduce regole diverse sopra e sotto i 15.000 abitanti. Una verifica attorno alla soglia può misurare se il cambio di regole alteri il numero di candidature e gli accordi già al primo turno, a condizione di ricostruire la popolazione legale applicata, la copertura dei dati e l’equilibrio delle caratteristiche precedenti alla riforma. Servono verifiche su diverse finestre di popolazione e su eventuali altre norme che cambiano alla stessa soglia. Se i comuni utili sono pochi, si estende il campione prima di stimare. L’effetto riguarderebbe i comuni vicini alla soglia e il pacchetto di regole che vi cambia. [Legge 81/1993](https://www.normattiva.it/atto/caricaDettaglioAtto?atto.codiceRedazionale=093G0149&atto.dataPubblicazioneGazzetta=1993-03-27) · [Bordignon, Nannicini e Tabellini](https://doi.org/10.1257/aer.20131024)

## Primo ciclo e criteri per proseguire

Il primo ciclo ha prodotto [la matrice ITANES 1992–1994, i limiti comunali del flusso DC → PPI e il primo esperimento Monte Carlo](../2026-12-05_itanes-flussi/README.md).

- Chiudere prima la matrice ITANES, la verifica dei limiti comunali e la tabella delle previsioni da confrontare. Avviare in parallelo l’inventario delle fonti per le quattro cronologie.
- Usare i cluster già disponibili per cercare analoghi e casi opposti. La scelta dei comuni di confronto per la verifica quantitativa si basa sui dati precedenti al 1994. I casi d’archivio possono essere scelti anche per la divergenza successiva, utile al confronto storico.
- Separare la svolta del 1992–1994 dal consolidamento fino al 2001. Per ogni risultato, registrare il territorio di riferimento, la scheda, il denominatore e i dati mancanti.
- Affrontare i collegamenti con Milano come verifica distinta. Nel breve si può usare il pendolarismo pre-1994. Per valutare il trasferimento di residenti servono origini e destinazioni anagrafiche storiche. Una variazione dell’offerta ferroviaria diventa candidata a una prova quasi-sperimentale solo dopo averne documentato data, scelta del tracciato e confrontabilità dei comuni prima del cambiamento.
- Conservare il protocollo, il codice, le figure e le tabelle aggregabili nella cartella di ricerca. Registrare anche le ipotesi indebolite o rimaste indistinguibili.
