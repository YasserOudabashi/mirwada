extends SceneTree
## US-8C14: le case dei personaggi nel gioco vero: per ognuna la foto da fuori (villaggio_casa_<npc>) e il suo interno
## (interno_<id>). NON fa parte della suite.
## Lancio (mai --headless), dopo "--" la cartella di uscita e quali personaggi o luoghi (nessuno = tutti i personaggi):
##   xvfb-run -a -s "-screen 0 1280x720x24" godot --display-driver x11 --rendering-driver opengl3 \
##     --path . --script res://tests/manual/qa_case.gd -- build/dashboard/foto

var OUT := ""
var main: Node
var mondo: Node
var p: Node2D
var book: Node
var elenco: Array = []


func _n(path: String) -> Node:
	return get_root().get_node_or_null(path)


func _aspetta(n: int) -> void:
	for _i in n:
		await process_frame


func _foto(tipo: String, id: String, extra: Dictionary = {}) -> void:
	await _aspetta(3)
	var img: Image = get_root().get_texture().get_image()
	var nome := "%s_%s.jpg" % [tipo, id]
	img.save_jpg("%s/%s" % [OUT, nome], 0.88)
	var voce := {"tipo": tipo, "id": id, "file": nome}
	voce.merge(extra)
	elenco.append(voce)
	print("FOTO ", nome)


func _vai(cella: Vector2i, attesa: int = 70) -> Vector2i:
	var q: Vector2i = mondo.call("cella_libera", cella)
	mondo.call("colloca", p, Vector2((q.x + 0.5) * 32, (q.y + 0.5) * 32))
	await _aspetta(attesa)
	return Vector2i(floori(p.global_position.x / 32), floori(p.global_position.y / 32))


func _initialize() -> void:
	OUT = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(OUT)
	TranslationServer.set_locale("it")
	main = load("res://scenes/main.tscn").instantiate()
	get_root().add_child(main)
	book = _n("Book")
	await _aspetta(60)
	var gs: Node = _n("GameState")
	gs.call("scegli_slot", 0)
	gs.call("nuova_partita", "Enel", 0, [], "twilight_giant", "difficile" if OS.get_cmdline_user_args().has("cupo") else "facile")
	book.call("chiudi")
	await _aspetta(120)
	mondo = main.get_node("Mondo")
	p = get_first_node_in_group("player")
	_n("Progression").set("_sequence", 0)          # nessuna regione respinge (solo per le foto)
	var st: Node = p.get_node("StatsComponent")
	st.call("set_base", "hp_max", 999999.0)
	st.set("hp", 999999.0)
	_n("TimeSystem").call("forza_momento", "notte_fonda" if OS.get_cmdline_user_args().has("notte") else "mezzogiorno")
	var dati: Dictionary = mondo.get("dati")
	var chi: Array = Array(OS.get_cmdline_user_args()).slice(1)
	var case_npc: Dictionary = dati["case_npc"]
	var per_cella: Dictionary = {}
	for a in mondo.find_children("*", "Area2D", true, false):
		if a.has_meta("interno_id") and not a.has_meta("arrivo"):
			per_cella[Vector2i(floori(a.position.x / 32), floori(a.position.y / 32))] = a
	for id in chi:                                       # una casella: "205,47" -> luogo_205_47.jpg
		if str(id).begins_with("sotto:"):                 # un ingresso del sottosuolo: "sotto:fogne_1"
			var ing: Array = dati["sottosuolo"]["ingressi"][str(id).substr(6)]
			mondo.call("cambia_livello", "sottosuolo")
			await _vai(Vector2i(int(ing[0]), int(ing[1])), 60)
			await _foto("sotto", str(id).substr(6))
			mondo.call("cambia_livello", "superficie")
		elif str(id).contains(","):
			await _vai(Vector2i(int(str(id).get_slice(",", 0)), int(str(id).get_slice(",", 1))), 60)
			await _foto("luogo", str(id).replace(",", "_"))
	for id in chi:                                       # anche i luoghi: "piazza_mercato" -> luogo_piazza_mercato.jpg
		if (dati["luoghi"] as Dictionary).has(id) or (dati["monumenti"] as Dictionary).has(id):
			var q: Array = dati["luoghi"].get(id, [0, 0])
			if (dati["monumenti"] as Dictionary).has(id):
				var m: Array = dati["edifici"][int(dati["monumenti"][id]["i"])]
				q = [int(m[0]) + int(m[2]) / 2, int(m[1]) + int(m[3]) + 1]
			await _vai(Vector2i(int(q[0]), int(q[1])), 60)
			await _foto("luogo", str(id))
	for npc in case_npc:
		if not chi.is_empty() and not chi.has(npc):
			continue
		var e: Array = dati["edifici"][int(case_npc[npc]["i"])]
		var soglia := Vector2i(int(e[0]) + int(e[2]) / 2, int(e[1]) + int(e[3]))
		await _vai(soglia + Vector2i(0, 1), 60)
		await _foto("villaggio", "casa_" + str(npc))
		if not per_cella.has(soglia):
			print("SENZA PORTA ", npc)
			continue
		var porta: Area2D = per_cella[soglia]
		mondo.call("colloca", p, porta.global_position)
		await _aspetta(15)
		_n("TimeSystem").call("forza_momento", "notte_fonda" if npc != "npc_bruno" else "alba")
		if bool(mondo.call("entra", porta)):
			await _aspetta(50)
			await _foto("interno", str(porta.get_meta("interno_id")))
			mondo.call("esci")
			await _aspetta(10)
		else:
			print("NON ENTRA ", npc)
		_n("TimeSystem").call("forza_momento", "notte_fonda" if OS.get_cmdline_user_args().has("notte") else "mezzogiorno")
	quit(0)
