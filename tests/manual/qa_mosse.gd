extends SceneTree
## US-1508: le mosse di un boss nel mondo vero, una foto a meta' segnale, una al colpo e una poco dopo. NON e' nella suite.
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --display-driver x11 --rendering-driver opengl3 \
##     --path . --script res://tests/manual/qa_mosse.gd -- /tmp/foto re_dei_ratti
func _aspetta(n: int) -> void:
	for _i in n:
		await process_frame
func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	var id: String = OS.get_cmdline_user_args()[1]
	TranslationServer.set_locale("it")
	var main: Node = load("res://scenes/main.tscn").instantiate()
	get_root().add_child(main)
	await _aspetta(60)
	var gs: Node = get_root().get_node("GameState")
	gs.call("scegli_slot", 0)
	gs.call("nuova_partita", "Enel", 0, [], "twilight_giant", "facile")
	get_root().get_node("Book").call("chiudi")
	await _aspetta(120)
	var mondo: Node = main.get_node("Mondo")
	var p: Node2D = get_first_node_in_group("player")
	p.get_node("StatsComponent").call("set_base", "hp_max", 99999.0)
	p.get_node("StatsComponent").set("hp", 99999.0)
	var b: Node2D = null
	for x in get_nodes_in_group("boss"):
		if x.get_node("Boss").get("boss_id") == id:
			b = x
	if b != null and (b.get_node("Boss").get("dati") as Dictionary).has("quando"):      # compare solo a certe ore e lune
		var ts: Node = get_root().get_node("TimeSystem")
		ts.call("forza_momento", str(((b.get_node("Boss").get("dati") as Dictionary)["quando"] as Dictionary).get("momenti", ["notte_fonda"])[0]))
		ts.set("_fase_corrente", str(((b.get_node("Boss").get("dati") as Dictionary)["quando"] as Dictionary).get("lune", ["nuova"])[0]))
	if b == null:                                          # sta in un interno: si entra dalla sua porta
		for porta in mondo.get_children():
			if not porta.has_meta("interno_id"):
				continue
			for n in (mondo.call("ospiti_del_varco", porta) as Dictionary).get("nemici", []):
				if str(n.get("boss", "")) == id:
					porta.set_meta("chiave", "piuma_dei_venti")
					get_root().get_node("Inventory").call("aggiungi", "piuma_dei_venti", 1)
					mondo.call("entra", porta)
		await _aspetta(20)
		for x in get_nodes_in_group("boss"):
			if x.get_node("Boss").get("boss_id") == id:
				b = x
	if str(b.get_meta("livello", "superficie")) != str(mondo.get("livello")):
		mondo.call("cambia_livello", str(b.get_meta("livello")))
	if mondo.is_ancestor_of(b):
		mondo.call("colloca", p, b.position + Vector2(0, 70))
	else:
		p.global_position = b.global_position + Vector2(0, 70)
	await _aspetta(120)
	var boss: Node = b.get_node("Boss")
	var m: Node = boss.get("mosse")
	for mossa in (boss.get("dati") as Dictionary)["mosse"]:
		m.set("_pausa", 9999.0)
		for i in 200:
			await process_frame
			if bool(b.call("puo_fare_una_mossa")) and (m.get("corrente") as Dictionary).is_empty():
				break
		p.global_position = b.global_position + Vector2(95, 20)
		await _aspetta(3)
		m.set("_pausa", 9999.0)                            # le mosse le comincia la prova
		m.call("comincia", mossa)
		var t: float = 0.0
		var spec = b.get_node("AnimationMachine").call("spec_corrente")
		var d: Array = spec.call("frame_durations_ms")
		for f in d.size():
			if (spec.call("events_at", f) as Array).has("colpo"):
				break
			t += d[f] / 1000.0
		await create_timer(t * 0.75).timeout
		get_root().get_texture().get_image().save_png("%s/%s_%s_1.png" % [out, id, mossa["id"]])
		await create_timer(t * 0.25 + 0.12).timeout
		get_root().get_texture().get_image().save_png("%s/%s_%s_2.png" % [out, id, mossa["id"]])
		await create_timer(0.25).timeout
		get_root().get_texture().get_image().save_png("%s/%s_%s_3.png" % [out, id, mossa["id"]])
		print("FATTA ", mossa["id"])
		await create_timer(1.0).timeout
	quit()
