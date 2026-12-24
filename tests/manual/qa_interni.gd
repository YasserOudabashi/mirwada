extends SceneTree
## La foto di un interno intero, vuoto o col giocatore alla porta (US-8C35, US-8C36). NON fa parte della suite. Dopo "--": cartella,
## poi gli id (nessuno = tutti), "cupo", "notte". Si apre la stanza da sola, senza passare dal mondo: pochi secondi l'una.
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --display-driver x11 --rendering-driver opengl3 --path . \
##     --script res://tests/manual/qa_interni.gd -- CARTELLA base_casa


func _aspetta(n: int) -> void:
	for _i in n:
		await process_frame


func _initialize() -> void:
	var a: Array = Array(OS.get_cmdline_user_args())
	DirAccess.make_dir_recursive_absolute(a[0])
	TranslationServer.set_locale("it")
	await _aspetta(2)
	var gd: Node = get_root().get_node("GameData")
	get_root().get_node("GameState").set("modalita", "difficile" if a.has("cupo") else "facile")
	get_root().get_node("TimeSystem").call("forza_momento", "notte_fonda" if a.has("notte") else "mezzogiorno")
	var ids: Array = a.slice(1).filter(func(x): return x not in ["cupo", "notte"])
	if ids.is_empty():
		for f in DirAccess.get_files_at("res://data/world/interni"):
			ids.append(f.trim_suffix(".json"))
	for id in ids:
		var stanza: Node2D = load("res://scenes/interior_scene.tscn").instantiate()
		stanza.set("interno_id", id)
		get_root().add_child(stanza)
		var p: Node2D = load("res://scenes/player.tscn").instantiate()
		stanza.add_child(p)
		p.global_position = stanza.call("punto_spawn")
		p.process_mode = Node.PROCESS_MODE_DISABLED
		for e in get_nodes_in_group("enemy"):
			(e as Node).process_mode = Node.PROCESS_MODE_DISABLED
		var mappa: Array = gd.call("get_interno", id)["mappa"]
		var cam := Camera2D.new()
		stanza.add_child(cam)
		cam.position = Vector2(str(mappa[0]).length(), mappa.size()) * 16.0
		cam.make_current()
		cam.reset_smoothing()
		await _aspetta(8)
		var lato := Vector2i(mini(str(mappa[0]).length() * 64 + 64, 1280), mini(mappa.size() * 64 + 64, 720))
		get_root().get_texture().get_image().get_region(Rect2i((Vector2i(1280, 720) - lato) / 2, lato)).save_png("%s/%s.png" % [a[0], id])
		print("FOTO ", id)
		stanza.free()
	quit(0)
