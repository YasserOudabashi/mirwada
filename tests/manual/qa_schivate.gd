extends SceneTree
## US-8C18: la schivata di ogni Pathway nel gioco vero, cinque istanti l'una. NON fa parte della suite.
## xvfb-run ... --script res://tests/manual/qa_schivate.gd -- CARTELLA


func _aspetta(n: int) -> void:
	for _i in n:
		await process_frame


func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(out)
	var main: Node = load("res://scenes/main.tscn").instantiate()
	get_root().add_child(main)
	await _aspetta(40)
	var gs: Node = get_root().get_node("GameState")
	gs.call("scegli_slot", 0)
	gs.call("nuova_partita", "Enel", 0, [], "twilight_giant", "facile")
	get_root().get_node("Book").call("chiudi")
	await _aspetta(40)
	var p: Node2D = get_first_node_in_group("player")
	var m: Node = main.get_node("Mondo")
	var c: Vector2i = m.call("cella_libera", Vector2i(620, 350))
	var prog: Node = get_root().get_node("Progression")
	var per: Dictionary = (get_root().get_node("GameData").call("get_balance", "combattimento") as Dictionary)["schivata"]["per_pathway"]
	var foglio := Image.create(5 * 300, per.size() * 110, false, Image.FORMAT_RGB8)
	var riga := 0
	for pid in per:
		prog.set("_pathway_id", pid)
		m.call("colloca", p, Vector2((c.x + 0.5) * 32, (c.y + 0.5) * 32))
		p.call("_aggiorna_sguardo", Vector2.RIGHT if riga % 2 == 0 else Vector2.LEFT)
		await _aspetta(30)
		p.call("start_dash", {})
		for k in 5:
			var img: Image = get_root().get_texture().get_image()
			img.convert(Image.FORMAT_RGB8)
			foglio.blit_rect(img, Rect2i(490, 290, 298, 108), Vector2i(k * 300, riga * 110))
			await create_timer(0.045).timeout
		await _aspetta(40)
		riga += 1
	foglio.save_png(out + "/schivate.png")
	quit(0)
