"""Le icone di tutti gli altri oggetti (US-8C32), nello stile di oggetti.py: 32x32, contorno nero, 3 toni, luce in alto a sinistra.
Qui le forme comuni e i segni; i disegni che servono una volta sola sono in icone_uniche.py, la scheda di ogni oggetto e il controllo
dei doppioni in icone_schede.py."""
import numpy as np

from .oggetti import L, _poligono
from .pixel import Rampa, colore, griglia, segmento

T = {
    "viola": Rampa("purple_d", "purple", "pink"), "rosso": Rampa("red_d", "red", "pink"), "blu": Rampa("navy", "blue_d", "blue"), "verde": Rampa("green_d", "green_m", "green"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"),
    "nero": Rampa("ink", "navy", "slate_d"), "argento": Rampa("grey", "grey_l", "white", riflesso="white"), "ciano": Rampa("blue", "cyan", "white"), "bianco": Rampa("grey_l", "white", "white"), "ambra": Rampa("rust", "orange", "amber"),
    "terra": Rampa("brown_dd", "brown_d", "brown"), "ferro": Rampa("slate_d", "slate", "grey", riflesso="grey_l"), "bronzo": Rampa("brown_d", "orange_d", "tan"), "osso": Rampa("tan", "cream", "white"), "legno": Rampa("brown_d", "brown", "tan"),
    "pietra": Rampa("slate_d", "slate", "grey"), "rosa": Rampa("red", "pink", "white"), "carta": Rampa("tan", "cream", "white"), "notte": Rampa("ink", "purple_d", "purple"), "ruggine": Rampa("brown_dd", "rust", "orange_d"), "muschio": Rampa("teal_d", "green_d", "green_m"),
    "vetro": Rampa("grey", "grey_l", "white"), "vino": Rampa("brown_dd", "red_d", "red"),
}
SEGNI = {
    "luna": [".##.", "##..", "##..", ".##."], "sole": ["#.#.#", ".###.", "#####", ".###.", "#.#.#"], "stella": ["..#..", "..#..", "#####", "..#..", "..#.."], "stelle": ["#..", "...", "..#", "#.."], "occhio": [".###.", "##o##", ".###."],
    "goccia": [".#.", ".#.", "###", "###", ".#."], "teschio": [".###.", "#o#o#", "#####", ".#.#."], "croce": ["..#..", "#####", "..#..", "..#..", "..#.."], "foglia": ["..##", ".###", "###.", "#..."], "cuore": ["#.#", "###", ".#."],
    "corona": ["#.#.#", "#####", "#####"], "spirale": ["####", "...#", "##.#", "#..#", "####"], "fulmine": ["..#", ".#.", "###", ".#.", "#.."], "chiave": ["##", "##", ".#", "##", ".#", "##"], "porta": [".##.", "####", "####", "##o#", "####"],
    "zampa": ["#.#.#", ".....", ".###.", "#####", ".###."], "corna": ["#...#", "##.##", ".###.", ".#o#.", "..#.."], "palchi": ["#.#.#.#", "###.###", "..###..", "..#.#.."], "gufo": ["#...#", "#####", "#o#o#", "##.##", ".###."],
    "fiocco": ["#.#.#", ".###.", "#####", ".###.", "#.#.#"], "fiamma": [".#..", ".##.", "####", "####", ".##."], "onda": [".#...#.", "#.#.#.#", "...#..."], "domanda": ["###", "..#", ".#.", "...", ".#."], "maschera": ["#####", "#o#o#", "#####", ".###."],
    "mano": ["#.#.#", "#.#.#", "#####", "#####", ".###."], "ruota": [".#.#.", "#####", ".#o#.", "#####", ".#.#."], "freccia": ["..#..", ".###.", "#.#.#", "..#..", "..#.."], "runa": ["#.#", "##.", "#..", "##.", "#.#"], "nota": [".##", ".#.", ".#.", "##.", "##."],
    "spada": ["....#", "...#.", "#.#..", ".#...", "#.#.."], "piuma": ["..##", ".##.", ".#..", "#..."], "osso": ["#..#", "####", "#..#"], "infinito": [".#.#.", "#.#.#", ".#.#."], "crepa": ["#..", ".#.", "..#", ".#.", "#.."], "due": ["#.#", "#.#", "#.#"],
    "asso": ["..#..", ".###.", "#####", "..#..", ".###."], "righe": ["####", "....", "###.", "....", "####"], "punti": ["#.#", "...", "#.#"], "x": ["#.#", ".#.", "#.#"], "zero": [".##.", "#..#", "#..#", ".##."], "casa": ["..#..", ".###.", "#####", ".#o#.", ".###."],
    "rosa": [".#.#.", "##o##", ".###.", "..#..", ".##.."], "montagna": ["..#..", ".###.", "##.##", "#...#"], "albero": [".###.", "#####", ".###.", "..#..", "..#.."], "nave": ["..#..", "..##.", "#####", ".###."], "bara": [".##.", "####", "####", ".##.", ".##."],
    "faccia": [".....", "#...#", ".....", "#####"], "clessidra": ["#####", ".###.", "..#..", ".###.", "#####"], "goccie": ["#..#", "....", ".#..", "...#"], "becco": ["#..", "##.", "###", "##."], "uovo": [".##.", "####", "####", ".##."], "dadi": ["###", "#o#", "###"],
    "occhio_chiuso": ["#...#", ".###.", "#.#.#"], "zitto": ["#.#.#", "#####", "#.#.#"], "fantasma": [".###.", "#o#o#", "#####", "#####", "#.#.#"], "zeta": ["####", "..#.", ".#..", "####"], "libretto": ["##.##", "#####", "#####", "##.##"],
    "luna_piena": [".###.", "#o###", "###o#", "#####", ".###."], "mercurio": ["#.#", ".#.", "#.#", ".#.", "###", ".#."], "nebbia": ["##.##", ".....", ".###.", ".....", "##.##"], "occhi": ["##.##", "##.##"], "toro": ["#...#", "#####", ".#o#.", ".###.", "..#.."],
    "seppia": [".###.", "#o#o#", "#####", "#.#.#", "#.#.#"], "insetto": ["#.#.#", ".###.", "#####", ".###.", "#.#.#"], "ala": ["#....", "##.#.", "#####", ".###.", "..#.."], "lapide": [".##.", "####", "#oo#", "####", "####"], "andata": ["..#..", "#####", "..#..", ".....", "..#..", "#####", "..#.."],
    "fiorellino": [".#.", "#o#", ".#."], "serratura": [".##.", "####", ".##.", ".##.", "####"], "piega": ["#..", "##.", "###"], "numero": ["..###..", ".#...#.", ".#..##.", "..###.#", ".#...##", "#..#..#", "#.#...#", ".#...#.", "..###.."], "costellazione": ["#.......", "..#....#", "....#...", "......#.", "..#....."], "battito": ["...#...", "...##..", "##.##.#", "..#.#..", "..#...."], "mondo": [".###.", "##o##", "o###o", "##o##", ".###."],
    "frecce": ["#.#", "###", ".#.", ".#."], "lama": ["#..", ".#.", "..#", ".#.", "#.."], "bersaglio": [".###.", "#...#", "#.#.#", "#...#", ".###."], "scudetto": ["#####", "#####", ".###.", "..#.."], "bocca": ["#####", "#o#o#", "o#o#o", "#####"], "goccia2": ["..#..", ".###.", "#####", "##.##", ".###."],
    "moneta": [".##.", "#oo#", "#oo#", ".##."], "stella6": ["..#..", "#####", ".###.", "#####", "..#.."], "raggi": ["#.#.#", ".....", "#...#", ".....", "#.#.#"], "cento": ["#..#", "..#.", ".#..", "#..#"], "triangolo": ["..#..", ".#.#.", "#####"], "lettere": ["#.#.##", "##..#.", "#.#.##"], "goccina": [".#.", "###", ".#."],
    "linea": ["#####"], "vento": ["###.", "...#", "###.", "....", ".##."], "pugno": [".###.", "#####", "#####", ".###."], "nodo": ["#.#", ".#.", "#.#", ".#."], "monte": ["#####", ".###.", "..#.."],
}


def _s(t, nome, cx, cy, c, buio="ink"):
    """Un segno centrato in (cx, cy). Nella scheda "segno:colore" vince sul colore della forma."""
    if nome:
        nome, _, mio = nome.partition(":")
        g, c = SEGNI[nome], mio or c
        griglia(t, g, {"#": colore(c), "o": colore(buio)}, int(round(cx - len(g[0]) / 2)), int(round(cy - len(g) / 2)), "segno", separa=False)


def _p(t, x, y, r, k, g, **q):
    segmento(t, (x, y), (x, y), r, r, k, g, **q)


def _riga(t, p, q, g, c):
    """Una riga larga un pixel esatto (dal centro di un pixel al centro di un altro)."""
    segmento(t, (int(p[0]) + 0.5, int(p[1]) + 0.5), (int(q[0]) + 0.5, int(q[1]) + 0.5), 0.55, 0.55, None, g, separa=False, colore_fisso=c)


def _forbici(t, x, y, q, k, lame, manici, g="fo"):
    """Un paio di forbici aperte col perno in (x, y), girate di `q` gradi, `k` volte la misura base."""
    c, s = np.cos(np.radians(q)), np.sin(np.radians(q))
    z = lambda u, v: (x + k * (u * c - v * s), y + k * (u * s + v * c))
    for e in (-1, 1):
        for i in range(10):
            w = i / 10 * 2 * np.pi
            ox, oy = e * 6.4 + 3.0 * np.cos(w), 10 + 3.4 * np.sin(w)
            segmento(t, z(ox, oy), z(ox, oy), 1.3 * k ** 0.5, 1.3 * k ** 0.5, manici, f"{g}m{e}", uniti=(f"{g}m{e}",))
        segmento(t, z(e * 4.4, 7), z(-e * 5.4, -13), 1.7 * k, 0.5, lame, f"{g}l{e}")
    segmento(t, z(0, -0.5), z(0, -0.5), 1.0, 1.0, T["oro"], f"{g}p", separa=False)


def _crepa(t, x, y, c="ink"):
    griglia(t, ["..k", "..k", ".k.", ".kk", "..k", ".k.", "k.."], {"k": colore(c)}, x, y, "crepa", separa=False)


def _w(t, x, y, n=2, c="white"):
    griglia(t, ["w" * n] + ["w"] * (n - 1), {"w": colore(c)}, int(x), int(y), "riflesso", separa=False)


def _tappo(t, y, raro, w=2.2):
    segmento(t, (16, y), (16, y + 1), w, w, T["oro"] if raro else T["legno"], "tappo")


# --- le forme: f(t, a, b, v, segno, raro): a = la tinta, b = la seconda, v = la variante -----------------------------------------
def fiala(t, a, b, v, s, raro):
    vt = T["vetro"]
    if v == 0:                                         # tonda
        segmento(t, (16, 9), (16, 14), 2.4, 2.4, vt, "collo"); _p(t, 16, 21, 7.8, vt, "f"); _p(t, 16, 22, 6.2, a, "l", uniti=("f",), separa=False); _tappo(t, 6.5, raro)
    elif v == 1:                                       # alta e stretta
        segmento(t, (16, 9), (16, 26), 4.6, 5.0, vt, "f"); segmento(t, (16, 14), (16, 25.6), 3.4, 3.8, a, "l", uniti=("f",), separa=False); _tappo(t, 4.6, raro, 2.6)
    elif v == 2:                                       # a cono, da alchimista
        _poligono(t, [(13, 7), (19, 7), (19, 13), (27, 28), (5, 28), (13, 13)], vt, "f"); _poligono(t, [(12, 18), (20, 18), (25, 27), (7, 27)], a, "l", separa=False); _tappo(t, 4.4, raro, 2.6)
    elif v == 3:                                       # squadrata, da farmacia
        _poligono(t, [(8, 13), (24, 13), (24, 29), (8, 29)], vt, "f"); _poligono(t, [(9, 17), (23, 17), (23, 28), (9, 28)], a, "l", separa=False); segmento(t, (16, 9), (16, 12), 3, 3, vt, "collo"); _tappo(t, 6, raro, 2.8)
    elif v == 4:                                       # a goccia, col manico
        segmento(t, (16, 11), (16, 22), 2.4, 7.6, vt, "f"); segmento(t, (16, 17), (16, 23), 3.6, 6.2, a, "l", uniti=("f",), separa=False); _tappo(t, 7, raro, 1.9)
        segmento(t, (22, 13), (25, 18), 1.0, 1.0, vt, "m")
    elif v == 6:                                       # due calamai attaccati, un colore per parte
        for e, k in ((0, a), (1, b)):
            _poligono(t, [(3 + e * 13, 17), (16 + e * 13, 17), (16 + e * 13, 28), (3 + e * 13, 28)], vt, f"f{e}"); _poligono(t, [(4 + e * 13, 20), (15 + e * 13, 20), (15 + e * 13, 27), (4 + e * 13, 27)], k, f"l{e}", separa=False); segmento(t, (7 + e * 13, 14.5), (12 + e * 13, 14.5), 2.0, 2.0, vt, f"c{e}")
        segmento(t, (10, 13), (14, 3), 0.7, 0.5, a, "p1"); segmento(t, (23, 13), (18, 3), 0.7, 0.5, b, "p2"); segmento(t, (12, 9), (14, 4), 1.7, 0.7, T["bianco"], "q1"); segmento(t, (20.5, 9), (18, 4), 1.7, 0.7, T["bianco"], "q2")
    elif v == 7:                                       # bottiglietta panciuta col tappo di sughero e l'etichetta
        segmento(t, (16, 9), (16, 12), 2.8, 2.8, vt, "collo"); segmento(t, (11, 21), (21, 21), 8, 8, vt, "f"); segmento(t, (11, 22), (21, 22), 6.4, 6.4, a, "l", uniti=("f",), separa=False); _tappo(t, 5.4, raro, 2.6); segmento(t, (13, 13.4), (19, 13.4), 0.8, 0.8, b, "na", separa=False)
    else:                                              # calamaio basso
        _poligono(t, [(6, 18), (26, 18), (28, 28), (4, 28)], vt, "f"); _poligono(t, [(7, 21), (25, 21), (26.5, 27), (5.5, 27)], a, "l", separa=False); segmento(t, (12, 15.5), (20, 15.5), 2.2, 2.2, vt, "collo")
        segmento(t, (17, 14), (25, 3), 0.7, 0.5, b, "p"); segmento(t, (20, 10), (26, 4), 1.8, 0.7, T["bianco"], "piu")
    _w(t, *((11, 17), (12, 11), (12, 17), (10, 15), (12, 17), (7, 19), (5, 18), (6, 17))[v])
    _s(t, s, 16.5, (23, 21, 23.5, 23, 23, 24.5, 24, 22.5)[v], "white" if a is not T["bianco"] and a is not T["argento"] else "slate_d")


def goccia(t, a, b, v, s, raro):
    if v == 4:                                         # la nuvola con le prime gocce
        for i, (x, y, r) in enumerate(((9, 12, 5.4), (17, 9, 6.6), (24, 13, 4.8), (16, 14, 5))):
            _p(t, x, y, r, T["argento"], f"n{i}", uniti=("n0", "n1", "n2", "n3"))
        for x, y in ((9, 24), (17, 28), (25, 23)):
            segmento(t, (x, y - 4), (x, y), 0.4, 1.9, a, f"g{x}")
        return
    if v == 5:                                         # sulla foglia
        _poligono(t, [(2, 27), (5, 15), (14, 7), (29, 4), (27, 17), (19, 26), (9, 29)], b, "f"); _riga(t, (3, 28), (25, 8), "f", b.toni[0])
        for x, y, r in ((11, 17, 3.4), (20, 11, 2.6), (19, 21, 3.0), (8, 24, 1.8)):
            _p(t, x, y, r, a, f"g{x}"); _w(t, int(x - r * 0.5), int(y - r * 0.5), 1)
        return
    segmento(t, (16, 5), (16, 20), 0.8, 8.4, a, "g")
    if v == 1:
        segmento(t, (25, 16), (25, 22), 0.5, 3.2, a, "g2")
    if v == 2:
        segmento(t, (7, 15), (7, 21), 0.5, 2.8, a, "g2"); segmento(t, (26, 18), (26, 24), 0.5, 2.6, a, "g3")
    if v == 3:                                         # che cola da un ramo
        segmento(t, (4, 5), (28, 4), 2.0, 1.4, T["terra"], "ramo"); segmento(t, (23, 5), (23, 11), 0.8, 1.6, a, "g2")
    _w(t, 11, 18); _s(t, s, 17, 22, "white" if a is not T["argento"] else "slate_d")


def cristallo(t, a, b, v, s, raro):
    if v == 0:
        _poligono(t, [(16, 3), (24, 12), (21, 28), (11, 28), (8, 12)], a, "c"); _riga(t, (16, 4), (14, 27), "c", a.toni[2])
    elif v == 1:                                       # sasso sfaccettato
        _poligono(t, [(6, 20), (10, 9), (20, 6), (27, 14), (25, 25), (12, 28)], a, "c"); _poligono(t, [(10, 9), (20, 6), (17, 15), (9, 18)], a, "c2", separa=False)
    elif v == 2:                                       # scheggia
        _poligono(t, [(5, 27), (12, 12), (26, 3), (21, 16), (11, 26)], a, "c")
        _poligono(t, [(20, 27), (22, 20), (27, 18), (26, 25)], a, "c2")
    elif v == 3:                                       # cubo
        _poligono(t, [(16, 5), (27, 10), (16, 15), (5, 10)], Rampa_l(a), "su"); _poligono(t, [(5, 10), (16, 15), (16, 28), (5, 23)], a, "sx"); _poligono(t, [(16, 15), (27, 10), (27, 23), (16, 28)], a, "dx")
    elif v == 5:                                       # ciottolo lisciato dal mare, con la riga dell'acqua
        segmento(t, (12, 16), (20, 14), 9.4, 8.4, a, "c"); segmento(t, (6, 13), (26, 10), 0.9, 0.9, T["bianco"], "ri", separa=False)
        for i, x in enumerate((3, 10, 17, 24)):
            segmento(t, (x + 1, 26 + i % 2), (x + 5, 27 - i % 2), 2.2, 2.2, T["ciano"], f"o{i % 2}", uniti=("o0", "o1"))
        _w(t, 8, 17); return
    else:                                              # prisma
        _poligono(t, [(16, 5), (27, 26), (5, 26)], a, "c")
        for i, c in enumerate(("red", "yellow", "cyan")):
            _riga(t, (22 + i, 16 + i * 2), (30, 17 + i * 4), f"r{i}", colore(c))
    _w(t, *((12, 11), (12, 11), (17, 9), (9, 14), (14, 12))[v]); _s(t, s, 16, (19, 18, 17, 21, 20)[v], "white" if a is not T["bianco"] and a is not T["argento"] else "slate_d")


def Rampa_l(a):
    r = Rampa("ink", "ink", "ink"); r.toni = [a.toni[1], a.toni[2], a.toni[2]]
    return r


def polvere(t, a, b, v, s, raro):
    if v == 0:                                         # mucchietto
        _poligono(t, [(3, 28), (10, 17), (16, 12), (22, 17), (29, 28)], a, "m")
    elif v == 1:                                       # nel sacchetto
        segmento(t, (16, 21), (16, 22), 9, 9.4, b, "s"); _poligono(t, [(9, 14), (16, 8), (23, 14)], a, "m"); segmento(t, (8, 15), (24, 15), 1.4, 1.4, b, "o")
    elif v == 2:                                       # nella ciotola
        _poligono(t, [(7, 17), (16, 8), (25, 17)], a, "m"); _poligono(t, [(3, 17), (29, 17), (23, 28), (9, 28)], b, "c")
    elif v == 3:                                       # sulla carta da speziale
        _poligono(t, [(1, 21), (16, 13), (31, 21), (16, 30)], T["carta"], "c"); _riga(t, (3, 21), (29, 21), "c", colore("tan")); _poligono(t, [(6, 22), (11, 13), (16, 7), (21, 13), (26, 22), (16, 26)], a, "m")
    elif v == 4:                                       # bastoncino di gesso
        segmento(t, (7, 25), (23, 9), 3.4, 3.0, a, "g"); segmento(t, (23, 9), (24, 8), 2.6, 2.4, a, "g2")
        for i in range(5):
            griglia(t, ["p"], {"p": a.toni[1]}, 4 + i * 5, 28 + i % 2, f"p{i}", separa=False)
    elif v == 5:                                       # vasetto col coperchio
        _poligono(t, [(7, 13), (25, 13), (23, 28), (9, 28)], b, "v"); _poligono(t, [(6, 9), (26, 9), (26, 13), (6, 13)], b, "o"); segmento(t, (16, 6.5), (16, 6.5), 1.8, 1.8, b, "p"); _poligono(t, [(10, 17), (22, 17), (21, 25), (11, 25)], a, "e", separa=False)
    else:                                              # zolla
        _poligono(t, [(4, 22), (8, 12), (18, 9), (27, 15), (28, 24), (16, 28)], a, "z")
    if v in (0, 1, 2, 3, 6):
        for i, (x, y) in enumerate(((13, 18), (18, 21), (16, 15), (21, 24), (10, 24))[: 5 if v in (0, 6) else 2]):
            griglia(t, ["w"], {"w": a.toni[2 if i % 2 else 0]}, x, y - (4 if v in (1, 2, 3) else 0), f"gr{i}", separa=False)
    _s(t, s, *((16, 23), (16, 23), (16, 23), (16, 19), (14, 17), (16, 21), (16, 19))[v], ("white", "white", "cream", "white", "slate_d", "white", "cream")[v] if a not in (T["bianco"], T["argento"], T["osso"]) or v in (1, 2, 5) else "slate_d")


def fiore(t, a, b, v, s, raro):
    segmento(t, (16, 14), (15, 30), 0.9, 0.9, T["verde"], "g"); segmento(t, (15, 24), (22, 20), 0.8, 2.2, T["verde"], "f1")
    n = (6, 5, 8, 4)[v % 4]
    if v == 4:                                         # un petalo solo
        t.__init__(t.w, t.h); _poligono(t, [(8, 30), (5, 23), (6, 14), (11, 6), (19, 2), (26, 4), (28, 11), (25, 19), (18, 25), (11, 28)], a, "p"); segmento(t, (8, 28), (11, 23), 1.4, 0.6, T["osso"], "b", separa=False)
        for x, y in ((11, 11), (18, 8), (22, 14)):
            _riga(t, (10, 25), (x, y), "p", a.toni[0])
        _s(t, s, 19, 12, "white"); return
    if v == 5:                                         # rosa
        _p(t, 16, 12, 7.4, a, "r"); _p(t, 15, 11, 4.6, a, "r2"); _p(t, 15.5, 10.5, 2.0, a, "r3"); segmento(t, (15, 27), (9, 23), 0.8, 2.0, T["verde"], "f2"); return
    for i in range(n):
        q = 2 * np.pi * i / n + (0.3 if v % 2 else 0)
        segmento(t, (16 + np.cos(q) * 3, 12 + np.sin(q) * 3), (16 + np.cos(q) * 6.6, 12 + np.sin(q) * 6.6), 1.6, 2.6 if n < 8 else 1.7, a, f"p{i}")
    _p(t, 16, 12, 2.8, b, "c"); _s(t, s, 24, 27, "yellow")


def sfera(t, a, b, v, s, raro):
    _p(t, 16, 16, 11 if v < 3 else 9, a, "s")
    if v == 1:                                         # con l'anello
        for i in range(24):
            q = i / 23 * 2 * np.pi
            if np.sin(q) > -0.25:
                _p(t, 16 + 14.5 * np.cos(q), 17 + 4.5 * np.sin(q), 1.1, b, "an", uniti=("an",))
    elif v == 2:                                       # nella nebbia
        for i, (x, y, r) in enumerate(((6, 24, 4), (12, 27, 4.4), (20, 27, 4.6), (26, 24, 4))):
            _p(t, x, y, r, b, f"n{i}")
    elif v == 3:                                       # fiammella
        segmento(t, (16, 13), (18, 3), 6, 0.6, a, "s", uniti=("s",)); segmento(t, (11, 13), (9, 7), 3, 0.5, a, "s", uniti=("s",))
    elif v == 4:                                       # raggi
        for i in range(8):
            q = i * np.pi / 4
            segmento(t, (16 + np.cos(q) * 11, 16 + np.sin(q) * 11), (16 + np.cos(q) * 14.4, 16 + np.sin(q) * 14.4), 1.2, 0.4, b, f"r{i}")
    elif v == 5:                                       # a onde
        for r in (12.4, 14.8):
            for i in range(9):
                q = -0.9 + i * 0.225
                _p(t, 16 + np.cos(q) * r, 16 + np.sin(q) * r, 0.6, b, f"o{r}", uniti=(f"o{r}",))
    _w(t, 10, 10, 3); _s(t, s, 16.5, 17, "white" if a not in (T["bianco"], T["argento"]) else "slate_d")


def stoffa(t, a, b, v, s, raro):
    if v == 0:                                         # cappello a cilindro
        _poligono(t, [(9, 5), (23, 5), (22, 21), (10, 21)], a, "c"); segmento(t, (5, 23), (27, 23), 2.2, 2.2, a, "t"); segmento(t, (10, 18.6), (22, 18.6), 1.3, 1.3, b, "n", separa=False)
    elif v == 1:                                       # cilindro capovolto
        _poligono(t, [(10, 11), (22, 11), (23, 28), (9, 28)], a, "c"); segmento(t, (5, 10), (27, 10), 2.2, 2.2, a, "t"); segmento(t, (11, 9.6), (21, 9.6), 1.0, 1.0, T["nero"], "b", separa=False)
    elif v == 2:                                       # cuscino
        _poligono(t, [(4, 9), (16, 11), (28, 8), (26, 18), (28, 27), (16, 25), (4, 28), (6, 18)], a, "c")
        for x, y in ((4, 9), (28, 8), (28, 27), (4, 28)):
            _p(t, x, y, 1.6, b, f"n{x}{y}")
    elif v == 3:                                       # guanto
        segmento(t, (15, 17), (15, 24), 6.4, 5.6, a, "p")
        for i, (x, y) in enumerate(((9, 7), (13, 4), (17, 4), (21, 7))):
            segmento(t, (11 + i * 2.8, 15), (x, y), 1.9, 1.6, a, f"d{i}", uniti=("p",))
        segmento(t, (20, 20), (26, 15), 2, 1.6, a, "po", uniti=("p",)); segmento(t, (10, 28), (20, 28), 1.8, 1.8, b, "or")
    elif v == 4:                                       # sipario
        segmento(t, (3, 4), (29, 4), 1.6, 1.6, T["oro"], "asta"); _poligono(t, [(4, 6), (15, 6), (12, 16), (6, 29), (4, 29)], a, "s1"); _poligono(t, [(17, 6), (28, 6), (28, 29), (26, 29), (20, 16)], a, "s2")
    elif v == 5:                                       # stendardo
        segmento(t, (6, 3), (6, 30), 1.2, 1.2, T["legno"], "asta"); _poligono(t, [(7, 5), (28, 7), (23, 13), (27, 21), (18, 18), (13, 24), (7, 19)], a, "d")
    elif v == 6:                                       # suola
        segmento(t, (13, 8), (12, 17), 5.6, 4.4, a, "s"); segmento(t, (12, 17), (13, 26), 4.0, 4.0, a, "s", uniti=("s",)); segmento(t, (13, 9), (13, 9), 1.8, 1.8, None, "s", separa=False, colore_fisso=colore("ink"))
        segmento(t, (22, 27), (28, 27), 1.0, 1.0, b, "l")
    else:                                              # velo
        _poligono(t, [(6, 6), (26, 4), (28, 14), (24, 28), (17, 23), (10, 29), (5, 18)], a, "v"); _riga(t, (12, 8), (11, 25), "v", a.toni[0]); _riga(t, (20, 7), (19, 22), "v", a.toni[0])
    _s(t, s, *((16, 12), (16, 20), (16, 18), (15, 21), (16, 22), (16, 13), (13, 20), (16, 15))[v], "yellow" if a in (T["nero"], T["notte"], T["vino"], T["blu"]) else "white")


def candela(t, a, b, v, s, raro):
    if v == 0:
        segmento(t, (16, 14), (16, 28), 4.2, 4.4, a, "c"); segmento(t, (12, 16), (12, 20), 1.0, 1.4, a, "g", uniti=("c",)); segmento(t, (16, 11), (17, 5), 2.2, 0.5, T["ambra"], "f")
    elif v == 1:                                       # nel portacandela
        segmento(t, (16, 12), (16, 23), 3.0, 3.0, a, "c"); segmento(t, (6, 26), (26, 26), 2.2, 2.2, b, "p"); segmento(t, (26, 24), (27, 21), 1.2, 1.2, b, "m"); segmento(t, (16, 9), (15, 3), 2.0, 0.5, T["ambra"], "f")
    elif v == 2:                                       # bastoncini d'incenso
        for i, x in enumerate((9, 15, 21)):
            segmento(t, (16, 28), (x, 11), 0.8, 0.8, a, f"b{i}"); _p(t, x, 10, 1.1, T["ambra"], f"br{i}")
        segmento(t, (9, 8), (13, 2), 0.8, 1.6, T["argento"], "fu"); segmento(t, (8, 28), (24, 28), 2.0, 2.0, b, "ba")
    elif v == 3:                                       # turibolo
        _p(t, 16, 21, 7, b, "t"); _p(t, 16, 14, 4.6, b, "t2")
        for x in (10, 16, 22):
            segmento(t, (x, 15), (16, 3), 0.5, 0.5, T["ferro"], f"c{x}", separa=False)
        segmento(t, (22, 11), (27, 4), 1.4, 2.4, a, "fu")
    elif v == 4:                                       # grani in un piattino
        _poligono(t, [(3, 21), (29, 21), (24, 28), (8, 28)], b, "p")
        for i, (x, y) in enumerate(((10, 19), (15, 18), (20, 19), (12.5, 14.5), (17.5, 14.5), (15, 11))):
            _p(t, x, y, 2.6, a, f"g{i}")
    else:                                              # mano di gloria
        segmento(t, (16, 19), (16, 27), 5.4, 4.6, a, "p")
        for i, (x, y) in enumerate(((9, 12), (13, 9), (17, 9), (21, 11), (25, 16))):
            segmento(t, (12 + i * 2, 18), (x, y), 1.7, 1.4, a, f"d{i}", uniti=("p",)); segmento(t, (x, y - 2.4), (x + 0.5, y - 5), 1.2, 0.4, T["ambra"], f"f{i}")
    _s(t, s, *((16, 22), (16, 18), (24, 24), (16, 21), (16, 25), (16, 23))[v], "white" if a not in (T["bianco"], T["osso"]) else "red_d")


def lingotto(t, a, b, v, s, raro):
    if v == 0:
        _poligono(t, [(9, 13), (23, 13), (28, 25), (4, 25)], a, "f"); _poligono(t, [(11, 8), (21, 8), (23, 13), (9, 13)], Rampa_l(a), "s")
    elif v == 1:                                       # barra in piedi
        _poligono(t, [(10, 6), (20, 6), (20, 28), (10, 28)], a, "f"); _poligono(t, [(20, 6), (25, 3), (25, 24), (20, 28)], a, "l"); _poligono(t, [(10, 6), (15, 3), (25, 3), (20, 6)], Rampa_l(a), "s")
    elif v == 2:                                       # pepita
        _poligono(t, [(5, 21), (8, 11), (15, 6), (25, 10), (28, 19), (21, 27), (10, 27)], a, "f"); _poligono(t, [(8, 11), (15, 6), (19, 13), (11, 17)], Rampa_l(a), "s", separa=False)
    elif v == 3:                                       # due barre incrociate
        segmento(t, (6, 25), (26, 8), 3.4, 3.4, a, "b1"); segmento(t, (6, 8), (26, 25), 3.4, 3.4, b, "b2")
    else:                                              # foglio
        _poligono(t, [(5, 10), (24, 5), (28, 20), (9, 27)], a, "f"); _poligono(t, [(24, 5), (28, 20), (22, 19)], a, "p")
    _s(t, s, *((16, 19), (15, 17), (18, 19), (16, 16), (16, 16))[v], "slate_d" if a not in (T["ferro"], T["nero"]) else "white")


def erba(t, a, b, v, s, raro):
    if v == 0:                                         # mazzetto legato
        for i, (x, y, m) in enumerate(((2, 13, 7), (29, 11, 25), (7, 5, 11), (25, 4, 21), (16, 2, 15))):
            segmento(t, (16, 23), (m, (y + 21) / 2 - 1), 1.3, 1.7, a, f"s{i}"); segmento(t, (m, (y + 21) / 2 - 1), (x, y), 1.7, 0.4, a, f"s{i}", uniti=(f"s{i}",))
        for x in (11, 16, 21):
            segmento(t, (16, 24), (x, 30), 1.1, 0.9, T["muschio"], f"g{x}")
        segmento(t, (13.6, 23.4), (18.4, 23.4), 1.6, 1.6, b, "n")
    elif v == 1:                                       # muschio
        for i, (x, y, r) in enumerate(((8, 22, 5), (16, 24, 6), (24, 22, 5), (12, 17, 5), (20, 17, 5.4), (16, 13, 4))):
            _p(t, x, y, r, a, f"m{i}", uniti=("m0",))
    elif v == 2:                                       # quadrifoglio (a cinque)
        for i in range(5):
            q = -np.pi / 2 + i * 2 * np.pi / 5
            _p(t, 16 + np.cos(q) * 7, 13 + np.sin(q) * 7, 4.2, a, f"f{i}")
        _p(t, 16, 13, 3.2, a, "ce", uniti=tuple(f"f{i}" for i in range(5))); segmento(t, (16, 16), (20, 30), 1.0, 0.8, a, "g")
    elif v == 3:                                       # spiga
        segmento(t, (9, 30), (20, 5), 0.8, 0.6, a, "g")
        for i in range(6):
            x, y = 12.5 + i * 1.5, 21 - i * 3.2
            segmento(t, (x, y), (x - 4, y - 3), 1.6, 1.0, a, f"a{i}"); segmento(t, (x, y), (x + 5, y - 1), 1.6, 1.0, a, f"b{i}")
    elif v == 4:                                       # foglia sola
        _poligono(t, [(16, 3), (22, 8), (27, 9), (24, 15), (26, 22), (18, 23), (16, 25), (14, 23), (6, 22), (8, 15), (5, 9), (10, 8)], a, "f"); segmento(t, (16, 5), (16, 30), 0.6, 0.8, b, "n", separa=False)
    else:                                              # vischio
        segmento(t, (16, 3), (16, 14), 0.9, 0.9, b, "g")
        for e in (-1, 1):
            segmento(t, (16, 13), (16 + e * 10, 22), 1.6, 3.0, a, f"f{e}"); segmento(t, (16, 11), (16 + e * 11, 6), 1.2, 2.6, a, f"h{e}")
        for i, (x, y) in enumerate(((14, 18), (18, 18), (16, 22))):
            _p(t, x, y, 2.2, T["bianco"], f"b{i}")
    _s(t, s, *((26, 27), (16, 19), (16, 13), (25, 25), (16, 14), (26, 5))[v], "white")


def radice(t, a, b, v, s, raro):
    if v == 0:                                         # fittone col ciuffo
        segmento(t, (16, 11), (16, 20), 5, 4, a, "r"); segmento(t, (16, 20), (13, 30), 3.6, 0.6, a, "r", uniti=("r",)); segmento(t, (13, 18), (5, 24), 1.8, 0.5, a, "r2"); segmento(t, (19, 17), (27, 23), 1.8, 0.5, a, "r3")
        for x in (10, 16, 22):
            segmento(t, (16, 9), (x, 4), 1.0, 1.8, b, f"c{x}")
    elif v == 1:                                       # corteccia
        _poligono(t, [(8, 4), (22, 3), (25, 14), (23, 28), (10, 29), (6, 16)], a, "c")
        for x in (11, 16, 20):
            _riga(t, (x, 7), (x + 1, 26), "c", a.toni[0])
    elif v == 2:                                       # mandragora: un omino che urla
        _p(t, 16, 12, 5.4, a, "t"); segmento(t, (16, 16), (16, 22), 4.4, 3.8, a, "t", uniti=("t",))
        for e in (-1, 1):
            segmento(t, (16 + e * 3, 17), (16 + e * 10, 22), 1.6, 0.6, a, f"b{e}"); segmento(t, (16 + e * 2, 23), (16 + e * 6, 30), 2.0, 0.6, a, f"g{e}"); segmento(t, (16, 8), (16 + e * 6, 4), 1.0, 1.8, b, f"f{e}")
        griglia(t, ["k.k", "...", ".k.", ".k."], {"k": colore("ink")}, 15, 10, "faccia", separa=False)
    elif v == 3:                                       # ritorta
        for i in range(14):
            _p(t, 16 + 7 * np.sin(i * 0.7), 4 + i * 1.8, 3.2 - i * 0.12, a, "r", uniti=("r",))
        segmento(t, (22, 9), (28, 5), 1.4, 0.5, a, "r2")
    elif v == 4:                                       # verme
        for i in range(16):
            _p(t, 5 + i * 1.5, 18 + 5 * np.sin(i * 0.62), 3.0, a if i % 3 else b, f"v{i % 3 == 0}", uniti=("vTrue", "vFalse"))
        griglia(t, ["k"], {"k": colore("ink")}, 28, 16, "o", separa=False)
    else:                                              # groviglio
        for i in range(5):
            segmento(t, (6 + i * 5, 6 + (i % 2) * 3), (26 - i * 5, 27 - (i % 3) * 2), 1.9, 1.2, a if i % 2 else b, f"r{i}")
    _s(t, s, *((16, 14), (16, 16), (27, 27), (6, 24), (16, 7), (16, 16))[v], "cream" if a is not T["osso"] else "red_d")


def fungo(t, a, b, v, s, raro):
    if v == 2:                                         # muffa
        for i, (x, y, r) in enumerate(((9, 20, 5.4), (18, 22, 6.4), (24, 16, 4), (14, 13, 4.6), (21, 9, 2.6))):
            _p(t, x, y, r, a if i % 2 else b, f"m{i}")
        _s(t, s, 17, 22, "white"); return
    segmento(t, (16, 17), (16, 28), 3.2, 4.0, T["osso"], "g"); segmento(t, (8, 14), (24, 14), 4.6, 4.6, a, "c"); segmento(t, (12, 10), (20, 10), 5, 5, a, "c", uniti=("c",))
    if v == 1:
        segmento(t, (25, 24), (25, 29), 1.6, 1.8, T["osso"], "g2"); segmento(t, (23, 22), (27, 22), 2.2, 2.2, a, "c2")
    for x, y in ((11, 11), (18, 8), (22, 14)):
        _p(t, x, y, 1.3, b, f"p{x}", uniti=("c",), separa=False)
    _s(t, s, 16, 12, "white")


def seme(t, a, b, v, s, raro):
    if v == 0:                                         # ghianda
        segmento(t, (16, 16), (16, 23), 6.4, 3.6, a, "g"); segmento(t, (10, 12), (22, 12), 3.4, 3.4, b, "c"); segmento(t, (16, 8), (18, 3), 1.0, 1.0, b, "p")
    elif v == 1:                                       # seme col germoglio
        segmento(t, (16, 22), (16, 24), 6.6, 5.0, a, "s"); segmento(t, (16, 16), (16, 9), 0.9, 0.9, T["verde"], "g"); segmento(t, (16, 9), (9, 5), 0.8, 2.4, T["verde"], "f1"); segmento(t, (16, 9), (23, 6), 0.8, 2.4, T["verde"], "f2")
    elif v == 2:                                       # tre semi
        for i, (x, y) in enumerate(((10, 20), (21, 22), (17, 11))):
            segmento(t, (x, y - 2), (x, y + 2), 2.2, 4.0, a, f"s{i}")
    elif v == 3:                                       # rosario
        for i in range(13):
            q = i / 13 * 2 * np.pi - np.pi / 2
            _p(t, 16 + 9.5 * np.cos(q), 13 + 8.5 * np.sin(q), 1.9, a if i else b, f"g{i}")
        segmento(t, (16, 23), (16, 30), 0.9, 0.9, b, "c"); segmento(t, (13.4, 26), (18.6, 26), 0.9, 0.9, b, "c", uniti=("c",))
    elif v == 5:                                       # la stella cadente: la testa e' il seme
        for i, (x, y) in enumerate(((3, 20), (6, 27), (13, 30))):
            segmento(t, (19, 12), (x, y), 2.6, 0.4, b, f"c{i}", uniti=("c0", "c1"))
        for i in range(5):
            q = -np.pi / 2 + i * 2 * np.pi / 5
            segmento(t, (20, 12), (20 + 10 * np.cos(q), 12 + 10 * np.sin(q)), 3.6, 0.6, a, "s", uniti=("s",))
        segmento(t, (20, 10), (20, 13), 1.2, 2.8, T["legno"], "se")
    else:                                              # trottola
        segmento(t, (16, 3), (16, 9), 1.2, 1.2, b, "m"); _poligono(t, [(5, 12), (27, 12), (16, 29)], a, "t"); segmento(t, (6, 12), (26, 12), 2.2, 2.2, b, "f")
    _s(t, s, *((16, 20), (16, 23), (17, 12), (16, 13), (16, 17), (16, 17))[v], "white" if a not in (T["bianco"], T["argento"], T["osso"]) else "slate_d")


def piuma(t, a, b, v, s, raro):
    if v == 0:
        _poligono(t, [(9, 25), (6, 17), (9, 15), (9, 11), (17, 5), (28, 2), (27, 11), (22, 16), (20, 21), (17, 20), (15, 24)], a, "v")
        segmento(t, (3, 30), (26, 5), 0.8, 0.5, b, "f", separa=False)
        for x, y in ((9, 15), (13, 11), (19, 21), (22, 15)):
            segmento(t, (x, y), ((x + 15) / 2, (y + 17) / 2), 0.4, 0.4, None, "v", separa=False, colore_fisso=a.toni[0])
    elif v == 1:                                       # ala di falena
        _poligono(t, [(5, 21), (17, 20), (26, 21), (24, 25), (20, 26), (18, 30), (10, 28)], b, "a2"); _poligono(t, [(2, 22), (5, 12), (12, 5), (21, 2), (30, 3), (27, 8), (29, 12), (25, 14), (26, 19), (17, 21)], a, "a")
        for x, y in ((14, 6), (22, 5), (26, 10), (22, 18)):
            _riga(t, (4, 20), (x, y), "a", a.toni[0])
        _p(t, 19, 11, 3.4, b, "o"); _p(t, 19, 11, 1.6, T["nero"], "o2", separa=False); _w(t, 18, 10, 1); _p(t, 14, 25, 1.6, a, "o3", separa=False)
    else:                                              # colomba
        segmento(t, (10, 19), (20, 18), 5, 4.4, a, "c"); _p(t, 24, 13, 3.6, a, "t"); segmento(t, (27, 13), (30, 14), 1.0, 0.4, T["ambra"], "b"); segmento(t, (13, 16), (9, 4), 3.6, 1.0, a, "a"); segmento(t, (8, 20), (2, 23), 3, 1.4, a, "co")
        griglia(t, ["k"], {"k": colore("ink")}, 25, 12, "o", separa=False)
    _s(t, s, *((25, 25), (11, 18), (14, 20))[v], "slate_d" if a in (T["bianco"], T["argento"]) else "white")


def osso(t, a, b, v, s, raro):
    if v == 0:
        segmento(t, (9, 23), (23, 9), 2.2, 2.2, a, "o")
        for x, y in ((6, 22), (10, 26), (22, 6), (26, 10)):
            _p(t, x, y, 3.0, a, "o", uniti=("o",))
    elif v == 1:                                       # ossicini di gatto
        for i, (p, q) in enumerate((((5, 24), (16, 20)), ((14, 28), (25, 22)), ((9, 13), (21, 8)))):
            segmento(t, p, q, 1.3, 1.3, a, f"o{i}")
            for z in (p, q):
                _p(t, *z, 2.0, a, f"o{i}", uniti=(f"o{i}",))
        _p(t, 24, 14, 4.0, a, "t"); griglia(t, ["k.k"], {"k": colore("ink")}, 23, 13, "oc", separa=False)
    elif v == 3:                                       # fasciato come il pugno di un pugile
        osso(t, a, b, 0, None, raro)
        for i in range(3):
            segmento(t, (10.6 + i * 3, 17.6 - i * 3), (15 + i * 3, 21.6 - i * 3), 1.5, 1.5, b, f"b{i}")
        segmento(t, (13, 22), (15, 28), 1.4, 1.0, b, "co")
    else:                                              # giunto di marionetta
        segmento(t, (16, 3), (16, 12), 2.4, 2.4, a, "s"); _p(t, 16, 16, 5, b, "g"); segmento(t, (17, 19), (22, 29), 2.6, 2.2, a, "g2"); _p(t, 16, 16, 1.6, T["nero"], "vite")
    _s(t, s, 24, 26, "red")


def zanna(t, a, b, v, s, raro):
    if v == 0:                                         # dente
        segmento(t, (11, 12), (21, 12), 5, 5, a, "d"); segmento(t, (10, 16), (11, 27), 3, 0.7, a, "d", uniti=("d",)); segmento(t, (22, 16), (21, 27), 3, 0.7, a, "d", uniti=("d",))
    elif v == 1:                                       # zanna curva
        for i in range(12):
            u = i / 11
            _p(t, 9 + 14 * u ** 1.5, 5 + 23 * u, 5 * (1 - u) + 0.6, a, "z", uniti=("z",))
        segmento(t, (5, 5), (14, 5), 2, 2, b, "g")
    else:                                              # spina
        segmento(t, (4, 26), (28, 24), 2.0, 1.6, b, "r"); segmento(t, (13, 25), (18, 4), 4.0, 0.5, a, "s"); segmento(t, (23, 24), (27, 14), 2.0, 0.4, a, "s2")
    _w(t, *((9, 10), (9, 8), (14, 16))[v]); _s(t, s, *((16, 13), (12, 12), (8, 12))[v], "slate_d" if v == 0 else "white")


def corno(t, a, b, v, s, raro):
    if v == 0:                                         # palco
        segmento(t, (15, 28), (13, 14), 2.6, 2.0, a, "c")
        for q in ((13, 14, 5, 5), (13, 17, 24, 9), (18, 13, 21, 3), (9, 9, 12, 2), (24, 9, 29, 5)):
            segmento(t, q[:2], q[2:], 1.7, 0.6, a, "c", uniti=("c",))
    else:                                              # corno da richiamo
        for i in range(14):
            u = i / 13
            _p(t, 6 + 19 * u, 10 + 15 * u ** 2, 1.4 + 5 * u, a, "c", uniti=("c",))
        _p(t, 26, 25, 3.6, T["nero"], "b"); segmento(t, (12, 9), (13, 15), 1.0, 1.0, b, "f1"); segmento(t, (19, 13), (16, 22), 1.0, 1.0, b, "f2")
    _s(t, s, *((26, 25), (24, 8))[v], "cyan")


def occhio(t, a, b, v, s, raro):
    if v == 0:
        _poligono(t, [(2, 16), (10, 8), (22, 8), (30, 16), (22, 24), (10, 24)], T["bianco"], "o"); _p(t, 16, 16, 6, a, "i"); _p(t, 16, 16, 2.8, T["nero"], "p"); _w(t, 13, 12)
    elif v == 1:                                       # di gufo
        _p(t, 16, 16, 12, b, "o"); _p(t, 16, 16, 9, a, "i"); _p(t, 16, 16, 4.6, T["nero"], "p"); _w(t, 12, 10)
    else:                                              # di vetro
        _p(t, 16, 17, 10.5, T["bianco"], "o"); _p(t, 17, 18, 5, a, "i"); _p(t, 17, 18, 2.4, T["rosso"], "p"); _w(t, 10, 10, 3); segmento(t, (6, 28), (26, 28), 1.6, 1.6, b, "base")
    _s(t, s, 26, 5, "yellow")


def cuore(t, a, b, v, s, raro):
    if v == 0:
        _p(t, 11, 12, 6.2, a, "c"); _p(t, 21, 12, 6.2, a, "c", uniti=("c",)); _poligono(t, [(5, 14), (27, 14), (16, 29)], a, "c", separa=False)
    elif v == 1:                                       # vero, con le arterie
        segmento(t, (15, 15), (17, 23), 8, 4.6, a, "c"); segmento(t, (13, 9), (11, 3), 2.0, 1.8, a, "a1"); segmento(t, (18, 9), (22, 4), 2.2, 2.0, b, "a2")
    elif v == 2:                                       # fegato
        _poligono(t, [(3, 14), (10, 7), (24, 8), (29, 15), (22, 20), (13, 26), (6, 23)], a, "c")
    elif v == 3:                                       # lingua
        segmento(t, (8, 7), (24, 7), 4.4, 4.4, T["rosso"], "la"); segmento(t, (9, 8), (23, 8), 2.4, 2.4, T["nero"], "bo", separa=False)
        for x in (10, 14, 18, 22):
            griglia(t, ["ww"], {"w": colore("white")}, x - 1, 6, "de", separa=False)
        segmento(t, (16, 9), (16, 21), 5.0, 5.0, a, "c"); segmento(t, (13, 22), (11, 28), 3.0, 0.6, a, "c", uniti=("c",)); segmento(t, (19, 22), (21, 28), 3.0, 0.6, a, "c", uniti=("c",)); _riga(t, (15.5, 9), (15.5, 21), "c", a.toni[0])
    elif v == 4:                                       # tendine
        for i in range(5):
            segmento(t, (6 + i * 1.5, 27 - i), (22 + i * 1.5, 7 - i), 1.0, 1.0, a if i % 2 else b, f"t{i}")
        _p(t, 7, 26, 3, T["osso"], "o1"); _p(t, 26, 6, 3, T["osso"], "o2")
    elif v == 5:                                       # cellula
        _p(t, 16, 16, 12, a, "c"); _p(t, 18, 15, 5, b, "n"); _p(t, 18, 15, 2, T["bianco"], "n2")
        for i, (x, y) in enumerate(((8, 14), (11, 23), (22, 24), (12, 8))):
            _p(t, x, y, 1.5, b, f"o{i}")
    else:                                              # meta' e meta'
        _p(t, 11, 12, 6.2, a, "c"); _poligono(t, [(5, 14), (15.6, 11), (15.6, 28)], a, "c", separa=False); _p(t, 22, 12, 6.2, b, "d"); _poligono(t, [(28, 14), (17.4, 11), (17.4, 28)], b, "d", separa=False)
    _w(t, *((8, 9), (10, 13), (10, 10), (12, 13), (6, 24), (9, 10), (8, 9))[v]); _s(t, s, *((16, 16), (16, 18), (16, 15), (22, 10), (26, 25), (25, 7), (16, 16))[v], "white")


def pelo(t, a, b, v, s, raro):
    if v == 0:                                         # ciuffo legato
        segmento(t, (13, 4), (15, 8), 1.6, 2.0, a, "ci"); segmento(t, (19, 4), (17, 8), 1.6, 2.0, a, "ci2")
        for i, (x, y) in enumerate(((6, 24), (26, 23), (10, 28), (22, 28), (16, 30))):
            segmento(t, (16, 9), ((16 + x) / 2 + (x - 16) * 0.3, 17), 2.0, 3.2, a, f"p{i}", uniti=("p0", "p1")); segmento(t, ((16 + x) / 2 + (x - 16) * 0.3, 17), (x, y), 3.2, 0.5, a, f"p{i}", uniti=(f"p{i}",))
        segmento(t, (13, 9), (19, 9), 1.9, 1.9, b, "n")
    elif v == 1:                                       # pelle mutata
        _poligono(t, [(9, 3), (23, 3), (26, 12), (21, 14), (22, 29), (16, 26), (10, 29), (11, 14), (6, 12)], a, "p")
        for x in (13, 19):
            segmento(t, (x, 7), (x, 8), 1.2, 1.2, None, "p", separa=False, colore_fisso=colore("ink"))
    else:                                              # spazzola
        _poligono(t, [(3, 10), (22, 8), (29, 12), (23, 16), (4, 17)], b, "m")
        for i in range(7):
            segmento(t, (5 + i * 2.6, 17), (5 + i * 2.6, 26), 1.2, 0.9, a, f"s{i}")
    _s(t, s, *((26, 6), (16, 18), (26, 24))[v], "white")


def filo(t, a, b, v, s, raro):
    if v == 0:                                         # gomitolo
        _p(t, 15, 17, 10, a, "g")
        for i in range(4):
            _riga(t, (7 + i * 3, 11 + i * 1.6), (18 + i * 2, 25 - i), "g", a.toni[0])
        segmento(t, (23, 24), (30, 29), 0.8, 0.8, a, "c")
    elif v == 1:                                       # rocchetto
        for y in (6, 26):
            segmento(t, (8, y), (24, y), 2.0, 2.0, b, f"r{y}")
        _poligono(t, [(10, 8), (22, 8), (22, 24), (10, 24)], a, "g")
        for i in range(5):
            _riga(t, (10, 10 + i * 3), (22, 11 + i * 3), "g", a.toni[0])
        segmento(t, (22, 22), (29, 28), 0.7, 0.7, a, "c")
    elif v == 2:                                       # cappio
        segmento(t, (16, 2), (16, 13), 1.4, 1.4, a, "c"); segmento(t, (16, 9), (16, 14), 2.2, 2.2, a, "n")
        for i in range(18):
            q = i / 18 * 2 * np.pi
            _p(t, 16 + 6.4 * np.cos(q), 21.5 + 7 * np.sin(q), 1.4, a, "l", uniti=("l",))
    elif v == 3:                                       # tagliato, con le forbici
        segmento(t, (2.4, 7), (9, 9), 1.1, 1.1, a, "c1"); segmento(t, (9, 9), (11, 13), 1.1, 0.5, a, "c1", uniti=("c1",)); segmento(t, (29.6, 7), (23, 9), 1.1, 1.1, a, "c2"); segmento(t, (23, 9), (21, 13), 1.1, 0.5, a, "c2", uniti=("c2",)); _forbici(t, 16, 16, 0, 1.0, b, T["vino"])
    elif v == 4:                                       # teso fra due chiodi
        for x in (5, 27):
            segmento(t, (x, 8), (x, 24), 1.4, 0.6, b, f"ch{x}"); _p(t, x, 7, 2.4, b, f"te{x}")
        for i in range(12):
            _p(t, 5 + i * 2, 13 + 3 * np.sin(i / 11 * np.pi), 0.9, a, "f", uniti=("f",))
    else:                                              # annodato
        for i in range(22):
            u = i / 21 * 4 * np.pi
            _p(t, 16 + 11 * np.sin(u / 2), 16 + 8 * np.sin(u), 1.4, a, "n", uniti=("n",))
    _s(t, s, *((15, 17), (16, 16), (16, 22), (26, 7), (16, 24), (16, 27))[v], "white")


def chiave(t, a, b, v, s, raro):
    if v == 6:                                         # cardine
        _poligono(t, [(3, 9), (14, 9), (14, 24), (3, 24)], a, "c1"); _poligono(t, [(18, 9), (29, 9), (29, 24), (18, 24)], a, "c2"); segmento(t, (16, 6), (16, 27), 2.2, 2.2, b, "p")
        for x, y in ((6, 13), (6, 20), (25, 13), (25, 20)):
            griglia(t, ["kk", "kk"], {"k": colore("ink")}, x, y, f"v{x}{y}", separa=False)
        _s(t, s, 8, 17, "yellow"); return
    if v == 7:                                         # serratura
        _poligono(t, [(7, 4), (25, 4), (25, 28), (7, 28)], a, "s"); _p(t, 16, 13, 3.4, T["nero"], "b"); segmento(t, (16, 14), (16, 22), 1.6, 2.2, T["nero"], "b", uniti=("b",)); _s(t, s, 16, 25, "yellow"); return
    if v == 5:                                         # grimaldello
        segmento(t, (5, 27), (22, 10), 1.4, 1.0, a, "g"); segmento(t, (22, 10), (27, 9), 1.0, 0.8, a, "g", uniti=("g",)); segmento(t, (27, 9), (27, 13), 0.9, 0.7, a, "g", uniti=("g",)); _p(t, 6, 26, 3, b, "m"); _s(t, s, 12, 9, "cyan"); return
    segmento(t, (16, 12), (16, 29), 1.6, 1.6, a, "f")
    if v == 0:
        _p(t, 16, 8, 5.4, a, "a"); _p(t, 16, 8, 2.4, T["nero"], "b")
    elif v == 1:                                       # testa a trifoglio
        for x, y in ((11, 9), (21, 9), (16, 5)):
            _p(t, x, y, 3.8, a, "a", uniti=("a",))
        _p(t, 16, 8, 1.6, b, "b")
    elif v == 2:                                       # testa quadrata
        _poligono(t, [(9, 2), (23, 2), (23, 14), (9, 14)], a, "a"); _poligono(t, [(12, 5), (20, 5), (20, 11), (12, 11)], T["nero"], "b", separa=False)
        for y in (22, 27):
            segmento(t, (15, y), (9, y), 1.3, 1.3, a, f"d{y}", uniti=("f",))
        _s(t, s, 16, 8, "red"); return
    elif v == 3:                                       # testa a teschio
        _p(t, 16, 8, 6, a, "a"); griglia(t, ["kk.kk", "kk.kk", "..k.."], {"k": colore("ink")}, 14, 7, "o", separa=False)
    elif v == 4:                                       # testa a stella
        for i in range(5):
            q = -np.pi / 2 + i * 2 * np.pi / 5
            segmento(t, (16, 9), (16 + 8 * np.cos(q), 9 + 8 * np.sin(q)), 2.6, 0.5, a, "a", uniti=("a",))
    if v == 8:                                         # senza denti: il gambo liscio e la testa ad anello
        for i in range(12):
            q = i / 12 * 2 * np.pi
            _p(t, 16 + 5.2 * np.cos(q), 8 + 5.2 * np.sin(q), 1.7, a, "a", uniti=("a",))
        _s(t, s, 25, 17, "yellow"); return
    for y in (24, 28):
        segmento(t, (17, y), (22, y), 1.2, 1.2, a, f"d{y}", uniti=("f",))
    _s(t, s, 16, 8, "yellow") if v == 4 else _s(t, s, 25, 17, "yellow")


def chiodo(t, a, b, v, s, raro):
    if v == 0:
        segmento(t, (10, 9), (23, 28), 2.2, 0.6, a, "c"); segmento(t, (5, 11), (14, 5), 2.2, 2.2, a, "t")
    elif v == 1:                                       # quadro, piegato
        segmento(t, (9, 8), (14, 19), 2.2, 2.0, a, "c"); segmento(t, (14, 19), (25, 26), 2.0, 0.6, a, "c", uniti=("c",)); segmento(t, (4, 9), (13, 5), 2.4, 2.4, a, "t")
    elif v == 2:                                       # ago col filo
        pt = [(22, 7), (26, 5), (29, 9), (27, 14), (22, 17), (21, 21), (25, 24), (24, 28), (19, 29), (14, 28)]
        segmento(t, (3, 29), (22, 7), 0.6, 1.7, a, "a")
        for p, q in zip(pt, pt[1:]):
            segmento(t, p, q, 0.9, 0.9, b, "f", uniti=("f",))
        griglia(t, ["k", "k"], {"k": colore("ink")}, 21, 7, "o", separa=False)
    elif v == 6:                                       # con la corda ancora legata
        segmento(t, (8, 6), (20, 28), 2.4, 0.6, a, "c"); segmento(t, (3, 9), (13, 3), 2.3, 2.3, a, "t")
        for i in range(3):
            segmento(t, (8 + i * 1.6, 14 + i * 2.8), (15 + i * 1.6, 10.4 + i * 2.8), 1.3, 1.3, b, f"co{i}")
        segmento(t, (17, 12), (25, 14), 1.3, 1.3, b, "pe"); segmento(t, (25, 14), (26, 25), 1.3, 1.1, b, "pe", uniti=("pe",)); segmento(t, (26, 25), (24, 29), 1.0, 0.5, b, "pe", uniti=("pe",))
    elif v == 7:                                       # piantato nel coperchio
        _poligono(t, [(2, 18), (30, 14), (30, 26), (2, 30)], b, "as")
        for y in (0, 4, 8):
            _riga(t, (3, 20.5 + y), (28, 17 + y), "as", b.toni[0])
        segmento(t, (16, 6), (16, 20), 2.2, 1.8, a, "c"); segmento(t, (10, 5), (22, 5), 2.4, 2.4, a, "t")
        for x, y in ((12, 21), (20, 20), (18, 24)):
            _riga(t, (16, 21), (x, y), "as", colore("ink"))
    elif v == 3:                                       # punta di freccia
        _poligono(t, [(16, 2), (25, 17), (19, 16), (19, 28), (13, 28), (13, 16), (7, 17)], a, "p")
    elif v == 4:                                       # stilo
        segmento(t, (6, 28), (12, 21), 0.5, 2.2, a, "p"); segmento(t, (12, 21), (25, 5), 2.2, 2.0, b, "m"); _p(t, 13.5, 19.5, 2.4, T["oro"], "g"); segmento(t, (17, 15), (20, 17), 0.8, 0.8, T["oro"], "g2", separa=False)
    else:                                              # fra i denti di un ingranaggio
        ingranaggio(t, b, a, 0, None, False); segmento(t, (6, 5), (19, 19), 2.2, 1.0, a, "c"); segmento(t, (3.4, 9), (9, 3.4), 2.0, 2.0, a, "te")
    _s(t, s, *((23, 9), (24, 9), (9, 9), (16, 12), (24, 24), (25, 27), (26, 6), (26, 6))[v], "red" if a is not T["ruggine"] else "cream")


def carta(t, a, b, v, s, raro):
    if v == 0:                                         # foglio scritto
        _poligono(t, [(7, 4), (22, 4), (26, 8), (26, 28), (7, 28)], a, "f"); _poligono(t, [(22, 4), (26, 8), (22, 8)], b, "p")
        for i in range(4):
            _riga(t, (10, 21 + i * 2), (21 - i % 2 * 4, 21 + i * 2), "f", colore("slate"))
    elif v == 1:                                       # carta da gioco
        _poligono(t, [(9, 4), (24, 4), (24, 28), (9, 28)], a, "f"); segmento(t, (6, 9), (8, 28), 0.8, 0.8, b, "mazzo"); segmento(t, (9, 30), (23, 30), 0.8, 0.8, b, "mazzo2")
    elif v == 2:                                       # biglietto dentellato
        _poligono(t, [(2, 9), (30, 9), (30, 24), (2, 24)], a, "f"); _poligono(t, [(2, 9), (30, 9), (30, 11), (2, 11)], b, "f1", separa=False); _poligono(t, [(2, 22), (30, 22), (30, 24), (2, 24)], b, "f2", separa=False)
        for y in range(12, 22, 2):
            griglia(t, ["b"], {"b": b.toni[0]}, 22, y, "f", separa=False)
        for y in (10, 14, 18, 22):
            t.a[y:y + 2, 2] = False; t.a[y:y + 2, 29] = False
    elif v == 3:                                       # busta
        _poligono(t, [(3, 8), (29, 8), (29, 26), (3, 26)], a, "f"); _poligono(t, [(3, 8), (29, 8), (16, 19)], a, "l"); _p(t, 16, 18, 3, b, "c")
    elif v == 4:                                       # pagina strappata
        _poligono(t, [(8, 4), (12, 6), (15, 3), (19, 6), (24, 4), (25, 26), (20, 28), (16, 26), (11, 29), (7, 26)], a, "f")
        for i in range(4):
            _riga(t, (11, 11 + i * 4), (21, 11 + i * 4), "f", colore("slate"))
    elif v == 5:                                       # ritratto incorniciato
        _poligono(t, [(5, 3), (27, 3), (27, 29), (5, 29)], b, "co"); _poligono(t, [(8, 6), (24, 6), (24, 26), (8, 26)], a, "f"); _p(t, 16, 13, 3.8, T["osso"], "v"); _poligono(t, [(10, 26), (12, 19), (20, 19), (22, 26)], T["terra"], "b")
    elif v == 6:                                       # contratto con la firma
        _poligono(t, [(6, 3), (26, 3), (26, 29), (6, 29)], a, "f")
        for i in range(5):
            _riga(t, (9, 8 + i * 3), (23, 8 + i * 3), "f", colore("slate"))
        _p(t, 20, 25, 2.8, b, "si")
    elif v == 7:                                       # taccuino a quadretti
        _poligono(t, [(6, 5), (26, 5), (26, 28), (6, 28)], a, "f")
        for i in range(5):
            _riga(t, (6, 9 + i * 4), (26, 9 + i * 4), "f", colore("cyan")); _riga(t, (10 + i * 4, 5), (10 + i * 4, 28), "f", colore("cyan"))
    elif v == 8:                                       # lavagnetta
        _poligono(t, [(4, 6), (28, 6), (28, 25), (4, 25)], T["legno"], "co"); _poligono(t, [(6, 8), (26, 8), (26, 23), (6, 23)], a, "f")
    elif v == 10:                                      # il cavillo: nel contratto c'e' un buco da cui si passa
        _poligono(t, [(5, 2), (27, 2), (27, 30), (5, 30)], a, "f"); ys, xs = np.mgrid[0:t.h, 0:t.w]
        for i in range(3):
            _riga(t, (8, 5 + i * 2.4), (24 - i * 3, 5 + i * 2.4), "f", colore("slate"))
        _p(t, 16, 16, 5.4, T["oro"], "a"); segmento(t, (16, 17), (16, 25), 2.6, 4.4, T["oro"], "a", uniti=("a",)); _p(t, 16, 16, 3.4, T["notte"], "b", separa=False); segmento(t, (16, 17), (16, 25), 1.2, 2.6, T["notte"], "b", separa=False); griglia(t, ["w..", "...", "..w"], {"w": colore("white")}, 15, 15, "st", separa=False); return
    else:                                              # striscia
        _poligono(t, [(2, 12), (30, 10), (30, 20), (2, 22)], a, "f")
    c = {0: "red_d", 1: "red", 2: "red_d", 3: "yellow", 4: "red_d", 5: "ink", 6: "slate_d", 7: "red", 8: "white", 9: "red_d"}[v]
    _s(t, s, *((15, 12), (16.5, 16), (12, 17), (16, 18), (16, 21), (16.5, 13), (12, 25), (16, 17), (16, 16), (16, 16))[v], c if a is not T["nero"] else "white")


def pergamena(t, a, b, v, s, raro):
    if v == 0:                                         # arrotolata
        segmento(t, (7, 24), (25, 8), 4.6, 4.6, a, "r")
        for x, y in ((7, 24), (25, 8)):
            _p(t, x, y, 5, a, f"c{x}", uniti=("r",)); griglia(t, ["b"], {"b": colore("brown")}, x, y, f"s{x}", separa=False)
        segmento(t, (13, 13), (19, 20), 1.1, 1.1, b, "n", separa=False); _p(t, 16, 16.4, 3.2, b, "ce"); _s(t, s, 16, 16.4, "yellow")
        return
    if v == 1:                                         # aperta
        _poligono(t, [(6, 7), (26, 7), (26, 25), (6, 25)], a, "f")
        for y in (6, 26):
            segmento(t, (5, y), (27, y), 2.4, 2.4, a, f"r{y}"); _p(t, 4, y, 1.6, b, f"m{y}"); _p(t, 28, y, 1.6, b, f"n{y}")
    elif v == 2:                                       # mappa piegata
        for i, x in enumerate((3, 12, 21)):
            _poligono(t, [(x, 6 + (i % 2) * 3), (x + 9, 9 - (i % 2) * 3), (x + 9, 28 - (i % 2) * 3), (x, 25 + (i % 2) * 3)], a, f"p{i}")
        _riga(t, (6, 20), (24, 13), "p1", b.toni[1])
    elif v == 4:                                       # carta del cielo, con una stella che non c'era
        _poligono(t, [(3, 4), (29, 4), (29, 28), (3, 28)], T["osso"], "co"); _poligono(t, [(5, 6), (27, 6), (27, 26), (5, 26)], a, "f")
        st = [(8, 10), (13, 14), (18, 11), (24, 15), (19, 21), (11, 22)]
        for p, q in zip(st, st[1:]):
            _riga(t, p, q, "f", colore("blue"))
        for x, y in st:
            griglia(t, ["w"], {"w": colore("white")}, x, y, f"s{x}", separa=False)
        griglia(t, [".y.", "yyy", ".y."], {"y": colore("yellow")}, 22, 7, "piu", separa=False); return
    else:                                              # progetto blu: il mondo in proiezione
        _poligono(t, [(2, 4), (30, 4), (30, 26), (2, 26)], T["blu"], "f"); _p(t, 29, 26, 2.6, T["blu"], "an")
        for q in np.linspace(0, 2 * np.pi, 40):
            for r in (1.0, 0.42):
                griglia(t, ["w"], {"w": colore("white" if r == 1.0 else "cyan")}, int(16 + 8 * r * np.cos(q)), int(15 + 8 * np.sin(q)), "g", separa=False)
        _riga(t, (3, 15), (28, 15), "f", colore("cyan")); _riga(t, (16, 5), (16, 25), "f", colore("cyan"))
        for x in (4, 26):
            _riga(t, (x, 6), (x + 2, 6), "f", colore("white")); _riga(t, (x, 23), (x + 2, 23), "f", colore("white"))
        return
    _s(t, s, 16, 16, ("yellow", "red_d", "red_d", "white")[v])


def libro(t, a, b, v, s, raro):
    if v == 3:                                         # aperto
        _poligono(t, [(2, 9), (16, 12), (16, 28), (2, 25)], a, "s"); _poligono(t, [(30, 9), (16, 12), (16, 28), (30, 25)], a, "d"); _poligono(t, [(4, 8), (16, 11), (16, 25), (4, 22)], T["carta"], "ps"); _poligono(t, [(28, 8), (16, 11), (16, 25), (28, 22)], T["carta"], "pd"); _s(t, s, 10, 16, "slate_d"); return
    _poligono(t, [(7, 4), (24, 4), (24, 27), (7, 27)], a, "c"); _poligono(t, [(24, 5), (27, 7), (27, 29), (24, 27)], T["carta"], "p"); _poligono(t, [(7, 27), (24, 27), (27, 29), (10, 29)], T["carta"], "p2")
    if v == 1:                                         # con l'elastico
        segmento(t, (21, 4), (21, 27), 0.7, 0.7, b, "e", separa=False)
    if v == 2:                                         # con le borchie
        for x, y in ((8, 5), (21, 5), (8, 24), (21, 24)):
            griglia(t, ["YY", "YY"], {"Y": b.toni[2]}, x, y, f"b{x}{y}", separa=False)
    _riga(t, (9, 4), (9, 27), "c", a.toni[0]); _s(t, s, 15.5, 15, "yellow" if a not in (T["bianco"], T["carta"]) else "slate")


def specchio(t, a, b, v, s, raro):
    if v == 0:                                         # a mano
        _p(t, 16, 12, 10, b, "c"); _p(t, 16, 12, 7.6, a, "v"); segmento(t, (16, 23), (16, 30), 1.9, 1.9, b, "m")
    elif v == 1:                                       # lente con il manico
        _p(t, 13, 13, 9.6, b, "c"); _p(t, 13, 13, 7.4, a, "v"); segmento(t, (20, 20), (28, 28), 2.0, 2.4, T["legno"], "m")
    elif v == 2:                                       # cannocchiale
        segmento(t, (5, 25), (13, 18), 2.6, 3.0, b, "t1"); segmento(t, (13, 18), (21, 11), 3.6, 4.0, T["legno"], "t2"); segmento(t, (21, 11), (26, 7), 4.8, 5.0, b, "t3"); _p(t, 27, 6, 3, a, "v")
    elif v == 3:                                       # da borsetta, aperto
        for e, x in ((0, 9), (1, 23)):
            segmento(t, (x, 15), (x, 18), 7.4, 7.4, b, f"c{e}"); segmento(t, (x, 15), (x, 18), 4.8, 4.8, a if e == 0 else T["notte"], f"v{e}"); _w(t, x - 3, 13, 2)
        segmento(t, (16, 13), (16, 20), 1.4, 1.4, T["oro"], "ce")
    elif v == 4:                                       # da camerino, con le lampadine
        _poligono(t, [(4, 4), (28, 4), (28, 26), (4, 26)], b, "c"); _poligono(t, [(8, 8), (24, 8), (24, 23), (8, 23)], a, "v"); segmento(t, (8, 29), (24, 29), 1.4, 1.4, b, "b")
        for x, y in ((6, 9), (6, 15), (6, 21), (26, 9), (26, 15), (26, 21)):
            _p(t, x, y, 1.3, T["oro"], f"l{x}{y}")
    elif v == 5:                                       # ovale a parete
        segmento(t, (16, 11), (16, 21), 10, 10, b, "c"); segmento(t, (16, 11), (16, 21), 7.6, 7.6, a, "v"); _p(t, 16, 2.6, 1.6, T["oro"], "ci")
    else:                                              # monocolo graduato
        _p(t, 16, 15, 10.4, b, "c"); _p(t, 16, 15, 7.6, a, "v")
        for i in range(9):
            griglia(t, ["w"], {"w": colore("white")}, 11 + i, 15 + (i % 2), f"g{i}", separa=False)
        segmento(t, (23, 23), (29, 30), 0.7, 0.7, T["oro"], "ca")
    _w(t, *((11, 8), (8, 9), (26, 4), (13, 6), (10, 10), (11, 11), (11, 10))[v], 3); _s(t, s, *((17, 13), (14, 14), (13, 27), (16, 22), (17, 16), (17, 17), (16, 20))[v], "white" if a is not T["argento"] else "slate_d")


def moneta(t, a, b, v, s, raro):
    if v == 0:
        _p(t, 16, 16, 12, a, "m"); _p(t, 16, 16, 9, a, "m2")
    elif v == 1:                                       # di taglio, in piedi
        el = lambda x, rx, ry: [(x + rx * np.cos(q), 15 + ry * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 24, endpoint=False)]
        _poligono(t, el(18.5, 5.5, 12), a, "bordo"); _poligono(t, el(14, 5.5, 12), a, "m"); _poligono(t, el(14, 3.2, 8.6), a, "m2")
        segmento(t, (5, 29), (27, 29), 1.0, 1.0, T["legno"], "o"); segmento(t, (26, 9), (28, 14), 0.5, 0.5, None, "o1", colore_fisso=colore("white")); segmento(t, (4, 9), (3, 14), 0.5, 0.5, None, "o2", colore_fisso=colore("white"))
    elif v == 2:                                       # coppia
        _p(t, 11, 13, 8.4, a, "m"); _p(t, 21, 20, 8.4, b, "n")
    else:                                              # sacco di refurtiva
        segmento(t, (16, 20), (16, 22), 9, 9.6, T["terra"], "s"); segmento(t, (12, 10), (20, 10), 2.2, 2.2, T["terra"], "co"); segmento(t, (11, 13), (21, 13), 1.1, 1.1, a, "l"); _p(t, 26, 27, 2.8, a, "m1"); _p(t, 6, 28, 2.4, a, "m2")
    _s(t, s, *((16, 16), (14, 15), (21, 20), (16, 22))[v], "brown_d" if v != 3 else "yellow")


def sigillo(t, a, b, v, s, raro):
    if v == 0:                                         # ceralacca
        for i in range(9):
            q = i / 9 * 2 * np.pi
            _p(t, 16 + 9 * np.cos(q), 16 + 9 * np.sin(q), 3.4 + (i % 3) * 0.6, a, "c", uniti=("c",))
        _p(t, 16, 16, 9.6, a, "c", uniti=("c",)); _p(t, 16, 16, 6.6, a, "c2")
    elif v == 1:                                       # disco col bordo
        _p(t, 16, 16, 12, b, "b"); _p(t, 16, 16, 9.4, a, "c")
    elif v == 2:                                       # rombo
        _poligono(t, [(16, 2), (30, 16), (16, 30), (2, 16)], b, "b"); _poligono(t, [(16, 6), (26, 16), (16, 26), (6, 16)], a, "c")
    elif v == 3:                                       # ottagono
        _poligono(t, [(10, 3), (22, 3), (29, 10), (29, 22), (22, 29), (10, 29), (3, 22), (3, 10)], b, "b"); _poligono(t, [(11, 6), (21, 6), (26, 11), (26, 21), (21, 26), (11, 26), (6, 21), (6, 11)], a, "c")
    elif v == 4:                                       # scudetto
        _poligono(t, [(5, 4), (27, 4), (27, 17), (16, 30), (5, 17)], b, "b"); _poligono(t, [(8, 7), (24, 7), (24, 16), (16, 26), (8, 16)], a, "c")
    else:                                              # timbro col manico
        segmento(t, (16, 5), (16, 8), 4, 3.4, b, "p"); segmento(t, (16, 11), (16, 18), 2.4, 3.0, b, "m"); _poligono(t, [(6, 19), (26, 19), (27, 25), (5, 25)], b, "ba"); segmento(t, (6, 28), (26, 28), 1.4, 1.4, a, "i"); _s(t, s, 16, 22, "yellow"); return
    _w(t, *((10, 10), (9, 10), (13, 10), (9, 9), (10, 9))[v]); _s(t, s, 16.4, (16, 16, 16, 16, 14)[v], "white" if a not in (T["bianco"], T["argento"]) else "slate_d")


def ingranaggio(t, a, b, v, s, raro):
    if v == 0:
        for i in range(8):
            q = i * np.pi / 4
            segmento(t, (16, 16), (16 + 12.4 * np.cos(q), 16 + 12.4 * np.sin(q)), 2.6, 2.2, a, "g", uniti=("g",))
        _p(t, 16, 16, 9, a, "g", uniti=("g",)); _p(t, 16, 16, 3.6, T["nero"], "b")
    elif v == 1:                                       # astrolabio
        _p(t, 16, 17, 11.6, a, "g"); _p(t, 16, 17, 8.6, b, "q"); segmento(t, (9, 24), (23, 10), 1.0, 1.0, T["oro"], "al"); _p(t, 16, 4, 2.0, a, "an")
        for i in range(8):
            q = i * np.pi / 4
            griglia(t, ["w"], {"w": colore("white")}, int(16 + 10 * np.cos(q)), int(17 + 10 * np.sin(q)), f"t{i}", separa=False)
    elif v == 2:                                       # bilancia
        segmento(t, (16, 5), (16, 26), 1.3, 1.3, a, "c"); segmento(t, (5, 9), (27, 9), 1.2, 1.2, a, "b"); segmento(t, (9, 28), (23, 28), 1.8, 1.8, a, "ba"); _p(t, 16, 5, 2, b, "po")
        for x in (7, 25):
            segmento(t, (x - 4, 19), (x + 4, 19), 1.9, 1.9, b, f"p{x}"); _riga(t, (x, 10), (x - 4, 18), f"f{x}", colore("grey")); _riga(t, (x, 10), (x + 4, 18), f"g{x}", colore("grey"))
    elif v == 3:                                       # bussola
        _p(t, 16, 16, 12, a, "g"); _p(t, 16, 16, 9.2, T["bianco"], "q"); segmento(t, (16, 16), (22, 9), 1.8, 0.4, T["rosso"], "n"); segmento(t, (16, 16), (10, 23), 1.8, 0.4, T["blu"], "su"); _p(t, 16, 16, 1.2, T["oro"], "pe")
    elif v == 4:                                       # ruota di carro
        for i in range(20):
            q = i / 20 * 2 * np.pi
            _p(t, 16 + 11.6 * np.cos(q), 16 + 11.6 * np.sin(q), 2.0, a, "r", uniti=("r",))
        for i in range(4):
            q = i * np.pi / 4
            segmento(t, (16 - 10 * np.cos(q), 16 - 10 * np.sin(q)), (16 + 10 * np.cos(q), 16 + 10 * np.sin(q)), 1.0, 1.0, a, f"ra{i}")
        _p(t, 16, 16, 3.4, b, "mo")
    else:                                              # telaio
        for q in ((5, 5, 5, 28), (27, 5, 27, 28), (4, 6, 28, 6), (4, 25, 28, 25)):
            segmento(t, q[:2], q[2:], 1.8, 1.8, a, "t", uniti=("t",))
        for i in range(5):
            _riga(t, (9 + i * 3.5, 8), (9 + i * 3.5, 23), f"o{i}", b.toni[2])
        _poligono(t, [(8, 17), (24, 17), (24, 23), (8, 23)], b, "te")
    _s(t, s, *((26, 27), (26, 28), (16, 14), (27, 27), (16, 16), (16, 20))[v], "white")


def clessidra(t, a, b, v, s, raro):
    for y in (4, 28):
        segmento(t, (7, y), (25, y), 2.0, 2.0, b, f"b{y}")
    _poligono(t, [(8, 6), (24, 6), (17, 16), (24, 26), (8, 26), (15, 16)], T["vetro"], "v"); _poligono(t, [(10, 7), (22, 7), (17, 14), (15, 14)], a, "s1", separa=False)
    _riga(t, (16, 14), (16, 18), "s2", a.toni[1]); _s(t, s, 16, 22, "red_d")


def calice(t, a, b, v, s, raro):
    if v == 0:
        _poligono(t, [(6, 4), (26, 4), (23, 15), (16, 19), (9, 15)], a, "c"); segmento(t, (16, 18), (16, 25), 1.6, 1.6, a, "g"); segmento(t, (9, 28), (23, 28), 1.8, 1.8, a, "p"); segmento(t, (8, 5), (24, 5), 1.0, 1.0, b, "vi", separa=False)
        _crepa(t, 17, 6)
    elif v == 1:                                       # crogiolo
        _poligono(t, [(5, 10), (27, 10), (23, 28), (9, 28)], a, "c"); segmento(t, (6, 9), (26, 9), 2.2, 2.2, a, "o"); segmento(t, (9, 9), (23, 9), 1.1, 1.1, b, "me", separa=False); segmento(t, (3, 14), (6, 14), 1.6, 1.6, a, "m1"); segmento(t, (26, 14), (29, 14), 1.6, 1.6, a, "m2")
    else:                                              # boccale
        _poligono(t, [(6, 9), (21, 9), (22, 28), (5, 28)], a, "c"); segmento(t, (22, 13), (27, 15), 1.5, 1.5, b, "m"); segmento(t, (27, 15), (22, 23), 1.5, 1.5, b, "m", uniti=("m",))
        for i, x in enumerate((7, 11, 16, 20)):
            _p(t, x, 7.6 - i % 2, 3, T["bianco"], f"s{i}")
        for y in (14, 24):
            segmento(t, (6, y), (21, y), 0.9, 0.9, b, f"f{y}", separa=False)
    _s(t, s, *((12, 11), (16, 19), (13.5, 19))[v], "yellow")


def campana(t, a, b, v, s, raro):
    if v == 0:
        _poligono(t, [(12, 5), (20, 5), (23, 16), (28, 25), (4, 25), (9, 16)], a, "c"); _p(t, 16, 27, 2.6, b, "b"); _p(t, 16, 3.6, 1.8, b, "a")
        _crepa(t, 18, 18); _crepa(t, 19, 12)
    elif v == 1:                                       # sonaglio
        segmento(t, (9, 29), (16, 16), 1.6, 1.6, b, "m"); _p(t, 19, 11, 8, a, "s"); segmento(t, (13, 14), (25, 9), 0.8, 0.8, b, "f", separa=False); griglia(t, ["kk.kk"], {"k": colore("ink")}, 17, 14, "fe", separa=False)
    else:                                              # campanaccio
        _poligono(t, [(10, 9), (22, 9), (25, 27), (7, 27)], a, "c"); segmento(t, (6, 7), (26, 7), 2.0, 2.0, b, "co"); _p(t, 16, 28, 2.2, T["ferro"], "b")
    _s(t, s, *((11, 17), (26, 22), (16, 18))[v], "white")


def maschera(t, a, b, v, s, raro):
    if v == 0:
        segmento(t, (16, 12), (16, 21), 10, 6.4, a, "m"); segmento(t, (11, 14), (13, 14), 1.4, 1.4, None, "m", separa=False, colore_fisso=a.toni[0]); segmento(t, (19, 14), (21, 14), 1.4, 1.4, None, "m", separa=False, colore_fisso=a.toni[0]); _riga(t, (17, 15), (17, 19), "m", a.toni[0])
        for e in (-1, 1):
            segmento(t, (16 + e * 10, 9), (16 + e * 13, 14), 0.9, 0.7, b, f"n{e}"); segmento(t, (16 + e * 13, 14), (16 + e * 11, 23), 0.7, 0.6, b, f"n{e}", uniti=(f"n{e}",))
        _w(t, 9, 7, 3)
    else:                                              # naso finto
        segmento(t, (15, 6), (17, 20), 3, 6.4, a, "n"); _p(t, 11, 22, 3.6, a, "n", uniti=("n",)); _p(t, 23, 22, 3.6, a, "n", uniti=("n",))
        for x in (13, 21):
            griglia(t, ["kk"], {"k": colore("ink")}, x, 25, f"na{x}", separa=False)
        segmento(t, (6, 18), (2, 12), 0.6, 0.6, b, "e1"); segmento(t, (28, 18), (31, 12), 0.6, 0.6, b, "e2")
    _s(t, s, 16, 14, "slate")


def corona(t, a, b, v, s, raro):
    if v == 0:
        _poligono(t, [(4, 26), (3, 9), (10, 16), (16, 5), (22, 16), (29, 9), (28, 26)], a, "c"); segmento(t, (5, 25), (27, 25), 2.2, 2.2, a, "f")
        for i, x in enumerate((3, 16, 29)):
            _p(t, x, 8 if i != 1 else 4, 1.9, b, f"g{i}")
    elif v == 1:                                       # di fiori
        for i in range(10):
            q = i / 10 * 2 * np.pi
            _p(t, 16 + 10.4 * np.cos(q), 16 + 9 * np.sin(q), 3.6 if i % 2 else 2.6, a if i % 2 else b, f"f{i}")
    elif v == 2:                                       # mitra
        _poligono(t, [(8, 28), (6, 14), (16, 2), (26, 14), (24, 28)], a, "m"); segmento(t, (8, 26), (24, 26), 2.0, 2.0, b, "f"); segmento(t, (16, 6), (16, 24), 1.2, 1.2, b, "v", separa=False)
    else:                                              # scettro
        segmento(t, (7, 29), (20, 11), 1.4, 1.4, a, "a"); _p(t, 23, 8, 5.4, b, "g"); _p(t, 23, 8, 2.6, a, "g2"); _p(t, 7, 29, 2, b, "p")
    _s(t, s, *((16, 20), (16, 16), (11, 17), (10, 9))[v], "red_d" if a in (T["osso"], T["bianco"], T["argento"], T["oro"]) else "yellow")


def porta(t, a, b, v, s, raro):
    if v == 3:                                         # un angolo di stanza
        _poligono(t, [(16, 6), (30, 2), (30, 24), (16, 28)], a, "d"); _poligono(t, [(16, 6), (2, 2), (2, 24), (16, 28)], b, "s"); _poligono(t, [(2, 24), (16, 28), (30, 24), (16, 20)], T["terra"], "p"); _s(t, s, 23, 13, "yellow"); return
    if v == 4:                                         # due distanze che si toccano
        _poligono(t, [(1, 14), (7, 14), (7, 9), (14, 16), (7, 23), (7, 18), (1, 18)], a, "s"); _poligono(t, [(31, 14), (25, 14), (25, 9), (18, 16), (25, 23), (25, 18), (31, 18)], b, "d"); segmento(t, (16, 4), (16, 28), 1.1, 1.1, T["oro"], "z"); return
    if v == 1:                                         # mai esistita: solo il segno di dove starebbe
        _poligono(t, [(5, 8), (10, 3), (22, 3), (27, 8), (27, 30), (5, 30)], T["notte"], "co")
        bordo = [(7, y) for y in range(9, 30, 4)] + [(24, y) for y in range(9, 30, 4)]
        for x, y in bordo:
            griglia(t, ["b", "b"], {"b": colore("white")}, x, y, f"b{x}{y}", separa=False)
        for x in (10, 14, 18, 21):
            griglia(t, ["bb"], {"b": colore("white")}, x, 5, f"t{x}", separa=False)
        _p(t, 20.5, 18.5, 1.3, T["oro"], "po", separa=False); _s(t, s, 14, 15, "white"); return
    if v in (6, 7):                                    # col telaio d'oro: 6 sigillata, 7 meta' giorno e meta' notte
        _poligono(t, [(5, 6), (10, 2), (22, 2), (27, 6), (27, 30), (5, 30)], T["oro"], "co")
        if v == 6:
            _poligono(t, [(8, 7), (12, 5), (20, 5), (24, 7), (24, 30), (8, 30)], a, "a")
            for e in (-1, 1):
                for i in range(9):
                    _p(t, 16 + e * (i * 2 - 8), 9 + i * 2.2, 1.2, T["ferro"], f"ca{e}{i % 2}", uniti=(f"ca{e}{1 - i % 2}",))
            _p(t, 16, 18, 4, b, "ce"); _s(t, s, 16, 18, "yellow"); return
        _poligono(t, [(8, 7), (12, 5), (16, 5), (16, 30), (8, 30)], a, "n"); _poligono(t, [(16, 5), (20, 5), (24, 7), (24, 30), (16, 30)], b, "g"); _s(t, "stelle:white", 12, 13, "white"); _s(t, "luna:white", 12, 21, "white"); _s(t, "sole:white", 20.5, 13, "white"); return
    if v == 5:                                         # l'orlo del mondo
        _p(t, 16, 28, 15, a, "m"); t.a[29:] = False; _poligono(t, [(1, 21), (31, 21), (31, 30), (1, 30)], T["notte"], "v")
        for x, y in ((6, 7), (24, 5), (15, 4), (28, 13), (3, 14)):
            griglia(t, ["w"], {"w": colore("white")}, x, y, f"s{x}", separa=False)
        _s(t, s, 16, 25, "yellow"); return
    _poligono(t, [(6, 3), (26, 3), (26, 30), (6, 30)], b, "co"); _poligono(t, [(9, 6), (23, 6), (23, 30), (9, 30)], a, "a"); _p(t, 20.5, 19, 1.3, T["oro"], "po")
    if v == 2:                                         # rotta
        _poligono(t, [(20, 2), (28, 2), (28, 15), (17, 11)], T["nero"], "ro", separa=False); t.a[2:12, 20:29] = False
    _s(t, s, 16, 13, "white")


def tavoletta(t, a, b, v, s, raro):
    if v == 0:
        _poligono(t, [(6, 7), (12, 3), (24, 5), (27, 13), (25, 28), (8, 29)], a, "t")
        for i in range(4):
            _riga(t, (10, 19 + i * 2.4), (22 - i, 19 + i * 2.4), "t", a.toni[0])
    elif v == 5:                                       # incisa con la doppia elica
        _poligono(t, [(5, 7), (11, 2), (24, 4), (28, 12), (26, 29), (6, 30)], a, "t")
        for i in range(24):
            y, w = 5 + i, 5 * np.sin(i * 0.42)
            if i % 4 == 2:
                _riga(t, (16 - w, y), (16 + w, y), "t", colore("grey_l"))
            griglia(t, ["##"], {"#": b.toni[1]}, int(16 - w), y, "e1", separa=False); griglia(t, ["##"], {"#": colore("cyan")}, int(16 + w), y, "e2", separa=False)
        return
    elif v == 1:                                       # croce dei fili
        segmento(t, (5, 8), (27, 14), 1.8, 1.8, a, "c1"); segmento(t, (18, 3), (13, 20), 1.8, 1.8, a, "c2")
        for i, (x, y) in enumerate(((6, 9), (13, 20), (26, 14))):
            _riga(t, (x, y), (x + 1, 30), f"f{i}", colore("cream"))
    elif v == 2:                                       # stele spezzata
        _poligono(t, [(7, 29), (7, 8), (14, 3), (17, 12), (14, 18), (18, 29)], a, "s1"); _poligono(t, [(20, 29), (17, 19), (20, 11), (26, 9), (26, 29)], a, "s2")
    elif v == 3:                                       # reliquiario
        _poligono(t, [(6, 13), (26, 13), (26, 28), (6, 28)], b, "r"); _poligono(t, [(4, 13), (16, 3), (28, 13)], b, "te"); _poligono(t, [(10, 16), (22, 16), (22, 25), (10, 25)], a, "v")
    else:                                              # lastre a coppia
        for x in (4, 17):
            _poligono(t, [(x, 10), (x + 5.5, 5), (x + 11, 10), (x + 11, 28), (x, 28)], a, f"l{x}")
        _riga(t, (9.5, 13), (9.5, 24), "l4", a.toni[0])
    _s(t, s, *((16, 12), (25, 26), (11, 20), (16, 20.5), (22.5, 18))[v], "yellow" if v == 3 else "white" if a is not T["bianco"] else "slate_d")


def dado(t, a, b, v, s, raro):
    cristallo(t, a, b, 3, None, False)
    for x, y in ((15, 9), (9, 17), (12, 23), (20, 16), (24, 15), (20, 21), (24, 20), (22, 18)):
        griglia(t, ["k"], {"k": colore("red_d")}, x, y, f"p{x}{y}", separa=False)


def spada(t, a, b, v, s, raro):
    if v == 1:                                         # spadone a due mani: lama larga col solco, manico lungo fasciato
        _poligono(t, [(10, 17), (25, 2), (29, 2), (29, 6), (14, 21)], a, "l"); _riga(t, (13, 18), (26, 5), "l", a.toni[0]); segmento(t, (7, 15), (16, 24), 1.5, 1.5, T["oro"], "g"); segmento(t, (11, 20), (5, 26), 1.6, 1.6, b, "i"); _p(t, 4, 27, 2.3, T["oro"], "p"); return
    segmento(t, (11, 21), (27, 5), 2.6, 1.8, a, "l"); segmento(t, (27, 5), (29, 3), 1.8, 0.4, a, "l", uniti=("l",)); _riga(t, (12, 20), (26, 6), "l", colore("white")); segmento(t, (6, 17), (14, 25), 1.4, 1.4, b, "g"); segmento(t, (9, 23), (5, 27), 1.5, 1.5, T["terra"], "i"); _p(t, 4, 28, 2, b, "p")


def scudo(t, a, b, v, s, raro):
    """Fuso: sopra e' ancora uno scudo, sotto cola."""
    _poligono(t, [(4, 4), (28, 4), (28, 16), (25, 21), (7, 21), (4, 16)], b, "bo")
    for x, y, r in ((8, 25, 2.2), (13, 22, 2.0), (18, 28, 2.6), (24, 24, 2.0)):
        segmento(t, (x, 18), (x, y), 2.4, r, T["ambra"], f"co{x}", uniti=("bo", "co8", "co13", "co18"))
    _poligono(t, [(7, 7), (25, 7), (25, 15), (22, 19), (10, 19), (7, 15)], a, "c"); _w(t, 9, 9, 3); _s(t, s, 16, 13, "yellow")


def cesto(t, a, b, v, s, raro):
    _poligono(t, [(4, 14), (28, 14), (24, 28), (8, 28)], a, "c"); segmento(t, (4, 14), (28, 14), 1.8, 1.8, b, "o")
    for i in range(16):
        q = np.pi * i / 15
        _p(t, 16 - 10 * np.cos(q), 13 - 9 * np.sin(q), 1.1, b, "m", uniti=("m",))
    for y in (19, 23):
        for x in range(9, 24, 4):
            griglia(t, ["kk"], {"k": a.toni[0]}, x + (y % 2) * 2 - 1, y, f"i{x}{y}", separa=False)


FORME = {f.__name__: f for f in (fiala, goccia, cristallo, polvere, fiore, sfera, stoffa, candela, lingotto, erba, radice, fungo, seme, piuma, osso, zanna, corno, occhio, cuore, pelo, filo, chiave, chiodo, carta, pergamena, libro, specchio, moneta, sigillo, ingranaggio, clessidra,
                                 calice, campana, maschera, corona, porta, tavoletta, dado, spada, scudo, cesto)}
