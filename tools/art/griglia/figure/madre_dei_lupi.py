"""La Madre dei Lupi (nemico_base, aspetto madre_dei_lupi), a griglia: allatta il branco con la luce che le resta, e ogni notte ne
ha meno. Una lupa grande e magra color cenere, con le costole che si contano, il ventre che brilla di luna e due cuccioli di
luce che le corrono fra le zampe; sulla fronte una falce spenta a meta'. Da ferma si volta a contare i piccoli; ringhia
mettendosi davanti a loro; morde e strappa via girando la testa. Quando cade si acciambella attorno ai cuccioli, e la luce passa
a loro."""
import sys

import numpy as np

from . import _bestia, _libera as L
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

CORPO = Quadrupede(lungo=19.0, largo=3.2, zampa=(7.4, 7.2), collo=5.0, piedi_pari=True)
R = {"manto": Rampa("slate_d", "slate", "grey"), "manto_scuro": Rampa("navy", "slate_d", "slate"), "piede": Rampa("navy", "slate_d", "slate"), "pancia": Rampa("blue", "cyan", "white"),
     "coda": Rampa("slate_d", "slate", "grey"), "punta": Rampa("grey", "grey_l", "white"), "luce": Rampa("blue", "cyan", "white"), "falce": Rampa("amber", "yellow", "white"), "sangue": Rampa("red_d", "red_d", "red")}
M = {"g": colore("slate"), "G": colore("slate_d"), "h": colore("grey"), "w": colore("grey_l"), "E": colore("cyan"), "K": colore("ink"), "y": colore("yellow"), "m": colore("red_d"), "d": colore("white")}
TESTA = {
    "down": ["Gg.......gG", "GhG.....GhG", "GgggyyyggG.", ".ggygggggg.", ".gEKgggKEg.", ".ggggggggg.", "..gwwwwwg..", "..wwKKKww..", "...wwwww...", "....www...."],
    "up": ["Gg.......gG", "GGG.....GGG", "GgggggggggG", ".ggggggggg.", ".ggGgGgGgg.", ".ggggggggg.", "..ggggggg..", "...ggggg..."],
    "left": ["......gG...", ".....ghGg..", "...yygggGg.", "..yggggggG.", "..gEKggggg.", ".gggggggGg.", "Kwwggggggg.", "wwwwwgggG..", ".KKKwwgg...", "..wwww....."],
}
APERTA = {
    "down": TESTA["down"][:6] + ["..gwwwwwg..", "..wdmmmdw..", "..wmmmmmw..", "...dwwwd..."],
    "left": TESTA["left"][:7] + ["wdwdwgggG..", ".mmmmmgg...", "..dwdww...."],
}
B = dict(zampa=(2.6, 3.0, 1.2), corpo=(4.4, 5.8), coda="folta", pancia=True, collo=3.2, muso=3)


def _pezzi(tela, v, g, posa):
    """Le costole, il ciuffo della schiena, il ventre che brilla."""
    def f():
        if posa.get("cade"):
            return
        if v.dir in ("left", "right"):
            for k in range(3):
                p = g["anche"] + (g["spalle"] - g["anche"]) * (0.42 + k * 0.16)
                a, b = v.xy(p + g["su"] * 2.4), v.xy(p - g["su"] * 2.2)
                L.riga(tela, a, (b[0] + (1 if v.dir == "right" else -1), b[1]), 0.45, "slate_d", f"costola{k}")
        for k in range(5):
            p = g["anche"] + (g["spalle"] - g["anche"]) * (0.2 + k * 0.2) + g["su"] * (4.4 + (k > 2))
            a = v.xy(p)
            segmento(tela, a, (a[0] + (1.5 if v.dir == "left" else -1.5 if v.dir == "right" else (-1) ** k * 1.6), a[1] - 3), 1.3, 0.4, R["manto_scuro"], f"pelo{k}")
    return (v.prof((g["anche"] + g["spalle"]) / 2) + 3.0, 1.5, f)


def cucciolo(tela, x, y, d, fase, nome, acceso=1.0):
    """Un cucciolo fatto di luce: corpo, testa grande, coda dritta, zampette."""
    y -= abs(np.sin(fase * np.pi)) * 2.4
    segmento(tela, (x - 2.6 * d, y - 4), (x + 1.6 * d, y - 4), 2.1, 2.1, R["luce"], nome)
    L.punto(tela, x + 4 * d, y - 6, 2.5, R["luce"], nome, uniti=(nome,))
    for k in (0, 1.6):
        segmento(tela, (x + (4 + k) * d, y - 8), (x + (4 + k) * d, y - 10), 0.8, 0.4, R["luce"], nome, uniti=(nome,))
    segmento(tela, (x - 4 * d, y - 5), (x - 6.5 * d, y - 7.5), 0.9, 0.5, R["luce"], nome, uniti=(nome,))
    for k, dx in enumerate((-2.4, 1.6)):
        a = np.sin(fase * 2 * np.pi + k * 3) * 1.4
        segmento(tela, (x + dx * d, y - 3), (x + dx * d + a, y), 0.8, 0.7, R["luce"], nome, uniti=(nome,))
    L.riga(tela, (x + 5 * d, y - 6.4), (x + 5 * d, y - 6.4), 0.6, "ink", nome)


def _cuccioli(tela, v, g, posa):
    fase = posa.get("cuccioli")

    def f():
        if fase is None:
            return
        ind = {"left": 1, "right": -1, "down": 0, "up": 0}[v.dir]
        via = posa.get("nascosti") or 0
        for k in (0, 1):
            b = (1 - 2 * k) if not ind else 0
            x = v.cx + ind * (12 + 8 * k + via * 3) + b * (15 - 3 * via) + np.sin(fase * 6.28 + k * 2) * 1.5
            cucciolo(tela, min(max(x, 8), tela.w - 9), v.piedi + (1 if k else -2), -1 if (v.dir == "left" or b > 0) else 1, fase + k * 0.5, f"cuc{k}")
    return (24, 4, f)


EXTRA = (_pezzi, _cuccioli)
_F = dict(ant_l=(4, 3, 0), ant_r=(-4, 3, 0), post_l=(-4, 3, 4), post_r=(4, 3, 4), coda=(-30, 0))
_RING = dict(_F, piega=8, testa=(16, 0), bocca=1, coda=(-10, 0), ant_l=(12, 6, 0), ant_r=(-6, 6, 0))
ANIM = {
    "idle": _bestia.serie([dict(_F, testa=t, piega=p, coda=(-30, c), cuccioli=i / 6) for i, (t, p, c) in enumerate((((0, 0), 0, 0), ((-4, 0), -1, 8), ((10, 50), 2, 12), ((14, 56), 3, 0), ((10, -50), 2, -10), ((0, 0), 0, -6)))]),
    "walk": {**_bestia.andatura("trotto", n=8, ampia=30, alza=60, becco=4, coda=(-14, 0), testa=8)},
    "anticipo": _bestia.serie([dict(_RING, lampo_occhi=True, cuccioli=0.1, nascosti=0.4), dict(_RING, piega=14, testa=(20, 0), avanti=-2, lampo_occhi=True, cuccioli=0.2, nascosti=0.8), dict(_RING, piega=18, testa=(22, 0), avanti=-3, lampo_occhi=True, cuccioli=0.3, nascosti=1, ant_l=(34, 7, -60), ant_r=(30, 7, -60)), dict(_RING, piega=20, testa=(24, 0), avanti=-3.5, lampo_occhi=True, cuccioli=0.35, nascosti=1, ant_l=(38, 7, -70), ant_r=(34, 7, -70))], False),
    "attack": _bestia.serie([dict(piega=-10, testa=(-8, 0), bocca=1, ant_l=(60, 5, -30), ant_r=(50, 5, -30), post_l=(-40, 4, 6), post_r=(-34, 4, 6), avanti=0, volo=3, coda=(10, 0), cuccioli=0.4, nascosti=1), dict(piega=-4, testa=(4, 0), bocca=1, ant_l=(64, 5, -10), ant_r=(56, 5, -10), post_l=(-50, 4, 4), post_r=(-44, 4, 4), avanti=3, volo=2, coda=(16, 0), cuccioli=0.5, nascosti=1),
        dict(piega=8, testa=(20, 0), bocca=0, ant_l=(40, 5, 0), ant_r=(32, 5, 0), post_l=(-40, 4, 8), post_r=(-34, 4, 8), avanti=5, coda=(20, 0), cuccioli=0.6, nascosti=0.8, per_vista={"down": {"avanti": -1}}), dict(piega=12, testa=(20, 60), bocca=0, ant_l=(24, 7, 0), ant_r=(10, 7, 0), post_l=(-24, 5, 10), post_r=(-18, 5, 10), avanti=4, coda=(0, -30), cuccioli=0.7, nascosti=0.6, per_vista={"down": {"avanti": 3}}),
        dict(_RING, avanti=1.5, cuccioli=0.8, nascosti=0.3), dict(_F, cuccioli=0.95)], False),
    "stagger": _bestia.serie([dict(_F, piega=-10, testa=(-20, -40), avanti=-2, bocca=1, sangue=0.8, cuccioli=0.1, nascosti=1), dict(_F, piega=0, testa=(20, -50), avanti=-3, post_l=(26, 6, 60), post_r=(18, 6, 50), sangue=1.4, cuccioli=0.3, nascosti=1), dict(_F, piega=4, testa=(30, -20), avanti=-2.5, post_l=(20, 6, 48), post_r=(12, 6, 40), cuccioli=0.5, nascosti=1), dict(_RING, avanti=-1, cuccioli=0.7, nascosti=0.6)], False),
    "death": _bestia.serie([dict(_F, piega=-8, testa=(-20, -30), sangue=1.0, bocca=1, cuccioli=0.1, nascosti=1), dict(_F, piega=-12, testa=(0, 30), sangue=1.4, post_l=(50, 8, 90), post_r=(44, 8, 86), avanti=-1, cuccioli=0.3, nascosti=0.6), dict(piega=-8, testa=(30, 50), post_l=(74, 12, 122), post_r=(68, 12, 120), ant_l=(30, 9, -60), ant_r=(26, 9, -60), coda=(-20, 30), cuccioli=0.5)], False),
}
for _i, (_t, _p) in enumerate(ANIM["walk"]["chiavi"]):            # i piccoli le corrono dietro
    _p["cuccioli"] = _i / 8
_K = ANIM["death"]["chiavi"]
ANIM["death"]["chiavi"] = [(i / 9, dict(p)) for i, (_, p) in enumerate(_K)] + [(i / 9, {**_K[0][1], "sangue": 0, "ciambella": c}) for i, c in zip(range(3, 10), (1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.0))]


def disegna(tela, v, g, posa):
    k = (posa.get("ciambella") or 0) - 1
    if k >= 0:                                         # acciambellata attorno ai piccoli: la luce passa a loro
        cx, cy = v.cx, v.piedi - 5
        r = R["manto"] if k < 0.6 else R["manto_scuro"]
        for i in range(9):                             # la schiena ad arco, dietro ai piccoli
            a = np.radians(188 + i * 19)
            b = a + np.radians(19)
            w = (6.0, 6.8, 7.2, 7.4, 7.2, 6.8, 6.2, 5.4, 4.6)[i]
            segmento(tela, (cx + np.cos(a) * 14, cy + np.sin(a) * 9), (cx + np.cos(b) * 14, cy + np.sin(b) * 9), w, w, r, "corpo", uniti=("corpo",))
        for i in range(5):
            a = np.radians(215 + i * 26)
            z = (cx + np.cos(a) * 17, cy - 4 + np.sin(a) * 12)
            segmento(tela, z, (z[0] + 1.5, z[1] - 3), 1.2, 0.4, R["manto_scuro"], f"pelo{i}")
        cucciolo(tela, cx - 1, cy + 4, 1, 0.0, "cuc0")
        cucciolo(tela, cx + 9, cy + 5, -1, 0.0, "cuc1")
        segmento(tela, (cx + 15, cy + 4), (cx + 4, cy + 8), 3.2, 2.4, R["coda"], "coda")          # la coda che li copre
        segmento(tela, (cx + 4, cy + 8), (cx - 2, cy + 8), 2.4, 1.0, R["punta"], "coda", uniti=("coda",))
        segmento(tela, (cx - 14, cy + 3), (cx - 13, cy + 3), 5.4, 5.0, r, "testa")                 # il muso posato davanti a loro
        segmento(tela, (cx - 12, cy + 5), (cx - 5, cy + 7), 3.2, 2.0, R["punta"], "muso")
        L.riga(tela, (cx - 4, cy + 6.6), (cx - 4, cy + 6.6), 1.1, "ink", "naso")
        L.riga(tela, (cx - 13, cy + 3), (cx - 10.6, cy + 3.6), 0.5, "ink", "occhio")
        for dx in (-17, -13):
            segmento(tela, (cx + dx, cy - 1), (cx + dx - 1.5, cy - 6), 1.9, 0.5, R["manto_scuro"], f"orecchio{dx}")
        for i in range(4 if k < 0.9 else 0):           # la luce che sale dal ventre ai cuccioli
            t = (k * 2 + i * 0.25) % 1
            L.punto(tela, cx - 8 + i * 5, cy - 4 - t * 9, 1.0, R["luce"], f"luce{i}")
        return
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
