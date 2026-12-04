# Quando si apre lo scarto? Confronto tra classificazioni

Le figure riproducono il confronto fra Olgiate Molgora, Meratese (24 comuni) e Brianza centrale (31 comuni). A ogni data si sottrae al saldo sinistre meno destre locale il saldo delle dieci province. Un numero positivo indica un saldo locale più favorevole alla sinistra del riferimento. Le aree sono aggregate per voti validi di lista, come nell’atlante. I proxy referendari mantengono i propri denominatori.

![Serie prima e dopo, 1946–2026](01-prima-dopo-1946-2026.png)

![Dettaglio della Camera, 1992–2001](02-dettaglio-1992-2001.png)

| Territorio | Camera 1996, prima | Camera 1996, dopo | Camera 2001, dopo | Camera 2001, Margherita separata | Europee 2024, dopo meno prima |
| --- | ---: | ---: | ---: | ---: | ---: |
| Olgiate Molgora | −1,30 | +6,83 | +1,47 | −3,13 | −0,35 |
| Meratese · 24 | −2,99 | +4,48 | +1,09 | −3,65 | −0,30 |
| Brianza centrale · 31 | −9,37 | −4,82 | −8,60 | −8,89 | −0,25 |

Valori in punti percentuali. Nel 1992 e nel 1994 le due codifiche principali coincidono. Nel 1996 trattare la Lega come polo autonomo cambia la posizione di Olgiate e del Meratese rispetto al riferimento. Nel 2001 il saldo positivo nell’area meratese dipende dall’inclusione della Margherita. La prova tiene fuori tutta la lista congiunta e quantifica quanto pesa, senza imputare voti alle singole componenti. Alle europee 2024 il saldo aggregato delle dieci province cresce di circa 1,55 punti. Lo scarto locale si riduce leggermente nelle tre aree perché il riferimento aumenta più del saldo locale.

## Definizione del confronto

- **Prima** replica i saldi pubblicati nell’atlante. Lo script controlla i saldi comunali e il riferimento aggregato di tutte le 30 elezioni contro i dati incorporati nel sito.
- **Dopo** traduce in uno scenario la proposta di discussione. Applica 42 delle 48 righe della [bozza v2](../PROPOSTA_RICODIFICA_SALDO_STORICO_V2.md), più quattro ritocchi. Lascia separate la lista di +Europa alle europee 2019 e quelle di M5S e Stati Uniti d’Europa nel 2024. Rimanda le tre attribuzioni minori Destra Nazionale (2006), Progetto Nazionale e Rifondazione Missina Italiana (2013) alla verifica delle liste. Aggiunge Fiamma Tricolore nel 1996 e nel 1999, Alternativa Popolare nel 2024 e la Lega del 1996 come polo autonomo. Le liste popolari del 1996 e del 2001 continuano a contribuire al centrosinistra elettorale.
- Le colonne di sensibilità tengono, in prove distinte, la Lega del 1996 a destra, la Lega Lombarda del 1992 a destra oppure le due liste a componente popolare del 1996 e del 2001 fuori dal saldo. Ogni prova ricalcola il riferimento delle dieci province.

[Scarti per consultazione](serie-confronto.csv) · [Liste ricodificate](ricodifiche-applicate.csv) · [Codice](analisi.py) · [Verifica precedente](../VERIFICA_RICODIFICA_SALDO_STORICO_V2.md)

Riproduzione con Python, pandas, NumPy e matplotlib. Da questa cartella eseguire `python analisi.py`.
