# Analisi esplorativa delle traiettorie elettorali Mosaico10PV

Elaborazione separata dall'atlante. Nessuna modifica al sito o al repository.

## Fonti e riproducibilità
- `atlante-mosaico10pv.html`: dati incorporati; 1.243 comuni in geografia 2026.
- `mosaico_con_elite_e_censimenti.csv`: raccordi censuari e referendari già elaborati, da convalidare.
- `Analisi Socio-Politica Storica Meratese.zip`: confini ISTAT 2026 (Limiti01012026_g.zip all'interno).
- Tre CSV ministeriali degli amministratori (1990, 1995, 1997), già forniti in chat.
- Voti completi per lista: https://github.com/simoneghezzicolombo/evoluzione-politico-demografica-della-grande-milano/blob/main/Basi%20di%20lavoro/Mosaico10PV/voti-di-lista-1946-2024.csv ; blob SHA 77eea69ba1a303836772164c0af4e69dba39fde3. Il CSV non è incluso nel pacchetto; è stato letto dal repository in blocchi di righe. Lo script 05 riproduce distanze e metodo, non necessariamente la stessa soluzione numerica k-means a causa delle inizializzazioni diverse.

Estrarre la cartella `analisi_traiettorie` accanto agli input, oppure impostare MOSAICO_DATA alla directory con gli input. Eseguire 01, 02, 03, 04 in sequenza; 05 richiede il percorso del CSV delle liste. Dipendenze: numpy, pandas, scipy, scikit-learn, statsmodels, geopandas, matplotlib.

## Definizioni
- `pre`: media degli scarti Camera 1948–1987, `post`: 1996–2022, `change`: post meno pre. Medie sulle date osservate; non è una stima di variazione individuale. `recent`: 2013–2022.
- `cluster`: k-means sulle 19 serie complete della Camera (1.131 comuni), k=4 scelto per interpretabilità (silhouette max a k=2); assegnazione dei casi incompleti con distanza sulle date osservate e minimo 10 elezioni, almeno 3 per ciascuna epoca. Un comune non classificato. Centroidi ordinati per livello pre-1994. Camera, Costituente, europee e referendum separati.
- `break_year`: anno della prima elezione nel secondo segmento del miglior modello a due medie costanti; minimo 3 tornate a segmento, su 1.131 serie complete. `break_R2`: riduzione della somma degli scarti quadratici rispetto a un unico livello costante. Non è un test causale.
- `r1981_4_no`: NO alla proposta radicale; `r1981_5_no`: NO alla proposta del Movimento per la Vita (verifica nell'archivio originale). Non assimilare i due quesiti.
- `retain`, `center`, `right`, `civic`: percentuali calcolate sulle precedenti elaborazioni degli amministratori DC (denominatori rispettivamente DC nel 1990 e DC ritrovati nel 1997). Le colonne aggiuntive in indicatori_elite_1990_1997.csv riguardano tutti gli amministratori. `new97_panel`: amministratori 1997 non rintracciati nel 1990 né nel 1995 nell'intero perimetro raccordato. Non è il primo ingresso politico effettivo.
- `female97` e `new_female97` in quote 0–1, età in anni approssimata per anno di nascita; nessun record personale esportato.

## Limiti
Le classificazioni elettorali variano nel 1994; la distanza sulle liste complete è un controllo non direzionale. I comuni hanno uguale peso, non gli elettori. La soluzione a quattro cluster è esplorativa; l'autocorrelazione spaziale è presente e le regressioni HC3 non la correggono. Le covariate censuarie dipendono da raccordi ancora provvisori; il test su soli raccordi codice+popolazione è una sensibilità, non prova di correttezza amministrativa. Il ricambio del 1997 è successivo al 1994 e non può essere trattato come causa della svolta originaria. Le tre fotografie degli amministratori non ricostruiscono carriere complete. Le liste civiche non sono automaticamente classificate per orientamento.
