extends ScrollContainer
## Pagina "diagramma dei Pathway" (US-224). 10 colonne (i Pathway attivi) x 10
## righe (Sequenze 9->0). Generato dai dati di GameData, mai disegnato a mano.
##
## ScrollContainer (non VBoxContainer diretto) perche' il contenuto — griglia
## 10x10 + dettaglio + fusione + avanzamento/dono — puo' superare i 360px del
## design: senza scroll la parte bassa finiva fuori pagina (segnalato
## dall'utente su schermo reale). Stesso pattern gia' in uso in
## page_impostazioni.gd: un solo VBoxContainer interno (_vbox), ricreato ad
## ogni aggiorna(), e' l'unico figlio dello ScrollContainer.
##
## FOG OF WAR sulla conoscenza (design-master cap. 5): una cella e' leggibile
## solo se il giocatore la conosce —
##   * la propria colonna, dalle Sequenze 9 fino a quella corrente (le ha
##     vissute),
##   * oppure un flag in KnowledgeStore ("pathway:<id>" o "sequenza:<id>:<n>").
## Il resto e' offuscato, con UNA eccezione: il nome (solo il nome, mai le
## abilita') della Sequenza immediatamente successiva alla propria, sul
## proprio Pathway soltanto ("prossima" - un presagio, non conoscenza
## acquisita: non entra in KnowledgeStore, quindi non si eredita a fine
## partita, US-719).
##
## La Sequenza corrente e' evidenziata e le sue abilita' sono elencate sotto.
## Nessun nome di Pathway/Sequenza hardcoded: solo id e chiavi i18n.

const PaginaLibro := preload("res://scripts/pages/pagina_libro.gd")
const C_NOTO := Color("#b86f50")          # colori della carta (palette Endesga 32)
const C_IGNOTO := Color("#e4a672")
const C_CORRENTE := Color("#a22633")
const C_PROSSIMA := Color("#733e39")

var _stati: Dictionary = {}   # "pid:n" -> "noto" | "ignoto" | "corrente" | "prossima"
var _abilita: Array = []
## Fog of war sui nomi di Sequenza (CLAUDE.md, richiesta utente 2026-09-09).
## Il giocatore puo' conoscere al massimo il nome della Sequenza immediatamente
## successiva alla propria, sul proprio Pathway soltanto: mai le sue abilita'
## o altri dettagli, mai Sequenze piu' lontane. Calcolato al volo da
## Progression, MAI scritto in KnowledgeStore: US-719 (eredita' al personaggio
## successivo, fase 7) eredita solo i flag imparati li', non questa anteprima.
var _prossima_nome: String = ""
## US-708: i Pathway vicini verso cui si puo' fondere. Ogni voce:
## { id, scritto (percorso di fusione non-stub), puo (PathwayChange.puo_cambiare) }.
var _vicini: Array = []
## US-810: esito dell'ultima prepara_pozione()/bevi_pozione() (dal Dictionary
## di ritorno di PotionSystem), mostrato nella sezione avanzamento finche' non
## arriva un'altra azione. NON azzerato in aggiorna(): e' l'ultimo risultato,
## non uno stato ricalcolato dai dati.
var _pozione_stato: Dictionary = {}
## US-810: stato della sezione avanzamento per gli accessor di test (mirror
## di _vicini), ricalcolato ad ogni aggiorna().
var _avanzamento: Dictionary = {}
## US-906: esito dell'ultima ricevi_dono() (dal Dictionary di ritorno di
## BoonSystem.ricevi_boon()), stesso ruolo di _pozione_stato ma per i
## Pathway non_standard. NON azzerato in aggiorna(): e' l'ultimo risultato.
var _dono_stato: Dictionary = {}
var _vbox: VBoxContainer = null
## US-8B73d: la griglia sulla facciata sinistra, la Sequenza corrente, la fusione e l'avanzamento sulla destra (la
## mette li' il libro, book_overlay.gd). La griglia e' girata: una riga per Pathway, le Sequenze da 9 a 0 in colonna,
## cosi' le 10 colonne stanno in una facciata senza scorrere di lato.
var destra := ScrollContainer.new()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and is_instance_valid(destra) and destra.get_parent() == null:
		destra.free()                                # nessun libro l'ha presa: non resta orfana


func aggiorna() -> void:
	for madre in [self, destra]:
		for c in madre.get_children():
			c.queue_free()
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	destra.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_vbox = _colonna(self)
	var colonna_destra: VBoxContainer = _colonna(destra)
	_stati.clear()
	_abilita.clear()
	_vicini.clear()
	_avanzamento.clear()
	_prossima_nome = ""

	var gd: Node = _n("/root/GameData")
	var prog: Node = _n("/root/Progression")
	var kn: Node = _n("/root/KnowledgeStore")
	if gd == null:
		return

	var pathway_ids: Array = gd.call("pathway_ids")
	pathway_ids.sort()
	var mio: String = str(prog.call("pathway")) if prog != null else ""
	var mia_seq: int = int(prog.call("sequence")) if prog != null else 9

	var griglia := GridContainer.new()
	griglia.columns = 11                              # il nome del Pathway e le Sequenze da 9 a 0
	griglia.add_theme_constant_override("h_separation", 2)
	griglia.add_theme_constant_override("v_separation", 2)
	_vbox.add_child(griglia)

	griglia.add_child(_cella_testo("", true))
	for n in range(9, -1, -1):
		griglia.add_child(_cella_testo("S%d" % n))
	for pid in pathway_ids:
		var pw: Dictionary = gd.call("get_pathway", pid)
		var nome_riga := _cella_testo(str(gd.call("tr_data", pw.get("name_i18n", pid))), true)
		if pid == mio:
			nome_riga.add_theme_color_override("font_color", C_CORRENTE)   # la propria riga
		griglia.add_child(nome_riga)
		for n in range(9, -1, -1):
			var stato: String = _stato(pid, n, mio, mia_seq, kn)
			_stati["%s:%d" % [pid, n]] = stato
			griglia.add_child(_cella_cella(stato))
	_sezione_tasti(gd)
	_vbox = colonna_destra

	# --- dettaglio della Sequenza corrente ---
	if prog != null and not mio.is_empty():
		var pw: Dictionary = gd.call("get_pathway", mio)
		var nome_pw: String = str(gd.call("tr_data", pw.get("name_i18n", mio)))
		var sd: Dictionary = prog.call("sequence_data")
		_vbox.add_child(_riga("%s  ·  %s S%d  ·  %s" % [
			nome_pw, tr("BOOK_DIAGRAMMA_SEI_QUI"), mia_seq, _etichetta("tier", str(prog.call("tier")))]))
		for aid in sd.get("abilities", []):
			var ab: Dictionary = gd.call("get_ability", aid)
			var nome: String = str(gd.call("tr_data", ab.get("name_i18n", aid)))
			_abilita.append(nome)
			_vbox.add_child(_riga("· " + nome))

		if mia_seq > 0:
			var prossima: Dictionary = gd.call("get_sequence", "%s_%d" % [mio, mia_seq - 1])
			if not prossima.is_empty():
				_prossima_nome = str(gd.call("tr_data", prossima.get("name_i18n", "")))
				_vbox.add_child(_riga("%s %s" % [tr("BOOK_DIAGRAMMA_PROSSIMA"), _prossima_nome]))

		_sezione_fusione(gd, prog, mio, pw)
		_sezione_avanzamento(gd, prog, mio, pw, sd)


# --- sezione "fondere il Pathway" (US-708) ---------------------------
## Mostra il gruppo del Pathway corrente, i vicini fondibili e, per ognuno, se
## il percorso di fusione e' scritto o "ancora da rivelare" (stub -> fog of
## war, come le celle ignote del diagramma). Se PathwayChange.puo_cambiare e'
## true un'azione conferma il cambio; altrimenti si mostra il motivo.
func _sezione_fusione(gd: Node, _prog: Node, mio: String, pw: Dictionary) -> void:
	var pc: Node = _n("/root/PathwayChange")
	var fe: Node = _n("/root/FusionEngine")
	if pc == null:
		return
	var gruppo: String = str(pw.get("group", ""))
	_vbox.add_child(_riga("%s  %s %s" % [
		tr("BOOK_DIAGRAMMA_FUSIONE_TITOLO"), tr("BOOK_DIAGRAMMA_FUSIONE_GRUPPO"), _etichetta("group", gruppo)]))

	var ids: Array = gd.call("pathway_ids")
	ids.sort()
	for pid in ids:
		if pid == mio:
			continue
		var altro: Dictionary = gd.call("get_pathway", pid)
		if str(altro.get("group", "")) != gruppo:
			continue
		var scritto: bool = fe != null and not (fe.call("percorso", mio, pid) as Dictionary).is_empty()
		var puo: bool = bool(pc.call("puo_cambiare", pid))
		_vicini.append({"id": pid, "scritto": scritto, "puo": puo})

		var h := HBoxContainer.new()
		var l := Label.new()
		l.custom_minimum_size = Vector2(90, 0)       # prende lo spazio che resta e va a capo: mai oltre la piega
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.text = "%s — %s" % [
			str(gd.call("tr_data", altro.get("name_i18n", pid))),
			tr("BOOK_DIAGRAMMA_FUSIONE_SCRITTO") if scritto else tr("BOOK_DIAGRAMMA_FUSIONE_STUB")]
		if not scritto:
			l.modulate = Color(1, 1, 1, 0.4)  # fog of war: inchiostro sbiadito, come le celle ignote
		h.add_child(l)
		if puo:
			var b := Button.new()
			b.text = tr("BOOK_DIAGRAMMA_FUSIONE_CONFERMA")
			b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			b.pressed.connect(fondi.bind(pid))
			h.add_child(b)
		else:
			var m := Label.new()
			m.modulate = Color(1, 1, 1, 0.55)
			m.custom_minimum_size = Vector2(60, 0)
			m.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			m.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			m.text = tr("BOOK_DIAGRAMMA_FUSIONE_TROPPO_PRESTO")
			h.add_child(m)
		_vbox.add_child(h)

	if _vicini.is_empty():
		_vbox.add_child(_riga(tr("BOOK_DIAGRAMMA_FUSIONE_NIENTE")))


## Conferma il cambio verso `nuovo_pathway`. Rigenera la pagina dopo.
## Interrogabile dai test.
func fondi(nuovo_pathway: String) -> Dictionary:
	var pc: Node = _n("/root/PathwayChange")
	if pc == null:
		return {"ok": false, "reason": "no_pathway_change"}
	var res: Dictionary = pc.call("cambia", nuovo_pathway)
	aggiorna()
	return res


func vicini_fondibili() -> Array:
	return _vicini.duplicate(true)


# --- sezione "avanzamento": Prepara/Bevi la pozione (US-810) -----------
## Formula della Sequenza corrente (Progression.sequence_data().potion, gia'
## in `sd`): Caratteristica richiesta, ingredienti posseduti/1, recitazione,
## bottoni Prepara (attivo con Caratteristica + ingredienti >= soglia
## parziale della formula) e Bevi (normale se avanzamento_disponibile(),
## forzato con malus di follia se solo avanzamento_forzabile(), altrimenti
## disabilitato). Stesso stile a righe di _sezione_fusione.
func _sezione_avanzamento(gd: Node, _prog: Node, mio: String, _pw: Dictionary, sd: Dictionary) -> void:
	var boon: Dictionary = sd.get("boon", {})
	if not boon.is_empty():
		_sezione_dono(gd)
		return

	_vbox.add_child(_riga(tr("BOOK_DIAGRAMMA_AVANZAMENTO_TITOLO")))
	if int(_prog.call("sequence")) <= 0:              # 2026-11-17: dalla Sequenza 0 non si va oltre
		_vbox.add_child(_riga(tr("BOOK_DIAGRAMMA_AVANZAMENTO_FINE")))
		return
	var potion: Dictionary = sd.get("potion", {})
	if potion.is_empty():
		_vbox.add_child(_riga(tr("BOOK_DIAGRAMMA_AVANZAMENTO_NIENTE")))
		return

	var ps: Node = _n("/root/PotionSystem")
	var store: Node = _n("/root/CharacteristicStore")
	var inv: Node = _n("/root/Inventory")
	var acting: Node = _n("/root/Acting")
	var found: Node = _n("/root/Foundation")

	var car: Dictionary = gd.call("characteristic_for", mio, int(potion.get("characteristic_sequence", -1)))
	var car_posseduta: bool = store != null and not car.is_empty() \
		and bool(store.call("possiede", str(car.get("id", ""))))
	_vbox.add_child(_riga("%s: %s (%s)" % [
		tr("BOOK_DIAGRAMMA_AVANZAMENTO_CARATTERISTICA"),
		str(gd.call("tr_data", car.get("name_i18n", car.get("id", "")))),
		tr("BOOK_DIAGRAMMA_AVANZAMENTO_POSSEDUTA") if car_posseduta else tr("BOOK_DIAGRAMMA_AVANZAMENTO_MANCANTE")]))

	var richiesti: Array = potion.get("ingredients", [])
	var posseduti: Array = []
	var ingredienti_stato: Array = []
	for iid in richiesti:
		var n: int = int(inv.call("conta", iid)) if inv != null else 0
		if n >= 1:
			posseduti.append(iid)
		var nome: String = str(gd.call("tr_data", (gd.call("get_item", iid) as Dictionary).get("name_i18n", iid)))
		ingredienti_stato.append({"id": iid, "nome": nome, "posseduti": n})
		_vbox.add_child(_riga("· %s  x %d/1" % [nome, n]))

	var recitazione: float = float(acting.call("acting_progress")) if acting != null else 0.0
	_vbox.add_child(_riga("%s: %d%%" % [tr("BOOK_DIAGRAMMA_AVANZAMENTO_RECITAZIONE"), int(round(recitazione * 100))]))

	var formula: Dictionary = gd.call("get_formula", str(potion.get("formula_id", "")))
	var soglia: int = int(formula.get("soglia_parziale", richiesti.size()))
	var parziale: bool = posseduti.size() < richiesti.size()

	var b_prepara := Button.new()
	b_prepara.text = (tr("BOOK_DIAGRAMMA_AVANZAMENTO_PREPARA_PARZIALE") % _testo_penalita(formula)) \
		if parziale else tr("BOOK_DIAGRAMMA_AVANZAMENTO_PREPARA")
	b_prepara.disabled = not (car_posseduta and posseduti.size() >= soglia)
	b_prepara.pressed.connect(prepara_pozione)
	PaginaLibro.a_capo(b_prepara)
	_vbox.add_child(b_prepara)

	var pronta: Dictionary = ps.call("pozione_pronta") if ps != null else {}
	var rs: Node = _n("/root/RitualSystem")
	var rituale: Dictionary = rs.call("rituale_corrente") if rs != null else {}
	if not rituale.is_empty():
		_sezione_rituale(gd, rs, rituale, not pronta.is_empty())
	elif not pronta.is_empty():
		var disponibile: bool = ps != null and bool(ps.call("avanzamento_disponibile"))
		var forzabile: bool = ps != null and bool(ps.call("avanzamento_forzabile"))
		var b_bevi := Button.new()
		PaginaLibro.a_capo(b_bevi)
		if disponibile:
			b_bevi.text = tr("BOOK_DIAGRAMMA_AVANZAMENTO_BEVI")
			b_bevi.pressed.connect(bevi_pozione.bind(false))
		elif forzabile:
			var mult: float = found.call("moltiplicatore_follia") if found != null else 1.0
			var n_follia: int = int(round(float(sd.get("madness_on_force", 0.0)) * mult))
			b_bevi.text = tr("BOOK_DIAGRAMMA_AVANZAMENTO_BEVI_FORZATO") % n_follia
			b_bevi.pressed.connect(bevi_pozione.bind(true))
		else:
			b_bevi.disabled = true
			b_bevi.text = tr("BOOK_DIAGRAMMA_AVANZAMENTO_BEVI")
		_vbox.add_child(b_bevi)

	if not _pozione_stato.is_empty():
		_vbox.add_child(_riga(_esito_testo(_pozione_stato)))

	_avanzamento = {
		"potion": potion.duplicate(true),
		"caratteristica_posseduta": car_posseduta,
		"ingredienti": ingredienti_stato,
		"recitazione": recitazione,
		"prepara_attivo": not b_prepara.disabled,
	}


## US-1305b: dove la Sequenza ha un rituale la pozione si beve li' dentro. Una riga per richiesta (luogo, momento,
## luna, sigilli, sacrifici) con il segno di cosa c'e' gia', e il bottone che lo compie.
func _sezione_rituale(gd: Node, rs: Node, rituale: Dictionary, pozione_pronta: bool) -> void:
	_vbox.add_child(_riga(tr("BOOK_DIAGRAMMA_RITUALE_TITOLO")))
	var tutto: bool = pozione_pronta
	_vbox.add_child(_riga("%s %s" % ["✓" if pozione_pronta else "·", tr("BOOK_DIAGRAMMA_RITUALE_POZIONE")]))
	for r in rs.call("richieste", rituale):
		var ids: Array = (r as Dictionary).get("ids", [r["id"]])
		var nomi: Array = []
		for id in ids:
			nomi.append(_etichetta(str(r["tipo"]), str(id)))
		var testo: String = "%s %s: %s" % ["✓" if bool(r["ok"]) else "·",
			tr("BOOK_DIAGRAMMA_RITUALE_" + str(r["tipo"]).to_upper()), (" " + tr("BOOK_DIAGRAMMA_RITUALE_O") + " ").join(nomi)]
		var costo: String = _etichetta("costo", str((r as Dictionary).get("costo", "")))
		if (r as Dictionary).has("costo") and costo != str(r["costo"]):
			testo += " (%s)" % costo                           # US-1305d: che cosa costa
		_vbox.add_child(_riga(testo))
		if bool((r as Dictionary).get("da_offrire", false)) and not bool(r["ok"]):
			var b_offri := Button.new()                        # la scelta scritta che il giocatore conferma
			b_offri.name = "Offri_" + str(r["id"])
			b_offri.text = tr("BOOK_DIAGRAMMA_RITUALE_OFFRI") if bool(r["pagabile"]) else tr("BOOK_DIAGRAMMA_RITUALE_NON_HAI")
			b_offri.disabled = not bool(r["pagabile"])
			b_offri.pressed.connect(offri_sacrificio.bind(str(r["id"])))
			_vbox.add_child(b_offri)
		tutto = tutto and bool(r["ok"])
	var acting: Node = _n("/root/Acting")
	tutto = tutto and acting != null and bool(acting.call("e_completo"))
	var b := Button.new()
	PaginaLibro.a_capo(b)
	b.name = "CompiRituale"
	b.text = tr("BOOK_DIAGRAMMA_RITUALE_IN_CORSO") if bool(rs.call("in_corso")) else tr("BOOK_DIAGRAMMA_RITUALE_COMPI")
	b.disabled = not tutto or bool(rs.call("in_corso"))
	b.pressed.connect(compi_rituale)
	_vbox.add_child(b)


func offri_sacrificio(id: String) -> bool:
	var rs: Node = _n("/root/RitualSystem")
	var ok: bool = rs != null and bool(rs.call("offri", id))
	aggiorna()
	return ok


## Compie il rituale e chiude il libro: il rituale dura, e intanto Enel si vede (e si puo' colpire).
func compi_rituale() -> Dictionary:
	var rs: Node = _n("/root/RitualSystem")
	var res: Dictionary = rs.call("compi") if rs != null else {"ok": false, "reason": "no_ritual_system"}
	_pozione_stato = res
	var book: Node = _n("/root/Book")
	if bool(res.get("ok", false)) and book != null:
		book.call("chiudi")
	else:
		aggiorna()
	return res


# --- sezione "il Dono": Ricevi il Dono per i Pathway non_standard (US-906) --
## Mostra i requisiti del Boon della Sequenza corrente
## (BoonSystem.requisiti_stato()) con lo stato di ognuno, e un bottone
## "Ricevi il Dono" (BoonSystem.ricevi_boon()) disabilitato finche' non sono
## tutti soddisfatti. Stessa pagina di _sezione_avanzamento (Prepara/Bevi):
## un ramo sul DATO (boon vs potion sulla Sequenza corrente), mai un tipo di
## pagina nuovo (FR-5).
func _sezione_dono(gd: Node) -> void:
	_vbox.add_child(_riga(tr("BOOK_DIAGRAMMA_DONO_TITOLO")))
	var bs: Node = _n("/root/BoonSystem")
	if bs == null:
		_vbox.add_child(_riga(tr("BOOK_DIAGRAMMA_DONO_NIENTE")))
		return

	var requisiti: Array = bs.call("requisiti_stato")
	for req in requisiti:
		_vbox.add_child(_riga(_riga_requisito(gd, req)))

	var puo_ricevere: bool = bool(bs.call("puo_ricevere"))
	var b := Button.new()
	PaginaLibro.a_capo(b)
	b.text = tr("BOOK_DIAGRAMMA_DONO_RICEVI")
	b.disabled = not puo_ricevere
	b.pressed.connect(ricevi_dono)
	_vbox.add_child(b)

	if not _dono_stato.is_empty():
		_vbox.add_child(_riga(_esito_dono_testo(_dono_stato)))

	_avanzamento = {
		"boon": true,
		"requisiti": requisiti,
		"puo_ricevere": puo_ricevere,
	}


## Testo di un requisito del Boon: tipo + descrizione + stato soddisfatto/no.
func _riga_requisito(gd: Node, req: Dictionary) -> String:
	var stato: String = tr("BOOK_DIAGRAMMA_DONO_SODDISFATTO") if bool(req.get("soddisfatto", false)) \
		else tr("BOOK_DIAGRAMMA_DONO_MANCANTE")
	match str(req.get("tipo", "")):
		"quest":
			var q: Dictionary = gd.call("get_quest", str(req.get("quest_id", "")))
			var nome: String = str(gd.call("tr_data", q.get("name_i18n", req.get("quest_id", ""))))
			return "%s %s — %s" % [tr("BOOK_DIAGRAMMA_DONO_QUEST"), nome, stato]
		"comportamento":
			var eventi: Dictionary = gd.call("get_tracked_events")
			var spec: Dictionary = eventi.get(str(req.get("evento", "")), {})
			var desc: String = str(spec.get("descrizione", req.get("evento", "")))
			return "%s %s (%d/%d) — %s" % [tr("BOOK_DIAGRAMMA_DONO_COMPORTAMENTO"), desc,
				int(float(req.get("progresso", 0.0))), int(float(req.get("target", 0.0))), stato]
		"sacrificio":
			return "%s %s — %s" % [tr("BOOK_DIAGRAMMA_DONO_SACRIFICIO"),
				_testo_costo(gd, req.get("costo", {})), stato]
	return stato


func _testo_costo(gd: Node, costo: Dictionary) -> String:
	var tipo: String = str(costo.get("tipo", ""))
	var q: int = int(costo.get("quantita", 0))
	match tipo:
		"oggetto":
			var item: Dictionary = gd.call("get_item", str(costo.get("id", "")))
			return "%s x%d" % [str(gd.call("tr_data", item.get("name_i18n", costo.get("id", "")))), q]
		"caratteristica":
			var car: Dictionary = gd.call("get_characteristic", str(costo.get("id", "")))
			return str(gd.call("tr_data", car.get("name_i18n", costo.get("id", ""))))
		"follia":
			return "%s x%d" % [tr("BOOK_DIAGRAMMA_DONO_SACRIFICIO_FOLLIA"), q]
	return tipo


func _esito_dono_testo(stato: Dictionary) -> String:
	if bool(stato.get("ok", false)):
		return tr("BOOK_DIAGRAMMA_DONO_ESITO_OK")
	var chiavi := {
		"nessun_boon": "BOOK_DIAGRAMMA_DONO_ESITO_NESSUN_BOON",
		"requisiti_mancanti": "BOOK_DIAGRAMMA_DONO_ESITO_REQUISITI_MANCANTI",
		"tribolazione_in_corso": "BOOK_DIAGRAMMA_RITUALE_ESITO_TRIBOLAZIONE",
	}
	var chiave: String = str(chiavi.get(str(stato.get("reason", "")), ""))
	return tr(chiave) if not chiave.is_empty() else str(stato.get("reason", ""))


## Riceve il Dono della Sequenza corrente. Pubblica, interrogabile dai test.
func ricevi_dono() -> Dictionary:
	var bs: Node = _n("/root/BoonSystem")
	if bs == null:
		_dono_stato = {"ok": false, "reason": "no_boon_system"}
		return _dono_stato
	var res: Dictionary = bs.call("ricevi_boon")
	_dono_stato = res
	aggiorna()
	return res


## '_nota'/'_comment' (prefisso '_') sono documentazione interna dei dati,
## mai testo per il giocatore — stessa convenzione gia' usata altrove nei
## file data/ (es. items_doc._comment).
func _testo_penalita(formula: Dictionary) -> String:
	var pen: Dictionary = formula.get("penalita_parziale", {})
	var parti: Array = []
	for k in pen:
		if str(k).begins_with("_"):
			continue
		parti.append("%s %s" % [str(k), str(pen[k])])
	return ", ".join(parti) if not parti.is_empty() else "?"


func _esito_testo(stato: Dictionary) -> String:
	if bool(stato.get("ok", false)):
		return tr("BOOK_DIAGRAMMA_AVANZAMENTO_ESITO_OK")
	var chiavi := {
		"caratteristica_incoerente": "BOOK_DIAGRAMMA_AVANZAMENTO_ESITO_CARATTERISTICA_INCOERENTE",
		"caratteristica_mancante": "BOOK_DIAGRAMMA_AVANZAMENTO_ESITO_CARATTERISTICA_MANCANTE",
		"ingredienti_insufficienti": "BOOK_DIAGRAMMA_AVANZAMENTO_ESITO_INGREDIENTI_INSUFFICIENTI",
		"formula_inesistente": "BOOK_DIAGRAMMA_AVANZAMENTO_ESITO_FORMULA_INESISTENTE",
		"nessuna_pozione": "BOOK_DIAGRAMMA_AVANZAMENTO_ESITO_NESSUNA_POZIONE",
		"serve_il_rituale": "BOOK_DIAGRAMMA_RITUALE_ESITO_SERVE",
		"manca_la_pozione": "BOOK_DIAGRAMMA_RITUALE_ESITO_POZIONE",
		"prerequisiti_mancanti": "BOOK_DIAGRAMMA_RITUALE_ESITO_MANCA",
		"recitazione_incompleta": "BOOK_DIAGRAMMA_RITUALE_ESITO_RECITAZIONE",
		"tribolazione_in_corso": "BOOK_DIAGRAMMA_RITUALE_ESITO_TRIBOLAZIONE",
	}
	var chiave: String = str(chiavi.get(str(stato.get("reason", "")), ""))
	return tr(chiave) if not chiave.is_empty() else str(stato.get("reason", ""))


## Prepara la pozione della Sequenza corrente: PotionSystem.concoct() legge
## solo l'Array di ingredienti passato e consuma la Caratteristica — NON
## tocca l'Inventory (:22-57) — quindi qui, dopo un esito riuscito, si
## rimuove dall'Inventory un'unita' di ciascun ingrediente effettivamente
## posseduto e passato a concoct(). Pubblica, interrogabile dai test.
func prepara_pozione() -> Dictionary:
	var prog: Node = _n("/root/Progression")
	var gd: Node = _n("/root/GameData")
	var ps: Node = _n("/root/PotionSystem")
	var inv: Node = _n("/root/Inventory")
	if prog == null or gd == null or ps == null:
		_pozione_stato = {"ok": false, "reason": "no_potion_system"}
		return _pozione_stato

	var mio: String = str(prog.call("pathway"))
	var sd: Dictionary = prog.call("sequence_data")
	var potion: Dictionary = sd.get("potion", {})
	if potion.is_empty():
		_pozione_stato = {"ok": false, "reason": "nessuna_formula"}
		aggiorna()
		return _pozione_stato

	var car: Dictionary = gd.call("characteristic_for", mio, int(potion.get("characteristic_sequence", -1)))
	var richiesti: Array = potion.get("ingredients", [])
	var posseduti: Array = []
	for iid in richiesti:
		if inv != null and int(inv.call("conta", iid)) >= 1:
			posseduti.append(iid)

	var res: Dictionary = ps.call("concoct", str(potion.get("formula_id", "")), str(car.get("id", "")), posseduti)
	if bool(res.get("ok", false)) and inv != null:
		for iid in posseduti:
			inv.call("rimuovi", iid, 1)
	_pozione_stato = res
	aggiorna()
	return res


## Beve la pozione pronta (forza: avanza comunque con malus se la
## recitazione non e' completa, vedi PotionSystem.bevi). Pubblica,
## interrogabile dai test.
func bevi_pozione(forza: bool = false) -> Dictionary:
	var ps: Node = _n("/root/PotionSystem")
	if ps == null:
		_pozione_stato = {"ok": false, "reason": "no_potion_system"}
		return _pozione_stato
	var res: Dictionary = ps.call("bevi", forza)
	_pozione_stato = res
	aggiorna()
	return res


func avanzamento_stato() -> Dictionary:
	return _avanzamento.duplicate(true)


# --- Interrogabile dai test / UI --------------------------------------

func cella_stato(pathway_id: String, n: int) -> String:
	return str(_stati.get("%s:%d" % [pathway_id, n], "ignoto"))


func abilita_elencate() -> Array:
	return _abilita.duplicate()


func prossima_sequenza_nome() -> String:
	return _prossima_nome


func testo_visibile() -> String:
	return "diagramma"


# --- Interno ----------------------------------------------------------

func _stato(pid: String, n: int, mio: String, mia_seq: int, kn: Node) -> String:
	if pid == mio and n == mia_seq:
		return "corrente"
	if pid == mio and n >= mia_seq:
		return "noto"
	if kn != null and (kn.call("conosce", "pathway:%s" % pid)
			or kn.call("conosce", "sequenza:%s:%d" % [pid, n])):
		return "noto"
	if pid == mio and n == mia_seq - 1:
		return "prossima"
	return "ignoto"


func _cella_cella(stato: String) -> Control:
	var r := ColorRect.new()
	r.custom_minimum_size = Vector2(13, 11)
	match stato:
		"corrente": r.color = C_CORRENTE
		"noto": r.color = C_NOTO
		"prossima": r.color = C_PROSSIMA
		_: r.color = C_IGNOTO
	return r


func _cella_testo(t: String, nome: bool = false) -> Control:
	var l := Label.new()
	l.text = t
	l.custom_minimum_size = Vector2(70 if nome else 13, 11)
	l.clip_text = true
	l.add_theme_font_size_override("font_size", 8)
	return l


func _riga(t: String) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


func _colonna(madre: Node) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	madre.add_child(v)
	return v


func _n(path: String) -> Node:
	return get_node_or_null(path)


## Il nome da mostrare per un id senza file suo (fascia di Sequenza, gruppo di Pathway): data/ui/book.json
## libro.etichette. Senza voce resta l'id.
func _etichetta(tipo: String, id: String) -> String:
	var book: Node = get_node_or_null("/root/Book")
	var gd: Node = get_node_or_null("/root/GameData")
	var e: Dictionary = book.call("config", "etichette", {}) if book != null else {}
	var chiave: String = str(((e.get(tipo, {}) as Dictionary).get(id, {}) as Dictionary).get("name_i18n", id))
	return str(gd.call("tr_data", chiave)) if gd != null else id


## US-8B75c: quali abilita' stanno nei tasti. Una riga per abilita' posseduta, un bottone per tasto: quello acceso
## e' il tasto che la lancia, premerne un altro la sposta li' (scambiandola con quella che c'era).
func _sezione_tasti(gd: Node) -> void:
	var ae: Node = _n("/root/AbilityEngine")
	var p: Node = get_tree().get_first_node_in_group("player")
	var possedute: Array = ae.call("owned_abilities", p) if ae != null and p != null else []
	if possedute.is_empty():
		return
	_vbox.add_child(_riga(tr("BOOK_DIAGRAMMA_TASTI")))
	var nei_tasti: Array = ae.call("hotbar", p)
	for aid in possedute:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 2)
		var l := Label.new()
		l.text = str(gd.call("tr_data", (gd.call("get_ability", aid) as Dictionary).get("name_i18n", aid)))
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.clip_text = true
		h.add_child(l)
		for n in nei_tasti.size():
			var b := Button.new()
			b.name = "Tasto%d" % (n + 1)
			b.text = str(n + 1)
			b.toggle_mode = true
			b.button_pressed = nei_tasti[n] == aid
			b.pressed.connect(func() -> void:
				ae.call("assegna_slot", p, n, aid); aggiorna())
			h.add_child(b)
		_vbox.add_child(h)
