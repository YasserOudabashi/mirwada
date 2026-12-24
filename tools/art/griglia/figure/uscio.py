"""La Belva dei Moli (mini-boss del porto), a griglia, cella 160: si chiama Uscio, ed era il cane del Portinaio, l'uomo che
conosceva ogni porta. Gli disse di aspettare sul molo, e lui ha aspettato cosi' tanto che la catena si e' arrugginita e lui
e' diventato grande quanto la nostalgia. Un mastino enorme e spelacchiato, color sabbia sporca a chiazze, un orecchio dritto e
uno piegato, il muso grigio dei cani vecchi; al collo il battente di una porta con la medaglietta, e la catena spezzata che
si trascina dietro il pezzo di molo a cui era legato. Gioca al riporto con te, si scrolla il mare di dosso, si rincorre la
coda, e quando ulula sta un momento zitto ad ascoltare se qualcuno risponde. Quando cade, si accuccia. Pose sue.
"""
import sys

import numpy as np

from . import _bestia, belva_dei_moli as piccola
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True             # boss_belva_dei_moli_<anim>.png (US-1517)
CELLA, PIEDI = 160, 50
K = 2.25                     # quanto e' piu' grande della belva piccola: le sue pose si riusano in scala
CORPO = Quadrupede(lungo=33.0, largo=8.0, zampa=(13.0, 12.5), collo=9.0, piedi_pari=True)
R = {"manto": Rampa("brown_d", "brown", "tan"), "manto_scuro": Rampa("brown_dd", "brown_d", "brown"), "chiaro": Rampa("brown", "tan", "cream"),
     "chiazze": Rampa("ink", "brown_dd", "brown_d"), "muso": Rampa("slate", "grey", "grey_l"), "zampa": Rampa("brown_dd", "brown_d", "brown"),
     "ferro": Rampa("brown_dd", "rust", "orange_d"), "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"), "legno": Rampa("ink", "brown_dd", "brown_d"),
     "lingua": Rampa("red_d", "red", "pink"), "denti": Rampa("tan", "cream", "white"), "sangue": Rampa("red_d", "red_d", "red"),
     "acqua": Rampa("blue_d", "blue", "cyan"), "terra": Rampa("brown_dd", "brown_d", "brown"), "aria": Rampa("grey_l", "cream", "white")}


def scala(p):
    """Una posa della belva piccola portata alla misura di Uscio (gli angoli restano, le distanze crescono)."""
    q = dict(p)
    for k in ("avanti", "volo", "arco", "bob", "bruca_z"):
        if q.get(k):
            q[k] = q[k] * K
    if q.get("per_vista"):
        q["per_vista"] = {d: scala(x) for d, x in q["per_vista"].items()}
    return q


def _tutte(an):
    return {**an, "chiavi": [(t, scala(p)) for t, p in an["chiavi"]]}


def _testa(tela, v, g, posa):
    lato = {"left": -1, "right": 1}.get(v.dir, 0)
    x, y = v.xy(g["testa"])
    apre = posa.get("bocca") or 0
    morto = posa.get("senza_luna")
    if lato:
        segmento(tela, v.xy(g["spalle"]), (x, y + 2), 11.0, 9.0, R["manto"], "collo", uniti=("corpo",))
        gira = np.radians((posa.get("testa") or (0, 0))[0]) * 0.7
        P2 = lambda a, b: (x + lato * (a * np.cos(gira) + b * np.sin(gira) * 0.4), y + a * np.sin(gira) + b)
        segmento(tela, P2(-2, -1), P2(5, -1), 11.5, 10.0, R["manto"], "testa", uniti=("collo",))
        segmento(tela, P2(12, 5 + 4 * apre), P2(24, 6 + 5 * apre), 3.6, 2.8, R["manto_scuro"], "mandibola")
        if apre:
            segmento(tela, P2(14, 3 + 2 * apre), P2(25, 4 + 3 * apre), 2.4, 2.0, R["lingua"], "lingua")
        segmento(tela, P2(10, 0), P2(24, 1), 6.4, 5.0, R["muso"], "muso")
        segmento(tela, P2(27, -2), P2(28, -1), 2.8, 2.6, None, "naso", colore_fisso=colore("ink"))
        for i in range(3):
            segmento(tela, P2(15 + i * 4, 5), P2(15.5 + i * 4, 8 + (i == 2) * 2), 1.2, 0.4, R["denti"], f"dente{i}")
        o = P2(7, -5)
        segmento(tela, o, o, 2.2, 2.0, None, "occhio", separa=False, colore_fisso=colore("ink"))
        segmento(tela, (o[0] + lato * 0.6, o[1]), (o[0] + lato * 0.6, o[1]), 1.2, 1.2, None, "occhio", separa=False,
                 colore_fisso=colore("slate" if morto else "white" if posa.get("lampo_occhi") else "yellow"))
        segmento(tela, P2(3, -9), P2(10, -8.5), 1.4, 1.2, R["manto_scuro"], "ciglio")
        segmento(tela, P2(-5, -9), P2(-9, -20), 4.4, 1.4, R["manto_scuro"], "orecchio")
        segmento(tela, P2(-1, -10), P2(-1, -14), 3.4, 3.0, R["manto"], "orecchio2")
        segmento(tela, P2(-1, -14), P2(6, -10), 3.0, 1.2, R["manto"], "orecchio2", uniti=("orecchio2",))
    else:
        segmento(tela, v.xy(g["spalle"]), (x, y + 2), 12.0, 10.0, R["manto"], "collo", uniti=("corpo",))
        segmento(tela, (x - 3, y), (x + 3, y), 12.0, 12.0, R["manto"], "testa")
        segmento(tela, (x - 11, y - 8), (x - 16, y - 20), 4.6, 1.4, R["manto_scuro"], "orecchio")
        segmento(tela, (x + 10, y - 9), (x + 13, y - 14), 3.8, 3.4, R["manto_scuro"], "orecchio2")
        segmento(tela, (x + 13, y - 14), (x + 20, y - 7), 3.4, 1.4, R["manto_scuro"], "orecchio2", uniti=("orecchio2",))
        if v.dir == "up":
            segmento(tela, (x - 4, y - 5), (x + 5, y - 3), 4.0, 3.4, R["chiazze"], "chiazzat", separa=False)
            return
        ty = np.sin(np.radians((posa.get("testa") or (0, 0))[1])) * 5
        if apre:
            segmento(tela, (x - 5 + ty, y + 13), (x + 5 + ty, y + 13), 5.0, 5.0, None, "gola", colore_fisso=colore("red_d"))
            segmento(tela, (x + ty, y + 13), (x + 1 + ty, y + 19), 3.0, 2.4, R["lingua"], "lingua")
        segmento(tela, (x - 4 + ty, y + 6), (x + 4 + ty, y + 6), 7.0, 7.0, R["muso"], "muso")
        segmento(tela, (x - 2 + ty, y + 2), (x + 2 + ty, y + 2), 2.4, 2.4, None, "naso", colore_fisso=colore("ink"))
        for dx in (-7, -3, 3, 7):
            segmento(tela, (x + dx + ty, y + 11), (x + dx + ty, y + 14 + (abs(dx) == 7) * 2), 1.2, 0.4, R["denti"], f"dente{dx}")
        for s in (-1, 1):
            segmento(tela, (x + s * 6 + ty * 0.6, y - 3), (x + s * 6 + ty * 0.6, y - 3), 2.4, 2.2, None, f"occhio{s}", separa=False, colore_fisso=colore("ink"))
            segmento(tela, (x + s * 6 + ty * 0.6, y - 3), (x + s * 6 + ty * 0.6, y - 3), 1.3, 1.3, None, f"occhio{s}", separa=False,
                     colore_fisso=colore("slate" if morto else "white" if posa.get("lampo_occhi") else "yellow"))
            segmento(tela, (x + s * 3 + ty * 0.6, y - 8), (x + s * 9 + ty * 0.6, y - 6), 1.4, 1.2, R["manto_scuro"], f"ciglio{s}")


def _collare(tela, v, g, posa):
    """Il collare: il battente d'ottone di una porta, la medaglietta, e la catena rotta fino al pezzo di molo."""
    c = np.array(v.xy(g["collo"] * 0.55 + g["testa"] * 0.45)) + np.array([0, 8])
    lato = {"left": -1, "right": 1}.get(v.dir, 0)
    w = 11 if lato == 0 else 8
    segmento(tela, (c[0] - w, c[1] - 1), (c[0] + w, c[1] + 1), 2.4, 2.4, R["ferro"], "collare")
    if v.dir != "up":
        for i in range(8):                             # il battente ad anello
            a = i * np.pi / 4
            q = (c[0] + lato * 3 + np.cos(a) * 4.4, c[1] + 7 + np.sin(a) * 4.4)
            segmento(tela, q, q, 1.6, 1.6, R["ottone"], "battente", uniti=("battente",))
        segmento(tela, (c[0] + lato * 3, c[1] + 3), (c[0] + lato * 3, c[1] + 3), 2.4, 2.4, R["ottone"], "battente", uniti=("battente",))
        segmento(tela, (c[0] + lato * 3 + 7, c[1] + 5), (c[0] + lato * 3 + 8, c[1] + 8), 2.4, 2.4, R["muso"], "medaglia")


def _catena(tela, v, g, posa):
    """Il pezzo di molo che si trascina: tre assi e una bitta, in fondo alla catena (`molo` = (dx, dy, alto))."""
    def f():
        dx, dy, dz = posa.get("molo") or (-14, -40, 0)
        a = v.xy(g["collo"] * np.array([1, 1, 0.55]))
        m = v.xy(np.array([dx, g["anche"][1] * 0.5 + dy, dz]))
        m = (min(max(m[0], 22), tela.w - 22), min(max(m[1], 30), tela.h - 10))
        n = 13
        for i in range(n):
            t = i / (n - 1)
            q = (a[0] + (m[0] - a[0]) * t, a[1] + (m[1] - a[1]) * t + np.sin(t * np.pi) * (8 if not dz else 1))
            q = (q[0], min(q[1], v.piedi + 6))
            segmento(tela, q, (q[0] + 2, q[1]), 1.7 if i % 2 else 1.1, 1.7 if i % 2 else 1.1, R["ferro"], f"anello{i}")
        for i in range(3):
            segmento(tela, (m[0] - 13, m[1] - 4 + i * 4), (m[0] + 13 - i * 3, m[1] - 5 + i * 4), 2.2, 2.0, R["legno"], f"asse{i}", tappi=False)
        segmento(tela, (m[0], m[1] - 3), (m[0], m[1] - 10), 3.4, 4.2, R["ferro"], "bitta")
    return (-60 if v.dir != "up" else 40, -2, f)


def _gocce(tela, v, g, posa):
    k = posa.get("scrolla") or 0

    def f():
        c = v.xy((g["anche"] + g["spalle"]) / 2)
        for i in range(14 if k else 0):
            a = i * 2 * np.pi / 14 + k
            r = 22 + 24 * k + (i % 3) * 5
            q = (c[0] + np.cos(a) * r, c[1] + np.sin(a) * r * 0.8)
            segmento(tela, q, (q[0] + np.cos(a) * 5, q[1] + np.sin(a) * 4), 1.9, 0.6, R["acqua"], f"goccia{i}")
        for i in range(3 if posa.get("ulula") else 0):  # il fiato dell'ululato
            x, y = v.xy(g["testa"])
            for s in (-1, 1):
                r = 12 + i * 6
                segmento(tela, (x + s * r * 0.5, y - 16 - i * 7), (x + s * r * 0.9, y - 13 - i * 7), 1.4, 0.6, R["aria"], f"fiato{i}{s}")
    return (90, 6, f)


def _turbine(tela, v, posa):
    """Si rincorre la coda: un vortice di pelo, zampe, denti e catena (`gira` in giri)."""
    t = posa["gira"] * 2 * np.pi
    cx, cy = v.cx, v.piedi - 26
    for i in range(12):                                # la catena che gli fa da frusta attorno
        a = t + 2.4 + i * 0.16
        q = (cx + np.cos(a) * (30 + i * 2.4), cy + 10 + np.sin(a) * (14 + i * 1.1))
        segmento(tela, q, q, 1.8 if i % 2 else 1.2, 1.8 if i % 2 else 1.2, R["ferro"], f"anello{i}")
    segmento(tela, (cx + np.cos(t + 4.4) * 57 - 6, cy + 10 + np.sin(t + 4.4) * 27), (cx + np.cos(t + 4.4) * 57 + 6, cy + 10 + np.sin(t + 4.4) * 27), 3.2, 3.0, R["legno"], "asse")
    for i in range(10):                                # il corpo ad arco, piu' grosso alle spalle
        a = t - i * 0.42
        q = (cx + np.cos(a) * 19, cy + np.sin(a) * 9 + 3)
        r = (12, 13, 13, 12, 11, 10, 9, 6, 4, 2.4)[i]
        segmento(tela, q, q, r, r, R["manto"] if i % 4 else R["chiazze"], "corpo", uniti=("corpo",))
    a = t + 0.5
    h = (cx + np.cos(a) * 24, cy + np.sin(a) * 11 - 2)
    d = (-np.sin(a), np.cos(a) * 0.6)
    segmento(tela, h, (h[0] + d[0] * 6, h[1] + d[1] * 6), 9.5, 8.0, R["manto"], "testa")
    segmento(tela, (h[0] + d[0] * 8, h[1] + d[1] * 8 + 1), (h[0] + d[0] * 17, h[1] + d[1] * 17 + 2), 5.4, 4.0, R["muso"], "muso")
    segmento(tela, (h[0] + d[0] * 20, h[1] + d[1] * 20 + 1), (h[0] + d[0] * 20, h[1] + d[1] * 20 + 1), 2.4, 2.4, None, "naso", colore_fisso=colore("ink"))
    segmento(tela, (h[0] + d[0] * 6 + 1, h[1] - 4), (h[0] + d[0] * 6 + 1, h[1] - 4), 1.6, 1.6, None, "occhio", separa=False, colore_fisso=colore("yellow"))
    for i in range(5):                                 # la polvere
        b = t * 1.5 + i * 1.26
        q = (cx + np.cos(b) * 38, v.piedi - 2 + np.sin(b) * 9)
        segmento(tela, q, (q[0] + 5, q[1]), 2.6, 1.4, R["chiaro"], f"polvere{i}")


def disegna(tela, v, g, posa):
    if posa.get("gira"):
        _turbine(tela, v, posa)
        return
    vis = v.lato_visibile()
    parti = []
    for nome in ("ant", "post"):
        for lato in "lr":
            def zampa(nome=nome, lato=lato):
                p = [v.xy(g[f"{nome}_{lato}_{i}"]) for i in range(4)]
                r = R["manto"] if lato == vis or vis is None else R["manto_scuro"]
                segmento(tela, p[0], p[1], 7.0 if nome == "ant" else 8.0, 4.4, r, f"{nome}_{lato}")
                segmento(tela, p[1], p[2], 4.2, 3.6, r, f"{nome}_{lato}", uniti=(f"{nome}_{lato}",))
                segmento(tela, p[2], (p[3][0] + (p[3][0] - p[2][0]) * 0.9, p[3][1]), 4.0, 3.6, R["zampa"], f"{nome}_{lato}")
            parti.append((v.prof(g[f"{nome}_{lato}_1"]) + (0.6 if lato == vis else 0), 0, zampa))

    def coda():
        a, b, c = (np.array(v.xy(g[f"coda_{i}"])) for i in range(3))
        b, c = a + (b - a) * 1.9, a + (c - a) * 1.9
        segmento(tela, tuple(a), tuple(b), 4.0, 3.2, R["manto"], "coda")
        segmento(tela, tuple(b), tuple(c), 3.2, 1.0, R["manto_scuro"], "coda", uniti=("coda",))
    parti.append((v.prof(g["coda_1"]), 0.5, coda))

    def corpo():
        a, s = v.xy(g["anche"]), v.xy(g["spalle"])
        m = v.xy((g["anche"] + g["spalle"]) / 2 + g["su"] * (posa.get("arco") or 0))
        segmento(tela, a, m, 11.0, 12.0, R["manto"], "corpo", piatto=0.2)
        segmento(tela, m, s, 12.0, 14.0, R["manto"], "corpo", piatto=0.2, uniti=("corpo",))
        for i, (t, su, dx) in enumerate(((0.15, 5, -4), (0.45, 7, 4), (0.75, 4, -3), (0.95, 8, 3))):
            p = g["anche"] + (g["spalle"] - g["anche"]) * t + g["su"] * su + np.array([dx, 0, 0])
            q = v.xy(p)
            segmento(tela, q, (q[0] + 4, q[1] + 1), 3.4, 2.6, R["chiazze"], f"chiazza{i}", separa=False)
        for i in range(6):                             # il pelo ritto sulla schiena
            dx = 0.0 if vis else (-1) ** i * (3.0 + i % 3 * 2.5)
            p = g["anche"] + (g["spalle"] - g["anche"]) * (i / 5) + g["su"] * (10.5 if vis else 9.5) + np.array([dx, 0, 0])
            q, z = v.xy(p), v.xy(p + g["su"] * (6 if vis else 4) - (g["spalle"] - g["anche"]) / 33.0 * 4 + np.array([dx * 0.5, 0, 0]))
            segmento(tela, q, z, 2.4, 0.5, R["manto_scuro"], f"pelo{i}")
    parti.append((v.prof((g["anche"] + g["spalle"]) / 2), 1, corpo))
    parti.append((v.prof(g["testa"]) + (12.0 if v.dir == "up" else 4.0), 3, lambda: (_collare(tela, v, g, posa), _testa(tela, v, g, posa)) if v.dir != "up" else (_testa(tela, v, g, posa), _collare(tela, v, g, posa))))
    parti.append(_catena(tela, v, g, posa))
    parti.append(_gocce(tela, v, g, posa))
    if posa.get("sangue"):
        def sangue():
            c = v.xy((g["anche"] + g["spalle"]) / 2 + g["su"] * 6)
            for i in range(6):
                q = (c[0] + (i - 2.5) * 6 * posa["sangue"], c[1] - 8 - (i % 3) * 5 * posa["sangue"])
                segmento(tela, q, q, 2.0, 1.4, R["sangue"], f"sangue{i}", separa=False)
        parti.append((99, 7, sangue))
    for _, _, f in sorted(parti, key=lambda p: (p[0], p[1])):
        f()


_RING = scala(piccola._RINGHIO)
_ACQ = scala(piccola._ACQUATTATA)
_SED = _bestia.seduto(CORPO)
_CUCCIA = dict(piega=2, testa=(46, 0), ant_l=(66, 10, -10), ant_r=(62, 10, -10), post_l=(70, 14, 126), post_r=(66, 14, 124), coda=(-20, 10))
ANIM = {
    **{k: _tutte(piccola.ANIM[k]) for k in ("walk", "anticipo", "attack", "stagger")},
    # seduto sul molo: guarda il mare, la testa da una parte, la coda batte due volte, poi si ricorda
    "idle": _bestia.serie([dict(_RING, bocca=0, testa=(6, 0), coda=(-10, 0)), dict(_RING, bocca=0, testa=(-4, 30), coda=(10, 20)), dict(_RING, bocca=0, testa=(-6, 34), coda=(20, -24)), dict(_RING, bocca=0, testa=(-4, 30), coda=(20, 24)),
        dict(_RING, bocca=1, testa=(20, 0), coda=(-20, 0)), dict(_RING, bocca=1, testa=(26, -10), coda=(-24, 0))]),
    # si accuccia, appoggia il muso sulle zampe; la coda batte ancora una volta
    "death": _bestia.serie([scala(p) for p in (dict(piega=-8, testa=(-20, -30), sangue=0.8, bocca=1, ant_l=(26, 6, -40), avanti=-1), dict(piega=-14, testa=(-10, 20), sangue=1.2, bocca=1, post_l=(50, 8, 90), post_r=(40, 8, 80), avanti=-2, coda=(-40, 0)))] + [
        dict(piega=-20, testa=(10, 0), bocca=1, post_l=(76, 12, 122), post_r=(70, 12, 118), ant_l=(8, 6, 0), ant_r=(0, 6, 0), coda=(-20, 0)), dict(_CUCCIA, piega=-8, testa=(20, 0), ant_l=(40, 8, -40), ant_r=(36, 8, -40)), dict(_CUCCIA, testa=(34, 0)), dict(_CUCCIA),
        dict(_CUCCIA, coda=(26, 20)), dict(_CUCCIA, coda=(26, -20)), dict(_CUCCIA, senza_luna=True), dict(_CUCCIA, senza_luna=True)], False),
    # ti punta, si schiaccia col sedere per aria (vuole giocare), parte, ti passa addosso e torna indietro
    "riporto": _bestia.serie([dict(_ACQ, bocca=0, coda=(50, 20)), dict(_ACQ, bocca=1, coda=(54, -24)), dict(_ACQ, bocca=1, coda=(54, 24), lampo_occhi=True, avanti=-4), dict(_ACQ, bocca=1, coda=(54, -24), lampo_occhi=True, avanti=-6),
        dict(piega=-10, testa=(-6, 0), bocca=1, ant_l=(70, 6, -20), ant_r=(60, 6, -20), post_l=(-56, 4, 4), post_r=(-46, 4, 4), volo=6, coda=(10, 0)), dict(piega=10, testa=(6, 0), bocca=1, ant_l=(-40, 6, 30), ant_r=(-30, 6, 30), post_l=(50, 4, 30), post_r=(40, 4, 30), volo=3, coda=(0, 0)),
        dict(piega=-10, testa=(-6, 0), bocca=1, ant_l=(70, 6, -20), ant_r=(60, 6, -20), post_l=(-56, 4, 4), post_r=(-46, 4, 4), volo=6, coda=(10, 0)), dict(_ACQ, bocca=1, lampo_occhi=True, coda=(54, 24), avanti=-2), dict(_ACQ, bocca=1, lampo_occhi=True, coda=(54, -24), avanti=-4),
        dict(piega=-10, testa=(-6, 0), bocca=1, ant_l=(70, 6, -20), ant_r=(60, 6, -20), post_l=(-56, 4, 4), post_r=(-46, 4, 4), volo=6, coda=(10, 0)), dict(piega=10, testa=(6, 0), bocca=1, ant_l=(-40, 6, 30), ant_r=(-30, 6, 30), post_l=(50, 4, 30), post_r=(40, 4, 30), volo=3), dict(_RING)], False),
    # si pianta sulle quattro zampe e si scrolla: mezzo mare gli esce dal pelo
    "scrollata": _bestia.serie([dict(piega=0, testa=(30, 0), ant_l=(10, 16, 0), ant_r=(6, 16, 0), post_l=(-10, 14, 6), post_r=(-6, 14, 6)), dict(piega=4, testa=(40, 20), ant_l=(10, 18, 0), ant_r=(6, 18, 0), post_l=(-10, 16, 6), post_r=(-6, 16, 6), lampo_occhi=True, bob=-3), dict(piega=4, testa=(40, -20), ant_l=(10, 18, 0), ant_r=(6, 18, 0), post_l=(-10, 16, 6), post_r=(-6, 16, 6), lampo_occhi=True, bob=-4),
        *[dict(piega=0, testa=(24, 40 * (-1) ** i), ant_l=(10, 18, 0), ant_r=(6, 18, 0), post_l=(-10, 16, 6), post_r=(-6, 16, 6), scrolla=0.25 + 0.3 * i, arco=2.0 * (-1) ** i, coda=(20, 50 * (-1) ** i), bocca=i % 2) for i in range(4)], dict(piega=2, testa=(10, 0), bocca=1), dict(_RING)], False),
    # vede la coda. La coda si muove. La deve prendere
    "si_morde_la_coda": _bestia.serie([dict(_RING, bocca=0, testa=(0, 60), coda=(10, 40)), dict(_RING, bocca=0, testa=(6, 70), coda=(10, 60), lampo_occhi=True), dict(_RING, bocca=1, testa=(10, 74), coda=(0, 70), lampo_occhi=True, piega=14),
        *[dict(gira=0.01 + i * 0.29) for i in range(9)], dict(piega=6, testa=(40, 30), bocca=1, ant_l=(20, 14, 0), ant_r=(-16, 14, 0), post_l=(20, 12, 20), post_r=(-20, 12, 10)), dict(piega=6, testa=(36, -30), bocca=1, ant_l=(-16, 14, 0), ant_r=(20, 14, 0), post_l=(-20, 12, 10), post_r=(20, 12, 20))], False),
    # si siede, alza il muso e chiama; poi resta zitto, con l'orecchio dritto, ad ascoltare
    "chiamata": _bestia.serie([dict(_SED, testa=(10, 0)), dict(_SED, testa=(-20, 0)), dict(_SED, testa=(-50, 0), lampo_occhi=True), dict(_SED, testa=(-64, 0), bocca=1, lampo_occhi=True), dict(_SED, testa=(-70, 0), bocca=1, ulula=1), dict(_SED, testa=(-72, 0), bocca=1, ulula=1), dict(_SED, testa=(-70, 0), bocca=1, ulula=1),
        dict(_SED, testa=(-10, 0)), dict(_SED, testa=(-6, 40)), dict(_SED, testa=(-6, -40)), dict(_SED, testa=(20, 0)), dict(_RING, bocca=0)], False),
}
