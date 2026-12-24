extends SceneTree
## US-8C17: gli effetti unici delle abilita' (data/vfx.json abilita_vfx) lanciati nel mondo vero, con un nemico davanti: una foto a
## meta' effetto. NON e' nella suite.
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --display-driver x11 --rendering-driver opengl3 \
##     --path . --script res://tests/manual/qa_effetti.gd -- /tmp/foto [abilita ...]
func _aspetta(n: int) -> void:
	for _i in n:
		await process_frame


func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	TranslationServer.set_locale("it")
	var main: Node = load("res://scenes/main.tscn").instantiate()
	get_root().add_child(main)
	await _aspetta(60)
	var gs: Node = get_root().get_node("GameState")
	var gd: Node = get_root().get_node("GameData")
	var eng: Node = get_root().get_node("AbilityEngine")
	var prog: Node = get_root().get_node("Progression")
	gs.call("scegli_slot", 0)
	gs.call("nuova_partita", "Enel", 0, [], "twilight_giant", "facile")
	get_root().get_node("Book").call("chiudi")
	get_root().get_node("TimeSystem").call("forza_momento", "mezzogiorno")
	await _aspetta(120)
	var mondo: Node2D = main.get_node("Mondo")
	var p: Node2D = get_first_node_in_group("player")
	mondo.call("colloca", p, Vector2(420.5, 296.5) * 32.0)      # un prato libero
	await _aspetta(40)
	for n in get_nodes_in_group("nemici"):
		if (n as Node2D).global_position.distance_to(p.global_position) < 700.0:
			n.queue_free()
	var stats: Node = p.get_node("StatsComponent")
	stats.call("set_base", "hp_max", 99999.0)
	stats.set("hp", 99999.0)
	var chi: Array = Array(OS.get_cmdline_user_args()).slice(1)
	if chi.is_empty():
		chi = (gd.call("get_vfx", "abilita_vfx") as Dictionary).keys().filter(func(k): return not str(k).begins_with("_"))
	for id in chi:
		var c := Vector2i(floori(p.position.x / 32), floori(p.position.y / 32))
		var e: Node2D = mondo.call("crea_nemico", {"tipo": "brigante", "sequenza": 9}, c + Vector2i(1, 0), "superficie", {}, "prova")
		e.position = p.position + Vector2(40, 0)
		e.set_physics_process(false)
		p.set("_dir_sguardo", "right")
		stats.call("set_base", "spiritualita_max", 99999.0)
		stats.set("spiritualita", 99999.0)
		eng.call("clear_cooldowns")
		var sid: String = str((gd.call("get_ability", id) as Dictionary).get("sequence_id", "twilight_giant_9"))
		for pid in gd.call("pathway_ids"):                       # il colore e' quello del Pathway dell'abilita'
			if sid.begins_with(str(pid)):
				prog.set("_pathway_id", pid)
		eng.call("grant_permanente", id)
		if id == "attacco_pesante":
			get_root().get_node("Vfx").call("gioca_per", "melee_arc", p, id)
		else:
			var res: Dictionary = eng.call("execute", id, p)
			if not bool(res.get("ok", true)):
				print("NON PARTE ", id, " ", res.get("reason", res))
		await create_timer(0.36).timeout
		get_root().get_texture().get_image().save_png("%s/%s.png" % [out, id])
		var propri: int = 0
		for q in mondo.find_children("*", "Sprite2D", true, false):
			propri += 1 if q.has_meta("proprio") else 0
		print("FOTO ", id, " propri ", propri)
		await create_timer(0.8).timeout
		if is_instance_valid(e):
			e.queue_free()
		mondo.call("colloca", p, Vector2(420.5, 296.5) * 32.0)
	quit(0)
