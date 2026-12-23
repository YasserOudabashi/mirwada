"""Il Burattinaio (boss del teatro della Frontiera), a griglia, cella 160: era Evaristo Quinta, il suggeritore, quello che
sapeva tutte le battute di tutti. Lungo e magro nel frac nero consumato, il papillon rosso, una mezza maschera bianca che
ride da una parte e piange dall'altra; sulla schiena porta la buca del suggeritore come una lumaca il guscio: una conchiglia
di legno rossa e oro col bordo di candele. Dalle dita gli scendono i fili di due marionette: un Arlecchino, e una con la
sciarpa rossa e la faccia di Enel. Tira i fili di tutta la sala, si chiude nel sipario e sbuca da una botola, spegne le luci
e lascia solo un cerchio, fa girare le marionette come una giostra. Quando cade, cadono anche i fili. Pose sue.
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

NEL_GIOCO = True             # boss_burattinaio_<anim>.png (US-1514)
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=28.0, busto=23.0, spalle=9.0, fianchi=4.0, braccio=14.0, avambraccio=14.0,
              coscia=14.0, stinco=14.0, piede=5.0, collo=3.0)
R = {"pelle": Rampa("tan", "cream", "white"), "frac": Rampa("ink", "navy", "slate_d"), "camicia": Rampa("grey_l", "white", "white"),
     "rosso": Rampa("red_d", "red", "pink"), "telo": Rampa("red_d", "red", "red"), "velluto": Rampa("brown_dd", "red_d", "red"), "oro": Rampa("orange_d", "amber", "yellow"),
     "legno": Rampa("brown_d", "brown", "tan"), "maschera": Rampa("grey_l", "white", "white"), "cera": Rampa("tan", "cream", "white"),
     "capelli": Rampa("slate", "grey", "grey_l"), "sangue": Rampa("red_d", "red", "pink"), "luce": Rampa("orange", "yellow", "white"),
     "cuoio": Rampa("ink", "brown_dd", "brown_d"), "viola": Rampa("purple_d", "purple", "pink"), "blu": Rampa("ink", "navy", "blue_d"), "verde": Rampa("green_d", "green_m", "green")}
M = {"K": colore("ink"), "R": colore("red")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
FILO = colore("grey_l")
S = dict(P.S, falde=13.0, sciarpa=False, fiale=False, busto="frac", braccio="frac", avambraccio="frac",
         gamba="frac", piede="velluto", camicia="camicia", larghezza=(8.0, 7.5), spessore=1.7, testa_su=10.0,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="legno", elsa="legno", metallo="legno"))


def guscio(tela, x, y, lato, accese=True, k=1.0):
    """La buca del suggeritore: una conchiglia di legno a spicchi, rossa dentro, bordo d'oro, candele sull'orlo."""
    if lato == 0:                                      # di faccia: il ventaglio dietro la testa
        n = 7
        for i in range(n):
            a = np.pi * (i + 0.5) / n
            segmento(tela, (x, y + 6), (x - np.cos(a) * 25 * k, y + 2 - np.sin(a) * 27 * k), 3.0, 6.4 * k, R["velluto"], f"spicchio{i}")
        for i in range(n):
            a = np.pi * (i + 0.5) / n
            q = (x - np.cos(a) * 29 * k, y + 1 - np.sin(a) * 31 * k)
            segmento(tela, q, q, 2.6, 2.6, R["oro"], f"orlo{i}")
            if i % 2 == 0:
                segmento(tela, q, (q[0], q[1] - 6), 1.5, 1.4, R["cera"], f"candela{i}")
                if accese:
                    segmento(tela, (q[0], q[1] - 8), (q[0], q[1] - 11), 1.8, 0.5, R["luce"], f"fiamma{i}")
    else:                                              # di profilo: il quarto di cupola sulla schiena
        for i in range(4):
            a = np.radians(20 + i * 32)
            segmento(tela, (x, y + 8), (x + lato * np.cos(a) * 19 * k, y + 2 - np.sin(a) * 27 * k), 4.0, 7.0 * k, R["legno"] if i % 2 else R["velluto"], f"spicchio{i}")
        for i in range(4):
            a = np.radians(8 + i * 34)
            q = (x + lato * np.cos(a) * 24 * k, y + 2 - np.sin(a) * 32 * k)
            segmento(tela, q, q, 2.2, 2.2, R["oro"], f"orlo{i}")
        for i in (3,):
            q = (x - lato * 6, y - 31 * k)
            segmento(tela, q, (q[0], q[1] - 6), 1.5, 1.4, R["cera"], f"candela{i}")
            if accese:
                segmento(tela, (q[0], q[1] - 8), (q[0], q[1] - 11), 1.8, 0.5, R["luce"], f"fiamma{i}")


def _guscio(tela, v, g, posa):
    avanti = np.cross(g["su"], g["destra"])
    c = g["spalle_c"] - avanti * 7 + g["su"] * 2

    def f():
        if posa.get("chiuso", 0) >= 0.9:
            return
        x, y = v.xy(c)
        lato = {"left": 1, "right": -1}.get(v.dir, 0)
        if v.dir == "up":                              # da dietro la cupola di doghe chiusa
            for i in range(6):
                dx = (i - 2.5) * 8
                h = 30 - abs(i - 2.5) * 5
                segmento(tela, (x + dx * 0.9, y + 14), (x + dx, y - h + 4), 5.0, 4.6, R["legno"] if i % 2 else R["velluto"], f"doga{i}")
            for yy in (10, -8):
                segmento(tela, (x - 21, y + yy), (x + 21, y + yy), 1.4, 1.4, R["oro"], f"cerchio{yy}")
            return
        guscio(tela, x, y, lato, accese=not posa.get("spente"))
    return (v.prof(c) - (6.0 if v.dir != "up" else -5.0), 1.5, f)


def _testa(tela, v, g, posa):
    """La mezza maschera bianca: metà ride e metà piange, il naso lungo, i capelli radi ai lati."""
    c = g["testa"] + g["su"] * 8.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)

    def f():
        x, y = v.xy(c)
        segmento(tela, (x, y - 2), (x + lato, y + 4), 8.0, 6.6, R["pelle"], "testa")
        for s in ((-1, 1) if lato == 0 else (-lato,)):
            for k in range(3):
                segmento(tela, (x + s * 7, y - 3 + k * 3), (x + s * (11 + k), y - 5 + k * 4), 2.0, 0.7, R["capelli"], f"ciuffo{s}{k}")
        if v.dir == "up":
            segmento(tela, (x, y - 3), (x, y - 3), 7.6, 7.6, R["capelli"], "testa", separa=False)
            return
        mx = x + lato * 3
        segmento(tela, (mx, y - 3), (mx, y + 3), 6.8 if lato == 0 else 5.0, 6.0 if lato == 0 else 4.4, R["maschera"], "maschera")
        occhi = ((-3, 1), (3, -1)) if lato == 0 else ((lato * 1.5, 1),)
        for ox, su in occhi:                           # un occhio ride, l'altro piange
            segmento(tela, (mx + ox - 1.6, y - 2 + 0.7 * su), (mx + ox + 1.6, y - 2 - 0.7 * su), 0.9, 0.9, None, "maschera", separa=False,
                     colore_fisso=colore("yellow") if posa.get("lampo") else colore("ink"))
        if lato == 0:
            segmento(tela, (mx + 3.6, y), (mx + 3.6, y + 3), 0.6, 0.6, None, "maschera", separa=False, colore_fisso=colore("blue"))
        segmento(tela, (mx + lato * 3, y), (mx + lato * 8 + (1 if lato == 0 else 0), y + 3), 1.7, 0.9, R["maschera"], "naso")
        a = 1 + 2 * (posa.get("urla") or 0)
        segmento(tela, (mx - 4, y + 5), (mx, y + 6.5), a * 0.6, a * 0.7, None, "bocca", separa=False, colore_fisso=colore("red_d"))
        segmento(tela, (mx, y + 6.5), (mx + 4, y + 7.5 - (lato == 0) * 0.6), a * 0.7, a * 0.5, None, "bocca", separa=False, colore_fisso=colore("red_d"))
        p = v.xy(g["collo"])                           # il papillon
        for s in (-1, 1):
            segmento(tela, (p[0] + lato * 3, p[1] + 2), (p[0] + lato * 3 + s * 5, p[1] + 2), 1.0, 3.0, R["rosso"], f"papillon{s}")
    return (v.prof(g["testa"]) + 1.4, 3.1, f)


def _code(tela, v, g, posa):
    """Le code del frac e le dita lunghissime."""
    avanti = np.cross(g["su"], g["destra"])
    o = posa.get("svolazza") or 0

    def f():
        for s in (-1, 1):
            a = g["bacino"] + g["destra"] * s * 4 - avanti * 4
            b = a - np.array([0, 0, 19.0]) - avanti * (5 + 5 * o) + g["destra"] * s * (2 + 2 * o)
            segmento(tela, v.xy(a), v.xy(b), 4.0, 1.6, R["frac"], f"coda{s}")
    return (v.prof(g["bacino"] - avanti * 6) - (1.0 if v.dir != "up" else -1.5), 1.1, f)


def _dita(lato):
    def pezzo(tela, v, g, posa):
        def f():
            m, e = np.array(v.xy(g[f"mano_{lato}"])), np.array(v.xy(g[f"gomito_{lato}"]))
            d = (m - e) / max(np.linalg.norm(m - e), 1e-6)
            n = np.array([-d[1], d[0]])
            for k in range(4):
                w = (k - 1.5)
                z = m + d * 8 + n * w * (2.6 if posa.get("aperte") else 1.2)
                segmento(tela, tuple(m), tuple(z), 1.4, 0.8, R["pelle"], f"dita{lato}", uniti=(f"dita{lato}", f"braccio_{lato}"))
        dp = v.prof(g[f"mano_{lato}"])
        return (dp + 2.9 if v.lato_visibile() == lato else dp + 0.6, 2.1, f)
    return pezzo


def pupazzo(tela, x, y, chi, fase=0.0, nome="pup", s=1.0):
    """Una marionetta alta una ventina di pixel, coi giunti che ballano: `chi` "enel" (sciarpa rossa) o "arlecchino"."""
    b = np.sin(fase * 2 * np.pi)
    giacca, gamba, capo = (R["blu"], R["blu"], R["legno"]) if chi == "enel" else (R["rosso"], R["verde"], R["viola"])
    for k, sg in enumerate((-1, 1)):
        an = 0.35 * sg + 0.5 * b * (1 if k else -1)
        gx, gy = x + sg * 2 * s, y + 11 * s
        segmento(tela, (gx, gy), (gx + np.sin(an) * 8 * s, gy + np.cos(an) * 8 * s), 1.7 * s, 1.3 * s, gamba if (k or chi == "enel") else R["oro"], f"{nome}g{k}")
        bz = 0.9 * sg - 0.7 * b * sg
        segmento(tela, (x + sg * 3 * s, y + 3 * s), (x + sg * 3 * s + np.sin(bz) * 8 * s, y + 3 * s + np.cos(bz) * 7 * s), 1.4 * s, 1.1 * s, giacca if (k or chi == "enel") else R["oro"], f"{nome}b{k}")
    segmento(tela, (x, y + 3 * s), (x, y + 10 * s), 3.4 * s, 2.8 * s, giacca, f"{nome}c")
    if chi == "enel":
        segmento(tela, (x - 2.6 * s, y + 2 * s), (x + 2.6 * s, y + 2.6 * s), 1.2 * s, 1.2 * s, R["rosso"], f"{nome}s")
        segmento(tela, (x + 1 * s, y + 3 * s), (x + 1.6 * s, y + 8 * s), 1.0 * s, 0.7 * s, R["rosso"], f"{nome}s", uniti=(f"{nome}s",))
    else:
        for dy in (4, 8):
            segmento(tela, (x - 1.4 * s, y + dy * s), (x + 1.4 * s, y + dy * s), 0.8, 0.8, None, f"{nome}c", separa=False, colore_fisso=colore("yellow"))
    segmento(tela, (x, y - 3 * s), (x, y - 2 * s), 4.0 * s, 3.8 * s, R["pelle"], f"{nome}t")
    segmento(tela, (x - 1 * s, y - 6 * s), (x + 2 * s, y - 6 * s), 2.6 * s, 2.2 * s, capo, f"{nome}k")
    for ox in (-1.6, 1.6):
        segmento(tela, (x + ox * s, y - 2 * s), (x + ox * s, y - 2 * s), 0.6, 0.6, None, f"{nome}t", separa=False, colore_fisso=colore("ink"))


def _pupazzi(tela, v, g, posa):
    """Le due marionette appese: `via` 1: non ci sono; `lontani`: quanto sono spinte in fuori; `balla`: la fase del ballo."""
    via, balla, fuori = posa.get("via") or 0, posa.get("balla") or 0, posa.get("lontani") or 0

    def f():
        if via or posa.get("chiuso", 0) >= 0.9:
            return
        for lato, chi, s in (("r", "enel", 1), ("l", "arlecchino", -1)):
            m = g[f"mano_{lato}"]
            q = m + np.array([s * (5 + fuori * 13), 6.0, 0.0])
            giu = 24 - 9 * fuori
            x, y = v.xy(q - np.array([0, 0, giu + 1.5 * np.sin(balla * 2 * np.pi + (0 if s > 0 else 2))]))
            y = min(y, v.piedi - 20)
            mm = v.xy(m)
            croce = (mm[0] + (x - mm[0]) * 0.18, mm[1] + 2)
            segmento(tela, (croce[0] - 6, croce[1]), (croce[0] + 6, croce[1]), 1.2, 1.2, R["legno"], f"croce{lato}")
            for dx, px, py in ((-6, -4, 5), (0, 0, -6), (6, 4, 5)):
                segmento(tela, (croce[0] + dx, croce[1] + 1), (x + px, y + py), 0.4, 0.4, None, f"filo{lato}", separa=False, colore_fisso=FILO)
            pupazzo(tela, x, y, chi, balla + (0 if s > 0 else 0.4), f"pup{lato}")
    return (v.prof((g["mano_l"] + g["mano_r"]) / 2) + 6.0, 3.3, f)


def sipario(tela, x, y, k, alto=96.0, largo=34.0):
    """Due teli di velluto rosso che si chiudono (`k` 0 aperto, 1 chiuso) con la frangia d'oro e il bastone in cima."""
    segmento(tela, (x - largo, y - alto), (x + largo, y - alto), 2.0, 2.0, R["oro"], "bastone")
    for s in (-1, 1):
        dentro = largo * (1 - k)
        n = 4
        for i in range(n):
            dx = s * (dentro + (largo - dentro) * (i + 0.5) / n)
            r = max(2.0, (largo - dentro) / n * 0.62 + 1.2)
            segmento(tela, (x + dx, y - alto + 3), (x + dx * 1.03, y - 3), r, r + 0.6, R["velluto"] if i % 2 else R["telo"], f"telo{s}{i}", tappi=False)
            segmento(tela, (x + dx * 1.03 - r, y - 2.5), (x + dx * 1.03 + r, y - 2.5), 1.6, 1.6, R["oro"], f"frangia{s}{i}")


def _sipario(tela, v, g, posa):
    k = posa.get("chiuso") or 0

    def f():
        if k:
            sipario(tela, v.cx, v.piedi, k)
    return (95, 6, f)


def _riflettore(tela, v, g, posa):
    """`dito`: schiocca le dita in alto, con la scintilla."""
    def f():
        if posa.get("schiocca"):
            x, y = v.xy(g["mano_r"] + np.array([0, 0, 9.0]))
            for i in range(6):
                a = i * np.pi / 3
                segmento(tela, (x + np.cos(a) * 4, y + np.sin(a) * 4), (x + np.cos(a) * 9, y + np.sin(a) * 9), 1.3, 0.4, R["luce"], f"scintilla{i}")
    return (v.prof(g["mano_r"]) + 5.0, 4, f)


EXTRA = (_guscio, _code, _testa, _dita("l"), _dita("r"), _pupazzi, _riflettore, _sipario)
_B = dict(piega=14, gamba_l=(6, 5, 12), gamba_r=(-4, 5, 10), braccio_l=(40, 34, 40), braccio_r=(40, 34, 40), arma=(60, 0), testa_off=(0, 1, -1))
_SU = dict(piega=0, braccio_l=(150, 26, 10), braccio_r=(150, 26, 10), aperte=1, testa_off=(0, 0, 1))
_GIU = dict(piega=34, braccio_l=(50, 26, 10), braccio_r=(50, 26, 10), aperte=1, gamba_l=(24, 6, 36), gamba_r=(-10, 6, 20))
_LARGO = dict(piega=2, braccio_l=(86, 80, 4), braccio_r=(86, 80, 4), aperte=1, lontani=1)
_INCHINO = dict(piega=58, braccio_l=(40, 40, 60), braccio_r=(-30, 34, 20), gamba_l=(20, 6, 4), gamba_r=(-16, 6, 14), testa_off=(0, 2, -3))


def _marce(i):
    s = np.sin(i * np.pi / 4)
    return dict(piega=18, inclina=3 * s, braccio_l=(44 + 12 * s, 30, 40), braccio_r=(44 - 12 * s, 30, 40), balla=i / 8, svolazza=0.4)


ANIM = {
    "idle": _mosse.serie(_B, [dict(balla=i / 6, respiro=r, braccio_l=(40 + a, 34, 40), braccio_r=(40 - a, 34, 40), inclina=a * 0.3)
                              for i, (r, a) in enumerate(((0, 0), (0.6, 8), (1.0, 10), (1.0, 0), (0.6, -8), (0, -10)))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.8, 6, 1.1, 4), [_marce(i) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(piega=8, braccio_r=(80, 40, 40), lampo=True, balla=0.1), dict(piega=2, braccio_r=(130, 40, 20), lampo=True, balla=0.3, lontani=0.4), dict(piega=-2, braccio_r=(156, 34, 14), lampo=True, balla=0.5, lontani=0.7),
        dict(piega=-3, braccio_r=(162, 34, 10), lampo=True, balla=0.6, lontani=0.8, urla=0.5)], False),
    "attack": _mosse.serie(_B, [dict(piega=14, braccio_r=(130, 20, 6), lontani=0.8, balla=0.7, urla=1), dict(piega=30, braccio_r=(88, 6, 4), lontani=1, balla=0.9, avanti=3, urla=1, gamba_l=(30, 6, 34), gamba_r=(-22, 6, 10)),
        dict(piega=34, braccio_r=(70, 0, 4), lontani=1, balla=0.2, avanti=4, urla=1, gamba_l=(34, 6, 38), gamba_r=(-24, 6, 10)), dict(piega=32, braccio_r=(64, 2, 8), lontani=0.8, balla=0.4, avanti=4, gamba_l=(34, 6, 38), gamba_r=(-24, 6, 10)),
        dict(piega=22, braccio_r=(50, 20, 24), lontani=0.4, balla=0.6, avanti=2), dict(balla=0.8)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-3, braccio_l=(70, 60, 30), braccio_r=(70, 60, 30), aperte=1, urla=1, balla=0.2, lontani=0.6, sangue=1.0), dict(piega=20, avanti=-5, gamba_l=(34, 6, 60), gamba_r=(4, 6, 46), braccio_l=(30, 30, 80), braccio_r=(30, 30, 80), balla=0.5, spente=1, sangue=1.6),
        dict(piega=26, avanti=-4, gamba_l=(34, 6, 62), gamba_r=(6, 6, 48), braccio_l=(26, 24, 90), braccio_r=(26, 24, 90), balla=0.7, spente=1), dict(piega=18, avanti=-1, balla=0.9)], False),
    # l'ultimo inchino: si toglie dalla scena, i fili si spezzano, il sipario cala
    "death": _mosse.serie(_B, [dict(piega=-8, avanti=-2, braccio_l=(70, 60, 30), braccio_r=(70, 60, 30), aperte=1, urla=1, sangue=1.4, balla=0.2), dict(piega=16, gamba_l=(30, 6, 56), gamba_r=(6, 6, 46), braccio_l=(40, 30, 60), braccio_r=(40, 30, 60), sangue=1.8, balla=0.4, spente=1),
        dict(piega=10, braccio_l=(20, 24, 30), braccio_r=(20, 24, 30), via=1, spente=1), dict(_INCHINO, piega=34, via=1, spente=1), dict(_INCHINO, via=1, spente=1), dict(_INCHINO, piega=62, via=1, spente=1, chiuso=0.3),
        dict(_INCHINO, piega=62, via=1, spente=1, chiuso=0.65), dict(chiuso=1.0, via=1), dict(chiuso=1.0, via=1), dict(chiuso=1.0, via=1)], False),
    # tutti i fili della sala calano insieme, prima da un lato e poi dall'altro
    "fili": _mosse.serie(_B, [
        dict(piega=8, braccio_l=(80, 30, 30), braccio_r=(80, 30, 30), lampo=True, balla=0.1), dict(_SU, lampo=True, balla=0.3, lontani=0.3), dict(_SU, piega=-4, lampo=True, balla=0.5, lontani=0.4), dict(_SU, piega=-6, braccio_l=(160, 22, 6), braccio_r=(160, 22, 6), lampo=True, balla=0.6, lontani=0.4, urla=0.6),
        dict(_GIU, balla=0.8, urla=1), dict(_GIU, piega=38, balla=0.9), dict(_LARGO, lampo=True, balla=0.2), dict(_LARGO, piega=-2, lampo=True, balla=0.4, urla=0.6),
        dict(piega=24, braccio_l=(80, -22, 20), braccio_r=(80, -22, 20), aperte=1, balla=0.6, urla=1), dict(piega=26, braccio_l=(78, -24, 24), braccio_r=(78, -24, 24), aperte=1, balla=0.8), dict(balla=1.0)], False),
    # un inchino, il sipario si chiude, e lui sbuca da una botola alle tue spalle
    "cambio_di_scena": _mosse.serie(_B, [
        dict(piega=8, braccio_r=(90, 40, 40), lampo=True, balla=0.1), dict(_INCHINO, lampo=True, balla=0.3), dict(_INCHINO, lampo=True, chiuso=0.4, via=1), dict(chiuso=0.8, piega=20, via=1), dict(chiuso=1.0, via=1), dict(chiuso=1.0, via=1), dict(chiuso=1.0, via=1),
        dict(_LARGO, chiuso=0.5, via=1, urla=1), dict(_LARGO, urla=1, balla=0.2, lontani=0.6, schiocca=1), dict(_LARGO, urla=1, balla=0.5, lontani=0.6), dict(balla=0.8)], False),
    # schiocca le dita: si spengono le luci, e resta solo un cerchio
    "occhio_di_bue": _mosse.serie(_B, [
        dict(piega=6, braccio_r=(120, 14, 30), lampo=True, balla=0.0), dict(piega=0, braccio_r=(162, 10, 10), lampo=True, balla=0.1), dict(piega=-4, braccio_r=(172, 8, 4), lampo=True, balla=0.2, testa_off=(0, 0, 1)),
        dict(piega=-4, braccio_r=(172, 8, 4), schiocca=1, balla=0.3, spente=1, urla=1), dict(piega=6, braccio_r=(110, 30, 20), balla=0.4, spente=1), dict(_LARGO, balla=0.5, spente=1, lampo=True), dict(piega=0, braccio_r=(172, 8, 4), schiocca=1, balla=0.6, spente=1, urla=1),
        dict(piega=6, braccio_r=(110, 30, 20), balla=0.7, spente=1), dict(_LARGO, balla=0.8, spente=1, lampo=True), dict(piega=0, braccio_r=(172, 8, 4), schiocca=1, balla=0.9, spente=1, urla=1), dict(piega=8, braccio_r=(80, 34, 30), balla=0.0), dict(balla=0.1)], False),
    # apre le braccia e gira su se stesso: le marionette gli volano attorno come una giostra
    "giostra": _mosse.serie(_B, [
        dict(piega=10, gira=-20, braccio_l=(60, 40, 40), braccio_r=(60, 40, 40), lampo=True, balla=0.1), dict(_LARGO, gira=-40, lampo=True, balla=0.3), dict(_LARGO, gira=-56, lampo=True, balla=0.5, piega=-3), dict(_LARGO, gira=-60, lampo=True, balla=0.6, piega=-4),
        *[dict(_LARGO, gira=-60 + a, via=1, svolazza=1, urla=1, braccio_l=(92, 84, 0), braccio_r=(92, 84, 0)) for a in (90, 180, 270, 360, 450, 540)],
        dict(_LARGO, piega=14, inclina=8, balla=0.3, lontani=0.6), dict(piega=20, inclina=-5, balla=0.6), dict(balla=0.9)], False),
}


def disegna(tela, v, g, posa):
    if (posa.get("chiuso") or 0) >= 0.9:
        sipario(tela, v.cx, v.piedi, 1.0)
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
