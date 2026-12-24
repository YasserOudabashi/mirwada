extends Node
## Renderer dei VFX per PRIMITIVA (US-227). Un'abilita' eseguita ->
## per ogni sua primitiva riproduce lo sprite placeholder parametrato coi
## colori della palette del Pathway del caster (data/vfx.json), e sui colpi
## che contano scatta l'impact frame. I momenti forti (Sequenza <= 4, parata
## perfetta, rottura di postura) mangiano lo sfondo di nero.
##
## AGGANCIO AL TIMING: oggi l'esecuzione di un'abilita' e' istantanea, quindi
## il VFX parte su AbilityEngine.ability_executed. Quando ci sara' una vera
## animazione di lancio, il trigger si sposta sull'evento "ability_release"
## dei frame (animations.json) senza toccare questo file: basta che il
## chiamante invochi gioca_primitiva() a quel frame.
##
## NIENTE class_name: coerente col resto del progetto.

const VITA_FRAME := 1.0 / 12.0   # durata di un frame del placeholder
## US-8B40: i fogli veri (tools/art/build_vfx.py) sono a 4 toni di grigio, colorati dalla rampa del Pathway.
const RAMPA := preload("res://shaders/rampa_pathway.gdshader")
const FOGLI := "res://assets/vfx/%s.png"

var _fogli: Dictionary = {}
var _accenti: CanvasLayer = null


func _ready() -> void:
	var eng: Node = get_node_or_null("/root/AbilityEngine")
	if eng != null and eng.has_signal("ability_executed"):
		eng.ability_executed.connect(_su_abilita)


## US-1508: l'effetto di una mossa di boss dove cade la sua zona. e: {sprite, frames, fps, gira, a_terra} dalla zona dei
## dati. I fogli mossa_* (tools/art/griglia/effetti_boss.py) hanno gia' i loro colori: niente rampa del Pathway.
func effetto_mossa(e: Dictionary, dove: Vector2, verso: float, madre: Node) -> void:
	var tex: Texture2D = _foglio(str(e.get("sprite", "")))
	if tex == null or madre == null:
		return
	var s := Sprite2D.new()
	s.texture = tex
	s.hframes = maxi(1, int(e.get("frames", 1)))
	s.scale = Vector2(0.5, 0.5)
	s.rotation = verso
	s.flip_v = absf(angle_difference(0.0, verso)) > PI / 2.0 + 0.01      # verso sinistra non sta a testa in giu'
	var h: float = float(tex.get_height())
	if bool(e.get("gira", false)):                        # una striscia: comincia dal punto e va nel suo verso
		s.offset = Vector2(float(tex.get_width()) / s.hframes / 2.0, 0)
	elif not bool(e.get("a_terra", false)):               # in piedi: la base del disegno sta sul punto
		s.offset = Vector2(0, -h / 2.0 + 12.0)
	if bool(e.get("sotto", false)):                       # sta per terra: sotto chi ci cammina
		s.z_index = -3
	madre.add_child(s)
	s.global_position = dove + Vector2(0, -0.5 if bool(e.get("a_terra", false)) else 0.5)
	_anima(s, false, 1.0 / maxf(1.0, float(e.get("fps", 12.0))))


func _su_abilita(ability_id: String, caster: Node, result: Dictionary) -> void:
	var gd: Node = get_node_or_null("/root/GameData")
	if gd == null or caster == null:
		return
	var ability: Dictionary = gd.call("get_ability", ability_id)
	if ability.is_empty():
		return
	var pal: Dictionary = gd.call("get_vfx_palette", _pathway_di(caster))

	var proprio: Dictionary = gd.call("get_ability_vfx", ability_id)      # US-8C17: il disegno unico dell'abilita'
	if proprio.has("sprite"):
		var chi: Variant = result.get("bersaglio")
		for entry in result.get("effects", []):
			if typeof(entry) == TYPE_DICTIONARY and bool((entry as Dictionary).get("su_bersaglio", false)):
				chi = (entry as Dictionary).get("nodo", chi)
		gioca_propria(proprio, caster, pal, chi if is_instance_valid(chi) and chi is Node2D else null)
		_overlay_call("impatto")
		_nero_se_serve(gd, ability)
		return

	# Un effetto per primitiva eseguita (result.effects, nell'ordine dei dati). US-8B44b: con su "bersaglio" nei dati
	# e la primitiva caduta sul nemico (su_bersaglio), il foglio va su di lui.
	var bersaglio: Variant = result.get("bersaglio")
	for entry in result.get("effects", []):
		if typeof(entry) != TYPE_DICTIONARY:
			continue
		var tipo: String = str((entry as Dictionary).get("tipo", ""))
		var pv: Dictionary = gd.call("get_primitive_vfx", tipo)
		if pv.is_empty():
			continue   # primitiva non ancora coperta dai VFX
		var su: Node2D = null
		var nodo: Variant = (entry as Dictionary).get("nodo", bersaglio)    # d'area: ogni effetto ha il suo nemico
		if str(pv.get("su", "")) == "bersaglio" and bool((entry as Dictionary).get("su_bersaglio", false)) \
				and is_instance_valid(nodo) and nodo is Node2D:
			su = nodo
		gioca_primitiva(tipo, caster, pv, pal, su)
		if bool(pv.get("impact_frame", false)):
			_overlay_call("impatto")

	_nero_se_serve(gd, ability)


## Nero di scena per le abilita' di Sequenza bassa.
func _nero_se_serve(gd: Node, ability: Dictionary) -> void:
	var trigger: Array = gd.call("get_vfx", "nero_di_scena").get("trigger", [])
	if trigger.has("abilita_sequenza_max_4") and _sequenza_di(ability) <= 4:
		_nero(gd)


## US-8C17: il disegno unico di un'abilita' (data/vfx.json abilita_vfx): cella di 64 a mezza grandezza, col colore del
## Pathway. dove: corpo, davanti (in piedi, specchiato a sinistra), verso (girato con lo sguardo), nemico.
func gioca_propria(pv: Dictionary, caster: Node, pal: Dictionary, bersaglio: Node2D = null) -> void:
	if not (caster is Node2D) or (caster as Node2D).get_parent() == null:
		return
	var tex: Texture2D = _foglio(str(pv.get("sprite", "")))
	if tex == null:
		return
	var facing: Vector2 = caster.call("get_facing") if caster.has_method("get_facing") else Vector2.DOWN
	var e := _effetto(tex, int(pv.get("frames", 1)), pal, true)
	e.set_meta("proprio", true)
	var dove: String = str(pv.get("dove", "corpo"))
	if dove == "nemico" and bersaglio == null:                # l'abilita' non dice su chi e' caduta: il nemico che ha davanti
		var eng: Node = get_node_or_null("/root/AbilityEngine")
		bersaglio = eng.call("bersaglio_di", caster) as Node2D if eng != null else null
	if dove == "nemico" and bersaglio != null:
		bersaglio.add_child(e)
		e.offset = Vector2(0, -24.0)
		_anima(e, false, 1.0 / maxf(1.0, float(pv.get("fps", FPS_PROPRIO))))
		return
	var spinta := Vector2.ZERO
	match dove:
		"verso":
			e.rotation = facing.angle()
			e.flip_v = facing.x < -0.1                      # verso sinistra non sta a testa in giu'
			spinta = facing * 10.0
		"davanti", "nemico":
			e.flip_h = facing.x < -0.1
			spinta = facing * (22.0 if absf(facing.x) > 0.5 else 16.0)
	e.offset = Vector2(0, 0.0 if dove == "verso" else -20.0)
	(caster as Node2D).get_parent().add_child(e)
	e.global_position = (caster as Node2D).global_position + spinta + Vector2(0, -12.0 if dove == "verso" else 0.5)
	_anima(e, false, 1.0 / maxf(1.0, float(pv.get("fps", FPS_PROPRIO))))


const FPS_PROPRIO := 11.0                   # gli effetti unici hanno 6-8 frame: circa 0.7 secondi


## Il VFX di una primitiva per un caster con la sua palette, anche fuori dalle abilita' (l'attacco base del
## giocatore usa il fendente di melee_arc).
func gioca_per(tipo: String, caster: Node, propria: String = "") -> void:
	var gd: Node = get_node_or_null("/root/GameData")
	if gd == null or caster == null:
		return
	var suo: Dictionary = gd.call("get_ability_vfx", propria) if not propria.is_empty() else {}
	if suo.has("sprite"):
		gioca_propria(suo, caster, gd.call("get_vfx_palette", _pathway_di(caster)))
		return
	var pv: Dictionary = gd.call("get_primitive_vfx", tipo)
	if not pv.is_empty():
		gioca_primitiva(tipo, caster, pv, gd.call("get_vfx_palette", _pathway_di(caster)))


## Riproduce il VFX di UNA primitiva. Pubblico: quando ci sara' l'animazione
## di lancio, il player lo chiamera' sull'evento ability_release. Con `su` (US-8B44b) il foglio sta sul bersaglio e
## lo segue (figlio suo), altrimenti attorno a chi lancia.
func gioca_primitiva(_tipo: String, caster: Node, pv: Dictionary, pal: Dictionary, su: Node2D = null) -> void:
	if not (caster is Node2D):
		return
	var madre: Node = (caster as Node2D).get_parent()
	if madre == null:
		return
	var facing: Vector2 = Vector2.DOWN
	if caster.has_method("get_facing"):
		facing = caster.call("get_facing")
	if bool(pv.get("sul_proiettile", false)):
		return                                  # lo porta il proiettile stesso (veste_proiettile)
	var tex: Texture2D = _foglio(str(pv.get("sprite", "")))
	if tex != null:
		var e := _effetto(tex, int(pv.get("frames", 1)), pal, bool(pv.get("impact_frame", false)))
		if bool(pv.get("gira", false)):
			e.rotation = facing.angle()
		# 2026-11-11: l'effetto sta nell'ordine di profondita' del mondo (y_sort), non sopra tutto: un albero davanti
		# lo copre. Il disegno resta 6 unita' sopra i piedi (offset), il punto d'ordine e' ai piedi: appena davanti
		# a chi lo porta, o appena dietro se e' un segno a terra (data/vfx.json "a_terra": cerchi, crepe, fioriture).
		var a_terra: bool = bool(pv.get("a_terra", false))
		e.offset = Vector2(0, 0.0 if a_terra else -12.0)
		if su != null:
			su.add_child(e)
			e.position = Vector2.ZERO
			e.show_behind_parent = a_terra
		else:
			madre.add_child(e)
			e.global_position = (caster as Node2D).global_position + Vector2(0, -0.5 if a_terra else 0.5)
		_anima(e, false, 1.0 / maxf(1.0, float(pv.get("fps", 1.0 / VITA_FRAME))))
		return
	var s := Sprite2D.new()
	s.texture = _tex_placeholder()
	s.modulate = _colore(pal, "primario", Color(0.9, 0.9, 0.95))
	s.global_position = (caster as Node2D).global_position + Vector2(0, -6) + facing * 14.0
	s.rotation = facing.angle()
	s.scale = Vector2.ONE * 0.7
	madre.add_child(s)
	# un lampo che si allarga davanti al caster: abbastanza grande e lungo da
	# vedersi (il 6x6 di prima spariva prima di accorgersene). Grafica ancora
	# provvisoria, ma leggibile.
	var durata: float = maxf(0.3, maxi(1, int(pv.get("frames", 3))) * VITA_FRAME)
	var t := s.create_tween()
	t.set_parallel(true)
	t.tween_property(s, "scale", Vector2.ONE * 2.4, durata)
	t.tween_property(s, "modulate:a", 0.0, durata)
	t.chain().tween_callback(s.queue_free)


## US-8B40: il proiettile in volo porta il suo foglio (ciclo), girato nella direzione di tiro.
func veste_proiettile(proiettile: Node2D, caster: Node, direzione: Vector2, ability_id: String = "") -> void:
	var gd: Node = get_node_or_null("/root/GameData")
	var pv: Dictionary = _proiettile_di(gd, ability_id)
	var tex: Texture2D = _foglio(str(pv.get("sprite", "")))
	if tex == null:
		return
	var e := _effetto(tex, int(pv.get("frames", 1)), _palette_di(gd, caster), false)
	e.rotation = direzione.angle()
	proiettile.add_child(e)
	_anima(e, true)


## Il foglio del proiettile: quello dell'abilita' (abilita_vfx.<id>.proiettile, US-8C17) o quello comune.
func _proiettile_di(gd: Node, ability_id: String) -> Dictionary:
	if gd == null:
		return {}
	var suo: Variant = (gd.call("get_ability_vfx", ability_id) as Dictionary).get("proiettile")
	return suo if suo is Dictionary else gd.call("get_primitive_vfx", "projectile")


## Lo scoppio quando il proiettile colpisce o finisce la gittata (primitive_vfx.projectile.scoppio).
func scoppio_proiettile(posizione: Vector2, caster: Node, madre: Node, ability_id: String = "") -> void:
	var gd: Node = get_node_or_null("/root/GameData")
	var pv: Dictionary = _proiettile_di(gd, ability_id)
	var sc: Dictionary = pv.get("scoppio", {}) if pv.get("scoppio") is Dictionary else {}
	var tex: Texture2D = _foglio(str(sc.get("sprite", "")))
	if tex == null or madre == null:
		return
	var e := _effetto(tex, int(sc.get("frames", 1)), _palette_di(gd, caster), bool(pv.get("impact_frame", false)))
	e.global_position = posizione
	madre.add_child(e)
	_anima(e, false)


## Un momento del combattimento (stesse chiavi di audio.json combat_feedback). Con `dove` (chi colpisce/para/si
## rompe/scatta, o la hurtbox colpita) compare anche il suo foglio di vfx.json feedback_colpo (US-8B40b).
func evento_combat(nome: String, dove: Node2D = null) -> void:
	var gd: Node = get_node_or_null("/root/GameData")
	if gd == null:
		return
	var trigger: Array = gd.call("get_vfx", "nero_di_scena").get("trigger", [])
	if trigger.has(nome):
		_nero(gd)
	var fb: Dictionary = gd.call("get_vfx", "feedback_colpo").get(nome, {}) if dove != null else {}
	var tex: Texture2D = _foglio(str(fb.get("sprite", "")))
	if tex == null:
		return
	var corpo: Node = dove                      # la hurtbox colpita -> il suo personaggio; l'effetto va nel mondo
	while corpo is CollisionObject2D and corpo.get_parent() is CollisionObject2D:
		corpo = corpo.get_parent()
	var madre: Node = _strato_accenti() if trigger.has(nome) else corpo.get_parent()
	if madre == null:
		return
	var e := _effetto(tex, int(fb.get("frames", 1)), fb.get("colori", {}), bool(fb.get("impact_frame", false)))
	madre.add_child(e)
	e.global_position = dove.global_position - Vector2(0, float(fb.get("alto", 0.0)))
	_anima(e, false)


# --- Interno ----------------------------------------------------------

## Nel nero di scena restano gli accenti (design-vfx principio 2): uno strato sopra il nero che segue la camera,
## cosi' l'effetto sta nello stesso punto del mondo.
func _strato_accenti() -> CanvasLayer:
	if _accenti == null:
		_accenti = CanvasLayer.new()
		_accenti.name = "Accenti"
		_accenti.follow_viewport_enabled = true
		add_child(_accenti)
	var ov: Node = _overlay()
	_accenti.layer = (ov as CanvasLayer).layer + 1 if ov is CanvasLayer else 89
	return _accenti


func _nero(gd: Node) -> void:
	_overlay_call("nero", float(gd.call("get_vfx", "nero_di_scena").get("durata_ms", 250)))


func _palette_di(gd: Node, caster: Node) -> Dictionary:
	return gd.call("get_vfx_palette", _pathway_di(caster)) if gd != null else {}


## Foglio di un VFX (assets/vfx/<sprite>.png), letto dal disco una volta; null se non c'e' ancora.
func _foglio(sprite: String) -> Texture2D:
	if sprite.is_empty():
		return null
	if not _fogli.has(sprite):
		var path: String = FOGLI % sprite
		_fogli[sprite] = preload("res://scripts/world/mondo.gd")._texture(path) if FileAccess.file_exists(path) else null
	return _fogli[sprite]


## Uno sprite a frame in colonne, a mezza grandezza come gli altri sprite, colorato dalla rampa della palette;
## con `lampo` il primo frame e' bianco (non con riduci_flash).
func _effetto(tex: Texture2D, frames: int, pal: Dictionary, lampo: bool) -> Sprite2D:
	var e := Sprite2D.new()
	e.texture = tex
	e.hframes = maxi(1, frames)
	e.scale = Vector2(0.5, 0.5)
	var m := ShaderMaterial.new()
	m.shader = RAMPA
	var ink := _colore(pal, "inchiostro", Color("#181425"))
	var pri := _colore(pal, "primario", Color("#8b9bb4"))
	m.set_shader_parameter("inchiostro", ink)
	m.set_shader_parameter("scuro", pri.lerp(ink, 0.45))
	m.set_shader_parameter("primario", pri)
	m.set_shader_parameter("accento", _colore(pal, "accento", Color("#ffffff")))
	m.set_shader_parameter("lampo", 1.0 if lampo and not _flash_ridotto() else 0.0)
	e.material = m
	return e


## Un frame ogni `passo` secondi (VITA_FRAME, o 1 / fps dei dati): una volta sola (poi sparisce, il lampo solo nel
## primo frame) o in ciclo.
func _anima(e: Sprite2D, ciclo: bool, passo: float = VITA_FRAME) -> void:
	var t := e.create_tween()
	if ciclo:
		t.set_loops()
	for k in range(1, e.hframes):
		t.tween_interval(passo)
		t.tween_callback(e.set.bind("frame", k))
		if k == 1 and not ciclo and e.material != null:
			t.tween_callback((e.material as ShaderMaterial).set_shader_parameter.bind("lampo", 0.0))
	t.tween_interval(passo)
	t.tween_callback(e.set.bind("frame", 0) if ciclo else e.queue_free)


func _flash_ridotto() -> bool:
	var am: Node = get_node_or_null("/root/AudioManager")
	return bool(am.call("accessibilita", "riduci_flash")) if am != null else false


func _pathway_di(caster: Node) -> String:
	if not is_instance_valid(caster):
		return ""
	if caster.is_in_group("player"):
		var prog: Node = get_node_or_null("/root/Progression")
		return str(prog.call("pathway")) if prog != null else ""
	if caster.has_method("palette_vfx"):                 # US-1502: i tiri dei nemici, colorati dal loro tipo
		return str(caster.call("palette_vfx"))
	return ""


func _sequenza_di(ability: Dictionary) -> int:
	var sid: String = str(ability.get("sequence_id", ""))
	var parti: PackedStringArray = sid.rsplit("_", true, 1)
	return int(parti[parti.size() - 1]) if parti.size() > 1 and parti[parti.size() - 1].is_valid_int() else 9


func _colore(pal: Dictionary, chiave: String, fallback: Color) -> Color:
	var h: String = str(pal.get(chiave, ""))
	return Color.from_string(h, fallback) if h.begins_with("#") else fallback


func _overlay_call(metodo: String, arg: Variant = null) -> void:
	var ov: Node = _overlay()
	if ov == null:
		return
	if arg == null:
		ov.call(metodo)
	else:
		ov.call(metodo, arg)


func _overlay() -> Node:
	var tree: SceneTree = get_tree()
	if tree == null:
		return null
	return tree.root.find_child("VfxOverlay", true, false)


func _tex_placeholder() -> Texture2D:
	var img := Image.create(16, 16, false, Image.FORMAT_RGBA8)
	img.fill(Color.WHITE)
	return ImageTexture.create_from_image(img)
