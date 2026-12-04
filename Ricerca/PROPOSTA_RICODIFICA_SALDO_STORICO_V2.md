# Proposta di revisione della classificazione del saldo storico sinistra–destra (v2)

**Data:** 4 dicembre 2026  
**Stato:** suggerimento metodologico, non applicato all’atlante.

## Obiettivo

Documentare una revisione delle 865 assegnazioni di lista nelle 30 consultazioni del 1946–2024. La proposta riguarda 48 passaggi da 0 a +1 (22 casi) o a −1 (26 casi). Le altre 817 assegnazioni rimangono invariate.

File di riferimento: `Basi di lavoro/Mosaico10PV/classificazione-saldo-storico.csv`, introdotto nel commit `22fef2220b3c9e2a3649ece4dcdb05d2a131baf3`.

## Criteri e limiti

- Integrare le liste di sinistra e di destra radicale riconoscibili, precedentemente trattate come non assegnate.
- Includere +Europa a sinistra in tutte le consultazioni in cui compare, comprese le europee 2019 e 2024. Nel 2024 si ricodifica l’intera lista congiunta Stati Uniti d’Europa, poiché i voti di +Europa non sono separabili da quelli degli altri partecipanti.
- Includere M5S e Pace Terra Dignità alle europee 2024 nella ricodifica proposta. Per il M5S l’ingresso nel gruppo The Left dopo le elezioni costituisce un elemento di contesto, non una prova di appartenenza a una coalizione elettorale nel 2024.
- Mantenere distinti orientamento ideologico e appartenenza coalizionale: questa proposta conserva una logica mista e non costituisce una tassonomia ideologica pura.
- Il valore 0 indica esclusione dal saldo, non necessariamente neutralità ideologica. Le liste minori dubbie restano da verificare individualmente.

## Ricodifiche puntuali

| Elezione | Lista (denominazione originale) | Prima | Proposta |
|---|---|---:|---:|
| assemblea_costituente_1946 | Partito d'Azione | 0 | +1 |
| assemblea_costituente_1946 | Partito Cristiano Sociale | 0 | +1 |
| assemblea_costituente_1946 | All.Monarc.Italiana | 0 | −1 |
| camera_1948 | Partito Cristiano Sociale | 0 | +1 |
| camera_1953 | Lista Monarchica | 0 | −1 |
| camera_1953 | P.Monarchico Naz.It. | 0 | −1 |
| camera_1953 | Unita'Popolare | 0 | +1 |
| camera_2001 | Fiamma Tricolore | 0 | −1 |
| camera_2001 | Forza Nuova | 0 | −1 |
| camera_2001 | Fronte Nazionale | 0 | −1 |
| europee_2004 | ALTERNATIVA SOCIALE | 0 | −1 |
| europee_2004 | FIAMMA TRICOLORE | 0 | −1 |
| camera_2006 | Alternativa Sociale Mussolini | 0 | −1 |
| camera_2006 | Destra Nazionale | 0 | −1 |
| camera_2006 | Fiamma Tricolore | 0 | −1 |
| camera_2008 | Forza Nuova | 0 | −1 |
| camera_2008 | La Destra - Fiamma Tricolore | 0 | −1 |
| camera_2008 | Partito Comunista dei Lavoratori | 0 | +1 |
| camera_2008 | Partito di Alternativa Comunista | 0 | +1 |
| camera_2008 | Sinistra Critica | 0 | +1 |
| europee_2009 | FIAMMA TRICOLORE | 0 | −1 |
| europee_2009 | FORZA NUOVA | 0 | −1 |
| europee_2009 | PARTITO COMUNISTA DEI LAVORATORI | 0 | +1 |
| camera_2013 | Casapound Italia | 0 | −1 |
| camera_2013 | Fiamma Tricolore | 0 | −1 |
| camera_2013 | Forza Nuova | 0 | −1 |
| camera_2013 | La Destra | 0 | −1 |
| camera_2013 | Io Amo l'Italia | 0 | −1 |
| camera_2013 | Progetto Nazionale | 0 | −1 |
| camera_2013 | Rifondazione Missina Italiana | 0 | −1 |
| camera_2013 | Partito Comunista dei Lavoratori | 0 | +1 |
| camera_2013 | Partito di Alternativa Comunista | 0 | +1 |
| camera_2018 | +Europa | 0 | +1 |
| camera_2018 | Potere al Popolo! | 0 | +1 |
| camera_2018 | Partito Comunista | 0 | +1 |
| camera_2018 | Per Una Sinistra Rivoluzionaria | 0 | +1 |
| camera_2018 | Casapound Italia | 0 | −1 |
| camera_2018 | Italia Agli Italiani | 0 | −1 |
| europee_2019 | CASAPOUND ITALIA - DESTRE UNITE | 0 | −1 |
| europee_2019 | FORZA NUOVA | 0 | −1 |
| europee_2019 | PARTITO COMUNISTA | 0 | +1 |
| europee_2019 | +EUROPA - ITALIA IN COMUNE - PDE ITALIA | 0 | +1 |
| camera_2022 | +Europa | 0 | +1 |
| camera_2022 | Unione Popolare Con de Magistris | 0 | +1 |
| camera_2022 | Partito Comunista Italiano | 0 | +1 |
| europee_2024 | MOVIMENTO 5 STELLE | 0 | +1 |
| europee_2024 | PACE TERRA DIGNITA' | 0 | +1 |
| europee_2024 | STATI UNITI D'EUROPA | 0 | +1 |

## Assegnazioni mantenute e casi da approfondire

| Lista o famiglia | Periodo | Codifica mantenuta |
|---|---|---:|
| DC | Intera storia | 0 |
| PPI | 1994 | 0 |
| Popolari dell’Ulivo e Margherita | 1996–2001 e successive liste dell’Ulivo | +1 |
| Lega | Fino al 1992 | 0 |
| Lega Nord | Dal 1994, incluso il 1996 | −1 |
| UDC | 2006 | −1 |
| UDC | 2008–2013 | 0 |
| M5S | 2013–2022 | 0 |
| Azione / Terzo Polo | 2022–2024 | 0 |

## Verifiche prima di un’eventuale applicazione

1. Verificare che ogni coppia elezione–lista esista nel CSV originale e abbia valore 0; controllare unicità e conteggi.
2. Generare un nuovo CSV v2, senza sovrascrivere l’originale.
3. Ricalcolare il saldo locale sui voti validi e gli scarti rispetto al medesimo riferimento territoriale.
4. Ricalcolare le traiettorie e i cluster della Camera, confrontando le assegnazioni, le variazioni pre/post e la stabilità geografica rispetto alla v1. Le modifiche alle sole europee non incidono direttamente sui cluster costruiti sulle politiche della Camera.
5. Testare separatamente una classificazione per famiglie ideologiche e una per coalizioni storiche, con particolare attenzione a DC, PPI e Lega tra 1992 e 2001.

**Nota:** nessuna modifica al dataset originale, al codice, ai cluster o all’atlante è autorizzata da questo documento. Le 48 righe rappresentano una proposta da convalidare, non una ricodifica già adottata.
