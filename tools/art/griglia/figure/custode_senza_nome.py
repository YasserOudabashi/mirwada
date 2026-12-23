"""Il Custode senza Nome (boss delle catacombe), a griglia, cella 160: era la moglie del Primo Necroforo, l'unica che lui non
riusci' a seppellire. Un'armatura nera alta come due uomini, vuota: dentro l'elmo solo una luce fredda. In testa il velo
bianco da vedova con i fiori secchi; al braccio il coperchio della sua bara, con la targa dove manca il nome; nella destra
una campana da morto appesa a una catena. Suona e il rintocco va e poi torna; fa crescere le lapidi attorno a te; ti spinge
via dalla porta con il coperchio; e quando si apre, dentro non c'e' nessuno: ci sono le mani di tutti quelli che ha
rimandato indietro. Quando muore si inginocchia, e il coperchio finalmente la copre. Pose sue.
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

NEL_GIOCO = True             # boss_custode_senza_nome_<anim>.png (US-1512)
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=24.0, busto=26.0, spalle=13.0, fianchi=6.0, braccio=12.0, avambraccio=12.0,
              coscia=12.0, stinco=12.0, piede=4.5, collo=2.0)
R = {"pelle": Rampa("slate_d", "slate", "grey", riflesso="white"), "ferro": Rampa("ink", "slate_d", "slate"),
     "acciaio": Rampa("slate_d", "slate", "grey", riflesso="white"), "velo": Rampa("grey", "grey_l", "white"),
     "bara": Rampa("brown_dd", "brown_d", "brown"), "ottone": Rampa("brown_d", "orange_d", "amber", riflesso="yellow"),
     "anima": Rampa("blue_d", "cyan", "white"), "fiori": Rampa("purple", "pink", "cream"), "cuoio": Rampa("ink", "brown_dd", "brown_d"),
     "sangue": Rampa("blue_d", "cyan", "white"), "luce": Rampa("blue", "cyan", "white"), "gonna": Rampa("ink", "navy", "slate_d")}
M = {"K": colore("ink")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=17.0, sciarpa=False, fiale=False, busto="ferro", braccio="ferro", avambraccio="acciaio",
         gamba="ferro", piede="acciaio", camicia=None, larghezza=(12.5, 14.5), spessore=2.4, testa_su=10.0,
         arma=dict(manico=8.0, guardia=0, lama=0, spessa=(1.4, 1.4), punta=0, rampa="ottone", elsa="cuoio", metallo="acciaio"))
FREDDO = colore("cyan")


def _elmo(tela, v, g, posa):
    """L'elmo chiuso con la fessura, la luce dentro, il velo lungo fino alla vita e la corona di fiori secchi."""
    c = g["testa"] + g["su"] * 9.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)
    avanti = np.cross(g["su"], g["destra"])
    o = posa.get("velo") or 0

    def dietro():
        a, b = v.xy(c + g["su"] * 5 - avanti * 3), v.xy(c - g["su"] * 24 - avanti * (9 + abs(o)))
        largo = 11.0 if lato == 0 else 7.0
        segmento(tela, a, (b[0] + o * 1.5 - lato * 3, b[1]), largo, largo + 3.5, R["velo"], "velo", tappi=False, piatto=0.5)
        for dx in (-5, 0, 5):                          # le pieghe
            segmento(tela, (a[0] + dx * 0.8, a[1] + 6), (b[0] + dx * 1.5 + o * 1.5 - lato * 3, b[1] - 1), 0.5, 0.5, None, "velo", separa=False,
                     colore_fisso=colore("grey"))

    def f():
        x, y = v.xy(c)
        segmento(tela, (x, y - 1), (x + lato, y + 6), 10.0, 8.6, R["acciaio"], "elmo")
        if v.dir != "up":
            mx = x + lato * 4
            segmento(tela, (mx - (5 if lato == 0 else 4), y + 1), (mx + (5 if lato == 0 else 3), y + 1), 1.5, 1.5, None, "elmo", separa=False, colore_fisso=colore("ink"))
            for ox in ((-3, 3) if lato == 0 else (lato * 1.5,)):
                segmento(tela, (mx + ox, y + 1), (mx + ox, y + 1), 1.3 if posa.get("lampo") else 0.9, 1.3 if posa.get("lampo") else 0.9, None, "elmo",
                         separa=False, colore_fisso=colore("white") if posa.get("lampo") else FREDDO)
            for k in range(3):                         # le feritoie del respiro
                segmento(tela, (mx - 2 + k * 2, y + 6), (mx - 2 + k * 2, y + 9), 0.4, 0.4, None, "elmo", separa=False, colore_fisso=colore("ink"))
            for s in ((-1, 1) if lato == 0 else (-lato,)):   # il velo ai lati del viso
                segmento(tela, (x + s * 9, y - 6), (x + s * 11 + o, y + 14), 2.6, 3.2, R["velo"], f"velo{s}", tappi=False)
        else:
            segmento(tela, (x, y - 4), (x, y + 8), 10.0, 11.5, R["velo"], "velo", uniti=("velo",), piatto=0.4)
        for k in range(7):                             # la corona di fiori
            a = np.pi * (k + 0.5) / 7
            q = (x - np.cos(a) * 9.5, y - 5 - np.sin(a) * 4.5)
            segmento(tela, q, q, 2.0, 2.0, R["fiori"] if k % 2 else R["bara"], f"fiore{k}")
    tela_dietro = (v.prof(g["testa"]) - (3.0 if v.dir != "up" else -2.0), 1.6, dietro)
    return tela_dietro, (v.prof(g["testa"]) + 1.4, 3, f)


def _velo(tela, v, g, posa):
    return _elmo(tela, v, g, posa)[0]


def _testa(tela, v, g, posa):
    return _elmo(tela, v, g, posa)[1]


def _coperchio(tela, x, y, alto, largo, nome="bara", incl=0.0):
    """Il coperchio della bara visto di faccia: stretto in alto, largo alle spalle, stretto ai piedi; targa vuota e chiodi."""
    s = np.sin(incl)
    p = lambda t, dx=0.0: (x + dx + s * alto * (0.5 - t), y - alto / 2 + alto * t)
    segmento(tela, p(0.0), p(0.28), largo * 0.62, largo, R["bara"], nome, tappi=False, piatto=0.6)
    segmento(tela, p(0.28), p(1.0), largo, largo * 0.6, R["bara"], nome, tappi=False, piatto=0.6, uniti=(nome,))
    for q, w in ((0.04, 0.58), (0.28, 0.86), (0.96, 0.52)):         # tre fasce di ferro
        segmento(tela, p(q, -largo * w), p(q, largo * w), 1.0, 1.0, R["acciaio"], nome, separa=False)
    a = p(0.46)
    segmento(tela, (a[0] - largo * 0.42, a[1]), (a[0] + largo * 0.42, a[1]), 2.6, 2.6, R["ottone"], nome, separa=False)
    segmento(tela, (a[0] - largo * 0.34, a[1]), (a[0] + largo * 0.34, a[1]), 1.2, 1.2, None, nome, separa=False, colore_fisso=colore("yellow"))


def _scudo(tela, v, g, posa):
    """Il coperchio al braccio sinistro. `scudo` = (dx, avanti, alto) dalla mano; `piantato`: la base tocca terra."""
    dx, dy, dz = posa.get("scudo") or (0, 5, -4)
    p = g["mano_l"] + np.array([dx, dy, dz], float)
    if posa.get("piantato"):
        p[2] = 24.0

    def f():
        if (posa.get("sepolta") or 0) >= 1:
            return
        x, y = v.xy(p)
        if v.dir in ("left", "right"):                 # di taglio: una lastra spessa
            k = 1 if v.dir == "right" else -1
            t = np.radians(posa.get("tilt") or 0) * k
            a, b = (x + np.sin(t) * 23, y - 23 * np.cos(t)), (x - np.sin(t) * 23, y + 23 * np.cos(t))
            segmento(tela, a, b, 3.6, 3.6, R["bara"], "bara", tappi=False)
            for q in (0.08, 0.32, 0.92):
                c = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
                segmento(tela, (c[0] - 3, c[1]), (c[0] + 3, c[1]), 1.0, 1.0, R["acciaio"], "bara", separa=False)
        else:
            _coperchio(tela, x, y, 46.0, 13.0, incl=np.radians(posa.get("tilt") or 0) * 0.3)
    return (v.prof(p) + (3.0 if v.dir != "up" else 0.0), 3.4, f)


def _campana(tela, v, g, posa):
    """La campana da morto appesa al manico: penzola, o tende la catena nella botta (`tesa` 0..1). `suona`: vibra."""
    d = g["arma_d"]
    punta = g["arma_pomo"] + d * 9.0
    k = posa.get("tesa") or 0
    giu = np.array([0, 0, -1.0]) * (1 - k) + d * k
    giu = giu / max(np.linalg.norm(giu), 1e-6)
    s = np.array([np.sin(np.radians(posa.get("dondola") or 0)), 0, 0]) * (1 - k)
    giu = (giu + s) / np.linalg.norm(giu + s)
    c = punta + giu * 9.0

    def f():
        if (posa.get("sepolta") or 0) >= 1:
            return
        for i in range(3):
            q = v.xy(punta + giu * (2 + i * 3))
            segmento(tela, q, q, 1.5, 1.5, R["acciaio"], f"anello{i}")
        a, b = v.xy(c), v.xy(c + giu * 12)
        segmento(tela, a, b, 3.6, 7.0, R["ottone"], "campana", tappi=False)
        segmento(tela, a, a, 3.4, 3.4, R["ottone"], "campana", uniti=("campana",))
        segmento(tela, v.xy(c + giu * 9), v.xy(c + giu * 9), 1.0, 1.0, None, "campana", separa=False, colore_fisso=colore("brown_d"))
        e = v.xy(c + giu * 15)
        segmento(tela, e, e, 2.0, 2.0, R["acciaio"], "batacchio")
        if posa.get("suona"):
            for i, r in enumerate((11, 15)):
                for s2 in (-1, 1):
                    m = v.xy(c + giu * 6)
                    for j in range(3):
                        an = (j - 1) * 0.35
                        q = (m[0] + s2 * np.cos(an) * r, m[1] + np.sin(an) * r)
                        segmento(tela, q, q, 0.9, 0.9, None, f"onda{i}{s2}{j}", separa=False, colore_fisso=colore("yellow"))
    return (v.prof(c) + 1.0, 3.6, f)


def _apertura(tela, v, g, posa):
    """La corazza che si apre (`apri` 0..1): due battenti, il buio, le facce e le mani di chi ha rimandato indietro."""
    k = posa.get("apri") or 0
    avanti = np.cross(g["su"], g["destra"])
    c = g["spalle_c"] - g["su"] * 10 + avanti * 9

    def f():
        if not k or v.dir == "up":
            return
        x, y = v.xy(c)
        lato = {"left": -1, "right": 1}.get(v.dir, 0)
        w = (8.5 if lato == 0 else 4.5) * min(1, k * 1.3)
        segmento(tela, (x, y - 9), (x, y + 10), w, w * 0.9, None, "buio", colore_fisso=colore("ink"))
        for i, (dx, dy) in enumerate(((-4, -6), (3, -2), (-2, 4), (4, 8))):    # le facce, due occhi e una bocca
            if lato and i % 2:
                continue
            q = (x + dx * (1 if lato == 0 else 0.3), y + dy)
            segmento(tela, q, q, 2.6 * k, 2.8 * k, R["anima"], f"faccia{i}", separa=False)
            for ox in (-1, 1):
                segmento(tela, (q[0] + ox, q[1] - 0.6), (q[0] + ox, q[1] - 0.6), 0.5, 0.5, None, f"faccia{i}", separa=False, colore_fisso=colore("ink"))
        for s in ((-1, 1) if lato == 0 else (lato,)):   # i battenti
            a = (x + s * (w + 3 * k), y - 11)
            segmento(tela, a, (a[0] + s * 2 * k, y + 11), 3.4, 3.0, R["acciaio"], f"battente{s}", tappi=False)
        fase = posa.get("mani") or 0
        for i in range(5):                             # le mani che escono
            t = min(1.0, fase * 1.2 - i * 0.12)
            if t <= 0:
                continue
            q0 = c + avanti * 2 + g["destra"] * (i - 2) * 2.6 - g["su"] * (i % 3) * 4
            q1 = q0 + avanti * 24 * t + g["destra"] * (i - 2) * 6 * t + np.array([0, 0, (i % 2) * 7 - 5]) * t
            segmento(tela, v.xy(q0), v.xy(q1), 1.5, 1.2, R["anima"], f"spettro{i}")
            for e in (-1, 0, 1):
                z = q1 + avanti * 3.4 + g["destra"] * e * 2.0 + np.array([0, 0, e * 1.6])
                segmento(tela, v.xy(q1), v.xy(z), 0.9, 0.5, R["anima"], f"spettro{i}", uniti=(f"spettro{i}",))
    return (v.prof(c) + 2.5, 3.2, f)


def _spallacci(tela, v, g, posa):
    """Gli spallacci a due piastre con la punta, e sulla corazza chiusa la fessura coi chiodi e il lucchetto."""
    def f():
        for lato in "lr":
            x, y = v.xy(g[f"spalla_{lato}"])
            s = -1 if x < v.cx else 1
            segmento(tela, (x - 1, y + 3), (x + 1, y + 3), 5.6, 5.6, R["acciaio"], f"spallaccio{lato}")
            segmento(tela, (x, y - 1), (x, y - 1), 5.4, 5.4, R["ferro"], f"spallaccio{lato}2")
            segmento(tela, (x + s * 2, y - 4), (x + s * 5, y - 10), 1.8, 0.4, R["acciaio"], f"punta{lato}")
        if v.dir == "down" and not posa.get("apri"):
            a, b = v.xy(g["collo"] - g["su"] * 5), v.xy(g["bacino"] + g["su"] * 3)
            segmento(tela, a, b, 0.5, 0.5, None, "fessura", separa=False, colore_fisso=colore("ink"))
            for t in (0.2, 0.5, 0.8):
                for dx in (-3, 3):
                    q = (a[0] + (b[0] - a[0]) * t + dx, a[1] + (b[1] - a[1]) * t)
                    segmento(tela, q, q, 0.8, 0.8, None, "fessura", separa=False, colore_fisso=colore("grey_l"))
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 2)
            segmento(tela, m, m, 2.2, 2.2, R["ottone"], "lucchetto")
    return (v.prof(g["spalle_c"]) + (4.0 if v.dir != "up" else -1.0), 2.8, f)


def _spiriti(tela, v, g, posa):
    """Il freddo che le esce dalle giunture: fiammelle che salgono (`fiato`: fase, in ciclo ogni 1)."""
    fase = posa.get("fiato") or 0

    def f():
        if (posa.get("sepolta") or 0) >= 1:
            return
        for i, k in enumerate(("spalla_l", "spalla_r", "gomito_r", "ginocchio_l")):
            t = (fase + i * 0.27) % 1.0
            x, y = v.xy(g[k])
            q = (x + np.sin(t * 7 + i) * 2.5, y - 3 - t * 13)
            segmento(tela, q, (q[0], q[1] - 2.4 * (1 - t)), 1.7 * (1 - t) + 0.4, 0.4, R["anima"], f"fiato{i}", separa=False)
    return (60, 5, f)


EXTRA = (_velo, _spallacci, _testa, _scudo, _campana, _apertura, _spiriti, _mosse.crepe, _mosse.sassi)
_B = dict(piega=4, gamba_l=(4, 8, 6), gamba_r=(-4, 8, 6), braccio_l=(34, 22, 40), braccio_r=(26, 24, 20), arma=(10, 20), presa=6.0)
_GUARDIA = dict(piega=18, gira=-24, braccio_l=(70, -4, 30), scudo=(3, 8, -9), gamba_l=(34, 9, 44), gamba_r=(-20, 10, 20))
_SU = dict(braccio_r=(150, 18, 14), arma=(40, 0), tesa=0.2)
_GIU = dict(piega=30, braccio_r=(72, 4, 6), arma=(-34, 0), tesa=1.0, avanti=5, gamba_l=(40, 9, 50), gamba_r=(-26, 10, 12))
_APERTA = dict(piega=-3, braccio_l=(60, 74, 10), braccio_r=(60, 70, 10), arma=(-20, 40), scudo=(-8, 0, -6), gamba_l=(12, 12, 16), gamba_r=(-8, 12, 12))
ANIM = {
    "idle": _mosse.serie(_B, [dict(respiro=r, piantato=1, dondola=d, fiato=i / 6, velo=o, testa_off=(o * 0.3, 0, 0))
                              for i, (r, d, o) in enumerate(((0, 0, 0), (0.6, 10, 0.6), (1.2, 14, 1.2), (1.4, 0, 1.4), (0.8, -10, 0.8), (0.2, -14, 0.2)))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.62, 3, 0.5, 8), [
        dict(piega=9, dondola=16 * np.sin(i * np.pi / 4), fiato=i / 8, velo=np.sin(i * np.pi / 4), braccio_l=(44, 14, 36), scudo=(1, 7, -8))
        for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [
        dict(piega=8, braccio_r=(70, 30, 30), arma=(20, 20), lampo=True, dondola=10), dict(_SU, piega=6, lampo=True, dondola=-20, gamba_l=(16, 9, 20)),
        dict(_SU, piega=8, braccio_r=(164, 16, 6), arma=(60, 180), lampo=True, tesa=0.5, gamba_l=(22, 9, 28), gamba_r=(-12, 10, 12)),
        dict(_SU, piega=9, braccio_r=(168, 16, 4), arma=(50, 180), lampo=True, tesa=0.6, gamba_l=(24, 9, 32), gamba_r=(-14, 10, 14))], False),
    "attack": _mosse.serie(_B, [
        dict(_SU, piega=14, braccio_r=(150, 14, 0), arma=(60, 0), tesa=1.0, avanti=2, gamba_l=(30, 9, 36), gamba_r=(-20, 10, 12)),
        dict(_GIU, piega=26, braccio_r=(104, 6, 0), arma=(0, 0)), dict(_GIU, crepe=0.6, suona=1), dict(_GIU, piega=32, crepe=1.0, suona=1),
        dict(_GIU, piega=22, braccio_r=(60, 12, 20), arma=(-20, 10), tesa=0.4, avanti=2, crepe=0.8, gamba_l=(26, 9, 36)), dict(dondola=-12)], False),
    "stagger": _mosse.serie(_B, [
        dict(piega=-4, avanti=-3, braccio_l=(50, 50, 20), braccio_r=(50, 50, 20), apri=0.4, velo=-3, tilt=14, sangue=1.0),
        dict(piega=24, avanti=-6, apri=0.8, braccio_l=(40, 40, 30), braccio_r=(30, 40, 30), velo=-4, tilt=20, gamba_l=(30, 9, 52), gamba_r=(0, 10, 36), sangue=1.8, fiato=0.2),
        dict(piega=28, avanti=-5, apri=0.6, braccio_l=(40, 30, 30), braccio_r=(26, 30, 30), velo=-2, tilt=12, gamba_l=(28, 9, 50), gamba_r=(2, 10, 38), fiato=0.6),
        dict(piega=14, avanti=-2, apri=0.2, velo=-1, fiato=0.9)], False),
    "death": _mosse.serie(_B, [
        dict(piega=-6, avanti=-3, braccio_l=(60, 60, 10), braccio_r=(60, 60, 10), apri=0.6, velo=-3, sangue=1.4),
        dict(piega=20, apri=0.9, gamba_l=(40, 9, 70), gamba_r=(6, 10, 60), braccio_l=(40, 34, 30), braccio_r=(30, 34, 30), velo=-2, fiato=0.2),
        dict(piega=26, apri=1.0, mani=0.5, gamba_l=(70, 10, 96), gamba_r=(10, 11, 98), braccio_l=(50, 20, 40), braccio_r=(40, 20, 40), fiato=0.5, piantato=1),
        dict(piega=30, apri=1.0, mani=0.9, gamba_l=(72, 10, 98), gamba_r=(12, 11, 100), braccio_l=(56, 10, 50), braccio_r=(50, 10, 50), fiato=0.8, testa_off=(0, 1, -2), piantato=1),
        dict(piega=40, apri=0.6, gamba_l=(74, 10, 100), gamba_r=(14, 11, 102), braccio_l=(56, 6, 60), braccio_r=(52, 6, 60), testa_off=(0, 2, -3), fiato=0.3, piantato=1),
        dict(sepolta=1.0), dict(sepolta=1.35), dict(sepolta=1.7), dict(sepolta=2.0), dict(sepolta=2.0)], False),
    # alza il coperchio davanti e ci batte contro la campana: il suono va, e poi torna
    "rintocco": _mosse.serie(_B, [
        dict(_GUARDIA, piega=8, gira=0, braccio_r=(60, 40, 30), arma=(20, 40), lampo=True), dict(_GUARDIA, piega=6, gira=14, braccio_r=(80, 70, 20), arma=(10, 90), tesa=0.4, lampo=True),
        dict(_GUARDIA, piega=5, gira=22, braccio_r=(84, 84, 10), arma=(10, 110), tesa=0.7, lampo=True), dict(_GUARDIA, piega=5, gira=26, braccio_r=(86, 88, 8), arma=(10, 120), tesa=0.8, lampo=True),
        dict(_GUARDIA, piega=12, gira=0, braccio_r=(88, 34, 10), arma=(6, 0), tesa=1.0), dict(_GUARDIA, piega=16, gira=-20, braccio_r=(80, -10, 30), arma=(4, -60), tesa=0.9, suona=1),
        dict(_GUARDIA, piega=17, gira=-20, braccio_r=(76, -6, 34), arma=(4, -50), tesa=0.6, suona=1, velo=2), dict(_GUARDIA, piega=14, gira=-14, braccio_r=(70, 6, 34), arma=(6, -20), tesa=0.3, suona=1, velo=-2),
        dict(_GUARDIA, piega=12, gira=-8, braccio_r=(60, 14, 34), arma=(8, 0), suona=1, dondola=20, velo=1), dict(_GUARDIA, piega=10, gira=-4, braccio_r=(50, 18, 30), dondola=-20, suona=1), dict(dondola=10)], False),
    # pianta il coperchio nella terra con tutto il peso: attorno a te crescono le lapidi, e sotto si apre la fossa
    "lapidi": _mosse.serie(_B, [
        dict(piega=2, braccio_l=(100, 20, 20), scudo=(0, 6, 2), lampo=True), dict(piega=-3, braccio_l=(140, 16, 10), braccio_r=(120, 20, 30), arma=(60, 20), scudo=(4, 6, 4), lampo=True, velo=1),
        dict(piega=-4, braccio_l=(150, 14, 6), braccio_r=(130, 20, 30), arma=(60, 20), scudo=(5, 6, 5), lampo=True, velo=2),
        dict(piega=34, braccio_l=(70, 0, 10), braccio_r=(66, 4, 20), scudo=(5, 6, 0), piantato=1, gamba_l=(62, 10, 84), gamba_r=(0, 11, 76), avanti=2, crepe=0.5, velo=-3),
        dict(piega=38, braccio_l=(70, 0, 10), braccio_r=(66, 4, 20), scudo=(5, 6, 0), piantato=1, gamba_l=(70, 10, 92), gamba_r=(6, 11, 90), avanti=2, crepe=1.0, velo=-1),
        dict(piega=36, inclina=3, braccio_l=(70, 0, 10), braccio_r=(66, 4, 20), scudo=(5, 6, 0), piantato=1, gamba_l=(70, 10, 92), gamba_r=(6, 11, 90), avanti=2, crepe=1.0, fiato=0.2),
        dict(piega=38, inclina=-3, braccio_l=(70, 0, 10), braccio_r=(66, 4, 20), scudo=(5, 6, 0), piantato=1, gamba_l=(70, 10, 92), gamba_r=(6, 11, 90), avanti=2, crepe=1.0, fiato=0.5),
        dict(piega=34, braccio_l=(68, 0, 10), braccio_r=(60, 8, 20), scudo=(5, 6, 0), piantato=1, gamba_l=(66, 10, 86), gamba_r=(4, 11, 80), avanti=1, crepe=0.8, fiato=0.8),
        dict(piega=14, gamba_l=(26, 9, 36), gamba_r=(-6, 10, 26), piantato=1)], False),
    # si chiude dietro il coperchio e carica a testa bassa: non si passa
    "la_porta": _mosse.serie(_B, [
        dict(_GUARDIA, piega=10, gira=-10, lampo=True), dict(_GUARDIA, piega=20, avanti=-4, lampo=True, gamba_l=(26, 10, 46), gamba_r=(-26, 10, 34)),
        dict(_GUARDIA, piega=26, avanti=-6, lampo=True, gamba_l=(30, 10, 60), gamba_r=(-30, 10, 44), braccio_l=(62, -6, 46)), dict(_GUARDIA, piega=28, avanti=-7, lampo=True, gamba_l=(32, 10, 64), gamba_r=(-32, 10, 46), braccio_l=(60, -6, 50)),
        dict(_GUARDIA, piega=36, avanti=3, gamba_l=(52, 7, 46), gamba_r=(-44, 7, 16), braccio_l=(80, -4, 6), scudo=(3, 7, -11), velo=-4, braccio_r=(-20, 20, 30), arma=(-10, 180)),
        dict(_GUARDIA, piega=38, avanti=5, gamba_l=(-40, 7, 20), gamba_r=(48, 7, 50), braccio_l=(80, -4, 6), scudo=(3, 7, -11), velo=-5, braccio_r=(-24, 20, 30), arma=(-10, 180), sassi=0.4),
        dict(_GUARDIA, piega=36, avanti=5, gamba_l=(50, 7, 48), gamba_r=(-42, 7, 16), braccio_l=(80, -4, 6), scudo=(3, 7, -11), velo=-5, braccio_r=(-20, 20, 30), arma=(-10, 180), sassi=0.7),
        dict(_GUARDIA, piega=16, avanti=4, gamba_l=(44, 8, 30), gamba_r=(-14, 9, 40), braccio_l=(92, -4, 0), scudo=(3, 8, -9), velo=4, sassi=1.0),
        dict(_GUARDIA, piega=10, gira=-8, velo=1), dict()], False),
    # sposta il coperchio, apre la corazza: le mani ti prendono e ti tirano dentro; poi si richiude di colpo
    "sepoltura": _mosse.serie(_B, [
        dict(piega=8, braccio_l=(50, 40, 20), braccio_r=(50, 40, 20), lampo=True, fiato=0.1), dict(_APERTA, apri=0.3, lampo=True, fiato=0.3, tilt=8),
        dict(_APERTA, piega=-5, apri=0.6, lampo=True, fiato=0.5, tilt=14, velo=1), dict(_APERTA, piega=-6, apri=0.8, mani=0.2, lampo=True, fiato=0.7, tilt=16, velo=2),
        dict(_APERTA, piega=2, apri=1.0, mani=0.7, fiato=0.9, tilt=16, velo=3), dict(_APERTA, piega=4, apri=1.0, mani=1.0, fiato=0.1, tilt=16, velo=3),
        dict(_APERTA, piega=3, apri=1.0, mani=0.9, fiato=0.3, tilt=16, velo=3), dict(_APERTA, piega=0, apri=1.0, mani=0.4, fiato=0.5, tilt=16, velo=2),
        dict(piega=30, braccio_l=(74, -14, 30), braccio_r=(74, -14, 30), arma=(10, -40), scudo=(6, 7, -6), gamba_l=(30, 10, 50), gamba_r=(-8, 10, 40), crepe=0.7, velo=-4),
        dict(piega=32, braccio_l=(74, -14, 30), braccio_r=(74, -14, 30), arma=(10, -40), scudo=(6, 7, -6), gamba_l=(32, 10, 54), gamba_r=(-8, 10, 44), crepe=1.0, velo=-2), dict(piega=14, piantato=1)], False),
}


def _tomba(tela, v, k):
    """Sepolta (`k` 0..1): l'armatura e' un mucchio di piastre e il coperchio le cala sopra, col velo e un fiore."""
    x, y = v.cx, v.piedi
    for i, (dx, dy, r) in enumerate(((-16, -3, 6), (14, -2, 6), (-4, -7, 7), (7, -9, 6), (-10, -10, 5), (1, -2, 6))):
        segmento(tela, (x + dx, y + dy), (x + dx + 4, y + dy + 1), r, r * 0.9, R["ferro"] if i % 2 else R["acciaio"], f"piastra{i}")
    a = y - 9 - 42 * (1 - k) ** 1.5
    for n, (l, h, ramp) in enumerate(((31, 7.5, "bara"),)):
        segmento(tela, (x - l, a), (x - 12, a), h * 0.7, h, R[ramp], "bara", tappi=False)
        segmento(tela, (x - 12, a), (x + l, a), h, h * 0.65, R[ramp], "bara", tappi=False, uniti=("bara",))
    for dx, h in ((-29, 4.6), (-12, 6.8), (29, 4.4)):
        segmento(tela, (x + dx, a - h), (x + dx, a + h), 0.9, 0.9, R["acciaio"], "bara", separa=False)
    segmento(tela, (x - 4, a), (x + 10, a), 2.2, 2.2, R["ottone"], "bara", separa=False)
    if k > 0.6:
        segmento(tela, (x + 14, a - 5), (x + 26, a + 9), 4.0, 5.0, R["velo"], "velo", tappi=False)
        for i, dx in enumerate((-22, -19, -24)):
            segmento(tela, (x + dx, a - 7 - i), (x + dx, a - 7 - i), 2.0, 2.0, R["fiori"], f"fiore{i}")
    segmento(tela, (x + 37, y - 9), (x + 33, y - 2), 3.4, 6.4, R["ottone"], "campana", tappi=False)
    if k < 1:                                          # l'ultimo fiato se ne va in alto
        for i in range(4):
            q = (x - 12 + i * 8, a - 16 - (i % 2) * 9 - k * 14)
            segmento(tela, q, (q[0], q[1] - 5), 2.0, 0.5, R["anima"], f"anima{i}")


def disegna(tela, v, g, posa):
    if (posa.get("sepolta") or 0) >= 1:
        _tomba(tela, v, posa["sepolta"] - 1)
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
