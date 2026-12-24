extends SceneTree
## US-8C33: Enel nel gioco vero con addosso quello che equipaggia: niente, i pugni, lo spadone, ciondolo e anello. NON fa parte
## della suite. xvfb-run ... --script res://tests/manual/qa_equip.gd -- CARTELLA

var OUT := ""
var p: Node2D


func _n(nome: String) -> Node:
	return get_root().get_node(nome)


func _aspetta(n: int) -> void:
	for _i in n:
		await process_frame


func _foto(nome: String) -> void:
	var img: Image = get_root().get_texture().get_image()
	img.get_region(Rect2i(480, 220, 320, 240)).save_png("%s/%s.png" % [OUT, nome])
	print("FOTO ", nome, " ", p.get("_anim").call("aspetto_corrente"))


func _metti(id: String) -> void:
	_n("Inventory").call("aggiungi", id, 1)
	for v in _n("Inventory").call("per_categoria", "equip"):
		if str(v["item_id"]) == id:
			_n("Equipment").call("equipaggia", str(v["instance_id"]))


func _initialize() -> void:
	OUT = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(OUT)
	var main: Node = load("res://scenes/main.tscn").instantiate()
	get_root().add_child(main)
	await _aspetta(40)
	_n("GameState").call("scegli_slot", 0)
	_n("GameState").call("nuova_partita", "Enel", 0, [], "twilight_giant", "facile")
	_n("Book").call("chiudi")
	await _aspetta(60)
	p = get_first_node_in_group("player")
	var m: Node = main.get_node("Mondo")
	var c: Vector2i = m.call("cella_libera", Vector2i(620, 350))
	m.call("colloca", p, Vector2((c.x + 0.5) * 32, (c.y + 0.5) * 32))
	await _aspetta(60)
	_foto("0_niente")
	for giro in [["", "pugno"], ["amuleto_lunare", "ciondolo"], ["anello_di_cristallo", "anello"], ["spadone_della_dogana", "spadone"]]:
		if giro[0] != "":
			_metti(giro[0])
		p.call("_aggiorna_sguardo", Vector2.RIGHT if giro[1] in ["pugno", "spadone"] else Vector2.DOWN)
		await _aspetta(10)
		_foto("1_%s_fermo" % giro[1])
		p.call("_inizia_attacco")
		for k in 4:
			await create_timer(0.07).timeout
			_foto("2_%s_%d" % [giro[1], k])
		await _aspetta(40)
	quit(0)
