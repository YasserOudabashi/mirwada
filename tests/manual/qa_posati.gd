extends SceneTree
## US-8C35: una foto ritagliata di ogni cosa posata nel mondo (oggetti a terra, abitanti, porte), con quello che ha attorno.
## NON fa parte della suite. Dopo "--": cartella, tipo (oggetto | npc | porta), pezzo ("2/3" = il secondo di tre), [cupo] [notte].
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --display-driver x11 --rendering-driver opengl3 --path . \
##     --script res://tests/manual/qa_posati.gd -- CARTELLA oggetto 1/3
## tools/art/contatto.py mette le foto in un foglio.

const META := {"oggetto": "preso_id", "npc": "npc_id", "porta": "interno_id"}


func _aspetta(n: int) -> void:
	for _i in n:
		await process_frame


func _initialize() -> void:
	var a: PackedStringArray = OS.get_cmdline_user_args()
	DirAccess.make_dir_recursive_absolute(a[0])
	TranslationServer.set_locale("it")
	var main: Node = load("res://scenes/main.tscn").instantiate()
	get_root().add_child(main)
	await _aspetta(30)
	var gs: Node = get_root().get_node("GameState")
	gs.call("nuova_partita", "Enel", 0, [], "twilight_giant", "difficile" if a.has("cupo") else "facile")
	get_root().get_node("Book").call("chiudi")
	get_root().get_node("TimeSystem").call("forza_momento", "notte_fonda" if a.has("notte") else "mezzogiorno")
	await _aspetta(30)
	var mondo: Node = main.get_node("Mondo")
	var p: Node2D = get_first_node_in_group("player")
	get_root().get_node("Progression").set("_sequence", 0)          # nessuna regione respinge (solo per le foto)
	var st: Node = p.get_node("StatsComponent")
	st.call("set_base", "hp_max", 999999.0)
	st.set("hp", 999999.0)
	for h in get_nodes_in_group("hud"):
		h.set("visible", false)
	var lista: Array = mondo.get_children().filter(func(c): return c.has_meta(META[a[1]]) and str(c.get_meta("livello", "superficie")) == "superficie")
	var cam := Camera2D.new()
	mondo.add_child(cam)
	cam.make_current()
	var pezzo: PackedStringArray = a[2].split("/")
	var quanti: int = ceili(lista.size() / float(pezzo[1]))
	for c in lista.slice((int(pezzo[0]) - 1) * quanti, int(pezzo[0]) * quanti):
		var id: String = str(c.get("char_id")) if a[1] == "oggetto" else str(c.get_meta(META[a[1]]))
		var pos: Vector2 = (c as Node2D).position
		cam.position = pos                                     # come il cannocchiale: il mondo si costruisce attorno a lei
		cam.reset_smoothing()
		await _aspetta(12)
		var img: Image = get_root().get_texture().get_image().get_region(Rect2i(400, 180, 480, 360))
		img.save_png("%s/%s_%d_%d.png" % [a[0], id, floori(pos.x / 32), floori(pos.y / 32)])
	print("FOTO ", lista.size())
	quit(0)
