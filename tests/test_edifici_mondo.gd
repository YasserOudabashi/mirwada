extends "res://tests/test_case.gd"
## US-8C14: ogni personaggio di data/world/edifici_mondo.json ha la sua casa nel mondo, col suo disegno a 64 px per casella
## (mezza grandezza) e la porta che porta al suo interno; chi ha dei "momenti" in casa c'e' solo allora.


func _mondo() -> Node:
	var m: Node = preload("res://scripts/world/mondo.gd").new()
	assert_true(m.call("carica"), "mondo caricato")
	m.call("crea_porte")
	return m


func test_ogni_casa_ha_disegno_e_porta() -> void:
	var m: Node = _mondo()
	var dati: Dictionary = m.get("dati")
	var case_npc: Dictionary = dati.get("case_npc", {})
	assert_true(case_npc.size() >= 14, "le case dei personaggi: %d" % case_npc.size())
	var porte: Dictionary = {}
	for a in m.find_children("Porta_*", "Area2D", true, false):
		porte[Vector2i(floori((a as Node2D).position.x / 32), floori((a as Node2D).position.y / 32))] = str(a.get_meta("interno_id"))
	var visti: Dictionary = {}
	for npc in case_npc:
		var e: Array = dati["edifici"][int(case_npc[npc]["i"])]
		var soglia := Vector2i(int(e[0]) + int(e[2]) / 2, int(e[1]) + int(e[3]))
		assert_true(porte.has(soglia), "%s: la porta davanti alla sua casa" % npc)
		assert_false(visti.has(porte.get(soglia, "")), "%s: un interno tutto suo" % npc)
		visti[porte.get(soglia, "")] = true
		for dy in 4:
			assert_false(bool(m.call("bloccata", soglia.x, soglia.y + dy)), "%s: si arriva alla porta" % npc)
		var meta: Dictionary = (dati["sprite"] as Dictionary).get("edificio_" + str(npc), {})
		assert_eq(float(meta.get("scala", 0.0)), 0.5, "%s: disegno a 64 px per casella" % npc)
		var suo := false
		for o in dati["oggetti"]:
			suo = suo or str(o[0]) == "edificio_" + str(npc)
		assert_true(suo, "%s: il disegno e' nel mondo" % npc)
	m.free()


func test_in_casa_solo_nei_suoi_momenti() -> void:
	var ts: Node = Engine.get_main_loop().root.get_node("TimeSystem")
	for caso in [["mezzogiorno", 0], ["notte_fonda", 1]]:
		ts.call("forza_momento", caso[0])
		var stanza: Node = load("res://scenes/interior_scene.tscn").instantiate()
		stanza.set("interno_id", "mirwada_casa_mirco")
		Engine.get_main_loop().root.add_child(stanza)
		assert_eq(stanza.find_children("Npc_*", "Area2D", true, false).size(), caso[1], "Mirco in casa: %s" % caso[0])
		stanza.free()
	ts.call("libera_momento")


## US-8C12: i monumenti ci sono, e nessuna casa e' ripetuta (l'utente: "doppioni si', ma non tripli o piu'").
func test_monumenti_e_case_tutte_diverse() -> void:
	var m: Node = _mondo()
	var dati: Dictionary = m.get("dati")
	for id in ["cattedrale", "museo", "faro", "dogana", "casa_antica", "taverna", "mulino"]:
		assert_true((dati["monumenti"] as Dictionary).has(id), "%s nel mondo" % id)
	var volte: Dictionary = {}
	for o in dati["oggetti"]:
		if str(o[0]).begins_with("edificio_"):
			volte[o[0]] = int(volte.get(o[0], 0)) + 1
	assert_eq(volte.size() > 300, true, "%d disegni di edifici" % volte.size())
	assert_true(volte.values().max() <= 2, "nessuna casa piu' di due volte")
	assert_eq((dati["edifici"] as Array).size(), volte.values().reduce(func(a, b): return a + b, 0), "un disegno per edificio")
	m.free()


## US-8C13: il mercato con le sue bancarelle, le navi al cantiere, i resti sul campo di battaglia.
func test_i_luoghi_si_raccontano() -> void:
	var m: Node = _mondo()
	var dati: Dictionary = m.get("dati")
	for caso in [["piazza_mercato", "scena_bancarella_", 7, 12], ["cantiere_navale", "scena_nave_", 2, 12], ["campo_di_battaglia", "scena_scheletro_soldato", 10, 26]]:
		var c: Array = dati["luoghi"][caso[0]]
		var n: int = 0
		for o in dati["oggetti"]:
			if str(o[0]).begins_with(caso[1]) and absf(float(o[1]) - float(c[0])) <= caso[3] and absf(float(o[2]) - float(c[1])) <= caso[3]:
				n += 1
		assert_true(n >= int(caso[2]), "%s: %d %s" % [caso[0], n, caso[1]])
	m.free()


## Niente scene dentro l'arena di un boss o davanti a un varco: li' il mondo toglie gli oggetti e resterebbe il muro invisibile.
func test_le_scene_stanno_fuori_dalle_arene() -> void:
	var m: Node2D = _mondo()
	m.call("popola")
	m.call("crea_varchi")
	var dentro: Array = []
	for o in m.dati["oggetti"]:
		if str(o[0]).begins_with("scena_") and m.call("_nello_spiazzo", Vector2i(int(o[1]), int(o[2]))):
			dentro.append(o)
	assert_true((m.get("_spiazzi") as Array).size() > 10, "le arene ci sono")
	assert_eq(dentro.size(), 0, "scene dentro un'arena: %s" % str(dentro.slice(0, 4)))
	m.free()


## US-8C19: alberi, rocce e resti sono tutti nel nuovo stile (64 px per casella), nessuno e' rimasto quello del generatore.
func test_la_natura_e_a_griglia() -> void:
	var sprite: Dictionary = _mondo_dati()["sprite"]
	var vecchi: Array = []
	for k in sprite:
		var famiglia: String = str(k).get_slice("_", 0)
		if famiglia in ["tree", "rock", "scoglio", "ossa", "spada", "stendardo", "trono"] and float((sprite[k] as Dictionary).get("scala", 1.0)) != 0.5:
			vecchi.append(k)
	assert_eq(vecchi.size(), 0, "disegni ancora del generatore: %s" % str(vecchi.slice(0, 5)))


func _mondo_dati() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/world/mondo.json"))
