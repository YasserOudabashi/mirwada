extends SceneTree
## US-8C32, US-8C15/16: il libro PIENO nel gioco vero (molti oggetti, missioni, dialogo, mappa) e gli oggetti a terra attorno a
## Enel. NON fa parte della suite. Dopo "--" la cartella di uscita, "cupo" se serve, poi quali foto (nessuna = tutte):
##   terra, <pagina>, inventario:<sezione>, dialogo:<id>   (piu' giri per pagina: <pagina>@2 = il secondo foglio)
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --display-driver x11 --rendering-driver opengl3 --path . \
##     --script res://tests/manual/qa_libro.gd -- CARTELLA terra inventario journal

const TUTTE := ["terra", "mappa", "diagramma", "inventario", "inventario:indosso", "inventario:ricettario", "inventario:talenti",
	"inventario:base", "sinergie", "journal", "dialogo:dlg_mirco", "colophon"]
var OUT := ""


func _n(path: String) -> Node:
	return get_root().get_node_or_null(path)


func _aspetta(n: int) -> void:
	for _i in n:
		await process_frame


func _foto(nome: String) -> void:
	await _aspetta(3)
	get_root().get_texture().get_image().save_png("%s/%s.png" % [OUT, nome.replace(":", "_").replace("@", "_f")])
	print("FOTO ", nome)


func _initialize() -> void:
	var chi: Array = Array(OS.get_cmdline_user_args())
	OUT = chi.pop_front()
	DirAccess.make_dir_recursive_absolute(OUT)
	TranslationServer.set_locale("it")
	var main: Node = load("res://scenes/main.tscn").instantiate()
	get_root().add_child(main)
	await _aspetta(40)
	var gs: Node = _n("GameState")
	gs.call("scegli_slot", 0)
	gs.call("nuova_partita", "Enel", 0, [], "twilight_giant", "difficile" if chi.has("cupo") else "facile")
	chi.erase("cupo")
	_n("Book").call("chiudi")
	await _aspetta(60)
	var gd: Node = _n("GameData")
	var inv: Node = _n("Inventory")
	var ids: Array = gd.call("item_ids")
	for i in range(0, ids.size(), 6):                       # uno ogni sei: pieno ma vero
		inv.call("aggiungi", ids[i], 1 + i % 4)
	for q in gd.call("quest_ids") if gd.has_method("quest_ids") else []:
		_n("QuestSystem").call("avvia", q)
	_n("Progression").set("_sequence", 6)
	for foto: String in (chi if not chi.is_empty() else TUTTE):
		if foto == "terra":
			var p: Node2D = get_first_node_in_group("player")
			var mondo: Node = main.get_node("Mondo")
			for i in 40:
				var it: Area2D = load("res://scripts/item_pickup.gd").new()
				it.call("setup", ids[(i * 9 + 4) % ids.size()], p.position + Vector2(-190 + (i % 10) * 42, -100 + i / 10 * 56))
				it.set_deferred("monitoring", false)
				mondo.add_child(it)
			await _aspetta(20)
			await _foto(foto)
			continue
		if foto.begins_with("dialogo:"):
			_n("DialogueEngine").call("avvia", foto.get_slice(":", 1), "npc_" + foto.get_slice(":", 1).trim_prefix("dlg_"))
			await _aspetta(60)
			await _foto(foto)
			_n("DialogueEngine").call("termina")
			continue
		var pagina: String = foto.get_slice("@", 0).get_slice(":", 0)
		_n("Book").call("apri_a", pagina)
		await _aspetta(50)
		var ov: Node = main.get_node("BookOverlay")
		if ":" in foto:
			var cont: Node = ov.get_node("Pagina/Contenuto").get_child(0)
			cont.set("_sezione", foto.get_slice("@", 0).get_slice(":", 1))
			cont.call("aggiorna")
			await _aspetta(30)
		for _i in (int(foto.get_slice("@", 1)) - 1 if "@" in foto else 0):
			ov.call("sfoglia", 1)
			await _aspetta(30)
		await _foto(foto)
	quit(0)
