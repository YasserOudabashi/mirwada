extends "res://tests/test_case.gd"
## US-1507 — ogni nemico dove dice la sua storia (data/world/nemici_sparsi.json, scripts/world/nemici_sparsi.gd).

const Sparsi := preload("res://scripts/world/nemici_sparsi.gd")
const LATO := 16


func _gd() -> Node:
	return Engine.get_main_loop().root.get_node("GameData")


func _mondo() -> Node2D:
	var m: Node2D = preload("res://scripts/world/mondo.gd").new()
	assert_true(m.call("carica"), "mondo caricato")
	return m


func _sparsi(m: Node2D) -> Node:
	var s: Node = Sparsi.new()
	s.set("_mondo", m)
	s.call("_prepara_luoghi")
	return s


func test_ogni_regione_ha_almeno_tre_tipi() -> void:
	for z in (_gd().call("get_nemici_sparsi") as Dictionary)["zone"]:
		var tipi: Dictionary = {}
		for g in z["gruppi"]:
			for c in g["chi"]:
				tipi[c[0]] = true
		assert_true(tipi.size() >= 3, "%s: %d tipi" % [z["zona"], tipi.size()])


## Le zone si popolano davvero, coi loro nemici, sempre allo stesso modo, mai nei muri o vicino alla partenza.
func test_i_blocchi_hanno_i_nemici_della_loro_regione() -> void:
	var m: Node2D = _mondo()
	var s: Node = _sparsi(m)
	for z in (_gd().call("get_nemici_sparsi") as Dictionary)["zone"]:
		var rid: String = str(z["zona"])
		var amm: Dictionary = {}
		for g in z["gruppi"]:
			for c in g["chi"]:
				amm[c[0]] = true
		var r: Array = m.dati["riquadri"][rid]
		var blocchi: int = 0
		var gruppi: int = 0
		for by in range(int(r[1]) / LATO, int(r[3]) / LATO):
			for bx in range(int(r[0]) / LATO, int(r[2]) / LATO):
				var b := Vector2i(bx, by)
				if str(s.call("_zona", b * LATO + Vector2i(8, 8), "superficie")) != rid:
					continue
				blocchi += 1
				var lista: Array = s.call("previsti", b, "notte_fonda")
				var miei: Array = lista.filter(func(n): return str(n["chiave"]).begins_with("superficie"))
				gruppi += 1 if not miei.is_empty() else 0
				for n in miei:
					assert_true(amm.has(n["tipo"]), "%s in %s" % [n["tipo"], rid])
					var c: Vector2i = n["cella"]
					assert_true(not m.call("bloccata", c.x, c.y), "%s non sta in un muro" % n["tipo"])
		assert_true(gruppi >= maxi(3, blocchi / 14), "%s: %d gruppi in %d blocchi" % [rid, gruppi, blocchi])
	var b0 := Vector2i(1000 / LATO, 320 / LATO)
	assert_eq(str(s.call("previsti", b0, "notte_fonda")), str(s.call("previsti", b0, "notte_fonda")), "sempre gli stessi")
	s.free()
	m.free()


## I gruppi dei luoghi trovano posto (di notte o di giorno) e chi muore non torna lo stesso giorno.
func test_i_luoghi_hanno_i_loro_nemici() -> void:
	var m: Node2D = _mondo()
	var s: Node = _sparsi(m)
	var trovati: Dictionary = {}
	for livello in (s.get("_per_blocco") as Dictionary):
		if livello != "superficie":
			continue
		for b in s.get("_per_blocco")[livello]:
			for mom in ["notte_fonda", "mezzogiorno"]:
				for n in s.call("previsti", b, mom):
					if str(n["chiave"]).begins_with("luogo"):
						trovati[int(str(n["chiave"]).get_slice(":", 1))] = true
	var luoghi: Array = (_gd().call("get_nemici_sparsi") as Dictionary)["luoghi"]
	for i in luoghi.size():
		assert_true(trovati.has(i), "%s: %s" % [luoghi[i]["luogo"], str(luoghi[i]["chi"])])
	s.free()
	m.free()


func test_chi_muore_non_torna_subito() -> void:
	var m: Node2D = _mondo()
	Engine.get_main_loop().root.add_child(m)
	var s: Node = m.get_node("NemiciSparsi")
	var c: Array = m.dati["luoghi"]["campo_di_battaglia"]
	m.call("segui", Vector2(float(c[0]) * m.tile, float(c[1]) * m.tile))
	var prima: Array = s.call("nemici")
	assert_true(prima.size() >= 5, "i caduti sono sul campo: %d" % prima.size())
	var uno: Node = prima[0]
	var b: Vector2i = Vector2i.ZERO
	for k in s.get("_vivi"):
		if (s.get("_vivi")[k] as Array).has(uno):
			b = k
	var quanti: int = (s.get("_vivi")[b] as Array).size()
	uno.emit_signal("morto", uno)
	s.call("togli", b)
	s.call("popola", b)
	assert_eq((s.get("_vivi")[b] as Array).size(), quanti - 1, "uno in meno, finche' non passa un giorno")
	for k in s.get("_morti"):
		s.get("_morti")[k] = -5
	s.call("togli", b)
	s.call("popola", b)
	assert_eq((s.get("_vivi")[b] as Array).size(), quanti, "poi torna")
	m.free()


## US-1507b: gruppi, nemici soli e aree senza nessuno in ogni regione; i numeri giusti per una passeggiata.
func test_gruppi_soli_e_aree_tranquille() -> void:
	var m: Node2D = _mondo()
	var s: Node = _sparsi(m)
	for z in (_gd().call("get_nemici_sparsi") as Dictionary)["zone"]:
		var rid: String = str(z["zona"])
		var r: Array = m.dati["riquadri"][rid]
		var conta := {"blocchi": 0, "quieti": 0, "gruppi": 0, "soli": 0, "nemici": 0}
		for by in range(int(r[1]) / LATO, int(r[3]) / LATO):
			for bx in range(int(r[0]) / LATO, int(r[2]) / LATO):
				var b := Vector2i(bx, by)
				if str(s.call("_zona", b * LATO + Vector2i(8, 8), "superficie")) != rid:
					continue
				var lista: Array = s.call("previsti", b, "mezzogiorno").filter(func(n): return str(n["chiave"]).begins_with("superficie"))
				conta["blocchi"] += 1
				conta["nemici"] += lista.size()
				if s.call("_tranquilla", b, "superficie"):
					conta["quieti"] += 1
					assert_true(lista.is_empty(), "%s %s: area tranquilla" % [rid, b])
				elif not lista.is_empty():
					conta["soli" if (lista[0]["override"] as Dictionary).has("vaga") else "gruppi"] += 1
		var q: float = float(conta["quieti"]) / conta["blocchi"]
		assert_true(q > 0.12 and q < 0.5, "%s: aree senza nemici (%s)" % [rid, conta])
		assert_true(conta["soli"] >= 2 and conta["gruppi"] >= conta["soli"], "%s: gruppi e qualcuno da solo (%s)" % [rid, conta])
		var ogni: float = float(conta["blocchi"]) / (conta["gruppi"] + conta["soli"])
		assert_true(ogni > 2.2 and ogni < 6.0, "%s: un incontro ogni %.1f blocchi (%s)" % [rid, ogni, conta])
		print("    %s: un incontro ogni %.1f blocchi, %s" % [rid, ogni, conta])
	s.free()
	m.free()


## Chi e' da solo gira attorno a dove e' nato, piano, e si ferma ogni tanto.
func test_chi_e_solo_gira() -> void:
	var m: Node2D = _mondo()
	Engine.get_main_loop().root.add_child(m)
	var p: Vector2i = m.call("cella_libera", Vector2i(int(m.dati["luoghi"]["campo_di_battaglia"][0]), int(m.dati["luoghi"]["campo_di_battaglia"][1])))
	var e: Node2D = m.call("crea_nemico", {"tipo": "brigante", "sequenza": 9}, p, "superficie", {"vaga": {"raggio": 80, "velocita_x": 0.4, "sosta_s": [0.1, 0.2]}}, "prova")
	e.set("_bersaglio", null)
	var casa: Vector2 = e.global_position
	var mosso := false
	for _i in 40:
		e.call("_physics_process", 0.1)
		mosso = mosso or (e as CharacterBody2D).velocity.length() > 5.0
		assert_true(e.global_position.distance_to(casa) < 140.0, "resta vicino a casa")
	assert_true(mosso, "si muove da solo")
	m.free()
