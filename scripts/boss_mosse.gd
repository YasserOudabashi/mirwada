extends Node2D
## US-1508: le mosse di un boss (balance.json boss.<id>.mosse, vocabolario in data/schema/boss_moves.json). Sta dentro
## scripts/boss.gd. Ogni tanto, ad arena chiusa, sceglie una mossa fra quelle della fase in cui e' (mai la stessa due volte
## di fila), fa partire la sua animazione e accende le sue zone a terra; all'evento "colpo" dell'animazione le zone
## colpiscono e la mossa fa il resto: salta, carica, tira a se', cura, chiama qualcuno. Poi il boss resta scoperto.
## Nessun boss ha codice suo: qui non c'e' un id di boss.
##
## NIENTE class_name: coerente col progetto.

signal mossa_cominciata(id: String)
signal mossa_finita(id: String)

const Zona := preload("res://scripts/boss_zona.gd")

var boss: Node2D = null                    # scripts/boss.gd
var nemico: Node2D = null                  # scripts/enemy.gd
var bersaglio: Node2D = null
var rng := RandomNumberGenerator.new()

var corrente: Dictionary = {}
var prossima: String = ""                  # la mossa che apre una fase (balance.json fasi[].mossa): appena il boss e' libero
var _ultima: String = ""
var _pausa: float = 0.0                    # secondi fino alla prossima mossa
var _ricariche: Dictionary = {}            # id -> secondi
var _zone: Array = []
var _cura_resta: float = 0.0
var _carica_v: Vector2 = Vector2.ZERO
var _mira: Vector2 = Vector2.INF           # dove si e' accesa l'ultima zona sul giocatore: li' salta il boss


func _ready() -> void:
	rng.randomize()
	_pausa = _intervallo()
	nemico.connect("mossa_evento", _su_evento)
	nemico.connect("mossa_finita", _su_finita)
	nemico.connect("stato_cambiato", _su_stato)


func _mosse() -> Array:
	return (boss.get("dati") as Dictionary).get("mosse", [])


func _intervallo() -> float:
	var r: Array = (boss.get("dati") as Dictionary).get("ogni_s", [2.0, 3.5])
	return rng.randf_range(float(r[0]), float(r[1]))


func _physics_process(delta: float) -> void:
	for id in _ricariche.keys():
		_ricariche[id] = maxf(float(_ricariche[id]) - delta, 0.0)
	if not corrente.is_empty():
		_durante(delta)
		return
	if not bool(boss.get("arena_chiusa")) or not bool(nemico.call("puo_fare_una_mossa")):
		return
	if not prossima.is_empty():
		for m in _mosse():
			if str(m["id"]) == prossima:
				prossima = ""
				comincia(m)
				return
	_pausa -= delta
	if _pausa <= 0.0:
		var m: Dictionary = scegli()
		if m.is_empty():
			_pausa = 0.4
		else:
			comincia(m)


## Le mosse che adesso si possono fare: della fase, alla distanza giusta, ricaricate, non l'ultima fatta.
func possibili() -> Array:
	var fase: int = int(boss.get("fase"))
	var dist: float = nemico.global_position.distance_to(bersaglio.global_position) if is_instance_valid(bersaglio) else 0.0
	var out: Array = []
	for m in _mosse():
		var d: Array = m.get("distanza", [0, 9999])
		if fase >= int(m.get("dalla_fase", 0)) and fase <= int(m.get("fino_fase", 99)) \
				and float(m.get("peso", 1.0)) > 0.0 and dist >= float(d[0]) and dist <= float(d[1]) and float(_ricariche.get(m["id"], 0.0)) <= 0.0:
			out.append(m)
	var altre: Array = out.filter(func(m): return str(m["id"]) != _ultima)
	return altre if not altre.is_empty() else out


func scegli() -> Dictionary:
	var p: Array = possibili()
	var tot: float = 0.0
	for m in p:
		tot += float(m.get("peso", 1.0))
	var x: float = rng.randf() * tot
	for m in p:
		x -= float(m.get("peso", 1.0))
		if x <= 0.0:
			return m
	return {}


## Comincia la mossa: animazione, segnale sonoro e zone (che sanno gia' fra quanto arriva il colpo).
func comincia(m: Dictionary) -> void:
	if not is_instance_valid(bersaglio):
		bersaglio = get_tree().get_first_node_in_group("player") as Node2D
	corrente = m
	_mira = Vector2.INF
	_ultima = str(m["id"])
	_ricariche[_ultima] = float(m.get("ricarica_s", 0.0))
	var fino_al_colpo: float = nemico.call("comincia_mossa", str(m["anim"]))
	var am: Node = get_node_or_null("/root/AudioManager")
	if am != null:
		am.call("tell", str(m.get("tell", "wind_up_heavy")), nemico.global_position)
	_cura_resta = float(m.get("cura", 0.0))
	for z in m.get("zone", []):
		_accendi(z, fino_al_colpo)
	mossa_cominciata.emit(_ultima)


# --- Zone --------------------------------------------------------------------------------------------------------------

## Accende le copie di una zona: "n" volte, ognuna "passo_ms" dopo la precedente. Con "avviso_ms" il segnale si accende
## solo quel tanto prima del colpo (e chi mira al giocatore mira a dove sta in quel momento).
func _accendi(z: Dictionary, fino_al_colpo: float) -> void:
	var n: int = maxi(int(z.get("n", 1)), 1)
	var base: Vector2 = bersaglio.global_position if is_instance_valid(bersaglio) else nemico.global_position
	for i in n:
		var colpo: float = maxf(fino_al_colpo + (float(z.get("ritardo_ms", 0.0)) + i * float(z.get("passo_ms", 0.0))) / 1000.0, 0.05)
		var avviso: float = minf(float(z.get("avviso_ms", 99999.0)) / 1000.0, colpo)
		if avviso >= colpo - 0.001:
			_una_zona(z, i, n, colpo, base)
		else:
			var t := get_tree().create_timer(colpo - avviso, false, true)
			var m: Dictionary = corrente
			t.timeout.connect(func() -> void:
				if is_inside_tree() and corrente == m and is_instance_valid(bersaglio):
					_una_zona(z, i, n, avviso, bersaglio.global_position))


func _una_zona(z: Dictionary, i: int, n: int, attesa: float, mira: Vector2) -> void:
	var posto: Dictionary = dove(z, i, n, mira)
	var q: Node2D = Zona.new()
	q.set("z", z)
	q.set("verso", posto["verso"])
	q.set("attesa", attesa)
	q.set("dura", float(z.get("dura_ms", 120.0)) / 1000.0)
	var danno: float = float(corrente.get("danno", (nemico.get("_cfg") as Dictionary).get("danno_attacco", 10.0)))
	q.set("danno", danno * float(z.get("danno_x", 1.0)))
	q.set("stagger", float(corrente.get("stagger", 10.0)))
	q.set("tag_danno", str(corrente.get("tag_danno", "fisico")))
	q.set("colore", Color(str((boss.get("dati") as Dictionary).get("colore_zone", "#e43b44"))))
	q.set("boss", nemico)
	q.set("bersaglio", bersaglio)
	q.connect("colpita", _su_zona_colpita)
	q.connect("presa", _su_zona_presa.bind(corrente))
	nemico.get_parent().add_child(q)
	q.global_position = posto["p"]
	if str(z.get("dove", "")) == "giocatore":
		_mira = posto["p"]
	_zone.append(q)


## Punto e verso della copia i-esima di una zona.
func dove(z: Dictionary, i: int, n: int, mira: Vector2) -> Dictionary:
	var qui: Vector2 = nemico.global_position
	var u: Vector2 = qui.direction_to(mira) if qui.distance_to(mira) > 0.5 else Vector2.DOWN
	var giro: float = deg_to_rad(float(z.get("giro", 0.0)))
	var a: float = u.angle() + giro
	var centro: Vector2 = boss.get("centro")
	var raggio: float = float(((boss.get("dati") as Dictionary).get("arena", {}) as Dictionary).get("raggio", 160.0))
	match str(z.get("dove", "boss")):
		"giocatore":
			return {"p": mira, "verso": a}
		"davanti":
			return {"p": qui + Vector2.from_angle(a) * float(z.get("distanza", 40.0)), "verso": a}
		"fila":
			return {"p": qui + Vector2.from_angle(a) * float(z.get("passo", 24.0)) * (i + 1), "verso": a}
		"attorno":
			var b: float = TAU * i / n + giro
			var p: Vector2 = mira + Vector2.from_angle(b) * float(z.get("distanza", 40.0))
			p = centro + (p - centro).limit_length(raggio - 14.0)          # sempre dentro l'arena
			return {"p": p, "verso": (mira - p).angle()}
		"a_caso":
			return {"p": centro + Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * raggio * 0.9, "verso": a}
		"arena":
			if str(z.get("forma", "")) != "linea":
				return {"p": centro, "verso": a}
			var asse: Vector2 = Vector2.from_angle(giro)            # strisce ferme rispetto al mondo, non al giocatore
			var lato: Vector2 = asse.orthogonal() * float(z.get("passo", 40.0)) * (i - (n - 1) / 2.0)
			return {"p": centro + lato - asse * float(z.get("lunga", raggio * 2.0)) * 0.5, "verso": giro}
	# "boss": con piu' copie si aprono a ventaglio di "giro" gradi l'una
	return {"p": qui, "verso": (u.angle() + giro * (i - (n - 1) / 2.0) if n > 1 else a) + deg_to_rad(float(z.get("sfasa", 0.0)))}


func _su_zona_colpita(q: Node2D) -> void:
	var z: Dictionary = q.get("z")
	var e: Dictionary = z.get("effetto", {})
	var vfx: Node = get_node_or_null("/root/Vfx")
	if e.is_empty() or vfx == null:
		return
	vfx.call("effetto_mossa", e, q.global_position, float(q.get("verso")) if bool(e.get("gira", false)) else 0.0,
		nemico.get_parent())


## Presa: il boss la tira a se' e le mette addosso lo status della mossa.
func _su_zona_presa(_q: Node2D, m: Dictionary) -> void:
	var tira: float = float(m.get("tira", 0.0))
	if tira > 0.0 and is_instance_valid(bersaglio):
		var d: Vector2 = nemico.global_position - bersaglio.global_position
		var t := create_tween()
		t.tween_property(bersaglio, "global_position", bersaglio.global_position + d.normalized() * minf(tira, maxf(d.length() - 22.0, 0.0)), 0.22)
	var st: Dictionary = m.get("status", {})
	var stats: Node = bersaglio.get_node_or_null("StatsComponent")
	if not st.is_empty() and stats != null and stats.has_method("applica_status"):
		stats.call("applica_status", str(st["id"]), float(st.get("durata_s", -1.0)))


# --- Durante e dopo -----------------------------------------------------------------------------------------------------

func _durante(delta: float) -> void:
	if _cura_resta > 0.0:                                  # si cura finche' la mossa dura: rompergli la postura la ferma
		var st: Node = nemico.get_node("StatsComponent")
		var q: float = minf(_cura_resta, float(corrente["cura"]) * delta / maxf(float(nemico.call("durata_mossa")), 0.1))
		_cura_resta -= q
		st.set("hp", minf(float(st.get("hp")) + q * st.call("get_stat", "hp_max"), st.call("get_stat", "hp_max")))
	if _carica_v != Vector2.ZERO:
		nemico.set("mossa_velocita", _carica_v)


func _su_evento(nome: String) -> void:
	if corrente.is_empty():
		return
	if nome == "colpo":
		if corrente.has("salto"):
			_salta(str(corrente["salto"]))
		if corrente.has("carica"):
			var c: Dictionary = corrente["carica"]
			for i in int(c.get("volte", 1)):              # la seconda volta riparte da dov'e' arrivato (il riporto)
				if i == 0:
					_parte(c)
				else:
					var m: Dictionary = corrente
					get_tree().create_timer(i * float(c.get("ogni_s", 1.0)), false, true).timeout.connect(func() -> void:
						if is_inside_tree() and corrente == m:
							_parte(c))
		if corrente.has("evoca"):
			var g: Dictionary = corrente["evoca"]
			var vivi: int = get_tree().get_nodes_in_group("gregari").filter(func(x: Node) -> bool: return str(x.call("stato")) != "MORTO").size()
			for k in mini(int(g.get("quanti", 1)), maxi(int(g.get("max", 4)) - vivi, 0)):
				boss.call("_gregario", str(g["tipo"]), k, int(g.get("quanti", 1)))
	elif nome == "fine_carica":
		_ferma_carica()


func _parte(c: Dictionary) -> void:
	var u: Vector2 = nemico.global_position.direction_to(bersaglio.global_position) if is_instance_valid(bersaglio) else Vector2.DOWN
	_carica_v = u * float(c.get("velocita", 260.0))
	get_tree().create_timer(float(c.get("durata_s", 0.4)), false, true).timeout.connect(_ferma_carica)


func _ferma_carica() -> void:
	_carica_v = Vector2.ZERO
	if is_instance_valid(nemico):
		nemico.set("mossa_velocita", Vector2.ZERO)


## Dove ricompare un boss che sparisce: sul giocatore, alle sue spalle, al centro dell'arena o al posto di un gregario.
func _salta(a: String) -> void:
	var p: Vector2 = nemico.global_position
	match a:
		"giocatore":
			p = _mira if _mira != Vector2.INF else p
		"dietro":
			if is_instance_valid(bersaglio):
				var u: Vector2 = nemico.global_position.direction_to(bersaglio.global_position)
				p = bersaglio.global_position + u * 34.0
		"centro":
			p = boss.get("centro")
		"gregario":
			var g: Array = get_tree().get_nodes_in_group("gregari")
			if not g.is_empty():
				var altro: Node2D = g[rng.randi() % g.size()]
				p = altro.global_position
				altro.global_position = nemico.global_position
	var raggio: float = float(((boss.get("dati") as Dictionary).get("arena", {}) as Dictionary).get("raggio", 160.0))
	var centro: Vector2 = boss.get("centro")
	nemico.global_position = centro + (p - centro).limit_length(raggio - 12.0)


func _su_finita() -> void:
	if corrente.is_empty():
		return
	var id: String = _ultima
	nemico.call("chiudi_mossa", float(corrente.get("recupero_s", 0.9)))
	_chiudi(false)
	mossa_finita.emit(id)


## Postura rotta o morto nel mezzo di una mossa: le zone non ancora scattate si spengono.
func _su_stato(nuovo: String) -> void:
	if not corrente.is_empty() and nuovo in ["STAGGER", "MORTO"]:
		_chiudi(true)


func _chiudi(spegni: bool) -> void:
	corrente = {}
	_cura_resta = 0.0
	_ferma_carica()
	_pausa = _intervallo()
	if spegni:
		for q in _zone:
			if is_instance_valid(q) and not bool(q.get("_scattata")):
				q.queue_free()
	_zone = _zone.filter(func(q): return is_instance_valid(q) and not q.is_queued_for_deletion())
