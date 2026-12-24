extends Node2D
## US-1508: una zona di una mossa di un boss (data/schema/boss_moves.json). Si vede a terra dal primo istante: il bordo
## e' il pericolo, il riempimento cresce e quando lo riempie arriva il colpo. Colpisce il giocatore una volta sola, se e'
## dentro mentre la zona e' attiva, passando per la sua Hurtbox (parata e schivata valgono come per ogni colpo).
## La crea e la configura scripts/boss_mosse.gd.
##
## NIENTE class_name: coerente col progetto.

signal colpita(zona: Node2D)               # e' arrivato il colpo (anche a vuoto): qui parte l'effetto
signal presa(zona: Node2D)                 # ha colpito il giocatore

var z: Dictionary = {}                     # la zona dei dati
var verso: float = 0.0                     # radianti
var attesa: float = 0.6                    # secondi fino al colpo
var dura: float = 0.12                     # secondi in cui resta attiva
var danno: float = 0.0
var stagger: float = 0.0
var tag_danno: String = ""
var colore: Color = Color("#e43b44")
var boss: Node = null
var bersaglio: Node2D = null

var _t: float = 0.0
var _scattata: bool = false
var _preso: bool = false


func _ready() -> void:
	z_index = -4                           # a terra, come il bordo dell'arena
	var m := CanvasItemMaterial.new()      # di notte la luce del mondo non li spegne: un segnale si legge sempre
	m.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = m


func _physics_process(delta: float) -> void:
	_t += delta
	queue_redraw()
	if _t < attesa:
		return
	if not _scattata:
		_scattata = true
		colpita.emit(self)
	if not _preso and is_instance_valid(bersaglio) and dentro(bersaglio.global_position):
		_colpisci()
	if _t >= attesa + dura:
		queue_free()


func _colpisci() -> void:
	var hb: Node = bersaglio.get_node_or_null("Hurtbox")
	if hb == null or bool(hb.get("_invulnerabile")):       # la schivata la attraversa
		return
	_preso = true
	hb.call("subisci", danno, stagger, boss, {"tag_danno": tag_danno})
	presa.emit(self)


## Il raggio dell'onda in questo istante (solo anello).
func raggio_onda() -> float:
	var k: float = clampf((_t - attesa) / maxf(dura, 0.01), 0.0, 1.0)
	return lerpf(float(z.get("raggio_da", 0.0)), float(z.get("raggio", 0.0)), k)


func dentro(punto: Vector2) -> bool:
	var d: Vector2 = punto - global_position
	match str(z.get("forma", "")):
		"cerchio":
			return d.length() <= float(z.get("raggio", 0.0))
		"cono":
			return d.length() <= float(z.get("raggio", 0.0)) \
				and absf(angle_difference(verso, d.angle())) <= deg_to_rad(float(z.get("gradi", 60.0))) * 0.5
		"linea":
			var l: Vector2 = d.rotated(-verso)
			return l.x >= 0.0 and l.x <= float(z.get("lunga", 0.0)) and absf(l.y) <= float(z.get("larga", 0.0)) * 0.5
		"anello":
			return absf(d.length() - raggio_onda()) <= float(z.get("spesso", 10.0)) * 0.5
	return false


func _draw() -> void:
	var k: float = clampf(_t / maxf(attesa, 0.01), 0.0, 1.0)
	var piena := Color(colore, 0.16 + 0.26 * k)
	if z.has("colore"):                    # il buio dell'occhio di bue: il riempimento e' suo, e resta anche nel colpo
		piena = Color(Color(str(z["colore"])), 0.25 + 0.5 * k)
	var bordo := Color(colore, 0.95)
	var ink := Color(0.094, 0.078, 0.145, 0.85)
	if _scattata and not z.has("colore"):
		piena = Color(1, 1, 1, 0.3)
	match str(z.get("forma", "")):
		"cerchio":
			var r: float = float(z.get("raggio", 0.0))
			draw_circle(Vector2.ZERO, r * (1.0 if _scattata else k), piena)
			_arco(r, 0.0, TAU, ink, bordo)
		"cono":
			var r2: float = float(z.get("raggio", 0.0))
			var m: float = deg_to_rad(float(z.get("gradi", 60.0))) * 0.5
			var p: PackedVector2Array = [Vector2.ZERO]
			for i in 17:
				p.append(Vector2.from_angle(verso - m + 2.0 * m * i / 16.0) * r2 * (1.0 if _scattata else maxf(k, 0.05)))
			draw_colored_polygon(p, piena)
			_arco(r2, verso - m, verso + m, ink, bordo)
			for s in [-m, m]:
				_riga(Vector2.ZERO, Vector2.from_angle(verso + s) * r2, ink, bordo)
		"linea":
			var u := Vector2.from_angle(verso)
			var n: Vector2 = u.orthogonal() * float(z.get("larga", 0.0)) * 0.5
			var l: float = float(z.get("lunga", 0.0))
			var a: float = l * (1.0 if _scattata else maxf(k, 0.02))
			draw_colored_polygon(PackedVector2Array([-n, n, n + u * a, -n + u * a]), piena)
			for s in [-1.0, 1.0]:
				_riga(n * s, n * s + u * l, ink, bordo)
			_riga(-n + u * l, n + u * l, ink, bordo)
		"anello":
			var sp: float = float(z.get("spesso", 10.0))
			var fermo: bool = is_equal_approx(float(z.get("raggio_da", 0.0)), float(z.get("raggio", 0.0)))
			if _scattata or fermo:             # la fascia che colpisce: ferma (ciambella col buco sicuro) o in viaggio
				var ro: float = maxf(raggio_onda(), 1.0)
				draw_arc(Vector2.ZERO, ro, 0.0, TAU, 48, piena if fermo or z.has("colore") else Color(colore, 0.35), sp)
				for b in [ro - sp * 0.5, ro + sp * 0.5]:
					if b > 0.5:
						_arco(b, 0.0, TAU, ink, bordo)
			else:                          # dove comincia e fin dove arriva
				_arco(maxf(float(z.get("raggio_da", 0.0)), 6.0), 0.0, TAU * k, ink, bordo)
				_arco(float(z.get("raggio", 0.0)), 0.0, TAU, ink, Color(colore, 0.5))


func _arco(r: float, da: float, a: float, ink: Color, c: Color) -> void:
	draw_arc(Vector2.ZERO, r, da, a, 40, ink, 3.0)
	draw_arc(Vector2.ZERO, r, da, a, 40, c, 1.5)


func _riga(a: Vector2, b: Vector2, ink: Color, c: Color) -> void:
	draw_line(a, b, ink, 3.0)
	draw_line(a, b, c, 1.5)
