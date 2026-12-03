# Mosaico10PV | Diario di ricerca esplorativa

**Versione:** 2026-12-03 · **Stato:** working research, non per pubblicazione.  
**Perimetro:** 1.243 comuni nella geografia 2026 delle dieci province. Filone autonomo rispetto al progetto di tesi ASEP.  
**Repository:** https://github.com/simoneghezzicolombo/evoluzione-politico-demografica-della-grande-milano

## Domanda scientifica e stato del lavoro

Come si differenziano le traiettorie elettorali locali prima, durante e dopo la crisi del sistema dei partiti dei primi anni Novanta? Perché comuni con tradizioni elettorali o strutture sociali simili possono seguire percorsi divergenti? In che misura sono associati alla trasformazione della popolazione e della rappresentanza politica locale?

Merate e Olgiate Molgora sono casi da confrontare, non anomalie assunte a priori. Non modificare l'atlante prima della discussione dei risultati. Nessuna interpretazione di flussi individuali a partire dalle sole quote aggregate.

## Registro delle elaborazioni conservate

| Blocco | Contenuto | Stato |
|---|---|---|
| Elezioni | Atlante HTML congelato, serie Camera 1948–2022, Costituente 1946, Europee 1979–2024, classificazione storica | Dati e classificazioni di partenza, da sottoporre ad audit |
| Censimenti | Aggregazione 1991 Lombardia/Piemonte, raccordo esplorativo, pannello 1991–2011, dizionario | Raccordi territoriali provvisori e definizioni non sempre omogenee |
| Referendum | 1974 divorzio e due quesiti aborto 1981 | Quesito 5 Movimento per la Vita; 4 radicale. Verificare tutte le elaborazioni precedenti |
| Amministratori | Fotografie ministeriali 1990, 1995, 1997; continuità DC e tutti gli amministratori; casi pilota | Non ancora carriere annuali complete; etichette centriste/civiche non equivalgono a coalizioni |
| Traiettorie | K-means, discontinuità, somiglianze, profili sociali, analisi spaziale, modelli esplorativi | Risultati conservati; non validazione definitiva |

## Risultati da mantenere come ipotesi e riscontri esplorativi

Verifica odierna direttamente da `analisi_traiettorie/comuni_traiettorie.csv`: 1.243 righe, 78 campi; 1.131 serie complete di 19 elezioni Camera; 1.242 assegnazioni (276, 287, 365, 314). Un comune non classificato. La soluzione k=4 è esplorativa; k=2 aveva silhouette maggiore (0,363 rispetto a 0,260, valore riportato nella sessione precedente, non ricalcolato oggi).

| Cluster | N | Media 1948–1987 | Media 1996–2022 | Differenza pp |
|---|---:|---:|---:|---:|
| 1 Debolezza relativa persistente | 276 | -19,57 | -25,07 | -5,49 |
| 2 Recupero relativo | 287 | -8,28 | -3,60 | +4,68 |
| 3 Riallineamento relativo verso destra | 365 | +2,33 | -12,96 | -15,29 |
| 4 Vantaggio storico in erosione | 314 | +12,69 | +4,26 | -8,43 |

Merate: +17,26 pp, percentile 97,75; Olgiate Molgora: +16,47 pp, percentile 97,34. Entrambi cluster 2; principale discontinuità descrittiva 1994. Il 1994 è il punto di separazione più frequente (304 su 1.131); 2008 (131) e 2013 (105) sono altri momenti importanti. Non è un test causale o una prova di cambiamento strutturale indipendente dall'indice.

Risultati riportati nell'analisi precedente, conservati ma non ristimati oggi: 55,02% coppie di comuni confinanti nello stesso cluster (contro 39,52% sotto permutazione entro provincia); ARI Camera/Europee 0,638 sul periodo comparabile; profili di lista completi (345 variabili per 19 consultazioni) confermano la somiglianza tra Merate e Olgiate. R² modelli di lungo periodo 37,35%, 55,94%, 56,10% dopo aggiunta degli indicatori amministrativi. Il semplice ricambio non aggiunge quasi nulla. Non trattare misure del 1997 come antecedenti causali del 1994.

Confronti precedenti: maggiore continuità elettorale popolare nel Meratese rispetto alla Brianza centrale; differenze sociali del 1991 in particolare nel nucleo meratese; pendolarismo verso Milano non sufficiente nei modelli condizionati. Da verificare con raccordi ufficiali, dipendenza spaziale, confronti di liste e affluenza. Non confondere gli indicatori di saldo relativo con valori individuali o con un asse ideologico invariato.

## Letture acquisite e valutazione del 3 dicembre

1. Shin, M. E. & Agnew, J. (2002). The geography of party replacement in Italy, 1987–1996. Political Geography, 21, 221–242. PDF fornito. Centrale. Tipologia substitution/splitting/colonization, Moran, LISA e LISTA, confronto Toscana/Veneto. Fig. 6 e discussione pp. 237–240: sostituzione DC/Lega non uniforme. Non identificano trasferimenti individuali dai soli pattern spaziali. Applicazione al nostro caso: analisi bivariata spazio-temporale di più partiti e scale; confronto tra comuni confinanti.
2. Shin, M. E. & Agnew, J. (2007). The geographical dynamics of Italian electoral change, 1987–2001. Electoral Studies, 26, 287–302. https://doi.org/10.1016/j.electstud.2006.05.002. PDF nello ZIP ScienceDirect. Centrale. Quattro processi (incl. mobilization), analisi dei voti proporzionali aggregati sulle province del 1987, worked example di inferenza ecologica in Veneto (pp. 297–299). Estendere la nostra analisi oltre DC; integrare affluenza e nuova mobilitazione. Inferenza ecologica richiede assunzioni esplicite e sensibilità.
3. Zanini, P. La trasformazione della geografia elettorale del Nord tra anni Ottanta e primi anni Novanta, pp. 95–112. https://doi.org/10.54103/scrittidistoria.205.c350. PDF fornito; anno editoriale non verificato qui. Prioritario per contestualizzazione storica. 1992 punto di svolta ancora interno alla Prima Repubblica; segnali dal 1983 e regionali 1990, crisi municipale bresciana 1991; Monza, Legnano, Seregno, Lissone, Meda a p. 109. Distinguere crisi precedente, riforma, ricomposizione e consolidamento.
4. Agnew, J., Shin, M. & Bettoni, G. (2002). City versus Metropolis: The Northern League in the Milan Metropolitan Area. International Journal of Urban and Regional Research, 26(2), 266–283. https://doi.org/10.1111/1468-2427.00379. Testo disponibile https://art.torvergata.it/handle/2108/72716. Riferimento trovato nella bibliografia del paper 2007 e abstract verificato; testo integrale da leggere. Precedente diretto sul territorio, analizza Milano e hinterland, 1992/94/96. Non rivendicare come originale la divergenza centro-periferia.
5. Norpoth & Rusk (2007), Electoral myth and reality: Realignments in American politics. Utile come riferimento metodologico secondario sui punti di svolta identificati empiricamente. Contesto statunitense, non trasferibile automaticamente. Valutazione dall'abstract.
6. Dalton (2007), Partisan mobilization, cognitive mobilization and the changing American electorate. Secondario, dealignment e mobilitazione cognitiva su survey USA. Non misurabili direttamente dalle quote comunali. Valutazione dall'abstract.
7. Kostadinova (2007), Ethnic and women's representation under mixed election systems. Secondario, eventuale sviluppo su genere e reclutamento. Contesto post-comunista, non direttamente applicabile ai comuni italiani. Valutazione dall'abstract.
8. Garry (2007), Making 'party identification' more versatile. Marginale, misure individuali nel contesto multipartitico nordirlandese. Colomer (2007) e Lago & Martínez (2007): contesto generale sulle regole elettorali. Altri lavori nello ZIP, soprattutto report elettorali esteri o temi istituzionali specifici, non prioritari. Triage su prima pagina/abstract, non revisione sistematica.

Bibliografia da seguire (segnalata nei testi, non revisionata): Trigilia 1981 e 1986 sulle subculture; Diamanti 1993 sulla Lega e 2003/2009 sulle mappe politiche; Cartocci 1994 Fra Lega e Chiesa; Agnew 2002 Place and Politics in Modern Italy; Di Virgilio 1993 sulle amministrative del 1992; Galli e Comero 1992, Partiti storici e nuove formazioni (Milano); Anselin 1995, Local indicators of spatial association – LISA. Verificare dettagli bibliografici prima della citazione formale.

## Strategia analitica successiva (in ordine)

1. Audit dei raccordi storico-amministrativi; verificare somme, denominatori, affluenza, copertura e geografie. Separare voto proporzionale, uninominale, Camera, Europee, regionali e referendum. Correggere eventuali etichette errate nei risultati 1981 prima di riutilizzare i modelli.
2. Definire unità, periodi e comparabilità: 1983/87–1992 (erosione), 1993/94–1996 (ricomposizione), 1996–2001 (consolidamento) e periodo successivo (persistenza). Non imporre discontinuità a priori; testare classificazioni alternative, livelli/forme, ponderazioni e stabilità del clustering. Comparare intera distribuzione delle liste.
3. Replicare il disegno spaziale Shin–Agnew: Moran globale, LISA, associazione spaziale bivariata tra partiti pre/post, pesi contiguità/distanza, significatività con permutazioni e correzione per test multipli. Diagnosticare autocorrelazione dei residui e adottare specifiche spaziali adeguate. Distinguere associazione geografica e flussi individuali.
4. Confronti mirati: Merate/Olgiate e comuni simili per profilo politico, e comuni comparabili per condizioni di partenza ma divergenti nell'esito. Evitare selezione soltanto sul risultato. Confrontare traiettorie non solo capoluogo/periferia ma anche sistemi urbani e produttivi.
5. Pannello annuale amministratori 1986–2005 almeno. Tutte le famiglie politiche; transizioni, ritorni, nuovi osservati, cambi di comune e ruolo, profili sociali e genere, date dei rinnovi, riforma del 1993. Primo ingresso osservato non necessariamente primo ingresso effettivo. Classificare le liste civiche con evidenza documentaria e categoria ignota. Separare ruolo della rappresentanza locale da trasformazione demografica.
6. Integrare mobilità residenziale, saldi anagrafici e trasformazione sociale antecedente al riallineamento. Un dato del 2021 non può spiegare la svolta del 1994. Distinguere crescita naturale e migrazione. Rafforzare la comparazione con fonti regionali e amministrative 1990–1993.

## Conservazione e riproducibilità

Il pacchetto contiene i due archivi precedenti estratti nelle rispettive cartelle, il diario, uno snapshot dell'atlante di input, script e tabelle aggiuntivi, un manifesto SHA256. Non modifica l'atlante online. Non contiene PDF degli editori, dati nominativi degli amministratori o microdati METROmosaic. Gli originali pubblici e i PDF forniti restano in possesso dell'utente; il manifesto elenca gli input necessari con hash. Per gli script dell'analisi traiettorie copiare gli input nelle posizioni indicate dal relativo README o configurare MOSAICO_DATA; non è un bundle autosufficiente per la rigenerazione integrale. I voti per lista sono nel repository (blob 77eea69ba1a303836772164c0af4e69dba39fde3). La conservazione non equivale a verifica integrale dei risultati.

Destinazione proposta per Codex: una cartella di ricerca versionata (es. `Ricerca/2026-12-03_traiettorie/`) separata dal codice di build dell'atlante; salvare il diario, gli script, dati aggregati, figure e README. Non pubblicare documenti editoriali o riservati; non aggiornare index.html, src o pagine del sito prima di approvazione. I dati pubblici originali possono essere referenziati e archiviati secondo le relative condizioni di riuso.
