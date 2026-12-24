"""I disegni che servono a un oggetto solo (US-8C32): quelli che nessuna forma comune di icone.py racconta. Stesse regole: 32x32,
contorno nero, 3 toni, luce in alto a sinistra. Firma come le forme comuni: f(t, a, b, v, segno, raro)."""
import numpy as np

from .icone import T, _crepa, _forbici, _p, _riga, _s, _w
from .oggetti import _poligono
from .pixel import colore, griglia, segmento


def _tratto(t, punti, r, k, g, **q):
    for p, z in zip(punti, punti[1:]):
        segmento(t, p, z, r, r, k, g, uniti=(g,), **q)


def _linea(t, punti, c, g="linea"):
    for p, z in zip(punti, punti[1:]):
        _riga(t, p, z, g, colore(c))


def _punto(t, x, y, c, g="punto", w=1, h=1):
    griglia(t, ["#" * w] * h, {"#": colore(c)}, x, y, g, separa=False)


def pozzo(t, a, b, v, s, raro):
    _poligono(t, [(7, 19), (25, 19), (23, 30), (9, 30)], T["pietra"], "m")
    segmento(t, (8, 18), (24, 18), 2.4, 2.4, T["pietra"], "o"); segmento(t, (10, 18), (22, 18), 1.1, 1.1, a, "h", separa=False)
    for x in (7, 25):
        segmento(t, (x, 16), (x, 8), 1.1, 1.1, T["legno"], f"p{x}")
    segmento(t, (16, 8), (16, 12), 0.5, 0.5, T["osso"], "c"); _poligono(t, [(13, 11), (19, 11), (18, 16), (14, 16)], T["legno"], "s"); _poligono(t, [(2, 9), (16, 1), (30, 9)], T["ruggine"], "te")
    _s(t, s, 16, 25, "white")


def luna(t, a, b, v, s, raro):
    """Un pezzo vero di luna: la falce coi crateri, e le schegge che si staccano."""
    _p(t, 14, 15, 13, a, "l")
    ys, xs = np.mgrid[0:t.h, 0:t.w]
    t.a[(xs + 0.5 - 21) ** 2 + (ys + 0.5 - 11) ** 2 < 92] = False
    for x, y, r in ((6, 14, 1.9), (10, 22, 2.3), (17, 25, 1.5), (7, 20, 1.0)):
        segmento(t, (x, y), (x, y), r, r, None, "l", separa=False, colore_fisso=a.toni[0]); _punto(t, int(x - r), int(y - r), "white")
    _poligono(t, [(25, 20), (30, 22), (27, 27)], a, "s1"); _poligono(t, [(22, 28), (26, 29), (23, 31)], a, "s2")


def impossibile(t, a, b, v, s, raro):
    """Il triangolo che non si puo' costruire: tre barre, ognuna passa dietro all'altra."""
    n, u = 8, 3.6
    q = [(1, 0), (n - 1, 0), (2, n - 3), (2, n - 4), (n - 3, 1), (0, 1)]
    for g, k in zip(range(3), (a, b, T["argento"])):
        _poligono(t, [(1.6 + (i + j / 2) * u, 29 - j * 0.866 * u) for i, j in q], k, f"b{g}")
        q = [(n - i - j, i) for i, j in q]


def omino(t, a, b, v, s, raro):
    """Il primo uomo, ancora di creta, con le ditate di chi l'ha fatto."""
    segmento(t, (16, 15), (16, 21), 5.4, 4.4, a, "c")
    for e in (-1, 1):
        segmento(t, (16 + e * 5, 14), (16 + e * 10, 20), 2.3, 2.0, a, f"b{e}", uniti=("c",)); segmento(t, (16 + e * 2.6, 23), (16 + e * 3.6, 28), 2.7, 2.5, a, f"g{e}", uniti=("c",))
    _p(t, 16, 7, 5.2, a, "t"); _punto(t, 14, 6, "ink"); _punto(t, 18, 6, "ink"); _punto(t, 15, 9, "ink", w=2)
    for x, y in ((14, 15), (17, 18), (15, 20)):
        t.col[y, x:x + 3] = a.toni[0]


def meteora(t, a, b, v, s, raro):
    segmento(t, (29, 3), (12, 19), 0.6, 8.6, T["rosso"], "f1"); segmento(t, (26, 6), (12, 19), 0.5, 7.2, T["ambra"], "f2", separa=False); segmento(t, (21, 11), (12, 19), 0.5, 6.4, T["oro"], "f3", separa=False)
    _p(t, 11, 20, 5.8, a, "r"); _punto(t, 8, 18, "ink", w=2, h=2); _punto(t, 13, 22, "ink", w=2); _punto(t, 12, 17, "ink")
    for x, y in ((20, 26), (24, 28), (17, 29), (26, 24), (21, 30)):
        griglia(t, ["##"], {"#": a.toni[2]}, x, y, f"p{x}")


def saliera(t, a, b, v, s, raro):
    """Il sale rovesciato: la saliera a terra e il mucchietto che non porta bene."""
    _poligono(t, [(14, 29), (18, 23), (24, 21), (30, 29)], T["bianco"], "m"); segmento(t, (5.4, 24), (12, 14), 4.4, 5.4, T["vetro"], "v"); segmento(t, (5, 22.6), (10, 16.5), 2.8, 3.2, T["bianco"], "s", separa=False)
    segmento(t, (13, 13), (16, 10), 5.6, 4.0, b, "t")
    for x, y in ((14, 10), (17, 12), (16, 8)):
        _punto(t, x, y, "ink")
    for x, y in ((20, 13), (23, 16), (21, 18), (25, 19)):
        griglia(t, ["w"], {"w": colore("white")}, x, y, f"g{x}")


def ombra(t, a, b, v, s, raro):
    """Un'ombra d'uomo col taglio tratteggiato, e le forbici che l'hanno staccata."""
    _p(t, 9, 6, 4.4, a, "o"); segmento(t, (9, 12), (9, 20), 5.0, 3.6, a, "o", uniti=("o",))
    for e in (-1, 1):
        segmento(t, (9 + e * 4, 12), (9 + e * 6, 20), 1.8, 1.3, a, "o", uniti=("o",)); segmento(t, (9 + e * 2, 21), (9 + e * 2.6, 28), 2.0, 1.6, a, "o", uniti=("o",))
    for x in (6, 10):
        _punto(t, x, 5, "white", w=2)
    for i in range(5):
        _punto(t, 1 + i * 4, 30, "white", w=2)
    _forbici(t, 23, 16, 12, 0.7, T["argento"], b)


def domanda(t, a, b, v, s, raro):
    """Il punto di domanda: al posto del punto, un occhio che aspetta."""
    pt = [(16 + 7.4 * np.cos(q), 10 + 6.6 * np.sin(q)) for q in np.linspace(np.pi * 1.02, np.pi * 2.3, 12)] + [(16, 18), (16, 20.5)]
    _tratto(t, pt, 2.5, a, "d"); _poligono(t, [(9, 27), (13, 24), (19, 24), (23, 27), (19, 30), (13, 30)], T["bianco"], "o"); _p(t, 16, 27, 2.2, b, "i"); _punto(t, 15, 26, "ink", w=2, h=2)


def fumetto(t, a, b, v, s, raro):
    """La battuta che nessuno ha mai detto: il fumetto e' ancora vuoto, coi puntini."""
    _poligono(t, [(5, 3), (27, 3), (30, 7), (30, 17), (27, 21), (16, 21), (8, 29), (9, 21), (5, 21), (2, 17), (2, 7)], a, "f")
    for i, x in enumerate((9, 16, 23)):
        _p(t, x, 12, 2.0, b if i == 2 else T["nero"], f"p{i}")


def copione(t, a, b, v, s, raro):
    for i, (dx, dy) in enumerate(((5, 4), (3, 2), (0, 0))):
        _poligono(t, [(4 + dx, 2 + dy), (22 + dx, 2 + dy), (22 + dx, 25 + dy), (4 + dx, 25 + dy)], a, f"f{i}")
    for i in range(5):
        _linea(t, [(8, 7 + i * 3.6), (18 - i % 2 * 3, 7 + i * 3.6)], "slate", "f2")
    _linea(t, [(7, 14), (19, 14)], "red", "c1"); _linea(t, [(7, 17.5), (12, 22), (19, 16)], "red", "c2"); segmento(t, (20, 27), (28, 17), 0.6, 1.7, T["rosso"], "m"); _punto(t, 6, 4, "amber", w=2, h=2); _punto(t, 6, 21, "amber", w=2, h=2)


def costante(t, a, b, v, s, raro):
    """Una costante dell'universo, di pietra: se si incrina lei, si incrina tutto."""
    segmento(t, (4, 10), (28, 7), 2.6, 2.6, a, "p"); segmento(t, (11, 11), (8, 26), 2.4, 2.6, a, "p", uniti=("p",)); segmento(t, (21, 10), (21, 24), 2.4, 2.4, a, "p", uniti=("p",)); segmento(t, (21, 25), (26, 27), 2.4, 1.6, a, "p", uniti=("p",))
    _crepa(t, 20, 9); _linea(t, [(20, 16), (22, 19), (20, 22)], "ink"); _linea(t, [(22, 7), (23, 10)], "cyan", "luce"); _linea(t, [(21, 17), (22, 20)], "cyan", "luce")


def soffio(t, a, b, v, s, raro):
    if v == 0:                                         # tre fili d'aria che si arricciano
        for i, (x, y, l, r) in enumerate(((3, 11, 14, 3.6), (5, 18, 19, 4.0), (4, 25, 11, 2.8))):
            e = -1 if i < 1 else 1 if i == 2 else -1
            _tratto(t, [(x, y), (x + l, y)] + [(x + l + r * np.sin(q), y + e * (r - r * np.cos(q))) for q in np.linspace(0.3, np.pi * 1.45, 9)], 1.5, a if i != 1 else b, f"s{i}")
        _s(t, s, 7, 6, "white")
    elif v == 1:                                       # una nuvoletta che se ne va
        for i, (x, y, r) in enumerate(((9, 14, 6), (17, 11, 7), (24, 15, 5), (16, 17, 6), (13, 25, 3), (8, 29, 1.6))):
            _p(t, x, y, r, a, f"n{i}", uniti=("n0", "n1", "n2", "n3") if i < 4 else ())
        _s(t, s, 16.5, 13.5, "slate_d")
    elif v == 2:                                       # l'onda grande
        _poligono(t, [(1, 29), (2, 18), (8, 8), (18, 4), (27, 8), (29, 15), (24, 13), (19, 14), (18, 20), (22, 25), (31, 29)], a, "o"); _poligono(t, [(1, 29), (5, 24), (13, 26), (22, 25), (31, 29)], b, "o2", separa=False)
        for x, y in ((28, 15), (25, 13), (21, 12), (18, 14), (28, 11)):
            _p(t, x, y, 2.0, T["bianco"], f"s{x}", uniti=())
        _linea(t, [(6, 21), (9, 14), (15, 9)], "white")
    else:                                              # foglie portate dal vento
        pt = [(16 + (12.2 - i * 0.6) * np.cos(i * 0.45 + 2.4), 16 + (12.5 - i * 0.6) * np.sin(i * 0.45 + 2.4)) for i in range(18)]
        _tratto(t, pt, 1.2, b, "v")
        for i, (x, y, q) in enumerate(((5.6, 9, 0.4), (17, 5, 1.2), (26, 13, 2.2), (22, 25, 3.4), (8, 24, 4.6), (16, 15, 0.8))):
            segmento(t, (x - 2.6 * np.cos(q), y - 2.6 * np.sin(q)), (x + 2.6 * np.cos(q), y + 2.6 * np.sin(q)), 2.2, 0.6, a if i % 2 else T["muschio"], f"f{i}")


def voce(t, a, b, v, s, raro):
    if v == 0:                                         # una bocca e le onde
        _poligono(t, [(2, 16), (8, 8), (12, 10), (16, 8), (22, 16), (16, 25), (8, 25)], a, "l"); _poligono(t, [(5, 16), (10, 12), (14, 12), (19, 16), (14, 21), (10, 21)], T["nero"], "b", separa=False)
        griglia(t, ["w.w.w", "w.w.w"], {"w": colore("white")}, 10, 12, "d", separa=False)
        for r in (8, 12):
            _tratto(t, [(17 + r * np.cos(q), 16 + r * np.sin(q)) for q in np.linspace(-0.8, 0.8, 7)], 1.0, b, f"o{r}")
        _s(t, s, 26, 5, "yellow")
    elif v == 1:                                       # il cilindro di cera inciso, con la tromba
        segmento(t, (7, 23), (20, 23), 5.4, 5.4, a, "c")
        for x in range(6, 22, 3):
            _linea(t, [(x, 18), (x, 28)], "brown_d", "c")
        segmento(t, (17, 18), (20, 12), 0.9, 1.6, T["oro"], "g"); segmento(t, (20, 12), (25, 7), 1.6, 5.0, T["oro"], "tr", uniti=("g",)); _p(t, 25.5, 6.5, 3.0, T["nero"], "bo", separa=False)
        segmento(t, (2, 30), (27, 30), 0.8, 0.8, T["legno"], "ba")
    else:                                              # la testa di pietra che grida
        _poligono(t, [(3, 7), (8, 2), (17, 2), (20, 9), (17, 14), (20, 25), (15, 30), (5, 30), (2, 20)], a, "t"); _poligono(t, [(20, 13), (12, 16), (12, 22), (19, 25)], T["nero"], "b"); _punto(t, 13, 8, "yellow", w=3, h=2)
        for r in (5, 9):
            _tratto(t, [(19 + r * np.cos(q), 19 + r * np.sin(q)) for q in np.linspace(-0.8, 0.8, 7)], 1.1, b, f"o{r}")


def cuoricino(t, x, y, k, g):
    segmento(t, (x - 2, y - 1), (x, y + 3), 2.4, 0.8, k, g, uniti=(g,)); segmento(t, (x + 2, y - 1), (x, y + 3), 2.4, 0.8, k, g, uniti=(g,))


def silenzio(t, a, b, v, s, raro):
    """Due battiti ai lati, e in mezzo il filo che non si muove."""
    _tratto(t, [(2, 22), (5, 22), (7, 17), (9, 27), (11, 22), (21, 22), (23, 17), (25, 27), (27, 22), (30, 22)], 0.8, b, "l")
    cuoricino(t, 7, 9, a, "c1"); cuoricino(t, 25, 9, a, "c2")
    for x in (12, 15, 18):
        _punto(t, x, 9, "slate_d", w=2, h=2)


def pianeta(t, a, b, v, s, raro):
    """Il pianeta aperto come un frutto: si vede il cuore che brucia."""
    _p(t, 16, 16, 13, T["blu"], "m")
    for x, y, r, q in ((9, 9, 4, 3), (8, 20, 3.4, 2), (13, 25, 3, 2), (15, 6, 2.6, 2)):
        segmento(t, (x, y), (x + q, y + 1), r, r * 0.6, a, f"t{x}", separa=False)
    for r, k in ((13, T["terra"]), (10, T["ruggine"]), (7.4, T["ambra"])):
        ys, xs = np.mgrid[0:t.h, 0:t.w]; m = ((xs + 0.5 - 16) ** 2 + (ys + 0.5 - 16) ** 2 <= r * r) & (xs >= 16) & (ys + 6 >= 16 - (xs - 16) * 0.4) & (ys <= 16 + (xs - 16) * 1.5 + 4)
        t.col[m] = k.toni[1]
    _linea(t, [(16, 10), (28, 6)], "ink", "o"); _linea(t, [(16, 20), (22, 28)], "ink", "o"); _linea(t, [(16, 10), (16, 20)], "ink", "o")
    segmento(t, (17.5, 15.5), (17.5, 15.5), 4.4, 4.4, T["oro"], "n"); _s(t, "cuore:red", 17.5, 15.5, "red")


def montagna(t, a, b, v, s, raro):
    _poligono(t, [(1, 29), (9, 13), (13, 16), (18, 2), (24, 14), (31, 29)], a, "m"); _poligono(t, [(18, 2), (22, 10), (19, 9), (17, 12), (15, 10)], T["bianco"], "n", separa=False); _poligono(t, [(9, 13), (12, 16), (9, 17), (6, 19)], T["bianco"], "n2", separa=False)
    _poligono(t, [(11, 29), (12, 21), (17, 16), (22, 21), (23, 29)], T["nero"], "g", separa=False); segmento(t, (14.8, 22), (17, 26.5), 2.6, 0.8, b, "c"); segmento(t, (19.2, 22), (17, 26.5), 2.6, 0.8, b, "c", uniti=("c",)); _punto(t, 14, 21, "white", w=2)


def quercia(t, a, b, v, s, raro):
    """Il cuore dell'albero: una fetta di tronco a cuore, con gli anelli degli anni."""
    cuore = [(16, 29), (4, 16), (4, 9), (9, 5), (16, 9), (23, 5), (28, 9), (28, 16)]
    for i, f in enumerate((1, 0.78, 0.54, 0.3)):
        _poligono(t, [(16 + (x - 16) * f, 16 + (y - 16) * f) for x, y in cuore], T["terra"] if i == 0 else T["legno"] if i % 2 else T["osso"], f"a{i}", separa=False)
    segmento(t, (16, 8), (19, 3), 0.9, 0.7, T["terra"], "r"); segmento(t, (19, 3), (26, 2), 1.0, 2.4, a, "f"); segmento(t, (18, 5), (11, 2), 0.8, 2.0, a, "f2")


def minuti(t, a, b, v, s, raro):
    """Il verme sbuca dal quadrante e i minuti sono gia' morsi."""
    _p(t, 15, 15, 12.6, T["oro"], "c"); _p(t, 15, 15, 9.8, T["bianco"], "q")
    for i in range(12):
        if i not in (3, 4, 5):
            q = i * np.pi / 6 - np.pi / 2
            _punto(t, int(15 + 8 * np.cos(q)), int(15 + 8 * np.sin(q)), "ink")
    _linea(t, [(15, 15), (15, 8)], "ink"); _linea(t, [(15, 15), (10, 12)], "ink")
    for x, y, r in ((28, 17, 3.4), (26, 22, 3.2), (22, 26, 3)):
        yy, xx = np.mgrid[0:t.h, 0:t.w]; t.a[(xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 < r * r] = False
    for i in range(14):
        _p(t, 29 - i * 1.0, 29 - i * 0.9 - 3 * np.sin(i * 0.55), 2.6, a if i % 3 else b, f"v{i % 3 == 0}", uniti=("vTrue", "vFalse"))
    _punto(t, 14, 13, "ink", w=2); _punto(t, 17, 14, "ink")


def miele(t, a, b, v, s, raro):
    _poligono(t, [(6, 12), (24, 12), (26, 17), (25, 29), (5, 29), (4, 17)], T["legno"], "v"); segmento(t, (6, 11), (24, 11), 2.2, 2.2, a, "o")
    for x, y in ((8, 18), (14, 22), (20, 16)):
        segmento(t, (x, 12), (x, y), 1.8, 1.6, a, "o", uniti=("o",), separa=False)
    segmento(t, (20, 10), (28, 2), 0.9, 0.9, T["terra"], "m")
    for i in range(3):
        segmento(t, (14 + i * 2.4, 8.6 - i * 2), (17 + i * 2.4, 11 - i * 2), 1.1, 1.1, a, f"s{i}")


def ritratto(t, a, b, v, s, raro):
    """Incorniciato: v0 cambia faccia (meta' e meta'), v1 un bambino col ciuffo."""
    _poligono(t, [(4, 2), (28, 2), (28, 30), (4, 30)], b, "co"); _poligono(t, [(7, 5), (25, 5), (25, 27), (7, 27)], a, "f")
    if v == 0:
        _poligono(t, [(8, 27), (11, 20), (21, 20), (24, 27)], T["vino"], "b"); segmento(t, (16, 12), (16, 15), 5.4, 4.6, T["osso"], "v"); m = (t.grp == t.gid("v")); m[:, :16] = False; t.col[m] = T["viola"].toni[1]
        _punto(t, 13, 12, "ink", w=2); _punto(t, 18, 11, "white", w=2, h=2); _linea(t, [(16, 7), (16, 19)], "ink"); _linea(t, [(12, 17), (15, 17)], "ink"); _linea(t, [(17, 17), (20, 15)], "ink")
    else:
        _poligono(t, [(11, 27), (13, 21), (19, 21), (21, 27)], T["verde"], "b"); _p(t, 16, 16, 5, T["osso"], "v"); segmento(t, (12, 12), (20, 12), 2.6, 2.2, T["terra"], "c"); segmento(t, (17, 10), (19, 7), 1.0, 0.6, T["terra"], "ci")
        _punto(t, 14, 16, "ink"); _punto(t, 18, 16, "ink"); griglia(t, ["k..k", ".kk."], {"k": colore("red_d")}, 14, 18, "bo", separa=False)


def regolamento(t, a, b, v, s, raro):
    """v0: il libro delle regole del mondo, tutto scritto tranne una riga. v1: una regola a matita su un foglietto."""
    if v == 0:
        _poligono(t, [(4, 2), (26, 2), (28, 5), (28, 30), (4, 30)], b, "c"); _poligono(t, [(6, 4), (25, 4), (25, 28), (6, 28)], T["carta"], "f")
        for i in range(8):
            if i != 4:
                _linea(t, [(8, 6.5 + i * 2.7), (23 - (i % 3) * 2, 6.5 + i * 2.7)], "slate_d", "f")
        segmento(t, (7, 17.3), (24, 17.3), 1.5, 1.5, T["oro"], "ri"); _linea(t, [(8, 17.3), (23, 17.3)], "white", "ri")
    else:
        _poligono(t, [(3, 8), (24, 5), (27, 24), (6, 27)], a, "f"); _linea(t, [(7, 13), (20, 11)], "slate", "f"); _linea(t, [(8, 18), (16, 17)], "slate", "f")
        segmento(t, (17, 21), (28, 8), 1.9, 1.9, T["oro"], "m"); segmento(t, (17, 21), (15, 24), 1.8, 0.4, T["osso"], "p"); segmento(t, (28, 8), (29.4, 6), 1.9, 1.9, T["rosa"], "g"); _punto(t, 15, 23, "ink")


def titano(t, a, b, v, s, raro):
    """La favilla del titano, ancora legata alla catena."""
    segmento(t, (16, 18), (19, 3), 7.6, 0.6, T["rosso"], "f"); segmento(t, (11, 17), (8, 8), 3.4, 0.5, T["rosso"], "f", uniti=("f",)); segmento(t, (16, 19), (18, 9), 5.4, 0.5, a, "f2", separa=False); segmento(t, (15.5, 20.5), (16, 15), 3, 0.6, T["bianco"], "f3", separa=False)
    for i in range(10):
        _p(t, 4 + i * 2.7, 24 + 4 * np.sin(i / 9 * np.pi), 1.7, T["ferro"] if i % 2 else T["argento"], f"c{i % 2}", uniti=())


def placenta(t, a, b, v, s, raro):
    """Un guscio di pietra aperto, e dentro qualcosa che dorme."""
    _p(t, 16, 16, 13, T["pietra"], "g"); _poligono(t, [(9, 9), (19, 6), (25, 14), (22, 24), (12, 25), (7, 17)], a, "d"); segmento(t, (17, 13), (14, 20), 3.8, 3.0, T["osso"], "b"); _p(t, 18, 12, 3.4, T["osso"], "te"); _punto(t, 18, 12, "ink", w=2); _linea(t, [(12, 21), (9, 18), (11, 14)], "pink")


def disegno_porte(t, a, b, v, s, raro):
    """Il gessetto e la porta che ha appena tracciato."""
    _poligono(t, [(2, 2), (24, 2), (24, 30), (2, 30)], T["pietra"], "m"); _tratto(t, [(6, 28), (6, 10), (9, 6), (17, 6), (20, 10), (20, 28)], 0.9, T["bianco"], "p", separa=False); _punto(t, 16, 18, "white", w=2, h=2)
    segmento(t, (22, 26), (29, 18), 2.4, 2.4, a, "g")


def due_sabbie(t, a, b, v, s, raro):
    _poligono(t, [(1, 29), (7, 18), (12, 13), (16, 20), (16, 29)], a, "s1"); _poligono(t, [(16, 29), (16, 20), (21, 12), (26, 18), (31, 29)], b, "s2"); _p(t, 25, 6, 3, T["oro"], "so"); segmento(t, (6, 5), (6, 5), 2.6, 2.6, T["argento"], "lu"); t.a[3:6, 7:10] = False
    for x, y in ((9, 20), (6, 25), (12, 24), (22, 18), (26, 24), (20, 25)):
        _punto(t, x, y, "white")


def distrutto(t, a, b, v, s, raro):
    """Quel che resta: un vaso rotto a meta', i cocci in aria e la loro polvere."""
    _poligono(t, [(1, 30), (5, 25), (26, 25), (31, 30)], a, "m"); _poligono(t, [(10, 28), (7, 20), (8, 14), (11, 18), (14, 12), (17, 17), (21, 11), (24, 15), (25, 20), (22, 28)], b, "v")
    _linea(t, [(8, 21), (24, 21)], "yellow", "v"); _linea(t, [(9, 23), (23, 23)], "brown_d", "v")
    for i, q in enumerate((((5, 9), (10, 6), (10, 11)), ((14, 3), (20, 4), (16, 8)), ((24, 6), (29, 9), (25, 11)))):
        _poligono(t, q, b, f"c{i}")


def terra_tomba(t, a, b, v, s, raro):
    _poligono(t, [(9, 23), (9, 8), (12, 3), (20, 3), (23, 8), (23, 23)], T["pietra"], "l"); _s(t, "croce:ink", 16, 11, "ink"); _poligono(t, [(1, 29), (6, 22), (14, 20), (22, 21), (31, 29)], a, "m")
    for x, y in ((8, 25), (13, 23), (19, 26), (24, 25)):
        _punto(t, x, y, "tan")


def crepuscolo(t, a, b, v, s, raro):
    """Meta' sole e meta' notte, tenuti insieme da un anello."""
    _p(t, 16, 16, 12, b, "n"); m = (t.grp == t.gid("n")) & (np.arange(t.w)[None, :] + np.arange(t.h)[:, None] < 32); t.col[m & (t.col != 0).any(-1)] = a.toni[1]
    segmento(t, (12, 12), (12, 12), 5, 5, a, "s", separa=False); _s(t, "stelle:white", 21, 22, "white"); _w(t, 9, 8, 2)
    for q in np.linspace(np.pi * 0.85, np.pi * 1.65, 5):
        segmento(t, (16 + 12.6 * np.cos(q), 16 + 12.6 * np.sin(q)), (16 + 15 * np.cos(q), 16 + 15 * np.sin(q)), 1.1, 0.5, T["oro"], f"r{q:.1f}")


def giorno_finito(t, a, b, v, s, raro):
    """L'ultimo sole che tocca l'acqua, e un filo d'aria."""
    _p(t, 16, 16, 9.6, a, "s")
    for q in np.linspace(np.pi * 1.08, np.pi * 1.92, 6):
        segmento(t, (16 + 11 * np.cos(q), 16 + 11 * np.sin(q)), (16 + 14.4 * np.cos(q), 16 + 14.4 * np.sin(q)), 1.2, 0.5, T["ambra"], f"r{q:.1f}")
    _poligono(t, [(1, 19), (31, 19), (29, 27), (24, 30), (8, 30), (3, 27)], b, "m")
    for i, (x, l) in enumerate(((11, 10), (12.5, 7), (14, 4))):
        _linea(t, [(x, 21.5 + i * 3), (x + l, 21.5 + i * 3)], "yellow", "ri")


def piano_chiuso(t, a, b, v, s, raro):
    """Una porticina murata a mattoni, e la polvere che cade."""
    _poligono(t, [(5, 24), (5, 8), (10, 2), (22, 2), (27, 8), (27, 24)], T["pietra"], "a"); _poligono(t, [(9, 24), (9, 10), (12, 6), (20, 6), (23, 10), (23, 24)], T["ruggine"], "m")
    for y in (10, 14, 18):
        _linea(t, [(9, y), (23, y)], "brown_dd", "m")
    for x, y in ((14, 7), (19, 11), (13, 15), (18, 19)):
        _linea(t, [(x, y), (x, y + 2.6)], "brown_dd", "m")
    _poligono(t, [(2, 30), (8, 24), (18, 22), (26, 25), (30, 30)], a, "p")


def pagine(t, a, b, v, s, raro):
    _poligono(t, [(3, 29), (10, 21), (17, 18), (24, 22), (30, 29)], a, "m")
    for i, q in enumerate((((5, 6), (13, 3), (15, 13), (7, 16)), ((18, 8), (27, 5), (28, 15), (20, 17)))):
        _poligono(t, q, T["carta"], f"f{i}"); x, y = q[0]
        for j in range(3):
            _linea(t, [(x + 2.5, y + 2 + j * 2.6), (x + 7, y + 1 + j * 2.6)], "slate", f"f{i}")
    for x, y in ((14, 22), (19, 25), (10, 26), (16, 16), (23, 20)):
        _punto(t, x, y, "cream")


def testo_vivo(t, a, b, v, s, raro):
    """La sillaba di un nome che non e' il tuo: una targhetta che si stacca, coi segni che scappano."""
    _poligono(t, [(2, 13), (21, 9), (23, 20), (4, 24)], a, "f"); _s(t, "lettere:ink", 12, 16.5, "ink"); segmento(t, (22, 10), (28, 4), 0.5, 0.5, T["rosso"], "fi")
    for x, y in ((25, 14), (28, 18), (26, 24)):
        griglia(t, ["#.", "##"] if y != 18 else ["##", ".#"], {"#": b.toni[1]}, x, y, f"l{y}")


def lega(t, a, b, v, s, raro):
    """Due metalli che si incastrano come denti: nessuno sa separarli."""
    dente = [(17, 7), (14, 10), (19, 14), (13, 18), (18, 22), (15, 26)]
    _poligono(t, [(9, 7)] + dente + [(3, 26)], a, "s"); _poligono(t, [(23, 7)] + dente + [(29, 26)], b, "d"); _linea(t, [(9, 9), (5, 23)], "white", "s"); _linea(t, dente, "yellow", "d")


def pietra_soglia(t, a, b, v, s, raro):
    """Il gradino consumato di una porta di pietra, col buio dietro."""
    _poligono(t, [(8, 24), (8, 9), (12, 5), (20, 5), (24, 9), (24, 24)], T["notte"], "b"); _s(t, "occhi:white", 16, 13, "white")
    for i, (x, y) in enumerate(((3, 18), (3, 12), (3, 6), (24, 18), (24, 12), (24, 6))):
        _poligono(t, [(x, y), (x + 5, y), (x + 5, y + 6), (x, y + 6)], a, f"p{i}")
    _poligono(t, [(3, 7), (6, 2), (12, 1), (12, 6), (8, 8)], a, "a1"); _poligono(t, [(12, 1), (20, 1), (20, 6), (12, 6)], a, "a2"); _poligono(t, [(20, 1), (26, 2), (29, 7), (24, 8), (20, 6)], a, "a3")
    _poligono(t, [(1, 24), (12, 24), (16, 25.4), (20, 24), (31, 24), (31, 30), (1, 30)], a, "g")


def due_stanze(t, a, b, v, s, raro):
    """Due porte lontane, e un filo che va da una maniglia all'altra."""
    for e, x in ((0, 1), (1, 22)):
        _poligono(t, [(x, 3), (x + 9, 3), (x + 9, 29), (x, 29)], b, f"c{e}"); _poligono(t, [(x + 2, 5), (x + 7, 5), (x + 7, 29), (x + 2, 29)], T["blu"] if e else T["verde"], f"p{e}")
    pt = [(6.5, 16)] + [(8 + i * 2, 17 + 6 * np.sin(i / 8 * np.pi)) for i in range(9)] + [(25.5, 16)]
    _tratto(t, pt, 0.9, a, "f"); _p(t, 6.5, 16, 1.5, T["oro"], "m1"); _p(t, 25.5, 16, 1.5, T["oro"], "m2")


UNICHE = {f.__name__: f for f in (pozzo, luna, impossibile, omino, meteora, saliera, ombra, domanda, fumetto, copione, costante, soffio, voce, silenzio, pianeta, montagna, quercia, minuti, miele, ritratto, regolamento, titano, placenta, disegno_porte, due_sabbie,
                                  distrutto, terra_tomba, crepuscolo, giorno_finito, piano_chiuso, pagine, testo_vivo, lega, pietra_soglia, due_stanze)}
