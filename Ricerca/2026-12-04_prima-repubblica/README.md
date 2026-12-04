# La Brianza prima del 1994

![Il voto alla DC dal 1946 e il confronto con le collocazioni del sondaggio del 1968](prima-del-1994.png)

## Voto comunale dal 1946

La DC ottiene il **56,3%** nel Meratese e il **38,1%** nelle dieci province alla Costituente. Nel 1948 è al **68,9%** contro **51,6%**. Il vantaggio relativo tocca **24,8 punti percentuali** nel 1963 e scende a **7,7** nel 1992. È la traiettoria del voto a una lista, calcolata sui voti validi di lista e con lo stesso perimetro di comuni usato nel pilota CHES. La Brianza centrale è il perimetro allargato di 31 comuni e il Meratese comprende i 24 comuni già definiti nel dossier di ricerca.

## Quanto era spostato a destra il voto nel 1968?

L'indagine elettorale nazionale di Samuel H. Barnes chiese agli intervistati di collocare i partiti sulla scala sinistra–destra. Per esempio, nella tabella II il PCI ha **12,4**, il PSI–PSDI **32,7**, la DC **55,3** e il MSI **78,0**. Il codice usa la media riportata per tutti gli intervistati che hanno collocato il partito. La tabella indica la scala da 0 a 99. La media pondera questi punteggi per i voti comunali alle liste raccordate. Non si stima l'autocollocazione dei residenti.

| Territorio | Indice | Scarto dalle dieci province |
| --- | ---: | ---: |
| Dieci province | 41,71 | — |
| Meratese | 46,06 | +4,35 |
| Merate | 46,78 | +5,06 |
| Olgiate Molgora | 46,80 | +5,09 |
| Brianza centrale allargata | 42,83 | +1,12 |
| Vimercate | 41,49 | −0,22 |

La copertura è del 99,54% dei voti nelle dieci province e del 99,78% nel Meratese. Il raccordo monarchico usa il punteggio MON per la lista PDIUM. Le liste minori senza raccordo restano fuori dal denominatore dell'indice. Limitandosi alle tre liste maggiori (DC, PCI, PSI–PSDI), lo scarto del Meratese resta positivo (+7,85) e quello di Vimercate diventa +2,18. Quell'esercizio copre circa l'81% dei voti delle dieci province e l’88% di quelli del Meratese. Serve a verificare la sensibilità del confronto e omette anche liste con punteggi osservati.

Per scomporre lo scarto si moltiplica la differenza di quota di ciascuna lista per la sua posizione centrata sulla DC (55,3). Il contributo del minor voto al PCI vale **+5,06** punti della scala nel Meratese. Il minor voto a PLI e MSI compensa parte di quello scarto. La quota PCI tra le liste raccordate è **11,7%** nel Meratese e **23,5%** nelle dieci province. In questa metrica lo scarto verso destra del Meratese corrisponde soprattutto al peso ridotto della sinistra, a cui si accompagna il radicamento democristiano. La scomposizione dipende dal punto di centratura.

- [Italian Mass Election Survey 1968, ICPSR 7953](https://www.icpsr.umich.edu/web/ICPSR/studies/7953)
- [Barnes, *Left, Right, and the Italian Voter*, tabella II, p. 9 del PDF](https://cdn.isr.umich.edu/pubFiles/historicPublications/Leftright_3072a_.PDF#page=9)

## Integrazione europea

Sono stati incrociati i punteggi di Ray per i partiti con i voti locali per le Europee 1984 e per la Camera 1992 e 1996. Si usa la variabile `position`, su scala da 1 a 7. Le valutazioni storiche sono retrospettive. Il Meratese supera la media delle dieci province di **0,14** sulla scala Ray nel 1984, **0,14** nel 1992 e **0,25** nel 1996 (**0,22** contando soltanto i raccordi diretti nel 1996). Si tratta dell'orientamento europeo attribuito ai partiti votati. L'analisi non misura quanto ciascun elettore ci tenesse all'Europa. L'esclusione delle liste senza punteggio varia per territorio, specie nel 1992 (copertura 90,70% nelle dieci province e 97,08% nel Meratese). Il 1984 è un'elezione europea e gli altri due punti sono politiche. Le tre osservazioni da sole non stabiliscono una tendenza omogenea.

- [Ray–Marks–Steenbergen, archivio CHES-Europe](https://www.chesdata.eu/ches-europe/)

## Fonti anteriori al 1968

- **Dal 1948, programmi dei partiti.** Il catalogo del Manifesto Project documenta programmi italiani del 1948. I punteggi RILE provengono dal contenuto dei testi. Possono estendere la verifica sul lato dei partiti se si esamina la copertura delle liste e il trattamento dei programmi congiunti. Qui il RILE non è ancora calcolato. [Catalogo dei programmi italiani](https://manifesto-project.wzb.eu/down/data/2016a/codebooks/documents_MPDataset_MPDS2016a.pdf#page=89) · [Codebook del Manifesto Project](https://manifesto.wzb.eu/down/data/2026a/codebooks/codebook_MPDataset_MPDS2026a.pdf)
- **Dal 1952, opinioni su Europa e politica estera.** Isernia ha analizzato sei rilevazioni italiane di quel periodo. Il dataset armonizzato di Fazio e Isernia contiene interviste per l'Italia e altri tre paesi, su campioni per quote. È una base per indagare singole questioni, dopo il controllo delle variabili per anno. [Isernia, *Present at creation*](https://doi.org/10.1111/j.1475-6765.2007.00767.x) · [Fazio e Isernia, articolo e accesso ai dati 1952–1970](https://doi.org/10.1016/j.dib.2025.112232)
- **1959–1960, cultura civica.** L'indagine di Almond e Verba include l'Italia e offre un riscontro storico su partecipazione e appartenenze. I campioni nazionali di questi archivi servono a interpretare il voto e non permettono di stimare direttamente le opinioni storiche nei singoli comuni del Meratese. [ICPSR, Civic Culture Study](https://www.icpsr.umich.edu/web/ICPSR/studies/7201/versions/V2)

## Riproduzione

Eseguire `python Ricerca/2026-12-04_prima-repubblica/analisi.py` con pandas e matplotlib. L'opzione `--ray` consente di usare una copia locale del CSV ufficiale verificato. Il dossier pubblica il voto aggregato, i raccordi documentati, l'indice con copertura e la figura. L'atlante è separato dall'analisi.
