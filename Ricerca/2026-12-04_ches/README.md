# Primo confronto con CHES, 1999–2024

![I quattro assi del voto europeo](ches-europee-quattro-assi.png)

Il pilota usa cinque consultazioni con tornata elettorale e anno CHES coincidenti: europee 1999, 2014, 2019 e 2024, Camera 2006. La figura mostra le europee. Le altre elezioni richiedono una regola per assegnare la rilevazione di riferimento e trattare nascite, fusioni ed evoluzioni dei partiti. Il 1999 corrisponde a posizioni stimate nella rilevazione svolta nel 2000, il 2024 a una rilevazione dopo il voto europeo. Il pilota non retrodata l'indicatore al 1994.

Si calcola la media delle posizioni CHES ponderata con i voti alle liste per comune o territorio. Il denominatore comprende i voti alle liste raccordate. Si usano sinistra–destra generale, sinistra–destra economica, GAL–TAN e orientamento verso l’integrazione europea. L'indice osserva quali partiti vengono votati e come sono collocati dagli esperti. Le opinioni individuali richiedono dati individuali.

## Risultato preliminare

- Sul sinistra–destra generale, le dieci province passano da **5,43** nel 1999 a **5,14** nel 2014, **6,57** nel 2019 e **5,87** nel 2024. Limitando il calcolo ai soli raccordi diretti, il calo dal 2019 al 2024 resta visibile (**6,73 → 6,32**).
- Nel 2024 la media delle dieci province è **5,87** sull’asse generale, **5,08** su quello economico e **5,74** sui valori socioculturali. Le scale dei tre assi vanno da 0 a 10. La diversa posizione suggerisce di leggere separatamente economia e valori.
- Nel 2024 il Meratese è quasi in linea con le dieci province sull’asse generale (**5,84 contro 5,87**) e più a sinistra della Brianza centrale (**6,06**). Vimercate è distinta su più dimensioni (**5,13** sull’asse generale, **4,61** sull’economia, **4,84** sui valori e **5,12** sull’integrazione europea). Merate e Olgiate risultano anch'esse un poco più a sinistra della media delle dieci province sull’asse generale (**5,72** e **5,68**).
- La copertura aggregata dell’indice generale va dal 94,58% al 98,16% dei voti dopo avere incluso stime per liste congiunte. Con soli raccordi diretti va dal 68,45% al 91,58%. Le differenze di copertura sono rilevanti. Per esempio, omettendo l’Ulivo nel 2006 la media delle liste direttamente raccordate è 6,49, mentre il raccordo dell’Ulivo a DS e Margherita porta il risultato a 5,57.

Per le liste congiunte si usano la media semplice dei componenti principali misurati da CHES oppure la posizione del partito principale, indicata nel raccordo. I voti delle componenti interne sono indivisibili nei dati. Alcune liste restano fuori. Stati Uniti d’Europa usa +Europa come proxy nella prova, con metodo esplicito nel CSV. Le quote e i collegamenti sono riportati anche per le liste senza punteggio. Il confronto con i risultati storici va fatto tenendo conto delle differenze di copertura, delle liste congiunte e delle date di rilevazione.

Fonte: Rovny, Polk, Bakker, Hooghe, Jolly, Marks, Steenbergen e Vachudova (2025), *The 2024 Chapel Hill Expert Survey on political party positioning in Europe: Twenty-five years of party positional data*. [Articolo e DOI](https://doi.org/10.1016/j.electstud.2025.102981) · [Dati e codebook CHES-Europe](https://www.chesdata.eu/ches-europe/).

[Profili comunali](profili-ches-comuni.csv) · [Medie territoriali](profili-ches-territori.csv) · [Raccordi e quote](raccordo-liste-ches.csv) · [Codice](analisi.py). Eseguire `python Ricerca/2026-12-04_ches/analisi.py` con pandas e matplotlib. Lo script scarica e verifica il trend file ufficiale. L’opzione `--ches` accetta una copia locale.
