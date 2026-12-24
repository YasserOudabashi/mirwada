extends SceneTree
## Ogni abilita' che fa danno, lanciata nel gioco vero su un nemico a 42 unita': quanta vita gli toglie. NON fa parte della suite.
##   godot --headless --path . --script res://tests/manual/qa_colpi.gd | grep COLPO
func _n(p): return get_root().get_node_or_null(p)
func _a(n):
	for _i in n: await physics_frame
func _initialize():
	var main = load("res://scenes/main.tscn").instantiate(); get_root().add_child(main); await _a(20)
	_n("GameState").call("scegli_slot", 0); _n("GameState").call("nuova_partita","Enel",0,[],"twilight_giant","facile"); _n("Book").call("chiudi"); await _a(40)
	var p = get_first_node_in_group("player"); var mondo = main.get_node("Mondo")
	var st = p.get_node("StatsComponent"); st.call("set_base","hp_max",99999.0); st.set("hp",99999.0)
	var e: Node = _n("AbilityEngine"); var gd = _n("GameData")
	for aid in gd.call("ability_ids"):
		var ab = gd.call("get_ability", aid); var tipi = ab["primitive"].map(func(x): return x["tipo"])
		var danno = ab["primitive"].any(func(x): return x["tipo"] in ["melee_arc","projectile","decay"] or x.has("danno"))
		if not danno: continue
		var c = mondo.call("cella_libera", Vector2i(floori(p.position.x/32)+1, floori(p.position.y/32)))
		var n = mondo.call("crea_nemico", {"tipo":"brigante","sequenza":5}, c, "superficie", {}, "prova")
		await _a(3)
		n.global_position = p.global_position + p.call("get_facing") * 42.0
		n.set_physics_process(false)
		var s = n.get_node("StatsComponent"); s.call("set_base","hp_max",99999.0); s.set("hp",99999.0)
		st.set("spiritualita", 99999.0)
		p.add_to_group("prestito"); e.call("clear_cooldowns")
		p.remove_from_group("player"); var r = e.call("execute", aid, p); p.add_to_group("player")
		await _a(45)
		print("COLPO %-28s %-10s danno %d" % [aid, str(r["reason"]), int(99999.0 - float(s.get("hp")))])
		n.queue_free(); await _a(2)
	quit()
