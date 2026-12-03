# Stato del trasferimento del 3 dicembre 2026

Sono stati trasferiti 21 file dell'archivio locale, con verifica dell'identità dei blob Git rispetto agli originali. Il README storico descrive il pacchetto locale completo, che include anche file non ancora presenti in questo commit. L'atlante pubblico non è stato modificato.

## File trasferiti (SHA-1 Git blob)
- `README.md`: `f5870044291847a58073b1c786a7989c06b45ba2`
- `analisi_traiettorie/comuni_traiettorie.csv`: `232cab7b0f182c57b1355833772bcf3b864932b5`
- `analisi_traiettorie/indicatori_elite_1990_1997.csv`: `973bf7ed6fbbbc1263e2ec302dd502e5e7b9e7b0`
- `analisi_traiettorie/centroidi_camera.csv`: `5e9bfd45db0824a1ade0909ff6d983ae3031049d`
- `analisi_traiettorie/README.md`: `f14e6435a94365bdaec1e3774570032473b6c78d`
- `mosaico1991_con_elite_1990_1997.csv`: `c708d2223f6bf88ef4eef70b973ae3df49f46177`
- `mosaico1991_raccordo_esplorativo.csv`: `a6ccff81e7f46d3729a12752d11a1c15a57bfe90`
- `mosaico_traiettorie_riepilogo.csv`: `af8a2c2587f407dcba8be83bf049740c95ce430a`
- `mosaico_amministrative_pilota.csv`: `4f5094f836e92a7f065d81b04c5ad958362ff2e2`
- `analisi_riallineamento_1991.py`: `06b393238596e3f810038bb373367958f6b85517`
- `integra_traiettorie_mosaico.py`: `9c1f0870abcbc0491f5f2247512cc17c6d838939`
- `Riallineamento storico/README.md`: `af06bce9ac6a9a343b71193ef573b9806d5e7615`
- `Riallineamento storico/mosaico1991_referendum_1974_1981.csv`: `3d4128709fa01ac5118495727b914013153f17c7`
- `Riallineamento storico/mosaico1991_esteso_traiettorie.csv`: `6dc9e9284909ae8a49e5c77d7e9748bbe187aef7`
- `Riallineamento storico/mosaico_censimenti_1991_2011.csv`: `cfb23b272ae2217907da96a53a06a119cac7d187`
- `Riallineamento storico/mosaico_con_elite_e_censimenti.csv`: `d9a59eaaf23232ae23a7df6835b9ca7a24d72090`
- `Riallineamento storico/mosaico_elite_comunali_1990_1997.csv`: `a79b3405f67c22414d7d638a479d299907b53711`
- `Riallineamento storico/mosaico_elite_riepilogo_1990_1997.csv`: `74c138eb6bfa7227d0fa1795d9a9cefdf07e6229`
- `Riallineamento storico/mosaico_censimenti_riepilogo_1991_2011.csv`: `0645c8611d0fb441a20629df41700b1b9bf48f91`
- `Riallineamento storico/censimento_1991_dizionario.csv`: `5355dca31e27257def8a957a9f76654df011da56`
- `Riallineamento storico/censimento_1991_lombardia_piemonte_comuni.csv`: `92f2a7df6f3543bebc9f48a73ab3b316565f9c5a`

## File ancora da integrare dal pacchetto locale
- Snapshot storico `atlante-mosaico10pv.html` (non sostituire con index.html senza verificare la versione).
- Script `analisi_traiettorie/01_traiettorie.py`, `02_geografia.py`, `03_elite.py`, `04_validazione.py`, `05_profili_liste.py`.
- Script `Riallineamento storico/analisi_amministratori_1990_1997.py` e `integra_censimenti_1991_2011.py`.
- Figure `analisi_traiettorie/mappa_cluster.png`, `cluster_camera.png`.
- Manifesti SHA256 del pacchetto locale.

Gli originali censuari, referendari e degli amministratori non sono compresi in questo snapshot; recuperarli dagli archivi pubblici e verificare gli hash. Nessun PDF editoriale o microdato riservato è stato caricato.

## Integrazione successiva

I sette script elencati sopra sono stati recuperati e verificati tramite hash Git blob:
- `analisi_traiettorie/01_traiettorie.py`: `f8ad819a1bad2ef33ed2e7860c4dde74273f2a27`
- `analisi_traiettorie/02_geografia.py`: `8fbb33d041e5db73175a5b592dc14ce117363d72`
- `analisi_traiettorie/03_elite.py`: `33815c75efe9dc0613d4588d66716140fc97cf1c`
- `analisi_traiettorie/04_validazione.py`: `2b2a558100eb1c5133ff002b297b76f29a0ca543`
- `analisi_traiettorie/05_profili_liste.py`: `4d91d9bf7b454235548e4dd728071739f425037a`
- `Riallineamento storico/integra_censimenti_1991_2011.py`: `e3383242de0cbd6f938b032344ce10489e625f70`
- `Riallineamento storico/analisi_amministratori_1990_1997.py`: `4eeaf6b7600871c064cac2f96dd5fe365546b93e`

Restano da trasferire le figure PNG, i manifesti SHA256 e lo snapshot HTML esatto. I file originali voluminosi non sono ancora nel repository. Non considerare il trasferimento una verifica dell'esecuzione end-to-end degli script; alcuni richiedono gli input locali e la struttura delle cartelle originali.
