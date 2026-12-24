extends AnimatedSprite2D
## Macchina di animazione generica, guidata da data/animations.json via
## AnimationSpec. NON conosce nessuna animazione per nome: costruisce lo
## SpriteFrames a runtime dagli spritesheet placeholder e riproduce cio' che
## il JSON dichiara. Cambiare un fps o un indice di frame nel JSON (e premere
## F5) cambia la resa senza ricompilare.
##
## Emette segnali per gli eventi per frame (footstep, hitbox_on/off,
## tell_audio, tell_visivo, ability_release...) e per il cambio di fase del
## combat. iframe_window e finestra_perfetta restano interrogabili tramite
## spec_corrente(), per il dash di US-009 e la parata di US-010.
##
## NIENTE class_name: coerente col progetto, i test fanno preload.

signal evento_frame(nome: String)
signal fase_cambiata(fase: String)
signal animazione_finita(stato: String)
## Emesso quando il frame corrente entra/esce dalla finestra iframe_da..a
## (US-009) o da finestra_perfetta (US-010).
signal finestra_cambiata(nome: String, attiva: bool)

const AnimationSpec := preload("res://scripts/animation_spec.gd")
## Un tile e' 32 unita' di gioco: lo sprite si scala per occupare sempre un
## tile, qualunque sia la dimensione_frame dei dati (64 px -> scala 0.5).
const UNITA_TILE := 32.0

var _categoria: String = ""
## Specie o variante del disegno (es. l'id del pet): stessi tempi della
## categoria, fogli propri. Vuoto = i fogli della categoria.
var _aspetto: String = ""
var _stato: String = ""
var _nome_foglio: String = ""                 # l'animazione dei fogli che si vede adesso (di solito = _stato)
var _spec: RefCounted = null
var _ultima_fase: String = ""
var _ultimo_frame_visto: int = -1
var _invuln_attiva: bool = false
var _parata_attiva: bool = false
## Ombra a terra (vfx.json.ombra_terra): figlia disegnata dietro lo sprite,
## non risente di self_modulate (il lampo) ma segue modulate (dissolvenze).
var _ombra: Node2D = null
var _ombra_raggi: Vector2 = Vector2.ZERO
var _ombra_colore: Color = Color(0, 0, 0, 0)
var _lampo: Tween = null
## US-8B50: unita' in piu' sopra i piedi quando l'aspetto ha celle piu' grandi (una forma piu' grande): nome e icone
## sopra la testa salgono di tanto.
var alto_in_piu: float = 0.0


## Connette i segnali una volta sola. Chiamato da configura() e non da
## _ready() cosi' la macchina e' usabile anche fuori dall'albero (test).
func _assicura_connessioni() -> void:
	if not frame_changed.is_connected(_su_frame_cambiato):
		frame_changed.connect(_su_frame_cambiato)
	if not animation_finished.is_connected(_su_animazione_finita):
		animation_finished.connect(_su_animazione_finita)
	var gd: Node = _game_data()
	if gd != null and gd.has_signal("data_reloaded") \
			and not gd.data_reloaded.is_connected(_su_dati_ricaricati):
		gd.data_reloaded.connect(_su_dati_ricaricati)


func _su_animazione_finita() -> void:
	animazione_finita.emit(_stato)


func _su_dati_ricaricati(_files: int, _errors: int) -> void:
	if not _categoria.is_empty():
		configura(_categoria, _aspetto)


## Costruisce lo SpriteFrames per tutte le animazioni della categoria
## ("personaggio", "nemico_base", "pet"). Una sotto-animazione per direzione
## sulle animazioni direzionali ("<nome>_<dir>"), una sola ("<nome>") sulle
## altre. aspetto (facoltativo) sceglie i fogli "<categoria>_<aspetto>_<nome>";
## se mancano si ripiega su "<categoria>_<nome>".
func configura(categoria: String, aspetto: String = "") -> void:
	_categoria = categoria
	_aspetto = aspetto
	_assicura_connessioni()
	var gd: Node = _game_data()
	if gd == null:
		push_warning("[AnimationMachine] GameData assente: nessuna animazione costruita")
		return

	var direzioni: Array = gd.call("animation_convention", "direzioni")
	if direzioni == null:
		direzioni = ["down", "up", "left", "right"]

	var dim_dati = gd.call("animation_convention", "dimensione_frame")
	var dim: int = int(dim_dati[0]) if dim_dati is Array and not dim_dati.is_empty() else 32
	scale = Vector2.ONE * (UNITA_TILE / float(dim))
	# piedi sull'origine del nodo: offset in pixel della cella, prima della scala
	var piedi = gd.call("animation_convention", "piedi_px")
	_configura_ombra(gd.call("get_vfx", "ombra_terra"))
	# US-8B50: un aspetto puo' avere celle piu' grandi (una forma piu' grande, build_griglia.py --only gigante, arma_luce): la cella si legge dal
	# foglio. La scala resta quella dei dati, cosi' i pixel hanno la stessa grana degli altri sprite.
	var cella: int = dim

	var sf := SpriteFrames.new()
	sf.remove_animation("default")

	for nome in gd.call("animation_names", categoria):
		var spec: RefCounted = AnimationSpec.new(gd.call("get_animation", categoria, nome))
		if not spec.is_valid():
			continue
		var tex: Texture2D = _foglio(categoria, aspetto, nome)
		if tex == null:
			push_warning("[AnimationMachine] manca lo spritesheet per %s/%s" % [categoria, nome])
			continue

		var righe: Array = direzioni if spec.is_directional() else ["down"]
		cella = tex.get_height() / righe.size()
		var durate: Array = spec.frame_durations_ms()
		for riga in righe.size():
			var chiave: String = nome
			if spec.is_directional():
				chiave = "%s_%s" % [nome, direzioni[riga]]
			sf.add_animation(chiave)
			# 1000 "fps": la durata di ogni frame e' direttamente in ms.
			sf.set_animation_speed(chiave, 1000.0)
			sf.set_animation_loop(chiave, spec.loops())
			for col in spec.frame_count():
				var at := AtlasTexture.new()
				at.atlas = tex
				at.region = Rect2(col * cella, riga * cella, cella, cella)
				sf.add_frame(chiave, at, durate[col])

	sprite_frames = sf
	var k: float = float(cella) / float(dim)          # piedi e ombra crescono con la cella
	# US-1508: una categoria con la sua cella (i boss: "_cella": {"piedi": riga dei piedi nella cella}) la dice lei
	var sua: float = float(_dict(gd.call("get_animation", categoria, "_cella")).get("piedi", float(piedi) * k if piedi != null else 0.0))
	offset = Vector2(0, cella / 2.0 - sua) if piedi != null else Vector2.ZERO
	alto_in_piu = float(piedi) * (k - 1.0) * scale.y if piedi != null else 0.0
	_ombra_raggi *= k
	if _ombra != null:
		_ombra.queue_redraw()


## Riproduce lo stato nella direzione data (gia' ridotta a 4: le diagonali
## riusano l'orizzontale). Se lo stato non esiste nei dati, non fa nulla.
## Un boss puo' fare le stesse cose con altri fogli (US-1513: seduto sul trono, "idle" e' "siede"): stato -> animazione.
var alias: Dictionary = {}


func riproduci(stato: String, direzione: String = "down") -> void:
	var gd: Node = _game_data()
	if gd == null:
		return
	var foglio: String = str(alias.get(stato, stato))
	var anim_dict: Dictionary = gd.call("get_animation", _categoria, foglio)
	if anim_dict.is_empty():
		return
	var spec: RefCounted = AnimationSpec.new(anim_dict)

	var chiave: String = foglio
	if spec.is_directional():
		chiave = "%s_%s" % [foglio, direzione]
	if sprite_frames == null or not sprite_frames.has_animation(chiave):
		return

	if animation == chiave and is_playing():
		return

	_stato = stato
	_nome_foglio = foglio
	_spec = spec
	_ultima_fase = ""
	_ultimo_frame_visto = -1
	_invuln_attiva = false
	_parata_attiva = false
	animation = chiave
	frame = 0
	play()
	_aggiorna_addosso()
	_processa_frame(0)


## US-8C33: gli strati sopra la figura (ciondolo, anelli): fogli <categoria>_addosso_<id>[variante]_<animazione>.png con le stesse
## caselle della figura e solo i pixel dell'accessorio. Seguono animazione, direzione e frame.
var _addosso: Array = []                      # [{id, spr: Sprite2D}]
var _variante: String = ""


func indossa(ids: Array, variante: String = "") -> void:
	_variante = variante
	if ids != _addosso.map(func(a: Dictionary) -> String: return a["id"]):
		for a in _addosso:
			(a["spr"] as Node).queue_free()
		_addosso.clear()
		for id in ids:
			var spr := Sprite2D.new()
			spr.name = "Addosso_" + str(id)
			spr.region_enabled = true
			add_child(spr)
			_addosso.append({"id": id, "spr": spr})
	_aggiorna_addosso()


func _aggiorna_addosso() -> void:
	if _addosso.is_empty() or sprite_frames == null or not sprite_frames.has_animation(animation):
		return
	var at := sprite_frames.get_frame_texture(animation, frame) as AtlasTexture
	var nome: String = _nome_foglio
	for a in _addosso:
		var spr: Sprite2D = a["spr"]
		var file: String = "res://assets/placeholder/%s_addosso_%s%s_%s.png"
		var suo: String = file % [_categoria, a["id"], "", "%s_%s" % [nome, stili.get(nome, "")]]
		if not ResourceLoader.exists(suo):
			suo = file % [_categoria, a["id"], _variante, nome]
		if not ResourceLoader.exists(suo):
			suo = file % [_categoria, a["id"], "", nome]
		spr.visible = at != null and ResourceLoader.exists(suo)
		if spr.visible:
			spr.texture = load(suo)
			spr.region_rect = at.region
			spr.offset = offset


## Lampo del colpo subito (vfx.json.lampo_colpito): schiarisce lo sprite e
## torna normale. Con riduci_flash l'intensita' e' attenuata. Usa
## self_modulate, cosi' non tocca le tinte di stato messe su modulate.
func lampo() -> void:
	var gd: Node = _game_data()
	var dati: Dictionary = gd.call("get_vfx", "lampo_colpito") if gd != null else {}
	var am: Node = _nodo("AudioManager")
	var ridotto: bool = am != null and bool(am.call("accessibilita", "riduci_flash"))
	var i: float = float(dati.get("intensita_ridotta" if ridotto else "intensita", 1.0))
	self_modulate = Color(i, i, i)
	if _lampo != null:
		_lampo.kill()
	if not is_inside_tree():
		return
	_lampo = create_tween()
	_lampo.tween_property(self, "self_modulate", Color.WHITE,
		float(dati.get("durata_ms", 120)) / 1000.0)


## AnimationSpec dello stato in riproduzione: da qui US-009 legge la finestra
## di i-frame e US-010 quella di parata perfetta.
func spec_corrente() -> RefCounted:
	return _spec


func stato_corrente() -> String:
	return _stato


func aspetto_corrente() -> String:
	return _aspetto


func _su_frame_cambiato() -> void:
	_aggiorna_addosso()
	_processa_frame(frame)


func _processa_frame(f: int) -> void:
	if _spec == null or f == _ultimo_frame_visto:
		return
	_ultimo_frame_visto = f
	for ev in _spec.events_at(f):
		evento_frame.emit(ev)
	var fase: String = _spec.phase_of(f)
	if fase != _ultima_fase:
		_ultima_fase = fase
		fase_cambiata.emit(fase)

	var invuln: bool = _spec.is_invulnerable_at(f)
	if invuln != _invuln_attiva:
		_invuln_attiva = invuln
		finestra_cambiata.emit("iframe", invuln)
	var parata: bool = _spec.is_perfect_parry_at(f)
	if parata != _parata_attiva:
		_parata_attiva = parata
		finestra_cambiata.emit("parata_perfetta", parata)


## US-8C18: un'animazione puo' avere piu' stili coi suoi stessi tempi (la schivata di ogni Pathway): {animazione: stile}, fogli
## <...>_<animazione>_<stile>.png. Chi non ha quel foglio (le forme) tiene il suo.
var stili: Dictionary = {}


func imposta_stile(nome: String, stile: String) -> void:
	if str(stili.get(nome, "")) == stile:
		return
	stili[nome] = stile
	if not _categoria.is_empty():
		configura(_categoria, _aspetto)


func _foglio(categoria: String, aspetto: String, nome: String) -> Texture2D:
	if stili.has(nome):
		var con_stile: String = "res://assets/placeholder/%s_%s%s_%s.png" % [categoria, aspetto + "_" if not aspetto.is_empty() else "", nome, stili[nome]]
		if ResourceLoader.exists(con_stile):
			return load(con_stile)
	var proprio: String = "res://assets/placeholder/%s_%s_%s.png" % [categoria, aspetto, nome]
	if not aspetto.is_empty() and ResourceLoader.exists(proprio):
		return load(proprio)
	return load("res://assets/placeholder/%s_%s.png" % [categoria, nome])


func _configura_ombra(dati: Dictionary) -> void:
	var r = _dict(dati.get("raggi")).get(_categoria)
	if not r is Array or r.size() < 2:
		return
	_ombra_raggi = Vector2(float(r[0]), float(r[1]))
	_ombra_colore = Color(str(dati.get("colore", "#181425")))
	_ombra_colore.a = float(dati.get("alpha", 0.3))
	if _ombra == null:
		_ombra = Node2D.new()
		_ombra.name = "OmbraTerra"
		_ombra.show_behind_parent = true
		_ombra.draw.connect(_disegna_ombra)
		add_child(_ombra)
	# l'ombra si misura in unita' di gioco: annulla la scala dello sprite
	_ombra.scale = Vector2.ONE / scale
	_ombra.queue_redraw()


func _disegna_ombra() -> void:
	ellisse_a_righe(_ombra, _ombra_raggi, _ombra_colore)


## Ellisse a righe di un pixel di schermo (mezza unita'): bordo a scalini
## netti, senza le punte del poligono di draw_circle schiacciato. Statica:
## la usa anche l'ombra degli oggetti a terra (item_pickup.gd, US-8B70).
static func ellisse_a_righe(n: CanvasItem, raggi: Vector2, colore: Color) -> void:
	var px: float = 0.5
	var righe: int = int(round(raggi.y / px))
	for j in range(-righe, righe):
		var yc: float = (j + 0.5) * px / raggi.y
		var w: float = snappedf(raggi.x * sqrt(maxf(1.0 - yc * yc, 0.0)), px)
		if w > 0.0:
			n.draw_rect(Rect2(-w, j * px, 2.0 * w, px), colore)


func _dict(v: Variant) -> Dictionary:
	return v if v is Dictionary else {}


func _game_data() -> Node:
	return _nodo("GameData")


func _nodo(nome: String) -> Node:
	var loop := Engine.get_main_loop()
	if loop == null:
		return null
	return (loop as SceneTree).root.get_node_or_null(nome)
