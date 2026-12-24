"""La Santa Quiete (boss segreto dell'isola del relitto), a griglia, cella 192: la nave che seguiva la luna. La notte che la luna
si spense l'equipaggio scese uno alla volta a cercare la corrente, e lei non ha mai smesso di tenere accese le lanterne. Un
galeone fantasma nero e verde di alghe, le vele grigie strappate, sette lanterne color ambra; la polena e' una santa di legno
col dito sulle labbra. Naviga su un lembo di nebbia anche dove il mare non c'e'. Spara a tutto quello che ha una luce, getta
un'ancora che ti trascina, porta con se' la marea, e semina lanterne che non vanno toccate. Quando affonda si spengono una
alla volta, e l'ultima resta a galla. Pose sue.
"""
import numpy as np
from PIL import Image, ImageDraw

from . import _mosse
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True             # boss_ammiraglia_vuota_<anim>.png (US-1516)
CELLA, PIEDI = 192, 50
SCAFO = Rampa("ink", "teal_d", "green_d")
SCAFO_L = Rampa("teal_d", "green_d", "green_m")
LEGNO = Rampa("ink", "brown_dd", "brown_d")
VELA = Rampa("slate_d", "slate", "grey")
VELA_L = Rampa("slate", "grey", "grey_l")
ORO = Rampa("brown_d", "orange_d", "amber")
LUME = Rampa("orange", "yellow", "white")
NEBBIA = Rampa("grey", "grey_l", "white")
FERRO = Rampa("ink", "slate_d", "slate", riflesso="white")
SANTA = Rampa("tan", "cream", "white")
INK = colore("ink")


class _Nave:
    """Niente scheletro: la nave si disegna intera, coi parametri della posa."""

    def giunture(self, posa):
        return {}


CORPO = _Nave()


def pezza(tela, punti, rampa, nome, uniti=(), luce=0.33, buio=0.72):
    """Un poligono pieno a tre toni: chiaro verso sinistra in alto, scuro verso destra in basso."""
    im = Image.new("L", (tela.w, tela.h), 0)
    ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in punti], fill=255)
    mask = np.asarray(im) > 0
    if not mask.any():
        return
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    Y, X = np.mgrid[0:tela.h, 0:tela.w]
    t = 0.62 * (X - x0) / max(x1 - x0, 1) + 0.38 * (Y - y0) / max(y1 - y0, 1)
    col = np.zeros((tela.h, tela.w, 3), np.uint8)
    col[:] = rampa.toni[1]
    col[t < luce] = rampa.toni[2]
    col[t > buio] = rampa.toni[0]
    tela.metti(mask, col, nome, uniti=uniti)


def buco(tela, punti):
    """Uno strappo: si vede attraverso."""
    im = Image.new("L", (tela.w, tela.h), 0)
    ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in punti], fill=255)
    tela.a[np.asarray(im) > 0] = False


def lanterna(tela, x, y, nome, accesa=1.0):
    segmento(tela, (x, y - 5), (x, y - 5), 1.2, 1.2, FERRO, nome)
    segmento(tela, (x, y - 1), (x, y + 2), 2.8, 2.8, LUME if accesa > 0.3 else FERRO, nome, uniti=(nome,))
    if accesa > 1.1:                                   # brilla forte: i raggi
        for i in range(6):
            a = i * np.pi / 3
            segmento(tela, (x + np.cos(a) * 5, y + np.sin(a) * 5), (x + np.cos(a) * 9, y + np.sin(a) * 9), 0.9, 0.3, LUME, f"{nome}r{i}")


def ancora(tela, x, y, nome="ancora", s=1.0):
    segmento(tela, (x, y - 11 * s), (x, y + 6 * s), 1.6 * s, 1.6 * s, FERRO, nome)
    segmento(tela, (x - 5 * s, y - 7 * s), (x + 5 * s, y - 7 * s), 1.3 * s, 1.3 * s, FERRO, nome, uniti=(nome,))
    for d in (-1, 1):
        segmento(tela, (x, y + 7 * s), (x + d * 8 * s, y + 2 * s), 1.9 * s, 1.4 * s, FERRO, nome, uniti=(nome,))
        segmento(tela, (x + d * 8 * s, y + 2 * s), (x + d * 9.5 * s, y - 3 * s), 1.8 * s, 0.4, FERRO, nome, uniti=(nome,))
    segmento(tela, (x, y - 13 * s), (x, y - 13 * s), 2.4 * s, 2.4 * s, FERRO, nome, uniti=(nome,))


def fumo(tela, x, y, k, s, nome):
    """La cannonata: vampa, poi sbuffo che si allarga (`k` 0..1) verso `s`."""
    if k < 0.35:
        segmento(tela, (x, y), (x + s * 14, y), 5.0, 1.0, LUME, nome + "v")
    for i in range(4):
        r = (3 + 6 * k) * (1 - 0.12 * i)
        q = (x + s * (7 + i * 7 + 9 * k), y - 2 - k * 5 * (i % 2) + (i % 3 - 1) * 3)
        segmento(tela, q, q, r, r, NEBBIA, f"{nome}{i}")


def _vela(tela, x, y0, y1, w0, w1, gonfia, nome, chiara, lato):
    """Una vela quadra fra due pennoni, gonfia di lato, coi bordi strappati."""
    ramp = VELA_L if chiara else VELA
    g = gonfia * lato
    pezza(tela, [(x - w0, y0), (x + w0, y0), (x + w0 * 0.98 + g, (y0 + y1) / 2), (x + w1, y1 - 3), (x + w1 * 0.55, y1 + 3), (x + w1 * 0.2, y1 - 2), (x - w1 * 0.2, y1 + 4),
                 (x - w1 * 0.6, y1 - 1), (x - w1, y1 + 2), (x - w0 * 0.98 + g, (y0 + y1) / 2)], ramp, nome)
    buco(tela, [(x + w0 * 0.2, y0 + (y1 - y0) * 0.45), (x + w0 * 0.5, y0 + (y1 - y0) * 0.55), (x + w0 * 0.25, y0 + (y1 - y0) * 0.78)])
    segmento(tela, (x - w0 - 2, y0 - 1), (x + w0 + 2, y0 - 1), 1.3, 1.3, LEGNO, nome + "p")


def _santa(tela, x, y, lato):
    """La polena: una santa di legno col velo e il dito sulle labbra."""
    segmento(tela, (x, y + 2), (x - lato * -4, y + 14), 3.6, 5.0, SANTA, "santa")
    segmento(tela, (x, y - 3), (x, y - 2), 3.9, 3.6, SANTA, "santat")
    segmento(tela, (x + (0 if lato == 0 else -lato * 2), y - 5), (x + (0 if lato == 0 else -lato * 4), y + 5), 3.4, 3.0, VELA_L, "santav")
    if lato == 0:
        segmento(tela, (x, y - 2), (x, y - 1), 3.0, 2.8, SANTA, "santat", uniti=("santat", "santav"))
        for d in (-1.4, 1.4):
            segmento(tela, (x + d, y - 3), (x + d, y - 3), 0.5, 0.5, None, "santat", separa=False, colore_fisso=INK)
        segmento(tela, (x + 3, y + 7), (x + 0.5, y), 1.1, 0.8, SANTA, "dito")
    else:
        segmento(tela, (x + lato * 3, y + 7), (x + lato * 3.4, y), 1.1, 0.8, SANTA, "dito")


def _fianco(tela, cx, y, p, s):
    """Di fianco: prua verso `s` (-1 sinistra, 1 destra)."""
    r, gonfia, luci = p["rollio"], p["vele"] * 7, p["luci"]
    X = lambda u, h=0.0: cx + s * u + r * h / 40.0     # il rollio piega gli alberi
    # alberi e vele, da poppa a prua
    for i, (u, alto, w) in enumerate(((-34, 78, 15), (-2, 95, 19), (32, 82, 16))):
        segmento(tela, (X(u), y - 18), (X(u, alto), y - 18 - alto), 2.4, 1.4, LEGNO, f"albero{i}")
        for k, (a, b, q) in enumerate(((0.96, 0.60, 0.72), (0.56, 0.16, 1.0))):
            if p["affonda"] < 0.75:
                _vela(tela, X(u, alto * a), y - 18 - alto * a, y - 18 - alto * b, w * q, w * (q + 0.12), gonfia, f"vela{i}{k}", (i + k) % 2 == 0, s)
        segmento(tela, (X(u, alto), y - 18 - alto), (X(u, alto) - s * 9, y - 22 - alto), 1.6, 0.4, Rampa("purple_d", "purple", "pink"), f"fiamma{i}")
    segmento(tela, (X(54), y - 24), (X(86), y - 42), 2.2, 1.0, LEGNO, "bompresso")
    pezza(tela, [(X(54, 20), y - 30), (X(82), y - 41), (X(36, 70), y - 86)], VELA, "fiocco")
    # scafo
    pezza(tela, [(X(-66), y - 44), (X(-34), y - 36), (X(-32), y - 24), (X(30), y - 22), (X(36), y - 28), (X(62), y - 32), (X(54), y - 8), (X(40), y + 9), (X(-46), y + 9), (X(-60), y - 4)], SCAFO, "scafo")
    pezza(tela, [(X(-66), y - 44), (X(-34), y - 36), (X(-34), y - 30), (X(-64), y - 37)], SCAFO_L, "castello", uniti=("scafo",))
    for h in (-17, -8, 1):
        segmento(tela, (X(-58), y + h), (X(52), y + h + 1), 0.5, 0.5, None, "scafo", separa=False, colore_fisso=INK)
    segmento(tela, (X(-60), y - 25), (X(54), y - 21), 1.5, 1.5, ORO, "fregio")
    for i in range(3):                                 # le finestre di poppa accese
        q = (X(-58 + i * 9), y - 32 + i)
        segmento(tela, q, q, 2.0, 2.0, LUME if luci > 0.3 else FERRO, f"finestra{i}")
    for i in range(5):                                 # i portelli coi cannoni
        u = -40 + i * 19
        aperto = p["portelli"]
        segmento(tela, (X(u) - 3, y - 12), (X(u) + 3, y - 12), 3.2, 3.2, None, f"portello{i}", tappi=False, colore_fisso=INK)
        if aperto > 0.3:
            segmento(tela, (X(u), y - 12), (X(u), y - 9 + 3 * aperto), 2.8, 2.4, FERRO, f"cannone{i}")
            segmento(tela, (X(u) - 4, y - 17), (X(u) + 4, y - 17), 1.3, 1.3, SCAFO_L, f"portello{i}s")
    for i, u in enumerate((-50, -28, -6, 20, 44)):     # alghe e denti di cane
        segmento(tela, (X(u), y + 2), (X(u + 2), y + 8), 2.0, 0.8, SCAFO_L, f"alga{i}")
    _santa(tela, X(63), y - 26, s)
    _ancora(tela, X(46), y - 18, p)
    for i, (u, h) in enumerate(((-68, 52), (-34, 98), (-2, 115), (32, 102), (84, 46))):
        a = luci if p["spente"] <= i else 0.0
        lanterna(tela, X(u, h if 0 < i < 4 else 0), y - h - (6 if 0 < i < 4 else 0) + 4, f"lume{i}", a)


def _ancora(tela, x, y, p):
    k = p["ancora"]
    if k >= 2:                                         # gettata: solo la catena tesa
        return
    if k > 0.05:
        for i in range(int(3 + 7 * k)):
            segmento(tela, (x, y + i * 3), (x, y + i * 3 + 1), 1.1, 1.1, FERRO, f"catena{i}", separa=False)
    ancora(tela, x, y + 10 + 18 * k, s=0.85)


def _prua(tela, cx, y, p):
    r, gonfia, luci = p["rollio"], p["vele"] * 4, p["luci"]
    X = lambda u, h=0.0: cx + u + r * h / 32.0
    for i, (alto, w) in enumerate(((98, 34), (80, 28))):
        segmento(tela, (X(0), y - 30), (X(0, alto), y - 24 - alto), 2.6, 1.5, LEGNO, f"albero{i}")
        for k, (a, b, q) in enumerate(((0.95, 0.62, 0.74), (0.58, 0.2, 1.0))):
            if p["affonda"] < 0.75:
                _vela(tela, X(0, alto * a), y - 24 - alto * a, y - 24 - alto * b + gonfia, w * q, w * (q + 0.1), 0, f"vela{i}{k}", (i + k) % 2 == 1, 1)
    pezza(tela, [(X(-27), y - 42), (X(27), y - 42), (X(25), y - 14), (X(10), y + 9), (X(-10), y + 9), (X(-25), y - 14)], SCAFO, "scafo")
    pezza(tela, [(X(-29), y - 45), (X(29), y - 45), (X(27), y - 36), (X(-27), y - 36)], SCAFO_L, "murata", uniti=("scafo",))
    for h, w in ((-28, 24), (-19, 24), (-10, 20), (-1, 14)):
        segmento(tela, (X(-w), y + h), (X(0), y + h + 5), 0.5, 0.5, None, "scafo", separa=False, colore_fisso=INK)
        segmento(tela, (X(0), y + h + 5), (X(w), y + h), 0.5, 0.5, None, "scafo", separa=False, colore_fisso=INK)
    segmento(tela, (X(0), y - 40), (X(0), y + 8), 2.0, 1.4, LEGNO, "dritto")
    for i, s in enumerate((-1, 1)):                    # due cannoni di caccia
        segmento(tela, (X(s * 15), y - 27), (X(s * 15), y - 27), 3.6, 3.6, None, f"portello{i}", colore_fisso=INK)
        if p["portelli"] > 0.3:
            segmento(tela, (X(s * 15), y - 27), (X(s * 15), y - 23), 3.0, 2.6, FERRO, f"cannone{i}")
            segmento(tela, (X(s * 15), y - 23), (X(s * 15), y - 23), 1.4, 1.4, None, f"cannone{i}", separa=False, colore_fisso=INK)
    _santa(tela, X(0), y - 38, 0)
    segmento(tela, (X(0), y - 47), (X(0), y - 58), 2.6, 1.6, LEGNO, "bompresso")
    _ancora(tela, X(-21), y - 30, p)
    for i, (u, h) in enumerate(((-31, 50), (31, 50), (0, 128), (-38, 84), (38, 84))):
        lanterna(tela, X(u, h if i > 1 else 0), y - h + 2, f"lume{i}", luci if p["spente"] <= i else 0.0)


def _poppa(tela, cx, y, p):
    r, luci = p["rollio"], p["luci"]
    X = lambda u, h=0.0: cx + u + r * h / 32.0
    for i, (alto, w) in enumerate(((80, 28), (98, 34))):
        segmento(tela, (X(0), y - 40), (X(0, alto), y - 24 - alto), 2.6, 1.5, LEGNO, f"albero{i}")
        for k, (a, b, q) in enumerate(((0.95, 0.62, 0.74), (0.58, 0.28, 1.0))):
            if p["affonda"] < 0.75:
                _vela(tela, X(0, alto * a), y - 24 - alto * a, y - 24 - alto * b, w * q, w * (q + 0.1), 0, f"vela{i}{k}", (i + k) % 2 == 0, 1)
    pezza(tela, [(X(-25), y - 58), (X(25), y - 58), (X(30), y - 30), (X(24), y - 4), (X(11), y + 9), (X(-11), y + 9), (X(-24), y - 4), (X(-30), y - 30)], SCAFO, "scafo")
    pezza(tela, [(X(-27), y - 63), (X(27), y - 63), (X(26), y - 55), (X(-26), y - 55)], SCAFO_L, "coronamento", uniti=("scafo",))
    for riga, (h, n, w) in enumerate(((-47, 4, 17), (-34, 5, 21))):   # la galleria di finestre accese
        for i in range(n):
            u = -w + 2 * w * i / (n - 1)
            segmento(tela, (X(u), y + h - 2), (X(u), y + h + 2), 3.0, 3.0, LUME if luci > 0.3 and p["spente"] < 3 else FERRO, f"fin{riga}{i}", tappi=False)
        segmento(tela, (X(-w - 6), y + h + 6), (X(w + 6), y + h + 6), 1.2, 1.2, ORO, f"balaustra{riga}")
    segmento(tela, (X(-14), y - 20), (X(14), y - 20), 3.2, 3.2, ORO, "targa")
    segmento(tela, (X(-9), y - 20), (X(9), y - 20), 0.6, 0.6, None, "targa", separa=False, colore_fisso=INK)
    segmento(tela, (X(0), y - 14), (X(0), y + 9), 2.6, 3.0, LEGNO, "timone")
    for i, (u, h) in enumerate(((-28, 68), (28, 68), (0, 74), (-38, 84), (38, 84))):
        lanterna(tela, X(u, 0 if i < 3 else h), y - h + 2, f"lume{i}", luci if p["spente"] <= i else 0.0)


def _acqua(tela, cx, y, largo, fase, k=1.0):
    """Il lembo di nebbia su cui galleggia: riccioli bianchi che scorrono davanti allo scafo."""
    n = max(5, int(largo / 9))
    for i in range(n):
        t = (i + fase) % n
        u = -largo + 2 * largo * t / n
        q = (cx + u, y + 6 + np.sin(t * 1.9) * 2 + 3 * (1 - (u / largo) ** 2))
        r = (4.4 + 1.6 * np.sin(i * 2.3)) * k * (1 - 0.35 * abs(u / largo))
        segmento(tela, q, (q[0] + 5, q[1] + 0.6), r, r * 0.8, NEBBIA, f"nebbia{i}")


_P = dict(bob=0.0, rollio=0.0, vele=0.5, luci=1.0, portelli=0.0, ancora=0.0, affonda=0.0, spente=0, spari=0.0, onda=0.0, fase=0.0, finita=0)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    cx, y = v.cx, v.piedi - 6
    lato = {"left": -1, "right": 1}.get(v.dir, 0)
    if p["finita"]:                                    # e' andata: un cerchio d'acqua ferma e l'ultima lanterna a galla
        for i in range(10):
            a = i * 2 * np.pi / 10
            segmento(tela, (cx + np.cos(a) * 34, y + 2 + np.sin(a) * 9), (cx + np.cos(a + 0.4) * 34, y + 2 + np.sin(a + 0.4) * 9), 1.6, 1.0, NEBBIA, f"cerchio{i}")
        lanterna(tela, cx, y - 1, "ultima", 1.3 if p["finita"] < 2 else 1.0)
        return
    giu = p["affonda"] * 128
    yy = y + p["bob"] + giu
    if lato:
        _fianco(tela, cx, yy, p, lato)
    elif v.dir == "down":
        _prua(tela, cx, yy, p)
    else:
        _poppa(tela, cx, yy, p)
    taglio = int(y + 8)
    if giu:                                            # sotto il pelo dell'acqua non si vede
        tela.a[taglio:] = False
    if p["spari"]:                                     # la bordata: un cannone dopo l'altro
        for i in range(5 if lato else 2):
            k = p["spari"] * 1.8 - i * 0.2
            if 0 < k < 1:
                if lato:
                    fumo(tela, cx + lato * (-40 + i * 19), yy - 6, k, lato * (0.4 if i % 2 else 0.7), f"spara{i}")
                else:
                    fumo(tela, cx + (-1, 1)[i] * 15, yy - 20, k, (-1, 1)[i] * 0.5, f"spara{i}")
    largo = (62 if lato else 34) * (1 - 0.3 * p["affonda"])
    _acqua(tela, cx, y, largo, p["fase"] * 5, 1.0 + 0.7 * p["onda"])
    if p["onda"] > 0.15:                               # la marea che le sale davanti, con la cresta di schiuma
        acqua, n = Rampa("blue_d", "blue", "cyan"), 13
        cima = [(cx - largo - 8 + (2 * largo + 16) * i / (n - 1), y + 9 - p["onda"] * (12 + 5 * np.sin(i * 1.25 + p["fase"] * 7))) for i in range(n)]
        pezza(tela, cima + [(cx + largo + 12, y + 14), (cx - largo - 12, y + 14)], acqua, "onda", luce=0.3, buio=0.8)
        for i in range(0, n - 1):
            segmento(tela, cima[i], cima[i + 1], 1.8, 1.8 if i % 2 else 2.8, NEBBIA, "cresta", uniti=("onda", "cresta"))


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(bob=b, rollio=r, fase=i / 6, vele=0.4 + 0.1 * (i % 3)) for i, (b, r) in enumerate(((0, 0), (1, 2), (2, 3), (2, 0), (1, -2), (0, -3)))], True),
    "walk": _mosse.serie(_B, [dict(bob=1.5 * np.sin(i * np.pi / 4), rollio=3.5 * np.sin(i * np.pi / 4 + 0.6), fase=i / 4, vele=1.0) for i in range(8)], True),
    "anticipo": _mosse.serie(_B, [dict(rollio=-4, luci=1.0, portelli=0.4, fase=0.1), dict(rollio=-7, luci=1.3, portelli=0.8, fase=0.2, vele=0.2), dict(rollio=-9, luci=1.3, portelli=1, fase=0.3, vele=0.1), dict(rollio=-10, luci=1.3, portelli=1, fase=0.4, vele=0.1)], False),
    "attack": _mosse.serie(_B, [dict(rollio=2, luci=1.3, portelli=1, spari=0.3, fase=0.5), dict(rollio=9, portelli=1, spari=0.5, fase=0.6, vele=1), dict(rollio=11, portelli=1, spari=0.7, fase=0.7, vele=1), dict(rollio=8, portelli=1, spari=0.9, fase=0.8), dict(rollio=2, portelli=0.6, fase=0.9), dict(fase=1.0)], False),
    "stagger": _mosse.serie(_B, [dict(rollio=14, bob=3, luci=0.2, fase=0.1, vele=0), dict(rollio=-12, bob=6, luci=1.2, fase=0.3, vele=0), dict(rollio=8, bob=4, luci=0.2, fase=0.6, vele=0.1), dict(rollio=-4, bob=1, fase=0.9)], False),
    "death": _mosse.serie(_B, [dict(rollio=12, bob=2, vele=0, fase=0.1), dict(rollio=16, affonda=0.08, vele=0, spente=1, fase=0.3), dict(rollio=20, affonda=0.2, vele=0, spente=1, fase=0.5), dict(rollio=17, affonda=0.36, vele=0, spente=2, fase=0.7), dict(rollio=20, affonda=0.54, vele=0, spente=3, fase=0.9),
        dict(rollio=16, affonda=0.72, vele=0, spente=4, fase=0.1), dict(rollio=10, affonda=0.9, vele=0, spente=5, fase=0.3), dict(finita=1), dict(finita=1.5), dict(finita=2)], False),
    # apre i portelli e spara tutta la fiancata, un pezzo dopo l'altro
    "bordata": _mosse.serie(_B, [dict(rollio=-3, portelli=0.3, luci=1.3), dict(rollio=-6, portelli=0.7, luci=1.3, fase=0.1), dict(rollio=-9, portelli=1, luci=1.3, fase=0.2), dict(rollio=-10, portelli=1, luci=1.3, fase=0.3), dict(rollio=2, portelli=1, spari=0.15, fase=0.4), dict(rollio=6, portelli=1, spari=0.35, fase=0.5),
        dict(rollio=8, portelli=1, spari=0.55, fase=0.6), dict(rollio=9, portelli=1, spari=0.75, fase=0.7), dict(rollio=7, portelli=1, spari=0.95, fase=0.8), dict(rollio=2, portelli=0.5, fase=0.9), dict(fase=1.0)], False),
    # cala l'ancora, la fa dondolare e la scaglia; poi il verricello la tira indietro
    "ancora": _mosse.serie(_B, [dict(ancora=0.3, rollio=3, luci=1.3), dict(ancora=0.8, rollio=-5, luci=1.3, fase=0.1), dict(ancora=1.0, rollio=8, luci=1.3, fase=0.2), dict(ancora=1.0, rollio=-11, luci=1.3, fase=0.3), dict(ancora=2, rollio=13, bob=3, fase=0.4), dict(ancora=2, rollio=9, bob=4, fase=0.5),
        dict(ancora=2, rollio=-4, bob=2, fase=0.6, vele=0), dict(ancora=2, rollio=-8, bob=1, fase=0.7, vele=0), dict(ancora=1.0, rollio=-5, fase=0.8), dict(ancora=0.4, rollio=2, fase=0.9), dict(fase=1.0)], False),
    # la campana di bordo, otto colpi: arriva la marea che lei aspettava
    "alta_marea": _mosse.serie(_B, [dict(bob=2, luci=1.3, onda=0.2), dict(bob=-2, rollio=4, luci=1.3, onda=0.5, fase=0.1), dict(bob=-6, rollio=-4, luci=1.3, onda=0.8, fase=0.3), dict(bob=-6, rollio=3, luci=1.3, onda=1.0, fase=0.5, vele=1),
        *[dict(bob=-8 + 3 * (i % 2), rollio=5 * (-1) ** i, onda=1.0, fase=0.6 + i * 0.2, vele=1) for i in range(5)], dict(bob=-3, onda=0.5, fase=0.7), dict(fase=0.9, onda=0.1)], False),
    # tutte le lanterne si accendono forte, e lei ne semina altre attorno
    "lanterne": _mosse.serie(_B, [dict(luci=0.2, vele=0.2), dict(luci=0.2, vele=0.1, rollio=-3), dict(luci=1.3, rollio=-5, vele=0.4, fase=0.2), dict(luci=1.4, bob=-3, vele=0.8, fase=0.3), dict(luci=1.4, bob=-5, vele=1, rollio=4, fase=0.4), dict(luci=1.4, bob=-4, vele=1, rollio=6, fase=0.5),
        dict(luci=1.3, bob=-2, vele=0.8, rollio=3, fase=0.6), dict(luci=1.2, rollio=-2, fase=0.7), dict(fase=0.9)], False),
}
