extends "res://tests/test_case.gd"
## US-8B70, US-8C32 — le icone degli oggetti (assets/icone/oggetti/propri/, tools/art/build_griglia.py --oggetti): a terra e nello zaino.

const ItemPickup := preload("res://scripts/item_pickup.gd")


func _gd() -> Node:
	return Engine.get_main_loop().root.get_node("GameData")


func test_ogni_oggetto_ha_la_sua_icona_32() -> void:
	var gd: Node = _gd()
	var ids: Array = gd.call("item_ids")
	assert_true(ids.size() > 300, "tutti gli oggetti dei dati")
	for iid in ids:
		var tex: Texture2D = gd.call("icona_oggetto", str(iid))
		assert_true(tex != null, "%s ha l'icona" % iid)
		if tex != null:
			assert_eq(tex.get_size(), Vector2(32, 32), "%s: 32 x 32" % iid)


func test_la_stessa_icona_si_legge_una_volta() -> void:
	var gd: Node = _gd()
	assert_true(gd.call("icona_oggetto", "pozione_cura_minore") == gd.call("icona_oggetto", "pozione_cura_minore"), "la texture si legge una volta sola")


## US-8C17: ogni oggetto col disegno suo; la cura minore e la maggiore sono la stessa famiglia ma non la stessa icona.
func test_la_minore_e_la_maggiore_non_sono_uguali() -> void:
	var gd: Node = _gd()
	assert_true(gd.call("icona_oggetto", "pozione_cura_minore") != gd.call("icona_oggetto", "pozione_cura_maggiore"), "due disegni")


func test_a_terra_l_icona_e_a_mezza_grandezza() -> void:
	var p: Area2D = ItemPickup.new()
	p.call("setup", "piuma_dei_venti", Vector2(10, 20))
	var spr: Sprite2D = null
	for c in p.get_children():
		if c is Sprite2D:
			spr = c
	assert_true(spr != null, "l'oggetto a terra mostra un'icona")
	assert_true(spr.texture == _gd().call("icona_oggetto", "piuma_dei_venti"), "quella dell'oggetto")
	assert_eq(spr.scale, Vector2(0.5, 0.5), "a mezza grandezza: 16 unita', tutti i 32 pixel a schermo")
	p.free()


func test_senza_icona_resta_il_rombo() -> void:
	var p: Area2D = ItemPickup.new()
	p.call("setup", "oggetto_che_non_esiste", Vector2.ZERO)
	var rombo := false
	for c in p.get_children():
		rombo = rombo or c is Polygon2D
	assert_true(rombo, "un id senza icona non rompe niente: il segnaposto di characteristic_pickup")
	p.free()


# --- US-8B70b ----------------------------------------------------------------------------

## La serie della modalita' cupa (assets/icone/oggetti/propri/cupo/): ogni oggetto la ha, 32 x 32, diversa dalla luminosa.
func test_la_serie_cupa_c_e_per_ogni_oggetto() -> void:
	var gd: Node = _gd()
	for iid in gd.call("item_ids"):
		var tex: Texture2D = gd.call("icona_oggetto", str(iid), "cupo")
		assert_true(tex != null and tex.get_size() == Vector2(32, 32), "%s ha l'icona cupa" % iid)
	assert_true(gd.call("icona_oggetto", "pozione_cura_minore", "cupo") != gd.call("icona_oggetto", "pozione_cura_minore"),
		"un disegno suo, non la luminosa")


## A terra l'oggetto ha l'icona del mondo (GameState.tema_arte()); il libro resta sulla luminosa.
func test_a_terra_nel_mondo_cupo_l_icona_cupa() -> void:
	var gs: Node = Engine.get_main_loop().root.get_node("GameState")
	var prima: String = str(gs.get("modalita"))
	gs.set("modalita", "difficile")
	assert_eq(str(gs.call("tema_arte")), "cupo", "la modalita' difficile ha il mondo cupo")
	var p: Area2D = ItemPickup.new()
	p.call("setup", "piuma_dei_venti", Vector2(10, 20))
	var spr: Sprite2D = null
	for c in p.get_children():
		if c is Sprite2D:
			spr = c
	assert_true(spr != null and spr.texture == _gd().call("icona_oggetto", "piuma_dei_venti", "cupo"), "l'icona cupa")
	gs.set("modalita", prima)
	p.free()
