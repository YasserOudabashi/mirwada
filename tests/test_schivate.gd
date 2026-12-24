extends "res://tests/test_case.gd"
## US-8C18 — ogni Pathway ha la sua schivata: stessi tempi e stessa invulnerabilita', un foglio suo.


func _n(nome: String) -> Node:
	return Engine.get_main_loop().root.get_node(nome)


func test_ogni_pathway_ha_la_sua() -> void:
	var per: Dictionary = (_n("GameData").call("get_balance", "combattimento") as Dictionary)["schivata"]["per_pathway"]
	var viste: Dictionary = {}
	for pid in _n("GameData").call("pathway_ids"):
		assert_true(per.has(pid), "%s ha una schivata" % pid)
		viste[per.get(pid, "")] = true
	assert_eq(viste.size(), per.size(), "nessuna uguale a un'altra")


func test_la_schivata_usa_il_foglio_del_pathway() -> void:
	var prog: Node = _n("Progression")
	var prima: String = str(prog.get("_pathway_id"))
	var per: Dictionary = (_n("GameData").call("get_balance", "combattimento") as Dictionary)["schivata"]["per_pathway"]
	var p: Node = preload("res://scenes/player.tscn").instantiate()
	Engine.get_main_loop().root.add_child(p)
	var anim: AnimatedSprite2D = p.get("_anim")
	for pid in ["moon", "door"]:
		prog.set("_pathway_id", pid)
		p.set("_dashing", false)
		p.call("start_dash", {})
		assert_eq(str(anim.call("stato_corrente")), "dash", "e' sempre la schivata, coi suoi tempi")
		var at := anim.sprite_frames.get_frame_texture(anim.animation, 0) as AtlasTexture
		assert_true(at.atlas.resource_path.ends_with("_dash_%s.png" % per[pid]), "%s: %s" % [pid, at.atlas.resource_path])
	p.get("_stats").call("imposta_forma", "prova", "gigante")
	p.set("_dashing", false)
	p.call("start_dash", {})
	var at2 := anim.sprite_frames.get_frame_texture(anim.animation, 0) as AtlasTexture
	assert_true(at2.atlas.resource_path.ends_with("personaggio_gigante_dash.png"), "il gigante schiva da gigante")
	prog.set("_pathway_id", prima)
	p.free()
