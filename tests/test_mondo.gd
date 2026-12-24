extends "res://tests/test_case.gd"
## US-8B12 — mondo unico: carica assets/world/ (tools/art/esporta_mondo.py) e
## costruisce solo i blocchi attorno al giocatore.

const Mondo := preload("res://scripts/world/mondo.gd")


func _mondo(tema: String = "luminoso") -> Node2D:
	var m: Node2D = Mondo.new()
	m.tema = tema
	assert_true(m.call("carica"), "mondo caricato")
	return m


func _cella(m: Node2D, p: Vector2) -> Vector2i:
	return Vector2i(int(p.x / m.tile), int(p.y / m.tile))


func test_carica_le_misure_e_la_partenza() -> void:
	var m: Node2D = _mondo()
	assert_eq(m.larghezza, 1200, "larghezza dai dati")
	assert_eq(m.altezza, 1000, "altezza dai dati")
	var c: Vector2i = _cella(m, m.call("partenza"))
	assert_false(m.call("bloccata", c.x, c.y), "la partenza e' calpestabile")
	assert_eq(str(m.call("regione_a", c.x, c.y)), "mirwada", "si parte a Mirwada")
	m.free()


func test_il_mare_aperto_e_il_fuori_mappa_non_si_passano() -> void:
	var m: Node2D = _mondo()
	assert_true(m.call("bloccata", 1199, 999), "mare aperto nell'angolo")
	assert_true(m.call("bloccata", -1, 5), "fuori mappa")
	m.free()


func test_costruisce_solo_attorno_al_giocatore() -> void:
	var m: Node2D = _mondo()
	var p: Vector2 = m.call("partenza")
	m.call("segui", p)
	var lato: int = 2 * int(m.raggio_blocchi) + 1
	assert_eq(int(m.call("blocchi_caricati")), lato * lato, "blocchi attorno al giocatore")
	var terreno: TileMapLayer = m.get_node("Terreno")
	var c: Vector2i = _cella(m, p)
	assert_true(terreno.get_cell_source_id(c) >= 0, "la casella della partenza ha la sua tessera")
	assert_eq(terreno.get_cell_source_id(Vector2i(c.x + 200, c.y)), -1, "lontano non c'e' niente")
	m.call("segui", p + Vector2(200, 0) * m.tile)
	assert_eq(terreno.get_cell_source_id(c), -1, "spostandosi lontano il vecchio pezzo si libera")
	assert_eq(int(m.call("blocchi_caricati")), lato * lato, "sempre lo stesso numero di blocchi")
	m.free()


func test_le_caselle_bloccate_hanno_la_collisione() -> void:
	var m: Node2D = _mondo()
	var p: Vector2 = m.call("partenza")
	m.call("segui", p)
	var ost: TileMapLayer = m.get_node("Ostacoli")
	var c: Vector2i = _cella(m, p)
	var trovate: int = 0
	for y in range(c.y - 30, c.y + 30):
		for x in range(c.x - 30, c.x + 30):
			assert_eq(ost.get_cell_source_id(Vector2i(x, y)) >= 0, bool(m.call("bloccata", x, y)),
				"ostacolo dove i dati dicono bloccato (%d, %d)" % [x, y])
			if m.call("bloccata", x, y):
				trovate += 1
	assert_true(trovate > 0, "attorno al porto c'e' qualcosa che non si passa (il mare)")
	m.free()


func test_gli_oggetti_arrivano_col_loro_blocco() -> void:
	var m: Node2D = _mondo()
	var t: Array = []                                   # il trono e' uno solo: dove dicono i dati (data/world/scene.json sposta)
	for o in m.dati["oggetti"]:
		if str(o[0]).begins_with("trono_"):
			t = [o[1], o[2]]
	m.call("segui", Vector2(float(t[0]) * m.tile, float(t[1]) * m.tile))
	var trono: int = 0
	for c in m.get_children():
		if c is Sprite2D and (c as Sprite2D).texture != null and (c as Sprite2D).position.distance_to(
				Vector2(float(t[0]), float(t[1])) * m.tile) < 1.0:
			trono += 1
	assert_eq(trono, 1, "il trono sulla vetta")
	m.free()


func test_la_modalita_cupa_usa_i_suoi_fogli() -> void:
	var lum: Node2D = _mondo("luminoso")
	var cup: Node2D = _mondo("cupo")
	assert_eq(str(cup.call("tema_caricato")), "cupo", "tema cupo")
	var p: Vector2 = lum.call("partenza")
	lum.call("segui", p)
	cup.call("segui", p)
	var c: Vector2i = _cella(lum, p)
	var a: TileSetAtlasSource = lum.get_node("Terreno").tile_set.get_source(0)
	var b: TileSetAtlasSource = cup.get_node("Terreno").tile_set.get_source(0)
	assert_true(a.texture != b.texture and a.texture.get_image().get_data() != b.texture.get_image().get_data(),
		"fogli diversi")
	assert_eq(lum.call("bloccata", c.x, c.y), cup.call("bloccata", c.x, c.y), "stessi dati di gioco")
	lum.free()
	cup.free()


# --- US-8B12b: regione e zona dalla posizione ---------------------------------

func _ws() -> Node:
	return Engine.get_main_loop().root.get_node_or_null("WorldState")


func _vai(m: Node2D, luogo: String, dx: float = 0.0, dy: float = 0.0) -> void:
	var p: Array = (m.dati["luoghi"] as Dictionary)[luogo]
	m.call("aggiorna_regione", Vector2((float(p[0]) + dx + 0.5) * m.tile, (float(p[1]) + dy + 0.5) * m.tile))


func test_la_regione_viene_dalla_posizione() -> void:
	var prima: Dictionary = _ws().call("per_salvataggio")
	var m: Node2D = _mondo()
	_vai(m, "porto")
	assert_eq(str(_ws().call("regione_corrente")), "mirwada", "al porto: Mirwada")
	assert_eq(str(_ws().call("zona_corrente")), "porto", "zona: il porto")
	_vai(m, "trono_del_gigante")
	assert_eq(str(_ws().call("regione_corrente")), "marche_crepuscolo", "al trono: le Marche")
	assert_eq(str(_ws().call("zona_corrente")), "trono_del_gigante", "zona: il trono")
	assert_true(_ws().call("e_scoperta", "marche_crepuscolo"), "le Marche risultano scoperte")
	_vai(m, "campo_di_battaglia")
	assert_eq(str(_ws().call("zona_corrente")), "luogo_di_battaglia", "luoghi_mondo abbina il nome della mappa al tag")
	_vai(m, "rovine_del_boss")
	assert_eq(str(_ws().call("regione_corrente")), "", "terra di mezzo: nessuna regione dei dati")
	assert_almost_eq(float(_ws().call("densita_mistica_corrente")), 0.2, "densita' di default fuori dalle regioni")
	m.free()
	_ws().call("pulisci")
	_ws().call("da_salvataggio", prima)


func test_lontano_dai_luoghi_la_zona_e_vuota() -> void:
	var prima: Dictionary = _ws().call("per_salvataggio")
	var m: Node2D = _mondo()
	_vai(m, "trono_del_gigante")
	_vai(m, "trono_del_gigante", 0.0, 60.0)
	assert_eq(str(_ws().call("regione_corrente")), "marche_crepuscolo", "ancora nelle Marche")
	assert_eq(str(_ws().call("zona_corrente")), "", "nessun luogo vicino")
	m.free()
	_ws().call("pulisci")
	_ws().call("da_salvataggio", prima)


# --- US-8B12c: main nel mondo unico, NPC e passaggi -----------------------------

func _pr() -> Node:
	return Engine.get_main_loop().root.get_node("Progression")


func test_gli_npc_stanno_al_luogo_del_loro_tag() -> void:
	var m: Node2D = _mondo()
	m.call("crea_npc")
	var presenti: Dictionary = Engine.get_main_loop().root.get_node("NpcSystem").call("presenti", "mirwada")
	assert_true(not presenti.is_empty(), "a Mirwada c'e' qualcuno in questo momento")
	var viste: Dictionary = {}
	for id in presenti:
		var a: Node2D = m.get_node_or_null("Npc_%s" % id)
		assert_true(a != null, "NPC %s nel mondo" % id)
		if a == null:
			continue
		var c: Vector2i = _cella(m, a.position)
		var l: Vector2i = m.call("luogo_del_tag", "mirwada", str(presenti[id]))
		assert_true(Vector2(c).distance_to(Vector2(l)) <= 12.0, "%s vicino al suo luogo" % id)
		assert_false(m.call("bloccata", c.x, c.y), "%s su una casella calpestabile" % id)
		assert_false(viste.has(c), "%s non sta sopra un altro NPC" % id)
		viste[c] = true
		assert_true(a.get_node("AnimationMachine").sprite_frames != null, "%s ha il disegno" % id)
		var asp: String = str((Engine.get_main_loop().root.get_node("GameData").call("get_npc", id).get("aspetto", {}) as Dictionary).get("sprite", ""))
		assert_true(ResourceLoader.exists("res://assets/placeholder/personaggio_%s_idle.png" % asp),
			"%s ha il suo aspetto (%s), non il disegno del giocatore" % [id, asp])
	m.free()


func test_la_frontiera_si_apre_dalla_sequenza_4() -> void:
	var prima: Dictionary = _pr().call("per_salvataggio")
	var m: Node2D = _mondo()
	_pr().call("configura", "twilight_giant", 9)
	assert_false(m.call("ingresso_aperto", "frontiera_porte"), "prima della Sequenza 4 la Frontiera e' chiusa")
	var f: Array = (m.dati["luoghi"] as Dictionary)["approdo_frontiera"]
	assert_false(m.call("aggiorna_regione", Vector2((float(f[0]) + 0.5) * m.tile, (float(f[1]) + 0.5) * m.tile)),
		"entrare nella Frontiera e' respinto")
	assert_false(m.call("viaggia_a", "frontiera_porte"), "nemmeno col viaggio veloce")
	assert_true(str(m.call("motivo_respinto", "frontiera_porte")).contains("4"), "e la scritta dice a quale Sequenza tornare")
	assert_eq(str(m.call("motivo_respinto", "mirwada")), "", "dove si entra non c'e' scritta")
	_pr().call("configura", "twilight_giant", 4)
	assert_true(m.call("ingresso_aperto", "frontiera_porte"), "alla Sequenza 4 si entra")
	_pr().call("configura", "twilight_giant", 1)
	assert_true(m.call("ingresso_aperto", "frontiera_porte"), "e alla Sequenza 1 anche: la prova finale e' li'")
	for pid in ["fool", "error", "door"]:
		_pr().call("configura", pid, 9)
		assert_true(m.call("ingresso_aperto", "frontiera_porte"), "%s e' di casa: entra dalla Sequenza 9" % pid)
	assert_true(m.call("ingresso_aperto", "mirwada"), "Mirwada non ha gating d'ingresso")
	m.free()
	_ws().call("pulisci")
	_pr().call("da_salvataggio", prima)


## US-1302: la prova finale si puo' superare nel gioco vero. Alla Sequenza 1 la Frontiera e' aperta, di notte
## l'antagonista sta alla soglia su una casella dove si arriva a piedi dall'arrivo della soglia del faro, e la sua
## scelta (tier angel) scrive il flag che chiude la tribolazione 1->0.
func test_alla_soglia_di_notte_c_e_l_antagonista_e_ci_si_arriva() -> void:
	var prima: Dictionary = _pr().call("per_salvataggio")
	var root: Node = Engine.get_main_loop().root
	var ts: Node = root.get_node("TimeSystem")
	var gd: Node = root.get_node("GameData")
	_pr().call("configura", "twilight_giant", 1)
	ts.call("forza_momento", "notte_fonda")
	var m: Node2D = _mondo()
	assert_true(m.call("ingresso_aperto", "frontiera_porte"), "alla Sequenza 1 nella Frontiera si entra")
	m.call("crea_npc")
	var a: Node2D = m.get_node_or_null("Npc_npc_antagonista")
	assert_true(a != null, "di notte l'antagonista e' nel mondo")
	if a != null:
		var c: Vector2i = _cella(m, a.position)
		assert_eq(str(m.call("regione_a", c.x, c.y)), "frontiera_porte", "nella Frontiera")
		var sf: Dictionary = gd.call("get_mezzo", "soglia_faro")
		var arr: Array = (m.dati["luoghi"] as Dictionary)[str(sf.get("arrivo", ""))]
		var sc: Array = sf.get("scostamento_arrivo", [0, 0])
		var da: Vector2i = m.call("cella_libera", Vector2i(int(arr[0]) + int(sc[0]), int(arr[1]) + int(sc[1])))
		var visto: PackedByteArray = _bfs(m, PackedInt32Array([da.y * m.larghezza + da.x]), false)
		var vicino := false
		for d in [Vector2i.ZERO, Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var q: Vector2i = c + d
			vicino = vicino or visto[q.y * m.larghezza + q.x] == 1
		assert_true(vicino, "dall'arrivo della soglia del faro ci si arriva a piedi")
	var dlg: Dictionary = gd.call("get_dialogue", str(gd.call("get_npc", "npc_antagonista").get("dialogue_id", "")))
	var scrive := false
	for s in ((dlg.get("nodes", {}) as Dictionary).get(str(dlg.get("start", "")), {}) as Dictionary).get("choices", []):
		for e in (s as Dictionary).get("effetti", []):
			scrive = scrive or str((e as Dictionary).get("id", "")) == "tribolazione_soglia_varcata"
	assert_true(scrive, "una scelta del suo dialogo scrive il flag della prova finale")
	var trib: Dictionary = gd.call("get_tribulation", "trib_1_0") if gd.has_method("get_tribulation") else {}
	if not trib.is_empty():
		assert_true(JSON.stringify(trib).contains("tribolazione_soglia_varcata"), "ed e' il flag che la prova 1->0 aspetta")
	m.free()
	ts.call("libera_momento")
	_ws().call("pulisci")
	_pr().call("da_salvataggio", prima)


func test_il_viaggio_veloce_porta_al_primo_luogo_della_regione() -> void:
	var prima: Dictionary = _ws().call("per_salvataggio")
	var m: Node2D = _mondo()
	var p := Node2D.new()
	p.add_to_group("player")
	m.add_child(p)
	Engine.get_main_loop().root.add_child(m)
	assert_true(m.call("viaggia_a", "marche_crepuscolo"), "si viaggia verso le Marche")
	var c: Vector2i = _cella(m, p.position)
	assert_eq(str(m.call("regione_a", c.x, c.y)), "marche_crepuscolo", "arrivato nelle Marche")
	assert_false(m.call("bloccata", c.x, c.y), "su una casella calpestabile")
	assert_eq(str(_ws().call("regione_corrente")), "marche_crepuscolo", "WorldState aggiornato")
	assert_false(m.call("viaggia_a", "marche_crepuscolo"), "gia' qui: niente viaggio")
	m.free()
	_ws().call("pulisci")
	_ws().call("da_salvataggio", prima)


func test_il_main_parte_dal_mondo_unico() -> void:
	var main: Node = load("res://scenes/main.tscn").instantiate()
	var m: Node2D = main.get_node("Mondo")
	assert_true(m.get_script() == Mondo, "il main usa il mondo unico")
	assert_true(m.get_node_or_null("Player") != null, "il giocatore e' dentro il mondo (y_sort)")
	assert_true(m.get_node_or_null("Enemy") == null, "niente nemico di prova: i nemici vengono dai layout")
	main.free()


# --- 2026-10-25: le Marche si raggiungono solo volando o dal sottosuolo ----------

## Caselle raggiungibili dalla partenza: a piedi (solo caselle libere) o in volo
## (anche i dislivelli, mai l'acqua o il vuoto).
func _raggiungibili(m: Node2D, volo: bool) -> PackedByteArray:
	var p: Vector2 = m.call("partenza")
	return _bfs(m, PackedInt32Array([int(p.y / m.tile) * m.larghezza + int(p.x / m.tile)]), volo)


func _luogo_raggiunto(m: Node2D, visto: PackedByteArray, luogo: String, raggio: int = 2) -> bool:
	var l: Array = (m.dati["luoghi"] as Dictionary)[luogo]
	for dy in range(-raggio, raggio + 1):
		for dx in range(-raggio, raggio + 1):
			var x: int = int(l[0]) + dx
			var y: int = int(l[1]) + dy
			if x >= 0 and y >= 0 and x < m.larghezza and y < m.altezza and visto[y * m.larghezza + x] == 1:
				return true
	return false


func test_alle_regioni_senza_cammino_non_si_arriva_a_piedi_ma_volando_si() -> void:
	var m: Node2D = _mondo()
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var piedi: PackedByteArray = _raggiungibili(m, false)
	var volo: PackedByteArray = _raggiungibili(m, true)
	var controllate := 0
	for luogo in (m.dati["luoghi"] as Dictionary):
		var l: Array = m.dati["luoghi"][luogo]
		var rid: String = str(m.call("regione_a", int(l[0]), int(l[1])))
		var reg: Dictionary = gd.call("get_region", rid)
		if reg.is_empty() or rid == "frontiera_porte":
			continue                                   # mare/isole; la Frontiera e' ancora da decidere
		var accesso: Array = reg.get("accesso", ["a_piedi"])
		if "a_piedi" in accesso:
			assert_true(_luogo_raggiunto(m, piedi, luogo), "%s (%s) si raggiunge a piedi" % [luogo, rid])
		else:
			# la casella esatta: il Passo tra le Rupi sta sul bordo, ai suoi piedi si arriva
			assert_false(_luogo_raggiunto(m, piedi, luogo, 0), "%s (%s) NON si raggiunge a piedi" % [luogo, rid])
			if "volo" in accesso:
				assert_true(_luogo_raggiunto(m, volo, luogo), "%s (%s) si raggiunge volando" % [luogo, rid])
			controllate += 1
	assert_true(controllate > 0, "almeno una regione chiusa a piedi (le Marche)")
	m.free()


func test_i_dislivelli_hanno_il_loro_strato_di_collisione() -> void:
	var m: Node2D = _mondo()
	var t: Array = (m.dati["luoghi"] as Dictionary)["trono_del_gigante"]
	var p := Vector2(float(t[0]) * m.tile, float(t[1]) * m.tile)
	m.call("segui", p)
	var ost: TileMapLayer = m.get_node("Ostacoli")
	var dislivelli := 0
	var acqua := 0
	var c := Vector2i(int(t[0]), int(t[1]))
	for y in range(c.y - 24, c.y + 24):                # dentro i blocchi caricati
		for x in range(c.x - 24, c.x + 24):
			if not m.call("bloccata", x, y):
				continue
			var atlante: Vector2i = ost.get_cell_atlas_coords(Vector2i(x, y))
			if m.call("dislivello", x, y):
				assert_eq(atlante, Vector2i(1, 0), "dislivello sulla tessera dei dislivelli (%d, %d)" % [x, y])
				dislivelli += 1
			elif ost.get_cell_source_id(Vector2i(x, y)) >= 0:
				assert_eq(atlante, Vector2i(0, 0), "acqua sulla tessera dei muri (%d, %d)" % [x, y])
				acqua += 1
	assert_true(dislivelli > 0, "attorno al Trono ci sono dislivelli")
	var ts: TileSet = ost.tile_set
	assert_eq(ts.get_physics_layer_collision_layer(1), 16, "i dislivelli stanno sullo strato 5")
	m.free()


func test_chi_vola_passa_i_dislivelli() -> void:
	var p: CharacterBody2D = load("res://scenes/player.tscn").instantiate()
	assert_true(p.get_collision_mask_value(1) and p.get_collision_mask_value(5), "a piedi: muri e dislivelli")
	assert_false(p.call("in_volo"), "si parte a piedi")
	p.call("imposta_volo", true)
	assert_true(p.call("in_volo"), "in volo")
	assert_false(p.get_collision_mask_value(5), "in volo i dislivelli non fermano")
	assert_false(p.get_collision_mask_value(1), "e nemmeno l'acqua e il vuoto (2026-10-26: alla Frontiera anche volando)")
	var e: CharacterBody2D = load("res://scenes/enemy.tscn").instantiate()
	assert_true(e.get_collision_mask_value(5), "i nemici non scendono dai dislivelli")
	p.free()
	e.free()


# --- 2026-10-25: il sottosuolo, secondo livello sulla stessa griglia --------------

func test_gli_ingressi_del_sottosuolo_sono_nel_mondo() -> void:
	var m: Node2D = _mondo()
	m.call("crea_ingressi")
	var ing: Dictionary = (m.dati.get("sottosuolo", {}) as Dictionary).get("ingressi", {})
	assert_true(ing.size() >= 40, "il sottosuolo ha i suoi ingressi (%d)" % ing.size())
	for nome in ing:
		var a: Node2D = m.get_node_or_null("Ingresso_%s" % nome)
		assert_true(a != null and (a.get_node("Disegno") as Sprite2D).texture != null, "%s ha il suo disegno" % nome)
	m.free()


func test_scendere_e_risalire_da_un_ingresso() -> void:
	var prima: Dictionary = _ws().call("per_salvataggio")
	var m: Node2D = _mondo()
	var p := Node2D.new()
	p.add_to_group("player")
	m.add_child(p)
	Engine.get_main_loop().root.add_child(m)
	m.call("crea_npc")
	m.call("crea_ingressi")
	var v: Array = (m.dati["sottosuolo"]["ingressi"] as Dictionary)["fogne_1"]
	var c := Vector2i(int(v[0]), int(v[1]))
	var sopra: int = m.call("tessera_a", c.x, c.y)
	assert_true(m.call("attraversa", "fogne_1"), "si scende dalla botola")
	assert_eq(str(m.get("livello")), "sottosuolo", "ora si e' sotto")
	var q: Vector2i = _cella(m, p.position)
	assert_false(m.call("bloccata", q.x, q.y), "sotto si arriva su una casella libera")
	assert_true(Vector2(q).distance_to(Vector2(c)) <= 3.0, "nello stesso punto dell'ingresso")
	for n in m.get_children():
		if n is Area2D and n.has_meta("npc_id"):
			assert_false((n as Area2D).visible, "gli NPC della superficie non si vedono sotto")
			break
	assert_true(m.call("attraversa", "fogne_1"), "si risale")
	assert_eq(str(m.get("livello")), "superficie", "di nuovo in superficie")
	assert_eq(int(m.call("tessera_a", c.x, c.y)), sopra, "le tessere della superficie tornano")
	m.free()
	_ws().call("pulisci")
	_ws().call("da_salvataggio", prima)


## Dalle fogne di Mirwada, camminando sotto terra, si arriva alle catacombe: le
## loro uscite sono nelle regioni con "sottosuolo" in accesso (le Marche).
func test_dal_sottosuolo_si_arriva_alle_regioni_che_lo_prevedono() -> void:
	var m: Node2D = _mondo()
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var piedi: PackedByteArray = _raggiungibili(m, false)
	var ing: Dictionary = m.dati["sottosuolo"]["ingressi"]
	var partenze := PackedInt32Array()
	for nome in ing:
		if _luogo_cella_raggiunta(m, piedi, ing[nome]):
			partenze.append(int(ing[nome][1]) * m.larghezza + int(ing[nome][0]))
	assert_true(partenze.size() > 0, "dalla partenza si arriva a piedi ad almeno un ingresso")
	assert_true(m.call("cambia_livello", "sottosuolo"), "il sottosuolo e' esportato")
	var sotto: PackedByteArray = _bfs(m, partenze, false)
	var regioni_raggiunte := {}
	for nome in ing:
		if _luogo_cella_raggiunta(m, sotto, ing[nome]):
			regioni_raggiunte[str(m.call("regione_a", int(ing[nome][0]), int(ing[nome][1])))] = true
	for reg in gd.call("get_regions"):
		if "sottosuolo" in ((reg as Dictionary).get("accesso", []) as Array):
			assert_true(regioni_raggiunte.has(str(reg["id"])), "dal sottosuolo si sbuca in %s" % reg["id"])
	m.free()


func _luogo_cella_raggiunta(m: Node2D, visto: PackedByteArray, v: Array) -> bool:
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var x: int = int(v[0]) + dx
			var y: int = int(v[1]) + dy
			if x >= 0 and y >= 0 and x < m.larghezza and y < m.altezza and visto[y * m.larghezza + x] == 1:
				return true
	return false


func _bfs(m: Node2D, partenze: PackedInt32Array, volo: bool) -> PackedByteArray:
	var b: PackedByteArray = m.call("blocchi_grezzi")
	var w: int = m.larghezza
	var visto := PackedByteArray()
	visto.resize(w * m.altezza)
	var coda := partenze.duplicate()
	for c in partenze:
		visto[c] = 1
	var i := 0
	while i < coda.size():
		var c: int = coda[i]
		i += 1
		var x: int = c % w
		for n in [c - 1 if x > 0 else -1, c + 1 if x < w - 1 else -1, c - w, c + w]:
			if n < 0 or n >= visto.size() or visto[n] == 1:
				continue
			var k: int = b[n]
			if k == 0 or (volo and k != 255):
				visto[n] = 1
				coda.append(n)
	return visto


# --- 2026-10-25: il contenuto dei layout (fase 10/11) sul mondo generato ---------

func test_nemici_e_oggetti_dei_layout_stanno_nella_loro_regione() -> void:
	var m: Node2D = _mondo()
	m.call("popola")
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var attesi := 0
	var dietro: Dictionary = m.call("_zone_dei_varchi")         # US-8B21b: quelle stanno negli interni
	var boss_dietro: Dictionary = {}
	for reg in gd.call("get_regions"):
		var lay: Dictionary = gd.call("get_layout", str(reg["id"]))
		var rects: Array = (dietro.get(str(reg["id"]), {}) as Dictionary).values()
		for k in ["nemici", "oggetti"]:
			for e in lay.get(k, []):
				if m.call("_in_rect", e, rects):
					if float((e as Dictionary).get("scala", 1.0)) > 1.0:
						boss_dietro[str(reg["id"])] = true
				else:
					attesi += 1
	var camp: Dictionary = gd.call("get_campagna")
	attesi += (camp.get("nemici", []) as Array).size() + (camp.get("oggetti", []) as Array).size()
	var trovati := 0
	var boss: Dictionary = {}
	var posti: Dictionary = {}
	for c in m.get_children():
		if not c.has_meta("regione_layout") or str(c.get_meta("regione_layout")) == "sparsi":   # US-1515: in un luogo suo
			continue
		trovati += 1
		var rid: String = str(c.get_meta("regione_layout"))
		var cella: Vector2i = _cella(m, (c as Node2D).position)
		var attesa: String = "terra_di_mezzo" if rid == "campagna" else rid
		if c is CharacterBody2D:                          # gli oggetti stanno accanto alla loro cosa (US-8C35, test sotto)
			assert_eq(str(m.call("regione_a", cella.x, cella.y)), attesa, "%s sta nella sua regione (%s)" % [c.name, rid])
		var liv: String = str(c.get_meta("livello", "superficie"))
		m.call("cambia_livello", liv)
		assert_false(m.call("bloccata", cella.x, cella.y), "%s su una casella libera del suo livello (%s)" % [c.name, liv])
		m.call("cambia_livello", "superficie")
		assert_false(posti.has(cella), "%s non sta sopra un altro" % c.name)
		posti[cella] = true
		if c.has_node("Boss") or (c is CharacterBody2D and (c as Node2D).scale.x > 1.0):    # fuori scena: il gruppo arriva in _ready
			boss[rid] = true
	assert_eq(trovati, attesi, "tutti i nemici e gli oggetti dei layout sono nel mondo")
	for reg in gd.call("get_regions"):
		if not (gd.call("get_layout", str(reg["id"])) as Dictionary).is_empty():
			assert_true(boss.has(str(reg["id"])) or boss_dietro.has(str(reg["id"])),
					"%s ha il suo boss (all'aperto o dietro un varco)" % reg["id"])
	m.free()


## US-8C35: quello che e' posato nel mondo si vede: niente dietro un tetto, una chioma o una bancarella.
func test_niente_e_posato_dietro_un_disegno() -> void:
	var m: Node2D = _mondo()
	Engine.get_main_loop().root.add_child(m)              # posa tutto: oggetti, persone, nemici, porte, forzieri
	var viste := 0
	for c in m.get_children():
		if not (c is Node2D and (c.has_meta("preso_id") or c.has_meta("npc_id") or c.has_meta("interno_id") \
				or c.has_meta("regione_layout") or str(c.name).begins_with("Chiave_"))):
			continue
		if str(c.get_meta("livello", "superficie")) != "superficie" or c.has_node("Boss"):
			continue
		viste += 1
		assert_true(bool(m.call("in_vista", _cella(m, (c as Node2D).position))), "%s si vede (%s)" % [c.name, _cella(m, (c as Node2D).position)])
	assert_true(viste > 150, "guardate %d cose" % viste)
	m.free()


## US-8C35: un oggetto a terra sta accanto alla cosa che lo spiega.
func test_ogni_oggetto_a_terra_ha_la_sua_cosa_accanto() -> void:
	var m: Node2D = _mondo()
	m.call("popola")
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var specie: Dictionary = {"campagna": gd.call("get_campagna")}
	for reg in gd.call("get_regions"):
		specie[str(reg["id"])] = gd.call("get_layout", str(reg["id"]))
	for c in m.get_children():
		if not c.has_meta("preso_id"):
			continue
		var chiave: PackedStringArray = str(c.get_meta("preso_id")).split("@")
		var o: Dictionary = specie[chiave[0]]["oggetti"][int(chiave[1])]
		var posto: Vector2i = m.call("accanto", str(o.get("luogo", "")), str(o.get("accanto", "")))
		assert_true(posto.x >= 0, "%s: '%s' c'e' a %s" % [o["item_id"], o.get("accanto", ""), o.get("luogo", "")])
		assert_true(Vector2(posto - _cella(m, (c as Node2D).position)).length() <= 5.0, "%s le sta accanto" % o["item_id"])
	m.free()


## US-8C35: la partita comincia davanti alla porta di casa, in vista.
func test_si_comincia_davanti_a_casa() -> void:
	var m: Node2D = _mondo()
	m.call("crea_porte")
	var p: Vector2i = _cella(m, m.call("partenza"))
	assert_eq(p, _cella(m, (m.get_node("Porta_base_casa") as Node2D).position) + Vector2i(0, 1), "un passo fuori dalla porta")
	assert_true(bool(m.call("in_vista", p)), "e non dietro la statua o una bancarella")
	m.free()


func test_un_elemento_di_una_zona_va_vicino_al_suo_luogo() -> void:
	var m: Node2D = _mondo()
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var lay: Dictionary = gd.call("get_layout", "mirwada")
	var r: Array = (lay["zone"] as Dictionary)["porto"]
	var posto: Dictionary = m.call("posto_dal_layout", "mirwada", lay, int(r[0]) + int(r[2]) / 2, int(r[1]) + int(r[3]) / 2)
	var c: Vector2i = posto["cella"]
	assert_eq(str(posto["livello"]), "superficie", "il porto e' in superficie")
	var porto: Vector2i = m.call("luogo_del_tag", "mirwada", "porto")
	assert_true(Vector2(c).distance_to(Vector2(porto)) <= 6.0, "il centro della zona del porto finisce al porto")
	m.free()


func test_il_sotterraneo_di_mirwada_e_nelle_fogne() -> void:
	var m: Node2D = _mondo()
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var lay: Dictionary = gd.call("get_layout", "mirwada")
	var r: Array = (lay["zone"] as Dictionary)["sotterraneo"]
	var posto: Dictionary = m.call("posto_dal_layout", "mirwada", lay, int(r[0]) + int(r[2]) / 2, int(r[1]) + int(r[3]) / 2)
	assert_eq(str(posto["livello"]), "sottosuolo", "la zona 'sotterraneo' del layout va sotto terra")
	var boss: Array = m.dati["sottosuolo"]["boss"]["boss_fogne"]
	assert_true(Vector2(posto["cella"]).distance_to(Vector2(float(boss[0]), float(boss[1]))) <= 8.0, "vicino al boss delle fogne")
	m.call("popola")
	for c in m.get_children():
		if c is CharacterBody2D and str(c.get_meta("livello", "")) == "sottosuolo":
			assert_false((c as CanvasItem).visible, "un nemico del sottosuolo non si vede in superficie")
			m.call("cambia_livello", "sottosuolo")
			assert_true((c as CanvasItem).visible, "sotto terra si vede")
			break
	m.free()


func test_nessun_nemico_vicino_alla_partenza() -> void:
	var m: Node2D = _mondo()
	m.call("popola")
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var r: float = float((gd.call("get_balance", "mondo") as Dictionary).get("raggio_partenza_senza_nemici", 0))
	assert_true(r > 0.0, "il raggio e' nei dati")
	var sp: Vector2 = m.call("partenza")
	for c in m.get_children():
		if c is CharacterBody2D and c.has_meta("regione_layout"):
			assert_true((c as Node2D).position.distance_to(sp) / m.tile > r, "%s lontano dalla partenza" % c.name)
	m.free()


# --- US-8B18: edifici e porte verso gli interni -------------------------------------

func test_gli_edifici_stanno_sul_loro_sedime_e_non_si_attraversano() -> void:
	var m: Node2D = _mondo()
	var ed: Array = m.dati.get("edifici", [])
	assert_true(ed.size() > 100, "la citta' e i villaggi hanno i loro edifici (%d)" % ed.size())
	var sp: Vector2 = m.call("partenza")
	var cp := Vector2i(int(sp.x / m.tile), int(sp.y / m.tile))
	for e in ed:
		var x0: int = int(e[0])
		var y0: int = int(e[1])
		assert_true(m.call("bloccata", x0 + int(e[2]) / 2, y0 + int(e[3]) / 2), "il sedime %s non si attraversa" % [e])
		assert_false(cp.x >= x0 and cp.x < x0 + int(e[2]) and cp.y >= y0 and cp.y < y0 + int(e[3]), "la partenza non e' dentro una casa")
	var con_sprite := 0
	for o in m.dati["oggetti"]:
		if str(o[0]).begins_with("edificio_"):
			con_sprite += 1
			assert_true((m.dati["sprite"] as Dictionary).has(str(o[0])), "%s ha il suo disegno" % o[0])
	assert_eq(con_sprite, ed.size(), "un disegno per edificio")
	m.free()


func test_ogni_interno_ha_la_sua_porta_su_una_casa() -> void:
	var m: Node2D = _mondo()
	m.call("crea_porte")
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var interni: Array = []
	for reg in gd.call("get_regions"):
		interni.append_array((gd.call("get_layout", str(reg["id"])) as Dictionary).get("edifici", []))
	interni.append_array((gd.call("get_campagna") as Dictionary).get("edifici", []))
	assert_eq(interni.size(), 23, "23 interni nei dati (14 + 3 basi, US-8B20b, + 6 case dei personaggi, US-8C14)")
	for spec in interni:
		var iid: String = str(spec["interno_id"])
		var porta: Area2D = m.get_node_or_null("Porta_%s" % iid)
		assert_true(porta != null, "%s ha una porta" % iid)
		if porta == null:
			continue
		var c: Vector2i = _cella(m, porta.position)
		var liv: String = str(porta.get_meta("livello"))
		m.call("cambia_livello", liv)
		assert_false(m.call("bloccata", c.x, c.y), "la porta di %s e' su una casella libera (%s)" % [iid, liv])
		if liv == "superficie":
			var su_casa := false
			for e in m.dati["edifici"]:
				if c == Vector2i(int(e[0]) + int(e[2]) / 2, int(e[1]) + int(e[3])):
					su_casa = true
			assert_true(su_casa, "la porta di %s e' davanti a una casa" % iid)
			for dy in [1, 2, 3]:
				assert_false(m.call("bloccata", c.x, c.y + dy), "la soglia di %s non e' sotto il tetto di un'altra casa" % iid)
			if spec.has("villaggio"):
				var v: Array = (m.dati["villaggi"] as Dictionary).get(spec["villaggio"], m.dati["luoghi"].get(spec["villaggio"]))
				assert_true(Vector2(c).distance_to(Vector2(v[0], v[1])) < 16.0, "%s sta nel suo villaggio" % iid)
		m.call("cambia_livello", "superficie")
	m.free()


func test_entrare_e_uscire_da_un_interno() -> void:
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p := CharacterBody2D.new()
	p.add_to_group("player")
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)                  # _ready crea anche le porte
	var porta: Area2D = m.get_node("Porta_mirwada_bettola_del_porto")
	assert_true(m.call("entra", porta), "si entra nella bettola")
	assert_true(m.call("in_un_interno"), "dentro")
	assert_eq(p.get_parent().get("interno_id"), "mirwada_bettola_del_porto", "il giocatore esce dal nodo mondo ed entra nella stanza")
	assert_false(m.visible, "il mondo si nasconde")
	m.call("esci")
	assert_false(m.call("in_un_interno"), "fuori")
	assert_eq(p.get_parent(), m, "il giocatore torna nel mondo")
	assert_true(p.position.distance_to(porta.position) < 1.0, "davanti alla porta")
	main.free()


## US-8B18e: entrando la camera inquadra la stanza: piu' piccola dello schermo sta ferma in basso al centro (l'HUD in
## alto non copre le stanze a nord); piu' grande la camera la segue dentro i suoi bordi, con l'HUD sopra la fila in cima.
func test_entrando_la_camera_inquadra_la_stanza() -> void:
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p := CharacterBody2D.new()
	p.add_to_group("player")
	var cam: Camera2D = preload("res://scripts/game_camera.gd").new()
	p.add_child(cam)
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)
	var vis: Vector2 = cam.get_viewport_rect().size / cam.zoom
	for iid in ["base_casa", "archivio_torre_osservazione"]:
		assert_true(m.call("entra", m.get_node("Porta_" + iid)), "si entra in %s" % iid)
		var r: Rect2 = (m.get("_interno") as Node).call("riquadro")
		assert_eq(cam.limit_bottom, int(r.end.y), "%s: il fondo della stanza e' il fondo dello schermo" % iid)
		assert_true(absf((cam.limit_left + cam.limit_right) / 2.0 - r.get_center().x) <= 1.0, "%s: al centro" % iid)
		assert_eq(cam.limit_right - cam.limit_left, int(maxf(r.size.x, vis.x)), "%s: largo quanto lo schermo o la stanza" % iid)
		assert_eq(cam.limit_bottom - cam.limit_top, int(r.size.y + maxf(vis.y - r.size.y, float(cam.call("margine_hud")))),
				"%s: lo spazio in piu' sta sopra, almeno quanto l'HUD" % iid)
		m.call("esci")
		assert_eq(cam.limit_right, int(m.larghezza * m.tile), "fuori tornano i bordi del mondo")
	main.free()


func test_salvare_dentro_un_interno_riporta_davanti_alla_porta() -> void:
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p := CharacterBody2D.new()
	p.add_to_group("player")
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)
	var porta: Area2D = m.get_node("Porta_mirwada_bettola_del_porto")
	m.call("entra", porta)
	var dati: Dictionary = Engine.get_main_loop().root.get_node("GameState").call("snapshot")
	assert_eq(dati["posizione"], porta.position, "si salva la porta, non le coordinate della stanza")
	assert_eq(str(dati["mondo"]["livello"]), "superficie", "e il livello")
	var sotto: Vector2 = Vector2(589.5, 371.5) * float(m.tile)
	m.call("riprendi", "sottosuolo", sotto)
	assert_false(m.call("in_un_interno"), "caricando si esce dall'interno")
	assert_eq(m.livello, "sottosuolo", "sul livello salvato")
	assert_eq(p.get_parent(), m, "il giocatore e' di nuovo nel mondo")
	assert_eq(p.position, sotto, "nel punto salvato")
	m.call("cambia_livello", "superficie")
	main.free()


# --- US-8B21a: varchi come ingressi verso le sotto-aree -------------------------------

func test_ogni_varco_e_un_ingresso_nella_sua_regione() -> void:
	var m: Node2D = _mondo()
	m.call("crea_varchi")
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var visti := 0
	for reg in gd.call("get_regions"):
		for g in (reg as Dictionary).get("gating", []):
			if not (g as Dictionary).has("varco"):
				continue
			visti += 1
			var porta: Area2D = m.get_node_or_null("Varco_%s" % g["area"])
			assert_true(porta != null, "il varco %s e' sulla mappa" % g["area"])
			if porta == null:
				continue
			var c: Vector2i = _cella(m, porta.position)
			assert_eq(str(m.call("regione_a", c.x, c.y)), str(reg["id"]), "%s nella sua regione" % g["area"])
			assert_false(m.call("bloccata", c.x, c.y), "%s su una casella libera" % g["area"])
			assert_eq(str(porta.get_meta("interno_id")), str(g["varco"]["interno"]), "%s porta al suo interno" % g["area"])
			assert_false((gd.call("get_interno", str(g["varco"]["interno"])) as Dictionary).is_empty(), "l'interno esiste")
			assert_true(porta.get_node("Chiuso") != null and porta.get_node("Aperto") != null, "disegno chiuso e aperto")
			m.call("segui", porta.position)
			for o in m.get_children():                   # davanti al varco niente alberi o rocce
				if o is Sprite2D:
					var co: Vector2i = _cella(m, (o as Sprite2D).position)
					assert_false(Rect2i(c.x - 3, c.y - 2, 7, 7).has_point(co), "spiazzo sgombro davanti a %s" % g["area"])
	assert_eq(visti, 7, "sette sotto-aree con un varco (la settima e' il teatro della Frontiera, US-1305c)")
	m.free()


func test_un_varco_chiuso_non_fa_entrare_e_aperto_si() -> void:
	var ks: Node = Engine.get_main_loop().root.get_node("KnowledgeStore")
	ks.call("dimentica", "testi_ordine_minore")
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p := CharacterBody2D.new()
	p.add_to_group("player")
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)
	var varco: Area2D = m.get_node("Varco_ali_interne")
	m.call("_aggiorna_varchi")
	assert_true((varco.get_node("Chiuso") as CanvasItem).visible, "senza la conoscenza il varco e' chiuso")
	assert_eq((varco.get_node("Prompt") as Label).text, tr("HUD_VARCO_CHIUSO"), "e lo dice, senza dire come si apre")
	assert_false(m.call("entra", varco), "chiuso non si entra")
	ks.call("impara", "testi_ordine_minore")
	m.call("_aggiorna_varchi")
	assert_true((varco.get_node("Aperto") as CanvasItem).visible, "con la conoscenza si apre")
	assert_true(m.call("entra", varco), "aperto si entra")
	assert_eq(p.get_parent().get("interno_id"), "archivio_sala_dei_sigilli", "nella sala dei sigilli")
	m.call("esci")
	assert_true(p.position.distance_to(varco.position) < 1.0, "e si torna davanti al varco")
	ks.call("dimentica", "testi_ordine_minore")
	main.free()


# --- US-8B21b: il contenuto delle zone dietro i varchi sta negli interni ----------------

func test_dentro_la_cripta_c_e_il_contenuto_della_sua_zona() -> void:
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p := CharacterBody2D.new()
	p.add_to_group("player")
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)
	for c in m.get_children():
		if str(c.get_meta("regione_layout", "")) == "marche_crepuscolo" and c.get("char_id") == "acciaio_stellare":
			assert_true(false, "l'oggetto della cripta non e' all'aperto")
	var ws: Node = Engine.get_main_loop().root.get_node("WorldState")
	ws.call("apri_gate", "marche_crepuscolo/cripte")
	var varco: Area2D = m.get_node("Varco_cripte")
	var ospiti: Dictionary = m.call("ospiti_del_varco", varco)
	assert_eq((ospiti["oggetti"] as Array).size(), 1, "la zona della cripta ha il suo oggetto")
	assert_true(m.call("entra", varco), "il varco aperto fa entrare")
	var stanza: Node = p.get_parent()
	var trovato := false
	for c in stanza.get_children():
		if c.get("char_id") == "acciaio_stellare":
			trovato = true
			var cella := Vector2i(int((c as Node2D).position.x / 32), int((c as Node2D).position.y / 32))
			assert_eq((stanza as TileMapLayer).get_cell_atlas_coords(cella).x, 0, "sul pavimento della cripta")
	assert_true(trovato, "dentro la cripta c'e' l'acciaio stellare")
	m.call("esci")
	ws.call("pulisci")
	main.free()


## US-8B21d: nelle stanze dei varchi i nemici partono lontani dalla porta e aspettano un attimo.
func test_i_nemici_dei_varchi_partono_lontani_dalla_porta_e_aspettano() -> void:
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p := CharacterBody2D.new()
	p.add_to_group("player")
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var ws: Node = Engine.get_main_loop().root.get_node("WorldState")
	var bm: Dictionary = gd.call("get_balance", "mondo")
	var lontano: int = int(bm.get("interni_distanza_nemici_porta", 0))
	assert_gt(float(lontano), 2.0, "la distanza dalla porta e' un dato")
	var visti: int = 0
	for r in gd.call("get_regions"):
		for g in (r as Dictionary).get("gating", []):
			var varco: Area2D = m.get_node_or_null("Varco_" + str((g as Dictionary).get("area", "")))
			if varco == null:
				continue
			ws.call("apri_gate", "%s/%s" % [str((r as Dictionary).get("id", "")), str((g as Dictionary).get("area", ""))])
			if not m.call("entra", varco):
				continue
			var stanza: Node2D = p.get_parent()
			for c in stanza.get_children():
				if c.is_in_group("nemici"):
					visti += 1
					var d: Vector2 = ((c as Node2D).global_position - p.global_position) / 32.0
					assert_gt(maxf(absf(d.x), absf(d.y)), float(lontano) - 0.01,
						"%s: il nemico e' a piu' di %d caselle dalla porta" % [varco.name, lontano])
					assert_almost_eq(float(c.get("_attesa_left")), float(bm.get("interni_attesa_nemici_s", 0.0)),
						"e aspetta prima di inseguire")
			m.call("esci")
	assert_gt(float(visti), 0.0, "almeno un varco ha dei nemici")
	ws.call("pulisci")
	main.free()


# --- US-8B91: barca dal porto -------------------------------------------------------

func test_la_barca_e_ormeggiata_al_porto() -> void:
	var m: Node2D = _mondo()
	m.call("crea_barca")
	var barca: Node2D = m.get_node_or_null("Barca")
	assert_true(barca != null, "la barca c'e'")
	var c: Vector2i = _cella(m, barca.position)
	assert_true(m.call("acqua", c.x, c.y), "sta nell'acqua")
	assert_true((m.call("_costa_vicina", c) as Vector2i).x >= 0, "accanto a una costa dove si scende")
	var porto: Array = m.dati["luoghi"]["porto"]
	assert_true(Vector2(c).distance_to(Vector2(porto[0], porto[1])) < 10.0, "vicino al porto")
	m.free()


func test_in_barca_la_terra_non_si_attraversa_e_si_scende_alla_costa() -> void:
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p: CharacterBody2D = load("res://scenes/player.tscn").instantiate()
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)
	var barca: Node2D = m.get_node("Barca")
	var ormeggio: Vector2i = _cella(m, barca.position)
	assert_true(m.call("sali_in_barca"), "si sale")
	assert_true(p.call("in_barca"), "a bordo")
	assert_false(p.get_collision_mask_value(1), "l'acqua non ferma piu'")
	var costa: Vector2i = m.call("_costa_vicina", ormeggio)
	var prima: Vector2 = p.global_position
	p.global_position = (Vector2(costa) + Vector2(0.5, 0.5)) * m.tile         # un passo sulla terra...
	p.call("_resta_dove_si_puo", prima)
	assert_true(m.call("acqua", _cella(m, p.global_position).x, _cella(m, p.global_position).y), "...non si fa: si resta in acqua")
	assert_false(m.call("entra", m.get_node("Porta_mirwada_bettola_del_porto")), "dalla barca non si entra nelle case")
	assert_true(m.call("scendi_dalla_barca"), "accanto alla costa si scende")
	assert_false(p.call("in_barca"), "a terra")
	assert_eq(_cella(m, p.position), costa, "sulla costa")
	assert_eq(_cella(m, barca.position), ormeggio, "la barca resta dove la si lascia")
	var stato: Dictionary = m.call("stato_barca")
	assert_eq(stato["cella"], [ormeggio.x, ormeggio.y], "il salvataggio sa dov'e' la barca")
	m.call("riprendi", "superficie", barca.position, {"cella": stato["cella"], "a_bordo": true})
	assert_true(p.call("in_barca"), "salvato a bordo: si riprende a bordo")
	m.call("riprendi", "superficie", (Vector2(costa) + Vector2(0.5, 0.5)) * m.tile, {"cella": stato["cella"], "a_bordo": false})
	assert_false(p.call("in_barca"), "salvato a terra: si riprende a terra")
	main.free()


func test_nelle_marche_non_si_sbarca() -> void:
	var m: Node2D = _mondo()
	var l: Dictionary = m.dati["luoghi"]
	for nome in ["porto", "isola_vulcanica", "isola_boss", "approdo_frontiera"]:
		assert_true(m.call("_si_sbarca", Vector2i(int(l[nome][0]), int(l[nome][1]))), "a %s si sbarca" % nome)
	assert_false(m.call("_si_sbarca", Vector2i(int(l["passo_tra_rupi"][0]), int(l["passo_tra_rupi"][1]))),
			"nelle Marche no: solo volo o sottosuolo")
	m.free()


func test_in_barca_si_arriva_alle_isole_e_alla_frontiera() -> void:
	var m: Node2D = _mondo()
	m.call("crea_barca")
	var b: PackedByteArray = m.call("blocchi_grezzi")
	var w: int = m.larghezza
	var c0: Vector2i = _cella(m, m.get_node("Barca").position)
	var visto := PackedByteArray()
	visto.resize(w * m.altezza)
	var coda := PackedInt32Array([c0.y * w + c0.x])
	visto[coda[0]] = 1
	var i := 0
	while i < coda.size():                           # tutta l'acqua che si raggiunge dal porto
		var c: int = coda[i]
		i += 1
		var x: int = c % w
		for n in [c - 1 if x > 0 else -1, c + 1 if x < w - 1 else -1, c - w, c + w]:
			if n >= 0 and n < visto.size() and visto[n] == 0 and b[n] == 255:
				visto[n] = 1
				coda.append(n)
	var sbarchi: Dictionary = {}
	for c in coda:                                   # dove si puo' scendere, per regione
		var q: Vector2i = m.call("_costa_vicina", Vector2i(c % w, c / w))
		if q.x >= 0:
			sbarchi[str(m.call("regione_a", q.x, q.y))] = true
	for r in ["isola_vulcanica", "isola_tropicale", "isola_relitto", "isola_rovine", "scoglio_faro", "isola_boss",
			"isola_pirati", "isola_ghiacciata", "isola_mostro", "atollo", "frontiera_porte", "mirwada"]:
		assert_true(sbarchi.has(r), "in barca si arriva a %s" % r)
	assert_false(sbarchi.has("marche_crepuscolo"), "ma non si sbarca nelle Marche")
	m.free()


# --- US-8B93: volo da una chiave del mondo ---------------------------------------------

func test_si_vola_solo_con_la_piuma_e_si_atterra_sulla_terra() -> void:
	var inv: Node = Engine.get_main_loop().root.get_node("Inventory")
	inv.call("pulisci")
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p: CharacterBody2D = load("res://scenes/player.tscn").instantiate()
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)
	assert_false(m.call("decolla"), "senza la piuma non si vola")
	inv.call("aggiungi", "piuma_dei_venti", 1)
	assert_true(m.call("decolla"), "con la piuma si vola")
	assert_true(p.call("in_volo"), "in volo")
	assert_false(p.get_collision_mask_value(1) or p.get_collision_mask_value(5), "non ferma niente")
	var barca: Node2D = m.get_node("Barca")
	var mare: Vector2i = _cella(m, barca.position)
	p.global_position = (Vector2(mare) + Vector2(0.5, 0.5)) * m.tile
	p.call("_resta_dove_si_puo", p.global_position)
	assert_eq(_cella(m, p.global_position), mare, "si vola sopra l'acqua")
	assert_false(m.call("atterra"), "sull'acqua non si atterra")
	assert_true(p.call("in_volo"), "e si resta in volo")
	var terra: Vector2i = m.call("_costa_vicina", mare)
	p.global_position = (Vector2(terra) + Vector2(0.5, 0.5)) * m.tile
	assert_true(m.call("atterra"), "sulla terra si atterra")
	assert_false(p.call("in_volo"), "a terra")
	assert_true(p.get_collision_mask_value(1) and p.get_collision_mask_value(5), "a piedi tutto ferma di nuovo")
	var l: Array = m.dati["luoghi"]["passo_tra_rupi"]
	assert_true(m.call("_si_arriva", Vector2i(int(l[0]), int(l[1])), "volo"), "nelle Marche si atterra volando")
	m.call("decolla")
	m.call("riprendi", "superficie", p.position, {}, true)
	assert_true(p.call("in_volo"), "salvato in volo: si riprende in volo")
	inv.call("pulisci")
	main.free()


## 2026-11-11 (richiesta dell'utente): volare con la piuma costa spiritualita' (decollo e ogni secondo in aria);
## finita, si plana piano e si atterra da soli sul primo punto buono. I Pathway di mezzi.json volo.innato non pagano.
func test_il_volo_con_la_piuma_costa_e_a_forze_finite_si_atterra() -> void:
	var root: Node = Engine.get_main_loop().root
	var inv: Node = root.get_node("Inventory")
	var gd: Node = root.get_node("GameData")
	inv.call("pulisci")
	var cfg: Dictionary = gd.call("get_mezzo", "volo")
	assert_gt(float(cfg.get("costo_decollo", 0)), 0.0, "il decollo ha un costo nei dati")
	assert_gt(float(cfg.get("costo_al_secondo", 0)), 0.0, "e il volo un costo al secondo")
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p: CharacterBody2D = load("res://scenes/player.tscn").instantiate()
	m.add_child(p)
	root.add_child(main)
	p.position = m.call("partenza")
	inv.call("aggiungi", "piuma_dei_venti", 1)
	var st: Node = p.get_node("StatsComponent")
	st.set("spiritualita", 2.0)
	assert_false(m.call("decolla"), "senza forze per il decollo non ci si alza")
	st.set("spiritualita", 20.0)
	assert_true(m.call("decolla"), "con le forze si decolla")
	assert_almost_eq(float(st.get("spiritualita")), 20.0 - float(cfg["costo_decollo"]), "il decollo costa")
	var prima: float = float(st.get("spiritualita"))
	m.call("_aggiorna_volo", p, 2.0)
	assert_almost_eq(float(st.get("spiritualita")), prima - 2.0 * float(cfg["costo_al_secondo"]), "due secondi in aria costano")
	var piena: float = float(p.call("velocita_massima"))
	var mare: Vector2i = _cella(m, (m.get_node("Barca") as Node2D).position)
	p.position = (Vector2(mare) + Vector2(0.5, 0.5)) * m.tile
	st.set("spiritualita", 0.0)
	m.call("_aggiorna_volo", p, 2.0)
	assert_true(p.call("in_volo"), "sull'acqua a forze finite si resta in aria")
	assert_true(float(p.call("velocita_massima")) < piena, "ma si plana piu' piano")
	p.position = (Vector2(m.call("_costa_vicina", mare) as Vector2i) + Vector2(0.5, 0.5)) * m.tile
	m.call("_aggiorna_volo", p, 0.1)
	assert_false(p.call("in_volo"), "sul primo punto buono si atterra da soli")
	inv.call("pulisci")
	main.free()


func test_la_piuma_sta_nell_osservatorio() -> void:
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var chiave: String = str((gd.call("get_mezzo", "volo") as Dictionary).get("chiave", ""))
	assert_eq(chiave, "piuma_dei_venti", "la chiave del volo e' nei dati")
	var trovata := false
	for o in (gd.call("get_interno", "archivio_torre_osservazione") as Dictionary).get("oggetti", []):
		trovata = trovata or str(o["item_id"]) == chiave
	assert_true(trovata, "si trova nella torre di osservazione dell'Archivio, raggiungibile a piedi")


# --- US-8B95: accesso alla Frontiera ---------------------------------------------------

func test_la_soglia_del_faro_porta_alla_frontiera_solo_con_la_chiave() -> void:
	var inv: Node = Engine.get_main_loop().root.get_node("Inventory")
	inv.call("pulisci")
	var main := Node2D.new()
	var m: Node2D = _mondo()
	main.add_child(m)
	var p: CharacterBody2D = load("res://scenes/player.tscn").instantiate()
	m.add_child(p)
	Engine.get_main_loop().root.add_child(main)
	var soglia: Area2D = m.get_node("Soglia_faro")
	var faro: Array = m.dati["luoghi"]["faro"]
	assert_true(Vector2(_cella(m, soglia.position)).distance_to(Vector2(faro[0], faro[1])) < 12.0, "la soglia e' al faro")
	var chiave: Node2D = m.get_node_or_null("Chiave_faro")
	assert_true(chiave != null, "la chiave del faro e' a terra")
	var cc: Vector2i = _cella(m, chiave.position)
	assert_eq(str(m.call("regione_a", cc.x, cc.y)), "isola_rovine", "sull'isola delle Rovine")
	m.call("_aggiorna_varchi")
	assert_true((soglia.get_node("Chiuso") as CanvasItem).visible, "senza la chiave la soglia e' chiusa")
	assert_false(m.call("entra", soglia), "e non si passa")
	inv.call("aggiungi", "chiave_del_faro", 1)
	m.call("_aggiorna_varchi")
	assert_true((soglia.get_node("Aperto") as CanvasItem).visible, "con la chiave si apre")
	assert_true(m.call("entra", soglia), "e si passa")
	var c: Vector2i = _cella(m, p.position)
	assert_eq(str(m.call("regione_a", c.x, c.y)), "frontiera_porte", "dall'altra parte c'e' la Frontiera")
	assert_false(m.call("bloccata", c.x, c.y), "su una casella libera")
	var l: Array = m.dati["luoghi"]["approdo_frontiera"]
	assert_true(m.call("_si_arriva", Vector2i(int(l[0]), int(l[1])), "volo"), "alla Frontiera si atterra volando")
	assert_true(m.call("_si_sbarca", Vector2i(int(l[0]), int(l[1]))), "e si sbarca in barca")
	inv.call("pulisci")
	main.free()


func test_la_chiave_del_faro_non_ricompare_se_la_si_ha() -> void:
	var inv: Node = Engine.get_main_loop().root.get_node("Inventory")
	inv.call("pulisci")
	inv.call("aggiungi", "chiave_del_faro", 1)
	var m: Node2D = _mondo()
	m.call("crea_varchi")
	assert_true(m.get_node_or_null("Chiave_faro") == null, "gia' presa: non c'e' piu' a terra")
	inv.call("pulisci")
	m.free()


## US-8B96: dal porto si arriva a piedi in punta a ogni molo, pontile e scalo del porto e del cantiere navale. Una
## punta = la casella di terra con l'acqua a sud, in una fila di terra larga al massimo 4 con l'acqua ai due capi
## (anche 3 righe piu' su: e' un braccio nell'acqua, non la riva). Prima i pontili larghi 2 erano tutti dislivello.
func test_dal_porto_si_arriva_in_punta_a_ogni_pontile() -> void:
	var m: Node2D = _mondo()
	var luoghi: Dictionary = m.dati["luoghi"]
	var pp: Array = luoghi["porto"]
	var cn: Array = luoghi["cantiere_navale"]
	var x0: int = mini(int(pp[0]), int(cn[0])) - 80
	var x1: int = maxi(int(pp[0]), int(cn[0])) + 40
	var y0: int = mini(int(pp[1]), int(cn[1])) - 20
	var y1: int = maxi(int(pp[1]), int(cn[1])) + 30
	var punte: Array = []
	for y in range(y0, y1):
		for x in range(x0, x1):
			if m.call("acqua", x, y) or not m.call("acqua", x, y + 1):
				continue
			var a: int = x
			while not m.call("acqua", a - 1, y) and x - a < 5:
				a -= 1
			var c: int = x
			while not m.call("acqua", c + 1, y) and c - x < 5:
				c += 1
			if m.call("acqua", a - 1, y) and m.call("acqua", c + 1, y) and c - a + 1 <= 4 \
					and m.call("acqua", a - 1, y - 3) and m.call("acqua", c + 1, y - 3) and not punte.has(Vector3i(a, c, y)):
				punte.append(Vector3i(a, c, y))
	assert_true(punte.size() >= 8, "i moli, i pontili e gli scali del porto (%d)" % punte.size())
	var visto := {Vector2i(int(pp[0]), int(pp[1])): true}
	var coda: Array = [Vector2i(int(pp[0]), int(pp[1]))]
	var i := 0
	while i < coda.size():
		var q: Vector2i = coda[i]
		i += 1
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = q + d
			if n.x >= x0 - 20 and n.x < x1 + 20 and n.y >= y0 - 20 and n.y < y1 + 20 and not visto.has(n) \
					and not m.call("bloccata", n.x, n.y):
				visto[n] = true
				coda.append(n)
	for p in punte:
		var raggiunta := false
		for x in range(p.x, p.y + 1):
			raggiunta = raggiunta or visto.has(Vector2i(x, p.z))
		assert_true(raggiunta, "la punta (%d..%d, %d) si raggiunge a piedi dal porto" % [p.x, p.y, p.z])
	m.free()


## 2026-11-14: la barca ha il disegno di fianco, di prua e di poppa, e segue lo sguardo di chi rema.
func test_la_barca_si_gira_con_chi_rema() -> void:
	var m: Node2D = _mondo()
	m.call("crea_barca")
	for nome in ["barca", "barca_su", "barca_giu"]:
		assert_true((m.dati["sprite"] as Dictionary).has(nome), "il disegno %s e' nel mondo" % nome)
		for tema in ["luminoso", "cupo"]:
			assert_true(FileAccess.file_exists("res://assets/world/%s/oggetti/%s.png" % [tema, nome]), "%s/%s.png" % [tema, nome])
	var spr: Sprite2D = m.get_node("Barca/Disegno")
	m.call("_gira_barca", Vector2.UP)
	assert_eq(str(spr.get_meta("disegno")), "barca_su", "verso nord: di prua")
	m.call("_gira_barca", Vector2.DOWN)
	assert_eq(str(spr.get_meta("disegno")), "barca_giu", "verso sud: di poppa")
	m.call("_gira_barca", Vector2.RIGHT)
	assert_eq(str(spr.get_meta("disegno")), "barca", "di lato: di fianco")
	assert_true(spr.flip_h, "specchiata verso destra")
	m.call("_gira_barca", Vector2.UP)
	assert_false(spr.flip_h, "di prua non e' specchiata")
	m.free()


## US-8B60b: ogni antagonista ha la sua figura e il suo ritratto; la Soglia prende quelli del Pathway del giocatore.
func test_la_soglia_ha_il_volto_dell_antagonista_del_pathway() -> void:
	var prima: Dictionary = _pr().call("per_salvataggio")
	var gd: Node = Engine.get_main_loop().root.get_node("GameData")
	var ts: Node = Engine.get_main_loop().root.get_node("TimeSystem")
	var visti: Dictionary = {}
	for pid in gd.call("pathway_ids"):
		_pr().call("configura", str(pid), 1)
		var asp: String = str(gd.call("aspetto_npc", "npc_antagonista"))
		assert_eq(asp, str(gd.call("get_antagonista", str(pid)).get("aspetto", "")), "%s: l'aspetto dei dati" % pid)
		assert_false(visti.has(asp), "%s: un aspetto solo suo (%s)" % [pid, asp])
		visti[asp] = true
		assert_false(asp.contains(str(pid)), "il nome dell'aspetto non contiene il nome del Pathway")
		assert_true(FileAccess.file_exists("res://assets/placeholder/personaggio_%s_idle.png" % asp), "%s: fogli" % asp)
		assert_true(gd.call("ritratto", "npc_antagonista") != null, "%s: ritratto" % asp)
	assert_eq(str(gd.call("aspetto_npc", "npc_mirco")), str(gd.call("get_npc", "npc_mirco")["aspetto"]["sprite"]),
		"gli altri NPC tengono il loro aspetto")
	_pr().call("configura", "death", 1)
	ts.call("forza_momento", "notte_fonda")
	var m: Node2D = _mondo()
	m.call("crea_npc")
	var a: Node2D = m.get_node_or_null("Npc_npc_antagonista")
	assert_true(a != null and a.get_node("AnimationMachine").sprite_frames != null, "nel mondo, col suo disegno")
	m.free()
	ts.call("libera_momento")
	_pr().call("da_salvataggio", prima)
