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
	for id in ["cattedrale", "museo", "faro", "dogana", "casa_antica", "taverna", "cantiere_navale", "mulino"]:
		assert_true((dati["monumenti"] as Dictionary).has(id), "%s nel mondo" % id)
	var volte: Dictionary = {}
	for o in dati["oggetti"]:
		if str(o[0]).begins_with("edificio_"):
			volte[o[0]] = int(volte.get(o[0], 0)) + 1
	assert_eq(volte.size() > 300, true, "%d disegni di edifici" % volte.size())
	assert_true(volte.values().max() <= 2, "nessuna casa piu' di due volte")
	assert_eq((dati["edifici"] as Array).size(), volte.values().reduce(func(a, b): return a + b, 0), "un disegno per edificio")
	m.free()
