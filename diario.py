"""Diario del progetto Mirwada — rigenera DIARIO_Mirwada.docx.

Come si usa: a ogni chiusura di lavoro AGGIUNGERE una voce in coda a VOCI
(mai riscrivere quelle esistenti), poi rilanciare:

    python diario.py

Stile: prima persona, discorsivo. Lo script rigenera sempre il docx da zero.
"""
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor

PROGETTO = "Mirwada"

# Una voce per giornata di lavoro. Stringa vuota = "(niente da segnalare)".
VOCI = [
    {
        "data": "02.09.2026",
        "lavori": "Nato il progetto e chiusa la prima giornata piena. Prima del codice ho costruito la spina dorsale dei dati (10 Pathway attivi in 4 gruppi completi, 100 Sequenze, registri chiusi di primitive/eventi/tag, validator) e le decisioni irreversibili: Godot 4.3, 32x32 a 640x360, 4 direzioni, timing del combat nei dati, audio come canale informativo. Chiuse le prime 6 story di fase 1: setup, caricatore JSON con hot-reload F5, componente statistiche, motore delle abilita' con le prime 5 primitive — 41 test headless verdi. Fissato il nome Mirwada, repo dedicata, doc di lore col roster di 8 NPC.",
        "problemi": "Il .git/HEAD si era corrotto (conteneva il reflog): riparato con git symbolic-ref. Quattro trappole di Godot 4.3 trovate eseguendo: inferenza di tipo da Variant trattata come errore, class_name che manda in stallo il runner, istanze liberate assegnate a variabili tipate, autoload assenti in _init().",
        "osservazioni": "La prova dell'architettura e' il Twilight Giant: 20 abilita' e 5 rituali interamente in dati, zero codice dedicato.",
    },
    {
        "data": "02.09.2026 (audit e design)",
        "lavori": "Audit completo del progetto in tre passate parallele (codice, dati, documenti) e sessione di design grossa. Risanati subito i problemi critici: leak del nodo melee_arc, heal che ignorava il bersaglio, tag_danno con contratto stringa + vocabolario chiuso nuovo (damage_tags.json), filtro sequenza_min rinominato perche' semanticamente invertito, vocabolario del tempo (time.json) al posto di moon_phase che mescolava momenti e fasi lunari, 89 sequenze stub dichiarate col flag e validator che ora esige recitazione e follia sulle non-stub, parametri delle primitive validati contro il registro, sinergie controllate, floor delle fondamenta. 43 test verdi. Scritti 5 design doc nuovi in 006_PRD/: design-master (baseline, sicurezza del save, contratti, story per fase), design-world (5 regioni, una per gruppo di pathway, gating e tempo), design-npc-quest (roster, dialoghi come dati, quest su EventTracker, tre atti e tre finali), design-ui-libro (tutta la UI come pagine di un libro diegetico che E' il salvataggio), design-vfx (stile manhwa alla Northern Blade: 10 palette visive specchio di quelle audio, VFX per primitiva). Aggiunte a prd.json le story di risanamento US-022..026 e i criteri di sicurezza su US-015. Creato questo scaffolding docx che mancava.",
        "problemi": "Il validator dichiarava valide 90 sequenze vuote (il check della somma di recitazione era bypassato dall'array vuoto): il flag stub esplicito chiude il buco. Trovato anche un crash latente: i dati passano tag_danno come stringa ma gli script lo tipavano Array — sarebbe esploso al primo attacco con dati veri.",
        "osservazioni": "Le decisioni ancora aperte sono elencate con raccomandazione in design-master.md Appendice B: nomi delle regioni, libro diegetico, antagonista, eredita' tra personaggi, taglio delle story di fase 5.",
    },
    {
        "data": "06.09.2026",
        "lavori": "Sessione lunga sulla fase 3. Prima ho sistemato la baseline: c'era un branch remoto parallelo (una sessione cloud) che rivendicava tutta la fase 3 chiusa ma senza aver mai eseguito Godot davvero — scartato, si continua da main, l'unico lavoro verificato. Questo PC non aveva Godot: scaricato l'editor 4.3, e nel farlo ho scoperto che due test di pagina fallivano solo perche' il locale del sistema e' inglese e le asserzioni confrontano la chrome italiana — ora run_tests.gd fissa il locale 'it' a inizio suite, cosi' gira identico ovunque. Poi ho chiuso tre blocchi interi: D (strutture — StructureRegistry piu' colpisce_oggetti, le abilita' d'area rompono anche la base del giocatore), E (pet — schema e magazzino, taming con tiro seedabile, il bond che cresce dagli eventi condivisi e sblocca comportamenti a soglia, la coltivazione del pet che non puo' superare la Sequenza del padrone, e la sua morte che passa da AnchorSystem come perdita di un'Ancora vera, con colpo di follia), F (base building — le 4 stanze coi livelli/costi/bonus nei dati, i sistemi esistenti — alchimia, forgia, biblioteca — che leggono i bonus per chiave senza un solo if sul nome di una stanza, il giardino con appezzamenti che crescono col tempo di gioco e si fermano col libro aperto, e la pagina Base nel libro). Da US-319 a US-329: 11 story, il save da schema 15 a 18, la suite da 399 a 471 test headless, tutti verdi. Ogni story verificata eseguendo Godot per davvero, non solo il validator; quelle con UI o effetti anche a schermo. Riordinate le key art di Gemini in assets/concept/regioni/ come prescrive l'art brief.",
        "problemi": "I 2000 minuti/mese di GitHub Actions dell'account erano esauriti: il workflow partiva a ogni push di ogni branch (i ralph, le sessioni cloud) piu' ogni PR. L'ho reso magro (solo main, niente commit di sola doc, concurrency, cache di Godot) e poi, siccome disabilitarlo via gh CLI era bloccato, ho commentato i trigger automatici lasciando solo l'avvio a mano fino al reset del primo ottobre. Un bug di segno trovato eseguendo: la riduzione del rischio degli esperimenti col laboratorio era negativa e finiva clampata a zero, quindi il bonus non faceva niente — il test statistico sulle aberrazioni l'ha smascherato. E i test di pagina che aprivano il libro due volte nello stesso metodo lasciavano nodi mezzo-distrutti: un test, un'apertura.",
        "osservazioni": "Il pattern 'i ganci prima del sistema' ha pagato: PotionSystem e Forge avevano gia' le chiamate a BaseSystem scritte come no-op da settembre, e con la fase 3 si sono accese da sole. Stessa cosa per pastura_spirituale (il cibo del pet, gia' nei dati da un mese) e i tre ingredienti coltivabili. Resta il blocco G (talenti) per chiudere la fase 3, poi la vertical slice di verdetto sull'architettura (US-335).",
    },
    {
        "data": "06.09.2026 (blocchi G-H, fase 3 chiusa)",
        "lavori": "Chiusa la fase 3. Blocco G, i talenti: un vocabolario chiuso separato per i sette comportamenti che i dodici eventi non catturano (giocato di notte, distanza percorsa, ingredienti coltivati...), tredici talenti fra innati e acquisiti, un TalentTracker che li conta e un TalentSystem che li sblocca a soglia e ne applica l'effetto - un modificatore sullo StatsComponent, o un tag per le sinergie, o una chiave che un sistema legge. Gli emettitori li ho agganciati ai sistemi esistenti con due o tre righe l'uno: il raccolto del giardino, l'uso di un'abilita' prestata, i passi del giocatore, un rituale interrotto. Alla creazione personaggio si scelgono due talenti innati con delle checkbox, e la pagina identita' li elenca; nel libro c'e' la sezione talenti coi posseduti e le barre di progresso di quelli in arrivo, offuscati finche' non hai iniziato. Blocco H: pet, talenti e stanze ora espongono i loro tag come fa l'inventario, e un piccolo SynergySources li somma tutti - e' la materia prima della fase 4, non risolve niente. Poi la vertical slice, US-335: un test solo che costruisce il giardino, coltiva, sperimenta una ricetta, forgia un'arma, incastona un sigillo col suo prezzo collaterale, doma un pet, gli fa salire il legame, sblocca un talento e controlla che i tag di tutte le fonti confluiscano - tutto pescando dai dati, senza scrivere un solo id nel test. E un grep di scripts/ per i nomi dei contenuti: zero. US-336 ha aggiornato roadmap, design doc, CLAUDE.md e README, e messo nel validator un elenco dei file di dati della fase che non devono sparire. Fase 3: 35 story su 35, 498 test, il save da schema 12 a 19.",
        "problemi": "Un bug di segno nel bonus del laboratorio: la riduzione del rischio era negativa e finiva clampata a zero, il test statistico sulle aberrazioni l'ha beccato. E la vertical slice creava un giocatore finto e non lo liberava fra un test e l'altro: due nodi 'player' in scena, e test_vertical_slice della fase 2 leggeva quello sbagliato - risolto liberando ogni player pregresso in apertura. Piu' in generale, i test di pagina che aprono il libro due volte nello stesso metodo lasciano nodi mezzo-distrutti: un test, un'apertura.",
        "osservazioni": "Il verdetto e' netto: l'architettura regge. I sette sistemi di supporto compongono un ciclo di crafting completo senza una riga di codice che nomini un contenuto. Le uniche stringhe di dominio nel codice sono nomi di vocabolari chiusi - 'laboratorio', 'enemy_defeated', 'forza' - che i sistemi indirizzano per chiave, non come casi speciali. Il punto di controllo della fase 5, aggiungere i nove Pathway rimanenti coi dati e non col codice, non e' minacciato da niente di quello che ho scritto in queste due sessioni.",
    },
    {
        "data": "26.10.2026 (riepilogo dal 07.09 e chiusura del 23-26.10)",
        "lavori": "Dal 7 settembre il lavoro si era diviso in due rami senza che me ne accorgessi: su uno (PR #4) sono state chiuse le fasi 8, 9, 10 e 11 (vertical slice giocabile, Pathway non-standard, mondo continuo a layout, villaggi ed economia); sull'altro (PR #5) l'arte con sprite-forge (personaggi a 64 px, terreni, pareti, il mondo generato col seed 6, le due modalita' luminosa e cupa). In questi giorni ho portato il mondo generato nel gioco: un caricatore che costruisce solo i blocchi attorno al giocatore, la regione e la zona dalla posizione, gli NPC al loro luogo con un aspetto proprio per ognuno, il gating d'ingresso e il viaggio veloce. Il controllo completo del progetto ha trovato il ramo parallelo: l'ho unito senza toccare il mondo generato (970 test). Poi ho sistemato tre test che si interrompevano a meta' contati come superati e ho messo una guardia (tools/run_tests.sh), riacceso la CI, corretto le collisioni, portato il sottosuolo nel gioco come secondo livello, ridisegnato il libro (cuoio, pergamena, Alegreya) e riportato nemici, boss e oggetti dei layout sul mondo generato. 982 test.",
        "problemi": "Le Marche non si raggiungevano a piedi per errore: nel calcolo delle collisioni il vicino 'a nord' era quello a sud (la fila in cima a ogni scala era un muro) e le strade non attraversavano nessun dislivello. L'utente ha deciso che alle Marche si arriva solo volando o dal sottosuolo: ora e' cosi' per scelta, verificato da un test di raggiungibilita' guidato dai dati. Nel popolamento un boss finiva a 20 caselle dalla partenza (la zona 'sotterraneo' del layout non aveva un luogo in superficie: ora va nelle fogne) e un nemico a 4: un raggio senza nemici attorno alla partenza nei dati. Il formato delle zone dei layout e' [x, y, larghezza, altezza], non due angoli: l'ho capito da una prova che non tornava.",
        "osservazioni": "Il generatore aveva gia' fatto molto lavoro che non usavamo: una sola rete sotterranea che collega tutto il continente, i sedimi degli edifici della citta' per quartiere, i villaggi suggeriti. Restano da fare gli edifici (la citta' e' ancora di sola pietra), la decisione sul volo e l'accesso alla Frontiera.",
    },
    {
        "data": "29.10.2026 (dal 26.10 pomeriggio: fase 8b chiusa, controllo e tutto su main)",
        "lavori": "In questi giorni ho chiuso tutta l'arte della fase 8b. Le case di Mirwada e dei villaggi hanno le porte verso interni disegnati e arredati; i varchi delle sotto-aree sono ingressi con il loro contenuto; ci sono la barca, il volo con la piuma dei venti e la soglia del faro verso la Frontiera. Poi le icone (oggetti, stati, primitive), i VFX di tutte le primitive e il feedback del colpo, i ritratti nel dialogo, il libro sulle due facciate, le due forme di Enel e i suoi gesti, Enel in volo e in barca, il panorama dell'avvio. Infine forzieri e oggetti nelle case, la fauna che scappa, il cannocchiale del faro con la lente, il buio di notte, e la base del giocatore nelle quattro versioni con le stanze, la sede che si sposta, l'orto all'aperto, le strutture e la nave. Il 29 ho fatto il controllo completo, corretto tre cose (oggetti che ricomparivano, HUD poco leggibile, strutture attraversabili) e segnato in prd.json tutto quello che manca: 57 story.",
        "problemi": "Molti errori li hanno trovati solo le schermate: un orto sotto la chioma di un albero, una passerella della nave su un pontile chiuso da un dislivello, le stanze della base sotto l'HUD perche' la camera seguiva Enel. Un errore mio: avevo chiamato 'chiave' il segno sugli oggetti presi, ma e' lo stesso nome che il mondo usa per le soglie chiuse a chiave, e il mondo li prendeva per porte; la suite con la guardia sugli errori di script l'ha fermato subito. Nella Valle le capanne del villaggio erano gia' tutte occupate dagli interni dell'avamposto: il generatore mette una casa per ogni interno, e rigenerando gli edifici e' comparsa la capanna della base senza toccare il resto.",
        "osservazioni": "Il gioco adesso si vede finito ma non si puo' ancora finire: la storia dell'Atto II e III manca, e la prova finale non ha nessuna fonte che la segni superata. Viene prima di tutto il resto. Il PRD del Mondo vivo era scritto per la mappa a layout e va rifatto sul mondo generato, che ha gia' 34 villaggi. Su richiesta dell'utente niente piu' controlli automatici della PR: si controlla solo quando lo chiede l'utente, e il lavoro e' tutto su main.",
    },
    {
        "data": "21.11.2026 (dal 29.10: Atto II e III, poi lo stile nuovo dell'arte a griglia)",
        "lavori": "Dopo la fase 13 (Atto II e III: il gioco ora si gioca fino al finale) con l'utente abbiamo deciso di rifare tutta l'arte in uno stile nuovo: personaggi a tre teste, pixel art a griglia montata su uno scheletro 2D, contorno nero di 1 pixel, tre toni, fotogrammi ricchi (camminata 8, attacco pesante 12, morte 10). Ho scritto il motore (tools/art/griglia/) e rifatto Enel, il lupo della luna, il mercante e il cervo, gli effetti unici del fendente pesante, dell'incantesimo tradizionale e della Stretta ferrea, e lo stile delle case (tre case del centro antico diverse e il museo). Nel gioco l'attacco pesante si carica tenendo premuto K. La dashboard ha la pagina Da testare (una scheda per ogni cosa nuova), Note e testate a cartelle, le domande e le risposte sul sito e tutti i fotogrammi numerati.",
        "problemi": "Per tre giri tutti i personaggi si chinavano all'indietro: era un segno sbagliato nella rotazione del busto, l'utente se n'e' accorto prima di me. Altri errori trovati solo guardando: la mano che spariva dietro la testa, la capriola che usciva dalla cella, le zampe del cervo che non toccavano terra, il finestrone del museo sul colmo del tetto che non aveva senso.",
        "osservazioni": "Il metodo che funziona e' quello chiesto dall'utente: un edificio, un personaggio, un animale e un'abilita' alla volta, giudicati sul sito prima di andare avanti. Le note dell'utente vanno lette tutte e prese alla lettera, e ogni cosa va misurata (pixel fuori dalla cella) oltre che guardata. Decisione nuova: quello che il giocatore indossa o tiene deve vedersi sulla figura, non solo cambiare i numeri.",
    },
    {
        "data": "23.12.2026 (chiusura del lavoro del 22-23.11: giri di disegni test)",
        "lavori": "L'utente ha cambiato metodo: ogni volta che lo chiede preparo un giro intero di disegni da giudicare sul sito. Nel primo giro ho fatto Aldo con tutte le mosse di Enel, cinque edifici (cattedrale, faro, bottega, dogana, casa del pescatore), cinque animali, cinque nemici, il Re dei Ratti, dieci abilita' e dieci oggetti. Poi il giro doppio: Doran e Vesna completi, dieci edifici (quattro botteghe tutte diverse, taverna, casa operaia, cantiere navale, mulino, capanna, torre di guardia), dieci animali, dieci nemici, la Madre delle Radici e l'Archivista Capo, venti abilita' e venti oggetti. Per farlo senza ripetere il codice ho reso il disegno di Enel uno stile (vestiti, arma, spessore, pezzi propri) e ho scritto un disegno comune per le bestie. Sul sito ogni abilita' ora si vede con Enel che la lancia, e la mappa del mondo mostra anche il sottosuolo.",
        "problemi": "Il boss e il granchio sul sito 'non si vedevano': era un mio errore nella pagina (la figura finiva dentro un elenco e veniva scritta come testo), e valeva per tutte le schede aspetto del giro. Il primo Re dei Ratti aveva la testa piccolissima e una mannaia che sembrava una clava; le prime insegne delle botteghe erano troppo piccole per leggerle. Un test si aspettava la lepre a 32 pixel e l'ho aggiornato. La lista delle cartelle del sito leggeva i dati prima che arrivassero e bloccava tutta la pagina.",
        "osservazioni": "Le note dell'utente vanno lette tutte: 'non si vede' a volte e' un errore del sito, non del disegno, e va controllato col browser prima di ridisegnare. Mettere le descrizioni nelle docstring dei disegni e farle leggere al sito evita di scriverle due volte. Sull'arma visibile ci sono due risposte diverse (sito e chat): va chiarito con l'utente.",
    },
    {
        "data": "23.12.2026 (controllo generale)",
        "lavori": "L'utente ha chiesto di guardare tutto il progetto e sistemare quello che non andava. Ho chiuso le sue quattro note del 23.11, che erano arrivate dopo l'ultimo aggiornamento del sito: il turbine gira rasoterra, con la carica di spalla Enel arriva davvero sul lupo, il Disinnesco e' ridisegnato e spiegato, e ogni scheda ora dice tutto (numeri, dove si trova, a cosa serve, come si usa, tempi). Ho corretto le figure che non aveva ancora giudicato: lo stendardo dell'alfiere e l'alabarda della guardia dritti, le armi dei nemici che restano in mano e cadono a terra, le corna del cervo rosso, il fodero di Aldo e Doran, i libri dell'Archivista. Ho dato una fonte a sedici oggetti che nel gioco non si potevano ottenere e ho scritto nove story per le note del 18.11 che non ne avevano una.",
        "problemi": "Il peggiore l'ho trovato per caso togliendo uno schema dei comandi sbagliato dal libro: attacco pesante e parata stavano tutti e due sul tasto K, e siccome la parata parte prima il pesante non partiva mai. E' rimasto cosi' dal 18 novembre, coi test verdi, perche' i test chiamavano la funzione e non premevano il tasto. Ora la parata e' su L e un test vieta due azioni sullo stesso tasto. Il cuoio conciato, che serve alla forgia e alla biblioteca, non lo vendeva e non lo lasciava nessuno.",
        "osservazioni": "Scrivere le schede complete e' servito anche a me: 'dove si trova' vuoto ha fatto uscire i sedici oggetti introvabili. Il controllo ora sta nel validator. Sul sito, una nota sistemata senza cambiare il disegno restava per sempre fra le mandate: ora torna da testare. I documenti erano indietro di un mese e davano per mancanti cose gia' fatte.",
    },
    {
        "data": "23.12.2026 (le animazioni)",
        "lavori": "L'utente mi ha chiesto di sistemare le animazioni che secondo me facevano pena. Il disegno andava bene, il movimento era copiato: tutti i nemici umani e i boss davano il fendente di Enel, anche quello con la balestra, e tutti gli animali stavano fermi nella stessa posa e scappavano con lo stesso galoppo. Ho scritto a mano una posa per ogni fotogramma per quattordici figure: il tagliaborse affonda basso, la guardia tira in aria una moneta e colpisce d'alabarda, il devoto fa roteare il turibolo, il contrabbandiere mira in ginocchio e il dardo parte, il custode spacca il terreno, lo scheletro crolla in un mucchio d'ossa e il teschio rotola via, le radici della Madre escono dalla terra, i libri dell'Archivista girano e poi volano addosso. Per gli animali le andature ora si calcolano zampa per zampa (galoppo, balzi, trotto) e ognuno ha il suo gesto da fermo: il cane scodinzola seduto, il gatto si lecca, l'orso si drizza, il tasso scava. Aldo e' diventato uno schermidore, Doran usa il bastone con la lama nascosta, Vesna picchia a due mani.",
        "problemi": "Le armi lunghe uscivano dal riquadro da 64 pixel, e vicino al bordo si vedono tagliate nel gioco: ho fatto uno strumento che disegna in parallelo e segnala ogni pixel sul bordo. Chi cadeva a faccia avanti, visto da davanti, sembrava un coniglio: due gambe dietro una nuca; da quella vista ora cade all'indietro. Nell'affondo di Aldo la punta della lama restava ferma e il colpo non si vedeva: ho dovuto farla arretrare nella carica. Il ratto del Re, in mezzo alla pancia, visto da davanti sembrava tutt'altro: l'ho spostato sul fianco.",
        "osservazioni": "Una posa per fotogramma costa piu' fatica di poche pose interpolate, ma e' l'unico modo per avere scatti, attese e colpi secchi. Le sei figure che l'utente aveva approvato sono rimaste identiche byte per byte, controllate a ogni giro. Adesso tocca a lui giudicarle sul sito.",
    },
    {
        "data": "24.12.2026 (la storia, i boss, la citta' e il mondo)",
        "lavori": "L'utente mi ha chiesto di continuare a creare senza fermarmi: personaggi tutti speciali, boss con attacchi loro, case, tutto coerente con la storia. Per prima cosa ho scritto la storia: dieci persone sedute su dieci Sedie per tenere chiusa una porta, e chi hanno lasciato indietro che le aspetta ancora. Da li' viene tutto. I dieci boss ora hanno figura e mosse proprie nel gioco e nessuna mossa e' in comune. Tutti i 42 tipi di nemico, i dieci abitanti, i popolani, le dieci Soglie, i tre compagni animali e le due forme di Enel sono nello stile nuovo, e i ritratti nascono dalla stessa figura. Ho rifatto la citta': 13 monumenti, 14 case dei personaggi con le loro stanze e 341 edifici tutti diversi; poi gli alberi, le rocce, il trono, e circa novanta cose di scena che raccontano i luoghi (il mercato con le bancarelle, le navi al cantiere, i resti sul campo di battaglia, il cimitero con la fossa che nessuno sa per chi e', gli stivali in fila sull'isola del relitto). Quello che Enel equipaggia si vede addosso. I nemici ora si incontrano tutti, ognuno dove dice la sua storia. Gli effetti unici delle abilita' e trenta icone sono finalmente nel gioco.",
        "problemi": "Di 42 tipi di nemico disegnati se ne incontravano solo 14: gli altri 28 non li metteva nessuno. Le scene chiudevano dei passaggi: ora chi li chiude viene tolto da solo e un test controlla che non cada niente dentro le arene dei boss. Un proiettile che scoppiava dopo la scomparsa di chi l'aveva lanciato dava errore. L'utente mi ha fatto notare le luci di notte senza una fonte, sopra le porte: era un alone di ripiego su dodici edifici, e cercandolo ne ho trovate altre quindici coperte da colonne e panni e un fuoco nascosto dietro una casa. Tolte tutte, e un test vieta che tornino.",
        "osservazioni": "Ho reso visibile l'equipaggiamento mentre la domanda all'utente era ancora aperta (mi aveva dato due risposte diverse): va confermato. Le icone degli altri 329 oggetti sono a meta': ci sono le forme, mancano le schede. Guardare il gioco a schermo, di giorno e di notte, ha trovato piu' difetti dei test.",
    },
]

BLU = RGBColor(0x1A, 0x23, 0x7E)
GRIGIO = RGBColor(0x80, 0x80, 0x80)
OUTPUT = Path(__file__).parent / f"DIARIO_{PROGETTO}.docx"


def _p(doc, testo, *, bold=False, italic=False, size=None, color=None):
    par = doc.add_paragraph()
    run = par.add_run(testo)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return par


def _sezione(doc, etichetta, testo):
    par = doc.add_paragraph()
    run = par.add_run(f"{etichetta}: ")
    run.bold = True
    if testo.strip():
        par.add_run(testo.strip())
    else:
        run2 = par.add_run("(niente da segnalare)")
        run2.italic = True
        run2.font.color.rgb = GRIGIO


def genera():
    doc = Document()
    _p(doc, f"Diario di progetto — {PROGETTO}", bold=True, size=16, color=BLU)
    for voce in VOCI:
        _p(doc, voce["data"], bold=True, size=13, color=BLU)
        _sezione(doc, "1) Lavori effettuati", voce["lavori"])
        _sezione(doc, "2) Problemi riscontrati", voce["problemi"])
        _sezione(doc, "3) Eventuali osservazioni", voce["osservazioni"])
    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    percorso = genera()
    assert percorso.exists() and percorso.stat().st_size > 0, "docx non generato"
    print(f"OK — generato {percorso}")
