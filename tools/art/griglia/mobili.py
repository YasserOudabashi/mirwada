"""I mobili degli interni a griglia (US-8C36), 64 px per casella: prendono il posto di quelli del vecchio stile (forge3d/arredi.py). Stessa mano
delle case (case.py): 3 toni, contorno pieno, il piano visto dall'alto e il davanti sotto. I mobili che raccontano una persona sola stanno in
arredi.py; qui ci sono quelli di tutti, con le varianti (colore, roba sopra), e le cose da appendere alle pareti."""
import numpy as np

from .case import K, Casa
from .figure import _libera as L
from .pixel import Rampa, colore, segmento

P = {**K, "rosa": Rampa("red", "pink", "cream"), "salvia": Rampa("teal_d", "green_d", "green_m"), "notte": Rampa("ink", "navy", "slate_d"), "vino": Rampa("brown_dd", "red_d", "red"),
     "crema": Rampa("brown", "tan", "cream"), "carbone": Rampa("ink", "brown_dd", "slate_d"), "osso": Rampa("tan", "cream", "white"), "mare": Rampa("teal_d", "blue_d", "blue"),
     "muschio": Rampa("teal_d", "green_d", "green_m"), "porpora": Rampa("purple_d", "purple", "pink")}


def _d(larg, alto, seme, prof=1):
    return Casa(larg, 1, muro=alto + (prof - 1) * 64, sopra=0, seme=seme)


def _piano(d, x, y, w, h, r, nome, spess=5, sporge=0):
    """Il piano di un mobile visto dall'alto: assi per il lungo, il bordo davanti in ombra."""
    d.assi(d.qua(x - sporge, y, w + 2 * sporge, h), r, nome, largo=9, vert=False)
    d.rett(x - sporge, y, w + 2 * sporge, 1, r.toni[2], nome)
    d.rett(x - sporge, y + h, w + 2 * sporge, spess, r.toni[0], nome + "_b", separa=True)
    d.rett(x - sporge + 1, y + h, w + 2 * sporge - 2, 1, r.toni[1], nome + "_b")


def _gambe(d, xs, y, b, r, largo=6):
    for x in xs:
        d.rett(x, y, largo, b - y, r.toni[1], f"gamba{x}", separa=True)
        d.rett(x + largo - 2, y, 2, b - y, r.toni[0], f"gamba{x}")


def _candela(d, x, y, h=9, nome=None, piatto=True):
    n = nome or f"cand{x}_{y}"
    if piatto:
        d.posa(d.ell(x, y, 5.5, 2.6), d._tre(K["ottone"], d.Y > y, d.X < x - 2), n + "p")
    d.rett(int(x - 2), int(y - h), 4, h, colore("cream"), n, separa=True)
    d.rett(int(x + 1), int(y - h), 1, h, colore("tan"), n)
    segmento(d.t, (x, y - h - 3), (x, y - h - 6), 2.0, 0.8, K["luce"], n + "f")


def _libro(d, x, y, w, r, nome, h=5):
    d.rett(x, y - h, w, h, r.toni[1], nome, separa=True)
    d.rett(x, y - h, w, 1, r.toni[2], nome)
    d.rett(x + 2, y - 2, w - 3, 1, colore("cream"), nome)


def _boccale(d, x, y, nome, r=None):
    r = r or K["legno_c"]
    d.rett(x - 4, y - 9, 8, 9, r.toni[1], nome, separa=True)
    d.rett(x - 4, y - 9, 2, 9, r.toni[2], nome)
    d.rett(x + 4, y - 7, 2, 5, r.toni[0], nome + "m", separa=True)
    d.rett(x - 4, y - 11, 8, 3, colore("white"), nome + "s", separa=True)


# --- dormire, mangiare, sedersi -----------------------------------------------------------------------------------------------

def letto(coperta="blu", bordo="calce", legno="legno_c", rattoppi=0, sfatto=False, seme=501):
    """Un letto visto dall'alto: testiera, cuscino, coperta col risvolto."""
    d = _d(1, 66, seme, 2)
    b, x, r, c = d.terra_y, d.x0 + 5, P[legno], P[coperta]
    y = b - 116
    _gambe(d, (x - 2, d.x1 - 9), b - 14, b, r)
    d.assi(d.qua(x - 1, y, 56, 108), r, "cassa_l", largo=9)
    d.posa(d.qua(x + 2, y + 8, 50, 94), d._tre(K["tela"], d.X > x + 47, d.Y < y + 12), "lenzuolo")
    L.pezza(d.t, [(x + 8, y + 12), (x + 46, y + 12), (x + 47, y + 30), (x + 7, y + 30)], P["bianco"], "cuscino")
    if sfatto:
        L.pezza(d.t, [(x + 1, y + 52), (x + 30, y + 38), (x + 53, y + 60), (x + 53, y + 103), (x + 1, y + 103)], c, "coperta")
    else:
        d.posa(d.qua(x + 1, y + 36, 52, 68), d._tre(c, (d.X > x + 46) | (d.Y % 17 == 0), (d.X < x + 6) | (d.Y % 17 == 1)), "coperta")
        d.posa(d.qua(x + 1, y + 36, 52, 9), d._tre(P[bordo], d.Y > y + 42, d.Y < y + 38), "risvolto")
    for i in range(rattoppi):
        q = (x + 8 + (i * 23) % 34, y + 56 + (i * 19) % 36)
        d.rett(q[0], q[1], 11, 10, P[("rosso", "ottone", "verde", "rosa")[i % 4]].toni[1], f"toppa{i}", separa=True)
    d.assi(d.qua(x - 3, y - 14, 60, 22), r, "testiera", largo=10)
    d.rett(x - 4, y - 17, 62, 5, r.toni[2], "testiera_c", separa=True)
    d.assi(d.qua(x - 3, b - 14, 60, 9), r, "pediera", largo=10)
    return d.fine()


def branda():
    """Un letto da campo: tela tesa, il sacco a pelo arrotolato."""
    d = _d(1, 66, 502, 2)
    b, x = d.terra_y, d.x0 + 6
    y = b - 108
    for q in (x, x + 46):
        for e in (y + 10, b - 12):
            segmento(d.t, (q, e), (q + 5, e + 11), 2, 2, K["legno"], f"p{q}{e}")
    d.posa(d.qua(x, y, 52, 98), d._tre(K["terra_c"], d.X % 13 == 0, d.X % 13 == 1), "tela")
    d.posa(d.qua(x + 2, y + 34, 48, 62), d._tre(P["muschio"], (d.X > x + 44) | (d.Y % 15 == 0), d.X < x + 7), "coperta")
    segmento(d.t, (x + 6, y + 12), (x + 46, y + 12), 9, 9, K["tela"], "rotolo", tappi=True)
    for q in (x + 14, x + 38):
        d.rett(q, y + 3, 3, 19, colore("brown_d"), "rotolo")
    return d.fine()


def tavolo(roba="cena", legno="legno_c", seme=505):
    """Un tavolo da due caselle; sopra, quello che ci si fa."""
    d = _d(2, 50, seme)
    b, r = d.terra_y, P[legno]
    _gambe(d, (d.x0 + 6, d.x1 - 12), b - 26, b, r)
    y = b - 58
    _piano(d, d.x0 + 2, y, 124, 32, r, "piano")
    x = d.x0
    if roba == "cena":
        for i, q in enumerate((x + 30, x + 96)):
            d.posa(d.ell(q, y + 17, 11, 7), d._tre(P["bianco"], d.Y > y + 21, d.Y < y + 13), f"piatto{i}")
            d.posa(d.ell(q, y + 16, 6, 3.5), d._tre(P["mattone"], d.Y > y + 17, d.Y < y + 15), f"zuppa{i}")
        segmento(d.t, (x + 56, y + 15), (x + 70, y + 12), 5, 5, K["legno_c"], "pane")
        _candela(d, x + 78, y + 24)
    elif roba == "osteria":
        for i, (q, e) in enumerate(((22, 20), (52, 14), (106, 22))):
            _boccale(d, x + q, y + e, f"boc{i}")
        for i in range(5):
            L.pezza(d.t, [(x + 66 + i * 5, y + 14 + i % 2 * 3), (x + 73 + i * 5, y + 13 + i % 2 * 3), (x + 74 + i * 5, y + 23), (x + 67 + i * 5, y + 24)], P["bianco"], f"carta{i}")
        d.rett(x + 80, y + 17, 2, 2, colore("red"), "carta3")
    elif roba == "attrezzi":
        segmento(d.t, (x + 18, y + 24), (x + 40, y + 11), 1.8, 1.8, K["legno"], "manico")
        segmento(d.t, (x + 38, y + 6), (x + 46, y + 15), 3.6, 3.6, K["ferro"], "testa")
        L.pezza(d.t, [(x + 58, y + 8), (x + 92, y + 6), (x + 93, y + 24), (x + 59, y + 26)], K["carta"], "disegno")
        for i in range(3):
            L.riga(d.t, (x + 63, y + 12 + i * 4), (x + 86 - i * 6, y + 11 + i * 4), 0.6, "blue_d", "disegno")
        d.barile(x + 108, y + 24, 0.55)
    elif roba == "carte":
        for i, (q, e, w) in enumerate(((14, 7, 34), (40, 13, 30), (76, 6, 38))):
            L.pezza(d.t, [(x + q, y + e), (x + q + w, y + e - 1), (x + q + w + 1, y + e + 15), (x + q + 1, y + e + 16)], K["carta"], f"mappa{i}")
            L.riga(d.t, (x + q + 5, y + e + 10), (x + q + w - 6, y + e + 4), 0.8, ("red", "blue_d", "green_d")[i], f"mappa{i}")
        _candela(d, x + 66, y + 10)
    elif roba == "tovaglia":
        d.posa(d.qua(x + 1, y, 126, 42), d._tre(P["rosso"], (d.X // 8 + d.Y // 8) % 2 == 0, (d.X // 8) % 2 == (d.Y // 8) % 2), "tov")
        d.posa(d.ell(x + 40, y + 18, 13, 8), d._tre(P["bianco"], d.Y > y + 22, d.Y < y + 13), "piatto")
        for i in range(4):
            L.punto(d.t, x + 34 + i * 5, y + 15 + i % 2 * 3, 3.4, P[("ottone", "rosso", "erba", "ottone")[i]], f"frutto{i}")
        d.vaso(x + 92, y + 24, K["azzurro"], 1.2)
    return d.fine()


def tavolo_tondo(roba="te", stoffa="verde", seme=506):
    d = _d(1, 50, seme)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x, b - 4), (x, b - 28), 5, 4, K["legno"], "fusto")
    segmento(d.t, (x - 13, b - 2), (x + 13, b - 2), 3, 3, K["legno"], "piede")
    y = b - 40
    if stoffa:
        r = P[stoffa]
        m = d.ell(x, y, 29, 16) | d.poli((x - 29, y), (x + 29, y), (x + 25, y + 22), (x + 12, y + 27), (x - 2, y + 24), (x - 15, y + 28), (x - 26, y + 21))
        d.posa(m, d._tre(r, (d.X > x + 18) | (d.Y > y + 12) & (d.X % 11 < 3), d.ell(x - 6, y - 4, 19, 9)), "tov")
    else:
        d.posa(d.ell(x, y + 5, 29, 16), d._tre(K["legno"], d.Y > 0, d.Y < 0), "bordo")
        d.assi(d.ell(x, y, 29, 16), K["legno_c"], "piano", largo=9)
    if roba == "te":
        segmento(d.t, (x - 9, y - 5), (x - 9, y - 1), 7, 7, P["bianco"], "teiera")
        segmento(d.t, (x - 3, y - 4), (x + 3, y - 8), 2, 1.3, P["bianco"], "becco")
        d.posa(d.ell(x + 13, y + 3, 5, 3.4), d._tre(P["bianco"], d.Y > y + 4, d.Y < y + 2), "tazza")
    elif roba == "dadi":
        _boccale(d, x - 12, y + 4, "boc")
        for i in range(2):
            d.rett(x + 4 + i * 9, y - 2 + i * 4, 6, 6, colore("white"), f"dado{i}", separa=True)
            d.rett(x + 6 + i * 9, y + i * 4, 2, 2, colore("red_d"), f"dado{i}")
    elif roba == "candela":
        _candela(d, x, y + 3, 12)
    elif roba == "sfera":
        L.punto(d.t, x, y - 7, 10, P["porpora"], "sfera")
        d.rett(x - 8, y + 2, 16, 4, colore("amber"), "base_s", separa=True)
    return d.fine()


def sedia(verso="giu", legno="legno_c", cuscino=None, seme=507):
    d = _d(1, 50, seme)
    b, x, r = d.terra_y - 6, d.cx, P[legno]
    if verso == "giu":                               # di fronte: lo schienale dietro
        _gambe(d, (x - 14, x + 9), b - 18, b, r, 5)
        d.assi(d.qua(x - 15, b - 52, 30, 30), r, "schienale", largo=10)
        d.rett(x - 16, b - 54, 32, 5, r.toni[2], "schienale_c", separa=True)
        d.assi(d.qua(x - 16, b - 27, 32, 10), P[cuscino] if cuscino else r, "seduta", largo=9, vert=False)
    else:                                            # di schiena
        _gambe(d, (x - 14, x + 9), b - 14, b, r, 5)
        d.assi(d.qua(x - 16, b - 31, 32, 10), P[cuscino] if cuscino else r, "seduta", largo=9, vert=False)
        d.assi(d.qua(x - 15, b - 42, 30, 30), r, "schienale", largo=10)
        d.rett(x - 16, b - 45, 32, 5, r.toni[2], "schienale_c", separa=True)
    return d.fine()


def sgabello():
    d = _d(1, 40, 508)
    b, x = d.terra_y - 8, d.cx
    for q in (-9, 0, 9):
        segmento(d.t, (x + q * 0.7, b - 16), (x + q, b - 1), 2, 1.7, K["legno"], f"g{q}")
    d.posa(d.ell(x, b - 16, 16, 9), d._tre(K["legno"], d.Y > 0, d.Y < 0), "bordo")
    d.assi(d.ell(x, b - 20, 16, 9), K["legno_c"], "piano", largo=8)
    return d.fine()


def panca(cuscino=None, seme=509):
    d = _d(2, 40, seme)
    b = d.terra_y - 6
    _gambe(d, (d.x0 + 10, d.x1 - 16), b - 16, b, K["legno"])
    _piano(d, d.x0 + 3, b - 30, 122, 14, P[cuscino] if cuscino else K["legno_c"], "piano")
    return d.fine()


def poltrona(stoffa="vino", seme=510):
    d = _d(1, 56, seme)
    b, x, r = d.terra_y - 4, d.cx, P[stoffa]
    d.posa(d.ell(x, b - 46, 24, 16) | d.qua(x - 24, b - 46, 48, 30), d._tre(r, d.X > x + 16, d.ell(x - 6, b - 48, 13, 9)), "schiena")
    for i in range(3):
        L.punto(d.t, x - 11 + i * 11, b - 41, 1.6, K["ottone"], f"bottone{i}")
    d.posa(d.qua(x - 18, b - 30, 36, 14), d._tre(r, d.Y > b - 19, d.Y < b - 26), "seduta")
    for e in (-1, 1):
        segmento(d.t, (x + e * 23, b - 30), (x + e * 23, b - 9), 6.5, 6.5, r, f"bracciolo{e}")
    d.posa(d.qua(x - 17, b - 16, 34, 11), d._tre(r, d.Y > b - 9, d.Y < b - 14), "davanti")
    _gambe(d, (x - 20, x + 15), b - 4, b + 1, K["legno"], 5)
    return d.fine()


# --- scrivere, tenere --------------------------------------------------------------------------------------------------------

def scaffale(cosa="libri", legno="legno", seme=520):
    """Due caselle di ripiani: libri, registri tutti uguali, merci, pozioni, attrezzi, ossa."""
    d = _d(2, 104, seme)
    b, r = d.terra_y, P[legno]
    d.assi(d.qua(d.x0 + 3, b - 106, 122, 104), K["legno_s"], "fondo", largo=13)
    ys = (b - 78, b - 48, b - 18)
    rng = np.random.RandomState(seme)
    for i, y in enumerate(ys):
        x = d.x0 + 10
        while x < d.x1 - 14:
            n = f"c{i}_{x}"
            if cosa == "libri":
                w, h = rng.randint(5, 10), rng.randint(15, 24)
                c = P[("rosso", "blu", "verde", "viola", "ottone", "vino", "mare", "legno_c")[rng.randint(8)]]
                if rng.rand() < 0.12:
                    L.pezza(d.t, [(x + 5, y - h), (x + 5 + w, y - h + 3), (x + w, y), (x, y)], c, n)
                    x += w + 6
                    continue
                d.rett(x, y - h, w, h, c.toni[1], n, separa=True)
                d.rett(x, y - h, 1, h, c.toni[2], n)
                d.rett(x, y - h + 4, w, 2, colore("amber") if rng.rand() < 0.5 else c.toni[0], n)
                x += w + 1
            elif cosa == "registri":
                c = P[("verde", "vino")[(x // 34) % 2]]
                d.rett(x, y - 21, 10, 21, c.toni[1], n, separa=True)
                d.rett(x, y - 21, 2, 21, c.toni[2], n)
                d.rett(x + 3, y - 16, 5, 6, colore("cream"), n)
                x += 11
            elif cosa == "merci":
                k = rng.randint(4)
                if k == 0:
                    d.vaso(x + 9, y, P[("cotto", "azzurro", "ottone")[rng.randint(3)]], 1.7, pianta=False, nome=n)
                elif k == 1:
                    d.cassa(x, y, 18, 14, nome=n)
                elif k == 2:
                    segmento(d.t, (x + 9, y - 8), (x + 9, y - 6), 8, 8, K["tela"], n)
                    d.rett(x + 6, y - 18, 6, 4, colore("brown"), n, separa=True)
                else:
                    for q in range(3):
                        d.rett(x + 1, y - 6 - q * 5, 17, 5, P[("rosso", "blu", "ottone")[q]].toni[1], f"{n}{q}", separa=True)
                x += 23
            elif cosa == "pozioni":
                c = P[("rosso", "azzurro", "erba", "viola", "ottone", "porpora")[rng.randint(6)]]
                L.punto(d.t, x + 6, y - 6, 6, c, n)
                d.rett(x + 4, y - 17, 4, 7, colore("grey_l"), n + "c", separa=True)
                d.rett(x + 4, y - 19, 4, 3, colore("brown"), n + "t", separa=True)
                x += 15
            elif cosa == "attrezzi":
                k = rng.randint(3)
                segmento(d.t, (x + 6, y - 2), (x + 6, y - 20), 1.8, 1.8, K["legno_c"], n)
                if k == 0:
                    segmento(d.t, (x + 1, y - 20), (x + 11, y - 20), 3.4, 3.4, K["ferro"], n + "t")
                elif k == 1:
                    L.pezza(d.t, [(x + 2, y - 24), (x + 13, y - 20), (x + 11, y - 12), (x + 5, y - 14)], K["ferro"], n + "t")
                else:
                    segmento(d.t, (x + 6, y - 16), (x + 6, y - 23), 2.4, 1.0, K["ferro"], n + "t")
                x += 16
            else:                                    # ossa e teschi
                if rng.rand() < 0.6:
                    L.punto(d.t, x + 8, y - 11, 7, P["osso"], n)
                    d.rett(x + 4, y - 6, 8, 5, colore("cream"), n + "m", separa=True)
                    for e in (5, 10):
                        d.rett(x + e, y - 12, 2, 3, colore("ink"), n)
                else:
                    segmento(d.t, (x + 2, y - 3), (x + 14, y - 5), 2, 2, P["osso"], n)
                    segmento(d.t, (x + 2, y - 8), (x + 14, y - 7), 2, 2, P["osso"], n + "b")
                x += 19
    for x in (d.x0 + 2, d.x1 - 8):
        d.rett(x, b - 108, 6, 108, r.toni[1], f"spalla{x}", separa=True)
        d.rett(x, b - 108, 1, 108, r.toni[2], f"spalla{x}")
    for i, y in enumerate(ys):
        d.rett(d.x0 + 2, y, 124, 5, r.toni[2], f"ripiano{i}", separa=True)
        d.rett(d.x0 + 2, y + 3, 124, 2, r.toni[0], f"ripiano{i}")
    d.rett(d.x0, b - 113, 128, 7, r.toni[2], "cappello", separa=True)
    d.rett(d.x0, b - 109, 128, 3, r.toni[1], "cappello")
    return d.fine()


def scrittoio(roba="registro", legno="legno", seme=522):
    """La scrivania coi cassetti: registro e timbri, il libro bianco di Enel, o le carte di chi indaga."""
    d = _d(2, 60, seme)
    b, r = d.terra_y, P[legno]
    y = b - 66
    d.assi(d.qua(d.x0 + 4, b - 32, 40, 30), r, "cassetti", largo=15, vert=False)
    for i in range(2):
        d.rett(d.x0 + 20, b - 26 + i * 14, 8, 3, colore("amber"), f"pomolo{i}", separa=True)
    _gambe(d, (d.x1 - 12,), b - 32, b, r)
    _piano(d, d.x0 + 2, y, 124, 32, r, "piano")
    x = d.x0
    if roba == "bianco":
        L.pezza(d.t, [(x + 38, y + 8), (x + 62, y + 12), (x + 62, y + 28), (x + 36, y + 25)], P["bianco"], "pag_s")
        L.pezza(d.t, [(x + 62, y + 12), (x + 87, y + 8), (x + 89, y + 25), (x + 62, y + 28)], P["bianco"], "pag_d")
        for i in range(4):
            L.riga(d.t, (x + 42, y + 13 + i * 3), (x + 57 - i % 2 * 5, y + 15 + i * 3), 0.6, "slate", "pag_s")
        segmento(d.t, (x + 72, y + 20), (x + 82, y - 4), 0.9, 2.8, P["bianco"], "penna")
        d.rett(x + 100, y + 14, 9, 10, colore("navy"), "calamaio", separa=True)
        d.lanterna(x + 18, y + 14, 1.1, nome="lume")
    elif roba == "registro":
        L.pezza(d.t, [(x + 34, y + 9), (x + 74, y + 9), (x + 76, y + 27), (x + 32, y + 27)], P["verde"], "copertina")
        d.rett(x + 38, y + 11, 32, 14, colore("cream"), "pagine", separa=True)
        for i in range(4):
            d.rett(x + 41, y + 13 + i * 3, 26, 1, colore("slate"), "pagine")
        for i in range(3):
            _libro(d, x + 88, y + 25 - i * 6, 26 - i * 3, P[("vino", "blu", "verde")[i]], f"pila{i}", 6)
        _candela(d, x + 18, y + 24, 11)
    elif roba == "carte":
        for i, (q, e, a) in enumerate(((20, 8, 3), (44, 12, -3), (70, 7, 2), (92, 13, -2))):
            L.pezza(d.t, [(x + q, y + e), (x + q + 22, y + e + a), (x + q + 21, y + e + 15 + a), (x + q - 1, y + e + 14)], K["carta"], f"foglio{i}")
            for j in range(2):
                L.riga(d.t, (x + q + 4, y + e + 4 + j * 4), (x + q + 16, y + e + 5 + j * 4), 0.6, "slate", f"foglio{i}")
        d.lanterna(x + 114, y + 12, 1.0, nome="lume")
    return d.fine()


def cassa(aperta=False, seme=530):
    d = _d(1, 50, seme)
    b, x = d.terra_y - 4, d.x0 + 8
    d.cassa(x, b, 48, 30, nome="fronte")
    _piano(d, x, b - 46, 48, 16, K["legno_c"], "coperchio", 2)
    return d.fine()


def casse():
    """Tre casse una sull'altra, una legata con la corda."""
    d = _d(1, 90, 531)
    b, x = d.terra_y - 2, d.x0 + 3
    d.cassa(x, b, 40, 30, nome="c1")
    _piano(d, x, b - 42, 40, 12, K["legno_c"], "p1", 2)
    d.cassa(x + 30, b + 1, 28, 24, r=K["legno"], nome="c2")
    _piano(d, x + 30, b - 32, 28, 9, K["legno"], "p2", 2)
    d.cassa(x + 6, b - 40, 32, 24, nome="c3")
    _piano(d, x + 6, b - 74, 32, 10, K["legno_c"], "p3", 2)
    d.rett(x + 20, b - 74, 3, 34, colore("cream"), "corda", separa=True)
    return d.fine()


def cassa_mittente():
    """La cassa senza mittente, aperta: paglia, due forme vuote (una fiala, un libro) e l'etichetta bianca."""
    d = _d(1, 50, 532)
    b, x = d.terra_y - 4, d.x0 + 7
    d.rett(x, b - 44, 50, 16, colore("brown_dd"), "dentro", separa=True)
    for i in range(15):
        q = x + 3 + i * 3.2
        segmento(d.t, (q, b - 28), (q + (i * 7 % 5 - 2) * 1.5, b - 40 - i * 5 % 6), 1, 0.8, K["ottone"], "paglia", uniti=("paglia",))
    d.rett(x + 27, b - 40, 14, 9, colore("ink"), "impronta", separa=False)
    d.posa(d.ell(x + 13, b - 35, 4, 5), d._tre(K["nero"], d.Y > 0, d.Y < 0), "impronta2", separa=False)
    d.cassa(x, b, 50, 28, nome="fronte")
    d.rett(x + 14, b - 20, 23, 12, colore("white"), "etichetta", separa=True)
    segmento(d.t, (d.x1 - 6, b), (d.x1 - 1, b - 40), 3, 3, K["legno_c"], "coperchio")
    return d.fine()


def botte():
    d = _d(1, 66, 533)
    b, x = d.terra_y - 4, d.cx
    pancia = np.abs(d.X - x) < 19 + 5 * np.sin(np.pi * np.clip((b - d.Y) / 50.0, 0, 1))
    corpo = pancia & (d.Y >= b - 50) & (d.Y < b) | d.ell(x, b - 1, 19, 6) & (d.Y >= b - 2)
    d.posa(corpo, d._tre(K["legno_c"], ((d.X - x) % 9 == 0) | (d.X > x + 13), d.X < x - 10), "corpo")
    for y in (b - 42, b - 26, b - 9):
        q = corpo & (np.abs(d.Y - y - 3 * np.cos((d.X - x) / 24.0 * 1.4)) < 2.6)
        d.posa(q, d._tre(K["ferro"], d.X > x + 8, d.X < x - 9), f"cerchio{y}")
    d.posa(d.ell(x, b - 50, 19, 8), d._tre(K["legno"], d.Y > 0, d.Y < 0), "orlo")
    d.assi(d.ell(x, b - 50, 15, 6), K["legno_c"], "sopra", largo=8)
    return d.fine()


def botti_spina():
    """Due botti coricate sul cavalletto, con la spina e il secchio sotto."""
    d = _d(2, 70, 534)
    b = d.terra_y
    for i, x in enumerate((d.x0 + 33, d.x1 - 33)):
        L.punto(d.t, x, b - 38, 29, K["legno"], f"botte{i}")
        d.assi(d.ell(x, b - 38, 24, 24), K["legno_c"], f"fondo{i}", largo=9)
        d.posa(d.ell(x, b - 38, 29, 29) & ~d.ell(x, b - 38, 26, 26), d._tre(K["ferro"], d.X > x, d.X < x - 12), f"cerchio{i}")
        d.rett(x - 2, b - 27, 5, 9, colore("amber"), f"spina{i}", separa=True)
    d.rett(d.x0 + 2, b - 12, 124, 7, K["legno"].toni[1], "cavalletto", separa=True)
    _gambe(d, (d.x0 + 6, d.x1 - 12), b - 8, b, K["legno"])
    d.rett(d.x0 + 26, b - 11, 14, 11, colore("slate"), "secchio", separa=True)
    return d.fine()


def sacchi():
    d = _d(1, 50, 535)
    b, x = d.terra_y - 3, d.cx
    for i, (q, e, s) in enumerate(((-13, 0, 1), (14, -1, .95), (1, -20, .9))):
        segmento(d.t, (x + q, b + e - 10 * s), (x + q, b + e - 17 * s), 14 * s, 11 * s, K["tela"], f"sacco{i}")
        segmento(d.t, (x + q, b + e - 28 * s), (x + q, b + e - 32 * s), 3, 5, K["tela"], f"collo{i}")
        d.rett(int(x + q - 4), int(b + e - 28 * s), 8, 2, colore("brown"), f"collo{i}")
    return d.fine()


def vaso(pianta=True, r="cotto", seme=536):
    d = _d(1, 70, seme)
    b, x = d.terra_y - 5, d.cx
    segmento(d.t, (x, b - 10), (x, b - 22), 13, 15, P[r], "pancia")
    d.rett(x - 10, b - 40, 20, 6, P[r].toni[2], "bocca", separa=True)
    if pianta:
        for i in range(9):
            a = np.pi * (0.05 + 0.113 * i)
            q = (x + np.cos(a) * 24, b - 42 - np.sin(a) * 30)
            segmento(d.t, (x, b - 40), q, 3.0, 1.0, K["foglia"], f"foglia{i % 3}", uniti=("foglia0", "foglia1", "foglia2"))
    return d.fine()


def forziere(aperto=False, seme=537):
    d = _d(1, 60, seme)
    b, x = d.terra_y - 4, d.x0 + 6
    if aperto:
        d.posa(d.qua(x, b - 54, 52, 20), d._tre(K["legno_s"], d.Y > b - 38, d.Y < b - 50), "dentro_c")
        d.rett(x, b - 56, 52, 4, colore("amber"), "orlo", separa=True)
        d.rett(x, b - 34, 52, 8, colore("ink"), "vuoto", separa=True)
    else:
        d.posa(d.qua(x, b - 46, 52, 20), d._tre(K["legno_c"], d.X % 10 == 0, d.Y < b - 40), "coperchio")
    d.assi(d.qua(x, b - 26, 52, 26), K["legno_c"], "fronte", largo=10)
    for q in (x, x + 24, x + 47):
        d.rett(q, b - (26 if aperto else 46), 5, 26 if aperto else 46, colore("amber"), f"banda{q}", separa=True)
        d.rett(q + 4, b - (26 if aperto else 46), 1, 26 if aperto else 46, colore("orange_d"), f"banda{q}")
    d.rett(x + 20, b - 30, 13, 13, colore("amber"), "serratura", separa=True)
    d.rett(x + 25, b - 25, 3, 5, colore("ink"), "serratura")
    return d.fine()


# --- fuoco, lavoro -------------------------------------------------------------------------------------------------------------

def camino(r="pietra", acceso=True, seme=540):
    """Il camino grande: cappa, mensola, la bocca col fuoco."""
    d = _d(2, 116, seme)
    b, x0 = d.terra_y, d.x0 + 6
    d.muro(d.poli((x0 + 18, b - 118), (d.x1 - 24, b - 118), (d.x1 - 14, b - 66), (x0 + 8, b - 66)), P[r], "cappa", bw=18, bh=10)
    d.muro(d.qua(x0, b - 60, 116, 58), P[r], "corpo", bw=22, bh=12)
    d.posa(d.qua(x0 + 26, b - 40, 64, 38) | d.ell(x0 + 58, b - 40, 32, 13), d._tre(K["nero"], d.Y > 0, d.Y < 0), "bocca")
    d.rett(x0 - 4, b - 66, 124, 8, K["legno_c"].toni[1], "mensola", separa=True)
    d.rett(x0 - 4, b - 66, 124, 2, K["legno_c"].toni[2], "mensola")
    for i, q in enumerate((-15, 0, 14)):
        segmento(d.t, (x0 + 58 + q - 10, b - 7 - i % 2 * 3), (x0 + 58 + q + 10, b - 8 + i % 2 * 2), 3.6, 3.6, K["legno"], f"ceppo{i}")
    if acceso:
        for i, (q, h, s) in enumerate(((-14, 17, 5), (0, 27, 6.5), (13, 19, 5))):
            segmento(d.t, (x0 + 58 + q, b - 13), (x0 + 58 + q + (i - 1) * 2, b - 13 - h), s, 0.8, Rampa("red_d", "orange", "amber"), f"fiamma{i}")
            segmento(d.t, (x0 + 58 + q, b - 12), (x0 + 58 + q, b - 12 - h * 0.5), s * 0.5, 0.6, K["luce"], f"cuore{i}", separa=False)
    d.rett(x0 - 2, b - 4, 120, 5, P[r].toni[2], "soglia", separa=True)
    return d.fine()


def stufa():
    """La stufa di ghisa col tubo e il bricco."""
    d = _d(1, 120, 541)
    b, x = d.terra_y - 3, d.cx
    segmento(d.t, (x + 8, b - 50), (x + 8, b - 124), 5, 5, K["nero"], "tubo", tappi=False)
    for q in (-14, 14):
        segmento(d.t, (x + q, b - 6), (x + q * 1.2, b), 2.5, 2.5, K["nero"], f"piede{q}")
    segmento(d.t, (x, b - 14), (x, b - 40), 20, 19, K["nero"], "corpo", tappi=False)
    d.posa(d.ell(x, b - 42, 21, 8), d._tre(K["ferro"], d.Y > b - 39, d.X < x - 6), "piastra")
    d.rett(x - 10, b - 32, 20, 16, colore("slate_d"), "sportello", separa=True)
    d.rett(x - 7, b - 28, 14, 8, colore("orange"), "brace", separa=True)
    d.rett(x - 7, b - 28, 14, 3, colore("yellow"), "brace")
    segmento(d.t, (x - 7, b - 48), (x - 7, b - 51), 7, 5.5, K["rame"], "bricco")
    segmento(d.t, (x - 13, b - 50), (x - 18, b - 55), 1.8, 1.2, K["rame"], "beccuccio")
    return d.fine()


def forgia():
    """La forgia: cappa di mattoni, il letto di brace, il mantice."""
    d = _d(2, 118, 542)
    b, x0 = d.terra_y, d.x0 + 4
    d.muro(d.poli((x0 + 26, b - 120), (x0 + 74, b - 120), (x0 + 96, b - 74), (x0 + 4, b - 74)), K["mattone"], "cappa", bw=14, bh=8)
    d.rett(x0, b - 76, 100, 6, colore("slate"), "trave", separa=True)
    for q in (x0 + 2, x0 + 92):
        d.rett(q, b - 72, 7, 36, colore("slate_d"), f"palo{q}", separa=True)
    d.muro(d.qua(x0, b - 38, 100, 36), K["pietra"], "corpo", bw=22, bh=12)
    d.posa(d.qua(x0 + 5, b - 46, 90, 12), d._tre(K["brace"], (d.X * 3 + d.Y * 5) % 11 < 3, (d.X * 5 + d.Y * 3) % 13 < 4), "brace")
    for i in range(4):
        segmento(d.t, (x0 + 22 + i * 18, b - 44), (x0 + 22 + i * 18, b - 58 - i % 2 * 7), 4, 0.8, Rampa("red_d", "orange", "yellow"), f"fiamma{i}")
    L.pezza(d.t, [(d.x1 - 20, b - 42), (d.x1 - 2, b - 30), (d.x1 - 2, b - 20), (d.x1 - 20, b - 12)], K["cotto"], "mantice")
    d.rett(d.x1 - 25, b - 30, 7, 6, colore("slate"), "ugello", separa=True)
    segmento(d.t, (d.x1 - 4, b - 30), (d.x1 + 3, b - 48), 2, 2, K["legno"], "manico")
    return d.fine()


def incudine():
    d = _d(1, 60, 543)
    b, x = d.terra_y - 4, d.cx
    segmento(d.t, (x, b - 4), (x, b - 18), 17, 16, K["legno"], "ceppo", tappi=False)
    d.assi(d.ell(x, b - 20, 16, 7), K["legno_c"], "taglio", largo=7)
    L.pezza(d.t, [(x - 9, b - 20), (x - 5, b - 30), (x + 5, b - 30), (x + 9, b - 20)], K["ferro"], "piede")
    L.pezza(d.t, [(x - 27, b - 41), (x + 17, b - 43), (x + 19, b - 31), (x - 10, b - 30)], K["ferro"], "corpo")
    d.rett(x - 12, b - 43, 30, 3, colore("grey_l"), "corpo")
    segmento(d.t, (x + 2, b - 45), (x + 20, b - 53), 1.8, 1.8, K["legno_c"], "manico")
    segmento(d.t, (x - 3, b - 49), (x + 4, b - 42), 4, 4, K["ferro"], "martello")
    return d.fine()


def alambicco(seme=544):
    d = _d(2, 70, seme)
    b = d.terra_y
    y = b - 50
    _gambe(d, (d.x0 + 6, d.x1 - 12), b - 22, b, K["legno"])
    _piano(d, d.x0 + 2, y, 124, 28, K["legno_c"], "piano")
    x = d.x0
    for i, (q, c, s) in enumerate(((28, "azzurro", 12), (66, "erba", 9), (102, "porpora", 12))):
        L.punto(d.t, x + q, y + 8, s, P[c], f"palla{i}")
        d.posa(d.ell(x + q, y + 8, s, s) & (d.Y < y + 5), d._tre(P["bianco"], d.X > x + q + s * 0.5, d.X < x + q - 2), f"palla{i}", separa=False)
        d.rett(x + q - 3, y - s - 3, 6, 12, colore("grey_l"), f"collo{i}", separa=True)
    segmento(d.t, (x + 28, y - 14), (x + 46, y - 24), 2, 2, K["rame"], "tubo1")
    segmento(d.t, (x + 46, y - 24), (x + 66, y - 10), 2, 2, K["rame"], "tubo1", uniti=("tubo1",))
    segmento(d.t, (x + 66, y - 10), (x + 84, y - 26), 2, 2, K["rame"], "tubo2")
    segmento(d.t, (x + 84, y - 26), (x + 102, y - 14), 2, 2, K["rame"], "tubo2", uniti=("tubo2",))
    segmento(d.t, (x + 28, y + 24), (x + 28, y + 19), 4, 1, K["luce"], "fiammella")
    return d.fine()


def bancone(roba="osteria", legno="legno", seme=545):
    """Il bancone da tre caselle."""
    d = _d(3, 60, seme)
    b, r = d.terra_y, P[legno]
    d.assi(d.qua(d.x0 + 3, b - 36, 186, 34), r, "fronte", largo=16)
    for i in range(4):
        d.rett(d.x0 + 3 + i * 60, b - 36, 6, 34, r.toni[2], f"lesena{i}", separa=True)
    d.rett(d.x0 + 1, b - 6, 190, 5, r.toni[0], "zoccolo", separa=True)
    y = b - 66
    _piano(d, d.x0, y, 192, 28, K["legno_c"], "piano", 5)
    x = d.x0
    if roba == "osteria":
        for i, q in enumerate((22, 40, 128)):
            _boccale(d, x + q, y + 20 - i % 2 * 5, f"boc{i}")
        for i, c in enumerate(("verde", "vino", "azzurro")):
            segmento(d.t, (x + 64 + i * 15, y + 16), (x + 64 + i * 15, y + 4), 5, 4.4, P[c], f"bott{i}")
            d.rett(x + 62 + i * 15, y - 10, 4, 12, P[c].toni[1], f"bott_c{i}", separa=True)
        d.posa(d.ell(x + 160, y + 14, 15, 9), d._tre(P["bianco"], d.Y > y + 19, d.Y < y + 9), "piatto")
        segmento(d.t, (x + 154, y + 10), (x + 166, y + 10), 6, 5, K["legno_c"], "pane")
    elif roba == "bilancia":
        segmento(d.t, (x + 40, y + 20), (x + 40, y - 14), 2, 1.6, K["ottone"], "asta")
        segmento(d.t, (x + 20, y - 12), (x + 60, y - 14), 1.6, 1.6, K["ottone"], "giogo")
        for q in (20, 60):
            L.riga(d.t, (x + q, y - 12), (x + q - 6, y + 4), 0.6, "amber", f"filo{q}")
            L.riga(d.t, (x + q, y - 12), (x + q + 6, y + 4), 0.6, "amber", f"filo{q}")
            d.posa(d.ell(x + q, y + 5, 9, 3.4), d._tre(K["ottone"], d.Y > y + 5, d.X < x + q - 3), f"piattino{q}")
        for i, c in enumerate(("rosso", "viola", "azzurro", "erba")):
            L.punto(d.t, x + 96 + i * 17, y + 13 + i % 2 * 4, 6, P[c], f"vasetto{i}")
            d.rett(x + 94 + i * 17, y + 2 + i % 2 * 4, 5, 5, colore("brown"), f"tappo{i}", separa=True)
        _libro(d, x + 166, y + 22, 20, P["vino"], "conti", 7)
    elif roba == "ferri":
        for i in range(4):
            segmento(d.t, (x + 18 + i * 22, y + 24), (x + 30 + i * 22, y + 4), 1.7, 2.6 - i * 0.3, K["ferro"], f"lama{i}")
            segmento(d.t, (x + 14 + i * 22, y + 18), (x + 24 + i * 22, y + 24), 1.4, 1.4, K["ottone"], f"guardia{i}")
        d.posa(d.ell(x + 132, y + 14, 15, 12), d._tre(P["rosso"], d.X > x + 138, d.X < x + 126), "scudo")
        L.punto(d.t, x + 132, y + 14, 4, K["ottone"], "umbone")
        L.punto(d.t, x + 168, y + 12, 9, K["ferro"], "elmo")
    return d.fine()


# --- a terra: tappeti, segni -----------------------------------------------------------------------------------------------------

def tappeto(larg=3, prof=2, r="vino", bordo="ottone", motivo="rombi", seme=550):
    d = Casa(larg, prof, muro=0, sopra=0, seme=seme)
    x0, x1, y0, y1 = d.x0 + 3, d.x1 - 3, d.terra_y - prof * 64 + 6, d.terra_y - 6
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    base = d.qua(x0, y0, x1 - x0, y1 - y0)
    segno = (np.abs(np.abs(d.X - cx) % 44 - 22) + np.abs(np.abs(d.Y - cy) % 44 - 22) < 11) if motivo == "rombi" else \
        ((d.Y - y0) % 16 < 5) if motivo == "righe" else (np.hypot((d.X - cx) / (x1 - x0) * 2, (d.Y - cy) / (y1 - y0) * 2) % 0.36 < 0.12)
    d.posa(base, d._tre(P[r], d.Y > y1 - 3, segno), "tappeto")
    if motivo == "rombi":
        cuore = np.abs(np.abs(d.X - cx) % 44 - 22) + np.abs(np.abs(d.Y - cy) % 44 - 22) < 5
        d.posa(base & cuore, d._tre(P[bordo], d.Y > 1e6, d.Y < 0), "tappeto", separa=False)
    c = (d.X - x0 < 9) | (x1 - d.X <= 9) | (d.Y - y0 < 9) | (y1 - d.Y <= 9)
    c2 = (d.X - x0 < 5) | (x1 - d.X <= 5) | (d.Y - y0 < 5) | (y1 - d.Y <= 5)
    d.posa(base & c & ~c2, d._tre(P[bordo], (d.X + d.Y) % 8 < 3, (d.X + d.Y) % 8 > 5), "tappeto", separa=False)
    return d.fine()


def tappeto_tondo(r="mare", bordo="crema", seme=552):
    d = Casa(2, 2, muro=0, sopra=0, seme=seme)
    cx, cy = d.cx, d.terra_y - 64
    k = np.hypot((d.X - cx) / 58.0, (d.Y - cy) / 54.0)
    an = np.arctan2(d.Y - cy, d.X - cx)
    d.posa(k <= 1, d._tre(P[r], (k > 0.93) | ((k * 58).astype(int) % 14 == 0), (k < 0.3) & (np.cos(an * 6) > 0)), "tappeto")
    d.posa((k > 0.74) & (k < 0.86), d._tre(P[bordo], np.cos(an * 14) < -0.3, np.cos(an * 14) > 0.5), "tappeto", separa=False)
    return d.fine()


def candele():
    """Un gruppo di candele per terra, nella cera colata."""
    d = _d(1, 40, 553)
    b, x = d.terra_y - 14, d.cx
    d.posa(d.ell(x, b, 22, 9), d._tre(P["osso"], d.Y > b + 4, d.Y < b - 4), "cera")
    for i, (q, e, h) in enumerate(((-11, -2, 16), (2, -5, 24), (13, 0, 12), (-3, 4, 9))):
        _candela(d, x + q, b + e, h, f"c{i}", piatto=False)
    return d.fine()


# --- alle pareti (stanno sulla casella del muro, non bloccano) ---------------------------------------------------------------------

def _p(larg, seme):
    return Casa(larg, 1, muro=80, sopra=0, seme=seme)


def finestra(larg=1, telaio="legno_c", tende=None, tonda=False, seme=560):
    d = _p(larg, seme)
    b = d.terra_y
    if tonda:
        L.punto(d.t, d.cx, b - 40, 21, P[telaio], "telaio")
        d.posa(d.ell(d.cx, b - 40, 16, 16), d._tre(K["azzurro"], d.Y > b - 32, (d.X + d.Y) % 23 < 6), "vetro")
        d.rett(d.cx - 1, b - 56, 2, 32, P[telaio].toni[0], "croce")
        d.rett(d.cx - 16, b - 41, 32, 2, P[telaio].toni[0], "croce")
        return d.fine()
    x, w = d.x0 + 11, larg * 64 - 22
    d.fin(x, b - 62, w, 40, telaio=P[telaio], nome="f", croce=False)
    d.posa(d.qua(x, b - 62, w, 40), d._tre(K["azzurro"], d.Y > b - 32, (d.X + d.Y) % 29 < 7), "f", separa=False)
    for q in range(x + (w // (2 * larg)), x + w, max(w // (2 * larg), 1)):
        d.rett(q, b - 62, 2, 40, P[telaio].toni[1], "f")
    d.rett(x, b - 44, w, 2, P[telaio].toni[1], "f")
    if tende:
        r = P[tende]
        for e, q in ((0, x - 5), (1, x + w - 9)):
            d.posa(d.qua(q, b - 68, 14, 48), d._tre(r, d.X % 7 == 0, d.X % 7 == 2), f"tenda{e}")
        d.rett(x - 9, b - 71, w + 18, 4, colore("brown_d"), "bastone", separa=True)
    return d.fine()


def quadro(cosa="mare", seme=561):
    d = _p(1, seme)
    b, x = d.terra_y, d.x0 + 10
    d.rett(x, b - 60, 44, 34, K["ottone"].toni[1], "cornice", separa=True)
    d.rett(x, b - 60, 44, 2, K["ottone"].toni[2], "cornice")
    q = d.qua(x + 4, b - 56, 36, 26)
    if cosa == "mare":
        d.posa(q, d._tre(K["azzurro"], d.Y > b - 42, d.Y < b - 50), "tela")
        L.pezza(d.t, [(x + 14, b - 42), (x + 32, b - 42), (x + 28, b - 37), (x + 18, b - 37)], K["legno"], "barca")
        L.pezza(d.t, [(x + 23, b - 54), (x + 31, b - 44), (x + 23, b - 44)], P["bianco"], "vela")
    elif cosa == "ritratto":
        d.posa(q, d._tre(K["terra_c"], d.X > x + 30, d.X < x + 10), "tela")
        segmento(d.t, (x + 22, b - 32), (x + 22, b - 36), 9, 7, K["nero"], "busto")
        L.punto(d.t, x + 22, b - 45, 6, Rampa("skin_m", "skin_l", "cream"), "viso")
    elif cosa == "vuoto":
        d.posa(q, d._tre(K["nero"], d.X > x + 30, d.X < 0), "tela")
    elif cosa == "mappa":
        d.posa(q, d._tre(K["carta"], (d.X * d.Y) % 17 == 0, d.Y < b - 52), "tela")
        L.pezza(d.t, [(x + 9, b - 50), (x + 24, b - 53), (x + 30, b - 41), (x + 14, b - 36)], K["erba"], "terra")
        L.riga(d.t, (x + 14, b - 45), (x + 25, b - 42), 0.8, "red", "terra")
    return d.fine()


def lume_parete(seme=562):
    d = _p(1, seme)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x, b - 30), (x, b - 40), 1.8, 1.8, K["nero"], "braccio")
    d.lanterna(x, b - 48, 1.3, nome="lume")
    return d.fine()


def mensola(cosa="vasi", seme=563):
    d = _p(1, seme)
    b, x = d.terra_y, d.x0 + 6
    y = b - 36
    if cosa == "vasi":
        for i, c in enumerate(("cotto", "azzurro", "ottone")):
            d.vaso(x + 9 + i * 17, y, P[c], 1.4, pianta=i == 1, nome=f"v{i}")
    elif cosa == "pentole":
        for i in range(3):
            segmento(d.t, (x + 9 + i * 17, y + 10), (x + 9 + i * 17, y + 16), 7 - i, 7 - i, K["rame"] if i % 2 == 0 else K["ferro"], f"pent{i}")
            d.rett(x + 8 + i * 17, y + 2, 2, 7, colore("slate_d"), f"gancio{i}", separa=True)
    elif cosa == "trofei":
        for i in range(2):
            d.rett(x + 6 + i * 24, y - 6, 12, 6, colore("brown_d"), f"base{i}", separa=True)
            segmento(d.t, (x + 12 + i * 24, y - 8), (x + 12 + i * 24, y - 18), 2, 6, K["ottone"], f"coppa{i}")
    d.rett(x, y, 52, 5, K["legno_c"].toni[2], "asse", separa=True)
    d.rett(x, y + 3, 52, 2, K["legno_c"].toni[0], "asse")
    return d.fine()


def orologio(seme=564):
    """La pendola: segna sempre la stessa ora, quella della cassa."""
    d = _p(1, seme)
    b, x = d.terra_y, d.cx
    d.assi(d.qua(x - 13, b - 70, 26, 60), K["legno"], "cassa_o", largo=13)
    d.rett(x - 16, b - 74, 32, 6, K["legno"].toni[2], "tetto", separa=True)
    L.punto(d.t, x, b - 54, 10, P["osso"], "quadrante")
    L.riga(d.t, (x, b - 54), (x, b - 61), 0.8, "ink", "quadrante")
    L.riga(d.t, (x, b - 54), (x + 5, b - 52), 0.8, "ink", "quadrante")
    d.rett(x - 7, b - 38, 14, 24, colore("ink"), "vetro", separa=True)
    segmento(d.t, (x, b - 37), (x + 2, b - 24), 0.8, 0.8, K["ottone"], "pendolo")
    L.punto(d.t, x + 2, b - 21, 4, K["ottone"], "peso")
    return d.fine()


def attaccapanni(seme=565):
    """Il cappotto da impiegato, la sciarpa rossa e la bombetta."""
    d = _p(1, seme)
    b, x = d.terra_y, d.x0 + 6
    d.rett(x, b - 62, 52, 6, K["legno_c"].toni[1], "asse", separa=True)
    for q in (10, 27, 44):
        d.rett(x + q - 1, b - 58, 3, 6, colore("amber"), f"piolo{q}", separa=True)
    L.pezza(d.t, [(x + 3, b - 52), (x + 18, b - 52), (x + 21, b - 14), (x, b - 14)], K["blu"], "cappotto")
    d.rett(x + 10, b - 48, 1, 32, colore("ink"), "cappotto")
    segmento(d.t, (x + 27, b - 52), (x + 29, b - 22), 3.4, 3.4, K["rosso"], "sciarpa")
    segmento(d.t, (x + 44, b - 50), (x + 44, b - 55), 7, 6, K["nero"], "bombetta")
    d.rett(x + 34, b - 49, 20, 3, colore("navy"), "tesa", separa=True)
    return d.fine()


# --- la base: cantieri, orto, strutture di fuori ---------------------------------------------------------------------------------

def cantiere():
    """Una stanza da fare: il cavalletto, le assi, il secchio della calce."""
    d = _d(2, 70, 570)
    b, x = d.terra_y - 3, d.x0
    for i in range(4):
        d.assi(d.qua(x + 62 + i, b - 10 - i * 7, 56 - i * 3, 7), K["legno_c"], f"asse{i}", largo=7, vert=False)
    for q in (12, 46):
        segmento(d.t, (x + q, b - 32), (x + q - 7, b), 2.2, 2.2, K["legno"], f"g{q}a")
        segmento(d.t, (x + q, b - 32), (x + q + 7, b), 2.2, 2.2, K["legno"], f"g{q}b")
    d.assi(d.qua(x + 2, b - 38, 56, 8), K["legno_c"], "piano", largo=8, vert=False)
    L.pezza(d.t, [(x + 16, b - 47), (x + 46, b - 42), (x + 44, b - 37), (x + 16, b - 40)], K["ferro"], "sega")
    d.rett(x + 9, b - 48, 9, 9, K["legno"].toni[1], "manico", separa=True)
    L.pezza(d.t, [(x + 88, b - 52), (x + 106, b - 52), (x + 103, b - 36), (x + 91, b - 36)], K["ferro"], "secchio")
    d.posa(d.ell(x + 97, b - 52, 9, 3.4), d._tre(P["bianco"], d.Y > b - 51, d.Y < b - 53), "calce")
    segmento(d.t, (x + 100, b - 53), (x + 109, b - 67), 1.6, 1.6, K["legno_c"], "pennello")
    return d.fine()


def orto(stato="vuoto"):
    """Un appezzamento: solchi, germogli, piante, o il raccolto maturo."""
    d = _d(1, 50, 571)
    b, x = d.terra_y - 2, d.x0 + 2
    d.posa(d.qua(x, b - 50, 60, 50), d._tre(K["terra_c"], d.Y % 12 < 4, d.Y % 12 == 5), "terra")
    for q in (b - 53, b - 4):
        d.assi(d.qua(x - 1, q, 62, 5), K["legno_c"], f"bordo{q}", largo=5, vert=False)
    for q in (x - 1, x + 57):
        d.rett(q, b - 53, 4, 54, K["legno_c"].toni[1], f"lato{q}", separa=True)
    if stato == "vuoto":
        return d.fine()
    for j in range(3):
        for i in range(3):
            q, e = x + 12 + i * 18, b - 34 + j * 14
            n = f"p{j}{i}"
            if stato == "germoglio":
                for s in (-1, 1):
                    segmento(d.t, (q, e), (q + s * 5, e - 6), 1.4, 2.2, K["erba"], n, uniti=(n,))
            else:
                for s in (-1, 0, 1):
                    segmento(d.t, (q, e), (q + s * 7, e - 11 + abs(s) * 3), 2.6, 1.6, K["foglia"], n, uniti=(n,))
                if stato == "maturo":
                    L.punto(d.t, q, e - 2, 4.4, P[("rosso", "ottone", "viola")[j]], n + "f")
    return d.fine()


def palizzata():
    d = _d(2, 70, 572)
    b = d.terra_y - 2
    for i in range(9):
        x = d.x0 + 3 + i * 14
        h = 58 + (i * 5) % 9
        d.assi(d.poli((x, b), (x, b - h + 8), (x + 6, b - h - 3), (x + 12, b - h + 8), (x + 12, b)), K["legno_c"], f"palo{i}", largo=6)
    for y in (b - 42, b - 18):
        d.rett(d.x0 + 1, y, 126, 5, K["legno"].toni[1], f"trave{y}", separa=True)
        for i in range(9):
            d.rett(d.x0 + 8 + i * 14, y + 1, 2, 2, colore("grey"), f"trave{y}")
    return d.fine()


def totem_veglia():
    """Il totem che veglia: tre facce, quella in cima con gli occhi accesi."""
    d = _d(1, 100, 573)
    b, x = d.terra_y - 3, d.cx
    segmento(d.t, (x - 18, b - 2), (x + 18, b - 2), 4, 4, K["pietra"], "base")
    for i, r in enumerate(("legno", "legno_c", "vino")):
        y = b - 8 - i * 30
        segmento(d.t, (x, y), (x, y - 26), 14 - i, 14 - i, P[r], f"testa{i}", tappi=False)
        for e in (-6, 6):
            L.punto(d.t, x + e, y - 17, 3, K["luce"] if i == 2 else P["osso"], f"occhio{i}{e}")
            if i < 2:
                d.rett(x + e - 1, y - 18, 2, 3, colore("ink"), f"occhio{i}{e}")
        d.rett(x - 7, y - 9, 14, 4, colore("ink"), f"bocca{i}")
        for q in (-5, 0, 4):
            d.rett(x + q, y - 9, 2, 2, colore("cream"), f"bocca{i}")
    for e in (-1, 1):
        L.pezza(d.t, [(x + e * 12, b - 84), (x + e * 29, b - 98), (x + e * 25, b - 76), (x + e * 12, b - 72)], K["ottone"], f"ala{e}")
    return d.fine()


def deposito():
    """La tettoia del deposito: casse, sacchi e una botte sotto il tetto di assi."""
    d = _d(2, 100, 574)
    b, x = d.terra_y - 2, d.x0
    d.rett(x + 8, b - 62, 112, 60, colore("brown_dd"), "ombra")
    d.cassa(x + 14, b - 2, 36, 26, nome="c1")
    d.cassa(x + 20, b - 29, 28, 20, r=K["legno"], nome="c2")
    d.barile(x + 104, b - 2, 1.5)
    segmento(d.t, (x + 72, b - 12), (x + 72, b - 20), 13, 10, K["tela"], "sacco")
    for q in (x + 5, x + 116):
        d.rett(q, b - 70, 7, 70, K["legno"].toni[1], f"palo{q}", separa=True)
    d.scandole(d.poli((x + 10, b - 104), (x + 118, b - 104), (x + 131, b - 62), (x - 3, b - 62)), K["legno_c"], "tetto", passo=13, fila=11)
    d.rett(x - 4, b - 63, 136, 5, K["legno"].toni[0], "gronda", separa=True)
    return d.fine()


def cannocchiale():
    """Il cannocchiale d'ottone sul treppiede, puntato in alto."""
    d = _d(1, 90, 575)
    b, x = d.terra_y - 4, d.cx
    for q in (-17, 2, 18):
        segmento(d.t, (x, b - 42), (x + q, b - abs(q) % 3), 2.6, 2.0, K["legno"], f"gamba{q}")
    segmento(d.t, (x - 18, b - 38), (x + 2, b - 54), 4.6, 6, K["ottone"], "tubo1")
    segmento(d.t, (x + 2, b - 54), (x + 20, b - 68), 6.8, 8.4, K["ottone"], "tubo2")
    segmento(d.t, (x + 20, b - 68), (x + 24, b - 71), 9.4, 9.4, K["rame"], "bocca")
    segmento(d.t, (x - 20, b - 36), (x - 24, b - 33), 3.4, 4.2, K["nero"], "oculare")
    return d.fine()


# --- sacro, morto, di pietra -----------------------------------------------------------------------------------------------------

def altare(r="pietra_c", panno="vino", seme=580):
    d = _d(2, 70, seme)
    b, x = d.terra_y, d.x0
    d.muro(d.qua(x + 8, b - 34, 112, 32), P[r], "corpo", bw=28, bh=16)
    d.rett(x + 4, b - 6, 120, 6, P[r].toni[2], "zoccolo", separa=True)
    y = b - 60
    d.rett(x + 2, y, 124, 24, P[r].toni[1], "piano", separa=True)
    d.rett(x + 2, y, 124, 2, P[r].toni[2], "piano")
    d.rett(x + 2, y + 24, 124, 6, P[r].toni[0], "bordo", separa=True)
    d.posa(d.qua(x + 46, y, 36, 24) | d.poli((x + 46, y + 24), (x + 82, y + 24), (x + 82, y + 46), (x + 64, y + 54), (x + 46, y + 46)), d._tre(P[panno], d.X > x + 76, d.X < x + 52), "panno")
    L.punto(d.t, x + 64, y + 38, 5, K["ottone"], "stella")
    _candela(d, x + 16, y + 17, 15, "c1")
    _candela(d, x + 112, y + 17, 15, "c2")
    segmento(d.t, (x + 64, y + 14), (x + 64, y + 4), 3, 6.5, K["ottone"], "calice")
    return d.fine()


def sarcofago(chi="mani", seme=582):
    """Una tomba di pietra col coperchio scolpito: ognuna con un segno suo."""
    d = _d(2, 60, seme)
    b, x = d.terra_y, d.x0
    d.muro(d.qua(x + 5, b - 28, 118, 26), K["pietra"], "corpo", bw=40, bh=26)
    d.rett(x + 3, b - 5, 122, 5, K["pietra_c"].toni[1], "zoccolo", separa=True)
    m = d.qua(x + 2, b - 58, 124, 28)
    d.posa(m, d._tre(K["pietra_c"], d.X > x + 118, d.Y < b - 55), "coperchio")
    d.rett(x + 2, b - 30, 124, 5, K["pietra"].toni[1], "orlo", separa=True)
    y = b - 44
    if chi == "mani":                                  # il giacente a mani giunte
        L.punto(d.t, x + 24, y, 8, P["osso"], "capo")
        segmento(d.t, (x + 38, y), (x + 100, y), 9, 6, K["pietra_c"], "corpo_g")
        segmento(d.t, (x + 50, y - 4), (x + 58, y), 2.6, 2.6, P["osso"], "mano1")
    elif chi == "spada":
        segmento(d.t, (x + 34, y), (x + 108, y), 2.8, 1.2, K["ferro"], "lama")
        segmento(d.t, (x + 34, y - 9), (x + 34, y + 9), 2.2, 2.2, K["ottone"], "guardia")
        segmento(d.t, (x + 20, y), (x + 32, y), 2, 2, K["cotto"], "elsa")
    elif chi == "fiori":
        for i in range(7):
            q = (x + 26 + i * 12, y + (i % 2) * 6 - 3)
            segmento(d.t, (q[0], q[1]), (q[0] + 7, q[1] + 3), 1.2, 1.2, K["foglia"], f"g{i}")
            L.punto(d.t, q[0], q[1], 3.8, P[("rosso", "bianco", "viola")[i % 3]], f"f{i}")
    elif chi == "aperto":                              # il coperchio scostato: dentro non c'e' nessuno
        d.posa(d.poli((x + 74, b - 56), (x + 122, b - 56), (x + 122, b - 32), (x + 60, b - 32)), d._tre(K["nero"], d.X > 0, d.X < 0), "vuoto")
    return d.fine()


def sigillo(r="azzurro", seme=584):
    """Il cerchio a terra: due anelli, le tacche, i sei raggi."""
    d = Casa(2, 2, muro=0, sopra=0, seme=seme)
    cx, cy = d.cx, d.terra_y - 64
    k = np.hypot(d.X - cx, (d.Y - cy) * 1.05)
    a = np.arctan2(d.Y - cy, d.X - cx)
    raggi = (np.abs(np.sin(a * 3)) * k < 1.6) & (k > 20) & (k < 46)
    tacche = (np.abs(np.sin(a * 12)) < 0.13) & (k > 50) & (k < 57)
    m = (np.abs(k - 59) < 2.2) | (np.abs(k - 47) < 1.6) | raggi | tacche | (np.abs(k - 19) < 1.7) | (k < 5)
    d.posa(m, d._tre(P[r], k > 56, (k < 30)), "segno", separa=False)
    im = d.t.immagine()                                # dipinto sul pavimento: niente contorno
    return im


def roccia(seme=586, r="pietra"):
    d = _d(1, 60, seme)
    b, x = d.terra_y - 3, d.cx
    for i, (q, e, s) in enumerate(((-9, -12, 17), (11, -9, 13), (-2, -25, 12))):
        L.punto(d.t, x + q, b + e, s, P[r], f"sasso{i}")
    for q in (-20, -6, 14):
        segmento(d.t, (x + q, b - 1), (x + q + 9, b - 2), 2.6, 2.0, P["muschio"], f"muschio{q}")
    return d.fine()


def colonna(rotta=False, r="pietra_c", seme=588):
    d = _d(1, 130, seme)
    b, x = d.terra_y - 2, d.cx
    d.rett(x - 24, b - 9, 48, 9, P[r].toni[1], "plinto", separa=True)
    d.rett(x - 24, b - 9, 48, 2, P[r].toni[2], "plinto")
    alto = 62 if rotta else 116
    d.colonna(x, b - alto, b - 9, 15, P[r], "fusto", rotta=8 if rotta else 0)
    if rotta:
        L.pezza(d.t, [(x - 15, b - 50), (x - 7, b - 64), (x + 1, b - 55), (x + 9, b - 68), (x + 16, b - 50)], P[r], "spacco")
        segmento(d.t, (x + 14, b - 6), (x + 25, b - 3), 6, 6, P[r], "pezzo")
    else:
        d.rett(x - 22, b - 126, 44, 11, P[r].toni[2], "capitello", separa=True)
        d.rett(x - 18, b - 116, 36, 5, P[r].toni[0], "collo", separa=True)
    return d.fine()


MOBILI = {}


def _m(nome, f, w, h=1, blocca=True, a_terra=False, parete=False, **k):
    MOBILI[nome] = (lambda: f(**k), {"misura": [w, h], "blocca": blocca, **({"a_terra": True} if a_terra else {}), **({"parete": True} if parete else {})})


for _n, _k in {"letto": dict(coperta="rosso", bordo="bianco"), "letto_blu": dict(coperta="blu"), "letto_verde": dict(coperta="verde", legno="legno", seme=503), "letto_toppe": dict(coperta="rosa", rattoppi=4, seme=504),
               "letto_sfatto": dict(coperta="viola", sfatto=True), "letto_grigio": dict(coperta="grigio", bordo="bianco", legno="legno")}.items():
    _m(_n, letto, 1, 2, **_k)
_m("branda", branda, 1, 2)
for _n in ("cena", "osteria", "attrezzi", "carte", "tovaglia"):
    _m("tavolo_" + _n, tavolo, 2, roba=_n)
_m("tavolo", tavolo, 2, roba="")
for _n, _s in (("te", "verde"), ("dadi", None), ("candela", "vino"), ("sfera", "viola")):
    _m("tavolino_" + _n, tavolo_tondo, 1, roba=_n, stoffa=_s)
_m("tavolo_rotondo", tavolo_tondo, 1, roba="", stoffa=None)
_m("sedia", sedia, 1)
_m("sedia_schiena", sedia, 1, verso="su")
_m("sgabello", sgabello, 1)
_m("panca", panca, 2)
_m("poltrona", poltrona, 1)
_m("poltrona_verde", poltrona, 1, stoffa="salvia", seme=511)
for _n in ("libri", "registri", "merci", "pozioni", "attrezzi", "ossa"):
    _m("scaffale_" + _n, scaffale, 2, cosa=_n, seme=520 + len(_n))
_m("scaffale", scaffale, 2, cosa="libri", legno="legno_c", seme=521)
_m("scrittoio", scrittoio, 2)
_m("scrittoio_bianco", scrittoio, 2, roba="bianco")
_m("scrittoio_carte", scrittoio, 2, roba="carte")
_m("cassa", cassa, 1)
_m("casse", casse, 1)
_m("cassa_mittente", cassa_mittente, 1)
_m("botte", botte, 1)
_m("botti_spina", botti_spina, 2)
_m("sacchi", sacchi, 1)
_m("vaso", vaso, 1, pianta=False)
_m("vaso_pianta", vaso, 1)
_m("forziere", forziere, 1)
_m("forziere_aperto", forziere, 1, aperto=True)
_m("camino", camino, 2)
_m("camino_cotto", camino, 2, r="mattone", seme=546)
_m("camino_spento", camino, 2, acceso=False, seme=547)
_m("stufa", stufa, 1)
_m("forgia", forgia, 2)
_m("incudine", incudine, 1)
_m("alambicco", alambicco, 2)
_m("bancone", bancone, 3)
_m("bancone_bilancia", bancone, 3, roba="bilancia", legno="legno_c")
_m("bancone_ferri", bancone, 3, roba="ferri", legno="legno_s")
_m("tappeto", tappeto, 2, 1, False, True, larg=2, prof=1, motivo="righe")
_m("tappeto_vino", tappeto, 3, 2, False, True)
_m("tappeto_blu", tappeto, 3, 2, False, True, r="blu", bordo="crema", seme=551)
_m("tappeto_verde", tappeto, 2, 2, False, True, larg=2, r="salvia", bordo="ottone", motivo="anelli")
_m("tappeto_tondo", tappeto_tondo, 2, 2, False, True)
_m("candele", candele, 1)
_m("finestra", finestra, 1, 1, False, parete=True, tende="rosso")
_m("finestra_blu", finestra, 1, 1, False, parete=True, tende="blu", seme=566)
_m("finestra_larga", finestra, 2, 1, False, parete=True, larg=2)
_m("finestra_tonda", finestra, 1, 1, False, parete=True, tonda=True)
for _n in ("mare", "ritratto", "vuoto", "mappa"):
    _m("quadro_" + _n, quadro, 1, 1, False, parete=True, cosa=_n)
_m("lume_parete", lume_parete, 1, 1, False, parete=True)
for _n in ("vasi", "pentole", "trofei"):
    _m("mensola_" + _n, mensola, 1, 1, False, parete=True, cosa=_n)
_m("orologio", orologio, 1, 1, False, parete=True)
_m("attaccapanni", attaccapanni, 1, 1, False, parete=True)
_m("cantiere", cantiere, 2)
for _n in ("vuoto", "germoglio", "pianta", "maturo"):
    _m("orto_" + _n, orto, 1, stato=_n)
_m("palizzata", palizzata, 2)
_m("totem_veglia", totem_veglia, 1)
_m("deposito", deposito, 2)
_m("cannocchiale", cannocchiale, 1)
_m("altare", altare, 2)
_m("sarcofago", sarcofago, 2)
for _i, _n in enumerate(("spada", "fiori", "aperto")):
    _m("sarcofago_" + _n, sarcofago, 2, chi=_n, seme=590 + _i)
_m("sigillo", sigillo, 2, 2, False, True)
_m("roccia", roccia, 1)
_m("colonna", colonna, 1)
_m("colonna_rotta", colonna, 1, rotta=True, seme=589)
