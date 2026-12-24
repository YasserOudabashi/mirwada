extends "res://tests/test_case.gd"
## 2026-12-24 — le distanze delle abilita' sono in caselle nei dati e in unita' (32 per casella) nel gioco: un fendente di raggio
## 1.8 arrivava a 1.8 pixel e non colpiva mai. Piu' US-8C34: il Disinnesco fa esplodere i mali tolti.

const Stats := preload("res://scripts/stats_component.gd")
const CASELLA := 32.0


func _n(nome: String) -> Node:
	return Engine.get_main_loop().root.get_node(nome)


func _caster() -> Node2D:
	var c := Node2D.new()
	var s: Node = Stats.new()
	s.name = "StatsComponent"
	c.add_child(s)
	Engine.get_main_loop().root.add_child(c)
	s.call("configure_from_balance", 0)
	s.set("spiritualita", 99999.0)
	return c


func test_ogni_fendente_e_ogni_tiro_arriva_almeno_a_una_casella() -> void:
	var provate := 0
	for aid in _n("GameData").call("ability_ids"):
		for p in (_n("GameData").call("get_ability", aid) as Dictionary)["primitive"]:
			if p["tipo"] in ["melee_arc", "projectile"]:
				var u: Dictionary = p.duplicate()
				_n("AbilityEngine").call("_in_unita", u)
				var arriva: float = float(u.get("raggio", u.get("gittata", 0.0)))
				assert_true(arriva >= CASELLA, "%s arriva a %d unita'" % [aid, int(arriva)])
				if p["tipo"] == "projectile":
					assert_true(float(u["velocita"]) >= 200.0, "%s: il colpo vola (%d)" % [aid, int(u["velocita"])])
				provate += 1
	assert_true(provate >= 15, "le abilita' che colpiscono da sole (%d)" % provate)


func test_il_turbine_prende_chi_sta_a_due_caselle() -> void:
	var c: Node2D = _caster()
	_n("AbilityEngine").call("clear_cooldowns")
	var r: Dictionary = _n("AbilityEngine").call("execute", "tg_turbine", c)
	assert_true(r["ok"], "lanciato")
	var arco: Node = null
	for f in c.get_children():
		if f.has_method("dentro_arco"):
			arco = f
	assert_true(arco != null and bool(arco.call("dentro_arco", Vector2(0, 2 * CASELLA))), "chi e' a due caselle, anche alle spalle, e' dentro")
	assert_false(arco != null and bool(arco.call("dentro_arco", Vector2(0, 3 * CASELLA))), "chi e' a tre no")
	c.free()


func test_i_mali_tolti_esplodono() -> void:
	var c: Node2D = _caster()
	var e: Node = _n("AbilityEngine")
	e.call("clear_cooldowns")
	var pulito: Dictionary = (e.call("execute", "paragon_disinnesco", c)["effects"] as Array)[0]
	e.call("clear_cooldowns")
	e.call("_p_dot", {"danno_tick": 1.0, "tick_rate": 1.0, "durata": 10.0}, c, c.get_node("StatsComponent"), "prova")
	var malato: Dictionary = (e.call("execute", "paragon_disinnesco", c)["effects"] as Array)[0]
	assert_eq(int(malato["rimossi"]), 1, "il male e' tolto")
	assert_true(float(pulito["danno"]) > 0.0 and float(malato["danno"]) > float(pulito["danno"]), "e scoppia: piu' mali, piu' danno")
	e.call("flush_effects")
	c.free()
