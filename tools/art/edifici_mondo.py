#!/usr/bin/env python3
"""Gli edifici del mondo nello stile a griglia (US-8C12, US-8C14): monumenti approvati al loro luogo, una casa per ogni personaggio, e
al posto di ogni edificio anonimo uno diverso (griglia/citta.py). La mappa approvata non cambia: strade, piazze e isolati sono gli
stessi; si parte da quello che esce dal generatore (arte/mondo/edifici_base.json, scritto da esporta_mondo.py --edifici).

    python tools/art/edifici_mondo.py        # assets/world/<tema>/oggetti/edificio_*.png, mondo.json, blocchi.png (~1 minuto)
    python tools/art/edifici_mondo.py --dati # solo mondo.json e blocchi.png (i disegni ci sono gia')

Rilanciabile: stessi dati, stessi file. Un lotto largo si divide in piu' case; un lotto piu' fondo del suo disegno lascia libera la
striscia dietro. I disegni sono a 64 px per casella (il doppio del mondo): "scala" 0.5 in mondo.json "sprite".
"""
import glob
import hashlib
import json
import math
import os
import sys
from collections import deque
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "assets", "world")
DATI = os.path.join(ROOT, "data", "world", "edifici_mondo.json")
SCENE = os.path.join(ROOT, "data", "world", "scene.json")
BASE = os.path.join(ROOT, "arte", "mondo", "edifici_base.json")
PIENO = 128                                       # esporta_mondo.DISLIVELLO: il sedime di un edificio (in volo ci si passa)
LARGHEZZA = {"magazzino": 5, "palazzo": 5, "casale": 6, "fienile": 6}      # oltre, il lotto si divide (gli altri: 4)


def cupo(im):
    """I colori della modalita' cupa (forge3d/tema.py), tranne le luci accese, che al buio si vedono di piu'."""
    from forge3d import tema
    a = np.array(im)
    fuori = a.copy()
    for da, nuovo in tema.CUPO.items():
        if da in ("#fee761", "#feae34"):
            continue
        q = tuple(int(da[i:i + 2], 16) for i in (1, 3, 5))
        fuori[(a[..., :3] == q).all(-1), :3] = tuple(int(nuovo[i:i + 2], 16) for i in (1, 3, 5))
    return Image.fromarray(fuori)


def salva(im, path):
    """PNG a tavolozza (pochi colori): un quarto del peso, stessi pixel."""
    a = np.array(im)
    a[a[..., 3] == 0] = 0
    im = Image.fromarray(a)
    p = im.quantize(colors=256, method=Image.FASTOCTREE, dither=Image.NONE)
    if (np.array(p.convert("RGBA")) != a).any():                 # non ci sta esatto: resta com'e'
        p = im
    p.save(path, optimize=True)


# i monumenti (griglia/edifici.py) non sanno quali finestre sono accese: lo dicono i dati, in pixel del disegno. Chi non c'e' e' buio
LUCI_MONUMENTI = {m["disegno"]: m["luci"] for m in json.load(open(DATI, encoding="utf-8"))["monumenti"] if "luci" in m}


def _disegna(v):
    """(chiave, voce) -> scrive i due temi e rende l'ancora e l'altezza in caselle del disegno."""
    chiave, (gen, arg) = v
    if gen == "scena":
        from griglia.scena import disegna
        im, ax, ay = disegna(arg.removesuffix("_b"))
        if arg.endswith("_b"):                                # la versione specchiata, per le cose sparse
            im, ax = im.transpose(Image.FLIP_LEFT_RIGHT), im.width - ax
        for t in ("luminoso", "cupo"):
            salva(cupo(im) if t == "cupo" else im, os.path.join(OUT, t, "oggetti", chiave + ".png"))
        return chiave, {"ax": int(ax), "ay": int(ay), "scala": 0.5}
    if gen == "npc":
        from griglia.case import CASE
        im, m = CASE[arg](), 26
    elif gen == "monumento":
        from griglia.edifici import EDIFICI
        im, m = EDIFICI[arg](), 8
    else:
        from griglia.citta import edificio
        im, m = edificio(*arg), 26
    ax, ay = im.width // 2, im.height - m
    meta = {"ax": ax, "ay": ay, "scala": 0.5}
    if chiave.startswith("edificio_"):                           # US-8B27: dove sono le luci, in unita' dalla base: [x, su]
        luci = []
        for x, y in im.info.get("accese", LUCI_MONUMENTI.get(chiave[9:], [])):                           # due luci attaccate si sommano e abbagliano: una basta
            q = (round((x - ax) / 2), round((ay - y) / 2))
            if all((q[0] - z[0]) ** 2 + (q[1] - z[1]) ** 2 > 20 ** 2 for z in luci):
                luci.append(q)
        meta["luci"] = luci
    for t in ("luminoso", "cupo"):
        salva(cupo(im) if t == "cupo" else im, os.path.join(OUT, t, "oggetti", chiave + ".png"))
    return chiave, meta


def _sedime(b, e, v):
    b[e[1]:e[1] + e[3], e[0]:e[0] + e[2]] = v


def ritocca_blocchi(b, dati):
    """Le collisioni di un blocchi.png appena rifatto dal generatore: via i sedimi di partenza, dentro quelli veri."""
    for e in json.load(open(BASE))["edifici"]:
        _sedime(b, e, 0)
    for e in dati["edifici"]:
        _sedime(b, e, PIENO)
    for x, y, w in dati.get("scene", []):
        b[y, x:x + w] = PIENO
    return b


def _dado(*v):
    return int(hashlib.md5(",".join(map(str, v)).encode()).hexdigest(), 16)


def dividi(e):
    """Un lotto largo -> piu' case accostate, di larghezze un po' diverse."""
    x, y, w, h, tipo = e[:5]
    mas = LARGHEZZA.get(tipo, 4)
    if w <= mas:
        return [[x, y, w, h, tipo]]
    n = -(-w // mas)
    larg = [w // n + (1 if i < w % n else 0) for i in range(n)]
    if _dado(x, y) % 2:
        larg.reverse()
    out = []
    for q in larg:
        out.append([x, y, q, h, tipo])
        x += q
    return out


def raggiungibili(b, da):
    """Le caselle libere a cui si arriva a piedi da `da` (4 vicini)."""
    visto = np.zeros(b.shape, bool)
    visto[da[1], da[0]] = True
    coda = deque([tuple(da)])
    H, W = b.shape
    libero = (b == 0)
    while coda:
        x, y = coda.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < W and 0 <= ny < H and libero[ny, nx] and not visto[ny, nx]:
                visto[ny, nx] = True
                coda.append((nx, ny))
    return visto


def scene(b, luoghi, soglie, tetti=()):
    """Le cose di data/world/scene.json: [(chiave, x, y, larghezza, blocca, piatta)], con x, y la casella in basso a sinistra. Una
    cosa fissa fuori posto e' un errore; quelle sparse cercano un posto libero, mai sopra un'altra."""
    from griglia.scena import PIATTI, SCENA
    out, fuori = [], []
    occ = np.zeros(b.shape, bool)
    doc = json.load(open(SCENE))
    for x, y, w, h in doc["arene"]:                              # le radure dei boss e dei varchi restano libere
        occ[y - 2:y + h + 2, x - 2:x + w + 2] = True
    for x, y, w, h in tetti:                                     # dietro una casa non si vedrebbe niente (o solo la sua luce)
        occ[max(y, 0):y + h, x:x + w] = True
    for x, y in soglie:
        occ[y:y + 4, x] = True

    def sta(nome, x, y):
        w = SCENA[nome][1][0]
        return (0 < y < b.shape[0] - 2 and 0 < x < b.shape[1] - w and not b[y, x:x + w].any() and not occ[y, x:x + w].any()
                and not (b[y + 1:y + 3, x:x + w] == 255).any())      # ne' sul filo dell'acqua ne' dietro un tetto

    def metti(nome, x, y, spec=False):
        (w, _), blocca = SCENA[nome][1:]
        out.append(("scena_" + nome + ("_b" if spec else ""), x, y, w, blocca, nome in PIATTI))
        occ[y, x:x + w] = True

    vicine = sorted(((x, y) for x in range(-5, 6) for y in range(-5, 6)), key=lambda q: (q[0] ** 2 + q[1] ** 2, q))
    for v in doc["luoghi"]:
        cx, cy = luoghi[v["luogo"]][:2]
        for nome, dx, dy in v.get("cose", []):
            posto = next(((cx + dx + i, cy + dy + j) for i, j in vicine if sta(nome, cx + dx + i, cy + dy + j)), None)
            if posto is None:
                fuori.append(f"{v['luogo']}: {nome}")
            else:
                metti(nome, *posto)
        s = v.get("sparsi")
        if s:
            r = np.random.RandomState(s["seme"])
            for nome, n in s["quanti"].items():
                fatte = 0
                for _ in range(4000):
                    a, q = r.rand() * 2 * np.pi, np.sqrt(r.rand())
                    x, y = int(cx + np.cos(a) * q * s["raggio"][0]), int(cy + np.sin(a) * q * s["raggio"][1])
                    if fatte < n and sta(nome, x, y) and not occ[y - 1:y + 2, x - 1:x + SCENA[nome][1][0] + 1].any():
                        metti(nome, x, y, r.rand() < 0.5)
                        fatte += 1
    assert not fuori, "data/world/scene.json, cose fisse senza posto entro 5 caselle: " + ", ".join(fuori)
    return out


def alberi_davanti(dati):
    """Gli alberi con la chioma davanti a una porta o a una cosa di scena (US-8C35): si tolgono, un albero non occupa la sua
    casella. Per le cose di scena conta chi ne copre piu' di un venticinquesimo."""
    T = dati["tile"]
    per_x, alfa, via = {}, {}, set()
    for o in dati["oggetti"]:
        if o[0].startswith("tree"):
            per_x.setdefault(int(o[1]) // 8, []).append(o)

    def forma(k):                                             # la sagoma in unita' del mondo, e la sua ancora
        if k not in alfa:
            im, s = Image.open(os.path.join(OUT, "luminoso", "oggetti", k + ".png")).convert("RGBA"), dati["sprite"][k]
            q = s.get("scala", 1.0)
            a = np.array(im.resize((max(1, round(im.width * q)), max(1, round(im.height * q))), Image.NEAREST))[..., 3] > 127
            alfa[k] = (a, round(s["ax"] * q), round(s["ay"] * q))
        return alfa[k]

    def coperti(maschera, x0, y0, riga, x, quanti):           # maschera: i pixel da tenere in vista, dall'angolo x0, y0
        for k in range(int(x / T) // 8 - 1, int(x / T) // 8 + 2):
            for o in per_x.get(k, []):
                if tuple(o) in via or not riga < o[2] * T < riga + 7 * T:
                    continue
                a, ax, ay = forma(o[0])
                dx, dy = round(o[1] * T) - ax - x0, round(o[2] * T) - ay - y0
                r = slice(max(dy, 0), max(min(dy + a.shape[0], maschera.shape[0]), 0)), slice(max(dx, 0), max(min(dx + a.shape[1], maschera.shape[1]), 0))
                q = slice(max(-dy, 0), max(-dy, 0) + maschera[r].shape[0]), slice(max(-dx, 0), max(-dx, 0) + maschera[r].shape[1])
                if (maschera[r] & a[q]).sum() > quanti:
                    via.add(tuple(o))

    for x, y, w, h, *_ in dati["edifici"]:                    # chi sta sulla soglia: una casella larga e mezza alta
        px, py = round((x + w // 2 + 0.5) * T), round((y + h + 0.5) * T)
        coperti(np.ones((T + 4, 16), bool), px - 8, py - 28, py, px, 0)
    porte = len(via)
    for k, x, y in dati["oggetti"]:
        if k.startswith("scena_"):
            a, ax, ay = forma(k)
            coperti(a, round(x * T) - ax, round(y * T) - ay, y * T, x * T, a.sum() * 0.04)
    dati["oggetti"] = [o for o in dati["oggetti"] if tuple(o) not in via]
    print(f"  alberi tolti: {porte} da davanti a una porta, {len(via) - porte} da davanti alle cose di scena")


def posa(disegni=True):
    path = os.path.join(OUT, "mondo.json")
    dati, piano = json.load(open(path)), json.load(open(DATI))
    b = np.array(Image.open(os.path.join(OUT, "blocchi.png")))
    base = json.load(open(BASE))["edifici"]
    for e in dati["edifici"]:                               # si riparte da quello del generatore
        _sedime(b, e, 255 if e[4] == "monumento_acqua" else 0)
    for x, y, w in dati.get("scene", []):
        b[y, x:x + w] = 0
    for e in base:
        _sedime(b, e, PIENO)
    prima = raggiungibili(b, dati["partenza"])
    luoghi = {**dati["villaggi"], **dati["luoghi"]}
    lotti = [q for e in base for q in dividi(e)]
    casa_di = np.full(b.shape, -1, int)                      # quale lotto sta in ogni casella
    for i, e in enumerate(lotti):
        _sedime(casa_di, e, i)
    tolti, voci, chiavi = set(), [], []                      # voci: [x, y, w, h, tipo]; chiavi: il disegno di ognuna
    monumenti, case_npc = {}, {}

    def soglia_libera(x, y, w, senza=()):
        for dy in range(4):
            i = casa_di[y + dy, x + w // 2]
            if b[y + dy, x + w // 2] and not (i >= 0 and i in senza):
                return False
        return True

    for m in piano["monumenti"]:
        (cx, cy), (w, h) = luoghi[m["luogo"]][:2], m["misura"]
        meglio = None
        for y in range(cy - 16, cy + 17):
            for x in range(cx - 18, cx + 19):
                area = (slice(y, y + h), slice(x, x + w))
                if x < 1 or y < 1 or b[area].shape != (h, w):
                    continue
                ids = set(np.unique(casa_di[area]).tolist()) - {-1}
                if m.get("acqua"):                             # il faro sta sullo scoglio, con la porta sul molo
                    if ids or (b[area] != 255).any() or b[y + h, x + w // 2] or b[y + h, x:x + w].any():
                        continue
                elif ids & tolti or (b[area][casa_di[area] < 0] != 0).any():
                    continue
                vuote = int((casa_di[area] < 0).sum())
                if not m.get("acqua") and (not m.get("libero") and vuote > w * h * 0.15 or not soglia_libera(x, y + h, w, ids)):
                    continue
                costo = np.hypot(x + w / 2 - cx, y + h + 1 - cy) + 1.4 * len(ids) + 0.3 * vuote
                if meglio is None or costo < meglio[0]:
                    meglio = (costo, x, y, ids)
        assert meglio, f"nessun posto per {m['disegno']} a {m['luogo']}"
        _, x, y, ids = meglio
        tolti |= ids
        for i in ids:
            _sedime(b, lotti[i], 0)
        e = [x, y, w, h, "monumento_acqua" if m.get("acqua") else "monumento"]
        _sedime(b, e, PIENO)
        _sedime(casa_di, e, 10 ** 6 + len(voci))              # il suo posto non si tocca piu'
        tolti.add(10 ** 6 + len(voci))
        monumenti[m["disegno"]] = {"i": len(voci)}
        voci.append(e)
        chiavi.append(("edificio_" + m["disegno"], ("monumento", m["disegno"])))
        print(f"  {m['disegno']}: {e} (via {len(ids)} edifici)")

    for v in piano["case"]:
        (cx, cy), lw = luoghi[v["luogo"]][:2], v["larghezza"]
        meglio = None
        for i, e in enumerate(lotti):
            if i in tolti or e[2] < lw or e[3] < 2 or not soglia_libera(e[0] + (e[2] - lw) // 2, e[1] + e[3], lw):
                continue
            costo = np.hypot(e[0] + e[2] / 2 - cx, e[1] + e[3] - cy) + 5 * (e[2] - lw) + 2 * (e[3] - 2)
            if meglio is None or costo < meglio[0]:
                meglio = (costo, i)
        assert meglio, f"nessun edificio per {v['npc']} vicino a {v['luogo']}"
        i = meglio[1]
        e = lotti[i]
        tolti.add(i)
        nuovo = [e[0] + (e[2] - lw) // 2, e[1] + e[3] - 2, lw, 2, "casa_npc"]
        _sedime(b, e, 0)
        _sedime(b, nuovo, PIENO)
        case_npc[v["npc"]] = {"i": len(voci)}
        voci.append(nuovo)
        chiavi.append(("edificio_" + v["npc"], ("npc", v["npc"][4:])))
        if v.get("partenza"):                                 # la partita comincia davanti alla sua porta (US-8C35)
            dati["partenza"] = [nuovo[0] + lw // 2, nuovo[1] + 3]
        print(f"  {v['npc']}: {nuovo}")

    ax, ay = luoghi[piano["antico"]["luogo"]][:2]
    usati = {}
    for i, e in enumerate(lotti):
        if i in tolti:
            continue
        x, y, w, h, tipo = e
        if tipo == "palazzo" and np.hypot(x + w / 2 - ax, y + h - ay) < piano["antico"]["raggio"]:
            tipo = "antica"
        seme = _dado("casa", x, y) % 9973
        if tipo == "bottega":                                 # i mestieri a giro: niente due panettieri vicini
            seme = seme - seme % 14 + usati.setdefault("bottega", 0) % 14
            usati["bottega"] += 5
        voci.append([x, y, w, h, tipo])
        chiavi.append((f"edificio_{tipo}_{x}_{y}", ("citta", (tipo, w, h, seme))))

    if disegni:
        for t in ("luminoso", "cupo"):
            for f in glob.glob(os.path.join(OUT, t, "oggetti", "edificio_*.png")) + glob.glob(os.path.join(OUT, t, "oggetti", "scena_*.png")):
                os.remove(f)
        from griglia.scena import SCENA
        sparse = {n for v in json.load(open(SCENE))["luoghi"] for n in v.get("sparsi", {}).get("quanti", {})}
        with ProcessPoolExecutor() as p:
            sprite = dict(p.map(_disegna, chiavi + [("scena_" + n, ("scena", n)) for n in (*SCENA, *(n + "_b" for n in sorted(sparse)))], chunksize=4))
    else:
        sprite = {k: v for k, v in dati["sprite"].items() if k.startswith("scena_")}
        sprite.update({k: dati["sprite"][k] for k, _ in chiavi})
    for e, (k, (gen, _)) in zip(voci, chiavi):                 # un lotto piu' fondo del disegno: la striscia dietro si libera
        if gen == "citta":
            alte = max(2, int(sprite[k]["ay"] / 64))
            if e[3] > alte:
                _sedime(b, e, 0)
                e[1], e[3] = e[1] + e[3] - alte, alte
                _sedime(b, e, PIENO)
    ingressi = [(i[0] + q, i[1] - 1) for i in dati.get("sottosuolo", {}).get("ingressi", {}).values() for q in (-1, 0, 1)]
    cose = scene(b, luoghi, [(e[0] + e[2] // 2 + q, e[1] + e[3]) for e in voci for q in (-1, 0, 1)] + ingressi,   # davanti alle porte, niente
                 [(e[0], e[1] + e[3] - math.ceil(sprite[k]["ay"] / 64), e[2], math.ceil(sprite[k]["ay"] / 64)) for e, (k, _) in zip(voci, chiavi)])
    libero = b.copy()
    for _ in range(12):                                          # chi chiude un passaggio non si posa
        b = libero.copy()
        for _, x, y, w, blocca, _ in cose:
            if blocca:
                b[y, x:x + w] = PIENO
        dopo = raggiungibili(b, dati["partenza"])
        chiuse = np.argwhere(prima & ~dopo & (b == 0))
        via = [c for c in cose if c[4] and any(c[1] - 2 <= x <= c[1] + c[3] + 1 and abs(y - c[2]) <= 2 for y, x in chiuse)]
        if not via:
            break
        print("  chiudevano un passaggio, tolti:", ", ".join(f"{c[0][6:]} ({c[1]}, {c[2]})" for c in via))
        cose = [c for c in cose if c not in via]
    perse = prima & (b == 0) & ~dopo
    assert not perse.any(), f"{int(perse.sum())} caselle non si raggiungono piu', per esempio {np.argwhere(perse)[:3][:, ::-1].tolist()}"

    dentro = np.zeros(b.shape, bool)
    for e in voci:
        _sedime(dentro, [e[0], e[1], e[2], e[3] + 1], True)
    for _, x, y, w, _, _ in cose:
        dentro[y - 1:y + 1, x:x + w] = True
    dati["oggetti"] = [o for o in dati["oggetti"] if not o[0].startswith(("edificio_", "scena_"))
                       and not dentro[min(int(o[2]), b.shape[0] - 1), min(int(o[1]), b.shape[1] - 1)]]
    dati["oggetti"] += [[k, e[0] + e[2] / 2, e[1] + e[3]] for e, (k, _) in zip(voci, chiavi)]
    sposta = json.load(open(SCENE)).get("sposta", {})
    dati["oggetti"] = [[o[0], *sposta.get(o[0], o[1:])] for o in dati["oggetti"]]
    dati["oggetti"] += [[k, x + w / 2, y + (0.02 if piatta else 0.98)] for k, x, y, w, _, piatta in cose]
    dati["scene"] = [[x, y, w] for _, x, y, w, blocca, _ in cose if blocca]      # le caselle che occupano (per rifare i blocchi)
    dati["sprite"] = {k: v for k, v in dati["sprite"].items() if not k.startswith(("edificio_", "scena_"))}
    dati["sprite"].update(sprite)
    dati["edifici"], dati["case_npc"], dati["monumenti"] = voci, case_npc, monumenti
    alberi_davanti(dati)
    with open(path, "w") as f:
        json.dump(dati, f, separators=(",", ":"))
    Image.fromarray(b).save(os.path.join(OUT, "blocchi.png"))
    print(f"  {len(voci)} edifici: {len(monumenti)} monumenti, {len(case_npc)} case dei personaggi, "
          f"{len(voci) - len(monumenti) - len(case_npc)} diversi")


if __name__ == "__main__":
    posa("--dati" not in sys.argv)
