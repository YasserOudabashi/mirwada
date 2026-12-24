# Prossimi passi — istruzioni per la prossima sessione di Claude Code

> Aggiornato il 2026-12-24 alla chiusura della sessione di boss, storia, citta' e mondo.
> Leggilo **dopo** `CLAUDE.md` e **prima** di toccare qualunque file. Il dettaglio di ogni story fatta e' in
> `progress.txt` (le fasi 1-11 in `archive/progress-fasi-1-11.txt`), le story aperte in `prd.json`.

---

## 0. Il quadro in tre righe

Il gioco si gioca dalla Sequenza 9 al finale, con una storia unica (`data/lore/storia.json`), 42 tipi di nemico che si incontrano
tutti, 10 boss con mosse loro, una citta' di 367 edifici diversi e il mondo pieno di cose da guardare. Mancano le **icone degli
oggetti**, il **libro** rifatto, la **musica** e una **partita intera giocata a mano**.

---

## 1. Stato del repo (2026-12-24)

- Tutto il lavoro dal 23.12 e' nella **PR #12** (ramo `claude/map-creation-resources-g0g7d5`), da unire solo quando lo dice l'utente.
- Verifica locale: `python tools/validate_data.py` (0 errori) e `bash tools/run_tests.sh` (1130 test, 0 falliti).
- **Niente controlli automatici** della PR o della CI (decisione dell'utente, 2026-10-29).
- 193 story in `prd.json`: 144 fatte, 49 aperte.

---

## 2. Cosa manca, in ordine

**Prima di tutto**: leggere sul sito giudizi, note e risposte (`giudizi`, `risposte`) e sistemare quello che c'e' scritto.

| # | Blocco | Story | Perche' |
|---|---|---|---|
| 1 | **Icone** | US-8C32 (a meta'), US-8C17 (fatta, aspetta l'utente) | 329 oggetti usano ancora 130 icone vecchie. `tools/art/griglia/icone.py` ha 41 forme e 57 segni; mancano SCHEDE, `disegna(id)`, il brillio delle rare, il collegamento e il controllo dei doppioni. Le forme non sono mai state guardate: prima cosa, un foglio con tutte le varianti |
| 2 | **Libro** | US-8C15, US-8C16 | note dell'utente: niente barra di scorrimento, scritte piu' grandi, diagramma scenografico, ricettario coi disegni |
| 3 | Schivate ed evocazioni | US-8C18 (aspetta la risposta d4), US-8B60a | dieci schivate, le creature evocate che combattono davvero |
| 4 | Interni e terreni a griglia | story da scrivere | pavimenti, pareti, arredi comuni, terreni, barca, varchi e tre animali piccoli sono ancora nel vecchio stile |
| 5 | **Audio** | US-1601..1605 | nessuna musica (domanda d8) |
| 6 | Mondo vivo | US-1200..1216 | alcune cose ci sono gia' (villaggi vivi, nemici, scene): prima US-1200 riscrive il PRD togliendo il fatto |
| 7 | Fusioni | US-7B01..07 | 7 percorsi su 8 vuoti |
| 8 | **Rilascio** | US-1701..1704 | partite intere, bilanciamento (ora ci sono molti piu' nemici), primi dieci minuti, eseguibile Windows |
| 9 | Rifiniture e inglese | US-8B80d, 8B26, 8B74b, 8B90, 8B92, US-EN01..05 | non bloccano niente |

**Decisioni che aspettano l'utente** (domande sul sito): d6 equipaggiamento visibile (**gia' fatto, va confermato**), d4 schivate per
Pathway, d5 Disinnesco, d7 quanti nemici, d8 musica, d9 cosa viene dopo le icone.

**Controlli che spettano all'utente**: giocare (tempi d'attacco, quantita' di nemici, durata dei tragitti, caricamento su Windows) e
ascoltare i 27 suoni.

---

## 2b. Attrezzi (nel repo dal 2026-12-24)

- Godot 4.3 in un container nuovo: si scarica come fa la CI (`.github/workflows/`), poi `export GODOT=/percorso/godot` e
  `$GODOT --headless --path . --import` una volta.
- `sha256sum -c tools/art/approvati.sha --quiet`: i disegni approvati devono restare identici. Prima di ogni commit d'arte.
- `python tools/art/anteprima.py OUT.png 2 <figura> idle,walk,attack 0,2`: una figura ingrandita senza scrivere i fogli, e i pixel sul bordo.
- `bash tests/manual/foto.sh CARTELLA [notte] [cupo] piazza_mercato 205,47 sotto:fogne_1`: foto dal gioco vero.
- `tests/manual/qa_effetti.gd` (abilita'), `qa_mosse.gd` (boss): foto delle mosse.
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
- **Quattro test contano sull'ordine** (test_sigillato, test_vertical_slice, test_synergy_engine): lanciati da soli o in
  un altro ordine falliscono, nella suite intera no. Da rendere indipendenti quando li si tocca.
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
