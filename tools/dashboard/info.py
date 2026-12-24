"""Dashboard: le schede informative di ogni elemento (perche' esiste, cosa fa nel gioco, dove si trova).

Tutto si ricava dai dati: chi sta in un luogo (orari degli NPC), quali nemici e oggetti ci sono (layout), quali rituali
lo chiedono, dove si trova un oggetto (a terra, nei forzieri, nei negozi, dai nemici) e a cosa serve (pozioni, ricette,
rituali). Una scheda e' una lista di [titolo, [righe]]; la pagina le mostra nel dettaglio.
"""
import glob
import json
import os

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(ROOT, "data")

# Cosa fa ogni primitiva: una frase precisa coi numeri dei dati e una semplice (solo per la dashboard).
STAT = {"spiritualita_max": "spiritualita' massima", "hp_max": "vita massima", "velocita": "velocita'", "difesa": "difesa",
        "evasione": "schivata", "precisione": "precisione", "percezione": "percezione", "danno": "danno", "forza": "forza"}


def _pc(v, molt):
    if v is None:
        return ""
    return f"{v * 100:+.0f}%" if molt else f"{v:+g}"


def _s(v):
    return "per sempre (finche' resta attiva)" if v in (-1, None) else ("all'istante" if v == 0 else f"per {v:g} secondi")


def spiega(p):
    """-> (frase precisa, frase semplice) per una primitiva coi suoi parametri."""
    t, g = p.get("tipo"), p.get
    st = STAT.get(g("stat"), str(g("stat", "")).replace("_", " "))
    tag = f" ({str(g('tag_danno')).replace('_', ' ')})" if g("tag_danno") else ""
    D = {
        "projectile": (f"Tira un colpo da {g('danno')} di danno{tag} a velocita' {g('velocita')}, fino a {g('gittata')} caselle; "
                       f"attraversa {g('pierce', 1)} nemic{'o' if g('pierce', 1) == 1 else 'i'}.", "Un colpo che vola dritto davanti a te."),
        "melee_arc": (f"Colpo a ventaglio di {g('angolo')} gradi, raggio {g('raggio')} caselle: {g('danno')} di danno{tag}, "
                      f"{g('stagger')} di sbilanciamento.", "Un fendente davanti a te."),
        "aura": (f"Cerchio di {g('raggio')} caselle attorno a te {_s(g('durata'))}: ogni {g('tick_rate')} s applica "
                 f"'{str(g('effetto')).replace('_', ' ')}' a {str(g('bersagli', '')).replace('_', ' ')}.", "Un'area attorno a te che fa effetto a chi ci sta dentro."),
        "buff_stat": (f"{st.capitalize()} {_pc(g('valore'), g('moltiplicativo'))} {_s(g('durata'))}.", f"Ti rende piu' forte in {st} per un tempo."),
        "debuff_stat": (f"{st.capitalize()} del bersaglio {_pc(g('valore'), g('moltiplicativo'))} {_s(g('durata'))}.", f"Indebolisce il nemico in {st}."),
        "curse": (f"Maledizione '{str(g('effetto')).replace('_', ' ')}' {_s(g('durata'))}" + (f"; si toglie con {g('condizione_rimozione')}." if g("condizione_rimozione") else "."), "Una maledizione sul nemico."),
        "dash": (f"Scatto di {g('distanza')} caselle in {g('durata')} s" + ("; invulnerabile" if g("invulnerabile") else "") + ("; passa attraverso i nemici" if g("attraversa_nemici") else "") + ".", "Uno scatto veloce."),
        "decay": (f"{g('danno')} di danno spalmati in {g('durata')} s su un raggio di {g('raggio')} caselle" + (", rovina anche gli oggetti" if g("colpisce_oggetti") else "") + ".", "Fa marcire tutto attorno, piano piano."),
        "dot": (f"{g('danno_tick')} di danno{tag} ogni {g('tick_rate')} s {_s(g('durata'))} (in tutto circa {round(g('danno_tick', 0) * g('durata', 0) / max(g('tick_rate', 1), 0.01))}).", "Danno a poco a poco."),
        "fear": (f"Paura {_s(g('durata'))}" + (f" in un raggio di {g('raggio')} caselle" if g("raggio") else " sul bersaglio") + f"; resiste chi supera {g('soglia_resistenza')}.", "Il nemico scappa spaventato."),
        "heal": (f"Cura {g('quantita')} di vita " + ("subito" if g("istantaneo") else _s(g("durata"))) + f" a {'te' if g('bersaglio') in (None, 'self') else g('bersaglio')}.", "Ti cura."),
        "illusion": (f"Illusione '{str(g('tipo_illusione')).replace('_', ' ')}' di potenza {g('potenza')}, raggio {g('raggio')} caselle, {_s(g('durata'))}.", "Un'immagine falsa che inganna i nemici."),
        "light_purify": (f"Toglie da te fino a {g('potenza')} effetti negativi (veleno, maledizioni, debolezze, status col bordo rosso). Non fa danno.", "Ti pulisce dai mali: non colpisce i nemici."),
        "mind_read": (f"Legge {str(g('rivela', '')).replace('_', ' ')} (profondita' {g('profondita')}) entro {g('raggio')} caselle.", "Capisci cosa pensa il nemico."),
        "plant_growth": (f"Fa crescere {str(g('specie', '')).replace('_', ' ')} in {g('raggio')} caselle a velocita' {g('velocita')}" + (", restano" if g("persistente") else "") + ".", "Fa spuntare piante."),
        "possess": (f"Prende i {str(g('controllo', '')).replace('_', ' ')} del bersaglio {_s(g('durata'))}; il tuo corpo prende {g('vulnerabilita_corpo', 0) * 100:.0f}% di danno in piu'; resiste oltre {g('soglia_resistenza')}.", "Controlli un nemico."),
        "reveal_info": (f"Mostra {str(g('categoria', '')).replace('_', ' ')} entro {g('raggio')} caselle {_s(g('durata'))}.", "Vedi cose nascoste."),
        "resurrect": (f"Riporta in vita {str(g('bersaglio', '')).replace('_', ' ')} con {g('hp_ripristinati')} di vita; costa {g('costo_follia')} di follia; ricarica {g('cooldown')} s.", "Fa risorgere."),
        "shadow_meld": (f"Ti fondi nell'ombra {_s(g('durata'))}, velocita' x{g('velocita')}" + (", solo nell'ombra" if g("richiede_ombra") else "") + ".", "Sparisci nell'ombra."),
        "shield": (f"Scudo che assorbe {g('assorbimento')} di danno {_s(g('durata'))}" + (f", rimanda il {g('riflette') * 100:.0f}%" if g("riflette") else "") + (f"; blocca {', '.join(g('tag_bloccati'))}" if g("tag_bloccati") else "") + ".", "Uno scudo che para i colpi."),
        "soul_detach": (f"L'anima esce dal corpo {_s(g('durata'))} a velocita' x{g('velocita')}; il corpo prende {g('vulnerabilita_corpo', 0) * 100:.0f}% di danno in piu'.", "Lasci il corpo e vai in giro come spirito."),
        "steal": (f"Ruba {str(g('categoria', '')).replace('_', ' ')} con probabilita' {g('probabilita', 0) * 100:.0f}%" + (f", per {g('durata_prestito')} s" if g("durata_prestito") else "") + ".", "Rubi qualcosa al nemico."),
        "summon": (f"Chiama {g('quantita')} {str(g('entita_id', '')).replace('_', ' ')} ({g('comportamento')}) {_s(g('durata'))}.", "Chiami aiuto."),
        "teleport": ("Ti sposti " + ("ovunque" if g("distanza", 0) >= 999 else f"fino a {g('distanza')} caselle") + (" anche senza vederlo" if not g("richiede_visuale") else "") + (", con gli alleati" if g("porta_alleati") else "") + ".", "Sparisci e ricompari altrove."),
        "terrain_modify": (f"{str(g('tipo_modifica', '')).capitalize()} il terreno in {g('raggio')} caselle" + (", per sempre" if g("permanente") else f" {_s(g('durata'))}") + ".", "Cambia il terreno."),
        "time_rewind": (f"Torna indietro di {g('secondi')} s ({', '.join(g('ripristina', []))}); costa {g('costo_follia')} di follia.", "Torni indietro nel tempo."),
        "transform": (f"Diventi {str(g('forma_id', '')).replace('_', ' ')} {_s(g('durata'))}, costa {g('costo_al_secondo')} di spiritualita' al secondo.", "Cambi forma."),
    }
    return D.get(t, (f"{t}: " + ", ".join(f"{k} {v}" for k, v in p.items() if k != "tipo"), t.replace("_", " ")))


def j(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return json.load(f)


def _layouts():
    out = {}
    for f in glob.glob(os.path.join(DATA, "world", "layouts", "*.json")):
        lay = json.load(open(f, encoding="utf-8"))
        out[lay["region_id"]] = lay
    return out


def _in_zona(x, y, r):
    return r[0] <= x < r[0] + r[2] and r[1] <= y < r[1] + r[3]


INTERE = {"hp_max", "spiritualita_max", "velocita"}          # stat in punti; le altre sono frazioni (0.1 = 10%)


def _stat(s, v, molt=False):
    return f"{STAT.get(s, s.replace('_', ' '))} " + (f"{v:+g}" if s in INTERE and not molt else f"{v * 100:+.0f}%")


def _effetto_sigillo(e, abil):
    if e["tipo"] == "stat_modifier":
        return _stat(e["stat"], e["valore"], e.get("moltiplicativo"))
    if e["tipo"] == "tag_grant":
        return f"da' il tag '{e['tag']}' (accende le sinergie che lo chiedono)"
    a = abil.get(e.get("ability_id"), {})
    return f"ti fa usare {a.get('nome', e.get('ability_id'))}: " + " ".join(spiega(p)[0] for p in a.get("_prim", []))


def dettagli_oggetto(it, abil, sigilli, tr):
    """-> [[titolo, righe]]: cosa migliora, cosa peggiora, come si usa, quanto vale. Tutto dai dati dell'oggetto."""
    su, giu, uso, cat = [], [], [], it.get("categoria")
    for st, v in (it.get("stat_modifiers") or {}).items():
        (su if v > 0 else giu).append(_stat(st, v))
    col = it.get("effetto_collaterale")
    if col:
        giu.append({"follia_al_secondo": f"finche' lo indossi la follia sale di {col.get('valore')} al secondo",
                    "spiritualita_drain_al_secondo": f"finche' lo indossi perdi {col.get('valore')} di spiritualita' al secondo",
                    "tag_negativo": f"finche' lo indossi porti il tag '{col.get('tag')}'"}.get(col["tipo"], col["tipo"]))
    if cat == "equip":
        uso.append(f"Libro, pagina Indosso: va nello slot {it.get('slot')}. L'effetto vale finche' lo indossi.")
        n = it.get("slot_sigilli", 0)
        uso.append(f"ci si incastonano {n} sigill{'o' if n == 1 else 'i'}" if n else "non accetta sigilli")
    elif cat == "sigillo":
        sg = sigilli.get(it.get("sigillo_ref"), {})
        if sg.get("effetto"):
            su.append(_effetto_sigillo(sg["effetto"], abil))
        if sg.get("effetto_collaterale"):
            giu.append(_effetto_sigillo(sg["effetto_collaterale"], abil))
        uso.append("Libro, pagina Indosso: si incastona in un pezzo indossato che ha uno slot per i sigilli libero; si puo' togliere e torna nello zaino.")
    elif it.get("effetto"):
        su.append(spiega(it["effetto"])[0])
        uso.append("Libro, zaino: si usa e si consuma (1 per volta).")
    elif it.get("stored_ability_id"):
        a = abil.get(it["stored_ability_id"], {})
        su.append(f"Contiene l'abilita' {a.get('nome', it['stored_ability_id'])}: " + " ".join(spiega(p)[0] for p in a.get("_prim", [])))
        uso.append("Libro, zaino: la lanci una volta sola, anche se non e' del tuo Pathway, senza pagare spiritualita' e senza ricarica; poi la pergamena sparisce.")
    elif it.get("insegna_ricetta"):
        uso.append("Libro, zaino: leggendola impari per sempre la ricetta " + it["insegna_ricetta"].replace("ric_", "").replace("_", " ") + "; poi sparisce.")
    elif it.get("stored_flag"):
        uso.append("Libro, zaino: leggendolo impari per sempre quello che apre certi luoghi (" + it["stored_flag"].replace("_", " ") + "); poi sparisce.")
    elif it.get("nutre_pet"):
        uso.append("Si da' al compagno animale: serve a farlo crescere.")
    elif cat == "valuta":
        uso.append("E' denaro: si spende nei negozi.")
    elif cat == "ingrediente":
        uso.append("Si mette nelle pozioni (libro, Prepara)" + ("; si puo' anche piantare nell'orto della base." if it.get("coltivabile") else "."))
    elif cat == "materiale":
        uso.append("Non si usa da solo: serve per le cose elencate sotto.")
    mult = {l["id"]: l["moltiplicatore_prezzo"] for l in j("data", "schema", "item_rarity.json")["livelli"]}[it.get("rarita") or "comune"]
    prezzo = int(it.get("valore", 0) * mult)
    return [["Cosa migliora", su], ["Cosa peggiora", giu if giu or not su else ["niente"]], ["Come si usa", uso],
            ["Rarita' e prezzo", [str(it.get("rarita") or "comune").replace("_", " "),
                                  f"costa {prezzo} monete, si rivende a {max(1, prezzo // 2)}" if prezzo else "non si compra"]]]


def costruisci(dati, tr):
    """dati: il dizionario della dashboard gia' pieno. Ritorna {chiave: [[titolo, [righe]]]}."""
    INFO = {}
    nome_ogg = {o["id"]: o["nome"] for o in dati["oggetti"]}
    nome_nem = {n["id"]: n["nome"] for n in dati["nemici"]}
    nome_npc = {n["id"]: n["nome"] for n in dati["personaggi"]["npc"]}
    regioni = {r["id"]: r for r in j("data", "world", "regions.json")["regions"]}
    mondo = j("assets", "world", "mondo.json")
    reg_img = np.asarray(Image.open(os.path.join(ROOT, "assets", "world", "regioni.png")))
    ordine = mondo["regioni"]
    layouts = _layouts()
    no = lambda i: nome_ogg.get(i, i.replace("_", " "))

    def add(k, titolo, righe):
        righe = [r for r in righe if r]
        if righe:
            INFO.setdefault(k, []).append([titolo, righe])

    # --- dove si trova ogni oggetto e a cosa serve ----------------------------------------------------------------
    fonti, usi = {}, {}
    f = lambda i, t: fonti.setdefault(i, []).append(t)
    for rid, lay in layouts.items():
        rn = regioni.get(rid, {}).get("name", rid)
        for o in lay.get("oggetti", []):
            zona = next((t for t, r in lay.get("zone", {}).items() if _in_zona(o["x"], o["y"], r)), None)
            f(o["item_id"], f"a terra: {rn}" + (f", zona {zona.replace('_', ' ')}" if zona else ""))
        for seq, items in lay.get("drop", {}).items():
            for i in items:
                f(i, f"lo lasciano i nemici di Sequenza {seq} in {rn}")
    for fi in glob.glob(os.path.join(DATA, "world", "interni", "*.json")):
        it = json.load(open(fi, encoding="utf-8"))
        for o in it.get("oggetti", []):
            f(o.get("item_id"), "a terra nell'interno " + os.path.basename(fi)[:-5].replace("_", " "))
    bott = j("data", "world", "bottino.json")
    for tab, t in bott["tabelle"].items():
        if tab.startswith("_"):
            continue
        pesi = sum(v["peso"] for v in t.get("voci", []))
        for v in t.get("voci", []):
            f(v["item_id"], ("a terra nelle case" if tab == "casa" else f"nei forzieri: {tab}") + f" ({v['peso'] / pesi * 100:.0f}% a ogni estrazione, {t['tiri'][0]}-{t['tiri'][1]} estrazioni)")
    mezzi = j("data", "world", "mezzi.json")
    for m, cosa in (("volo", "fa volare (tasto V)"), ("soglia_faro", "apre la soglia del faro verso la Frontiera")):
        f(mezzi[m]["chiave"], "nel mondo: " + str(mezzi[m].get("chiave_luogo", "osservatorio dell'Archivio")).replace("_", " "))
        usi.setdefault(mezzi[m]["chiave"], []).append(cosa)
    for b in j("data", "forge", "blueprints.json")["blueprints"].values():
        mat = ", ".join(f"{n} {no(i)}" for i, n in b["materiali"].items())
        f(b["output"]["item_id"], f"si forgia nella forgia della base ({mat})")
        for i, n in b["materiali"].items():
            usi.setdefault(i, []).append(f"forgia: {n} per {no(b['output']['item_id'])}")
    for rid, r in j("data", "base", "rooms.json")["rooms"].items():
        for liv, l in enumerate(r["livelli"], 1):
            for i, n in l["costo"].items():
                usi.setdefault(i, []).append(f"base: {n} per {rid.replace('_', ' ')} livello {liv}")
    for st in j("data", "structures", "core.json")["structures"]:
        for i, n in (st.get("costo") or {}).items():
            usi.setdefault(i, []).append(f"base: {n} per {st['id'].replace('_', ' ')}")
    for fi in glob.glob(os.path.join(DATA, "quests", "*.json")):
        q = json.load(open(fi, encoding="utf-8"))
        for r in q.get("ricompense", []):
            if r.get("item_id"):
                f(r["item_id"], "ricompensa di una quest: " + tr(q.get("name_i18n"), q.get("name", q["id"])))
    for n in j("data", "npc", "roster.json")["npcs"]:
        for i in (n.get("vendor") or {}).get("listino", []):
            f(i, "in vendita da " + nome_npc.get(n["id"], n["id"]))
    for r in j("data", "potions", "recipes.json")["recipes"].values() if isinstance(j("data", "potions", "recipes.json")["recipes"], dict) else []:
        out = (r.get("output") or {}).get("item_id")
        for i in r.get("ingredienti", {}):
            usi.setdefault(i, []).append("ricetta: " + no(out))
        if out:
            f(out, "si prepara con una ricetta (" + ", ".join(no(i) for i in r.get("ingredienti", {})) + ")")
    for pw in dati["tecniche"]["pathway"]:
        p = json.load(open(os.path.join(DATA, "pathways", pw["id"] + ".json"), encoding="utf-8"))
        for s in p["sequences"]:
            for i in (s.get("potion") or {}).get("ingredients", []):
                usi.setdefault(i, []).append(f"pozione di {pw['nome']} (per lasciare la Sequenza {s['sequence']})")
            rit = s.get("advancement_ritual") or {}
            for i in rit.get("sacrifices", []) + rit.get("sigils", []):
                usi.setdefault(i, []).append(f"rituale di {pw['nome']}, Sequenza {s['sequence']}")
    grezzi = {i["id"]: i for fi in glob.glob(os.path.join(DATA, "items", "*.json"))
              for i in json.load(open(fi, encoding="utf-8")).get("items", [])}
    abil = {a["id"]: a for pw in dati["tecniche"]["pathway"] for s in pw["sequenze"] for a in s["abilita"]}
    sigilli = j("data", "sigils", "core.json")["sigils"]
    icone = {}
    for o in dati["oggetti"]:
        icone.setdefault(o["icona"], []).append(o["nome"])
    for o in dati["oggetti"]:
        k = "oggetto:" + o["id"]
        add(k, "Cos'e'", [o["descrizione"]])
        for titolo, righe in dettagli_oggetto(grezzi.get(o["id"], {}), abil, sigilli, tr):
            add(k, titolo, righe)
        add(k, "Dove si trova", sorted(set(fonti.get(o["id"], []))) or ["in nessun posto dei dati: non si trova ancora nel gioco"])
        add(k, "A cosa serve", sorted(set(usi.get(o["id"], []))))
        altri = [x for x in icone.get(o["icona"], []) if x != o["nome"]]
        add(k, "Icona", [f"{o['icona']}" + (f" — uguale a: {', '.join(altri[:8])}" + (" e altri" if len(altri) > 8 else "") if altri else " — solo sua")])

    # --- luoghi e villaggi ------------------------------------------------------------------------------------------
    for tipo, el in (("luogo", dati["mondo"]["luoghi"]), ("villaggio", dati["mondo"]["villaggi"])):
        for l in el:
            k = f"{tipo}:{l['id']}"
            ri = int(reg_img[min(l["y"], reg_img.shape[0] - 1), min(l["x"], reg_img.shape[1] - 1)])
            rid = ordine[ri] if ri < len(ordine) else ""
            reg = regioni.get(rid, {})
            tag = (reg.get("luoghi_mondo") or {}).get(l["id"], l["id"])
            rn = reg.get("name", rid.replace("_", " "))
            add(k, "Dove", [f"Regione: {rn}" + (f" (zona {tag.replace('_', ' ')})" if tag in reg.get("location_tags", []) else ""),
                            f"Casella {l['x']}, {l['y']}", "Come ci si arriva: " + ", ".join(reg.get("accesso", ["a piedi"])) if reg.get("accesso") else None])
            chi = []
            for n in j("data", "npc", "roster.json")["npcs"]:
                if n.get("region_id") == rid:
                    m = [s["momento"].replace("_", " ") for s in n.get("schedule", []) if s.get("location_tag") == tag]
                    if m:
                        chi.append(f"{nome_npc.get(n['id'], n['id'])} ({', '.join(m)})" + (" — negozio" if n.get("vendor") else ""))
            add(k, "Chi ci trovi", chi)
            lay = layouts.get(rid, {})
            z = (lay.get("zone") or {}).get(tag)
            if z:
                nem = {}
                for n in lay.get("nemici", []):
                    if _in_zona(n["x"], n["y"], z):
                        nn = nome_nem.get(n.get("tipo"), n.get("tipo")) + (" (boss)" if n.get("boss") else "")
                        nem[nn] = nem.get(nn, 0) + 1
                add(k, "Nemici", [f"{n} ×{c}" for n, c in nem.items()])
                add(k, "Oggetti a terra", sorted({no(o["item_id"]) for o in lay.get("oggetti", []) if _in_zona(o["x"], o["y"], z)}))
            rit = []
            for pw in dati["tecniche"]["pathway"]:
                p = json.load(open(os.path.join(DATA, "pathways", pw["id"] + ".json"), encoding="utf-8"))
                for s in p["sequences"]:
                    if tag in ((s.get("advancement_ritual") or {}).get("location_tags") or []):
                        rit.append(f"{pw['nome']}, per lasciare la Sequenza {s['sequence']}")
            add(k, "Rituali che si fanno qui", rit)
            if tipo == "villaggio":
                add(k, "Edifici", [f"{n} {t.replace('_', ' ')}" for t, n in l.get("edifici", {}).items()])
                add(k, "Porte verso gli interni", [p.replace("_", " ") for p in l.get("porte", [])])

    # --- interni ------------------------------------------------------------------------------------------------------
    for i in dati["mondo"]["interni"]:
        it = j("data", "world", "interni", i["id"] + ".json")
        k = "interno:" + i["id"]
        add(k, "Cos'e'", [f"Stile {it.get('stile', '')}".strip()])
        add(k, "Nemici", [nome_nem.get(n.get("tipo"), n.get("tipo")) for n in it.get("nemici", [])])
        add(k, "Oggetti a terra", [no(o.get("item_id")) for o in it.get("oggetti", [])])
        add(k, "Forzieri", [f"{x.get('id')}: tabella {x.get('tabella')}" for x in it.get("forzieri", [])])
        add(k, "Arredi", sorted({a.get("tipo", a.get("id", "")) if isinstance(a, dict) else str(a) for a in it.get("arredi", [])}))

    # --- nemici, boss -------------------------------------------------------------------------------------------------
    drop_di = {}
    for rid, lay in layouts.items():
        for n in lay.get("nemici", []):
            for seq, items in lay.get("drop", {}).items():
                if str(n.get("sequenza")) == seq:
                    drop_di.setdefault(n.get("tipo"), set()).update(items)
    spiega_comp = {"mischia": "si avvicina e colpisce da vicino", "distanza": "resta lontano e tira", "carica": "prende la rincorsa e carica in linea retta",
                   "volo": "vola sopra i dislivelli (non sopra l'acqua)"}
    gregari = {}
    for b in dati["boss"]:
        for i, fase in enumerate(b["fasi"] or [], 1):
            if fase.get("gregari"):
                gregari.setdefault(fase["gregari"]["tipo"], []).append(f"arriva con {b['nome']}, fase {i} (x{fase['gregari']['quanti']})")
    tell = j("data", "audio.json").get("telegraph", {})
    come = {"schivabile": "si schiva o si para", "parabile": "si para o si schiva", "solo_schivata": "NON si para: si schiva"}
    for n in dati["nemici"]:
        k = "nemico:" + n["id"]
        q, te = n["numeri"], tell.get(n["numeri"].get("telegraph"), {})
        add(k, "Numeri", [f"danno a colpo {q['danno_attacco']}", f"ti vede da {q['raggio_aggro']} unita' (32 = una casella), colpisce da {q['raggio_attacco']}",
                          f"postura {q['postura_massimo']}: finita quella barcolla", f"dopo un colpo resta scoperto {q['recupero_s']} s",
                          f"segnale prima dell'attacco {te['anticipo_ms']} ms, {come.get(te.get('categoria'), te.get('categoria', ''))}" if te.get("anticipo_ms") else None])
        add(k, "Come combatte", [spiega_comp.get(n["comportamento"], n["comportamento"]),
                                 "tell lungo e leggibile" if n["rarita"] == "comune" else "tell corto: piu' teso da affrontare"])
        add(k, "Dove", [f"{r.replace('_', ' ')} ×{c}" for r, c in n["dove"].items()] + gregari.get(n["id"], []) or ["non ancora posato nel mondo"])
        add(k, "Cosa lascia", sorted(no(i) for i in drop_di.get(n["id"], [])))
    for b in dati["boss"]:
        k = "boss:" + b["id"]
        add(k, "Dove", [f"{b['posato'].get('regione', '').replace('_', ' ')}, Sequenza {b['posato'].get('sequenza')}" if b["posato"] else "non posato"])
        add(k, "Come funziona", [f"Vita ×{b['vita_x']}. Arena di {b['arena']['raggio']} unita' che si chiude quando ti affronta.",
                                 "Battuto non torna."])

    # --- personaggi ---------------------------------------------------------------------------------------------------
    for n in dati["personaggi"]["npc"]:
        k = "npc:" + n["id"]
        add(k, "Chi e'", [n["ruolo"]])
        add(k, "Dove e quando", [f"{o['momento'].replace('_', ' ')}: {(o.get('location_tag') or 'non c'+chr(39)+'e').replace('_', ' ')}" for o in n["orari"]])
        add(k, "Quest", n["quest"])
        ven = next((x for x in j("data", "npc", "roster.json")["npcs"] if x["id"] == n["id"]), {}).get("vendor")
        if ven:
            add(k, "Vende", [no(i) for i in ven.get("listino", [])][:40])

    # --- abilita' -------------------------------------------------------------------------------------------------------
    for pw in dati["tecniche"]["pathway"]:
        for s in pw["sequenze"]:
            for a in s["abilita"]:
                k = "abilita:" + a["id"]
                add(k, "Di chi e'", [f"{pw['nome']}, Sequenza {s['n']} ({s['nome']})"])
                prim = a.get("_prim", [])
                add(k, "Cosa fa, in breve", [spiega(p)[1] for p in prim])
                add(k, "Cosa fa, nel dettaglio", [spiega(p)[0] for p in prim])
                add(k, "Note di design", [a["note"]])
                add(k, "Costo", [f"{a['costo']} spiritualita'" if a["costo"] is not None else None, f"ricarica {a['cd']} secondi" if a["cd"] else None])
    for e in dati["tecniche"]["effetti"]:
        if e.get("unico"):
            add("effetto:" + e["sprite"], "Cos'e'", [f"Disegno unico (nuovo stile, in prova) dell'abilita' {e['abilita']}: "
                                                      "non e' la forma della primitiva ricolorata."])
            continue
        add("effetto:" + e["sprite"], "Cos'e'", [f"L'effetto che si vede quando parte la primitiva {e['primitiva'].replace('_', ' ')}: {spiega({'tipo': e['primitiva']})[1]}",
                                                  "Colori: quelli del Pathway di chi la lancia."])
    for sid, s in dati["stati"].items():
        add("stato:" + sid, "Cos'e'", [s["descrizione"]])
    schede_prova(dati, INFO, add, abil)
    return INFO


# Le cose da testare (chiavi prova:<id>) mostrano la stessa scheda della cosa vera, piu' i dettagli dell'animazione:
# richiesta dell'utente del 2026-11-23, "scrivi tutti i dettagli: oggetto, personaggio, animazione, animale".
NPC_DI = {"rivale": "npc_aldo", "investigatore": "npc_doran", "guaritrice": "npc_vesna", "mercante": "npc_sidon",
          "amico": "npc_mirco", "archivista": "npc_ottavia", "contrabbandiere": "npc_bruno", "bambina": "npc_lena", "erborista": "npc_rosalba",
          "fabbro": "npc_bram", "fabbro_b": "npc_fenwick", "mercante_b": "npc_greta", "scavatore": "npc_dario", "alchimista": "npc_orsolya",
          "popolano_a": "npc_generic_01", "popolano_b": "npc_generic_02", "popolano_c": "npc_generic_03", "soglia": "npc_antagonista"}
LUOGO_DI = {"cattedrale": "cattedrale", "faro": "faro", "dogana": "dogana", "museo": "museo", "cantiere_navale": "cantiere_navale",
            "casa_antica": "centro_antico", "casa_antica_pergola": "centro_antico", "casa_antica_loggia": "centro_antico",
            "bottega": "piazza_mercato", "bottega_pesce": "piazza_mercato", "bottega_speziale": "piazza_mercato",
            "bottega_armaiolo": "piazza_mercato", "bottega_sarta": "piazza_mercato", "taverna": "porto",
            "casa_pescatore": "porto", "casa_operaia": "quartiere_operaio"}
DANNO = {"projectile", "melee_arc", "dot", "decay"}
QUANDO = {"idle": "quando sta fermo", "walk": "quando cammina", "dash": "quando schiva (Spazio)", "attack_light": "attacco leggero (J)",
          "attack_heavy": "attacco pesante (K, tenendo premuto si carica)", "parry": "quando para (L)", "hurt": "quando viene colpito",
          "death": "quando muore: l'ultimo fotogramma resta a terra", "cast": "quando lancia un'abilita'", "meditate": "quando medita",
          "interact": "quando tocca porte, leve o persone", "pickup": "quando raccoglie da terra", "drink": "quando beve", "ritual": "durante un rituale",
          "fly": "in volo", "sail": "in barca", "anticipo": "il segnale: subito prima di attaccare", "attack": "il colpo, dopo il segnale",
          "stagger": "quando la sua postura si rompe o viene parato", "fuga": "quando scappa",
          "siede": "nelle prime fasi: sta seduto e non si muove", "siede_anticipo": "da seduto: il segnale se gli vai vicino", "siede_colpo": "da seduto: il colpo da vicino",
          "siede_stagger": "da seduto: quando gli si rompe la postura"}


def schede_prova(dati, INFO, add, abil):
    anim, g2 = j("data", "animations.json"), dati["giro2"]
    copia = lambda da, a: INFO.setdefault(a, []).extend(INFO.get(da, []))
    comb = dati["combattimento"]

    def animazioni(chiave, cat, extra=None):
        for nome, a in anim[cat].items():
            if not isinstance(a, dict) or "frames" not in a:
                continue
            ms = a.get("durate_ms") or [int(1000 / float(a.get("fps", 8)))] * int(a["frames"])
            fasi = [f"fotogrammi {f}: {', '.join(str(x + 1) for x in a[f])}" for f in ("anticipo", "attivi", "recupero") if isinstance(a.get(f), list)]
            add(f"prova:{chiave}_{nome}", "Quando si vede", [QUANDO.get(nome)])
            add(f"prova:{chiave}_{nome}", "Tempi", [f"{a['frames']} fotogrammi, {sum(ms) / 1000:.2f} secondi in tutto",
                "si ripete" if a.get("loop", True) else "si fa una volta sola", "4 direzioni" if a.get("direzionale") else "una vista sola"] + fasi)
            add(f"prova:{chiave}_{nome}", "Numeri", (extra or {}).get(nome, []))

    leg, pes, sch = comb["attacco_leggero"], comb["attacco_pesante"], anim["personaggio"]["dash"]
    animazioni("enel", "personaggio", {
        "attack_light": [f"danno {leg['danno']}, sbilanciamento {leg['stagger']}, ventaglio di {leg['angolo']} gradi, raggio {leg['raggio']} unita' (32 = una casella)"],
        "attack_heavy": [f"danno {pes['danno']}, sbilanciamento {pes['stagger']}, ventaglio di {pes['angolo']} gradi, raggio {pes['raggio']} unita'",
                         f"caricato {pes['carica_max_s']} s: danno x{pes['danno_x']}, area x{pes['area_x']}"],
        "dash": [f"invulnerabile dal fotogramma {sch['iframe_da'] + 1} al {sch['iframe_a'] + 1}"]})
    for asp in g2["personaggi"] + [{"id": "mercante"}]:
        copia("npc:" + NPC_DI[asp["id"]], "prova:" + asp["id"])
        animazioni(asp["id"], "personaggio")
    for c in g2["compagni"] + g2["vestiti"]:             # US-8C31 e US-8C08: compagni, forme, equipaggiamento
        k, cat = "prova:" + c["id"], c["cat"]
        if c["id"].startswith("veste_"):
            add(k, "Quando si vede", ["Appena lo equipaggi dal libro (zaino, Indosso), in tutte le sedici mosse. Una forma (gigante, arma di luce) lo copre finche' dura."])
            animazioni(c["id"], cat)
            continue
        if cat == "pet":
            p = next(x for x in j("data", "pets", "core.json")["pets"] if x["id"] == c["id"])
            add(k, "Dove si trova", [f"{p['selvatico']['luogo'].replace('_', ' ')}: si doma con la pastura spirituale ({p['domabilita']:.0%} di riuscita)"])
            add(k, "Cosa fa", [f"vita {p['hp_max']}, sale di Sequenza con l'affetto (soglia {p['avanzamento']['soglia_bond']})", *[f"dal legame {q['bond']}: {q['id'].replace('_', ' ')}" for q in p["comportamenti"]]])
        else:
            add(k, "Quando si vede", ["Finche' dura la forma, al posto di Enel, in tutte le sue mosse."])
        animazioni(c["id"], cat)
    for asp in g2["abitanti"] + g2["soglie"]:            # US-8C28: chi ha solo fermo e cammina
        k = "prova:" + asp["id"]
        copia("npc:" + NPC_DI.get(asp["id"], "npc_antagonista"), k)
        if asp["id"].startswith("soglia_"):
            a = next(x for x in j("data", "lore", "antagonisti.json")["antagonisti"] if x["aspetto"] == asp["id"])
            add(k, "Cosa si dice di lui", [i["text"] for i in a["indizi"]])
            add(k, "Quando si incontra", ["E' chi teneva la Sedia prima di te: compare nell'Atto III, uno solo per partita, quello del tuo Pathway."])
        for nome in ("idle", "walk"):
            a = anim["personaggio"][nome]
            add(f"{k}_{nome}", "Quando si vede", [QUANDO.get(nome)])
            add(f"{k}_{nome}", "Tempi", [f"{a['frames']} fotogrammi, {sum(a['durate_ms']) / 1000:.2f} secondi in tutto", "si ripete", "4 direzioni"])
    fauna = j("data", "world", "fauna.json")["specie"]
    fugge = {"vola": "vola via", "corre": "scappa correndo", "resta": "non scappa"}
    for asp in g2["animali"] + [{"id": "cervo"}]:
        sp, k = fauna.get(asp["id"]), "prova:" + asp["id"]
        add(k, "A cosa serve", ["Animale d'atmosfera: rende vivo il mondo, non combatte e non lascia niente."])
        add(k, "Dove e quando", ["regioni: " + ", ".join(r.replace("_", " ") for r in sp["regioni"]), "momenti: " + ", ".join(m.replace("_", " ") for m in sp["momenti"]),
                                 f"a gruppi di {sp['gruppo'][0]}-{sp['gruppo'][1]}, {sp['probabilita'] * 100:.0f}% di trovarne in ogni pezzo di mappa di 16x16 caselle"] if sp else
            ["Non ancora nel mondo: ce lo metto quando approvi il disegno."])
        if sp:
            add(k, "Come si comporta", [f"{fugge.get(sp['fugge'], sp['fugge'])} se ti avvicini a {sp['raggio_fuga']} caselle, a {sp['velocita']} unita' al secondo"])
        animazioni(asp["id"], "fauna")
    tipi = {n["id"]: n["numeri"] for n in dati["nemici"]}
    for asp in g2["nemici"] + [{"id": "lupo_della_luna", "k": "lupo"}]:
        k, q = asp.get("k", asp["id"]), tipi.get(asp["id"], {})
        copia("nemico:" + asp["id"], "prova:" + k)
        animazioni(k, "nemico_base", {"attack": [f"danno {q.get('danno_attacco')} a colpo, poi resta scoperto {q.get('recupero_s')} s"]} if q else None)
    for b in dati["boss"]:
        for i, fa in enumerate(b["fasi"] or [], 1):
            c = [f"{k.replace('_', ' ')}: {v}" for k, v in (fa.get("cfg") or {}).items()]
            gr = fa.get("gregari")
            add("boss:" + b["id"], f"Fase {i}", [f"da {fa['da'] * 100:.0f}% di vita", *c, f"arrivano {gr['quanti']} {gr['tipo'].replace('_', ' ')}" if gr else None])
    for asp in g2["boss"]:
        copia("boss:" + asp["id"], "prova:" + asp["id"])
        animazioni(asp["id"], "boss_" + asp["id"])
        b = next(x for x in dati["boss"] if x["id"] == asp["id"])
        q = b.get("quando") or {}
        add("prova:" + asp["id"], "Dove e quando", [f"si trova a: {b['posato'].get('regione', '?').replace('_', ' ')}", "sempre" if not q else "solo: " + ", ".join(m.replace("_", " ") for m in q.get("momenti", [])) +
            (" con la luna " + " o in ".join(q["lune"]) if q.get("lune") else "")])
        for m in b["mosse"]:
            k = f"prova:{asp['id']}_{m['anim']}"
            fasi = b["fasi"]
            da, a = m.get("dalla_fase", 0), m.get("fino_fase")
            INFO.pop(k, None)
            quando = "apre la fase: la fa una volta, appena ci entra" if m.get("peso") == 0 else f"dal {fasi[da]['da'] * 100:.0f}% di vita" + (f" fino al {fasi[a + 1]['da'] * 100:.0f}%" if a is not None and a + 1 < len(fasi) else " fino alla fine")
            add(k, "Come funziona", [m["descrizione"]])
            an = anim["boss_" + asp["id"]][m["anim"]]
            fr = next(e["frame"] for e in an["eventi"] if e["evento"] == "colpo")
            add(k, "Quando la usa", [quando, f"a distanza {m['distanza'][0]}-{m['distanza'][1]} unita' (32 = una casella)" if m.get("distanza") and m["distanza"][1] < 400 else "a qualunque distanza",
                                     f"non la rifa' prima di {m['ricarica_s']} s, e mai due volte di fila" if m.get("ricarica_s") else None])
            add(k, "Numeri", [f"danno {m['danno']}, sbilanciamento {m.get('stagger', 0)}" if m.get("danno") else None, f"il segnale dura {sum(an['durate_ms'][:fr]) / 1000:.2f} s prima del colpo",
                              f"dopo resta scoperto {m.get('recupero_s', 0.9)} s", f"si cura del {m['cura'] * 100:.0f}% della vita, se non lo fermi" if m.get("cura") else None,
                              f"se ti prende ti lascia: {dati['stati'][m['status']['id']]['nome'].lower()} per {m['status']['durata_s']} s" if m.get("status") else None,
                              "non si para" if m.get("tell") == "wind_up_unblockable" else None])
    for o in g2["oggetti"]:
        copia("oggetto:" + o["id"], "prova:oggetto_" + o["id"])
    for e in dati["tecniche"]["effetti"]:
        a = abil.get(e.get("abilita"))
        if not (e.get("unico") and a):
            continue
        k, prim = "prova:" + e["sprite"][4:], a.get("_prim", [])
        colpi = [spiega(p)[0] for p in prim if p.get("tipo") in DANNO]
        add(k, "Fa danno ai nemici?", colpi or ["No: " + " ".join(spiega(p)[1] for p in prim)])
        copia("abilita:" + a["id"], k)
        add(k, "Come si usa", ["Libro, diagramma dei Pathway, «Abilita' nei tasti»: scegli uno dei quattro tasti (1-4), poi la lanci con quello."])
    em = j("data", "world", "edifici_mondo.json")
    dove_mon = {m["disegno"]: m["luogo"] for m in em["monumenti"]}
    case_npc = {c["npc"]: c["luogo"] for c in em["case"]}
    porta_di = {e.get("npc"): e["interno_id"] for f in (*glob.glob(os.path.join(DATA, "world", "layouts", "*.json")), os.path.join(DATA, "world", "campagna.json"))
                for e in json.load(open(f, encoding="utf-8")).get("edifici", []) if e.get("npc")}
    for e in dati["edifici_prova"]:
        ed = e["id"].replace("edificio_", "")
        lu = dove_mon.get(ed) or case_npc.get(ed) or LUOGO_DI.get(ed)
        nel = ed in dove_mon or ed in case_npc
        add("prova:" + e["id"], "Dov'e'", [lu.replace("_", " ") if lu else "da decidere", "E' gia' nel gioco." if nel else "Non e' nel gioco: al suo posto ci sono le case nuove della citta'.",
                                           f"si entra: {porta_di[ed].replace('_', ' ')}" if ed in porta_di else None,
                                           f"larga {max(1, round((e['w'] - 40) / 64))} caselle, alta {e['h'] / 64:.1f} a schermo"])
        if ed in case_npc:
            copia("npc:" + ed, "prova:" + e["id"])
        if lu and ed not in case_npc:
            copia("luogo:" + lu, "prova:" + e["id"])
