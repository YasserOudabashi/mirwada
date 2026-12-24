extends SceneTree
## Esecutore della suite headless.
##
##   godot --headless --path . --script res://tests/run_tests.gd
##
## Esce 0 se tutto passa, 1 al primo fallimento. Scopre da solo ogni
## tests/test_*.gd: aggiungere un test non richiede di toccare questo file.
##
## Aspetta un frame prima di partire perche' gli autoload NON esistono ancora
## dentro _init(): senza l'attesa, ogni test su GameData troverebbe null.

const TESTS_DIR := "res://tests"


func _init() -> void:
	await process_frame

	# Locale di test fisso: alcune asserzioni confrontano la chrome tradotta
	# (strings.csv) in italiano. Su una macchina con locale OS "en_*" Godot
	# caricherebbe l'inglese e quei test fallirebbero; su CI (locale "C") va
	# gia' sul fallback "it". Fissarlo qui rende la suite identica ovunque.
	# I test che servono l'inglese lo impostano da se' e ripristinano "it".
	TranslationServer.set_locale("it")

	var files: PackedStringArray = _discover()
	var solo: PackedStringArray = OS.get_cmdline_user_args()
	if not solo.is_empty():                       # -- test_boss_mosse test_boss : solo questi file
		files = PackedStringArray()               # "test_mondo#2/3" = il secondo dei tre pezzi di quel file
		for a in solo:
			for f in _discover():
				if f.get_file().get_basename() == a.get_slice("#", 0):
					files.append(f + ("#" + a.get_slice("#", 1) if "#" in a else ""))
	if files.is_empty():
		print("NESSUN file di test trovato in %s — la discovery e' rotta." % TESTS_DIR)
		quit(1)
		return

	# Quello che c'e' prima dei test (gli autoload e il loro stato): alla fine di ogni file il resto si butta e lo stato
	# torna quello, cosi' un file non trova il giocatore finto o la partita del file prima e l'ordine non conta.
	var di_casa: Array[Node] = root.get_children()
	var pulito: Dictionary = root.get_node("GameState").call("snapshot")

	var total := 0
	var failed := 0
	var all_failures: PackedStringArray = []

	for voce in files:
		var path: String = voce.get_slice("#", 0)
		var pezzo: PackedStringArray = voce.get_slice("#", 1).split("/") if "#" in voce else PackedStringArray(["1", "1"])
		# Un errore di PARSE in un file di test: load() non restituisce null ma
		# uno script non istanziabile; senza questo controllo, script.new() piu'
		# sotto solleva un errore che esce da _init() e la SceneTree headless
		# non chiama mai quit() -> il runner resta appeso per sempre. Qui invece
		# lo si segna come fallimento e si prosegue.
		var script: GDScript = load(path)
		if script == null or not script.can_instantiate():
			all_failures.append("%s — script non caricabile (errore di parse?)" % path)
			failed += 1
			continue

		var suite: RefCounted = script.new()
		if suite == null:
			all_failures.append("%s — script.new() ha restituito null" % path)
			failed += 1
			continue
		var suite_name: String = path.get_file().get_basename()

		var prove: Array = suite.get_method_list().map(func(m: Dictionary) -> String: return m["name"]).filter(
			func(n: String) -> bool: return n.begins_with("test_"))
		var quanti: int = ceili(prove.size() / float(pezzo[1]))
		for mname: String in prove.slice((int(pezzo[0]) - 1) * quanti, int(pezzo[0]) * quanti):
			total += 1
			suite.failures = PackedStringArray()
			# Un test che apre il libro (US-221) mette in pausa l'albero: non
			# deve trascinarsi nei test successivi.
			paused = false
			# Setup comune opzionale: una suite che dichiara prepara() la fa
			# eseguire prima di ogni suo test (stato pulito, US-025).
			if suite.has_method("prepara"):
				suite.call("prepara")
			suite.call(mname)
			var fails: PackedStringArray = suite.failures
			if fails.is_empty():
				print("  ok   %s.%s" % [suite_name, mname])
			else:
				failed += 1
				print("  FAIL %s.%s" % [suite_name, mname])
				for f in fails:
					all_failures.append("%s.%s — %s" % [suite_name, mname, f])
					print("       %s" % f)
		for n in root.get_children():
			if n not in di_casa:
				n.free()
		var gs: Node = root.get_node("GameState")
		gs.call("applica", pulito.duplicate(true))
		for campo in ["_partita_attiva", "da_salvataggio"]:      # quello che il salvataggio non porta
			gs.set(campo, false)
		gs.set("_slot_corrente", -1)
		gs.call("scegli_slot", 0)
		root.get_node("Book").call("azzera")

	print("")
	if total == 0 and failed == 0:
		print("0 test eseguiti: i file ci sono ma nessun metodo test_. Falso verde.")
		quit(1)
		return
	if failed == 0:
		print("%d test, tutti passati." % total)
		quit(0)
	else:
		print("%d test eseguiti, %d FALLITI:" % [total, failed])
		for f in all_failures:
			print("  - %s" % f)
		quit(1)


func _discover() -> PackedStringArray:
	var out := PackedStringArray()
	for n in DirAccess.get_files_at(TESTS_DIR):
		if n.begins_with("test_") and n.ends_with(".gd") and n != "test_case.gd":
			out.append(TESTS_DIR.path_join(n))
	out.sort()  # ordine stabile fra macchine
	return out
