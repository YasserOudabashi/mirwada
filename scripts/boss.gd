extends Node2D
## US-1505: un boss e' un dato (balance.json boss.<id>). Questo nodo sta dentro un nemico (enemy.gd) e gli aggiunge:
## - la vita moltiplicata (vita_x);
## - le fasi a soglie di vita: entrando in una fase, la sua "cfg" (chiavi di nemico_base: tell, danno, recupero...)
##   si somma alla configurazione del nemico e arrivano i suoi gregari (tipi di nemici_tipi) attorno al boss;
## - l'arena: quando il boss ti affronta si chiude un cerchio (raggio nei dati) che non si puo' lasciare; si riapre
##   quando il boss muore, quando muori tu o se finisci lontano (una porta, un teletrasporto);
## - la barra del boss nell'HUD col suo nome (gruppo "hud": mostra_boss / nascondi_boss).
## - le mosse sue (US-1508, scripts/boss_mosse.gd) e la sua figura (animations.json, categoria boss_<id>).
## Nessun boss ha codice suo: tutto quello che cambia sta nei dati.
##
## NIENTE class_name: coerente col progetto.

signal fase_cambiata(indice: int)
signal arena_cambiata(chiusa: bool)

var boss_id: String = ""
var dati: Dictionary = {}
var fase: int = -1                  # -1: l'arena non si e' ancora chiusa
var arena_chiusa: bool = false
var centro: Vector2 = Vector2.ZERO
var mosse: Node2D = null            # US-1508, solo se il boss ha mosse e figura

var _nemico: Node2D = null
var _stats: Node = null
var _player: Node2D = null
var _anello: Node2D = null


## Mette il boss dentro un nemico appena creato da un layout (mondo.gd per il mondo, interior_scene.gd per i varchi).
static func monta(e: Node, spec: Dictionary) -> void:
	if not spec.has("boss"):
		return
	var b: Node2D = load("res://scripts/boss.gd").new()
	b.name = "Boss"
	b.set("boss_id", str(spec["boss"]))
	_vesti(e, str(spec["boss"]))
	e.add_child(b)


## US-1508: la figura del boss, se ha i suoi fogli. Sono gia' grandi: la scala del layout non serve piu', crescono il corpo
## e la zona che si colpisce (dati: "corpo", quante volte quelli di un nemico comune).
static func _vesti(e: Node, id: String) -> void:
	var gd: Node = Engine.get_main_loop().root.get_node_or_null("GameData")
	var categoria: String = "boss_" + id
	if gd == null or (gd.call("animation_names", categoria) as Array).is_empty():
		return
	e.set("figura", categoria)
	(e as Node2D).scale = Vector2.ONE
	var k: float = float(((gd.call("get_balance", "boss") as Dictionary).get(id, {}) as Dictionary).get("corpo", 2.2))
	for n in ["CollisionShape2D", "Hurtbox/CollisionShape2D"]:
		(e.get_node(n) as Node2D).scale = Vector2.ONE * k
		(e.get_node(n) as Node2D).position *= k
	if e.is_node_ready():                                 # il mondo lo mette nell'albero prima di sapere che e' un boss
		e.get_node("AnimationMachine").call("configura", categoria)


## Un boss battuto non torna (bestiario dell'utente): WorldState lo ricorda, anche nel salvataggio.
static func vinto(spec: Dictionary) -> bool:
	var ws: Node = Engine.get_main_loop().root.get_node_or_null("WorldState")
	return spec.has("boss") and ws != null and bool(ws.call("preso", "boss:" + str(spec["boss"])))


func _ready() -> void:
	_nemico = get_parent() as Node2D
	var gd: Node = get_node_or_null("/root/GameData")
	dati = ((gd.call("get_balance", "boss") as Dictionary).get(boss_id, {}) as Dictionary) if gd != null else {}
	_stats = _nemico.get_node_or_null("StatsComponent")
	if dati.is_empty() or _stats == null:
		push_warning("[Boss] '%s' senza dati in balance.json boss" % boss_id)
		return
	_nemico.add_to_group("boss")
	(_nemico.get("_cfg") as Dictionary)["name_i18n"] = str(dati.get("name_i18n", ""))
	var etichetta: Node = _nemico.get_node_or_null("Nome")      # il nome del boss sta nella sua barra in alto
	if etichetta != null:
		etichetta.queue_free()
	_stats.call("set_base", "hp_max", _stats.call("get_base", "hp_max") * float(dati.get("vita_x", 1.0)))
	_stats.set("hp", _stats.get_stat("hp_max"))
	_stats.hp_changed.connect(_su_vita)
	if not _fasi().is_empty():                            # gia' seduto prima che cominci
		_nemico.get_node("AnimationMachine").set("alias", (_fasi()[0] as Dictionary).get("anim", {}))
	if not (dati.get("mosse", []) as Array).is_empty() and not str(_nemico.get("figura")).is_empty():
		mosse = preload("res://scripts/boss_mosse.gd").new()
		mosse.name = "Mosse"
		mosse.set("boss", self)
		mosse.set("nemico", _nemico)
		add_child(mosse)
	_stats.died.connect(_apri)
	_stats.died.connect(func() -> void:
		var ws: Node = get_node_or_null("/root/WorldState")
		if ws != null:
			ws.call("prendi", "boss:" + boss_id))


func _fasi() -> Array:
	return dati.get("fasi", [])


## La fase giusta per la vita che resta (0..1): l'ultima la cui soglia "da" e' sopra o uguale.
func fase_per(frazione: float) -> int:
	var f := 0
	for i in _fasi().size():
		if frazione <= float((_fasi()[i] as Dictionary).get("da", 1.0)) + 0.0001:
			f = i
	return f


func _su_vita(hp: float, hp_max: float) -> void:
	if hp <= 0.0 or fase < 0:
		return
	var nuova: int = fase_per(hp / maxf(hp_max, 1.0))
	while fase < nuova:                                   # un colpo grosso puo' saltare una fase: le fa tutte
		_entra(fase + 1)


func _entra(i: int) -> void:
	fase = i
	var f: Dictionary = _fasi()[i]
	(_nemico.get("_cfg") as Dictionary).merge((f.get("cfg", {}) as Dictionary).duplicate(true), true)
	_nemico.get_node("AnimationMachine").set("alias", f.get("anim", {}))     # US-1513: seduto, poi in piedi
	if f.has("lascia"):
		_lascia(str(f["lascia"]))
	if mosse != null and f.has("mossa"):                  # la fase si apre con la sua mossa, appena puo'
		mosse.set("prossima", str(f["mossa"]))
	var g: Dictionary = f.get("gregari", {})
	for k in int(g.get("quanti", 0)):
		_gregario(str(g.get("tipo", "")), k, int(g.get("quanti", 0)))
	var vfx: Node = get_node_or_null("/root/Vfx")
	if vfx != null:
		vfx.call("evento_combat", "posture_break", _nemico)
	fase_cambiata.emit(i)


## Qualcosa che resta al suo posto quando il boss se ne va (il trono): un disegno fermo, coi piedi dov'era lui.
func _lascia(foglio: String) -> void:
	var p := "res://assets/vfx/%s.png" % foglio
	if not ResourceLoader.exists(p):
		return
	var s := Sprite2D.new()
	s.texture = load(p)
	s.scale = Vector2(0.5, 0.5)
	s.offset = Vector2(0, -float(s.texture.get_height()) / 2.0)
	_nemico.get_parent().add_child(s)
	s.global_position = _nemico.global_position + Vector2(0, -1)      # dietro di lui
	s.add_to_group("lasciti")


## I gregari escono in cerchio attorno al boss, della sua Sequenza, e si accorgono subito del giocatore.
func _gregario(tipo: String, k: int, n: int) -> void:
	var e: Node2D = preload("res://scenes/enemy.tscn").instantiate()
	e.set("tipo", tipo)
	e.set("override", {"attesa_iniziale_s": 0.0, "drop_probabilita": 0.0})
	var a: float = TAU * float(k) / float(maxi(n, 1))
	e.position = _nemico.position + Vector2(cos(a), sin(a)) * float(dati.get("gregari_distanza", 40.0))
	e.add_to_group("gregari")
	_nemico.get_parent().add_child(e)
	var seq: int = int(_nemico.get("sequenza"))
	e.set("sequenza", seq)
	e.get_node("StatsComponent").call("configure_from_balance", seq)


func _physics_process(_delta: float) -> void:
	if not is_instance_valid(_player):                   # il mondo si popola prima che arrivi il giocatore
		_player = get_tree().get_first_node_in_group("player") as Node2D
	if mosse != null:
		mosse.set("bersaglio", _player)
	if dati.is_empty() or not is_instance_valid(_player):
		return
	var a: Dictionary = dati.get("arena", {})
	var raggio: float = float(a.get("raggio", 160.0))
	if not arena_chiusa and dati.has("quando"):
		_mostra(compare())
		if not _presente:
			return
	if not arena_chiusa:
		if bool(_nemico.call("_ingaggiato")) and not bool(_stats.call("is_dead")):
			_chiudi()
		return
	var pstats: Node = _player.get_node_or_null("StatsComponent")
	var d: Vector2 = _player.global_position - centro
	if (pstats != null and bool(pstats.call("is_dead"))) or d.length() > raggio * float(a.get("fuga_x", 3.0)):
		_apri()                                           # morto, o portato lontano (porta, teletrasporto)
	elif d.length() > raggio:                             # il bordo non si passa
		_player.global_position = centro + d.normalized() * raggio


var _presente: bool = true


## US-1515: certi boss ci sono solo in certe ore e con certe lune (balance.json boss.<id>.quando; data/schema/time.json).
func compare() -> bool:
	var q: Dictionary = dati.get("quando", {})
	var ts: Node = get_node_or_null("/root/TimeSystem")
	return ts == null or ((not q.has("momenti") or (q["momenti"] as Array).has(str(ts.call("momento")))) \
			and (not q.has("lune") or (q["lune"] as Array).has(str(ts.call("fase_lunare")))))


func _mostra(si: bool) -> void:
	if si == _presente:
		return
	_presente = si
	_nemico.set_physics_process(si)                       # chi non c'e' non insegue e non si colpisce
	_nemico.get_node("Hurtbox").set_deferred("monitorable", si)
	create_tween().tween_property(_nemico, "modulate:a", 1.0 if si else 0.0, 0.8 if si else 0.01)


func _chiudi() -> void:
	arena_chiusa = true
	centro = _nemico.global_position
	_anello = preload("res://scripts/boss_arena.gd").new()
	_anello.set("raggio", float((dati.get("arena", {}) as Dictionary).get("raggio", 160.0)))
	_anello.set("colore", Color(str((dati.get("arena", {}) as Dictionary).get("colore", "#e43b44"))))
	_nemico.get_parent().add_child(_anello)
	_anello.global_position = centro
	if fase < 0:
		_entra(0)
	_su_vita(float(_stats.get("hp")), _stats.get_stat("hp_max"))     # i colpi presi prima di chiuderla
	get_tree().call_group("hud", "mostra_boss", str(_nemico.call("nome")), _stats)
	arena_cambiata.emit(arena_chiusa)


func _apri() -> void:
	if not arena_chiusa:
		return
	arena_chiusa = false
	if is_instance_valid(_anello):
		_anello.queue_free()
	get_tree().call_group("hud", "nascondi_boss")
	arena_cambiata.emit(arena_chiusa)

