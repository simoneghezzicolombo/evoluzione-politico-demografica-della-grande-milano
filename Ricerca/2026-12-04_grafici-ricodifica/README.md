# Quando si apre lo scarto? Confronto tra classificazioni

Le figure riproducono il confronto fra Olgiate Molgora, Meratese (24 comuni) e Brianza centrale (31 comuni). A ogni data si sottrae al saldo sinistre meno destre locale il saldo delle dieci province. Un numero positivo indica un saldo locale più favorevole alla sinistra del riferimento. Le aree sono aggregate per voti validi, con i denominatori originali per i proxy referendari.

![Serie prima e dopo, 1946–2026](01-prima-dopo-1946-2026.png)

![Dettaglio della Camera, 1992–2001, e quota Lega](02-dettaglio-1992-2001.png)

| Territorio | Scarto Camera 1994 | Scarto Camera 1996 | Scarto Camera 2001 | Lega 1994 | Lega 1996 | Lega 2001 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Olgiate Molgora | −2,23 | −1,20 | +1,47 | 23,13% | 31,85% | 15,16% |
| Meratese · 24 | −2,37 | −2,89 | +1,09 | 23,67% | 31,20% | 14,22% |
| Brianza centrale · 31 | −6,94 | −9,42 | −8,60 | 24,91% | 28,43% | 14,18% |
| Dieci province | 0 | 0 | 0 | 21,35% | 23,82% | 11,21% |

Gli scarti della tabella usano la ricodifica rivista e sono espressi in punti percentuali. Nel 1996 la Lega si presenta da sola. Per confrontare i tre voti di lista, il saldo mantiene il suo segno a destra nel 1994, 1996 e 2001. I Popolari per Prodi del 1996 e la Margherita del 2001 contribuiscono al centrosinistra. Con questo criterio il maggiore allontanamento tra Meratese e Brianza centrale si distribuisce sulle tre tornate. Il loro divario passa da 4,57 punti nel 1994 a 6,53 nel 1996 e a 9,69 nel 2001. Nel 1996 l’offerta è tripolare, mentre il confronto per famiglie registra direttamente l’aumento del voto leghista. [Camera, elezioni 1996](https://documenti.camera.it/leg18/dossier/Pdf/AC0337.pdf#page=155)

## Definizione del confronto

- **Prima** riproduce la codifica originaria dell’atlante. Dal 4 dicembre 2026 l’atlante mostra la codifica rivista, corrispondente a **Dopo**. Lo script verifica tutti i saldi comunali e il riferimento delle dieci province contro la versione attiva.
- **Dopo** applica 42 delle 48 righe della [bozza v2](../PROPOSTA_RICODIFICA_SALDO_STORICO_V2.md) e tre ritocchi. Lascia separate la lista di +Europa alle europee 2019 e quelle di M5S e Stati Uniti d’Europa nel 2024. Rimanda le attribuzioni di Destra Nazionale (2006), Progetto Nazionale e Rifondazione Missina Italiana (2013) alla verifica delle liste. Aggiunge Fiamma Tricolore nel 1996 e nel 1999 e Alternativa Popolare nel 2024.
- Le colonne di sensibilità tengono, in prove distinte, il voto della Lega del 1996 fuori dal saldo, la Lega Lombarda del 1992 a destra oppure le due liste a componente popolare del 1996 e del 2001 fuori dal saldo. Ogni prova ricalcola il riferimento delle dieci province. L’ipotesi con la Lega autonoma sposta il Meratese da −2,89 a +4,48 punti nel 1996 rispetto al grafico principale. È una misura sensibile al cambio di perimetro del saldo tra un’elezione e l’altra.

[Scarti e quote per consultazione](serie-confronto.csv) · [Liste ricodificate](ricodifiche-applicate.csv) · [Codice](analisi.py) · [Verifica precedente](../VERIFICA_RICODIFICA_SALDO_STORICO_V2.md)

Riproduzione con Python, pandas, NumPy e matplotlib. Da questa cartella eseguire `python analisi.py`.

## Simulazione per tutte le consultazioni

Le due figure estese coprono tutte le 30 elezioni di lista del corpus. La Costituente del 1946 è indicata da un quadrato nel grafico delle politiche. La linea continua mostra il saldo rivisto. Il tratteggio mostra il controfattuale contabile che include a destra anche le tre liste iniziali del filone lombardo–federale, nell'ordine Camera 1987, europee 1989 e Camera 1992. È una prova di sensibilità del saldo alla classificazione delle formazioni autonomiste, distinta dalla ricostruzione delle loro alleanze effettive. Nelle altre tornate le due curve coincidono.

![Simulazione per tutte le politiche](03-simulazione-tutte-le-politiche.png)

![Simulazione per tutte le europee](04-simulazione-tutte-le-europee.png)

| Consultazione | Olgiate Molgora | Meratese · 24 | Brianza centrale · 31 |
| --- | ---: | ---: | ---: |
| Camera 1987 | −3,04 | −1,27 | −1,63 |
| Europee 1989 | −3,46 | −2,08 | −2,30 |
| Camera 1992 | −11,75 | −9,16 | −9,89 |

Effetto della variante sullo scarto, in punti percentuali. Nel 1992 i tre territori si spostano tutti verso destra rispetto al nuovo riferimento. Il divario Meratese meno Brianza centrale vale −2,81 punti nel saldo rivisto e −2,09 adottando la variante. Nel 1994 è +4,57 in entrambi i casi.

La quota Lega segue solo la Lega Lombarda, Lega Lombarda–Alleanza Nord e le corrispondenti liste federali o della Lega per Salvini Premier. Nei cartelli con più componenti viene contato il voto alla lista intera, compresa la lista congiunta delle europee 2014. La serie lascia fuori le formazioni concorrenti e la Liga Veneta ancora in lista separata. Il pannello parte dalla prima presenza del filone lombardo–federale nel corpus, senza disegnare zeri precedenti. Il riferimento delle dieci province è ponderato per voti validi. [Senato, composizione storica dei gruppi 1987–1992](https://www.senato.it/legislature/10/composizione/gruppi-parlamentari/riepilogo-della-composizione/composizione?did=00000009&leg=10&tipo=storica) · [Lega, archivio sulla lista del 1989](https://www.leganord.org/phocadownload/ilmovimento/storia_ln/02_lega_nord_storia88_95.pdf#page=5)

[Elenco delle liste seguite](liste-lega.csv) · [Serie completa, quote e scenari](serie-confronto.csv)

[Verifica del riferimento Italia](voti-ricodificati-italia.csv) con i totali delle liste ricodificate. Il riferimento nazionale usa la stessa fonte di ciascuna consultazione già adottata dall’atlante.

## Traiettoria assoluta delle dieci province

![Quote e saldo delle dieci province](traiettoria-dieci-province.png)

I voti dei comuni sono sommati prima di calcolare le quote. Il saldo è la quota sinistra meno la quota destra sui voti validi di tutte le liste. Prima del 1994 il saldo confronta famiglie storiche. Nel 1992 la DC vale il 23,04% e la Lega Lombarda il 18,65%, entrambe fuori dal saldo. Il tratto si interrompe al 1994 per rendere evidente il cambio di sistema partitico.

Dalla Camera 1994 la destra è avanti in tutte le politiche osservate. Il margine assoluto è 30,10 punti nel 1994, 20,31 nel 2001, 5,43 nel 2013 e 21,44 nel 2022. Nel 1996 il saldo conta la Lega nella famiglia di destra anche se si presenta come polo autonomo. Le europee 2014 sono l’unica tornata con saldo positivo dal 1994 (+8,04 pp). Rispetto all’Italia, l’area resta sistematicamente più a destra dal 1994. Lo scarto si riduce da −21,97 a −4,70 fra Camera 1994 e Camera 2022 e da −18,49 a −6,55 fra europee 1994 ed europee 2024.

[Serie integrale per tornata, inclusa la Costituente](serie-dieci-province.csv) · [Codice](traiettoria-dieci-province.py)

### Il passaggio dal 1992 al 1994

![Quote delle principali liste prima e dopo il 1994](il-passaggio-1992-1994.png)

PDS e Rifondazione passano dal 17,25% al 18,16%. Il PSI scende dal 13,07% all’1,30%. Forza Italia debutta al 27,13%, mentre la Lega passa dal 18,65% al 21,35%. Nel saldo storico la Lega è separata nel 1992 ed entra a destra nel 1994. Il salto del saldo somma quindi la trasformazione della scheda e il cambio di collocazione. Le affinità di colore fra le barre servono a leggere le famiglie e le offerte di centro nelle due elezioni.

[Quote delle liste](liste-ponte-1992-1994.csv) · [Codice della figura](passaggio-1992-1994.py)

La voce «Altre liste» nella figura indica tutte le liste senza un segmento nominato. Vale 24,44% nel 1992 e 11,75% nel 1994. Comprende anche liste già attribuite a un’area politica nel saldo, come Verdi e Rete. [Dettaglio completo](liste-non-evidenziate-1992-1994.csv).
