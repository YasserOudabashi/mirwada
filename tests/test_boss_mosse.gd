extends "res://tests/test_case.gd"
## US-1508 — Le mosse dei boss sono dati (balance.json boss.<id>.mosse): la zona si vede a terra e colpisce chi e' dentro
## all'evento "colpo", la schivata la attraversa, mai la stessa mossa due volte, le mosse si sbloccano con le fasi.

const Zona := preload("res://scripts/boss_zona.gd")

func _root() -> Node: return Engine.get_main_loop().root
func _gd() -> Node: return _root().get_node("GameData")

var _madre: Node2D = null
var _player: Node2D = null


func _boss(id: String, tipo: String, a: Vector2 = Vector2(60, 0)) -> Node:
	_madre = Node2D.new()
	_root().add_child(_madre)
	_player = Node2D.new()
	_player.add_to_group("player")
	_player.position = a
	var hb: Area2D = preload("res://scripts/hurtbox.gd").new()
	hb.name = "Hurtbox"
	_player.add_child(hb)
	_madre.add_child(_player)
	var e: Node2D = preload("res://scenes/enemy.tscn").instantiate()
	e.set("tipo", tipo)
	preload("res://scripts/boss.gd").monta(e, {"boss": id})
	_madre.add_child(e)
	e.get_node("StatsComponent").call("configure_from_balance", 7)
	var b: Node = e.get_node("Boss")
	b.set("_player", _player)
	b.call("_physics_process", 0.0)
	return b


func _fine() -> void:
	for g in _root().get_tree().get_nodes_in_group("gregari"):
		g.free()
	_madre.free()


func _con_mosse() -> Array:
	var out: Array = []
	var d: Dictionary = _gd().call("get_balance", "boss")
	for id in d:
		if not str(id).begins_with("_") and not ((d[id] as Dictionary).get("mosse", []) as Array).is_empty():
			out.append(id)
	return out


func test_ogni_mossa_parte_e_ogni_boss_ha_la_sua_figura() -> void:
	for id in _con_mosse():
		var b: Node = _boss(id, "scaricatore_ubriaco")
		var e: Node = b.get_parent()
		assert_eq(str(e.get("figura")), "boss_" + id, "%s ha i suoi fogli" % id)
		b.call("_chiudi")
		var m: Node = b.get("mosse")
		assert_true(m != null, "%s ha le sue mosse" % id)
		for mossa in (b.get("dati") as Dictionary)["mosse"]:
			m.call("comincia", mossa)
			assert_eq(str(e.call("stato")), "MOSSA", "%s fa %s" % [id, mossa["id"]])
			assert_eq(str(e.get_node("AnimationMachine").call("stato_corrente")), str(mossa["anim"]), "con la sua animazione")
			e.emit_signal("mossa_evento", "colpo")
			e.emit_signal("mossa_finita")
			assert_eq(str(e.call("stato")), "RECUPERO", "e poi resta scoperto")
			assert_true((m.get("corrente") as Dictionary).is_empty(), "la mossa e' chiusa")
		_fine()


func test_nessuna_mossa_e_in_comune_fra_due_boss() -> void:
	var viste: Dictionary = {}
	var d: Dictionary = _gd().call("get_balance", "boss")
	for id in _con_mosse():
		for m in (d[id] as Dictionary)["mosse"]:
			assert_false(viste.has(m["id"]), "%s ce l'ha solo %s" % [m["id"], id])
			viste[m["id"]] = id


func test_le_mosse_si_sbloccano_e_non_si_ripetono() -> void:
	var b: Node = _boss("re_dei_ratti", "scaricatore_ubriaco", Vector2(100, 0))
	b.call("_chiudi")
	var m: Node = b.get("mosse")
	var ids := func() -> Array: return (m.call("possibili") as Array).map(func(x): return str(x["id"]))
	assert_false((ids.call() as Array).has("scucitura"), "la scucitura e' dell'ultima fase")
	b.set("fase", 2)
	assert_true((ids.call() as Array).has("scucitura"), "e li' si puo' fare")
	m.set("_ultima", "imbastitura")
	assert_false((ids.call() as Array).has("imbastitura"), "mai la stessa due volte di fila")
	_fine()


func test_la_zona_colpisce_chi_e_dentro_una_volta() -> void:
	var b: Node = _boss("re_dei_ratti", "scaricatore_ubriaco", Vector2(20, 0))
	var colpi: Array = []
	_player.get_node("Hurtbox").colpito.connect(func(d: float, _s: float, _da: Node, _t: String) -> void: colpi.append(d))
	var z: Node2D = Zona.new()
	z.set("z", {"forma": "linea", "lunga": 60, "larga": 10})
	z.set("attesa", 0.2)
	z.set("dura", 0.2)
	z.set("danno", 9.0)
	z.set("bersaglio", _player)
	z.set("boss", b.get_parent())
	_madre.add_child(z)
	z.call("_physics_process", 0.1)
	assert_eq(colpi.size(), 0, "durante il segnale non colpisce")
	z.call("_physics_process", 0.11)
	z.call("_physics_process", 0.05)
	assert_eq(colpi.size(), 1, "poi una volta sola")
	assert_false(bool(z.call("dentro", Vector2(20, 9))), "di lato si e' fuori")
	assert_false(bool(z.call("dentro", Vector2(-5, 0))), "e dietro anche")
	_fine()


func test_la_schivata_attraversa_l_onda() -> void:
	var b: Node = _boss("re_dei_ratti", "scaricatore_ubriaco", Vector2(30, 0))
	var colpi: Array = []
	var hb: Node = _player.get_node("Hurtbox")
	hb.colpito.connect(func(d: float, _s: float, _da: Node, _t: String) -> void: colpi.append(d))
	var z: Node2D = Zona.new()
	z.set("z", {"forma": "anello", "raggio": 60, "spesso": 10})
	z.set("attesa", 0.0)
	z.set("dura", 0.6)
	z.set("danno", 9.0)
	z.set("bersaglio", _player)
	_madre.add_child(z)
	hb.set("_invulnerabile", true)
	for i in 8:
		z.call("_physics_process", 0.05)
	hb.set("_invulnerabile", false)
	assert_eq(colpi.size(), 0, "in schivata l'onda passa oltre")
	z.call("_physics_process", 0.05)
	assert_eq(colpi.size(), 0, "e dopo e' gia' piu' lontana")
	assert_true(b != null, "")
	_fine()


func test_il_salto_va_dove_si_e_accesa_la_zona() -> void:
	var b: Node = _boss("re_dei_ratti", "scaricatore_ubriaco", Vector2(80, 0))
	b.call("_chiudi")
	var m: Node = b.get("mosse")
	var salto: Dictionary = {"id": "x", "anim": "scucitura", "salto": "giocatore", "zone": [{"forma": "cerchio", "raggio": 20, "dove": "giocatore"}]}
	m.call("comincia", salto)
	_player.global_position = Vector2(-60, 30)                            # si e' spostato dopo il segnale
	b.get_parent().emit_signal("mossa_evento", "colpo")
	assert_almost_eq(b.get_parent().global_position.distance_to(Vector2(80, 0)), 0.0, "ricompare dov'era il segnale", 0.5)
	_fine()


func test_una_fase_puo_cambiare_fogli_aprirsi_con_una_mossa_e_lasciare_qualcosa() -> void:
	var b: Node = _boss("gigante_sul_trono", "colosso_arrugginito", Vector2(120, 0))
	var e: Node = b.get_parent()
	var am: Node = e.get_node("AnimationMachine")
	am.call("riproduci", "idle", "left")
	assert_eq(str(am.get("animation")), "siede", "da fermo sta seduto, e il trono non gira")
	b.call("_chiudi")
	assert_true(bool((e.get("_cfg") as Dictionary)["fermo"]), "seduto non insegue nessuno")
	var st: Node = e.get_node("StatsComponent")
	st.set("hp", st.get_stat("hp_max") * 0.45)
	assert_eq(int(b.get("fase")), 2, "a meta' vita")
	assert_false(bool((e.get("_cfg") as Dictionary)["fermo"]), "si alza e cammina")
	assert_eq(str((b.get("mosse") as Node).get("prossima")), "si_alza", "la fase si apre con la sua mossa")
	var troni: Array = _root().get_tree().get_nodes_in_group("lasciti")
	assert_eq(troni.size(), 1, "il trono resta vuoto dov'era")
	assert_almost_eq((troni[0] as Node2D).global_position.distance_to((e as Node2D).global_position), 1.0, "sotto di lui", 0.1)
	am.call("riproduci", "idle", "left")
	assert_eq(str(am.get("animation")), "idle_left", "in piedi guarda dove vuole")
	var m: Node = b.get("mosse")
	m.set("prossima", "")
	var ids: Array = (m.call("possibili") as Array).map(func(x): return str(x["id"]))
	assert_false(ids.has("si_alza"), "la mossa di apertura non si ripete a caso")
	assert_false(ids.has("manata"), "e quelle da seduto sono finite")
	_fine()
