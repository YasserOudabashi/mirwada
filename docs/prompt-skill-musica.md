# Prompt per far creare la skill della musica

> Come si usa: apri una chat nuova con Claude, incolla **tutto quello che sta sotto la riga** e lascialo lavorare.
> Alla fine ti dà un file `.zip` (la skill) e tre brani di prova. Ascoltali: se ti piacciono, passami il file e scrivimi
> «skill confermata». Da lì compongo la musica del gioco. Se qualcosa non va, dillo in quella chat: deve correggere la skill, non solo i brani.

---

Crea una skill per Claude che si chiama **`musica-per-giochi`**. Serve a comporre, arrangiare, sintetizzare, mixare e consegnare
musica **originale** per videogiochi usando solo codice, dentro un container Linux senza schermo e senza casse. Se hai una skill per
creare skill, usala. Lavora in italiano. Non farmi domande se puoi decidere tu: scegli, scrivi perché, e vai avanti.

Prima di scrivere anche una sola riga della skill **studia a fondo**: cerca sul web, leggi più fonti per ogni argomento, confrontale,
e segna nella skill le fonti usate (titolo, autore, indirizzo, data). Le cose che non riesci a verificare scrivile come «opinione» e
non come regola. Voglio una skill che ragiona da compositore, non un generatore di note a caso.

## 1. Che cosa deve saper fare chi usa la skill

1. Partire da un **brief** (luogo, storia, emozione, durata, stato di gioco) e tirarne fuori una scheda del brano: tempo, metro,
   tonalità o modo, forma, strumenti, tema, che cosa NON deve sembrare.
2. Scrivere un **tema riconoscibile** e svilupparlo: motivo breve, domanda e risposta, sequenza, inversione, aumentazione, cambio di
   armonia sotto la stessa melodia, frammentazione. Un tema deve potersi fischiettare dopo due ascolti.
3. Costruire **leitmotiv** che passano da un brano all'altro (un personaggio, una promessa, un luogo) e cambiano col racconto.
4. Comporre **musica adattiva**: strati verticali (stem) che si accendono e si spengono, e sezioni che si concatenano in orizzontale.
5. Suonare il tutto con strumenti credibili, mixarlo, controllarlo coi numeri, e consegnare file pronti per il motore di gioco.
6. Correggere un brano dopo un giudizio scritto («troppo allegro», «mi stanca dopo un minuto», «non si sente il pericolo»)
   traducendolo in cambi precisi di musica, non rigenerando tutto.

## 2. Che cosa devi approfondire (un file di riferimento per ogni voce)

- **Armonia e modi**: tonale e modale, colori dei modi, accordi con note aggiunte e sospesi, cadenze che non chiudono, pedali, prestiti
  modali, cromatismo, dissonanza controllata, condotta delle voci (moti, parallelismi, note in comune), registri che impastano.
- **Melodia e ritmo**: contorno, salto e ritorno, respiro, sincope, metri dispari, ostinati, poliritmie semplici, silenzio come nota.
- **Forma e durata**: come si evita la noia in un brano che gira per dieci minuti; variazioni piccole a ogni giro; dove mettere il
  punto di massima tensione; quanto deve essere lungo un loop secondo lo stato di gioco.
- **Orchestrazione e strumenti**: estensioni vere, articolazioni, respiri, raddoppi, quali strumenti stanno bene insieme, ensemble
  piccoli (3-6 voci) che suonano meglio di orchestre finte; strumenti popolari e da strada (fisarmonica, organetto, ghironda,
  violino, chitarra, campane, armonium), e come si imitano in sintesi.
- **Musica interattiva**: layering verticale, risequenziamento orizzontale, stinger, transizioni a battuta e a battito, stati, dissolvenze,
  code di riverbero oltre il punto di loop, che cosa fanno i giochi noti che lo fanno bene e perché (analisi, **mai copiare melodie**).
- **Sintesi con codice**: sottrattiva, additiva, FM, Karplus-Strong e corde a modello fisico, granulare, rumore filtrato, soundfont
  via FluidSynth, inviluppi, LFO, umanizzazione (tempo, dinamica, intonazione), riverbero a convoluzione con risposte generate.
- **Mix e resa**: equalizzazione a sottrazione, spazio stereo, profondità, compressione leggera, sidechain, spettro che lascia posto agli
  effetti di gioco e alle voci (soprattutto 1-4 kHz), LUFS per i giochi, picco vero, controllo in mono e su casse piccole.
- **Psicologia dell'ascolto nei giochi**: affaticamento, abituazione, tensione e rilascio, aspettativa, silenzio, suono come informazione.
- **Diritti**: che cosa è originale, che cosa è un omaggio e che cosa è un plagio; licenze di soundfont e campioni (solo CC0, dominio
  pubblico, MIT o CC-BY con credito), e un file `FONTI.md` obbligatorio in ogni consegna. Mai «nello stile di» un autore vivente
  copiandone temi; mai brani protetti come base.

## 3. Come deve lavorare la skill (flusso obbligatorio)

1. **Brief** in 6 righe e scheda del brano.
2. **Schizzo**: solo tema e basso, 8-16 battute. Tre schizzi diversi, uno scelto con un motivo scritto.
3. **Partitura** come dato leggibile (un file JSON o Python con note, durate, dinamiche, articolazioni per strumento), non come
   codice sparso. Stesso file e stesso seed = stesso audio, byte per byte.
4. **Arrangiamento** a strati, con la tabella «quale strumento, quale registro, a che cosa serve».
5. **Resa** (sintesi o soundfont), mix, esportazione degli stem.
6. **Controlli automatici** (punto 4). Se uno fallisce si torna indietro.
7. **Critica**: rileggere il brano come un ascoltatore severo e scrivere tre difetti veri con la battuta in cui stanno; correggerli.
8. **Consegna**: file, scheda, fonti, anteprima di 30 secondi.

## 4. Controlli automatici (script veri dentro la skill, con i loro test)

Claude non sente: deve **misurare e guardare**. Servono script che si lanciano con un comando solo e falliscono con un messaggio chiaro:

- **Loop**: l'ultimo campione si attacca al primo senza scatto (ampiezza, derivata, fase dei bassi) e la coda di riverbero rientra all'inizio.
- **Stem allineati**: stessa lunghezza al campione, stesso tempo, stessa tonalità; la somma di tutti non supera il picco vero -1 dBTP; ogni
  combinazione usata dal gioco suona da sola senza buchi.
- **Livelli**: LUFS integrati e a breve termine, dinamica, picco vero, correlazione stereo, somma in mono.
- **Spettro**: spettrogramma e curva media in PNG **da guardare davvero**, posto libero per gli effetti, niente fango sotto i 200 Hz,
  niente fischi, niente continua.
- **Musica**: dissonanze non volute, voci che si incrociano, note fuori dall'estensione dello strumento, salti ingiustificati, quanto il tema
  ritorna, quanto un giro è diverso dal precedente (né identico né irriconoscibile).
- **Somiglianza**: il contorno del tema confrontato con quelli già fatti nello stesso progetto (nessun doppione) e con una lista di temi
  famosi da non ricordare.
- **Peso**: durata, formato (OGG Vorbis qualità 5-6, 44,1 kHz, stereo), dimensione.

## 5. Com'è fatta la skill

- `SKILL.md` corto: quando si attiva, il flusso, i comandi, gli errori da non fare. Il resto in `references/`, letto solo quando serve.
- `scripts/` in Python con dipendenze che si installano da PyPI o da apt (numpy, scipy, soundfile, pretty_midi, pyloudnorm, matplotlib,
  ffmpeg, fluidsynth). Deve funzionare **anche senza soundfont**, con la sola sintesi. Un controllo completo di un brano sta in un minuto.
- `scripts/selftest.py` che prova tutto da zero ed esce 0.
- `examples/` con tre partiture complete e il loro audio.
- Un modello di brief, un modello di scheda del brano, una tabella «giudizio dell'utente → che cosa cambiare nella musica» con almeno 25 righe.
- Una lista «sembra fatto da una macchina» con i difetti tipici (tutto sulla griglia, tutto alla stessa dinamica, accordi a blocchi, melodia
  che non respira, loop di 8 battute sempre uguali, archi finti troppo scoperti, riverbero su tutto) e per ognuno il rimedio.

La skill deve essere **generale**: niente di quello che segue va scritto dentro `SKILL.md`. Il gioco qui sotto è il primo cliente, il suo
brief va in `examples/`.

## 6. Il primo cliente: Mirwada

Gioco d'azione e ruolo 2D visto dall'alto, in pixel art, fatto con Godot 4.3. Città di porto di fine Ottocento: carbone, nebbia, registri, campane,
gabbiani. Tono malinconico e un po' ironico, frasi corte, **niente epica da film**.

**La storia in breve.** Fuori dal mondo c'è una nebbia grigia, e nella nebbia una porta senza stanza a cui qualcuno bussa da sempre. Dieci
persone si sedettero su dieci Sedie per tenerla chiusa, e lasciarono indietro chi le amava. Chi è rimasto ad aspettare troppo a lungo è
diventato un mostro: i boss sono loro. Chi bussa è la parte umana dei Dieci, che vuole tornare a casa. Alla fine il giocatore, Enel, deve decidere
se sedersi anche lui e lasciare qualcuno ad aspettare.

**Il tema da cui nasce tutto**: il bussare. Tre colpi piano, una pausa, un colpo. Deve stare nascosto in quasi ogni brano (nel basso,
in una percussione, nel ritmo di un accompagnamento) e diventare esplicito solo verso la fine.

**Zone**, ognuna con uno strato di base sempre acceso e tre strati che si aggiungono (tensione, combattimento, boss), dissolvenza di 1200 ms:

| Zona | Che posto è | Colore cercato |
|---|---|---|
| città | Mirwada: porto, mercato, quartiere operaio, cattedrale, bassifondi | organetto e violino stanchi, campane lontane, passo di chi va al lavoro |
| dungeon | fogne, catacombe, grotte, miniere | gocce, metallo sfregato, un basso che non si risolve |
| marche | brughiera rossa di un'antica battaglia, tramonto che non finisce, un trono | corno solo, tamburo floscio, tanto spazio vuoto |
| valle | bosco antico dove tutto cresce troppo | legni, arpa, una ninna nanna che cresce storta |
| archivio | biblioteca sepolta nella neve | celesta, vetro, bisbigli di carta, note che sembrano un indice |
| frontiera | isole nella nebbia, porte in piedi da sole, un teatro vuoto | valzer rotto, pianoforte scordato, applausi al contrario |

Più: un brano calmo per la casa del giocatore, un drone per i rituali che sale per 45 secondi (e che si taglia di colpo se il rituale
si interrompe), il titolo, il finale. In tutto 26 tracce già previste nei dati del gioco, più dieci variazioni per i dieci boss, ognuna
costruita sul tema di chi quel mostro stava aspettando.

**Vincoli tecnici**: OGG Vorbis, 44,1 kHz, stereo, loop perfetti, base di 90-150 secondi, stem della stessa zona identici per durata, tempo e
tonalità. Il bus della musica sta 6 dB sotto gli altri. Gli effetti di combattimento danno informazioni al giocatore: la musica non li deve coprire mai.

## 7. Che cosa mi consegni

1. La skill completa in un `.zip`, con il selftest che esce 0 e l'elenco delle prove che hai fatto.
2. **Tre brani di prova** di 60-90 secondi fatti seguendo la skill, senza scorciatoie: città (base), Marche (base + combattimento, anche separati), un boss.
   Per ognuno: OGG da ascoltare, stem, scheda, spettrogramma.
3. Una pagina in italiano semplice: che cosa sa fare la skill, dove è ancora debole, che cosa mi consigli di ascoltare con attenzione.

Prima di consegnare prova la skill come farebbe un'altra persona: apri un contesto pulito, dalle un brief mai visto, e guarda se il risultato
regge. Quello che non funziona correggilo nella skill, non nel brano.
