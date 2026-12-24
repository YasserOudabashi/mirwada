extends Area2D
## Arco offensivo di un attacco. Non ha vita propria: qualcuno la accende
## (attiva) e la spegne (disattiva) — per gli attacchi del giocatore lo fa
## la macchina di animazione sugli eventi hitbox_on / hitbox_off, cioe' dai
## frame di data/animations.json.
##
## Colpisce ogni Hurtbox che tocca UNA volta per attivazione. La forma e'
## un settore circolare (angolo, raggio) costruito a runtime nella direzione
## guardata; non si vede: il colpo lo disegna Vfx (fendente, pugno).
##
## Layer/mask: monitoring su mask 3 (le Hurtbox stanno sul layer 3).
##
## NIENTE class_name: coerente col progetto.

signal ha_colpito(bersaglio: Node, danno: float, tag_danno: String)

var _danno: float = 0.0
var _stagger: float = 0.0
var _origine: Node = null
var _tag: String = ""
var _colpiti: Array = []

var _forma: CollisionShape2D


func _ready() -> void:
	monitoring = false
	_costruisci(100.0, 22.0)
	disattiva()


## Ricostruisce il settore. angolo in gradi, raggio in px.
func configura(angolo: float, raggio: float) -> void:
	_costruisci(angolo, raggio)


## Accende la hitbox: da qui in avanti chi tocca viene colpito, una volta sola.
func attiva(danno: float, stagger: float, origine: Node, tag_danno: String = "") -> void:
	_danno = danno
	_stagger = stagger
	_origine = origine
	_tag = tag_danno
	_colpiti.clear()
	monitoring = true


func disattiva() -> void:
	monitoring = false


func _physics_process(_delta: float) -> void:
	if not monitoring:
		return
	for a in get_overlapping_areas():
		if not a.has_method("subisci") or _colpiti.has(a):
			continue
		_colpiti.append(a)
		a.call("subisci", _danno, _stagger, _origine, {"tag_danno": _tag})
		ha_colpito.emit(a, _danno, _tag)


func _costruisci(angolo: float, raggio: float) -> void:
	var passi: int = 12
	var mezza: float = deg_to_rad(clampf(angolo, 1.0, 360.0)) * 0.5
	var arco: PackedVector2Array = []
	for i in passi + 1:
		var t: float = -mezza + (2.0 * mezza) * (float(i) / float(passi))
		arco.append(Vector2(cos(t), sin(t)) * raggio)

	if _forma == null:
		_forma = CollisionShape2D.new()
		add_child(_forma)
	# Un settore fino a ~180 gradi e' convesso col vertice al centro; oltre
	# non lo e' piu' -> cerchio pieno. Cosi' anche gli attacchi ad ampio
	# raggio dei nemici hanno una forma valida.
	if angolo >= 180.0:
		var c := CircleShape2D.new()
		c.radius = raggio
		_forma.shape = c
	else:
		var poly := ConvexPolygonShape2D.new()
		var punti: PackedVector2Array = [Vector2.ZERO]
		punti.append_array(arco)
		poly.points = punti
		_forma.shape = poly
