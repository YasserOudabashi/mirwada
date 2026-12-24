extends "res://tests/test_case.gd"
## US-401/402/403 — SynergyEngine: risoluzione dei tag, rivalutazione reattiva,
## effetti modifica_stat e modifica_follia.

const StatsComponent := preload("res://scripts/stats_component.gd")

var _p: Node2D = null


func _se() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("SynergyEngine")


func _ss() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("SynergySources")


func _gd() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("GameData")


func prepara() -> void:
	for vecchio in Engine.get_main_loop().root.get_tree().get_nodes_in_group("player"):
		vecchio.free()
	for a in ["/root/SynergyEngine", "/root/BaseSystem", "/root/PetSystem",
			"/root/TalentSystem", "/root/Inventory", "/root/Equipment"]:
		var n: Node = Engine.get_main_loop().root.get_node_or_null(a)
		if n != null:
			n.call("pulisci")
	if Engine.get_main_loop().root.get_node_or_null("Madness") != null:
		Engine.get_main_loop().root.get_node_or_null("Madness").call("azzera")
	_p = Node2D.new()
	_p.add_to_group("player")
	var st: Node = StatsComponent.new()
	st.name = "StatsComponent"
	st.call("configure_from_balance", 9)
	_p.add_child(st)
	Engine.get_main_loop().root.add_child(_p)


func _fine() -> void:
	if _se() != null:
		_se().call("pulisci")  # azzera override + effetti, non contaminare le altre suite
	if is_instance_valid(_p):
		_p.free()


func _stats() -> Node:
	return _p.get_node("StatsComponent")


func test_synergy_ids_espone_le_sinergie_dei_dati() -> void:
	var ids: Array = _gd().call("synergy_ids")
	assert_true(ids.has("sinergia_crescita_pozione"), "una sinergia di core.json e' elencata")
	assert_true(ids.size() >= 3, "almeno le 3 di riferimento")
	_fine()


func test_richiede_tag_soddisfatti_rende_attiva() -> void:
	# sinergia_crescita_pozione: richiede { crescita: 2, pozione: 2 }
	_se().call("imposta_override_tag", {"crescita": 2, "pozione": 2, "bestia": 1})
	assert_true(_se().call("e_attiva", "sinergia_crescita_pozione"),
		"tag sufficienti -> sinergia attiva")
	assert_true((_se().call("attive") as Array).has("sinergia_crescita_pozione"),
		"e compare in attive()")
	_fine()


func test_richiede_tag_sotto_soglia_non_attiva() -> void:
	_se().call("imposta_override_tag", {"crescita": 2, "pozione": 1})  # pozione 1 < 2
	assert_false(_se().call("e_attiva", "sinergia_crescita_pozione"),
		"un richiede_tag sotto soglia -> non attiva")
	assert_eq(_se().call("tag_mancanti", "sinergia_crescita_pozione"), {"pozione": 1},
		"tag_mancanti dice quanto manca")
	_fine()


func test_esclude_tag_presente_blocca_la_sinergia() -> void:
	# sinergia_studio_sereno: richiede { occulto:1, conoscenza:1 }, esclude { corruzione:1 }
	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1})
	assert_true(_se().call("e_attiva", "sinergia_studio_sereno"), "senza corruzione -> attiva")
	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1, "corruzione": 1})
	assert_false(_se().call("e_attiva", "sinergia_studio_sereno"),
		"un esclude_tag presente -> non attiva")
	_fine()


func test_attive_e_ordinata_e_deterministica() -> void:
	_se().call("imposta_override_tag", {"crescita": 2, "pozione": 2, "occulto": 1, "conoscenza": 1})
	var a: Array = _se().call("attive")
	var b: Array = a.duplicate()
	b.sort()
	assert_eq(a, b, "attive() e' in ordine lessicografico")
	_fine()


func test_rivaluta_emette_solo_sui_cambi_reali() -> void:
	var attivate: Array = []
	var disattivate: Array = []
	_se().connect("sinergia_attivata", func(id: String) -> void: attivate.append(id))
	_se().connect("sinergia_disattivata", func(id: String) -> void: disattivate.append(id))

	_se().call("imposta_override_tag", {"crescita": 2, "pozione": 2})
	_se().call("rivaluta")
	assert_true(attivate.has("sinergia_crescita_pozione"), "prima rivaluta -> attivata")

	attivate.clear()
	_se().call("rivaluta")  # stesso stato
	assert_true(attivate.is_empty(), "stesso stato -> nessun segnale")

	_se().call("imposta_override_tag", {"crescita": 1})
	_se().call("rivaluta")
	assert_true(disattivate.has("sinergia_crescita_pozione"), "tolto un tag -> disattivata")
	_fine()


func test_un_segnale_di_una_fonte_fa_rivalutare() -> void:
	var attivate: Array = []
	_se().connect("sinergia_attivata", func(id: String) -> void: attivate.append(id))
	var bs: Node = Engine.get_main_loop().root.get_node_or_null("BaseSystem")
	var inv: Node = Engine.get_main_loop().root.get_node_or_null("Inventory")
	var ps: Node = Engine.get_main_loop().root.get_node_or_null("PetSystem")
	# giardino (crescita+pozione) + laboratorio (pozione) + capra (crescita) ->
	# crescita 2, pozione 2 -> sinergia_crescita_pozione
	for tipo in ["giardino", "laboratorio"]:
		for item_id in bs.call("costo_prossimo", tipo):
			inv.call("aggiungi", item_id, int(bs.call("costo_prossimo", tipo)[item_id]))
		bs.call("costruisci", tipo)
	ps.call("imposta_pet", "capra_lunare")  # emette pet_impostato -> rivaluta
	assert_true(_se().call("e_attiva", "sinergia_crescita_pozione"),
		"i segnali delle fonti hanno riportato la sinergia attiva senza chiamare rivaluta a mano")
	assert_true(attivate.has("sinergia_crescita_pozione"), "e sinergia_attivata e' stato emesso")
	_fine()


func test_synergy_sources_include_la_fonte_sequenza() -> void:
	var prog: Node = Engine.get_main_loop().root.get_node_or_null("Progression")
	prog.call("configura", "twilight_giant", 9)
	var pf: Dictionary = _ss().call("per_fonte")
	assert_true(pf.has("sequenza"), "per_fonte espone la fonte 'sequenza'")
	var tg_tags: Array = (_gd().call("get_pathway", "twilight_giant") as Dictionary).get("tags", [])
	if not tg_tags.is_empty():
		assert_true((pf["sequenza"] as Dictionary).has(str(tg_tags[0])),
			"i tag del Pathway attivo sono nella fonte sequenza")
	prog.call("configura", "", 9)
	_fine()


func test_modifica_stat_si_applica_e_si_toglie() -> void:
	# sinergia_studio_sereno: modifica_stat spiritualita_max +10% moltiplicativo
	var base: float = _stats().call("get_base", "spiritualita_max")
	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1})
	_se().call("rivaluta")
	assert_almost_eq(_stats().call("get_stat", "spiritualita_max"), base * 1.1,
		"la sinergia attiva alza spiritualita_max del 10% del base")
	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	assert_almost_eq(_stats().call("get_stat", "spiritualita_max"), base,
		"disattivata -> il modificatore synergy:<id> e' tolto")
	_fine()


func test_riapplica_rimette_i_modificatori_dopo_un_load() -> void:
	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1})
	_se().call("rivaluta")
	_stats().call("clear_modifiers")  # simulo un giocatore appena comparso in scena
	assert_false(_stats().call("has_modifier", "synergy:sinergia_studio_sereno"), "modificatore perso")
	_se().call("riapplica")
	assert_true(_stats().call("has_modifier", "synergy:sinergia_studio_sereno"),
		"riapplica() rimette i modificatori delle sinergie attive")
	_fine()


func test_modifica_follia_versa_il_delta_al_minuto_in_madness() -> void:
	var m: Node = Engine.get_main_loop().root.get_node_or_null("Madness")
	# anti_ordine_disordine: modifica_follia delta_al_minuto 0.5 (una anti-sinergia
	# soddisfatta accelera la follia)
	_se().call("imposta_override_tag", {"ordine": 2, "disordine": 2})
	_se().call("rivaluta")
	assert_true(_se().call("e_attiva", "anti_ordine_disordine"), "l'anti-sinergia e' soddisfatta")
	var prima: float = m.call("valore")
	_se().call("_process", 60.0)  # un minuto simulato
	assert_almost_eq(m.call("valore"), prima + 0.5,
		"la follia e' salita del delta_al_minuto in un minuto", 0.05)
	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	var dopo_stop: float = m.call("valore")
	_se().call("_process", 60.0)
	assert_almost_eq(m.call("valore"), dopo_stop, "disattivata -> non versa piu' nulla")
	_fine()


func test_modifica_qualita_crafting_alza_la_qualita_delle_pozioni() -> void:
	var ps: Node = Engine.get_main_loop().root.get_node_or_null("PotionSystem")
	var inv: Node = Engine.get_main_loop().root.get_node_or_null("Inventory")
	var gd := _gd()
	var ric: Dictionary = gd.call("get_recipe", "ric_cura_minore")  # qualita_base "pura"
	for ing in ric.get("ingredienti", {}):
		inv.call("aggiungi", ing, int(ric["ingredienti"][ing]))
	var senza: Dictionary = ps.call("prepara", "ric_cura_minore")
	assert_eq(str(senza.get("qualita")), "pura", "senza sinergia: qualita' di base")

	# sinergia_crescita_pozione: modifica_qualita_crafting pozioni delta 1
	_se().call("imposta_override_tag", {"crescita": 2, "pozione": 2})
	_se().call("rivaluta")
	for ing in ric.get("ingredienti", {}):
		inv.call("aggiungi", ing, int(ric["ingredienti"][ing]))
	var con: Dictionary = ps.call("prepara", "ric_cura_minore")
	assert_eq(str(con.get("qualita")), "eccelsa", "la sinergia alza di un passo -> eccelsa")
	_fine()


func test_sblocca_ricetta_impara_e_resta_nota() -> void:
	var ps: Node = Engine.get_main_loop().root.get_node_or_null("PotionSystem")
	var kn: Node = Engine.get_main_loop().root.get_node_or_null("KnowledgeStore")
	if kn != null:
		kn.call("dimentica_tutto")
	assert_false(ps.call("ricetta_nota", "ric_cura_maggiore"), "prima: non nota")
	# sinergia_ricettario_condiviso: sblocca_ricetta ric_cura_maggiore
	_se().call("imposta_override_tag", {"conoscenza": 1, "crescita": 1})
	_se().call("rivaluta")
	assert_true(ps.call("ricetta_nota", "ric_cura_maggiore"), "attivata -> nota")
	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	assert_true(ps.call("ricetta_nota", "ric_cura_maggiore"),
		"disattivata -> resta nota (imparare non si dimentica)")
	_fine()


func test_modifica_primitiva_altera_il_parametro_prima_dell_handler() -> void:
	var ae: Node = Engine.get_main_loop().root.get_node_or_null("AbilityEngine")
	# tg_crepuscolo indebolisce un nemico: senza un bersaglio davanti non parte
	var n := Node2D.new()
	n.add_to_group("nemici")
	n.position = Vector2(20, 0)
	var sn: Node = StatsComponent.new()
	sn.name = "StatsComponent"
	sn.call("configure_from_balance", 9)
	n.add_child(sn)
	Engine.get_main_loop().root.add_child(n)
	# execute_stored: esegue le primitive senza il controllo di possesso, e
	# passa comunque da _esegui_primitive (dove vive l'hook US-405).
	var senza: Dictionary = ae.call("execute_stored", "tg_crepuscolo", _p)
	var r_senza := 0.0
	for e in (senza["effects"] as Array):
		if str((e as Dictionary).get("tipo")) == "decay":
			r_senza = float((e as Dictionary).get("raggio", 0.0))
	assert_almost_eq(r_senza, 7.0 * 32, "senza sinergia: raggio base del decay (tg_crepuscolo), 7 caselle")

	# sinergia_marea_crepuscolare: modifica_primitiva decay.raggio +2 caselle
	_se().call("imposta_override_tag", {"crescita": 1, "bestia": 1})
	_se().call("rivaluta")
	var con: Dictionary = ae.call("execute_stored", "tg_crepuscolo", _p)
	var r_con := 0.0
	for e in (con["effects"] as Array):
		if str((e as Dictionary).get("tipo")) == "decay":
			r_con = float((e as Dictionary).get("raggio", 0.0))
	assert_almost_eq(r_con, 9.0 * 32, "con la sinergia: 7 + 2 = 9 caselle")

	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	assert_true(float(_gd().call("get_ability", "tg_crepuscolo").get("primitive", [{}])[0].get("raggio", 0)) == 7.0,
		"i DATI dell'abilita' non sono stati toccati (la copia)")
	n.free()
	_fine()


func test_conflitto_cumulativo_le_modifica_stat_si_sommano() -> void:
	var base: float = _stats().call("get_base", "spiritualita_max")
	# studio_sereno (+10%) + meditazione_profonda (+5%) sulla stessa stat
	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1, "notte": 1})
	_se().call("rivaluta")
	assert_true(_se().call("e_attiva", "sinergia_studio_sereno") and _se().call("e_attiva", "sinergia_meditazione_profonda"),
		"entrambe attive")
	assert_almost_eq(_stats().call("get_stat", "spiritualita_max"), base * 1.15,
		"i due modificatori synergy:<id> si sommano (+10% +5% = +15%)")
	_fine()


func test_conflitto_esclusivo_vince_la_priorita_piu_alta() -> void:
	var ps: Node = Engine.get_main_loop().root.get_node_or_null("PotionSystem")
	var inv: Node = Engine.get_main_loop().root.get_node_or_null("Inventory")
	var ric: Dictionary = _gd().call("get_recipe", "ric_cura_minore")  # "pura" (idx 2)
	# crescita_pozione (delta 1, pri 0) + maestria_alchemica (delta 2, pri 10),
	# stessa categoria "pozioni" -> vince maestria (pri 10) -> +2 non +3
	_se().call("imposta_override_tag", {"crescita": 2, "pozione": 2, "scienza": 1})
	_se().call("rivaluta")
	assert_eq(_se().call("bonus_qualita", "pozioni"), 2,
		"esclusivo: vince il delta della priorita' piu' alta, non la somma")
	for ing in ric.get("ingredienti", {}):
		inv.call("aggiungi", ing, int(ric["ingredienti"][ing]))
	# pura (2) + 2 -> clamp a eccelsa (3), la scala e' scarsa/instabile/pura/eccelsa
	assert_eq(str(ps.call("prepara", "ric_cura_minore").get("qualita")), "eccelsa",
		"la pozione sale del solo bonus vincente")

	var sp: Dictionary = _se().call("spiega", "sinergia_crescita_pozione")
	assert_false(bool(sp["applicato"]), "spiega: crescita_pozione non e' applicata")
	assert_eq(str(sp["sovrascritta_da"]), "sinergia_maestria_alchemica",
		"spiega: sovrascritta dalla sinergia a priorita' piu' alta")
	_fine()


func test_anti_sinergia_neutralizza_la_gemella_e_applica_il_malus() -> void:
	var base: float = _stats().call("get_base", "spiritualita_max")
	# meditazione_profonda (modifica_stat spiritualita_max +5%) da sola
	_se().call("imposta_override_tag", {"occulto": 1, "notte": 1})
	_se().call("rivaluta")
	assert_true(_se().call("e_attiva", "sinergia_meditazione_profonda"), "gemella attiva da sola")
	assert_almost_eq(_stats().call("get_stat", "spiritualita_max"), base * 1.05, "e applica il +5%")

	# aggiungo i tag dell'anti-sinergia (guerra 2 + occulto gia' c'e')
	_se().call("imposta_override_tag", {"occulto": 1, "notte": 1, "guerra": 2})
	_se().call("rivaluta")
	assert_true((_se().call("soddisfatte") as Array).has("sinergia_meditazione_profonda"),
		"la gemella e' ancora SODDISFATTA")
	assert_false(_se().call("e_attiva", "sinergia_meditazione_profonda"),
		"ma NON attiva: neutralizzata dall'anti-sinergia")
	assert_true(_se().call("e_attiva", "anti_furia_e_calma"), "l'anti-sinergia e' attiva")
	assert_almost_eq(_stats().call("get_stat", "spiritualita_max"), base,
		"il +5% della gemella e' stato tolto")

	var sp: Dictionary = _se().call("spiega", "sinergia_meditazione_profonda")
	assert_eq(str(sp["sovrascritta_da"]), "anti_furia_e_calma", "spiega: neutralizzata dall'anti")

	# tolgo un tag dell'anti -> la gemella torna
	_se().call("imposta_override_tag", {"occulto": 1, "notte": 1, "guerra": 1})
	_se().call("rivaluta")
	assert_true(_se().call("e_attiva", "sinergia_meditazione_profonda"),
		"tolto un tag dell'anti -> la gemella torna attiva")
	_fine()


func test_registro_viste_semina_le_visibili_e_ricorda_le_attivate() -> void:
	_se().call("rivaluta")  # nessun tag -> niente attivo, ma le 'visibile' si seminano
	assert_true((_se().call("viste") as Array).has("sinergia_crescita_pozione"),
		"una sinergia 'visibile' e' nel registro dall'inizio")
	assert_false((_se().call("viste") as Array).has("sinergia_studio_sereno"),
		"una 'nascosta' non ancora attivata non e' vista")

	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1})
	_se().call("rivaluta")
	assert_true((_se().call("viste") as Array).has("sinergia_studio_sereno"),
		"attivata una volta -> vista per sempre")
	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	assert_true((_se().call("viste") as Array).has("sinergia_studio_sereno"),
		"resta vista anche dopo la disattivazione")
	_fine()


func test_impara_sinergia_da_fonte_lore() -> void:
	assert_true(_se().call("impara_sinergia", "anti_ordine_disordine"), "id valido")
	assert_true((_se().call("viste") as Array).has("anti_ordine_disordine"), "ora e' vista")
	assert_false(_se().call("impara_sinergia", "sinergia_che_non_esiste"), "id ignoto -> false")
	_fine()


func test_round_trip_del_save_solo_le_viste() -> void:
	var s: Node = Engine.get_main_loop().root.get_node_or_null("SaveSystem")
	var SLOT := 950
	if s.esiste(SLOT):
		s.cancella(SLOT)
	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1})
	_se().call("rivaluta")  # attiva (e vede) sinergia_studio_sereno
	var snap: Dictionary = {"nome_personaggio": "Enel", "sinergie": _se().call("per_salvataggio")}
	s.salva(SLOT, snap)
	_se().call("pulisci")
	assert_true((_se().call("viste") as Array).is_empty(), "registro azzerato")

	var caricato: Dictionary = s.carica(SLOT)
	_se().call("da_salvataggio", (caricato["dati"] as Dictionary)["sinergie"])
	assert_true((_se().call("viste") as Array).has("sinergia_studio_sereno"),
		"la sinergia vista e' tornata dal save")
	assert_false((_se().call("attive") as Array).has("sinergia_studio_sereno"),
		"le ATTIVE non si leggono dal save: senza i suoi tag, la sinergia salvata non e' attiva")
	s.cancella(SLOT)
	_fine()


func test_migrazione_da_v19_aggiunge_il_registro_vuoto() -> void:
	var s: Node = Engine.get_main_loop().root.get_node_or_null("SaveSystem")
	var SLOT := 951
	if s.esiste(SLOT):
		s.cancella(SLOT)
	DirAccess.make_dir_recursive_absolute("user://saves")
	var f := FileAccess.open("user://saves/slot_%d.json" % SLOT, FileAccess.WRITE)
	f.store_string('{"schema_version": 19, "nome_personaggio": "v19", "posizione": [0,0], "statistiche": {}}')
	f.close()
	var c: Dictionary = s.carica(SLOT)
	assert_true(c["ok"] and c["migrato"], "migrazione applicata")
	assert_eq((c["dati"] as Dictionary)["sinergie"], {"viste": []}, "campo sinergie vuoto")
	s.cancella(SLOT)
	_fine()


func _stato_by_id() -> Dictionary:
	var out: Dictionary = {}
	for r in _se().call("stato_registro"):
		out[str((r as Dictionary)["id"])] = r
	return out


func test_stato_registro_classifica_i_quattro_stati() -> void:
	# US-409: crescita_pozione e' 'visibile', maestria_alchemica 'nascosta'.
	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	var reg: Dictionary = _stato_by_id()
	assert_eq(str((reg.get("sinergia_crescita_pozione", {}) as Dictionary).get("stato")), "visibile",
		"visibile ma non attiva -> 'visibile'")
	assert_true((reg["sinergia_crescita_pozione"]["tag_mancanti"] as Dictionary).has("crescita"),
		"la voce 'visibile' porta i tag mancanti")
	assert_false(reg.has("sinergia_maestria_alchemica"),
		"una 'nascosta' mai vista -> 'ignota', assente dal registro")

	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1})
	_se().call("rivaluta")
	reg = _stato_by_id()
	assert_eq(str(reg["sinergia_studio_sereno"]["stato"]), "attiva", "tag soddisfatti -> 'attiva'")

	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	reg = _stato_by_id()
	assert_eq(str(reg["sinergia_studio_sereno"]["stato"]), "vista",
		"gia' attivata una volta, ora non piu' -> 'vista'")
	assert_eq(reg["sinergia_studio_sereno"]["tag_mancanti"], {}, "la voce 'vista' non mostra i tag")
	_fine()


func test_contatore_sale_attivando_una_nascosta() -> void:
	var totali_syn: int = (_gd().call("synergy_ids") as Array).size()
	var c0: Vector2i = _se().call("contatore")
	assert_true(c0.y >= 20 and c0.y < totali_syn,
		"il totale scopribile esclude le sinergie irraggiungibili (gruppi differiti)")
	var vis0: int = c0.x

	_se().call("imposta_override_tag", {"occulto": 1, "conoscenza": 1})
	_se().call("rivaluta")  # attiva sinergia_studio_sereno (nascosta) -> entra in _viste
	assert_eq((_se().call("contatore") as Vector2i).x, vis0 + 1, "attivata una nascosta -> scoperte +1")
	assert_eq((_se().call("contatore") as Vector2i).y, c0.y, "il totale non cambia")
	_fine()


func test_batch2_forgia_arcana_vince_il_conflitto_esclusivo_col_batch1() -> void:
	# sinergia_fucina_ispirata (batch 1, forgia +1, pri 0) vs sinergia_forgia_arcana
	# (batch 2, forgia +2, pri 15): stessa categoria -> vince la priorita' piu' alta.
	_se().call("imposta_override_tag", {"rituale": 1, "invenzione": 1, "crafting": 1, "scienza": 1})
	_se().call("rivaluta")
	assert_true(_se().call("e_attiva", "sinergia_fucina_ispirata") and _se().call("e_attiva", "sinergia_forgia_arcana"),
		"entrambe le sinergie forgia sono attive")
	assert_eq(_se().call("bonus_qualita", "forgia"), 2, "vince il delta della priorita' 15, non la somma")
	assert_eq(str((_se().call("spiega", "sinergia_fucina_ispirata") as Dictionary)["sovrascritta_da"]),
		"sinergia_forgia_arcana", "spiega() indica chi ha vinto")
	_fine()


func test_batch2_alchimia_bestiale_vince_su_crescita_pozione() -> void:
	_se().call("imposta_override_tag", {"bestia": 1, "crescita": 2, "pozione": 2})
	_se().call("rivaluta")
	assert_true(_se().call("e_attiva", "sinergia_crescita_pozione") and _se().call("e_attiva", "sinergia_alchimia_bestiale"),
		"crescita_pozione (pri 0) e alchimia_bestiale (pri 5) attive, maestria no (manca scienza)")
	assert_eq(_se().call("bonus_qualita", "pozioni"), 2, "vince alchimia_bestiale (pri 5)")
	_fine()


func test_batch2_occhio_del_ladro_alza_l_evasione() -> void:
	var base: float = _stats().call("get_base", "evasione")
	_se().call("imposta_override_tag", {"furto": 1, "divinazione": 1})
	_se().call("rivaluta")
	assert_almost_eq(_stats().call("get_stat", "evasione"), base + 5.0, "modifica_stat evasione +5")
	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	assert_almost_eq(_stats().call("get_stat", "evasione"), base, "disattivata -> torna")
	_fine()


func test_batch4_sinergie_dei_pathway_di_fase_5() -> void:
	# US-521: le sinergie che nascono coi Pathway nuovi si attivano coi loro tag.
	_se().call("imposta_override_tag", {"pozione": 1, "rituale": 1})
	_se().call("rivaluta")
	assert_true(_se().call("e_attiva", "sinergia_distilleria_rituale"),
		"pozione (Moon via sequenza) + rituale (stanza) -> distilleria_rituale attiva")
	assert_eq(_se().call("bonus_qualita", "pozioni"), 1, "e alza la qualita' delle pozioni di 1")

	_se().call("imposta_override_tag", {"conoscenza": 2})
	_se().call("rivaluta")
	assert_true(_se().call("e_attiva", "sinergia_biblioteca_vivente"),
		"conoscenza 2 (Hermit + biblioteca) -> biblioteca_vivente attiva")
	_fine()


func test_batch2_sapienza_curativa_alza_gli_hp_max() -> void:
	var base: float = _stats().call("get_base", "hp_max")
	_se().call("imposta_override_tag", {"guarigione": 1, "conoscenza": 1})
	_se().call("rivaluta")
	assert_almost_eq(_stats().call("get_stat", "hp_max"), base * 1.08, "modifica_stat hp_max +8%")
	_fine()


func test_sinergia_colpo_del_caso_e_scritta_e_si_esegue() -> void:
	# US-412: l'abilita' che sinergia_inganno_probabilita promette (stub tolto).
	var ae: Node = Engine.get_main_loop().root.get_node_or_null("AbilityEngine")
	assert_false((_gd().call("get_ability", "sinergia_colpo_del_caso") as Dictionary).is_empty(),
		"l'abilita' della sinergia firma e' nel registro di GameData")
	_stats().call("configure_from_balance", 0)  # sequenza forte -> spiritualita piena
	assert_true(ae.call("grant_permanente", "sinergia_colpo_del_caso"), "concessa al player")
	var r: Dictionary = ae.call("execute", "sinergia_colpo_del_caso", _p)
	assert_true(bool(r["ok"]), "execute riesce")
	assert_true((r["warnings"] as PackedStringArray).is_empty(),
		"nessun warning di primitiva: tutte dal registro chiuso")
	assert_eq((r["effects"] as Array).size(), 2, "i due buff_stat sono applicati")
	ae.call("revoca_permanente", "sinergia_colpo_del_caso")
	_fine()


func test_aggiungi_abilita_concede_e_revoca() -> void:
	var ae: Node = Engine.get_main_loop().root.get_node_or_null("AbilityEngine")
	# sinergia_istinto_bestiale: aggiungi_abilita mother_dominio_druidico
	assert_false(ae.call("is_granted", _p, "mother_dominio_druidico"), "prima: non prestata")
	_se().call("imposta_override_tag", {"bestia": 1, "guerra": 1})
	_se().call("rivaluta")
	assert_true(ae.call("is_granted", _p, "mother_dominio_druidico"),
		"sinergia attiva -> abilita' prestata permanentemente")
	_se().call("imposta_override_tag", {})
	_se().call("rivaluta")
	assert_false(ae.call("is_granted", _p, "mother_dominio_druidico"),
		"sinergia spenta -> abilita' revocata")
	_fine()
