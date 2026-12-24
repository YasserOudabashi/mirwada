#!/usr/bin/env python3
"""Dashboard del progetto: raccoglie dai dati e dalle immagini del gioco tutto quello che la pagina mostra.

    python tools/dashboard/build.py            # -> build/dashboard/ (dati.json, img/, foto/ gia' fatte)
    python tools/dashboard/build.py --foto     # rifa anche le foto dal gioco (Godot + Xvfb, ~2 minuti)

La pagina e' tools/dashboard/pagina.html (copiata come index.html). Si pubblica come pagina privata su claude.ai
(vedi CLAUDE.md, "Dashboard"). Niente qui cambia il gioco: legge soltanto.

Le immagini diventano pochi file (la pagina ne tiene al massimo ~500): ogni figura animata e' un foglio unico con
tutte le sue animazioni una sotto l'altra, le icone stanno in atlanti a griglia, la mappa e' una miniatura 2 px per
casella con i colori veri delle tessere.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(ROOT, "data")
PH = os.path.join(ROOT, "assets", "placeholder")
OUT = os.path.join(ROOT, "build", "dashboard")
IMG = os.path.join(OUT, "img")


def j(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return json.load(f)


IT = j("data", "i18n", "it.json")


def tr(k, alt=""):
    return IT.get(k, alt or k) if k else alt


def senza_commenti(d):
    return {k: v for k, v in d.items() if not str(k).startswith("_")}


# --- figure animate ---------------------------------------------------------------------------------------------
ANIM = j("data", "animations.json")
FIGURE = {}


# --- versioni delle cose da testare ------------------------------------------------------------------------------
# Ogni cosa della pagina "Da testare" ha un'impronta del suo disegno (sha dei file). Quando cambia, il registro
# (tools/dashboard/versioni.json, nel repo) segna da quando: un giudizio dato prima torna "da testare" e la sua nota
# va fra quelle sistemate. Cosi' una nota mandata, appena la cosa e' rifatta, lascia il posto a una nuova prova.
REGISTRO = os.path.join(ROOT, "tools", "dashboard", "versioni.json")
GIUDICATO = "e501670"         # il commit che l'utente ha giudicato per primo (la pagina Da testare del 2026-11-18)


# Cose sistemate senza cambiare il disegno (la scheda, l'anteprima, una risposta): la data entra nell'impronta, cosi'
# la nota mandata torna "da testare" come quando si rifa il disegno.
SCHEDA_RIFATTA = {"prova:" + k: "2026-12-23" for k in (
    "oggetto_pergamena_alba", "carica_spalla", "pugnalata_furtiva", "granchio_corazzato", "granchio_corazzato_idle",
    "edificio_bottega", "edificio_casa_antica", "lupo_stagger")}


SCRITTURE = ThreadPoolExecutor(4)         # comprimere le PNG e' quasi tutto il tempo: si fa in parallelo, main aspetta la fine
IN_CORSO = []


def _salva(im, path):
    IN_CORSO.append(SCRITTURE.submit(im.save, path, optimize=True))


def _sha(*blobs):
    import hashlib
    h = hashlib.sha256()
    for b in blobs:
        h.update(b)
    return h.hexdigest()[:12]


def _file_prova():
    """chiave -> lista di percorsi (dalla radice del repo) che fanno quella cosa."""
    out = {}
    pers = [n for n, a in senza_commenti(ANIM["personaggio"]).items() if isinstance(a, dict) and "frames" in a]
    lupo = [n for n, a in senza_commenti(ANIM["nemico_base"]).items() if isinstance(a, dict) and "frames" in a]
    for n in pers:
        out[f"prova:enel_{n}"] = [f"assets/placeholder/personaggio_{n}.png"]
    out["prova:enel"] = [f"assets/placeholder/personaggio_{n}.png" for n in pers]
    for n in lupo:
        out[f"prova:lupo_{n}"] = [f"assets/placeholder/nemico_base_lupo_della_luna_{n}.png"]
    out["prova:lupo"] = [f"assets/placeholder/nemico_base_lupo_della_luna_{n}.png" for n in lupo]
    for f in glob.glob(os.path.join(ROOT, "assets", "placeholder", "personaggio_veste_mani_cappotto_dash_*.png")):         # US-8C18
        vid = os.path.basename(f)[len("personaggio_veste_mani_cappotto_dash_"):-4]
        prima = f"arte/prova/personaggio_dash_{vid}.png"                      # le approvate restano approvate: stesso disegno
        out[f"prova:schivata_{vid}"] = [prima if os.path.isfile(os.path.join(ROOT, prima)) else os.path.relpath(f, ROOT)]
    for k, sp in (("fendente_pesante", "vfx_fendente_pesante"), ("incantesimo", "vfx_incantesimo"),
                  ("incantesimo_scoppio", "vfx_incantesimo_scoppio")):
        out[f"prova:{k}"] = [f"assets/vfx/{sp}.png"]
    out["prova:carica"] = ["assets/placeholder/personaggio_attack_heavy.png", "scripts/player.gd"]
    out["prova:stretta_ferrea"] = ["assets/vfx/vfx_stretta_ferrea.png"]
    for k, (_, _, fonti) in fogli_citta().items():                                       # US-8C12/13/14: i fogli della citta'
        out["prova:" + k] = fonti
    for k, ids in _icone_di().items():                                                    # US-8C32: le icone per famiglia
        out["prova:icone_" + k] = [f"assets/icone/oggetti/propri/{i}.png" for i in ids]
    for k in NOTTE:
        out["prova:notte_" + k] = ["data/world/luce.json", "scripts/world/luci_notte.gd"]
    for f in glob.glob(os.path.join(ROOT, "arte", "prova", "edificio_*.png")):          # edifici a griglia
        out["prova:" + os.path.basename(f)[:-4]] = [os.path.relpath(f, ROOT)]
    giro = [(asp, "personaggio", tuple(pers), "assets/placeholder") for asp in GIRO2["personaggi"]]
    giro += [(sp, "fauna", ("idle", "fuga"), "assets/placeholder") for sp in GIRO2["animali"]]
    giro += [(asp, "nemico_base", tuple(lupo), "assets/placeholder") for asp in GIRO2["nemici"]]
    giro += [(asp, cat, tuple(_anims(cat)), "assets/placeholder") for asp, (cat, _) in GIRO2["compagni"].items()]
    giro += [(asp, "personaggio", tuple(pers), "assets/placeholder") for asp in GIRO2["vestiti"]]
    for asp, cat, anims, cart in giro:
        fs = [f"{cart}/{cat}_{asp}_{n}.png" for n in anims]
        out[f"prova:{asp}"] = fs
        for n, f in zip(anims, fs):
            out[f"prova:{asp}_{n}"] = [f]
    for asp in (*GIRO2["abitanti"], *GIRO2["soglie"]):
        fs = [f"assets/placeholder/personaggio_{asp}_{n}.png" for n in ("idle", "walk")]
        out[f"prova:{asp}"] = [*fs, f"assets/ritratti/{asp}.png"]
        for n, f in zip(("idle", "walk"), fs):
            out[f"prova:{asp}_{n}"] = [f]
    out["prova:ritratti"] = sorted(os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(ROOT, "assets", "ritratti", "*.png")))
    for b in BOSS:                                       # US-1508: la figura del boss e, per ogni mossa, anche i suoi effetti
        fs = [f"assets/placeholder/boss_{b}_{n}.png" for n in _anims("boss_" + b)]
        out[f"prova:{b}"] = fs
        for n, f in zip(_anims("boss_" + b), fs):
            out[f"prova:{b}_{n}"] = [f] + [f"assets/vfx/{e}.png" for m in _mosse_di(b) if m["anim"] == n for e in _effetti_di(m)]
    for nome in GIRO2["abilita"]:
        out[f"prova:{nome}"] = [f"assets/vfx/vfx_{nome}.png"]
    for f in glob.glob(os.path.join(ROOT, "arte", "prova", "oggetto_*.png")):
        out["prova:" + os.path.basename(f)[:-4]] = [os.path.relpath(f, ROOT)]
    for asp, cat, anims in (("mercante", "personaggio", ("idle", "walk")), ("cervo", "fauna", ("idle", "fuga"))):
        fs = [f"assets/placeholder/{cat}_{asp}_{n}.png" for n in anims]
        out[f"prova:{asp}"] = fs
        for n, f in zip(anims, fs):
            out[f"prova:{asp}_{n}"] = [f]
    return out


# Il giro di disegni da testare del 2026-11-22 (regola dell'utente: 1 personaggio completo, 5 edifici, 5 animali,
# 5 nemici, 1 boss, 10 abilita', 10 oggetti). Gli edifici si prendono tutti da arte/prova/edificio_*.png.
GIRO2 = {
    "personaggi": ("rivale", "investigatore", "guaritrice"),
    "animali": ("lepre", "volpe", "cinghiale", "capra", "orso", "cavallo", "mucca", "pecora", "maiale", "cane", "gatto",
                "tasso", "riccio", "scoiattolo", "lontra"),
    "nemici": ("scheletro_catacombe", "pirata_naufrago", "soldato_caduto", "ratto_delle_fogne", "granchio_corazzato",
               "tagliaborse", "scaricatore_ubriaco", "guardia_corrotta", "devoto_fuori_controllo",
               "contrabbandiere_balestra", "alfiere_spettrale", "custode_della_cripta", "lettore_proibito",
               "cervo_corna_rosse", "corvo_della_battaglia", "ombra_strisciante", "colosso_arrugginito", "capitano_senza_riposo",
               "germoglio_spinoso", "guardiana_delle_radici", "sciame_di_spore", "madre_dei_lupi",
               "scrivano_di_carta", "automa_custode", "glifo_vivente", "bibliotecario_muto", "custode_del_sapere",
               "maschera_senza_volto", "viandante_delle_porte", "marionetta_del_teatro", "ladro_di_tempo", "il_doppio",
               "melma", "pipistrello_cieco", "gabbiano_ladro", "voce_dell_acqua", "barca_fantasma", "brigante", "coccodrillo_rapper"),
    # US-8C28/29: aspetto -> modulo del disegno (solo fermo e cammina, piu' il ritratto)
    "abitanti": {"amico": "mirco", "archivista": "ottavia", "contrabbandiere": "bruno", "bambina": "lena", "erborista": "rosalba",
                 "fabbro": "bram", "fabbro_b": "fenwick", "mercante_b": "greta", "scavatore": "dario", "alchimista": "orsolya",
                 "popolano_a": "popolano_a", "popolano_b": "popolano_b", "popolano_c": "popolano_c"},
    "soglie": {"soglia": "soglia", **{f"soglia_{i:02d}": f"soglia_{i:02d}" for i in range(1, 11)}},
    # US-8C31: i compagni e le forme di Enel: aspetto -> (categoria di animations.json, titolo)
    "compagni": {"lupo_cinereo": ("pet", "Lupo cinereo"), "corvo_veggente": ("pet", "Corvo veggente"), "capra_lunare": ("pet", "Capra lunare"),
                 "gigante": ("personaggio", "Enel gigante"), "arma_luce": ("personaggio", "Enel con l'arma di luce")},
    # US-8C08: coppia arma + armatura -> (titolo, descrizione)
    "vestiti": {"veste_mani_cappotto": ("Senza armi", "Enel com'è all'inizio: era un impiegato di dogana, non ha niente addosso. Combatte a pugni: diretto, pugno caricato con tutto il corpo, parata con gli avambracci fasciati."),
                "veste_spada_cappotto": ("Con la spada ferrea", "Lama corta di ferro grezzo, al fianco invece che sulla schiena."),
                "veste_lama_rossa_cappotto": ("Con la lama del pentimento", "Rossa, ricurva e seghettata: gocciola anche quando è pulita."),
                "veste_ascia_cappotto": ("Con l'ascia da guerra", "Manico lungo e due tagli diversi: uno per la legna, uno no."),
                "veste_spadone_cuoio": ("Con la corazza di cuoio", "Scaglie cucite, fibbie d'ottone, una cinghia di traverso e uno spallaccio solo."),
                "veste_spadone_espiazione": ("Con la corazza dell'espiazione", "Piastre scure con le punte sulle spalle, una crepa rossa sul petto e il drappo alla cintura."),
                "veste_spadone_scudo": ("Con lo scudo rinforzato", "Doghe di legno e bordo di ferro sul braccio sinistro: copre davvero quando si gira."),
                "veste_ascia_espiazione": ("Ascia e corazza dell'espiazione", "Un esempio di coppia: ogni arma sta con ogni armatura, venti in tutto (mani vuote comprese).")},
}
GIRO2["abilita"] = {v["sprite"][4:]: (a, v["frames"], {"davanti": "chi_lancia", "verso": "chi_lancia"}.get(v["dove"], v["dove"]))       # effetto -> (abilita', frame, dove), dai dati del gioco
                    for a, v in json.load(open(os.path.join(ROOT, "data", "vfx.json"), encoding="utf-8"))["abilita_vfx"].items()
                    if not a.startswith("_") and "sprite" in v and not a.startswith("attacco_") and a != "tg_stretta_ferrea"}
PROVA_DIR = os.path.join(ROOT, "arte", "prova")
CASA_DI = {}                                                          # edificio_<npc> -> "Casa di ..."
BOSS = [k[5:] for k in ANIM if k.startswith("boss_")]                 # i boss con la figura loro (animations.json)


def _mosse_di(bid):
    return j("data", "balance.json")["boss"].get(bid, {}).get("mosse", [])


def _effetti_di(m):
    return [z["effetto"]["sprite"] for z in m.get("zone", []) if z.get("effetto")]


def _anims(cat):
    return [n for n, a in senza_commenti(ANIM[cat]).items() if isinstance(a, dict) and "frames" in a]


def versioni():
    reg = json.load(open(REGISTRO, encoding="utf-8")) if os.path.isfile(REGISTRO) else {}
    adesso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {}
    for k, files in _file_prova().items():
        dati = [open(os.path.join(ROOT, f), "rb").read() for f in files if os.path.isfile(os.path.join(ROOT, f))]
        if not dati:
            continue
        v = _sha(*dati, *([SCHEDA_RIFATTA[k].encode()] if k in SCHEDA_RIFATTA else []))
        if k not in reg:                          # prima volta: com'era al commit giudicato?
            prima = []
            for f in files:
                r = subprocess.run(["git", "show", f"{GIUDICATO}:{f}"], cwd=ROOT, capture_output=True)
                prima.append(r.stdout if r.returncode == 0 else b"")
            reg[k] = {"v": v, "dal": "2026-11-18T00:00:00Z" if _sha(*prima) == v else adesso}
        elif reg[k]["v"] != v:
            reg[k] = {"v": v, "dal": adesso}
        out[k] = reg[k]
    with open(REGISTRO, "w", encoding="utf-8") as fh:
        json.dump(reg, fh, ensure_ascii=False, indent=1, sort_keys=True)
    return out


def _descrizioni():
    """Le descrizioni stanno nel codice dei disegni (docstring): chiave della prova -> testo."""
    import importlib
    sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
    out = {}
    pulisci = lambda d: " ".join((d or "").split("\n\n")[0].split())
    def senza_sigle(d):                              # tutta la docstring, senza gli id e i nomi dei file
        d = " ".join((d or "").split())
        d = re.sub(r" \((?:nemico_base, aspetto|personaggio, aspetto|fauna, specie|pet, specie|aspetto) [^)]*\)", "", d)
        d = re.sub(r" \([\w/]+\.py\)|,? a griglia(?=[,:])|, cella \d+| Pose sue(?= \(_mosse\.py\)|\.)|: `balance\.json boss`", "", d)
        for brutto, bello in (("che'", "ché"), ("cosi'", "così"), ("li'", "lì"), ("iu'", "iù"), ("se'", "sé"), ("la'", "là"), ("meta'", "metà"), ("giu'", "giù"), ("e'", "è")):
            d = re.sub(r"\b(\w*)" + brutto + r"(?=[ .,;:])", lambda m, b=bello: m.group(1) + b, d)
        return re.sub(r"(?<=\.)\.+", "", re.sub(r"\s+([.,:;])", r"\1", d)).strip()
    for mod in os.listdir(os.path.join(ROOT, "tools", "art", "griglia", "figure")):
        if mod.endswith(".py") and not mod.startswith("_"):
            m = importlib.import_module("griglia.figure." + mod[:-3])
            out["prova:" + getattr(m, "ASPETTO", mod[:-3])] = senza_sigle(m.__doc__)
    for asp, mod in {**GIRO2["abitanti"], **GIRO2["soglie"]}.items():
        out["prova:" + asp] = out["prova:" + mod]
    out["prova:coccodrillo_rapper"] = senza_sigle(importlib.import_module("griglia.figure.coccodrillo_rapper").__doc__)
    from griglia.figure import uscio
    out["prova:belva_dei_moli"] = senza_sigle(uscio.__doc__)        # il boss, non il cane piccolo
    from griglia.edifici import EDIFICI
    from griglia.effetti import EFFETTI
    from griglia.oggetti import OGGETTI
    from griglia.case import CASE
    out.update({"prova:edificio_" + k: pulisci(f.__doc__) for k, f in EDIFICI.items()})
    out.update({"prova:edificio_npc_" + k: senza_sigle(f.__doc__) for k, f in CASE.items()})
    senza_id = lambda t: (lambda x: x[:1].upper() + x[1:])(re.sub(r"^\w+ \([^)]*\): ", "", t))      # via l'id tecnico davanti
    out.update({"prova:" + k[4:]: senza_id(pulisci(f.__doc__)) for k, (f, _) in EFFETTI.items()})
    out.update({"prova:oggetto_" + k: pulisci(f.__doc__) for k, f in OGGETTI.items()})
    return out


def giro2():
    """Le figure e le icone dei giri di disegni da testare per la pagina Da testare."""
    out = {"vestiti": [], "compagni": [], "abitanti": [], "soglie": [], "personaggi": [], "animali": [], "nemici": [], "boss": [], "oggetti": [], "descr": _descrizioni()}
    for asp in GIRO2["personaggi"]:
        if figura("npc_" + asp, "personaggio", asp):
            out["personaggi"].append({"id": asp, "figura": "npc_" + asp})
    chi = {}
    for n in j("data", "npc", "roster.json")["npcs"]:
        chi.setdefault((n.get("aspetto") or {}).get("sprite"), tr(f"lore.npc.{n['id'][4:]}.nome", tr(n.get("name_i18n"), n["id"])))
    for a in j("data", "lore", "antagonisti.json")["antagonisti"]:
        chi[a["aspetto"]] = tr(a.get("name_i18n"), a["name"])
    chi.update(popolano_a="Il facchino", popolano_b="La lavandaia", popolano_c="Il vecchio marinaio", soglia="La Soglia")
    for asp, (nome, d) in GIRO2["vestiti"].items():
        if figura("forma_" + asp, "personaggio", asp):
            out["vestiti"].append({"id": asp, "figura": "forma_" + asp, "nome": nome, "cat": "personaggio"})
            out["descr"]["prova:" + asp] = d
    for asp, (cat, nome) in GIRO2["compagni"].items():
        fid = figura(("pet_" if cat == "pet" else "forma_") + asp, cat, asp)
        if fid:
            out["compagni"].append({"id": asp, "figura": fid, "nome": nome, "cat": cat})
    for gr in ("abitanti", "soglie"):
        for asp in GIRO2[gr]:
            if figura("npc_" + asp, "personaggio", asp):
                out[gr].append({"id": asp, "figura": "npc_" + asp, "nome": chi.get(asp, asp)})
    for sp in GIRO2["animali"]:
        if figura("fauna_" + sp, "fauna", sp):
            out["animali"].append({"id": sp, "figura": "fauna_" + sp})
    for asp in GIRO2["nemici"]:
        if figura("nem_" + asp, "nemico_base", asp):
            out["nemici"].append({"id": asp, "figura": "nem_" + asp})
    for b in BOSS:
        if figura("boss_" + b, "boss_" + b):
            FIGURE["boss_" + b]["piedi"] = ANIM["boss_" + b]["_cella"]["piedi"]
            out["boss"].append({"id": b, "figura": "boss_" + b})
            for m in _mosse_di(b):
                for e in _effetti_di(m):
                    shutil.copy(os.path.join(ROOT, "assets", "vfx", e + ".png"), os.path.join(IMG, e + ".png"))
    nomi = {}
    for f in glob.glob(os.path.join(DATA, "items", "*.json")):
        for it in json.load(open(f, encoding="utf-8")).get("items", []):
            nomi[it["id"]] = (tr(it.get("name_i18n"), it.get("name", it["id"])),
                              tr(it.get("descrizione_i18n"), it.get("descrizione", "")))
    for f in sorted(glob.glob(os.path.join(PROVA_DIR, "oggetto_*.png"))):
        iid = os.path.basename(f)[len("oggetto_"):-4]
        shutil.copy(f, os.path.join(IMG, f"oggetto_{iid}.png"))
        out["oggetti"].append({"id": iid, "file": f"img/oggetto_{iid}.png", "nome": nomi.get(iid, (iid, ""))[0],
                               "descrizione": nomi.get(iid, ("", ""))[1]})
    return out


TIPI_CITTA = {"antica": ("Centro antico", "Arenaria, terrazze rotte, archi, mosaici e un fregio di glifi: una città più vecchia della città."),
              "casa": ("Case del porto e del quartiere operaio", "Tetti, muri, finestre, balconi e roba davanti alla porta cambiano in ogni casa."),
              "palazzo": ("Palazzi", "Mansarde, terrazze con le piante, cupole, lesene, bugnato, stendardi."),
              "bottega": ("Botteghe", "Quattordici mestieri: l'insegna e la merce sul banco dicono cosa si vende, senza scritte."),
              "magazzino": ("Magazzini", "Portoni a due battenti, la carrucola col carico, casse e barili."),
              "villa": ("Ville della città nuova", "Portichetto con le colonne, siepe fiorita e staccionata bianca."),
              "baracca": ("Baracche dei bassifondi", "Assi di recupero, toppe, tetti storti tenuti dai sassi, panni stesi."),
              "capanna": ("Capanne dei villaggi", "Paglia, tronchi, erbe appese, qualche trofeo di corna."),
              "casale": ("Casali", "La stalla col cavallo affacciato, le balle di fieno."), "fienile": ("Fienili", "Il portone con le croci bianche, il fieno, la banderuola.")}
SCENE_CITTA = {"mercato": ("Il mercato", "Dieci bancarelle, ognuna con la sua merce; in mezzo alla piazza il piedistallo della statua che si ruppe: sono rimasti i piedi.", ("bancarella_", "piedistallo", "fontana", "carretto", "lampione")),
               "cantiere": ("Il cantiere navale", "Una nave appena impostata, una quasi pronta (manca il nome), la gru a ruota con l'uomo che ci cammina dentro.", ("nave_", "gru", "catasta")),
               "battaglia": ("Il campo di battaglia", "Carri fermati dalle frecce, cannoni nell'erba, soldati seduti contro lo scudo. I tumuli col fiore fresco li cura Greta.", ("spada_", "lance", "stendardo_", "scheletro_", "carro_", "cannone_", "tomba_", "sangue", "cratere", "armi_", "ossa_")),
               "cimitero": ("Il cimitero", "Il letto di chi si addormentò per far riposare il mondo; la fossa scavata che nessuno sa per chi è; l'angelo a cui qualcuno ha messo la sciarpa.", ("lapide_", "fossa_", "angelo", "letto_", "cripta", "inferriata")),
               "sapere": ("Archivio e cattedrale", "Gli scaffali che escono da terra, i lettori di pietra con gli occhi consumati, la campana caduta la notte dell'eclissi.", ("lettore_", "pila_", "scaffale_", "pagine_", "sfera_", "campana_", "banco_")),
               "frontiera": ("Rovine e Frontiera", "Porte in piedi da sole, orologi che non segnano adesso, la prima fila di un teatro, una Sedia vuota.", ("porta_sola", "orologio_", "fila_di", "sedia_", "colonna_", "arco_", "testa_", "braciere", "guardia_")),
               "isole": ("Le isole", "Gli stivali di chi scese dalla nave a cercare la corrente, l'esploratore nel ghiaccio che indica ancora la rotta, il faro di prima del faro.", ("relitto_", "stivali_", "falo", "tenda", "bandiera_", "scavo_", "ics_", "totem", "nido", "costole_", "cristallo_", "esploratore_", "fumarola", "ossidiana", "capanna_naufrago", "faro_")),
               "campagna": ("Porto, villaggi e campagna", "La bitta dove Uscio doveva aspettare, la tavola apparecchiata per uno di più, lo spaventapasseri coi corvi amici.", ("reti_", "casse_", "ancora_", "bitta_", "ometto_", "cartello", "panchina", "aiuola", "bidone_", "panni_", "spaventa", "covone", "pozzo", "orto_", "tavolata"))}
NATURA = ("tree_oak_leaf_0_1p0", "tree_oak_leaf_1_1p0", "tree_oak_leaf_3_1p0", "tree_oak_leaf_dark_4_1p0", "tree_gigante_leaf_1_1p0", "tree_gigante_leaf_dark_0_1p0", "tree_pine_leaf_dark_0_1p0", "tree_pine_leaf_dark_5_1p0", "tree_cipresso_leaf_dark_1_1p0",
          "tree_ulivo_leaf_olive_1_1p0", "tree_palm_leaf_light_0_1p0", "tree_palm_leaf_light_1_1p0", "tree_felce_leaf_1_1p0", "tree_felce_leaf_2_1p0", "tree_dead_leaf_0_1p0", "tree_dead_leaf_1_1p0", "tree_dead_leaf_5_1p0", "rock_stone_light_2", "rock_stone_light_3",
          "ossa_0", "ossa_2", "spada_1", "stendardo_3")


def fogli_citta():
    """chiave -> (titolo, descrizione, file veri che ci stanno): un foglio di prova per tipo di edificio, per scena e per gli arredi."""
    og = os.path.join(ROOT, "assets", "world", "luminoso", "oggetti")
    rel = lambda fs: [os.path.relpath(f, ROOT) for f in fs]
    out = {}
    for t, (titolo, d) in TIPI_CITTA.items():
        fs = sorted(glob.glob(os.path.join(og, f"edificio_{t}_*.png")))
        out["citta_" + t] = (titolo, d, rel(fs[:: max(1, len(fs) // 9)][:9]))
    for t, (titolo, d, pre) in SCENE_CITTA.items():
        out["scena_" + t] = (titolo, d, rel(f for f in sorted(glob.glob(os.path.join(og, "scena_*.png"))) if os.path.basename(f)[6:].startswith(pre) and not f.endswith("_b.png")))
    for t, titolo, d in (("luminoso", "Alberi e rocce", "Sei piante diverse per specie, ognuna con la sua sorpresa: un nido, il cuore inciso, il gufo, il corvo che aspetta, gli occhi nel tronco."),
                         ("cupo", "Alberi e rocce, modalità cupa", "Non solo altri colori: chiome rade, rami spogli, licheni e funghi che fanno luce.")):
        out["natura_" + t] = (titolo, d, [f"assets/world/{t}/oggetti/{k}.png" for k in NATURA if os.path.isfile(os.path.join(ROOT, "assets", "world", t, "oggetti", k + ".png"))])
        out["trono_" + t] = ("Il trono del Gigante" + (", modalità cupa" if t == "cupo" else ""), "Sulla vetta, alle spalle di Ostro che ci si sedette al posto del Gigante. Dalla crepa della spalliera si vede il tramonto che non finisce.", [f"assets/world/{t}/oggetti/trono_1.png"])
    sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
    from griglia.arredi import ARREDI
    out["arredi_case"] = ("Le cose dentro le case", "Un arredo che racconta chi ci abita: la culla rifatta di Mirco, la rastrelliera di Aldo col gancio vuoto, la bacheca di Doran col filo che esce dal bordo, la porta incatenata di Dario.",
                          [f"assets/interni/luminoso/arredi/{a}.png" for a in ARREDI])
    return out


FAMIGLIE_ICONE = {"pozioni": ("Pozioni, inchiostri e lacrime", ("fiala", "goccia", "miele", "pozzo", "calice")),
                  "polveri": ("Polveri, sali e ceneri", ("polvere", "meteora", "saliera", "terra_tomba", "due_sabbie", "distrutto", "piano_chiuso", "pagine", "disegno_porte", "omino")),
                  "pietre": ("Pietre, cristalli e metalli", ("cristallo", "lingotto", "luna", "impossibile", "lega", "pietra_soglia", "tavoletta", "costante", "moneta", "dado")),
                  "piante": ("Fiori, erbe, radici e semi", ("fiore", "erba", "radice", "fungo", "seme", "minuti", "quercia", "cesto")),
                  "creature": ("Da bestie e creature", ("piuma", "osso", "zanna", "corno", "occhio", "cuore", "pelo", "placenta", "montagna", "pianeta", "titano")),
                  "carte": ("Carte, libri, pergamene e ritratti", ("carta", "pergamena", "libro", "ritratto", "regolamento", "copione", "fumetto", "domanda", "testo_vivo")),
                  "sigilli": ("Sigilli, chiavi, fili e chiodi", ("sigillo", "chiave", "filo", "chiodo", "due_stanze")),
                  "strumenti": ("Strumenti, stoffe, specchi e candele", ("corona", "specchio", "ingranaggio", "clessidra", "campana", "maschera", "stoffa", "candela", "spada", "scudo", "ombra")),
                  "astratti": ("Respiri, voci, porte e cose impossibili", ("sfera", "soffio", "voce", "silenzio", "crepuscolo", "giorno_finito", "porta"))}


def _icone_di():
    """famiglia -> gli oggetti disegnati dalla loro scheda (US-8C32), in ordine alfabetico."""
    sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
    from griglia.icone_schede import SCHEDE
    di = {f: k for k, (_, fs) in FAMIGLIE_ICONE.items() for f in fs}
    out = {k: [] for k in FAMIGLIE_ICONE}
    for oid in sorted(SCHEDE):
        out[di[SCHEDE[oid].split()[0]]].append(oid)
    return out


def fogli_icone():
    """Un foglio per famiglia: ogni icona ingrandita tre volte, col suo nome sotto."""
    from PIL import ImageDraw, ImageFont
    car = ImageFont.truetype(os.path.join(ROOT, "assets", "ui", "font", "Alegreya.ttf"), 15)
    nomi = {it["id"]: tr(it.get("name_i18n"), it["id"]) for f in glob.glob(os.path.join(DATA, "items", "*.json")) for it in json.load(open(f, encoding="utf-8")).get("items", [])}
    out, L, A, col = [], 132, 160, 5
    for k, ids in _icone_di().items():
        im = Image.new("RGB", (col * L, (len(ids) + col - 1) // col * A), (233, 216, 180))
        d = ImageDraw.Draw(im)
        for i, oid in enumerate(ids):
            x, y = i % col * L, i // col * A
            ic = Image.open(os.path.join(ROOT, "assets", "icone", "oggetti", "propri", oid + ".png")).convert("RGBA")
            im.paste(ic.resize((96, 96), Image.NEAREST), (x + 18, y + 4), ic.resize((96, 96), Image.NEAREST))
            righe, riga = [], ""
            for p in nomi[oid].split():
                if riga and d.textlength(riga + " " + p, car) > L - 8:
                    righe.append(riga)
                    riga = p
                else:
                    riga = (riga + " " + p).strip()
            for n, r in enumerate((righe + [riga])[:4]):
                d.text((x + L / 2, y + 102 + n * 14), r, (40, 28, 24), car, anchor="ma")
        _salva(im.quantize(128), os.path.join(IMG, f"icone_{k}.png"))
        out.append({"id": "icone_" + k, "file": f"img/icone_{k}.png", "w": im.width, "h": im.height, "titolo": FAMIGLIE_ICONE[k][0], "quanti": len(ids),
                    "descrizione": f"{len(ids)} oggetti, ognuno col suo disegno. Se uno non ti piace scrivi il suo nome nella nota. Rari e leggendari hanno la stellina. La scheda completa di ogni oggetto (dove si trova, a cosa serve) è nella pagina Oggetti."})
    return out


NOTTE = {"porto": "Il porto", "quartiere_operaio": "Il quartiere operaio", "piazza_mercato": "La piazza del mercato", "bassifondi": "I bassifondi", "citta_nuova": "La città nuova", "isola_pirati": "L'isola dei pirati"}


def notti():
    """Le foto di notte (tests/manual/qa_case.gd -- <cartella> notte <luoghi>, copiate in foto/notte_<luogo>.jpg)."""
    return [{"id": "notte_" + k, "file": f"foto/notte_{k}.jpg", "titolo": t + " di notte", "descrizione": "Ogni luce nasce da qualcosa che si vede: una finestra accesa, una lanterna, un lampione, un fuoco. Chi non ha una fonte disegnata resta al buio."}
            for k, t in NOTTE.items() if os.path.isfile(os.path.join(OUT, "foto", f"notte_{k}.jpg"))]


def fogli():
    out = []
    for k, (titolo, d, fs) in fogli_citta().items():
        ims = [Image.open(os.path.join(ROOT, f)).convert("RGBA") for f in fs]
        righe, x = [[]], 0
        for im in ims:
            if x + im.width > 560 and righe[-1]:
                righe.append([])
                x = 0
            righe[-1].append(im)
            x += im.width + 10
        W, alte = max(sum(i.width + 10 for i in r) for r in righe), [max(i.height for i in r) + 12 for r in righe]
        foglio = Image.new("RGBA", (W, sum(alte)))
        y = 0
        for r, h in zip(righe, alte):
            x = 0
            for i in r:
                foglio.paste(i, (x, y + h - 6 - i.height))
                x += i.width + 10
            y += h
        _salva(foglio, os.path.join(IMG, k + ".png"))
        out.append({"id": k, "file": f"img/{k}.png", "w": W, "h": sum(alte), "titolo": titolo, "descrizione": d, "quanti": len(fs)})
    return out


def edifici_prova():
    """Gli edifici a griglia da giudicare (arte/prova/edificio_<id>.png, tools/art/build_griglia.py --edifici)."""
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "arte", "prova", "edificio_*.png"))):
        nome = os.path.basename(f)[:-4]
        shutil.copy(f, os.path.join(IMG, nome + ".png"))
        im = Image.open(f)
        out.append({"id": nome, "file": f"img/{nome}.png", "w": im.width, "h": im.height, "nome": CASA_DI.get(nome)})
    return out


def varianti_schivata():
    """US-8C18: le dieci schivate, una per Pathway (balance.json combattimento.schivata.per_pathway), coi fogli del gioco. Le quattro gia'
    approvate hanno il loro id di sempre."""
    sys.path.insert(0, os.path.join(ROOT, "tools", "art"))
    from griglia.figure._schivate import SCHIVATE
    a = ANIM["personaggio"]["dash"]
    di = {v: k for k, v in j("data", "balance.json")["combattimento"]["schivata"]["per_pathway"].items()}
    for vid, (nome, _, _) in SCHIVATE.items():
        src = os.path.join(ROOT, "assets", "placeholder", f"personaggio_veste_mani_cappotto_dash_{vid}.png")
        im = Image.open(src)
        nome_file = f"img/fig_dash_{vid}.png"
        _salva(im, os.path.join(OUT, nome_file))
        n = int(a["frames"])
        v = {"nome": tr("pathway." + di[vid], di[vid]) + ": " + nome.lower()}
        FIGURE["dash_" + vid] = {"file": nome_file, "nome": v["nome"], "anims": [{
            "nome": "dash", "y": 0, "righe": 4, "frames": n, "w": im.width // n, "h": im.height // 4,
            "durate": [int(1000 / float(a.get("fps", 20)))] * n, "loop": True}]}


def figura(fid, categoria, aspetto="", spec_cat=None, cartella=None):
    """Un foglio unico con tutte le animazioni di <categoria>[_<aspetto>]_<anim>.png una sotto l'altra."""
    spec = senza_commenti(ANIM[spec_cat or categoria])
    pezzi, meta, y, larg = [], [], 0, 0
    for nome, a in spec.items():
        if not isinstance(a, dict) or "frames" not in a:
            continue
        pre = f"{categoria}_{aspetto}_" if aspetto else f"{categoria}_"
        f = os.path.join(cartella or PH, f"{pre}{nome}.png")
        if not os.path.isfile(f):
            continue
        im = Image.open(f).convert("RGBA")
        righe = 4 if a.get("direzionale") else 1
        frames = int(a["frames"])
        cw, ch = im.width // frames, im.height // righe
        durate = a.get("durate_ms") or [int(1000 / float(a.get("fps", 8)))] * frames
        meta.append({"nome": nome, "y": y, "righe": righe, "frames": frames, "w": cw, "h": ch,
                     "durate": durate, "loop": bool(a.get("loop", True))})
        pezzi.append(im)
        y += im.height
        larg = max(larg, im.width)
    if not pezzi:
        return None
    foglio = Image.new("RGBA", (larg, y))
    yy = 0
    for im in pezzi:
        foglio.paste(im, (0, yy))
        yy += im.height
    nome_file = f"img/fig_{fid}.png"
    _salva(foglio, os.path.join(OUT, nome_file))
    FIGURE[fid] = {"file": nome_file, "anims": meta}
    return fid


# --- atlanti di icone -------------------------------------------------------------------------------------------
ATLANTI = {}


def atlante(nome, files, lato=None):
    """files: {id: percorso}. Griglia di celle uguali (la piu' grande), a 16 colonne."""
    ims = {k: Image.open(v).convert("RGBA") for k, v in sorted(files.items()) if os.path.isfile(v)}
    if not ims:
        return
    cw = max(i.width for i in ims.values())
    ch = max(i.height for i in ims.values())
    cols = 16 if len(ims) > 16 else len(ims)
    rows = (len(ims) + cols - 1) // cols
    out = Image.new("RGBA", (cols * cw, rows * ch))
    indice = {}
    for n, (k, im) in enumerate(ims.items()):
        x, y = (n % cols) * cw, (n // cols) * ch
        out.paste(im, (x + (cw - im.width) // 2, y + (ch - im.height) // 2))
        indice[k] = n
    f = f"img/atl_{nome}.png"
    _salva(out, os.path.join(OUT, f))
    ATLANTI[nome] = {"file": f, "w": cw, "h": ch, "cols": cols, "indice": indice}


# --- mappa ------------------------------------------------------------------------------------------------------
def mappa(mondo, tema="luminoso", sotto=False):
    """2 px per casella: ogni tessera ridotta a 2x2 col suo colore medio, poi gli oggetti di scena col loro.
    sotto=True: il sottosuolo (secondo livello sulla stessa griglia, senza oggetti di scena)."""
    cart = os.path.join(ROOT, "assets", "world", tema, *(["sotto"] if sotto else []))
    nfogli = int((mondo["sottosuolo"]["fogli"] if sotto else mondo["fogli"])[tema])
    cols, righe = int(mondo["colonne_foglio"]), int(mondo["righe_foglio"])
    t = int(mondo["tile"])
    medie = []
    for k in range(nfogli):
        a = np.asarray(Image.open(os.path.join(cart, f"tessere_{k}.png")).convert("RGB"), dtype=np.float32)
        r_k = a.shape[0] // t                                                  # l'ultimo foglio e' piu' corto
        a = a[:r_k * t].reshape(r_k, t, cols, t, 3).transpose(0, 2, 1, 3, 4)  # (r, c, t, t, 3)
        a = a.reshape(r_k, cols, 2, t // 2, 2, t // 2, 3).mean(axis=(3, 5))    # (r, c, 2, 2, 3)
        blocco = np.zeros((righe * cols, 2, 2, 3), np.float32)
        blocco[:r_k * cols] = a.reshape(r_k * cols, 2, 2, 3)
        medie.append(blocco)
    medie = np.concatenate(medie)
    ind = np.asarray(Image.open(os.path.join(cart, "indici.png")).convert("RGB")).astype(np.int64)
    idx = np.clip(ind[..., 0] + 256 * ind[..., 1], 0, len(medie) - 1)
    H, W = idx.shape
    img = medie[idx].transpose(0, 2, 1, 3, 4).reshape(H * 2, W * 2, 3)
    # oggetti di scena (alberi, rocce, case): il loro colore medio, alla base
    colori = {}
    ogg_dir = os.path.join(cart, "oggetti")
    for nome, x, y in ((o[0], o[1], o[2]) for o in ([] if sotto else mondo["oggetti"])):
        if nome not in colori:
            p = os.path.join(ogg_dir, nome + ".png")
            if os.path.isfile(p):
                a = np.asarray(Image.open(p).convert("RGBA"), dtype=np.float32)
                m = a[..., 3] > 128
                colori[nome] = a[..., :3][m].mean(axis=0) if m.any() else None
            else:
                colori[nome] = None
        c = colori[nome]
        if c is None:
            continue
        px, py = int(x * 2), int(y * 2) - 2
        if 0 <= px < W * 2 - 1 and 0 <= py < H * 2 - 1:
            img[py:py + 2, px:px + 2] = c * 0.85
    nome = "img/mappa_sotto.png" if sotto else "img/mappa.png"
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(OUT, nome), optimize=True)
    return {"file": nome, "w": W, "h": H, "scala": 2}


def mappa_dettaglio(mondo, tema="luminoso", sotto=False):
    """La mappa da ingrandire fino alle caselle vere: le tessere del gioco e gli indici (la pagina compone solo il
    pezzo che si vede), e gli oggetti di scena impacchettati in pochi atlanti con la loro ancora (come mondo.gd)."""
    cart = os.path.join(ROOT, "assets", "world", tema, *(["sotto"] if sotto else []))
    cartella = "mondo_sotto" if sotto else "mondo"
    dest = os.path.join(OUT, "img", cartella)
    os.makedirs(dest, exist_ok=True)
    tessere = []
    for k in range(int((mondo["sottosuolo"]["fogli"] if sotto else mondo["fogli"])[tema])):
        shutil.copy(os.path.join(cart, f"tessere_{k}.png"), os.path.join(dest, f"tessere_{k}.png"))
        tessere.append(f"img/{cartella}/tessere_{k}.png")
    shutil.copy(os.path.join(cart, "indici.png"), os.path.join(dest, "indici.png"))
    nomi = sorted({o[0] for o in ([] if sotto else mondo["oggetti"])})
    ims = {n: Image.open(os.path.join(cart, "oggetti", n + ".png")).convert("RGBA") for n in nomi
           if os.path.isfile(os.path.join(cart, "oggetti", n + ".png"))}
    LARGO, atlanti, sprite = 2048, [], {}
    fogli, x, y, riga = [Image.new("RGBA", (LARGO, LARGO))], 0, 0, 0
    for n in sorted(ims, key=lambda n: -ims[n].height):        # scaffali: prima i piu' alti
        im = ims[n]
        if x + im.width > LARGO:
            x, y, riga = 0, y + riga, 0
        if y + im.height > LARGO:
            fogli.append(Image.new("RGBA", (LARGO, LARGO)))
            x, y, riga = 0, 0, 0
        fogli[-1].paste(im, (x, y))
        m = mondo["sprite"].get(n, {})
        sprite[n] = [len(fogli) - 1, x, y, im.width, im.height, m.get("ax", 0), m.get("ay", 0)]
        x += im.width
        riga = max(riga, im.height)
    for i, f in enumerate(fogli):
        _salva(f, os.path.join(dest, f"oggetti_{i}.png"))
        atlanti.append(f"img/{cartella}/oggetti_{i}.png")
    nomi_ok = [n for n in nomi if n in sprite]
    idx = {n: i for i, n in enumerate(nomi_ok)}
    ogg = [[idx[o[0]], round(o[1], 2), round(o[2], 2)] for o in ([] if sotto else mondo["oggetti"]) if o[0] in idx]
    ogg.sort(key=lambda o: o[2])
    with open(os.path.join(OUT, cartella + ".json"), "w", encoding="utf-8") as f:
        json.dump({"tile": mondo["tile"], "colonne": mondo["colonne_foglio"], "righe": mondo["righe_foglio"],
                   "tessere": tessere, "indici": f"img/{cartella}/indici.png", "atlanti": atlanti,
                   "sprite": [sprite[n] for n in nomi_ok], "nomi": nomi_ok, "oggetti": ogg}, f, separators=(",", ":"))
    return cartella + ".json"


# --- avanzamento ------------------------------------------------------------------------------------------------
def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout


def avanzamento():
    prd = j("prd.json")
    storie = [{"id": s["id"], "titolo": s.get("title", ""), "fase": str(s.get("fase", "")),
               "priorita": s.get("priority", 999), "fatta": bool(s.get("passes")), "note": s.get("notes", ""),
               "descrizione": s.get("description", ""), "criteri": s.get("acceptanceCriteria", [])}
              for s in prd.get("userStories", [])]
    commit = []
    for riga in git("log", "-400", "--pretty=format:%h\t%cI\t%s").splitlines():
        h, d, m = riga.split("\t", 2)
        commit.append({"sha": h, "data": d, "msg": m})
    n_test = sum(len(re.findall(r"^func test_", open(f, encoding="utf-8").read(), re.M))
                 for f in glob.glob(os.path.join(ROOT, "tests", "*.gd")))
    v = subprocess.run([sys.executable, "tools/validate_data.py"], cwd=ROOT, capture_output=True, text=True)
    ultima = (v.stdout.strip().splitlines() or [""])[-1]
    # le sezioni di progress.txt (titoli "## ...")
    prog = [r[3:].strip() for r in open(os.path.join(ROOT, "progress.txt"), encoding="utf-8") if r.startswith("## ")]
    return {"storie": storie, "commit": commit, "test": n_test, "validator": ultima,
            "validator_ok": v.returncode == 0, "progress": prog[-40:]}


# --- nemici e boss -----------------------------------------------------------------------------------------------
def nemici():
    bal = j("data", "balance.json")
    tipi = senza_commenti(bal["nemici_tipi"])
    base = senza_commenti(bal["nemico_base"])
    dove = {}
    for f in glob.glob(os.path.join(DATA, "world", "layouts", "*.json")):
        lay = json.load(open(f, encoding="utf-8"))
        for n in lay.get("nemici", []):
            d = dove.setdefault(n.get("tipo"), {})
            d[lay["region_id"]] = d.get(lay["region_id"], 0) + 1
    for f in glob.glob(os.path.join(DATA, "world", "interni", "*.json")):
        lay = json.load(open(f, encoding="utf-8"))
        for n in lay.get("nemici", []):
            d = dove.setdefault(n.get("tipo"), {})
            k = "interno:" + os.path.basename(f)[:-5]
            d[k] = d.get(k, 0) + 1
    figura("nemico_base", "nemico_base")
    out = []
    for tid, t in tipi.items():
        asp = t.get("aspetto", "nemico_base")
        fid = "nemico_base" if asp == "nemico_base" else figura("nem_" + asp, "nemico_base", asp)
        num = {k: t.get(k, base.get(k)) for k in ("danno_attacco", "raggio_aggro", "raggio_attacco", "postura_massimo",
                                                   "recupero_s", "telegraph")}
        out.append({"id": tid, "nome": tr(t.get("name_i18n"), tid), "rarita": t.get("rarita"),
                    "comportamento": t.get("comportamento"), "tag": t.get("tag", base.get("tag")),
                    "aspetto": asp, "figura": fid, "numeri": num, "dove": dove.get(tid, {})})
    boss = []
    posati = {}
    for f in glob.glob(os.path.join(DATA, "world", "layouts", "*.json")):
        lay = json.load(open(f, encoding="utf-8"))
        for n in lay.get("nemici", []):
            if n.get("boss"):
                posati[n["boss"]] = {"regione": lay["region_id"], "tipo": n.get("tipo"), "sequenza": n.get("sequenza")}
    for n in j("data", "world", "boss_sparsi.json")["boss"]:
        posati[n["boss"]] = {"regione": n["luogo"], "tipo": n["tipo"], "sequenza": n["sequenza"]}
    for bid, b in senza_commenti(bal.get("boss", {})).items():
        p = posati.get(bid, {})
        asp = tipi.get(p.get("tipo"), {}).get("aspetto", "nemico_base")
        boss.append({"id": bid, "nome": tr(b.get("name_i18n"), bid), "vita_x": b.get("vita_x"), "arena": b.get("arena"),
                     "fasi": b.get("fasi"), "posato": p,
                     "figura": "boss_" + bid if bid in BOSS else "nemico_base" if asp == "nemico_base" else "nem_" + asp,
                     "colore_zone": b.get("colore_zone"), "quando": b.get("quando"), "storia": _ancora(bid),
                     "mosse": [{**m, "nome": tr(m["name_i18n"]), "descrizione": tr(m["descrizione_i18n"]),
                                "colpo_frame": next(e["frame"] for e in ANIM["boss_" + bid][m["anim"]]["eventi"] if e["evento"] == "colpo")} for m in b.get("mosse", [])]})
    return out, boss


def _ancora(bid):
    a = j("data", "lore", "storia.json")["ancore"].get(bid, {})
    return {k[:-5]: tr(v) for k, v in a.items()}


def storia():
    """data/lore/storia.json per la pagina Storia."""
    s = j("data", "lore", "storia.json")
    nomi = {p["id"]: tr(p.get("name_i18n"), p["id"]) for p in (json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(DATA, "pathways", "*.json")))}
    tipi = j("data", "balance.json")["nemici_tipi"]
    return {"capitoli": [{"titolo": tr(c["titolo_i18n"]), "testo": tr(c["testo_i18n"])} for c in s["capitoli"]],
            "sedie": [{"pathway": nomi.get(x["pathway_id"], x["pathway_id"]), "dovere": tr(x["dovere_i18n"]), "testo": tr(x["testo_i18n"]),
                       "ancora": x["ancora"], "nome_ancora": tr("boss." + x["ancora"]), "boss": _ancora(x["ancora"])} for x in s["sedie"]],
            "nemici": [{"id": k, "nome": tr(tipi.get(k, {}).get("name_i18n"), k.replace("_", " ")), "testo": tr(v["testo_i18n"])} for k, v in s["nemici"].items()],
            "npc": [{"id": k, "nome": tr(v["nome_i18n"]), "storia": tr(v["storia_i18n"]), "casa": tr(v["casa_i18n"]) if v.get("casa_i18n") else ""}
                    for k, v in s["npc"].items()]}


# --- personaggi --------------------------------------------------------------------------------------------------
def personaggi():
    figura("enel", "personaggio")
    varianti_schivata()
    forme = []
    for fid_, f in senza_commenti(j("data", "forms.json").get("forms", {})).items():
        if f.get("aspetto") and figura("forma_" + f["aspetto"], "personaggio", f["aspetto"]):
            forme.append({"id": fid_, "nome": tr(f.get("name_i18n"), fid_), "figura": "forma_" + f["aspetto"]})
    fazioni = {x["id"]: tr(x.get("name_i18n"), x["id"]) for x in j("data", "factions.json").get("factions", [])} \
        if os.path.isfile(os.path.join(DATA, "factions.json")) else {}
    quest_di = {}
    for f in glob.glob(os.path.join(DATA, "quests", "*.json")):
        q = json.load(open(f, encoding="utf-8"))
        quest_di.setdefault(q.get("giver"), []).append(tr(q.get("name_i18n"), q.get("name", q.get("id"))))
    npc = []
    ritratti = {}
    for n in j("data", "npc", "roster.json")["npcs"]:
        asp = (n.get("aspetto") or {}).get("sprite")
        fid = figura("npc_" + asp, "personaggio", asp) if asp else None
        if asp:
            ritratti[asp] = os.path.join(ROOT, "assets", "ritratti", asp + ".png")
        npc.append({"id": n["id"], "nome": tr(n.get("name_i18n"), n.get("name")), "ruolo": tr(n.get("role_i18n"), n.get("role", "")),
                    "regione": n.get("region_id"), "fazione": fazioni.get(n.get("faction_id"), n.get("faction_id")),
                    "ancora": bool(n.get("anchor_candidate")), "negozio": bool(n.get("vendor")),
                    "dialogo": n.get("dialogue_id"), "orari": n.get("schedule", []), "figura": fid,
                    "ritratto": asp, "quest": quest_di.get(n["id"], [])})
    ant = []
    for a in j("data", "lore", "antagonisti.json").get("antagonisti", []):
        asp = a.get("aspetto")
        fid = figura("npc_" + asp, "personaggio", asp) if asp else None
        if asp:
            ritratti[asp] = os.path.join(ROOT, "assets", "ritratti", asp + ".png")
        ant.append({"id": a["id"], "nome": tr(a.get("name_i18n"), a.get("name", a["id"])), "pathway": a.get("pathway_id"),
                    "figura": fid, "ritratto": asp})
    ritratti["personaggio"] = os.path.join(ROOT, "assets", "ritratti", "personaggio.png")
    atlante("ritratti", ritratti)
    pet = []
    for p in j("data", "pets", "core.json").get("pets", []):
        pet.append({"id": p["id"], "nome": tr(p.get("name_i18n"), p.get("name")), "figura": figura("pet_" + p["id"], "pet", p["id"]),
                    "tag": p.get("tag", []), "domabilita": p.get("domabilita")})
    fauna = []
    for sp in senza_commenti(j("data", "world", "fauna.json").get("specie", {})):
        fid = figura("fauna_" + sp, "fauna", sp)
        if fid:
            fauna.append({"id": sp, "figura": fid})
    return {"enel": "enel", "forme": forme, "npc": npc, "antagonisti": ant, "pet": pet, "fauna": fauna}


# --- tecniche ----------------------------------------------------------------------------------------------------
def tecniche():
    abil = {}
    for f in glob.glob(os.path.join(DATA, "abilities", "*.json")):
        for a in json.load(open(f, encoding="utf-8")).get("abilities", []):
            abil[a["id"]] = a
    vfx = j("data", "vfx.json")
    pal = senza_commenti(vfx["pathway_palette_visiva"])
    pw = []
    for f in sorted(glob.glob(os.path.join(DATA, "pathways", "*.json"))):
        p = json.load(open(f, encoding="utf-8"))
        seq = []
        for s in sorted(p.get("sequences", []), key=lambda s: -s["sequence"]):
            ab = []
            for aid in s.get("abilities", []):
                a = abil.get(aid, {})
                ab.append({"id": aid, "nome": tr(a.get("name_i18n"), aid), "costo": a.get("costo_spiritualita"),
                           "cd": a.get("cooldown"), "primitive": [x.get("tipo") for x in a.get("primitive", [])],
                           "tag": a.get("tag_sinergia", []), "note": a.get("note", ""), "_prim": a.get("primitive", [])})
            seq.append({"n": s["sequence"], "nome": tr(s.get("name_i18n"), s.get("name")), "tier": s.get("tier"),
                        "concetto": s.get("concept", ""), "abilita": ab,
                        "recitazione": [x.get("descrizione", "") for x in s.get("acting_actions", [])]})
        pw.append({"id": p["id"], "nome": tr(p.get("name_i18n"), p.get("name")), "gruppo": p.get("group"),
                   "verbo": p.get("gameplay_verb", ""), "palette": pal.get(p["id"], {}), "sequenze": seq})
    prim = {os.path.basename(f)[:-4]: f for f in glob.glob(os.path.join(ROOT, "assets", "icone", "primitive", "*.png"))}
    atlante("primitive", prim)
    effetti = []
    for pid, e in senza_commenti(vfx["primitive_vfx"]).items():
        for nome, fr in ((e.get("sprite"), e.get("frames")), ((e.get("scoppio") or {}).get("sprite"), (e.get("scoppio") or {}).get("frames"))):
            if not nome:
                continue
            src = os.path.join(ROOT, "assets", "vfx", nome + ".png")
            if os.path.isfile(src) and not any(x["sprite"] == nome for x in effetti):
                shutil.copy(src, os.path.join(IMG, nome + ".png"))
                effetti.append({"primitiva": pid, "sprite": nome, "file": f"img/{nome}.png", "frames": fr or 1,
                                "lampo": bool(e.get("impact_frame")), "su": e.get("su", "chi_lancia"),
                                "gira": bool(e.get("gira")), "vola": bool(e.get("sul_proiettile")),
                                "scoppio": (e.get("scoppio") or {}).get("sprite") if nome == e.get("sprite") else None})
    # effetti unici del nuovo stile (tools/art/griglia/effetti.py): uno per abilita', non per primitiva
    for nome, fr, ab, vola, scoppio in (("vfx_fendente_pesante", 8, "attack_heavy", False, None),
                                        ("vfx_incantesimo", 4, "hermit_incantesimo_tradizionale", True,
                                         "vfx_incantesimo_scoppio"),
                                        ("vfx_incantesimo_scoppio", 7, "hermit_incantesimo_tradizionale", False, None),
                                        ("vfx_stretta_ferrea", 8, "tg_stretta_ferrea", False, None),
                                        *[(f"vfx_{k}", v[1], v[0], False, None) for k, v in GIRO2["abilita"].items()]):
        src = os.path.join(ROOT, "assets", "vfx", nome + ".png")
        if os.path.isfile(src):
            shutil.copy(src, os.path.join(IMG, nome + ".png"))
            effetti.append({"primitiva": None, "abilita": ab, "sprite": nome, "file": f"img/{nome}.png", "frames": fr,
                            "lampo": True, "su": "chi_lancia", "gira": not vola, "vola": vola, "scoppio": scoppio,
                            "unico": True, "centro": nome == "vfx_stretta_ferrea" or
                            GIRO2["abilita"].get(nome[4:], ("", 0, ""))[2] == "corpo",
                            "sul_nemico": GIRO2["abilita"].get(nome[4:], ("", 0, ""))[2] == "nemico"})
    return {"pathway": pw, "effetti": effetti}


# --- oggetti ------------------------------------------------------------------------------------------------------
def oggetti():
    out, files = [], {}
    for f in sorted(glob.glob(os.path.join(DATA, "items", "*.json"))):
        for it in json.load(open(f, encoding="utf-8")).get("items", []):
            files[it["id"]] = os.path.join(ROOT, "assets", "icone", "oggetti", "propri", it["id"] + ".png")
            out.append({"id": it["id"], "nome": tr(it.get("name_i18n"), it.get("name", it["id"])),
                        "descrizione": tr(it.get("descrizione_i18n"), it.get("descrizione", "")),
                        "categoria": it.get("categoria"), "rarita": it.get("rarita"), "valore": it.get("valore"),
                        "tag": it.get("tag", []), "file": os.path.basename(f)[:-5]})
    atlante("oggetti", files)
    stati = {os.path.basename(f)[:-4]: f for f in glob.glob(os.path.join(ROOT, "assets", "icone", "stati", "*.png"))}
    atlante("stati", stati)
    st = {k: {"nome": tr(v.get("name_i18n"), k), "negativo": bool(v.get("negativo")), "descrizione": v.get("descrizione", "")}
          for k, v in senza_commenti(j("data", "status_effects.json")["statuses"]).items()}
    return out, st


# --- mondo --------------------------------------------------------------------------------------------------------
def mondo():
    m = j("assets", "world", "mondo.json")
    reg = {r["id"]: {"nome": tr(r.get("name_i18n"), r.get("name", r["id"])), "accesso": r.get("accesso"),
                     "gating": r.get("gating", [])} for r in j("data", "world", "regions.json")["regions"]}
    foto = {}
    fj = os.path.join(OUT, "foto", "foto.json")
    if os.path.isfile(fj):
        for x in json.load(open(fj, encoding="utf-8")):
            foto[f"{x['tipo']}:{x['id']}"] = "foto/" + x["file"]
    porte = {}
    for f in glob.glob(os.path.join(DATA, "world", "layouts", "*.json")):
        lay = json.load(open(f, encoding="utf-8"))
        for e in lay.get("edifici", []):
            porte.setdefault(e.get("villaggio") or lay["region_id"], []).append(e.get("interno_id"))
    interni = []
    for f in sorted(glob.glob(os.path.join(DATA, "world", "interni", "*.json"))):
        i = json.load(open(f, encoding="utf-8"))
        iid = os.path.basename(f)[:-5]
        interni.append({"id": iid, "nome": tr(i.get("name_i18n"), i.get("name", iid)),
                        "nemici": len(i.get("nemici", [])), "oggetti": len(i.get("oggetti", [])),
                        "forzieri": len(i.get("forzieri", [])), "npc": [n.get("npc_id", n.get("id")) for n in i.get("npc", [])],
                        "foto": foto.get("interno:" + iid)})
    edifici_per_villaggio = {}
    for x, y, w, h, tipo in m["edifici"]:
        vic = min(m["villaggi"].items(), key=lambda kv: (kv[1][0] - x) ** 2 + (kv[1][1] - y) ** 2)
        if (vic[1][0] - x) ** 2 + (vic[1][1] - y) ** 2 < 40 ** 2:
            edifici_per_villaggio.setdefault(vic[0], {}).setdefault(tipo, 0)
            edifici_per_villaggio[vic[0]][tipo] += 1
    return {"w": m["larghezza"], "h": m["altezza"], "partenza": m["partenza"], "regioni": reg,
            "riquadri": m["riquadri"], "mappa": mappa(m), "dettaglio": mappa_dettaglio(m),
            "sotto": {"mappa": mappa(m, sotto=True), "dettaglio": mappa_dettaglio(m, sotto=True)},
            "luoghi": [{"id": k, "x": v[0], "y": v[1], "foto": foto.get("luogo:" + k)} for k, v in m["luoghi"].items()],
            "villaggi": [{"id": k, "x": v[0], "y": v[1], "foto": foto.get("villaggio:" + k),
                          "edifici": edifici_per_villaggio.get(k, {}), "porte": porte.get(k, [])} for k, v in m["villaggi"].items()],
            "ingressi": [{"id": k, "x": v[0], "y": v[1], "verso": v[2]} for k, v in m["sottosuolo"]["ingressi"].items()],
            "boss_sotto": [{"id": k, "x": v[0], "y": v[1]} for k, v in m["sottosuolo"]["boss"].items()],
            "edifici": len(m["edifici"]), "oggetti_scena": len(m["oggetti"]), "interni": interni,
            "libro": sorted([{"id": k.split(":", 1)[1], "foto": v} for k, v in foto.items() if k.startswith(("libro:", "hud:"))],
                            key=lambda x: x["id"])}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--foto", action="store_true", help="rifa le foto dal gioco (Godot + Xvfb)")
    a = ap.parse_args()
    os.makedirs(IMG, exist_ok=True)
    open(os.path.join(ROOT, "build", ".gdignore"), "w").close()       # Godot non importa le immagini del sito
    if a.foto:
        os.makedirs(os.path.join(OUT, "foto"), exist_ok=True)
        pezzi, corse = ("luoghi", "villaggi", "interni", "libro"), []
        for p in pezzi:                                              # quattro giochi insieme, ognuno col suo salvataggio
            casa = dict(os.environ, XDG_DATA_HOME=os.path.join(OUT, "foto_dati_" + p))
            corse.append(subprocess.Popen(["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", os.environ.get("GODOT", "godot"),
                         "--display-driver", "x11", "--rendering-driver", "opengl3", "--path", ROOT, "--script",
                         "res://tests/manual/qa_dashboard_foto.gd", "--", os.path.join(OUT, "foto"), p], env=casa))
        assert all(c.wait() == 0 for c in corse), "una corsa delle foto e' andata male"
        tutte = [x for p in pezzi for x in json.load(open(os.path.join(OUT, "foto", f"foto_{p}.json"), encoding="utf-8"))]
        json.dump(tutte, open(os.path.join(OUT, "foto", "foto.json"), "w", encoding="utf-8"), ensure_ascii=False)
        for p in pezzi:
            os.remove(os.path.join(OUT, "foto", f"foto_{p}.json"))
            shutil.rmtree(os.path.join(OUT, "foto_dati_" + p), ignore_errors=True)
    dati = {"generato": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "commit": git("rev-parse", "--short", "HEAD").strip(), "ramo": git("rev-parse", "--abbrev-ref", "HEAD").strip()}
    dati["avanzamento"] = avanzamento()
    dati["nemici"], dati["boss"] = nemici()
    dati["personaggi"] = personaggi()
    dati["storia"] = storia()
    dati["tecniche"] = tecniche()
    CASA_DI.update({f"edificio_{n['id']}": "Casa di " + tr(f"lore.npc.{n['id'][4:]}.nome", n["id"]) for n in j("data", "npc", "roster.json")["npcs"]})
    dati["edifici_prova"] = edifici_prova()
    dati["fogli_citta"] = fogli()
    dati["fogli_icone"] = fogli_icone()
    dati["notti"] = notti()
    dati["giro2"] = giro2()
    dati["versioni"] = versioni()
    dati["domande"] = json.load(open(os.path.join(ROOT, "tools", "dashboard", "domande.json"), encoding="utf-8"))
    dati["combattimento"] = senza_commenti(json.load(open(os.path.join(DATA, "balance.json"), encoding="utf-8"))["combattimento"])
    dati["oggetti"], dati["stati"] = oggetti()
    dati["mondo"] = mondo()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import info
    dati["info"] = info.costruisci(dati, tr)
    for pw in dati["tecniche"]["pathway"]:                     # la frase precisa va anche sulla carta e nella prova
        for sq in pw["sequenze"]:
            for ab in sq["abilita"]:
                ab["cosa"] = [info.spiega(p) for p in ab.pop("_prim")]
    dati["previsti"] = json.load(open(os.path.join(ROOT, "tools", "dashboard", "previsti.json"), encoding="utf-8"))["voci"]
    dati["figure"] = FIGURE
    dati["atlanti"] = ATLANTI
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from accenti import correggi

    def accenti(o):                                          # "c'e'" -> "c'è" in tutto quello che si legge sul sito
        return {k: accenti(v) for k, v in o.items()} if isinstance(o, dict) else [accenti(x) for x in o] if isinstance(o, list) else correggi(o) if isinstance(o, str) else o
    dati = accenti(dati)
    with open(os.path.join(OUT, "dati.json"), "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, separators=(",", ":"))
    shutil.copy(os.path.join(ROOT, "tools", "dashboard", "pagina.html"), os.path.join(OUT, "index.html"))
    for f in IN_CORSO:
        f.result()
    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print(f"build/dashboard: {len(FIGURE)} figure, {len(ATLANTI)} atlanti, {n} file, "
          f"dati.json {os.path.getsize(os.path.join(OUT, 'dati.json')) // 1024} KB")


if __name__ == "__main__":
    main()
