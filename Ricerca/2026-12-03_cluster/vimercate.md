# Vimercate e le traiettorie dei comuni vicini

Ristima esplorativa, con il saldo rivisto pubblicato nell’atlante e il metodo originale. Il K-means ha quattro gruppi ed è stimato sulle serie complete della Camera 1948–2022. I comuni con serie incomplete sono assegnati secondo la distanza sulle date osservate, con le soglie originali. Cambiano 15 assegnazioni su 1.242, con ARI 0,968. Vimercate resta nel C4.

| Comune | 1992 | 1994 | 1996 | 2001 | 2022 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vimercate | +2,3 | +14,1 | +17,6 | +21,8 | +20,0 |
| Ornago | +6,9 | +16,9 | +15,5 | +18,6 | +7,0 |
| Merate | −7,0 | −1,4 | +1,0 | +5,4 | +8,8 |
| Olgiate Molgora | −7,9 | −2,2 | −1,2 | +1,5 | +4,5 |

Scarti dal saldo delle dieci province. Vimercate è vicino alla parità nella media 1948–1987 (+0,35) e nettamente sopra nella media 1996–2022 (+19,8). Nel 2022 il suo scarto si colloca oltre il 99º percentile. Il C4 raccoglie comuni con livelli storici mediamente superiori al riferimento, con una successiva erosione media che Vimercate non riproduce. Nelle assegnazioni precedenti l’area convenzionale Vimercatese comprende 16 C2, 13 C4 e un C1.

Prima della svolta Vimercate aveva una DC media 1972–1987 al 40,9%, contro 49,8% a Merate e 52,3% a Olgiate. Nel 1992 PDS e Rifondazione valgono insieme 20,0% a Vimercate, 10,7% a Merate e 11,2% a Olgiate. Nel 1996 il PDS è al 20,4% a Vimercate contro 12,0% a Olgiate, mentre la Lega è al 20,0% contro il 31,9%. Queste sono differenze di composizione del voto e non spiegano da sole l’origine sociale della divergenza.

Per distinguere questa traiettoria dal recupero meratese, confrontare separatamente il livello precedente, il salto 1992–1994, la variazione 1994–2001 e la persistenza successiva. Ornago è un confronto locale per la svolta iniziale e il successivo ridimensionamento. Agrate e Arcore appartengono al C2 originale e offrono contrasti entro il Vimercatese. La posizione nei cluster dipende dalle variabili utilizzate e non costituisce un criterio indipendente per selezionare un gruppo di controllo.

Eseguire `python Ricerca/2026-12-03_cluster/verifica-vimercate.py` dalla radice del repository. L’analisi usa i dati correnti dell’atlante e conserva le assegnazioni originali come confronto.
