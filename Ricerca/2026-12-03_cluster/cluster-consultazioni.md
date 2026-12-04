# Cluster con Camera, europee e referendum

![Confronto fra quattro mappe di clustering](cluster-camera-europee-referendum.png)

Tutte le stime usano gli stessi 1.127 comuni e quattro cluster. Le consultazioni sono standardizzate separatamente sui comuni con serie complete. Il contributo di ciascuna famiglia alla distanza quadratica è ripartito in parti uguali fra le sue consultazioni. Il confronto include 19 politiche della Camera 1948–2022, dieci europee 1979–2024, il saldo Sì–No del referendum 2016, la sola affluenza sulla cittadinanza 2025 e il saldo No–Sì sulla giustizia 2026. Gli indicatori referendari sono colonne separate. In particolare, la partecipazione del 2025 entra come misura di mobilitazione.

Nei quattro pannelli la stima usa sempre le serie complete e le carte assegnano anche i comuni con sufficiente copertura. Per la Camera servono almeno dieci consultazioni, di cui almeno tre prima del 1994 e tre dal 1994. Per le europee almeno sei, di cui almeno due entro il 1994 e due successive. Dove si usano i referendum servono tutti e tre gli indicatori. Per le serie parziali la distanza di ciascuna famiglia si calcola sulle date osservate, conservando il peso totale di quella famiglia. Le etichette sono abbinate massimizzando la sovrapposizione con la Camera. Descrivono i gruppi della carta di partenza e aiutano a vedere i cambi di appartenenza.

| Modello | Comuni in mappa | Comuni che cambiano rispetto a sola Camera, su 1.127 | ARI con sola Camera |
| --- | ---: | ---: | ---: |
| Camera | 1.242 | 0 | 1,000 |
| Camera ed europee, 50/50 | 1.240 | 130 | 0,715 |
| Tutte, 40/40/20 | 1.239 | 211 | 0,568 |
| Tutte, un terzo ciascuna | 1.239 | 262 | 0,488 |

L’aggiunta delle europee porta nel C4 Milano e Agrate. Con i referendum al 20% vi passa anche Monza. Il Vimercatese ha 13 comuni nel C4 usando la sola Camera, 22 con le europee e ancora 22 con i referendum al 20%. Nel Meratese il gruppo più numeroso resta il C2, con 20 comuni nella prima soluzione e 16 nella terza. Merate e Olgiate restano C2 in tutte le carte. Vimercate, Ornago, Carnate e Gorgonzola restano C4. Il gruppo riassume la somiglianza complessiva e convive con i diversi livelli di tenuta già descritti nel [dettaglio delle fasi](mappe-cluster.md).

Attribuire il 20% ai tre referendum è una scelta descrittiva. Con un terzo del peso le etichette cambiano per un numero maggiore di comuni. Le tre consultazioni misurano anche mobilitazione e posizioni su quesiti specifici, perciò la variante più pesata dà una lettura più sensibile ai profili recenti.

[Assegnazioni](assegnazioni-camera-europee-referendum.csv) · [Profili medi](profili-camera-europee-referendum.csv) · [Passaggi fra gruppi](transizioni-camera-europee-referendum.csv) · [Diagnostica](diagnostica-camera-europee-referendum.csv) · [Codice](cluster-consultazioni.py)

## Come leggere il C2

Il C2 raggruppa traiettorie di recupero **rispetto al saldo delle dieci province**. L’appartenenza descrive una somiglianza complessiva delle serie. Per sapere chi è davanti a ogni elezione serve anche il saldo assoluto.

| Comune | Camera 2022, saldo assoluto | Camera 2022, scarto dalle dieci province | Europee 2024, saldo assoluto | Europee 2024, scarto dalle dieci province |
| --- | ---: | ---: | ---: | ---: |
| Merate | −12,7 pp | +8,8 pp | −16,6 pp | +4,7 pp |
| Olgiate Molgora | −16,9 pp | +4,5 pp | −14,9 pp | +6,4 pp |

Saldo assoluto uguale alla quota delle liste a sinistra meno quella delle liste a destra, secondo la codifica rivista e con tutti i voti validi di lista al denominatore. Scarto uguale al saldo locale meno il saldo aggregato delle dieci province. I segni rispondono a domande distinte. Per raccontare la traiettoria di un comune, leggere insieme il saldo locale, il riferimento e la loro evoluzione.
