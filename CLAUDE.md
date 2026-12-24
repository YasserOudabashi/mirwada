# Mirwada — CLAUDE.md di progetto

Action-RPG 2D esplorativo con sistema di progressione a Pathway/Sequenze.
**10 Pathway attivi (4 gruppi completi), 100 Sequenze.**
Leggi questo file a inizio di ogni sessione, poi `progress.txt` (le fasi 1-11 sono in `archive/progress-fasi-1-11.txt`) e `prd.json`.

> **Versione 2.** Rispetto alla v1 cambiano le regole sull'arte: tutti gli asset grafici li
> genera Claude (o Claude Code) con la skill `sprite-forge`, senza artista e senza disegno a mano.
> Le regole sui dati, il metodo di lavoro e i sistemi di gioco restano quelli di prima.
> Le decisioni cambiate sono elencate in "Cosa è cambiato rispetto alla v1" in fondo.

---

## Le tre regole che non si negoziano

### 1. I dati non sono codice

Il codice implementa **primitive**. I dati compongono **abilità**.

- Il registro delle primitive in `data/schema/primitives.json` è **chiuso**:
  28 attive + 3 differite. Usare una primitiva differita fa fallire il
  validator. Se un'abilità sembra richiederne una nuova, quasi sempre significa
  che una primitiva esistente è sottoparametrizzata: parametrizza quella.
  Aggiungere una primitiva richiede una discussione esplicita con l'utente.
- Il vocabolario degli eventi in `data/schema/tracked_events.json` è **chiuso**:
  12 voci. Un evento nuovo è **codice**: va discusso.
- Il vocabolario dei tag in `data/tags.json` è **chiuso**.
- Nessun nome di Pathway o Sequenza hardcoded in script, UI o **nomi di file**.
  Solo id e chiavi i18n. Il flag `SERIAL_NUMBERS_FILED_OFF` deve poter rinominare
  tutto sostituendo file di dati, mai toccando codice.

**Se ti trovi a scrivere una `if` per un caso specifico di un Pathway, fermati.**
Quasi certamente è un dato mancante, non un caso speciale.

### 2. Ponytail

Diff minimo che funziona. Riusa i pattern già presenti. Nessuna astrazione non
richiesta. Se una story si chiude aggiungendo una riga a un JSON invece che una
classe, si aggiunge la riga al JSON.

### 3. Una story, una iterazione

Ogni story deve chiudersi in una context window. Se ne tocchi più di ~4 file o
superi ~200 righe di diff, la story era troppo grande: segnalalo e proponi di
spezzarla. **Eccezione per l'arte:** i PNG e i JSON generati da `sprite-forge`
non contano nel conteggio dei file né delle righe, ma il comando che li produce
va scritto nella story.

---

## Come lavora Claude con l'utente (Asso)

- **Niente spiegazioni prima del codice** (decisione dell'utente, 2026-10-23: "non mi devi spiegare niente, tu fai
  e basta"). Si fa, si verifica, e alla fine si riassume cosa è stato fatto. Si chiede solo per le decisioni che
  spettano all'utente (cambiare cose già approvate, scelte di design o di gioco).
- **Niente controlli automatici** (decisione dell'utente, 2026-10-29): non si programmano controlli periodici della
  PR o della CI e non ci si iscrive agli eventi della PR; si controlla solo quando lo chiede l'utente.
- Quando l'utente chiede del codice, lo spieghi bene, con parole semplici e un esempio.
- Quando c'è un errore, dici **come correggerlo**, non solo che c'è.
- Rispondi in italiano.

---

## Arte e asset: tutto generato da Claude

### Chi fa cosa
- **Tutti gli sprite, i tile, gli effetti, i panorami e le mappe li genera Claude** con la skill
  `sprite-forge` (i comandi `scripts/forge.py` e `scripts/selftest.py` stanno nella skill; nel repo c'e' la sua copia
  `tools/art/forge3d/` e il motore a griglia `tools/art/griglia/`). Nessuno disegna a mano.
- I file generati sostituiscono i placeholder **uno a uno**. La specifica in
  `data/animations.json` non cambia quando arriva l'arte vera.
- Un asset non è finito finché Claude non l'ha **guardato**: dopo ogni generazione apri
  l'immagine ingrandita (`forge.py contact FILE --scale 4`) e correggi ciò che non si legge.
  Mai consegnare un asset visto solo come numeri.

### Come si genera (flusso di ogni story d'arte)
1. **Brief** in 4 righe: cosa, vista, dimensione, palette, animazioni richieste.
2. Niente attesa del via (decisione dell'utente, 2026-10-23): si genera, si guarda e si riassume alla fine.
   Si chiede solo per le scelte di design che spettano all'utente.
3. **Genera** con `forge.py` oppure con un piccolo script che importa `forge3d`.
   Lo script va in `tools/art/` e si può rilanciare: stessi parametri e stesso `seed` = stessi PNG.
4. **Guarda** il risultato ingrandito, su sfondo chiaro e scuro. Controlla silhouette,
   viso, arma, direzioni, e che il primo e l'ultimo frame di un ciclo combacino.
5. **Esporta** in `assets/` con il naming sotto.
6. `python tools/validate_data.py` esce 0, i test headless passano.
7. Annota in `progress.txt` il comando usato, il seed e cosa non ti convince ancora.

### Formato dei file
- Sheet per animazione: `assets/<cartella>/{categoria}_{nome}.png`, frame in **colonne**,
  direzioni in **righe** nell'ordine `down, up, left, right`. Le animazioni non direzionali
  hanno una sola riga. È lo stesso formato dei placeholder, quindi `animation_machine.gd` non cambia.
- Il numero di frame, gli fps, e le fasi (`anticipo`, `attivi`, `recupero`, `iframe_*`,
  `finestra_perfetta`) restano **solo** in `data/animations.json`. Se cambi i frame di un
  attacco, cambi il JSON e rigeneri lo sheet: il generatore legge il JSON.
- Nomi dei file e id: solo id dei dati (`personaggio`, `nemico_base`, `pet`, `fire`, ...).
  Mai nomi di Pathway o Sequenza nei nomi dei file.
- Tutte le animazioni di una stessa categoria hanno **la stessa dimensione di frame**.
  Mai mescolare 32 e 64 nella stessa categoria.

### Risoluzione
- **Deciso: 64×64 per frame** (US-8B01, 2026-10-14). `dimensione_frame` in `data/animations.json`
  è `[64, 64]`. Le **unità di gioco restano 32 per tile** (mondo visibile 640×360 unità): lo sprite
  si mette a mezza grandezza (`animation_machine.gd`) e a schermo mostra tutti i suoi 64 pixel.
- Godot disegna a **1280×720 pixel veri** (`canvas_items`, scala 2): 1 unità = 2 pixel.
  Su Full HD resta 1280×720 nitido con il bordo nero; su 1440p e 4K riempie (×2, ×3).
- Tutti i fogli dei personaggi sono a 64 (Blocco C, `tools/art/build_personaggi.py`, 2026-10-16): figura
  alta 35–46 px, piedi a 54 px, nessun pixel sul bordo della cella.
- Scalatura sempre a **multipli interi**. Mai filtri sfumati.

### Colore e stile
- Palette master del progetto: **Endesga 32** (stessa di `forge3d/materials.py`). Non inventare
  colori fuori palette senza motivo. I colori extra (come i grigi-verde di terreni e panorami)
  vanno nelle rampe di `terrain.py`/`vfx.py`, non sparsi nei file.
- Ogni materiale è una **rampa di 3–5 tonalità**, con hue shift di circa 15–20° per step:
  luci verso il caldo, ombre verso il freddo. Niente nero puro tranne il contorno `#181425`.
- **Una sola luce**, in alto a sinistra e un po' davanti, uguale in tutti gli sprite e frame.
- Contorno scuro di 1 px, mai 2. Niente anti-aliasing sul bordo esterno: i pixel sono solo
  trasparenti (alpha 0) o pieni (alpha 255). L'ombra a terra è l'unica eccezione e va
  composta nel gioco, non cotta nello sprite, se serve cambiare terreno.
- Gli sfondi sono meno saturi e meno contrastati dei personaggi.
- Il giocatore deve leggere a colpo d'occhio: **silhouette** riconoscibile in nero pieno,
  arti separati dal corpo nelle pose chiave, faccia visibile.

### Animazione (valori di partenza, da regolare a occhio)
Fonti: guide di pratica, non misure ufficiali. In caso di dubbio decide la prova a schermo.
I valori veri sono in `data/animations.json` (`durate_ms`, una durata per frame); questa
tabella li ricopia. Dash e parata restano a `fps`: sono finestre di gameplay.

| Animazione | Frame | Durata per frame | Regola |
|---|---|---|---|
| idle | 4 | 400/300/400/300 ms | respiro, mai fermo del tutto |
| walk | 6 | 120/150/120/120/150/120 ms | contact (frame 1 e 4) tenuti più dei passing, bob di 1 px |
| attack leggero | 5 | 60/120/40/150/80 ms | anticipo 2 frame, colpo 1, recupero 2 |
| attack pesante | 8 | 70/70/70/180/50/160/100/150 ms | anticipo di 4 frame **leggibile**: è il tell del combattimento |
| dash | 4 | ~50 ms (20 fps) | iframe 0–2 |
| morte | 6–8 | ~100 ms | l'ultimo frame resta a terra |
| interact / pickup / drink | 4 / 5 / 6 | il frame del gesto tenuto 220–360 ms | la mano libera, lo spadone resta in spalla |
| ritual | 6, in ciclo | 160–200 ms | dura quanto il rituale (RitualSystem) |
| fly / sail | 6, in ciclo | 140–180 ms | al posto di idle/walk in volo e in barca (in barca 4 unita' dentro lo scafo) |

- I **frame d'impatto** si tengono di più, il passaggio veloce è nel mezzo (ease in/out).
- Il **tell del nemico** (`nemico_base.anticipo`) deve essere visibile anche in un frame
  fermo: pose estreme, mai sottili.
- Il ciclo si chiude: il frame dopo l'ultimo è il primo.
- Oltre ~15 fps effettivi la pixel art perde carattere.

### Effetti (VFX)
- Generati con `forge3d/vfx.py` (`slash`, `impact`, `projectile`, `explosion`, `aura`,
  `lightning`, `circle`, `smoke`). La **forma** è una, il **colore** cambia con la palette.
- Le palette VFX hanno id neutri (`fire`, `ice`, `arcane`, `shadow`, `holy`, `poison`, `steel`,
  `blood`, `lightning`, `nature`). Il legame Pathway → palette sta in `data/vfx.json`,
  mai nel codice.
- Un effetto d'attacco ha l'impatto in 1 frame bianco più 3–4 frame di dissolvenza.
- Rispetta `riduci_flash`: gli effetti con flash bianco devono avere una variante attenuata.
- Nel gioco (US-8B40) i fogli di `tools/art/build_vfx.py` sono a 4 toni di grigio come i glifi delle primitive e li
  colora `shaders/rampa_pathway.gdshader` con la palette del Pathway; il lampo del primo frame e' il parametro `lampo`
  dello shader (spento con `riduci_flash`). Fatti: fendente (anche sull'attacco base), proiettile in volo e il suo
  scoppio, scia dello scatto, e tutte le altre primitive implementate (US-8B41..43, tre gruppi di 8), centrate su chi
  lancia; `gira` nei dati per gli effetti che seguono lo sguardo; `su` (US-8B44b) li mette sul nemico su cui la
  primitiva e' caduta (maleficio, possessione, anima recisa, debuff, logorio, paura), `fps` rallenta quelli che devono
  vedersi di piu' (furto, fioritura). Una primitiva nuova senza foglio usa il segnaposto
  finche' non ha il suo (un test controlla che le implementate lo abbiano).
- Feedback del colpo (US-8B40b): `vfx.json feedback_colpo`, con le chiavi di `audio.json combat_feedback` (scintilla
  sulla hurtbox colpita, parata perfetta e rottura della postura, polvere dello scatto ai piedi). Colori suoi nei dati,
  non del Pathway. Li chiama `Vfx.evento_combat(nome, dove)`; i momenti del nero di scena vanno nello strato
  `Accenti` sopra il nero (segue la camera), come vuole il principio 2 di `design-vfx.md`.

### Icone degli oggetti
- **Ogni oggetto ha il suo disegno**, 32x32, file col suo id: `assets/icone/oggetti/propri/<id>.png` e la serie cupa in `propri/cupo/`
  (`python tools/art/build_griglia.py --oggetti`, 5 secondi). Trenta disegni a mano libera in `griglia/oggetti.py`; gli altri dalla
  **scheda** in `griglia/icone_schede.py`: `<forma> <tinta> [tinta2] [vN] [segno[:colore]]`. Forme comuni e segni in `griglia/icone.py`,
  disegni che servono una volta sola in `griglia/icone_uniche.py`. Rari e leggendari brillano da soli (rarita' dai dati).
- Un oggetto nuovo vuole la sua riga di scheda: il generatore si ferma se manca o se due icone si confondono, il validator se manca il file.
- Nel gioco `GameData.icona_oggetto(id, tema)`: a terra a mezza grandezza con l'ombra (`vfx.json ombra_terra.raggi.oggetto`) e la serie
  del mondo; nel libro (zaino, Indosso, negozio) a 16 unita' (1:1) e sempre la luminosa.
- Icone degli status (`build_stati.py`): pixel art da griglie 10x10 in un tondo 16x16, bordo rosso se `negativo`,
  verde se e' un vantaggio. Nel gioco `GameData.icona_stato(id)` e `scripts/status_icons.gd`: fila sopra la testa
  di giocatore e nemici (segnale `StatsComponent.status_cambiati`), lampeggia negli ultimi 2 secondi.
- HUD di gioco (US-8B75d, `build_hud.py`, `data/ui/hud.json`): barre a pixel con emblema e scia del danno, numeri solo
  quando cambiano, hotbar in basso al centro **a soli simboli** (mai nomi di abilita' o status a schermo: stanno nel libro).
- Glifi delle primitive (`build_primitive.py`): forme 2D disegnate a 4x e ridotte a maggioranza, a 4 toni di grigio
  (contorno, scuro, primario, accento). Il colore lo mette `shaders/rampa_pathway.gdshader` dalla palette del
  Pathway in `data/vfx.json`, come i VFX. Nella hotbar l'abilita' mostra il glifo della sua prima primitiva.

### Ritratti
- `build_ritratti.py` (US-8B35): un mezzobusto 64x80 per aspetto, dallo **stesso modello 3D dello sprite** con il
  dettaglio dei ritratti (`detail=3`: sopracciglia, bocca, occhiali). Stessa luce, tre quarti, il centro della testa
  sempre nello stesso punto, fondo grigio a retino che schiarisce verso la luce, cornice di 1 px.
- Volto ed espressione sono **dati** dell'aspetto in `build_npc.ASPETTI` (`beard`, `glasses`, `brows` in gradi,
  `mouth` -1/0/+1); la barba sta anche sullo sprite, il resto solo nel ritratto. File per id dell'aspetto
  (`assets/ritratti/<aspetto>.png`, `personaggio.png` per il giocatore), mai per nome.
- Nel gioco `GameData.ritratto(npc_id)`: nella pagina del dialogo e del negozio, a sinistra del nome.

### Forme
- Una forma della primitiva transform con `aspetto` in `data/forms.json` ha i suoi fogli del personaggio
  (`build_griglia.py --only gigante` e `arma_luce`, `personaggio_<aspetto>_<anim>.png`): stessi tempi, celle anche piu' grandi (il gigante a 128).
  L'AnimationMachine legge la cella dal foglio e tiene la scala dei dati: la grana dei pixel non cambia.
- Nel gioco la forma e' legata al suo modificatore (`StatsComponent.imposta_forma`, segnale `forma_cambiata`): il
  player cambia fogli quando comincia e torna Enel quando il modificatore se ne va, in qualunque modo.

### Boss
- US-1505: un boss e' un dato (`balance.json boss.<id>`): `vita_x`, `fasi` a soglie di vita (`da`; la `cfg` con chiavi di
  `nemico_base` piu' `comportamento`, i `gregari` di un tipo), `arena` (raggio, colore). Nel layout un nemico con
  `"boss": <id>`; `scripts/boss.gd` (`Boss.monta` dal mondo e dagli interni) chiude l'arena all'ingaggio, la riapre
  alla morte di uno dei due o se si finisce lontano, e mostra la barra in alto (`hud.gd mostra_boss`). Battuto non
  torna (`WorldState` "boss:<id>"). Nel mondo il boss va nella radura piu' vicina, mai sotto una chioma.
- US-1508..1517 (dal 2026-12-23): **ogni boss ha figura e mosse sue** (10 boss). La figura e' la categoria `boss_<id>` di
  `data/animations.json` (`_cella.piedi`; un'animazione per mossa con l'evento `colpo`), fogli da `build_griglia.py --only`;
  le mosse sono `balance.json boss.<id>.mosse` col vocabolario chiuso di `data/schema/boss_moves.json` (zone a terra, salto,
  carica, tira, status, cura), eseguite da `scripts/boss_mosse.gd` e `boss_zona.gd`; gli effetti sono fogli `mossa_<nome>`
  (`griglia/effetti_boss.py`, `build_griglia.py --mosse`). Una fase puo' cambiare i fogli (`anim`), aprirsi con una mossa
  (`mossa`), lasciare un disegno (`lascia`). Nessuna mossa e' in comune fra due boss (test) e nessun boss ha codice suo.
- I boss segreti e i mini-boss stanno in `data/world/boss_sparsi.json` (un luogo della mappa); `quando` in balance.json dice
  a che ora e con che luna compaiono. Prova a schermo: `tests/manual/qa_mosse.gd -- <cartella> <boss>` (tre foto per mossa).

### Storia
- La storia unica sta in `data/lore/storia.json` (testi in `it.json`, regole in `006_PRD/storia.md`): dieci Sedie, dieci Ancore
  (i boss), nemici, abitanti e case. Un personaggio, un nemico o una casa nuovi vengono da li', o ci si aggiungono.
- I testi per il giocatore hanno gli accenti veri: dopo averne scritti si lancia `python tools/accenti.py`.

### Cannocchiale
- US-8B24a: cannocchiali fissi in `data/world/cannocchiali.json` (luogo, bersaglio); `scripts/cannocchiale.gd` fa volare
  una telecamera sua al bersaglio e il mondo si costruisce attorno a quella (mondo._process). Il primo e' sul molo del
  faro e guarda la Frontiera. US-8B24b: la lente (`shaders/lente_cannocchiale.gdshader`, a quadretti e a retino) con la
  nebbia che si dirada; tempi e colori in `cannocchiali.json vista`; l'HUD (gruppo `hud`) si nasconde.

### Fauna d'atmosfera
- Animali che non combattono (US-8B23): categoria `fauna` di `data/animations.json` (idle, fuga), una specie = un
  aspetto, fogli da `tools/art/build_fauna.py` (cervo, lepre, uccello, farfalla, lucciola). Nei modelli rx positivo
  alza in avanti (muso, petto, collo).
- Nel gioco (US-8B23b): `data/world/fauna.json` dice dove (regioni, momenti, probabilita' per blocco) e come scappano
  (vola, corre, resta); `scripts/world/fauna.gd` li posa nei blocchi costruiti (seme = blocco), mai sotto una chioma,
  a riposo di profilo. Le lucciole (additive) stanno su uno strato loro sopra il buio della notte.

### Giorno e notte
- US-8B25: `data/world/luce.json` (un filtro per momento del giorno e modalita', uno per il sottosuolo) e
  `scripts/world/luce.gd` (CanvasModulate figlio del mondo, passa piano da un colore all'altro). Negli interni il
  mondo e' nascosto e la luce con lui; HUD, libro e lucciole non si scuriscono.

### Base del giocatore
- US-8B20a/b: quattro basi, interni `data/world/interni/base_{casa,capanna,rifugio,nave}.json` con le `stanze`
  ({tipo: {rect, livelli}}: livello 0 = cantiere, poi gli arredi di ogni livello di `data/base/rooms.json`). Porte sul
  mondo dai layout (`edifici` con `villaggio` = un villaggio **o un luogo** di `mondo.json`: casa al porto, capanna
  nella Valle, rifugio nelle Marche). La base vera e' una sola, la **sede** (`BaseSystem.sede()`, all'inizio
  `rooms.json sede_iniziale`, nel salvataggio): le stanze della sede hanno gli arredi del loro livello, le altre basi
  sono cantieri; dall'ingresso di un'altra base "interagisci" ci sposta la sede. In una stanza della sede
  "interagisci" apre il libro sulla pagina Base (`page_inventario.prossima_sezione`).
- US-8B20c: fuori dalla sede `scripts/world/base_fuori.gd` disegna l'orto (un appezzamento per appezzamento del
  giardino, stato di crescita `orto_<vuoto|germoglio|pianta|maturo>`, il cantiere senza giardino) nel posto
  `esterno` dell'interno della base (caselle dalla porta, mai sotto un tetto o una chioma: `mondo.coperto()`).
- US-8B20e: palizzata, totem di veglia e deposito si costruiscono dalla pagina Base (`data/structures` `costo`, una
  per tipo, `BaseSystem.costruisci_struttura`) e `base_fuori.gd` li disegna nel loro posto di `esterno` (chiave = id
  della struttura, disegno = l'arredo dello stesso id); la posizione in `StructureRegistry` segue la sede.
- US-8B20d: la nave (`forge3d.creatures.nave`, `esporta_mondo.py --barca`) e' ormeggiata e ferma vicino al luogo di
  `mezzi.json nave` (`mondo.crea_nave`): la passerella, su terra collegata a piedi alla banchina, e' la porta verso
  `base_nave`. I posti di fuori della base devono essere raggiungibili a piedi dalla porta.

### Mondo, mappe e biomi
- **La generazione procedurale del mondo è consentita come strumento di produzione**:
  `forge3d/world.py` produce biomi, fiumi, laghi, villaggi, strade, oggetti e spawn dal `seed`.
- Il risultato **si salva come dati** (`assets/world/`, vedi sotto) e si committa. Il gioco
  carica i dati, non rigenera il mondo a runtime. Il seed e i parametri vanno in `progress.txt`.
- Le regioni di Mirwada (`data/world/regions.json`) hanno la precedenza: una regione si genera con un
  preset di bioma e **poi si ritocca nei dati**. Mai ritoccare il PNG a mano.
- Terreni: tecnica "dual grid" a livelli, 16 tile per terreno. L'ordine di priorità dei terreni
  è in `forge3d/terrain.py` (`ORDER`). Un terreno nuovo è una riga lì, non una classe.
- Nel gioco il mondo si carica con `scripts/world/mondo.gd` (US-8B12): tessere gia' composte in
  Python e deduplicate (`<tema>/tessere_<k>.png` + `indici.png`), costruite solo nei blocchi attorno al
  giocatore. Le PNG si leggono dal disco, senza import dell'editor. File in `assets/world/`:
  `mondo.json` (misure, partenza, luoghi, riquadri delle regioni, oggetti, sottosuolo, edifici, villaggi), `blocchi.png`
  (0 libera, 128 dislivello: a piedi no, in volo si', 255 acqua o vuoto), `regioni.png`, `<tema>/oggetti/`,
  `sotto/` e `<tema>/sotto/` (il sottosuolo, secondo livello sulla stessa griglia, 47 ingressi).
- La regione e la zona vengono dalla posizione; `regions.json` dice come ci si arriva (`accesso`:
  a_piedi, volo, sottosuolo, barca) e abbina i luoghi della mappa ai location_tags (`luoghi_mondo`).
- Barca (`data/world/mezzi.json`, US-8B91): ormeggiata al porto; in barca l'acqua si attraversa e la terra no, si
  sbarca su una costa libera di una regione che lo ammette (le Marche no).
- Volo (US-8B93): con la piuma dei venti nello zaino (mezzi.json volo.chiave, non vendibile, nell'osservatorio
  dell'Archivio) il tasto V decolla e atterra; in volo non ferma niente, si atterra su terra libera.
- Soglie (US-8B95, mezzi.json con "arrivo"): la soglia del faro porta alla Frontiera, aperta con la chiave del faro
  (sull'isola delle Rovine). Alla Frontiera si arriva anche in barca e volando.
- Il contenuto dei layout delle fasi 8-11 (nemici, boss, oggetti) si riporta sul mondo generato con
  `mondo.gd popola()`: al luogo della zona o nella stessa posizione relativa della regione, mai a mano.
- Spawn, insediamenti e NPC usciti dal generatore sono **suggerimenti**: i personaggi veri
  restano nei dati (`data/npc/`, `data/factions.json`) e non vengono scritti dal generatore.
- Forzieri (US-8B22a): tabelle di bottino in `data/world/bottino.json`, il forziere (`scripts/forziere.gd`) sta nei
  dati del luogo (`forzieri` [{id, x, y, tabella}] di un interno; nel sottosuolo del mondo `bottino.json
  forzieri_mondo` [{id, vicino, tabella}], posati nel primo vicolo cieco vicino al punto), si apre una volta sola (`WorldState`, nel
  salvataggio) e il bottino va nello zaino. Le casette con `oggetti_casuali` (una tabella) hanno a terra oggetti a caso,
  sempre gli stessi per la stessa casa; uno preso non ricompare (`WorldState.presi`). Disegni: arredi `forziere`/`forziere_aperto`; la `cassa` non ha serratura
  (si aprono solo i forzieri).
- Panorami (`forge3d/panorama.py`): strati separati per il parallasse (`sky`, `clouds`,
  `far`, `mid`, `near`, `fg`), con le quattro fasce del `TimeSystem` (alba, giorno,
  tramonto, notte). `strati()` (US-8B74) fa strati che si ripetono in orizzontale: citta' di mare col faro, montagne,
  mare davanti; `build_panorami.py` li esporta alla grana del libro (640x360, 1 texel = 1 unita').

### Impostazioni Godot per la pixel art
- Default Texture Filter = **Nearest**.
- Rendering → 2D → **Snap 2D Transforms to Pixel** attivo.
- Stretch mode **canvas_items**, base 1280×720, `stretch/scale = 2`, scala intera
  (mai `viewport`: disegnerebbe a 640×360 e i 64 px perderebbero metà dei dettagli).
- Se uno sprite è sfocato: reimporta e controlla il filtro prima di toccare il PNG.

### Limiti noti del generatore (da migliorare, non da aggirare a mano)
- A 32 px il viso è ridotto al minimo; a 48–64 px si legge bene. Bocca, sopracciglia e occhiali solo nei ritratti.
- Nella preparazione degli attacchi l'arma può restare dietro la testa.
- Il ponte è un rettangolo di legno.
- La barca vista di prua o di poppa (US-8B91) è corta: l'inclinazione della vista la schiaccia, e Enel seduto la copre quasi tutta.
- I panorami hanno una sola veduta (la citta' di mare): niente panorami per regione.
- Mancano: animazioni di arrampicata e nuoto (volo e barca ci sono, US-8B81), mostri volanti grandi (c'è solo `bird()` per i volatili
  piccoli), castelli e ponti dettagliati. Vanno aggiunti a `forge3d`, con una story dedicata.
- Le case (`creatures.edificio`, US-8B18a) coprono a schermo il loro sedime e sporgono verso nord di 3-4
  caselle (muro + colmo): dove il generatore ha stradine di 1 casella si vedono i tetti, non le facciate.
- Una correzione al generatore (ad esempio il viso) è una story a sé e **rigenera tutto**
  con lo stesso seed, poi si confronta il prima e il dopo.

### Checklist automatica di ogni asset
- [ ] Tutti i colori sono in palette (nessun colore fuori dalle rampe)
- [ ] Alpha solo 0 o 255, tranne l'ombra a terra
- [ ] Nessun pixel isolato e nessun contorno doppio
- [ ] Silhouette leggibile e luce coerente in tutti i frame
- [ ] Tutti i frame hanno la stessa dimensione e lo stesso pivot (**piedi al centro in basso**)
- [ ] Numero di frame uguale a quello di `data/animations.json`
- [ ] Il ciclo si chiude (ultimo → primo)
- [ ] Anteprima ingrandita su sfondo chiaro e scuro guardata
- [ ] `python scripts/selftest.py` (di sprite-forge) esce 0

---

## Dashboard del progetto (Officina di Mirwada)

- Pagina privata su claude.ai: https://claude.ai/artifact/TMhEqBhDqBWDnaux6EPWb3 (si apre solo col tuo account).
  Mostra tutto da guardare e giudicare: Oggi, Avanzamento, Mondo (mappa coi colori veri e foto dal gioco), Paesi e
  case, Personaggi, Bestiario, Tecniche, Oggetti, Libro e HUD, Consumo di token.
- Si costruisce con `python tools/dashboard/build.py` (-> `build/dashboard/`, non nel repo; `--foto` rifa le foto
  dal gioco con `tests/manual/qa_dashboard_foto.gd`, ~5 minuti) e si ripubblica allo **stesso link** (Artifact con
  `url` e `root` = `build/dashboard`, `files` = img/, foto/*.jpg, dati.json; al massimo 255 file per volta).
- Giudizi dell'utente: archivio della pagina, `giudizi/<tipo>:<id>` = {stato: "ok"|"no", nota, quando, versione, storia}.
  A inizio sessione e ogni volta che l'utente dice di guardare le note si leggono (ArtifactData `query` su `giudizi`):
  ogni "no" con la nota e' lavoro da fare. Un giudizio vale per la versione del disegno (`tools/dashboard/versioni.json`):
  rifatta la cosa, torna "Da testare" e la nota va fra le sistemate.
- **Ogni scheda ha tutti i dettagli** (richiesta dell'utente, 2026-11-23): `info.py` `schede_prova` li ricava dai dati
  (numeri, dove si trova, a cosa serve, come si usa, tempi dell'animazione). Una cosa nuova si aggiunge li'. Se si sistema
  solo la scheda o l'anteprima e non il disegno, la chiave va in `build.py` `SCHEDA_RIFATTA`, altrimenti la nota
  dell'utente non torna mai "da testare".
- Le foto dal gioco non stanno nel repo: in un container nuovo `build/dashboard/foto/foto.json` si ricostruisce
  dall'elenco dei file del sito (`<tipo>_<id>.jpg`), se no la pagina ripubblicata le perde.
- **Le domande all'utente si fanno sul sito** (richiesta dell'utente, 2026-11-19), non solo in chat: una voce in
  `tools/dashboard/domande.json` ({id, k, tipo: domanda|spiegazione, testo, opzioni}); la scheda e' segnata
  "❓ domanda"; le risposte stanno in `risposte/<id>` (leggerle con ArtifactData). Pagine: "Da testare" (solo da
  provare) e "Note e testate" (cartelle per argomento: domande, messaggi, note mandate, approvate).
- **A fine di ogni sessione di lavoro** (regola chiesta dall'utente): `python tools/dashboard/consumo.py`, poi
  ArtifactData `set` di `consumo/<id sessione>` per ogni sessione nuova o cresciuta (file
  `build/dashboard/consumo.json`), poi `build.py` e ripubblica. Il costo e' una stima al listino API (nello
  script, `PREZZI`): con l'abbonamento non si paga.

---

## Comandi

```bash
# Validazione dei dati: DEVE uscire 0 prima di ogni commit
python tools/validate_data.py

# Placeholder (restano come ripiego per le animazioni non ancora generate)
python tools/generate_placeholders.py

# Arte vera, da data/animations.json
python tools/art/build_personaggi.py        # Enel, nemico_base, pet a 64 px (fogli sorgente in arte/sprite/)
python tools/art/generate_all.py            # tutte le categorie
python tools/art/generate_all.py --only personaggio

# Singoli asset con la skill
python scripts/forge.py character --spec data/animations.json --category personaggio --out assets/placeholder
python scripts/forge.py vfx --kind slash --palette fire --out assets/vfx
python scripts/forge.py world --out assets/world --w 128 --h 96 --seed 4 --godot --preview
python tools/art/build_world.py                # mondo di prova (seed 6), modalita' facile/luminosa -> arte/mondo/
python tools/art/build_world.py --tema cupo    # stessi dati, modalita' difficile/cupa -> arte/mondo/cupo/ (forge3d/tema.py)
python tools/art/esporta_mondo.py              # mondo per il gioco -> assets/world/ (tutte e due le modalita', ~1 ora)
python tools/art/esporta_mondo.py --solo-blocchi   # solo le collisioni (blocchi.png)
python tools/art/esporta_mondo.py --sottosuolo     # solo il sottosuolo (~5 minuti)
python tools/art/esporta_mondo.py --solo-dati      # solo i riquadri delle regioni in mondo.json
python tools/art/esporta_mondo.py --edifici        # solo gli edifici: sprite, mondo.json, blocchi.png (~5 minuti)
python tools/art/esporta_mondo.py --varchi         # solo i disegni dei varchi delle sotto-aree (pochi secondi)
python tools/art/esporta_mondo.py --barca          # solo i disegni della barca e della nave (pochi secondi)
python tools/art/build_interni.py              # interni: pavimenti, pareti e arredi -> assets/interni/<tema>/
python tools/art/build_npc.py                  # aspetti degli NPC (personaggio_<aspetto>_{idle,walk}.png)
python tools/art/build_ritratti.py             # ritratti 64x80 per aspetto, dallo stesso modello -> assets/ritratti/
python tools/art/build_griglia.py              # NUOVO STILE (2026-11-18): figure a griglia su scheletro (tools/art/griglia/figure/<id>.py) -> arte/sprite/
python tools/art/build_griglia.py --effetti    # effetti unici a 4 grigi (tools/art/griglia/effetti.py) -> assets/vfx/
python tools/art/build_nemici.py               # figure dei tipi di nemico (nemico_base_<aspetto>_<anim>.png), poi generate_all.py --only nemico_base
python tools/art/build_fauna.py                # fauna d'atmosfera: fauna_<specie>_{idle,fuga}.png (cervo 64, gli altri 32)
python tools/art/build_libro.py                # carta (grande e piccola dell'avvio), segnalibri, caselle e filetto (assets/ui/)
python tools/art/build_panorami.py             # panorama a 6 strati x 4 momenti dietro il libro all'avvio (assets/ui/panorama/)
python tools/art/build_stati.py                # icone degli status (griglie 16x16) -> assets/icone/stati/<status_id>.png
python tools/art/build_primitive.py            # glifi delle primitive a 4 toni -> assets/icone/primitive/ (colori dallo shader)
python tools/art/build_vfx.py                  # VFX a 4 toni (attacchi base e primitive, frame da data/vfx.json) -> assets/vfx/
python tools/art/edifici_mondo.py              # citta', case dei personaggi, monumenti e scene dei luoghi (30 s; --dati solo dati e collisioni)
python tools/art/natura_mondo.py               # alberi, rocce, trono a griglia nelle due modalita' (13 s)
python tools/art/build_equip.py                # Enel con addosso arma (o a mani nude), armatura, ciondolo e anelli: 19 coppie x 16 animazioni (13 s)
python tools/art/build_interni.py arredi       # solo gli arredi degli interni
python tools/art/build_griglia.py --oggetti    # un'icona per ogni oggetto (dalla sua scheda) -> assets/icone/oggetti/propri/ (e cupo/)
python scripts/forge.py contact FILE.png --scale 4

# Rigenera la spina dorsale dei pathway (idempotente)
python tools/generate_pathways.py

# Test headless: esce 0 se tutto passa (Godot 4.3)
godot --headless --path . --import          # solo dopo aver cambiato le PNG
bash tools/run_tests.sh                     # suite + fallisce sugli errori di script nascosti (usare questo)
MISCHIA=7 bash tools/run_tests.sh           # gli stessi test in un altro ordine: nessun file deve contare su quello prima
godot --headless --path . --script res://tests/run_tests.gd   # solo la suite
```

## Struttura

```
006_PRD/          PRD per fase + roadmap
data/
  schema/         schemi JSON, registro chiuso delle primitive,
                  vocabolario chiuso dei 12 eventi tracciabili
  pathways/       10 file, 100 sequenze: la spina dorsale
  pathways_deferred/  12 pathway fuori scope, completi. NON cancellati.
  abilities/      abilità composte dalle primitive
  synergies/      regole di sinergia data-driven
  animations.json timing e fasi di ogni animazione (unica fonte)
  vfx.json        effetti per primitiva e legame Pathway → palette
  tags.json       vocabolario chiuso dei tag
tools/            generatore, validator
tools/art/        script di generazione asset (rilanciabili, con seed)
scripts/world/    loader del mondo unico (mondo.gd: blocchi, livelli, ingressi, NPC, popolamento)
scenes/ scripts/ assets/ tests/
assets/placeholder/   sheet {categoria}_{nome}.png (ora generati da sprite-forge)
assets/world/         mondo.json, blocchi/regioni.png, <tema>/tessere+indici+oggetti, sotto/
assets/interni/       <tema>/<interno_id>.png (pavimenti e pareti), <tema>/arredi/, arredi.json (build_interni.py)
assets/ui/            libro (carta, segnalibri, caselle, filetto) e font Alegreya (OFL); panorama/<momento>/<strato>.png
assets/icone/oggetti/propri/ <id>.png, 32x32, una per oggetto; propri/cupo/ la serie cupa (build_griglia.py --oggetti)
assets/icone/stati/   <status_id>.png, 16x16 (build_stati.py)
assets/icone/primitive/ <primitiva>.png, 32x32 a 4 grigi (build_primitive.py, shaders/rampa_pathway.gdshader)
assets/vfx/           sheet degli effetti
assets/ritratti/      <aspetto>.png, 64x80 (build_ritratti.py), nella pagina del dialogo
prd.json          story della fase corrente per ralph
progress.txt      memoria tra le iterazioni
```

## Definition of done di ogni story

- [ ] typecheck/lint passa
- [ ] test headless passano (esistenti + nuovi)
- [ ] `python tools/validate_data.py` esce 0
- [ ] nessuna regressione sulle story precedenti
- [ ] story con UI/gameplay: verifica a schermo documentata in `progress.txt`
- [ ] **story d'arte: comando di generazione + seed in `progress.txt`, asset guardato ingrandito, checklist automatica spuntata**
- [ ] `progress.txt` aggiornato con cosa fatto, come verificato, cosa resta aperto
- [ ] `prd.json`: story a `"passes": true` con `notes` compilate
- [ ] commit dei soli file toccati, messaggio `US-NNN: <cosa>`

## Fasi

Le fasi 1-12 si sono sviluppate su due rami paralleli, uniti il 2026-10-25 (merge della PR #4 nella
PR #5). Il dettaglio di ogni fase e' in `progress.txt` e nei PRD di `006_PRD/`.

- Fasi 1-7 e 5b: **CHIUSE**. Sistemi, Pathway, sinergie, mondo, endgame.
- Fase 8 — Vertical slice giocabile: **CHIUSA** (19 story). Avvio di partita con scelta del Pathway,
  abilita' a tastiera + hotbar, proiettili, recitazione con payload veri, 307 ingredienti come oggetti,
  fonti nel mondo, Prepara/Bevi, negozio. PRD `prd-fase-8-vertical-slice.md`.
- Fase 9 — Pathway Non-Standard (Boon): **CHIUSA** (7 story). PRD `prd-fase-9-pathway-non-standard.md`.
- Fase 10 — Mondo continuo a layout ASCII (`data/world/layouts/`, edifici e interni): **CHIUSA** sul suo ramo. Dal
  merge la scena di gioco e' il **mondo generato** (sotto): i layout restano come dati e come fonte del contenuto da
  portare sul mondo generato. `world_scene.gd` (il mondo a layout) e' stato tolto il 2026-11-18.
- Fase 11 — Villaggi ed economia (rarita', fabbri, interni, villaggi in campagna): **CHIUSA** sul suo
  ramo; i villaggi e gli edifici vanno portati sul mondo generato come per la fase 10.
- Fase 8b — Arte con sprite-forge: **CHIUSA** (2026-10-29, tutto su `main`). Fatti: personaggi a 64 px, aspetti degli NPC, terreni,
  pareti, mondo generato (seed 6) con modalita' luminosa/cupa, mondo unico nel gioco (US-8B12..g:
  caricatore, regione dalla posizione, NPC, collisioni, sottosuolo, contenuto dei layout), libro (US-8B73),
  edifici di citta', villaggi e torri con le porte verso i 14 interni (US-8B18a/b), interni disegnati e
  arredati (US-8B18c/d), varchi delle sotto-aree come ingressi con il loro contenuto e la loro arte (US-8B21a/b/c),
  icone degli oggetti a terra e nello zaino (US-8B70), icone degli status sopra la testa (US-8B71),
  glifi delle primitive nella hotbar (US-8B72), VFX degli attacchi base (US-8B40) e di tutte le primitive
  (US-8B41..43), feedback del colpo (US-8B40b), ritratti nel dialogo (US-8B35a/b), le pagine del libro sulle due
  facciate (US-8B73b/c/d), le forme di Enel, gigante e arma di luce (US-8B50a/b/c), i gesti di Enel (interagire, raccogliere, bere,
  rituale: US-8B80a/b), Enel in volo e in barca (US-8B81a/b), panorama dell'avvio (US-8B74), forzieri e oggetti nelle case (US-8B22a/b/c), fauna d'atmosfera (US-8B23a/b), cannocchiale del faro con la lente (US-8B24a/b), buio di notte (US-8B25), base del giocatore con le stanze,
  la sede, l'orto, le strutture e la nave
  (US-8B20a..f), la camera che inquadra gli interni sotto l'HUD (US-8B18e), gli oggetti fissi presi una volta sola
  (US-8B22d), l'HUD leggibile (US-8B75). PRD `prd-fase-8b-arte.md`.
- Fase 12 — Mondo vivo: **PIANIFICATA**, PRD `prd-fase-12-mondo-vivo.md` da riscrivere sul mondo generato (US-1200).
- Fase 13 — Atto II e III: **CHIUSA** (2026-11-17), PRD `prd-fase-13-atto-2-3.md`. Quest di fazione (carte fra
  l'Ordine e il porto), duello con Aldo come scena (`scripts/world/duelli.gd`), scene di Doran, Lena e Vesna, antagonisti
  con la loro figura, Diario nel libro, rituali nel mondo (pozione dentro il rituale, luoghi veri, sacrifici pagati,
  sigilli come oggetti). Il gioco si gioca dalla Sequenza 4 alla 0 fino al finale: `tests/manual/qa_atto_2.gd`, `qa_atto_3.gd`.
- Fase 14 — altri Pathway Non-Standard: facoltativa.
- Fase 8c — Arte nel nuovo stile a griglia: **IN CORSO** (dal 2026-11-18), a giri giudicati dall'utente sul sito. **Tutte le
  figure** sono fatte e nel gioco (Enel con 20 coppie arma + armatura, mani nude comprese, e gli accessori, 2 forme, personaggi, 42 nemici, 10 boss, 3 compagni, 16
  animali), piu' la citta' (367 edifici diversi), alberi, rocce, scene dei luoghi, 34 effetti unici e 359 icone (una per
  oggetto). Fatte anche le dieci schivate. Mancano gli
  interni unici (US-8C36), il libro (US-8C15/16) e i terreni.
- Fase 15 — Nemici e boss: tutti i 42 tipi si incontrano (`data/world/nemici_sparsi.json`), 10 boss con figura, fasi e mosse
  loro. Restano solo le evocazioni (US-8B60a).
- Fase 16 — Audio: 27 suoni CC0 veri (`assets/audio/`, fonti in `data/audio_fonti.json`); mancano la musica (tutta), 10
  ambienti di regione e i suoni dei gesti (US-1601..1605).
- Fase 17 — Rilascio: **PIANIFICATA** (US-1701..1704): nessuno ha ancora giocato a mano una partita intera.
  PRD delle fasi 15-17: `prd-fasi-15-17-gioco-completo.md`.

**Lavoro corrente** (aggiornato il 2026-12-24): tutto il lavoro che manca e' in `prd.json` (49 story aperte, con la
fase e la priorita'), l'ordine in `006_PRD/prossimi-passi.md`.

## Decisioni prese

- **Engine**: Godot 4.x, GDScript. (Unity scartato: più boilerplate per un sistema così data-driven.)
- **10 Pathway invece di 22**: 4 gruppi completi. Riattivare un Pathway significa riattivare **il suo gruppo intero**. Motivazioni in `006_PRD/design-pathways.md`.
- **4 direzioni, non 8**: le diagonali riusano gli sprite orizzontali.
- **Il timing del combat vive in `data/animations.json`**, non negli script né nelle immagini.
- **Arte generata da Claude con `sprite-forge`** (nuova, v2). Vedi sezione dedicata.
- **Tasti** (2026-12-23): J attacco, **K attacco pesante** (tenuto si carica), **L parata** (o tasto destro), Spazio
  schivata, 1-4 abilita'. Un tasto non fa mai due cose (test) e ogni azione si cambia dal libro.
- **Ogni oggetto si puo' ottenere** (2026-12-23): il validator vuole almeno una fonte per ogni oggetto di `data/items/`.
- **i18n dal giorno 1**: nessun testo hardcoded.
- **Pathway della fase 2**: Twilight Giant.
- **Colore del mondo: due modalità** (2026-10-20, sostituisce "luminoso" del 2026-10-14). **Facile = luminosa**
  (l'arte attuale, che non si butta: resta com'è e si tiene come riferimento). **Difficile = cupa, identica alle
  concept** (`assets/concept/regioni/`) per atmosfera, colori, forme e oggetti, anche se serve rifare tutto. La vista
  resta top-down 3/4: "identica" vuol dire stessi colori, luci, forme e luoghi, non la stessa inquadratura.
  Le due modalità sono due insiemi di asset generati dallo stesso generatore (rampe diverse), mai PNG ritoccati.
  La difficile cambia **anche il gioco** (numeri in un file dati, mai nel codice) e si sceglie **a inizio partita**:
  resta fissa e va nel salvataggio.
- **Frontiera delle Porte** (2026-10-20): isole sospese in un **vuoto di nebbia**, non un'isola nel mare (cambia la
  forma approvata). Le strade d'asfalto con le strisce **sono volute**: sono la stranezza della Frontiera.
- **Trono del Gigante** (2026-10-20): va sulla **vetta** più alta delle Marche, con salita, spade e stendardi ai piedi.
- **Palette dei VFX: vale `data/vfx.json`** (2026-10-14). `design-vfx.md` è allineato al file dati.
- **Merge dei due rami** (2026-10-25): la PR #4 (fasi 8-11) e' unita nella PR #5; il mondo generato resta la
  scena di gioco, i layout della fase 10 sono la fonte del contenuto da riportarci.
- **Marche del Crepuscolo** (2026-10-25): ci si arriva **solo volando o dal sottosuolo** (le catacombe sbucano
  nelle Marche). A piedi restano chiuse; `regions.json` `accesso`, verificato da un test di raggiungibilita'.
- **Libro** (2026-10-25): copertina di cuoio, pergamena, font Alegreya/Alegreya SC, inchiostro scuro; tutto in
  `data/ui/book.json` `tema`, immagini da `tools/art/build_libro.py`. Niente si scrive sulla piega (US-8B73b): una
  pagina sta sulla facciata sinistra col titolo, la sua proprieta' `destra` sulla facciata destra; solo le pagine con
  `doppia_pagina` nei dati (la mappa) usano le due facciate come un foglio. Le pagine a colonna estendono
  `scripts/pages/pagina_libro.gd`; un test vuole che nessuna facciata chieda piu' larghezza di quella che ha.
- **Varchi delle sotto-aree** (2026-10-26): ogni area del gating di `regions.json` e' un **ingresso** sulla mappa
  verso un interno (cripta, tempio, radura, grotta grande, sala dei sigilli, isola di nebbia); `AreaGate` decide se
  si apre. La mappa approvata non cambia. I ponti di radici sono un ponte che compare sul burrone.
- **Volo** (2026-10-26): si sblocca con una **chiave del mondo** (oggetto o luogo da trovare), per tutti i Pathway.
  Niente primitive nuove.
- **Barca** (2026-10-26): barca libera al **molo di Mirwada**; in barca l'acqua si attraversa, si sbarca sulle coste.
- **Panorama all'avvio** (2026-10-27): all'avvio (nessuna partita, scaffale) il libro e' **piu' piccolo** e intorno
  scorre il panorama a strati; il momento viene dall'ora del computer. In partita il libro torna grande sopra il mondo.
- **Tutto su main, niente controlli automatici** (2026-10-29): la PR #5 (fase 8b, con dentro le fasi 8-11) e' unita
  in `main`; i controlli della PR e della CI si fanno solo quando li chiede l'utente.
- **Frontiera, come si arriva** (2026-10-26): **in barca, volando, o da una soglia nel faro** che si apre solo con
  una chiave trovata nel mondo. Gating di sequenza (corretto il 2026-11-11, prima era al contrario): la Frontiera e'
  la regione finale, **si entra dalla Sequenza 4 in poi** (4..0: l'Atto III e la prova finale sono li'); **Fool, Error
  e Door entrano sempre** perche' e' la loro regione di casa (`regions.json` gating `gruppo_di_casa`): li' hanno
  ingredienti e rituali fin dalla Sequenza 8.
- **Rituali** (2026-11-16): dalla Sequenza 4 in giu' la pozione si prepara come sempre ma **si beve solo dentro il
  rituale**, nel luogo e all'ora giusti (dura, si puo' interrompere). Dei luoghi indicati da un rituale **ne basta uno**.
  I sacrifici si pagano **davvero dove il gioco ha un costo** (Ancora, oggetto, salute o spiritualita' massima, base);
  gli altri sono una scelta scritta che si conferma nel rituale. I luoghi mancanti si aggiungono senza rigenerare la mappa.
- **Eclissi** (2026-11-18): resta **rara** (ogni 8 cicli di luna): il rituale finale e gli altri che la chiedono costano
  tempo, per scelta. **Boss** (2026-11-18): confermata la proposta di `prd-fasi-15-17-gioco-completo.md` 2.1 (6 boss + 2 segreti).
- **Luci della notte** (2026-12-24, nota dell'utente): **nessuna luce senza una fonte che si vede** nel disegno (finestra o
  lanterna accesa, lampione, fuoco). Niente aloni messi a caso o sopra le porte; una luce coperta da qualcosa davanti non si accende.
  Gli edifici dicono dove sono le loro luci in `mondo.json` sprite `luci`, le cose di scena in `luce.json` `luci.scene`; un test lo controlla.
- **Risposte dell'utente del 2026-12-24**: Enel non ha armi addosso se non le ha equipaggiate, e quello che e' equipaggiato (arma,
  armatura, ciondolo o altro) si vede; le dieci schivate per Pathway come proposte in d4; il Disinnesco fa esplodere i mali tolti sui
  nemici vicini; nemici un po' piu' fitti di ora ma con zone senza nemici per esplorare e nemici soli a caso in giro; per la musica
  prima una skill (Claude scrive il prompt, l'utente la fa creare e la conferma), poi i brani; l'ordine del lavoro va dal piu' corto
  al piu' lungo, senza che una cosa rovini quella dopo.
- **Metodo di lavoro** (2026-12-24, richiesta dell'utente, vale da adesso): **piano, una cosa alla volta**. Ogni cosa si riguarda e ci si
  chiede se ogni pezzo sta davvero al suo posto e se ha senso che stia li'; poi la controllano **altri agenti, ognuno con un punto
  critico diverso** (storia e posto, giocatore alla prima partita, difetti nel codice, occhio d'artista), in sola lettura; si corregge e
  si passa alla successiva solo quando e' confermata al 100%. **Per ora il sito (la vetrina) non si guarda e non si aggiorna.**
- **Interni** (2026-12-24): niente stanze quadrate tutte uguali; ogni spazio interno e' **unico e da girare** (US-8C36).
- **Distanze delle abilita'** (2026-12-24): nei dati sempre in **caselle** (raggio, gittata, distanza, velocita' dei proiettili);
  `ability_engine.gd _in_unita` le converte in un punto solo. Un effetto che si vede non dice che il colpo arriva: `qa_colpi.gd`.
- **Bersaglio delle abilita'** (2026-11-03): le primitive che colpiscono un altro (maledizione, possessione, anima
  recisa, debuff, danno nel tempo, paura) cadono sul **nemico piu' vicino davanti** (`balance.json
  combattimento.bersaglio`); **senza nemico l'abilita' non parte e non costa**. I costi voluti su di se' sono
  `"bersaglio": "self"` nei dati dell'abilita' (`primitives.json` da' il default).

- **Scelte artistiche per rifare tutta l'arte** (2026-11-18, decise dall'utente; valgono sopra le regole d'arte qui
  sopra dove si contraddicono, che si aggiornano story per story):
  - personaggi a **3 teste** (testa grande, faccia leggibile), **pixel art a griglia** (parti disegnate a griglia e
    montate su uno scheletro 2D, rilanciabile col seed; il 3D di forge3d non si usa piu' per le figure);
  - **contorno nero pieno 1 px** (`#181425`), **3 toni** per materiale (luce, base, ombra; riflesso solo sul metallo);
  - fotogrammi **ricchi**: camminata 8, idle 6, attacco leggero 8, pesante 12, morte 10 (ferma a terra); si cambia
    `data/animations.json` e si rigenera;
  - effetti: **un disegno unico per ogni abilita'** (oltre a una forma propria per primitiva), colore dal Pathway;
  - boss **enormi, fino a 192 px**;
  - mondo (terreni, alberi, case, arredi) **a griglia** nello stesso stile; mappa, biomi e villaggi approvati restano;
  - modalita' cupa con **disegni propri** (piu' rovine, nebbia, forme delle concept), non solo un'altra palette;
  - icone: **ogni oggetto il suo disegno** 32x32, famiglie riconoscibili (la maggiore piu' grande e decorata);
  - ordine: prima **Enel + un nemico + un effetto**, giudicati dall'utente nella dashboard, poi tutto il resto.
  - **Metodo da qui in avanti** (2026-11-21, scelta dell'utente): **un giro alla volta**, in ogni giro un edificio (o
    due dello stesso stile), un personaggio, un animale e un'abilita', tutti sulla pagina "Da testare"; si va avanti
    cosi' finche' l'utente non li ha confermati tutti. Primo giro: casa del centro antico, museo, mercante, cervo,
    Stretta ferrea. Gli edifici restano in `arte/prova/` finche' non sono approvati (poi vanno nel mondo).
  - **"Prepara i prossimi disegni test"** (2026-11-21, regola dell'utente, sostituisce il giro "uno per tipo"): ogni
    volta che l'utente lo chiede si prepara un giro con **1 personaggio completo** (tutte le mosse della sua categoria),
    **5 edifici, 5 animali, 5 nemici, 1 boss, 10 abilita' e 10 oggetti**, tutti sulla pagina "Da testare".
  - **Equipaggiamento visibile** (2026-11-21, scelta dell'utente): quello che il giocatore indossa o tiene si vede
    sulla figura (arma, armatura, oggetto in mano), non cambia solo i numeri. Il legame oggetto -> disegno e' un dato (US-8C08).

## i18n — due sistemi, una convenzione per le stringhe dei dati

1. **UI chrome** (HUD, etichette del motore): `assets/i18n/strings.csv` → `.translation`, con
   `tr("HUD_...")`. Chiavi in `SCREAMING_SNAKE`.
2. **Stringhe dei dati**: `data/i18n/it.json` + `data/i18n/en.json`, con `GameData.tr_data(key)`.

Convenzione unica delle chiavi dei dati: `<categoria>[.<pathway_id>].<local>`, con categoria
`pathway | sequence | ability | acting | characteristic | form | anchor | synergy`.
Esempi: `pathway.twilight_giant`, `sequence.twilight_giant.9`, `anchor.mirco`.
`tools/generate_i18n_stubs.py` riscrive le chiavi non canoniche e rigenera i cataloghi.
Il validator (`R-12`) dà **errore** se una chiave `*_i18n` non ha voce in `it.json`.
Gli asset non hanno testo: se un'immagine ha bisogno di una scritta, è un dato i18n.

## Fog of war sulla conoscenza: nomi di Sequenza

Il giocatore non deve MAI conoscere in anticipo il nome di una Sequenza non ancora raggiunta.
Unica eccezione: il nome della Sequenza **immediatamente successiva** sul **proprio** Pathway
(solo il nome). Vale anche per l'arte: nessuna icona, effetto o panorama deve rivelare una
Sequenza non ancora raggiunta.

## Non-goals

Multiplayer, 3D **a runtime** (il 3D esiste solo nella produzione degli sprite), monetizzazione,
**doppiaggio**, mondo aperto senza gating, console port.
L'audio NON è un non-goal: ha il suo sistema data-driven in `data/audio.json`.

## Workflow

- profilo: scuola
- tipo: gioco (Godot 4.3, GDScript, dati JSON, strumenti Python)
- codice: .
- prd: 006_PRD
- story: prd.json
- lezioni: progress.txt
- documentazione: docs/documentazione.py
- diario: diario.py
- shell: bash
- branch principale: main
- remote: origin
- install: python -m pip install numpy pillow python-docx
- lint: python tools/validate_data.py
- test: bash tools/run_tests.sh
- ambiente di test: Godot 4.3 headless (`GODOT=/percorso/godot`), salvataggi in una cartella temporanea per ogni parte; nessun DB, nessun servizio
- marcatori debito: TODO: FIXME HACK

## Repo

https://github.com/YasserOudabashi/mirwada (pubblica).
Percorso locale: `D:\005-Friend\Ivan\MEgaProJect`.

## Nota IP

Il sistema di riferimento è opera protetta di terzi. Progetto personale, non distribuibile né
monetizzabile con i nomi attuali. Il flag `SERIAL_NUMBERS_FILED_OFF` (default `false`) rende la
rinominazione completa un'operazione da un pomeriggio: i nomi vivono solo nei dati. Vale anche per
gli sprite: nessun personaggio o simbolo di opere protette negli asset.

---

## Cosa è cambiato rispetto alla v1

| Tema | v1 | v2 |
|---|---|---|
| Chi crea gli asset | artista a mano, placeholder nel frattempo | Claude con `sprite-forge`, rilanciabile con seed |
| Risoluzione | 32×32 fissa e irreversibile | 32×32 di default; 64×64 possibile come decisione unica di progetto |
| Palette | 3 colori + nero | Endesga 32, rampe di 3–5 tonalità con hue shift |
| Mappe | disegnate a mano | generate dal seed, **salvate come dati** e ritoccate nei dati |
| Generazione procedurale | non-goal | consentita come strumento di produzione, mai a runtime |
| Regola "una story" | max ~4 file / 200 righe | uguale, tranne PNG/JSON generati |
| Verifica visiva | non prevista | obbligatoria: ogni asset si guarda ingrandito |
| Nomi dei file | liberi | solo id dei dati, mai nomi di Pathway |

Se qualcosa qui sopra non ti torna, dimmelo: i punti più discutibili sono la decisione 32/64 px
e il permesso di generare il mondo in modo procedurale.
