# Referendum 2025 e 2026

Il Meratese ha un’affluenza 2025 del 32,95%, +1,34 punti sulle dieci province e +2,94 sulla Brianza centrale. Nel 2026 il No vale 47,46%, praticamente uguale al 47,51% delle dieci province, contro 43,82% in Brianza centrale. Il No prevale in 7 comuni su 24 del Meratese e in zero su 31 della Brianza centrale. Il Vimercatese allargato supera il 50% di No.

L’affluenza del 2025 riguarda il quesito sulla cittadinanza e usa gli elettori al denominatore. Il No del 2026 usa i voti validi. Le correlazioni di Spearman sono descrittive, con ciascuno dei 1.242 comuni abbinati contato una volta. Si usa il saldo delle europee 2024 dell’atlante. Il confronto non identifica voti individuali o cause.

Riproduzione con Python e pandas: eseguire analisi.py. I perimetri e i dati referendari provengono dall’atlante e dal CSV in Basi di lavoro.

## Come leggere i partiti attraverso i referendum

Nel 2025 +Europa promuove il Sì sulla cittadinanza, insieme a una campagna che coinvolge anche PD e AVS. Il dato usato qui è l'affluenza al quesito 5, quindi osserva la mobilitazione. Nel 2026 il No è sostenuto da PD, AVS e M5S. +Europa si esprime per il Sì e Italia Viva lascia libertà di voto. Le alleanze referendarie cambiano a seconda del quesito. [Campagna per la cittadinanza di +Europa](https://www.piueuropa.eu/cittadinanza_assemblea_comitato_promotore_referendum_lancia_campagna_governo_garantisca_voto_fuorisede_concordi_data_e_assicuri_informazione_pubblica) · [Dichiarazione di +Europa alla Camera sul referendum 2026](https://documenti.camera.it/leg19/resoconti/assemblea/html/sed0598/stenografico.pdf#page=28) · [Italia Viva, libertà di voto](https://www.italiaviva.it/giachetti_referendum_occasione_storica_ma_la_sinistra_vuole_perderla) · [SWG, voto 2026](https://www.swg.it/pa/attachment/69c256284a877/Radar_Radar%20SWG%2C%2016%20-%2022%20marzo%202026.pdf#page=2)

## Sensibilità alle liste liberal-europeiste

Si aggiunge al saldo sinistra–destra la lista intera +Europa–Italia in Comune–PDE Italia del 2019 e Stati Uniti d'Europa del 2024, lasciando identici i denominatori sui voti validi di tutte le liste. Il riferimento delle dieci province viene ricalcolato contemporaneamente. L'effetto sullo scarto è la quota locale della lista meno la quota nelle dieci province. Il saldo base è lo scenario rivisto del dossier dei grafici. [Parlamento europeo, liste del 2019](https://results.elections.europa.eu/it/risultati-nazionali/italia/2019-2024/sessione-costitutiva/) · [Parlamento europeo, liste del 2024](https://results.elections.europa.eu/it/risultati-nazionali/italia/2024-2029/)

- Nel Meratese lo scarto dalle dieci province passa da +1,77 a +1,67 punti nel 2019 e da +0,83 a +0,73 nel 2024. Il divario con la Brianza centrale passa da +9,76 a +10,11 nel 2019 e da +8,42 a +8,62 nel 2024.
- Confrontando le europee 1979–1989 con le europee 1999–2024, il recupero del Meratese sul riferimento delle dieci province passa da +10,29 a +10,26 punti. Il recupero relativo alla Brianza centrale passa da +16,99 a +17,08. Le due finestre escludono la tornata di transizione del 1994 e pesano ugualmente ciascuna elezione al loro interno.
- Le correlazioni di Spearman con il saldo 2024 usano gli stessi 1.242 comuni. Il No 2026 passa da 0,892 a 0,890 aggiungendo la lista liberal-europeista e sale a 0,911 includendo il solo M5S. L'affluenza 2025 vale rispettivamente 0,806, 0,805 e 0,812. Sono confronti comunali che misurano la somiglianza tra geografie elettorali.

[Sensibilità per territorio](sensibilita-liste-liberal-europeiste.csv) · [Correlazioni dei quattro scenari](correlazioni-scenari-2024.csv) · [Codice](sensibilita-europee.py)
