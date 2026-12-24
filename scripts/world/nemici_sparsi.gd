extends Node
## US-1507: i nemici giusti al posto giusto (data/world/nemici_sparsi.json). Figlio del mondo, come la fauna: quando si costruisce
## un blocco attorno al giocatore ci mette i gruppi della sua regione (o del suo sottosuolo) e quelli fissi dei luoghi; quando il
## blocco si scarica i nemici se ne vanno. Il seme e' il blocco: tornando ci sono gli stessi. Chi e' morto torna dopo qualche
## giorno di gioco. I nemici dei layout (mondo.gd popola) restano quelli: questi non contano per ripulire un'area.
##
## NIENTE class_name: coerente col progetto.

var _mondo: Node2D
var _vivi: Dictionary = {}                    # Vector2i blocco -> Array di nemici
var _morti: Dictionary = {}                   # chiave del nemico -> giorno in cui e' morto
var _per_blocco: Dictionary = {}              # livello -> {Vector2i blocco -> Array di gruppi di "luoghi"}


func _ready() -> void:
	if _mondo == null:
		_mondo = get_parent()
	_prepara_luoghi()
	_mondo.connect("blocco_costruito", popola)
	_mondo.connect("blocco_scaricato", togli)
	var ts: Node = _auto("TimeSystem")
	if ts != null and ts.has_signal("momento_cambiato"):
		ts.momento_cambiato.connect(func(_m: String) -> void: _momento_nuovo())
	for b in (_mondo.get("_caricati") as Dictionary).keys():
		popola(b)


## I gruppi di un blocco adesso: [{chiave, tipo, sequenza, cella, bottino_di}]. Sempre gli stessi per lo stesso blocco e momento.
func previsti(b: Vector2i, momento: String = "") -> Array:
	var doc: Dictionary = _doc()
	var livello: String = str(_mondo.get("livello"))
	var lato: int = _lato()
	if momento.is_empty():
		momento = _momento()
	var out: Array = []
	var centro: Vector2i = b * lato + Vector2i(lato / 2, lato / 2)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([b, livello, "nemici"])
	for z in doc.get("zone" if livello == "superficie" else "sottosuolo", []):
		if _zona(centro, livello) != str(z["zona"]):
			continue
		var esce: bool = rng.randf() < float(z["probabilita"])
		var c: Vector2i = b * lato + Vector2i(rng.randi_range(2, lato - 3), rng.randi_range(2, lato - 3))
		var gruppi: Array = (z["gruppi"] as Array).filter(func(g): return _e_ora(g, momento))
		if gruppi.is_empty() or _vietata(c, livello) or _tranquilla(b, livello):
			continue
		var g: Dictionary = _scegli(gruppi, rng)
		if not esce:                                 # US-1507b: a volte uno da solo che gira
			var soli: Dictionary = doc.get("soli", {})
			if rng.randf() >= float(soli.get("probabilita", 0.0)):
				continue
			g = {"chi": [[(g["chi"] as Array)[0][0], 1, 1]], "sequenza": g["sequenza"], "override": soli.get("override", {})}
		_aggiungi(out, g, c, "%s:%s" % [livello, b], str(z.get("bottino_di", "")), rng, str(z["zona"]))
	for g in (_per_blocco.get(livello, {}) as Dictionary).get(b, []):
		if _e_ora(g["dati"], momento):
			_aggiungi(out, g["dati"], g["cella"], str(g["chiave"]), str((g["dati"] as Dictionary).get("bottino_di", "")), rng, "")
	return out


func popola(b: Vector2i) -> void:
	var gd: Node = _auto("GameData")
	if gd == null or _vivi.has(b):
		return
	var lista: Array = []
	for n in previsti(b):
		var chiave: String = str(n["chiave"])
		if _morti.has(chiave) and _giorno() - int(_morti[chiave]) < int(_doc().get("torna_dopo_giorni", 1)):
			continue
		var override: Dictionary = (n["override"] as Dictionary).duplicate(true)
		var drop: Dictionary = (gd.call("get_layout", str(n["bottino_di"])) as Dictionary).get("drop", {})
		if drop.has(str(n["sequenza"])):
			override["oggetti_a_morte"] = drop[str(n["sequenza"])]
		var e: Node2D = _mondo.call("crea_nemico", n, n["cella"], str(_mondo.get("livello")), override, "sparsi")
		e.connect("morto", func(_chi: Node) -> void: _morti[chiave] = _giorno())
		lista.append(e)
	_vivi[b] = lista


func togli(b: Vector2i) -> void:
	for e in _vivi.get(b, []):
		if is_instance_valid(e):
			(e as Node).queue_free()
	_vivi.erase(b)


func nemici() -> Array:
	var out: Array = []
	for lista in _vivi.values():
		out.append_array((lista as Array).filter(func(e): return is_instance_valid(e) and not e.is_queued_for_deletion()))
	return out


## Cambia il momento del giorno: i blocchi senza nessuno vicino si rifanno (chi e' in vista non sparisce sotto gli occhi).
func _momento_nuovo() -> void:
	var p: Node2D = get_tree().get_first_node_in_group("player") as Node2D if is_inside_tree() else null
	var tile: float = float(_mondo.get("tile"))
	for b in _vivi.keys():
		var centro: Vector2 = (Vector2(b) + Vector2(0.5, 0.5)) * _lato() * tile
		if p != null and p.global_position.distance_to(centro) < 1.6 * _lato() * tile:
			continue
		togli(b)
		popola(b)


# --- Interno ---------------------------------------------------------

func _prepara_luoghi() -> void:
	var gruppi: Array = _doc().get("luoghi", [])
	for i in gruppi.size():
		var g: Dictionary = gruppi[i]
		var posto: Dictionary = _posto(str(g["luogo"]))
		if posto.is_empty():
			continue
		var so: Array = g.get("scostamento", [0, 0])
		var c: Vector2i = (posto["cella"] as Vector2i) + Vector2i(int(so[0]), int(so[1]))
		var per: Dictionary = _per_blocco.get_or_add(posto["livello"], {})
		(per.get_or_add(Vector2i(floori(float(c.x) / _lato()), floori(float(c.y) / _lato())), []) as Array).append({"dati": g, "cella": c, "chiave": "luogo:%d" % i})


func _posto(nome: String) -> Dictionary:
	var d: Dictionary = _mondo.get("dati")
	for k in ["luoghi", "villaggi"]:
		if (d.get(k, {}) as Dictionary).has(nome):
			var q: Array = d[k][nome]
			return {"cella": Vector2i(int(q[0]), int(q[1])), "livello": "superficie"}
	var ing: Dictionary = (d.get("sottosuolo", {}) as Dictionary).get("ingressi", {})
	return {"cella": Vector2i(int(ing[nome][0]), int(ing[nome][1])), "livello": "sottosuolo"} if ing.has(nome) else {}


## La regione, o nel sottosuolo il tipo dell'ingresso piu' vicino (fogne, catacombe, ...).
func _zona(c: Vector2i, livello: String) -> String:
	if livello == "superficie":
		return str(_mondo.call("regione_a", c.x, c.y))
	var out: String = ""
	var meglio: int = 1 << 30
	for i in ((_mondo.get("dati") as Dictionary).get("sottosuolo", {}) as Dictionary).get("ingressi", {}).values():
		var d: int = (Vector2i(int(i[0]), int(i[1])) - c).length_squared()
		if d < meglio:
			meglio = d
			out = str(i[2])
	return out


## US-1507b: un'area del mondo senza nemici, per esplorare in pace. Sempre le stesse: il seme e' l'area.
func _tranquilla(b: Vector2i, livello: String) -> bool:
	var q: Dictionary = _doc().get("quiete", {})
	var lato: float = maxf(float(q.get("lato_blocchi", 1)), 1.0)
	var area := Vector2i(floori(b.x / lato), floori(b.y / lato))
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([area, livello, "quiete"])
	return rng.randf() < float(q.get("quota" if livello == "superficie" else "quota_sotto", 0.0))


## Vicino a un villaggio, alla partenza o a un'arena non ci va nessuno.
func _vietata(c: Vector2i, livello: String) -> bool:
	if livello != "superficie":
		return false
	var r: int = int(_doc().get("lontano_dai_villaggi", 0))
	for v in ((_mondo.get("dati") as Dictionary).get("villaggi", {}) as Dictionary).values():
		if (Vector2i(int(v[0]), int(v[1])) - c).length_squared() < r * r:
			return true
	return bool(_mondo.call("_nello_spiazzo", c))


func _vicino_alla_partenza(c: Vector2i) -> bool:
	var gd: Node = _auto("GameData")
	var r: float = float((gd.call("get_balance", "mondo") as Dictionary).get("raggio_partenza_senza_nemici", 0)) * float(_mondo.get("tile"))
	return ((Vector2(c) + Vector2(0.5, 0.5)) * float(_mondo.get("tile"))).distance_to(_mondo.call("partenza")) < r


func _aggiungi(out: Array, g: Dictionary, centro: Vector2i, chiave: String, bottino: String, rng: RandomNumberGenerator, regione: String) -> void:
	var prese: Dictionary = {}
	var i: int = 0
	var sopra: bool = str(_mondo.get("livello")) == "superficie"
	for chi in g["chi"]:
		for _k in rng.randi_range(int(chi[1]), int(chi[2])):
			var c: Vector2i = _mondo.call("cella_libera", centro + Vector2i(rng.randi_range(-3, 3), rng.randi_range(-3, 3)), prese, "", regione if sopra else "", 7)
			i += 1
			if _mondo.call("bloccata", c.x, c.y) or prese.has(c) or (sopra and (_vicino_alla_partenza(c) or _mondo.call("_in_una_casa", c.x, c.y))):
				continue
			prese[c] = true
			out.append({"chiave": "%s:%d" % [chiave, i], "tipo": str(chi[0]), "sequenza": int(g["sequenza"]), "cella": c, "bottino_di": bottino, "override": g.get("override", {})})


func _scegli(gruppi: Array, rng: RandomNumberGenerator) -> Dictionary:
	var tot: float = 0.0
	for g in gruppi:
		tot += float(g.get("peso", 1))
	var t: float = rng.randf() * tot
	for g in gruppi:
		t -= float(g.get("peso", 1))
		if t <= 0.0:
			return g
	return gruppi.back()


func _e_ora(g: Dictionary, momento: String) -> bool:
	return not g.has("momenti") or momento in (g["momenti"] as Array)


func _doc() -> Dictionary:
	var gd: Node = _auto("GameData")
	return gd.call("get_nemici_sparsi") if gd != null else {}


func _lato() -> int:
	return int(_mondo.get_script().get_script_constant_map().get("BLOCCO", 16))


func _momento() -> String:
	var ts: Node = _auto("TimeSystem")
	return str(ts.call("momento")) if ts != null else "mezzogiorno"


func _giorno() -> int:
	var ts: Node = _auto("TimeSystem")
	return int(ts.call("giorno")) if ts != null else 0


func _auto(nome: String) -> Node:
	return Engine.get_main_loop().root.get_node_or_null(nome)
