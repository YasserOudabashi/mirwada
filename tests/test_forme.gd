extends "res://tests/test_case.gd"
## US-8B50 — forme di Enel: una forma con "aspetto" (data/forms.json) ha i suoi fogli del personaggio
## (tools/art/build_griglia.py --only gigante, arma_luce), con celle piu' grandi lette dal foglio; la transform li mette e li toglie.

const AnimMachine := preload("res://scripts/animation_machine.gd")


func _root() -> Node:
	return Engine.get_main_loop().root


func _cella(m: AnimatedSprite2D) -> Vector2:
	var at: AtlasTexture = m.sprite_frames.get_frame_texture("idle_down", 0)
	return at.region.size


func test_le_forme_con_aspetto_hanno_tutti_i_fogli() -> void:
	var gd: Node = _root().get_node("GameData")
	var con_aspetto := 0
	for fid in (gd.get("_forms") as Dictionary).get("forms", {}):
		var aspetto: String = str((gd.call("get_form", fid) as Dictionary).get("aspetto", ""))
		if aspetto.is_empty():
			continue
		con_aspetto += 1
		for nome in gd.call("animation_names", "personaggio"):
			var path := "res://assets/placeholder/personaggio_%s_%s.png" % [aspetto, nome]
			var img := Image.load_from_file(ProjectSettings.globalize_path(path))
			assert_true(img != null and not img.is_empty(), "%s c'e'" % path)
			if img != null and not img.is_empty():
				var frames: int = int((gd.call("get_animation", "personaggio", nome) as Dictionary).get("frames", 1))
				assert_eq(img.get_width() % frames, 0, "%s: %d frame in colonne" % [nome, frames])
	assert_eq(con_aspetto, 2, "il gigante e l'arma di luce")


func test_la_cella_si_legge_dal_foglio_e_la_grana_resta_quella() -> void:
	var enel: AnimatedSprite2D = AnimMachine.new()
	enel.call("configura", "personaggio")
	var gigante: AnimatedSprite2D = AnimMachine.new()
	gigante.call("configura", "personaggio", "gigante")
	assert_eq(_cella(enel), Vector2(64, 64), "Enel a 64")
	assert_eq(_cella(gigante), Vector2(128, 128), "il gigante a 128, dal suo foglio")
	assert_eq(gigante.scale, enel.scale, "stessa scala: i pixel hanno la stessa grana")
	assert_almost_eq(gigante.offset.y, enel.offset.y * 2.0, "i piedi restano sull'origine", 0.01)
	enel.free()
	gigante.free()


func test_la_trasformazione_cambia_i_fogli_e_finisce() -> void:
	var p: Node = preload("res://scenes/player.tscn").instantiate()
	_root().add_child(p)
	var stats: Node = p.get_node("StatsComponent")
	var anim: AnimatedSprite2D = p.get_node("AnimationMachine") if p.has_node("AnimationMachine") else null
	if anim == null:
		for c in p.get_children():
			if c is AnimatedSprite2D:
				anim = c
	var eng: Node = _root().get_node("AbilityEngine")
	eng.call("_p_transform", {"forma_id": "tg_forma_gigante", "durata": 5.0}, p, stats, "tg_crescita")
	assert_eq(str(stats.call("forma")), "gigante", "in forma gigante")
	assert_eq(_cella(anim), Vector2(128, 128), "il player usa i fogli del gigante")
	assert_gt(float(anim.get("alto_in_piu")), 10.0, "nome e icone salgono sopra la testa del gigante")
	assert_true(bool(eng.call("annulla_transform", "tg_crescita")), "la trasformazione si annulla")
	assert_eq(str(stats.call("forma")), "", "finita la trasformazione")
	assert_eq(_cella(anim), Vector2(64, 64), "torna Enel")
	eng.call("flush_effects")
	p.free()


## US-8C08: quello che Enel equipaggia si vede: cambia i fogli del player, e una forma ha la precedenza.
func test_l_equip_si_vede_addosso() -> void:
	var eq: Node = _root().get_node("Equipment")
	var inv: Node = _root().get_node("Inventory")
	eq.call("pulisci")
	inv.call("pulisci")
	var p: Node = load("res://scenes/player.tscn").instantiate()
	_root().add_child(p)
	var anim: AnimatedSprite2D = p.get("_anim")
	assert_eq(str(anim.call("aspetto_corrente")), "veste_mani_cappotto", "senza equip niente armi addosso (US-8C33)")
	for id in ["ascia_da_guerra", "corazza_cuoio", "amuleto_lunare", "anello_di_cristallo"]:
		inv.call("aggiungi", id, 1)
		var iid: String = ""
		for v in inv.call("per_categoria", "equip"):
			if str(v.get("item_id", "")) == id:
				iid = str(v.get("instance_id", ""))
		assert_true(eq.call("equipaggia", iid), "%s montato" % id)
	assert_eq(str(anim.call("aspetto_corrente")), "veste_ascia_cuoio", "ascia e corazza addosso")
	var sopra: Array = anim.get("_addosso").map(func(a: Dictionary) -> String: return a["id"])
	assert_eq(sopra, ["amuleto", "anello_cristallo"], "ciondolo e anello sopra la figura")
	for stato in ["idle", "walk", "attack_light"]:
		anim.call("riproduci", stato, "down")
		for a in anim.get("_addosso"):
			assert_true((a["spr"] as Sprite2D).visible and (a["spr"] as Sprite2D).region_rect == (anim.sprite_frames.get_frame_texture(anim.animation, anim.frame) as AtlasTexture).region,
				"%s segue la figura in %s" % [a["id"], stato])
	p.get("_stats").call("imposta_forma", "prova", "gigante")
	assert_true((anim.get("_addosso") as Array).is_empty(), "la forma non porta il ciondolo")
	assert_eq(str(anim.call("aspetto_corrente")), "gigante", "la forma copre l'equip")
	eq.call("pulisci")
	assert_eq(str(anim.call("aspetto_corrente")), "gigante", "in forma non cambia niente")
	p.free()
	inv.call("pulisci")


func test_ogni_coppia_di_equip_ha_tutti_i_fogli() -> void:
	var gd: Node = _root().get_node("GameData")
	var dis: Dictionary = gd.call("equip_disegni")
	var coppie := 0
	for a in dis["arma"]:
		for b in dis["armatura"]:
			if [a, b] == gd.call("equip_fogli_base"):
				continue
			coppie += 1
			for nome in gd.call("animation_names", "personaggio"):
				assert_true(ResourceLoader.exists("res://assets/placeholder/personaggio_veste_%s_%s_%s.png" % [a, b, nome]), "%s %s %s" % [a, b, nome])
	assert_eq(coppie, 19, "5 armi (mani comprese) x 4 armature, meno la coppia dei fogli base")
