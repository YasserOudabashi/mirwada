# Prossimi passi — istruzioni per la prossima sessione di Claude Code

> Aggiornato il 2026-12-23 dopo il controllo generale (la versione del 2026-11-10 dava per mancanti il finale, i nemici
> diversi e i suoni, che ora ci sono).
> Leggilo **dopo** `CLAUDE.md` e **prima** di toccare qualunque file. Il dettaglio di ogni story fatta e' in
> `progress.txt` (le fasi 1-11 in `archive/progress-fasi-1-11.txt`), le story aperte in `prd.json`.

---

## 0. Il quadro in tre righe

Il gioco si gioca dalla Sequenza 9 al finale (fase 13 chiusa), con 42 tipi di nemico, 10 boss con figura e mosse loro e 27 suoni veri.
Si sta rifacendo tutta l'arte nel nuovo stile a griglia, a giri giudicati dall'utente sul sito (fase 8c). Mancano la
**musica**, i **disegni approvati dentro al gioco** e una **partita intera giocata a mano** dall'inizio alla fine.

---

## 1. Stato del repo (2026-12-23)

- `main` contiene tutto fino al 2026-12-23 (PR #11 unita). Le animazioni nuove (US-8C20, US-8C21, US-8C22: nemici umani, boss, animali, Aldo, Doran e Vesna) sono fatte nella PR #12, da unire quando lo dice l'utente.
- CI GitHub Actions accesa su push a `main` e sulle pull request (validator + `tools/run_tests.sh`).
- Verifica locale: `python tools/validate_data.py` e `bash tools/run_tests.sh` (1113 test, meno di un minuto: quattro parti insieme).
- **Niente controlli automatici** della PR o della CI (decisione dell'utente, 2026-10-29).
- 189 story in `prd.json`: 129 fatte, 60 aperte.

---

## 2. Cosa manca per finire il gioco, in ordine

Tutto in `prd.json` (`passes: false`), la priorita' e' il numero tra parentesi.

| # | Blocco | Story | Perche' |
|---|---|---|---|
| 1 | **Arte a griglia** (2-9), fase 8c | US-8C08, US-8C12..19 | gli approvati (edifici, effetti, icone) si vedono solo sul sito; note del 18/11 su mercato, campo di battaglia, case degli NPC e libro |
| 2 | **Nemici e boss** (70-72), fase 15 | US-1507, US-8C23..28, US-8B60a | i nemici che mancano, uno per uno e con la loro riga di storia (`data/lore/storia.json`), nemici giusti per regione, abitanti, evocazioni che si vedono |
| 3 | **Audio** (75-79), fase 16 | US-1601..1605 | manca tutta la musica (la sceglie l'utente) e 10 ambienti di regione |
| 4 | Mondo vivo (80-96), fase 12 | US-1200..1216 | punti d'interesse, villaggi, dungeon tra le regioni; prima US-1200 riscrive il PRD sul mondo generato |
| 5 | Fusioni (100-106), fase 7b | US-7B01..07 | 7 percorsi di fusione su 8 sono vuoti (stub) |
| 6 | **Rilascio** (108-111), fase 17 | US-1701..1704 | quattro partite intere fino al finale, bilanciamento, primi minuti chiari, eseguibile per Windows |
| 7 | Rifiniture d'arte (114-119) | US-8B80d, 8B26, 8B74b, 8B90, 8B92 | cannocchiale da tasca, panorami per regione, nuoto, arrampicata: non bloccano niente |
| 8 | Inglese (125-129) | US-EN01..05 | mancano 1496 voci su 1784 di `data/i18n/en.json` |
| — | Facoltativa | fase 14 | altri Pathway Non-Standard |

Il **gioco e' finito e giocabile al 100% in italiano** alla fine del blocco 6.

**Decisioni che aspettano l'utente** (domande sul sito): l'equipaggiamento si vede su Enel (d6)? la proposta delle
schivate per Pathway (d4)? il Disinnesco fa danno (d5)? In piu': quale musica fra i candidati CC0 di
`data/audio_fonti.json`.

**Controlli che spettano all'utente** (non si fanno in headless): giocare per provare i tempi d'attacco, la durata dei
tragitti, la base, il caricamento del mondo su Windows; ascoltare i 27 suoni, scelti dal nome del file.

---

## 3. Trappole gia' scoperte

- **Un test che va in errore risulta superato**: GDScript non ha eccezioni. Usa sempre
  `bash tools/run_tests.sh`, che fallisce se nell'output compare `SCRIPT ERROR` o un errore di
  formattazione. Mai `"%s" % lista` con un Array: si scrive `"%s" % [lista]`.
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
- **Esportare il mondo** costa ~1 ora e ~18 MB nel repo: usare le opzioni parziali
  (`--solo-blocchi`, `--sottosuolo`, `--solo-dati`, `--edifici`) quando bastano. `--edifici` (~5 minuti) rifa' gli
  oggetti di scena dal generatore e toglie quelli dentro le case: rilanciato da' gli stessi file byte per byte.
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
