# Prossimi passi — istruzioni per la prossima sessione di Claude Code

> Aggiornato il 2026-12-24 (sera), alla chiusura della sessione di icone, combattimento, equipaggiamento e schivate.
> Leggilo **dopo** `CLAUDE.md` e **prima** di toccare qualunque file. Il dettaglio di ogni story fatta e' in
> `progress.txt` (le fasi 1-11 in `archive/progress-fasi-1-11.txt`), le story aperte in `prd.json`.

---

## 0. Il quadro in tre righe

Il gioco si gioca dalla Sequenza 9 al finale, con una storia unica (`data/lore/storia.json`), 42 tipi di nemico, 10 boss con mosse
loro, una citta' di 367 edifici diversi, 360 icone tutte diverse, dieci schivate. Mancano gli **interni** (quasi tutti rettangoli), il
**libro** rifatto, la **musica** e una **partita intera giocata a mano**.

---

## 1. Stato del repo (2026-12-24)

- La PR #12 e' unita in `main`. Il lavoro nuovo e' nella **PR #13** (bozza, ramo `claude/map-creation-resources-g0g7d5`): **non unirla
  finche' l'utente non lo dice**.
- Verifica locale: `python tools/validate_data.py` (0 errori) e `bash tools/run_tests.sh` (1137 test, 0 falliti, circa 55 secondi).
- **Niente controlli automatici** della PR o della CI (decisione dell'utente, 2026-10-29). Se il sistema iscrive da solo alla PR, ci si disiscrive.
- 199 story in `prd.json`: 150 fatte, 49 aperte.

---

## 2. Come si lavora adesso (richiesta dell'utente del 2026-12-24)

1. **Una cosa alla volta, piano.** Si finisce, si riguarda a schermo, ci si chiede per ogni pezzo: sta al posto giusto? ha senso che stia li'?
2. **Poi la controllano altri agenti**, in sola lettura, ognuno con un punto critico diverso: *storia e posto delle cose*, *giocatore alla prima
   partita*, *cacciatore di difetti nel codice* (con prove riprodotte), *occhio d'artista* (fogli ingranditi guardati uno per uno). A ognuno: niente
   modifiche al repo, una sua cartella, una prova per ogni difetto, e l'elenco di cio' che conferma al 100%.
3. Si corregge, si ricontrolla, e **solo quando e' confermata** si passa alla successiva. Un commit per story.
4. **Il sito (la vetrina) per ora non si guarda e non si aggiorna**, finche' l'utente non lo dice. Restano da mettere sul sito, quando lo dira':
   le novita' dopo la versione `1798133507-67bf` e i consumi delle sessioni del 24.12.

## 2a. Cosa manca, in ordine

| # | Blocco | Story | Nota |
|---|---|---|---|
| 1 | **Ogni pezzo al suo posto** | US-8C35 | si riparte dall'inizio della partita: Enel comincia **sopra il piedistallo della statua** (partenza 526,414), lo **spadone e' buttato in mezzo al pavimento** (base_casa 10,5), una **boccetta sembra su un tetto** a nord-ovest della partenza. Visti, non corretti. Poi, uno alla volta, gli altri lavori del 24.12 |
| 2 | **Interni unici** | US-8C36 | 22 interni su 31 sono rettangoli pieni e le quattro basi hanno la stessa pianta: ognuno deve essere uno spazio da girare, suo |
| 3 | **Libro** | US-8C15, poi US-8C16 | niente barra di scorrimento, scritte piu' grandi, diagramma scenografico, ricettario coi disegni. Prova pronta: `tests/manual/qa_libro.gd` (apre il libro pieno) |
| 4 | Evocazioni | US-8B60a | le creature evocate combattono davvero |
| 5 | Terreni a griglia | da scrivere | terreni, barca, varchi e tre animali piccoli sono ancora nel vecchio stile |
| 6 | Mondo vivo | US-1200..1216 | prima US-1200 riscrive il PRD togliendo il gia' fatto |
| 7 | Fusioni | US-7B01..07 | 7 percorsi su 8 vuoti |
| 8 | **Audio** | US-1602 e le altre | la musica **aspetta la skill**: il prompt e' in `docs/prompt-skill-musica.md`, l'utente la fa creare e la conferma |
| 9 | **Rilascio** | US-1701..1704 | partite intere e bilanciamento: ora le abilita' colpiscono davvero e i nemici sono piu' fitti, i numeri vanno rivisti |
| 10 | Rifiniture e inglese | US-8B80d, 8B26, 8B74b, 8B90, 8B92, US-EN01..05 | non bloccano niente |

L'ordine va dal piu' corto al piu' lungo, senza che una cosa rovini quella dopo (scelta dell'utente).

---

## 2b. Attrezzi (nel repo dal 2026-12-24)

- Godot 4.3 in un container nuovo: si scarica come fa la CI (`.github/workflows/`), poi `export GODOT=/percorso/godot` e
  `$GODOT --headless --path . --import` una volta.
- `sha256sum -c tools/art/approvati.sha --quiet`: i disegni approvati devono restare identici. Prima di ogni commit d'arte.
- `python tools/art/anteprima.py OUT.png 2 <figura> idle,walk,attack 0,2`: una figura ingrandita senza scrivere i fogli, e i pixel sul bordo.
- `bash tests/manual/foto.sh CARTELLA [notte] [cupo] piazza_mercato 205,47 sotto:fogne_1`: foto dal gioco vero.
- `tests/manual/qa_effetti.gd` (abilita'), `qa_mosse.gd` (boss): foto delle mosse. `qa_colpi.gd`: quanta vita toglie davvero ogni abilita'.
- `qa_equip.gd` (quello che Enel ha addosso), `qa_schivate.gd` (le dieci schivate), `qa_libro.gd` (libro pieno e oggetti a terra).
- `python tools/art/build_equip.py` (26 s), `build_griglia.py --oggetti` (5 s): si fermano da soli se manca qualcosa o se due icone si confondono.
- Sito: `build.py`, poi `prova_sito.js`, poi `list_files` + `tools/dashboard/cambiati.py ELENCO.json` e `publish_files` coi soli file cambiati.

---

## 3. Trappole gia' scoperte

- **Un test che va in errore risulta superato**: GDScript non ha eccezioni. Usa sempre
  `bash tools/run_tests.sh`, che fallisce se nell'output compare `SCRIPT ERROR` o un errore di
  formattazione. Mai `"%s" % lista` con un Array: si scrive `"%s" % [lista]`.
- **Il sito legge i file del gioco**: non lanciare `tools/dashboard/build.py` mentre un altro script riscrive `assets/world/`.
- **Le foto dal gioco** (`build.py --foto`) durano ~15 minuti: lanciarle in sottofondo e intanto non toccare `assets/`.
- **Una cosa di scena nuova** si mette in `data/world/scene.json` e si posa con `edifici_mondo.py`: niente dentro le arene dei boss
  (`arene`), niente dietro un tetto, e chi chiude un passaggio viene tolto e stampato.
- **Una luce nuova** ha bisogno di una fonte disegnata: `test_luce.test_ogni_luce_ha_la_sua_fonte`.
- **L'ordine dei test non conta piu'** (2026-12-24): `tests/run_tests.gd` fra un file e l'altro butta i nodi lasciati in giro e
  rimette lo stato di gioco di partenza. Si controlla con `MISCHIA=<seme> bash tools/run_tests.sh`.
- **Una chiave di testo in `it.json` che nessun dato nomina in un campo `*_i18n` viene cancellata** da
  `tools/generate_i18n_stubs.py`: i 41 testi dei nemici stavano per sparire cosi'.
- **Un test che chiama la funzione non prova il tasto**: l'attacco pesante e' rimasto un mese senza partire (K faceva anche
  la parata). Per i comandi si prova con un `InputEventKey` vero.
- **Le pose dei nemici umani e dei boss** (`tools/art/griglia/figure/_mosse.py`) sono una per fotogramma: cambiare `frames` di
  `nemico_base` in `data/animations.json` ferma il generatore finche' non si scrivono le pose mancanti.
- **Zone dei layout** = `[x, y, larghezza, altezza]`, non due angoli.
- **Il giocatore sta dentro il nodo mondo** (`Mondo`, y_sort): chi lo cerca usa il gruppo `player`;
  chi lo sposta usa `mondo.colloca()` (porta anche la telecamera).
- **Le collisioni esistono solo nei blocchi caricati** attorno al giocatore: i nemici lontani vanno
  fermati (`_aggiorna_attivita`), altrimenti attraversano i muri.
- **Livelli**: un'area dell'altro livello (superficie/sottosuolo) va spenta (`monitoring`), non solo
  nascosta, altrimenti si raccoglie un oggetto sotterraneo camminandoci sopra.
- **forge3d**: `box` usa i semi-lati, `cylinder` (raggio x, raggio y, mezza altezza).
- **Esportare il mondo** costa ~1 ora: usare le opzioni parziali (`--solo-blocchi`, `--sottosuolo`, `--solo-dati`) o
  `edifici_mondo.py` (30 secondi) e `natura_mondo.py` (13 secondi), che non toccano la mappa.
- **Il tetto di una casa sporge verso nord** di 3-4 caselle (muro + colmo): una porta va dove la soglia e le 3
  caselle sotto sono libere, altrimenti il giocatore sulla soglia sparisce sotto il tetto della casa davanti.
- `export_spec` di forge3d scrive `<categoria>_<nome>.png`: esportare in una cartella temporanea
  quando il nome coincide con fogli gia' esistenti (e' successo con gli NPC: sovrascriveva Enel).
- `tools/generate_sprites.py` (fase 8) non riscrive piu' i fogli dei personaggi: quelli li fa
  `tools/art/build_personaggi.py` a 64 px.
- Il libro prende colori, font e immagini da `data/ui/book.json` `tema`: un colore nuovo in una pagina
  deve leggersi sulla pergamena (niente bianco, niente ciano).

---

## 4. Regole dell'utente da ricordare

- "Non mi devi spiegare niente, tu fai e basta": si fa, si verifica, si riassume. Si chiede solo per le
  decisioni di design o di gioco e per cambiare cose gia' approvate (strade, luoghi, villaggi, sottosuolo).
- Mai lasciare imperfezioni: ogni asset si guarda ingrandito, ogni story di gioco si prova a schermo.
- Rispondere in italiano, con parole semplici.
