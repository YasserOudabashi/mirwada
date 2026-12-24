"""Gli edifici anonimi del mondo (US-8C12): ogni casa diversa dalle altre, con gli stessi pezzi delle case dei personaggi (case.py).
`edificio(tipo, larg, fondo, seme)` disegna un edificio per un lotto di `larg` x `fondo` caselle: il tipo decide materiali, piani
e mestiere (casa, palazzo, bottega, baracca, capanna, magazzino, villa, casale, fienile, torre), il seme tutto il resto (tetto,
muro, porta, finestre, balconi, roba davanti). Il corpo e' profondo due o tre caselle anche se il lotto e' piu' fondo: il tetto
resta dentro il suo lotto e la casa dietro si vede. La porta sta dove il gioco mette la soglia (colonna larg // 2)."""
import numpy as np

from .case import K, Casa
from .figure import _libera as L
from .pixel import Rampa, colore, segmento

INTONACI = [K["calce"], Rampa("tan", "cream", "white"), Rampa("skin_m", "skin_l", "cream"), Rampa("orange_d", "amber", "yellow"), Rampa("purple", "pink", "white"), Rampa("green_d", "green_m", "green"),
            Rampa("blue_d", "slate", "grey"), Rampa("brown", "orange_d", "skin_l"), Rampa("slate", "grey_l", "white"), Rampa("teal_d", "blue_d", "blue"), Rampa("brown", "tan", "skin_l")]
SCURI = [K["verde"], K["blu"], K["rosso"], K["legno"], K["viola"], K["azzurro"], K["grigio"], K["cotto"]]
TETTI = {"coppi": (K["coppi"], K["coppi_s"]), "ardesia": (K["ardesia"], K["ardesia_s"]), "cotto": (K["cotto"], K["coppi"]), "verde": (Rampa("teal_d", "green_d", "green_m"), Rampa("navy", "teal_d", "green_d")),
         "blu": (K["blu"], Rampa("ink", "navy", "blue_d")), "legno": (K["legno"], K["legno_s"]), "paglia": (K["ottone"], K["rame"]), "bruno": (Rampa("brown_d", "brown", "tan"), K["legno"])}
FIORI = [("red", "yellow"), ("pink", "white"), ("purple", "pink"), ("yellow", "white"), ("red", "pink", "white")]

# i mestieri delle botteghe: il disegno dell'insegna (2 px per punto) e la merce sul banco
MESTIERI = {
    "pane": (["...####...", ".########.", "##.##.##.#", "##########", ".########."], "orange_d", ("pagnotta", ("orange_d", "amber"))),
    "pesce": (["...###...#", ".#######.#", "#.########", ".#######.#", "...###...#"], "blue", ("pesce", ("cyan", "grey_l", "blue"))),
    "fiala": ([".###.", "..#..", "..#..", ".###.", "#####", "#####", ".###."], "purple", ("fiala", ("red", "green", "purple", "cyan", "amber"))),
    "spada": (["..#..", "..#..", "..#..", "..#..", "#####", "..#..", "..#.."], "slate_d", ("lama", ("grey_l",))),
    "stoffa": (["##..##..", "##..##..", ".#..#...", "..##....", "..##....", ".#..#...", "#....#.."], "red", ("rotolo", ("red", "blue", "green_m", "amber", "purple"))),
    "libro": (["####.####", "#..#.#..#", "#..#.#..#", "#..###..#", "#########"], "brown_d", ("libro", ("red_d", "blue_d", "green_d", "purple_d"))),
    "scarpa": (["###......", "###......", "####.....", "########.", "#########", "#......##"], "brown_d", ("scarpa", ("brown_d", "brown", "ink"))),
    "candela": (["...#...", "..##...", "..#....", ".###...", ".###...", ".###...", "#####.."], "amber", ("candela", ("cream", "white"))),
    "formaggio": (["......##", "....####", "..##.###", "###.####", "########", "##.###.#", "########"], "amber", ("ruota", ("amber", "yellow"))),
    "orologio": ([".#####.", "#..#..#", "#..#..#", "#..##.#", "#.....#", ".#####."], "slate_d", ("tondo", ("amber", "grey_l"))),
    "fiore": ([".##.##.", ".#####.", "..###..", ".#####.", ".##.##.", "...#...", "..##..."], "pink", ("fiore", ("pink", "red", "yellow", "white"))),
    "cappello": (["..####..", "..####..", "..####..", "..####..", "########"], "navy", ("cappello", ("navy", "red_d", "green_d"))),
    "chiave": ([".###......", "#...#.....", "#...######", "#...#..#.#", ".###......"], "slate_d", ("chiave", ("grey_l", "amber"))),
    "carne": (["....###.", "..#####.", ".######.", "######..", "#.###...", "##......"], "red_d", ("prosciutto", ("red_d", "pink"))),
}


class _G(Casa):
    """Una Casa col suo dado: `si(p)` succede con probabilita' p, `uno(lista)` ne sceglie uno."""

    def __init__(self, larg, prof, muro, seme, sopra=44):
        super().__init__(larg, prof, muro, sopra=sopra, seme=seme)
        self.r = np.random.RandomState(seme * 7 + larg * 131 + prof * 17)
        self.larg = larg
        self.porta_x = self.x0 + (larg // 2) * 64 + 32

    def si(self, p):
        return self.r.rand() < p

    def uno(self, v):
        return v[self.r.randint(len(v))]


def _tetto(d, chiave, tx, forma):
    r, rs = TETTI[chiave]
    k = {} if tx != d.scandole else {"passo": d.uno((9, 14, 18)), "fila": d.uno((11, 13))}
    if forma == "capanna":
        cima = int(min(d.x1 - d.x0, 200) * 0.36)
        d.tetto_capanna(tx, r, rs, cima, **k)
        return cima
    if forma == "gemelli":                             # due timpani affiancati
        cima, m = int((d.x1 - d.x0) * 0.2), d.cx
        d.tetto_piano(tx, r, rs, **k)
        for a, b in ((d.x0, m), (m, d.x1)):
            d.tetto_capanna(tx, r, rs, cima, cx=(a + b) // 2, x0=a + 4, x1=b - 4, sporge=5, nome=f"gem{a}", **k)
        return cima
    d.tetto_piano(tx, r, rs, stretto=d.uno((0, 0, 6, 14)), **k)
    return 0


def _tx(d, chiave):
    return d.paglia if chiave == "paglia" else d.scandole if chiave == "legno" or d.si(0.2) else d.tegole_m


def _muro(d, forma, cima, stile, pal=None):
    """La facciata: `stile` pietra, mattone, cotto, intonaco, assi, graticcio, misto."""
    mezzo = (d.gronda_y + d.terra_y) // 2
    fac = d.qua(d.x0, d.gronda_y + 5, d.x1 - d.x0, d.terra_y - d.gronda_y - 5)
    tim = []
    if forma == "capanna":
        tim = [(d.x0, d.cx, d.x1)]
    elif forma == "gemelli":
        tim = [(d.x0 + 4, (d.x0 + d.cx) // 2, d.cx - 4), (d.cx + 4, (d.cx + d.x1) // 2, d.x1 - 4)]
    for a, c, b in tim:
        fac |= d.poli((a, d.gronda_y + 8), (c, d.gronda_y - cima + 1), (b, d.gronda_y + 8))
    pal = pal or d.uno(INTONACI)
    if stile == "pietra":
        d.muro(fac, d.uno((K["pietra"], K["pietra_c"], K["pietra_c"])), "muro", bw=d.uno((16, 20, 24)), bh=d.uno((9, 11, 13)), varia=0.34)
    elif stile in ("mattone", "cotto"):
        d.muro(fac, K[stile], "muro", bw=12, bh=6, varia=0.3)
    elif stile == "assi":
        d.assi(fac, d.uno((K["legno"], K["legno_c"], K["grigio"], K["cotto"], K["blu"])), "muro", largo=d.uno((8, 10, 13)), vert=d.si(0.5))
    else:
        d.intonaco(fac, pal, "muro")
    if stile == "misto":                               # sotto pietra, sopra intonaco
        d.muro(d.qua(d.x0, mezzo, d.x1 - d.x0, d.terra_y - mezzo), d.uno((K["pietra"], K["cotto"], K["pietra_c"])), "sotto", bw=17, bh=10, varia=0.3, uniti=("muro",))
        d.rett(d.x0 - 2, mezzo - 3, d.x1 - d.x0 + 4, 6, K["legno"].toni[1], "marca", separa=True)
    if stile == "graticcio":
        t = d.uno((K["legno"], K["verde"], K["cotto"], K["nero"], K["blu"]))
        for x in np.linspace(d.x0, d.x1 - 6, max(3, d.larg + 1)):
            d.rett(int(x), d.gronda_y + 5, 6, d.terra_y - d.gronda_y - 5, t.toni[1], f"tr{int(x)}", separa=True)
        for y in (d.gronda_y + 6, mezzo, d.terra_y - 8):
            d.rett(d.x0, y, d.x1 - d.x0, 6, t.toni[1], f"tro{y}", separa=True)
        for e, x in ((1, d.x0 + 6), (-1, d.x1 - 6)):
            segmento(d.t, (x, mezzo - 1), (x + e * 30, d.gronda_y + 12), 2.6, 2.6, t, f"croce{e}")
        for a, c, b in tim:
            segmento(d.t, (c, d.gronda_y + 6), (c, d.gronda_y - cima + 8), 2.8, 2.8, t, f"ometto{c}")
    if stile in ("intonaco", "pietra") and d.si(0.4):    # cantonali
        for x in (d.x0, d.x1 - 9):
            for i, y in enumerate(range(d.gronda_y + 8, d.terra_y - 6, 12)):
                d.rett(x + (3 if i % 2 and x > d.cx else 0), y, 9 - 3 * (i % 2), 10, K["pietra_c"].toni[2 - i % 2], f"cant{x}{i}", separa=True)
    for a, c, b in tim:
        s = cima / (c - a)
        for q, sg in ((a - 8, -1), (b + 8, 1)):
            segmento(d.t, (c, d.gronda_y - cima), (q, d.gronda_y + 8 * s), 2.6, 2.6, K["legno_c"], f"gro{c}", uniti=(f"gro{c}",))
    if forma not in ("capanna",):
        d.ombra(d.qua(d.x0, d.gronda_y + 5, d.x1 - d.x0, 7))
    return tim


def _finestre(d, piani, y0, passo, scuri, telaio, luci=0.3, larg=18, alto=22, salta=()):
    """Righe di finestre allineate; `salta` = intervalli (x0, x1, y0) dove non ci stanno (la porta, la vetrina)."""
    n = max(1, int((d.x1 - d.x0 - 16) // (larg * 2.5)))
    for p in range(piani):
        y = y0 + p * passo
        arco, ante, croce = d.si(0.25), scuri if d.si(0.6) else None, d.si(0.85)
        for i in range(n):
            x = int(d.x0 + (d.x1 - d.x0) * (i + 0.5) / n - larg / 2)
            if any(a < x + larg + 9 and x - 9 < b and y + alto + 6 > c for a, b, c in salta):
                continue
            d.fin(x, y, larg, alto, luce=1 if d.si(luci) else None, telaio=telaio, ante=ante, arco=arco, croce=croce, fiori=d.uno(FIORI) if d.si(0.24) else None)


def _balcone(d, x, y, w):
    r = d.uno((K["legno_c"], K["pietra_c"], K["nero"]))
    d.rett(x, y, w, 5, r.toni[1], f"balc{x}", separa=True)
    for i in range(0, w - 2, 6):
        d.rett(x + i, y - 13, 2, 13, r.toni[2 if r is not K["nero"] else 1], f"rin{x}", separa=False)
    d.rett(x - 1, y - 15, w + 2, 3, r.toni[2], f"cor{x}", separa=True)
    if d.si(0.6):
        for i in range(3):
            L.punto(d.t, x + w * (i + 1) / 4, y - 16, 4, K["foglia"], f"bv{x}", uniti=(f"bv{x}",))
            L.punto(d.t, x + w * (i + 1) / 4 + 1, y - 18, 1.5, None, f"bv{x}", d.uno(("red", "pink", "yellow", "white")), separa=False)


def _abbaino(d, x, y, chiave, luce):
    r, rs = TETTI[chiave]
    d.intonaco(d.poli((x - 15, y + 16), (x - 15, y - 8), (x, y - 22), (x + 15, y - 8), (x + 15, y + 16)), K["calce"], f"abb{x}")
    for e in (-1, 1):
        segmento(d.t, (x, y - 24), (x + e * 20, y - 5), 3, 3, r, f"abt{x}", uniti=(f"abt{x}",))
    d.fin(x - 7, y - 8, 14, 17, luce=luce, nome=f"abf{x}")


def _roba(d, lib, n):
    """Oggetti davanti alla casa, mai davanti alla porta: `lib` = intervalli liberi (x0, x1)."""
    b = d.terra_y
    for i in range(n):
        lib = [q for q in lib if q[1] - q[0] >= 26]
        if not lib:
            return
        a, z = lib.pop(d.r.randint(len(lib)))
        x = d.r.randint(a + 12, z - 12) if z - a > 26 else (a + z) // 2
        k = d.r.randint(9)
        if k == 0:
            d.barile(x, b, 0.9, nome=f"rob{i}")
            if d.si(0.5):
                d.barile(x + 16, b, 0.8, nome=f"rob{i}b")
        elif k == 1:
            d.cassa(x - 10, b, 20, 17, nome=f"rob{i}")
            if d.si(0.5):
                d.cassa(x - 5, b - 17, 15, 12, nome=f"rob{i}b")
        elif k == 2:
            d.vaso(x, b, d.uno((K["cotto"], K["azzurro"], K["ottone"])), 1.2, nome=f"rob{i}")
        elif k == 3:                                   # panca
            d.rett(x - 15, b - 13, 30, 4, K["legno_c"].toni[1], f"rob{i}", separa=True)
            for e in (-12, 9):
                d.rett(x + e, b - 9, 4, 9, K["legno_c"].toni[0], f"rob{i}{e}", separa=True)
        elif k == 4:                                   # catasta di legna
            for r_ in range(3):
                for c in range(4 - r_):
                    L.punto(d.t, x - 12 + c * 8 + r_ * 4, b - 4 - r_ * 7, 4.2, K["legno_c"], f"rob{i}{r_}{c}")
        elif k == 5:                                   # aiuola
            for c in range(5):
                L.punto(d.t, x - 12 + c * 6, b - 4, 4.4, K["foglia"], f"rob{i}", uniti=(f"rob{i}",))
                L.punto(d.t, x - 12 + c * 6, b - 7, 1.8, None, f"rob{i}", d.uno(("red", "yellow", "white", "pink")), separa=False)
        elif k == 6:                                   # sacchi
            for c, (dx, dy) in enumerate(((-7, 0), (7, 0), (0, -9))):
                L.punto(d.t, x + dx, b - 7 + dy, 7.4, K["tela"], f"rob{i}{c}")
        elif k == 7:                                   # un gatto
            segmento(d.t, (x, b - 4), (x + 8, b - 5), 4, 3.4, d.uno((K["nero"], K["cotto"], K["bianco"])), f"rob{i}")
            L.punto(d.t, x - 3, b - 10, 3.4, d.uno((K["nero"], K["cotto"], K["bianco"])), f"rob{i}")
        else:                                          # scopa e secchio
            segmento(d.t, (x, b), (x + 5, b - 34), 1.0, 1.0, K["legno_c"], f"rob{i}")
            L.pezza(d.t, [(x - 4, b), (x + 4, b), (x + 2, b - 9), (x - 1, b - 9)], K["ottone"], f"rob{i}s")


def _rampicante(d, x, su):
    """L'edera che sale da un angolo."""
    b = d.terra_y
    for i in range(int(su / 5)):
        t = i / (su / 5)
        q = (x + np.sin(i * 1.3) * 7 * (1 - t * 0.3), b - 3 - i * 5)
        L.punto(d.t, q[0], q[1], 5.4 - 2.6 * t, K["foglia"], f"ed{x}", uniti=(f"ed{x}",))
        if i % 4 == 1 and d.si(0.5):
            L.punto(d.t, q[0] + 2, q[1], 1.6, None, f"ed{x}", d.uno(("white", "pink", "purple")), separa=False)


def _liberi(d, *presi):
    """Gli intervalli davanti alla casa lasciati liberi dalla porta e dagli altri ingombri."""
    out, a = [], d.x0 - 8
    for p, q in sorted(presi):
        if p - a > 24:
            out.append((a, p))
        a = max(a, q)
    if d.x1 + 8 - a > 24:
        out.append((a, d.x1 + 8))
    return out


def _passo(d, larga=30, alta=54, **k):
    """La porta alla soglia del gioco, con quello che le sta attorno. Rende l'intervallo che occupa."""
    x = d.porta_x if d.larg > 1 else d.cx
    x = min(x, d.x1 - larga // 2 - 8)
    r = d.uno((K["legno"], K["verde"], K["blu"], K["rosso"], K["legno_c"], K["viola"], K["azzurro"], K["ottone"]))
    d.uscio(x, larga, alta, r=r, arco=d.si(0.5), cornice=d.uno((K["pietra_c"], K["legno_c"], K["pietra"])), **k)
    q = d.r.rand()
    if q < 0.2:                                        # tettoia
        r_, rs = TETTI[d.uno(("coppi", "ardesia", "legno"))]
        d.tegole_m(d.poli((x - larga // 2 - 6, d.terra_y - alta - 18), (x + larga // 2 + 6, d.terra_y - alta - 18), (x + larga // 2 + 12, d.terra_y - alta - 7), (x - larga // 2 - 12, d.terra_y - alta - 7)), r_, "tettoia")
    elif q < 0.55:
        d.lanterna(x + d.uno((-1, 1)) * (larga // 2 + 12), d.terra_y - alta + 6, 0.8, nome="lume")
    return (x - larga // 2 - 12, x + larga // 2 + 12)


def casa(larg, fondo, seme):
    d = _G(larg, 2, 92 if fondo <= 2 else 116 if fondo == 3 else 158, seme)
    ch = d.uno(("coppi", "coppi", "ardesia", "cotto", "verde", "bruno", "blu"))
    forma = "gemelli" if larg >= 4 and d.si(0.3) else "capanna" if larg <= 3 and d.si(0.5) else "piano"
    cima = _tetto(d, ch, _tx(d, ch), forma)
    if d.si(0.75):
        d.camino(d.x0 + d.r.randint(12, max(13, (d.x1 - d.x0) - 34)) if forma != "capanna" else d.uno((d.x0 + 12, d.x1 - 30)), d.tetto_y + d.r.randint(34, 58), 17, d.r.randint(24, 36), r=d.uno((K["mattone"], K["pietra"], K["pietra_c"])), sbuffi=d.uno((0, 2, 3)))
    if forma == "piano" and d.si(0.45):
        _abbaino(d, d.x0 + d.r.randint(28, d.x1 - d.x0 - 28), d.gronda_y - 22, ch, d.si(0.5))
    tim = _muro(d, forma, cima, d.uno(("intonaco", "graticcio", "graticcio", "misto", "pietra", "mattone", "intonaco")))
    sc, te = d.uno(SCURI), d.uno((K["legno"], K["bianco"], K["legno_c"]))
    p = _passo(d)
    alto = d.terra_y - d.gronda_y
    piani = 1 if alto < 100 else 2 if alto < 140 else 3
    _finestre(d, piani, d.gronda_y + 20, 44, sc, te, salta=((p[0], p[1], d.terra_y - 80),))
    for a, c, b in tim:
        d.fin(int(c - 7), int(d.gronda_y - cima * 0.42), 14, 16, luce=d.si(0.4), arco=d.si(0.5), telaio=te)
    if piani > 1 and d.si(0.35):
        _balcone(d, int(d.x0 + d.r.randint(8, max(9, d.x1 - d.x0 - 52))), d.gronda_y + 62, 42)
    if d.si(0.25):
        _rampicante(d, d.uno((d.x0 + 4, d.x1 - 4)), alto * d.r.uniform(0.5, 0.95))
    _roba(d, _liberi(d, p), d.r.randint(0, 3))
    return d.fine()


def palazzo(larg, fondo, seme):
    d = _G(larg, 2, 112 if fondo <= 2 else 150 if fondo == 3 else 196, seme)
    ch = d.uno(("ardesia", "ardesia", "blu", "verde", "coppi"))
    b = d.terra_y
    forma = d.uno(("mansarda", "terrazza", "piano", "mansarda", "cupola") if larg >= 3 else ("mansarda", "piano", "terrazza"))
    pie = d.uno((K["pietra_c"], K["calce"], K["pietra"], Rampa("brown", "tan", "cream"), Rampa("skin_m", "skin_l", "cream"), Rampa("slate", "grey_l", "white")))
    r, rs = TETTI[ch]
    ty, gy = d.tetto_y, d.gronda_y + 4
    if forma == "piano":
        d.tetto_piano(d.tegole_m, r, rs)
    elif forma == "mansarda":
        k = (gy - ty) // 2
        d.posa(d.poli((d.x0 + 14, ty), (d.x1 - 14, ty), (d.x1 - 10, ty + k), (d.x0 + 10, ty + k)), d._tre(rs, d.X % 16 == 0, d.Y == ty + 1), "terrazzo")
        d.tegole_m(d.poli((d.x0 + 8, ty + k), (d.x1 - 8, ty + k), (d.x1 + 5, gy), (d.x0 - 5, gy)), r, "mansarda", passo=9, fila=7)
        d.rett(d.x0 + 6, ty + k - 3, d.x1 - d.x0 - 12, 4, K["ferro"].toni[1], "cresta", separa=True)
        for i in range(max(1, larg - 1)):
            _abbaino(d, int(d.x0 + (d.x1 - d.x0) * (i + 0.5) / max(1, larg - 1)), gy - 18, ch, d.si(0.3))
    else:                                              # terrazza con parapetto e piante, o con la cupola
        d.muro(d.qua(d.x0 + 4, ty, d.x1 - d.x0 - 8, gy - ty), d.uno((K["pietra_c"], K["cotto"])), "lastrico", bw=18, bh=14, varia=0.2)
        d.rett(d.x0 - 2, ty - 4, d.x1 - d.x0 + 4, 8, pie.toni[1], "par_n", separa=True)
        for x in (d.x0 - 2, d.x1 - 6):
            d.rett(x, ty, 8, gy - ty, pie.toni[1], f"par{x}", separa=True)
        for i in range(d.r.randint(2, 5)):
            d.vaso(d.x0 + 18 + d.r.randint(0, d.x1 - d.x0 - 36), ty + 26 + d.r.randint(0, max(1, gy - ty - 40)), K["cotto"], 1.1, nome=f"tp{i}")
        if forma == "cupola":
            cx, cy, q = d.cx, gy - 12, min(46, (d.x1 - d.x0) // 3)
            u = (d.X - cx) / q
            m = (d.ell(cx, cy, q, q * 1.15) & (d.Y < cy)) | d.qua(cx - q, cy, 2 * q, 8)
            d.posa(m, d._tre(r, (np.floor((u + 1) * 4) % 2 == 0) & (u > 0.2) | (u > 0.72), u < -0.35), "cupola")
            d.rett(cx - q - 4, cy + 4, 2 * q + 8, 6, pie.toni[2], "tamburo", separa=True)
            segmento(d.t, (cx, cy - q * 1.12), (cx, cy - q * 1.12 - 14), 2.6, 0.8, K["ottone"], "guglia")
    d.muro(d.qua(d.x0, gy, d.x1 - d.x0, b - gy), pie, "muro", bw=22, bh=12, varia=0.16) if d.si(0.6) else d.intonaco(d.qua(d.x0, gy, d.x1 - d.x0, b - gy), pie, "muro")
    d.ombra(d.qua(d.x0, gy, d.x1 - d.x0, 8))
    d.rett(d.x0 - 5, gy - 3, d.x1 - d.x0 + 10, 7, K["pietra_c"].toni[1], "cornicione", separa=True)
    d.rett(d.x0 - 5, gy - 3, d.x1 - d.x0 + 10, 2, K["pietra_c"].toni[2], "cornicione", separa=False)
    for x in range(d.x0 - 2, d.x1, 9):                 # i dentelli
        d.rett(x, gy + 4, 4, 4, K["pietra_c"].toni[0], "dentelli", separa=False)
    bugne = b - 62                                     # il piano terra a bugnato
    d.muro(d.qua(d.x0, bugne, d.x1 - d.x0, 62), d.uno((K["pietra"], K["pietra_c"])), "bugnato", bw=26, bh=15, varia=0.3)
    d.rett(d.x0 - 3, bugne - 3, d.x1 - d.x0 + 6, 6, K["pietra_c"].toni[2], "marca", separa=True)
    if d.si(0.55):                                     # lesene
        for x in np.linspace(d.x0 + 2, d.x1 - 12, larg + 1):
            d.rett(int(x), gy + 8, 9, bugne - gy - 11, K["pietra_c"].toni[1], f"les{int(x)}", separa=True)
            d.rett(int(x), gy + 8, 3, bugne - gy - 11, K["pietra_c"].toni[2], f"les{int(x)}", separa=False)
            d.rett(int(x) - 2, gy + 8, 13, 4, K["pietra_c"].toni[2], f"cap{int(x)}", separa=True)
    te, sc = d.uno((K["bianco"], K["legno_c"], K["ferro"])), d.uno(SCURI) if d.si(0.4) else None
    n = max(2, larg)
    piani = max(1, (bugne - gy - 12) // 42)
    for p in range(piani):
        y = gy + 14 + p * 42
        for i in range(n):
            x = int(d.x0 + (d.x1 - d.x0) * (i + 0.5) / n - 9)
            d.fin(x, y, 18, 26, luce=1 if d.si(0.34) else None, telaio=te, ante=sc, arco=p == 0 and seme % 3 == 0)
            if seme % 4 == 1 and p == piani - 1:           # timpanetti sopra le finestre
                L.pezza(d.t, [(x - 5, y - 3), (x + 9, y - 11), (x + 23, y - 3)], K["pietra_c"], f"tp{x}{y}")
    if piani and d.si(0.6):
        _balcone(d, d.porta_x - 28, bugne - 3, 56)
    p = _passo(d, 34, 54)
    for i in range(n):                                 # finestre basse con l'inferriata
        x = int(d.x0 + (d.x1 - d.x0) * (i + 0.5) / n - 9)
        if x + 24 < p[0] or x - 6 > p[1]:
            d.fin(x, b - 44, 18, 20, luce=1 if d.si(0.2) else None, telaio=K["ferro"], arco=d.si(0.3))
    if d.si(0.35):                                     # uno stendardo
        x = d.uno((d.x0 + 14, d.x1 - 24))
        L.pezza(d.t, [(x, gy + 12), (x + 16, gy + 12), (x + 16, gy + 56), (x + 8, gy + 48), (x, gy + 56)], d.uno((K["rosso"], K["blu"], K["viola"], K["verde"])), "stendardo")
        L.punto(d.t, x + 8, gy + 28, 4, K["ottone"], "stemma")
    if d.si(0.4):
        for x in (p[0] - 6, p[1] + 6):
            if d.x0 < x < d.x1:
                d.vaso(x, b, K["pietra_c"], 1.3, nome=f"va{x}")
    return d.fine()


def bottega(larg, fondo, seme):
    d = _G(larg, 2, 104 if fondo <= 3 else 146, seme)
    b = d.terra_y
    nomi = list(MESTIERI)
    ins, tinta, (merce, colori) = MESTIERI[nomi[seme % len(nomi)]]
    ch = d.uno(("coppi", "ardesia", "cotto", "verde", "blu", "legno"))
    forma = "capanna" if larg <= 3 and d.si(0.45) else "gemelli" if larg >= 5 and d.si(0.5) else "piano"
    cima = _tetto(d, ch, _tx(d, ch), forma)
    if d.si(0.5):
        d.camino(d.uno((d.x0 + 12, d.x1 - 30)), d.tetto_y + 48, 16, 28, sbuffi=d.uno((0, 2)))
    tim = _muro(d, forma, cima, d.uno(("intonaco", "graticcio", "misto", "assi", "mattone", "pietra")))
    te = d.uno((K["legno"], K["bianco"], K["legno_c"]))
    px = min(d.porta_x, d.x1 - 26)
    p = _passo(d, 28, 52)
    sin = p[0] - d.x0 >= d.x1 - p[1]                   # il banco dalla parte piu' larga
    vx, vw = (d.x0 + 6, p[0] - d.x0 - 8) if sin else (p[1] + 2, d.x1 - p[1] - 8)
    if vw < 40:                                        # casa stretta: il banco sta accanto alla porta, piccolo
        vx, vw = d.x0 + 4, max(p[0] - d.x0 - 2, 30)
    d.rett(vx, b - 56, vw, 56, colore("brown_dd"), "vano", separa=True)
    if d.si(0.5):
        d.rett(vx + 4, b - 40, vw - 8, 2, colore("brown"), "mensola", separa=False)
    d.assi(d.qua(vx - 2, b - 22, vw + 4, 22), d.uno((K["legno"], K["legno_c"], K["verde"], K["blu"], K["cotto"])), "banco", largo=9)
    d.rett(vx - 4, b - 25, vw + 8, 5, K["legno_c"].toni[2], "banco_p", separa=True)
    for i in range(max(2, vw // 13)):                  # la merce, sul banco e sulla mensola
        for y, s in ((b - 25, 1.0), (b - 40, 0.8)):
            x = vx + 8 + i * 13
            if x > vx + vw - 6 or (y < b - 30 and d.si(0.35)):
                continue
            c = d.uno(colori)
            g = f"me{i}{y}"
            r = Rampa(*{"cream": ("tan", "cream", "white"), "white": ("grey_l", "white", "white")}.get(c, (c, c, c)))
            if merce in ("pagnotta", "scarpa", "cappello", "prosciutto"):
                segmento(d.t, (x - 3 * s, y - 4 * s), (x + 3 * s, y - 4 * s), 4 * s, 3.2 * s, r, g)
                L.riga(d.t, (x - 3, y - 5 * s), (x + 1, y - 6 * s), 0.7, "cream" if merce == "pagnotta" else "grey_l", g)
                if merce == "cappello":
                    d.rett(int(x - 6 * s), int(y - 2), int(12 * s), 2, colore(c), g, separa=False)
            elif merce == "pesce":
                segmento(d.t, (x - 4 * s, y - 3), (x + 3 * s, y - 3), 3 * s, 1.2, r, g)
                L.riga(d.t, (x + 5 * s, y - 5), (x + 5 * s, y - 1), 0.9, c, g)
            elif merce == "fiala":
                L.punto(d.t, x, y - 4 * s, 4 * s, r, g)
                segmento(d.t, (x, y - 8 * s), (x, y - 11 * s), 1.3, 1.5, K["bianco"], g + "c")
            elif merce in ("lama", "candela"):
                segmento(d.t, (x, y - 1), (x, y - 14 * s), 1.6, 1.2, r, g)
                L.punto(d.t, x, y - 15 * s if merce == "candela" else y - 3, 1.7, K["ottone"], g + "p")
            elif merce in ("rotolo", "libro"):
                d.rett(int(x - 5 * s), int(y - 9 * s), int(9 * s), int(9 * s), colore(c), g, separa=True)
                d.rett(int(x - 5 * s), int(y - 9 * s), int(9 * s), 2, colore("cream"), g, separa=False)
            else:
                L.punto(d.t, x, y - 5 * s, 4.6 * s, r, g)
                L.punto(d.t, x - 1, y - 6 * s, 1.6, None, g, "white", separa=False)
    t1, t2 = d.uno(((K["rosso"], K["calce"]), (K["verde"], K["calce"]), (K["blu"], K["calce"]), (K["ottone"], K["cotto"]), (K["viola"], K["ottone"]), (K["azzurro"], K["bianco"])))
    n = max(3, vw // 12)
    onde = d.si(0.6)
    for i in range(n):                                 # la tenda
        a, z = vx - 5 + (vw + 10) * i / n, vx - 5 + (vw + 10) * (i + 1) / n
        fine = [(z, b - 48), ((a + z) / 2, b - 43 if onde else b - 48), (a, b - 48)]
        L.pezza(d.t, [(a + 2, b - 66), (z - (0 if i < n - 1 else 2), b - 66), *fine], t1 if i % 2 else t2, f"te{i}")
    w = max(len(q) for q in ins) * 2 + 8                # l'insegna appesa, sopra la porta o sopra la tenda
    ix = int(np.clip(px + (24 if px < d.cx else -24) - w // 2, d.x0 + 4, d.x1 - w - 4)) if d.si(0.4) else int(np.clip(vx + vw // 2 - w // 2, d.x0 + 2, d.x1 - w - 2))
    iy = b - 74 - len(ins) * 2 - 8
    d.rett(ix - 4, iy - 5, w + 8, 3, colore("ink"), "braccio", separa=False)
    d.rett(ix, iy, w, len(ins) * 2 + 8, d.uno((K["calce"], K["legno_c"], K["carta"])).toni[2], "insegna", separa=True)
    d.foto(ins, ix + 4, iy + 4, {"#": tinta}, "insegna", k=2, separa=False)
    if d.terra_y - d.gronda_y > 120:
        _finestre(d, 1, d.gronda_y + 16, 40, d.uno(SCURI), te, luci=0.5, alto=20, salta=((ix - 6, ix + w + 6, 0),))
    else:
        for i in range(larg):
            x = d.x0 + 10 + i * 64
            if (x + 24 < ix - 6 or x > ix + w + 6) and x + 24 < d.x1:
                d.fin(x, d.gronda_y + 13, 16, 15, luce=1 if d.si(0.5) else None, telaio=te)
    for a, c, z in tim:
        d.fin(int(c - 7), int(d.gronda_y - cima * 0.4), 14, 15, luce=d.si(0.5), arco=True, telaio=te)
    _roba(d, _liberi(d, p, (vx, vx + vw)), 1)
    if d.si(0.5):
        d.cassa(vx + 3, b + 6, 20, 13, nome="espo1")
        for i in range(3):
            L.punto(d.t, vx + 7 + i * 6, b - 8, 3.2, Rampa(*(d.uno(("rust", "green_m", "amber", "red", "blue")),) * 3), f"es{i}")
    return d.fine()


def baracca(larg, fondo, seme):
    """Assi di recupero, toppe, un tubo storto: ogni baracca sta su a modo suo."""
    d = _G(larg, 2, 78 if fondo <= 2 else 96, seme)
    b = d.terra_y
    ch = d.uno(("legno", "legno", "paglia", "bruno", "ardesia"))
    pend = d.uno((-7, 7, -4, 4))                       # il tetto a una falda, storto
    r, rs = TETTI[ch]
    tx = d.paglia if ch == "paglia" else d.scandole
    ty, gy = d.tetto_y + 14, d.gronda_y + 6
    m = d.poli((d.x0 - 2, ty - pend), (d.x1 + 2, ty + pend), (d.x1 + 9, gy + pend), (d.x0 - 9, gy - pend))
    fac = d.poli((d.x0, gy - pend - 2), (d.x1, gy + pend - 2), (d.x1, b), (d.x0, b))
    d.assi(fac, d.uno((K["legno"], K["grigio"], K["legno_c"])), "muro", largo=d.uno((9, 12)), vert=True)
    for i in range(d.r.randint(2, 5)):                 # le toppe
        x, y = d.x0 + 6 + d.r.randint(0, d.x1 - d.x0 - 34), gy + 12 + d.r.randint(0, max(1, b - gy - 40))
        d.assi(d.qua(x, y, d.r.randint(16, 30), d.r.randint(10, 18)), d.uno((K["cotto"], K["ferro"], K["legno_c"], K["azzurro"], K["grigio"])), f"to{i}", largo=5, vert=d.si(0.5))
        for e in (0, 12):
            L.punto(d.t, x + 2 + e, y + 2, 1.0, None, f"to{i}", "ink", separa=False)
    tx(m, r, "tetto")
    d.ombra(d.poli((d.x0, gy - pend + 2), (d.x1, gy + pend + 2), (d.x1, gy + pend + 9), (d.x0, gy - pend + 9)))
    for i in range(d.r.randint(1, 4)):                 # teli e sassi sul tetto
        x, y = d.x0 + 14 + d.r.randint(0, d.x1 - d.x0 - 40), ty + 14 + d.r.randint(0, max(1, gy - ty - 50))
        if d.si(0.5):
            L.pezza(d.t, [(x, y), (x + 26, y + 3), (x + 24, y + 22), (x + 2, y + 19)], d.uno((K["azzurro"], K["rosso"], K["tela"], K["verde"])), f"telo{i}")
        for q in ((x, y), (x + 24, y + 20)):
            L.punto(d.t, *q, 4, K["pietra_c"], f"sa{i}{q[0]}")
    tx_ = d.uno((d.x0 + 16, d.x1 - 20))                # il tubo della stufa
    segmento(d.t, (tx_, ty + 40), (tx_ + pend * 0.6, ty + 8), 3.6, 3.6, K["ferro"], "tubo", tappi=False)
    segmento(d.t, (tx_ + pend * 0.6 - 5, ty + 6), (tx_ + pend * 0.6 + 5, ty + 6), 2.4, 2.4, K["ferro"], "cap")
    for i in range(2):
        L.punto(d.t, tx_ + pend * 0.6 + 3 + i * 6, ty - 4 - i * 8, 4 + i * 1.6, K["grigio"], f"fu{i}")
    p = _passo(d, 26, 46, gradino=False)
    for i in range(larg):
        x = d.x0 + 14 + i * 58
        if (x + 22 < p[0] or x > p[1]) and x + 18 < d.x1:
            d.fin(x, gy + 18, 15, 14, luce=1 if d.si(0.45) else None)
            if d.si(0.4):
                segmento(d.t, (x - 4, gy + 18), (x + 19, gy + 32), 2, 2, K["legno_c"], f"asse{x}")
    if d.si(0.6):                                      # i panni
        y = gy + 14 + d.r.randint(0, 10)
        L.riga(d.t, (d.x0 - 6, y), (d.x1 + 6, y + 3), 0.5, "cream", "corda")
        for i in range(larg * 2):
            x = d.x0 + 4 + i * 30 + d.r.randint(0, 8)
            if x + 12 < d.x1:
                L.pezza(d.t, [(x, y + 1), (x + 11, y + 1), (x + 10, y + 15 + d.r.randint(0, 6)), (x + 1, y + 14)], d.uno((K["calce"], K["rosso"], K["azzurro"], K["ottone"], K["viola"])), f"pa{i}")
    _roba(d, _liberi(d, p), d.r.randint(1, 3))
    return d.fine()


def capanna(larg, fondo, seme):
    d = _G(larg, 2, 72 if fondo <= 2 else 88, seme)
    ch = d.uno(("paglia", "paglia", "legno", "verde", "bruno"))
    forma = "capanna" if d.si(0.5) and larg <= 4 else "piano"
    cima = _tetto(d, ch, d.paglia if ch == "paglia" else d.scandole, forma)
    if d.si(0.6):
        d.camino(d.uno((d.x0 + 14, d.x1 - 32)), d.tetto_y + 50, 17, 26, r=K["pietra_c"], sbuffi=2)
    stile = d.uno(("tronchi", "intonaco", "pietra", "graticcio"))
    tim = _muro(d, forma, cima, "assi" if stile == "tronchi" else stile, K["calce"])
    if stile == "tronchi":                             # le teste dei tronchi agli angoli
        for x in (d.x0 + 1, d.x1 - 1):
            for y in range(d.gronda_y + 16, d.terra_y, 9):
                L.punto(d.t, x, y, 4.2, K["legno_c"], f"tr{x}{y}")
    p = _passo(d, 28, 48)
    for i in range(larg):
        x = d.x0 + 14 + i * 60
        if (x + 26 < p[0] or x - 6 > p[1]) and x + 20 < d.x1:
            d.fin(x, d.gronda_y + 24, 17, 17, luce=1 if d.si(0.5) else None, ante=d.uno(SCURI) if d.si(0.5) else None, fiori=d.uno(FIORI) if d.si(0.5) else None)
    for a, c, b in tim:
        if d.si(0.6):
            d.fin(int(c - 6), int(d.gronda_y - cima * 0.36), 12, 12, arco=True, luce=d.si(0.5))
        else:                                          # un trofeo di corna
            for e in (-1, 1):
                segmento(d.t, (c, d.gronda_y - cima * 0.3), (c + e * 9, d.gronda_y - cima * 0.3 - 10), 1.6, 0.8, K["carta"], f"corna{e}")
    if d.si(0.4):
        for i in range(larg * 3):                      # erbe appese
            x = d.x0 + 10 + i * 20
            if x < d.x1 - 6:
                segmento(d.t, (x, d.gronda_y + 9), (x, d.gronda_y + 20), 1.0, 2.6, d.uno((K["foglia"], K["ottone"], K["fumo_v"])), f"er{i}")
    if d.si(0.35):
        _rampicante(d, d.uno((d.x0 + 4, d.x1 - 4)), 60)
    _roba(d, _liberi(d, p), d.r.randint(1, 3))
    return d.fine()


def magazzino(larg, fondo, seme):
    d = _G(larg, 2 if fondo <= 4 else 3, 104 if fondo <= 3 else 140, seme)
    b = d.terra_y
    ch = d.uno(("ardesia", "legno", "coppi", "bruno", "blu"))
    forma = "capanna" if larg <= 4 and d.si(0.55) else "gemelli" if larg >= 4 and d.si(0.6) else "piano"
    cima = _tetto(d, ch, d.scandole if ch in ("legno", "bruno") else d.tegole_m, forma)
    tim = _muro(d, forma, cima, d.uno(("assi", "mattone", "pietra", "cotto", "misto")))
    px = min(d.porta_x, d.x1 - 34)                     # il portone a due battenti con le croci
    w, h = 50, 62
    r = d.uno((K["legno_c"], K["verde"], K["rosso"], K["blu"]))
    d.rett(px - w // 2 - 4, b - h - 5, w + 8, h + 5, K["legno"].toni[1], "stip", separa=True)
    d.assi(d.qua(px - w // 2, b - h, w, h), r, "portone", largo=7)
    for e in (-1, 1):
        c = px + e * w // 4
        for a in (-1, 1):
            segmento(d.t, (c - 9, b - h // 2 - a * 24), (c + 9, b - h // 2 + a * 24), 1.6, 1.6, K["legno_c"] if r is not K["legno_c"] else K["legno"], f"x{e}{a}")
    d.rett(px - 1, b - h, 2, h, colore("ink"), "portone", separa=False)
    cx = tim[0][1] if tim else d.cx                    # la carrucola con il carico
    gy = d.gronda_y - (cima * 0.45 if tim else -18)
    segmento(d.t, (cx, gy), (cx + 22, gy - 2), 2.4, 2.0, K["legno"], "braccio")
    L.punto(d.t, cx + 20, gy + 2, 3.0, K["ferro"], "carr")
    L.riga(d.t, (cx + 20, gy + 4), (cx + 20, gy + 34), 0.6, "ink", "fune")
    d.cassa(int(cx + 11), int(gy + 50), 18, 15, nome="carico") if d.si(0.6) else segmento(d.t, (cx + 20, gy + 38), (cx + 20, gy + 46), 6, 7, K["tela"], "carico")
    for i in range(larg):
        x = d.x0 + 16 + i * 58
        if (x + 24 < px - w // 2 or x - 6 > px + w // 2) and x + 20 < d.x1:
            d.fin(x, b - 48, 18, 16, telaio=K["ferro"], luce=1 if d.si(0.2) else None)
        if d.terra_y - d.gronda_y > 120 and x + 20 < d.x1 and abs(x + 9 - cx - 20) > 22:
            d.fin(x, d.gronda_y + 24, 18, 18, telaio=K["legno"], luce=1 if d.si(0.25) else None)
    _roba(d, _liberi(d, (px - w // 2 - 6, px + w // 2 + 6)), 3)
    return d.fine()


def villa(larg, fondo, seme):
    d = _G(larg, 2, 104 if fondo <= 3 else 146, seme)
    b = d.terra_y
    ch = d.uno(("blu", "verde", "coppi", "ardesia"))
    forma = "gemelli" if larg >= 4 else d.uno(("piano", "capanna"))
    cima = _tetto(d, ch, d.tegole_m, forma)
    if forma == "piano":
        _abbaino(d, d.cx, d.gronda_y - 22, ch, 1)
    tim = _muro(d, forma, cima, "intonaco", d.uno((Rampa("grey", "grey_l", "white"), Rampa("purple", "pink", "white"), Rampa("tan", "cream", "white"), Rampa("skin_m", "skin_l", "cream"), Rampa("orange_d", "yellow", "white"))))
    p = _passo(d, 32, 58)
    x = (p[0] + p[1]) // 2                             # il portichetto colle colonne
    for e in (-26, 26):
        segmento(d.t, (x + e, b), (x + e, b - 66), 3.6, 3.2, K["bianco"], f"col{e}", tappi=False)
        d.rett(x + e - 6, b - 5, 12, 5, K["bianco"].toni[2], f"base{e}", separa=True)
    L.pezza(d.t, [(x - 36, b - 66), (x, b - 84), (x + 36, b - 66)], K["bianco"], "frontone")
    d.rett(x - 36, b - 68, 72, 6, K["bianco"].toni[1], "trabeazione", separa=True)
    L.punto(d.t, x, b - 73, 3.6, K["ottone"], "stemma")
    _finestre(d, 1 if d.terra_y - d.gronda_y < 120 else 2, d.gronda_y + 16, 46, d.uno(SCURI), K["bianco"], luci=0.4, alto=26, salta=((x - 40, x + 40, b - 96),))
    for a, c, z in tim:
        L.punto(d.t, c, d.gronda_y - cima * 0.38, 9, K["bianco"], f"ros{c}")
        L.punto(d.t, c, d.gronda_y - cima * 0.38, 6, K["vetro"], f"rov{c}")
    for a, z in _liberi(d, (x - 40, x + 40)):          # la siepe e la staccionata bianca
        for q in range(int(a), int(z), 7):
            L.punto(d.t, q + 3, b - 8, 6.4, K["foglia"], f"sie{int(a)}", uniti=(f"sie{int(a)}",))
            if d.si(0.35):
                L.punto(d.t, q + 3, b - 11, 1.8, None, f"sie{int(a)}", d.uno(("red", "pink", "white", "yellow")), separa=False)
        for q in range(int(a), int(z), 9):
            segmento(d.t, (q + 4, b + 4), (q + 4, b - 6), 1.6, 1.4, K["bianco"], f"st{int(a)}", uniti=(f"st{int(a)}",))
        d.rett(int(a), b - 2, int(z - a), 2, K["bianco"].toni[2], f"st{int(a)}", separa=False)
    return d.fine()


def casale(larg, fondo, seme):
    d = _G(larg, 2 if fondo <= 3 else 3, 96, seme)
    b = d.terra_y
    ch = d.uno(("paglia", "coppi", "bruno", "cotto"))
    _tetto(d, ch, d.paglia if ch == "paglia" else d.tegole_m, "piano")
    d.camino(d.uno((d.x0 + 20, d.x1 - 44)), d.tetto_y + 60, 22, 34, r=K["pietra_c"], sbuffi=3)
    _muro(d, "piano", 0, d.uno(("pietra", "misto", "graticcio", "pietra")), K["calce"])
    p = _passo(d, 32, 54)
    st = d.x0 + 40 if p[0] - d.x0 > 84 else d.x1 - 44      # la stalla: porta a mezz'anta col cavallo
    d.uscio(st, 38, 50, r=K["legno_c"], arco=False, cornice=K["legno"], buio=True, nome="stalla", gradino=False)
    d.assi(d.qua(st - 19, b - 24, 38, 24), K["legno_c"], "mezzanta", largo=8)
    man = d.uno((K["legno"], K["cotto"], K["bianco"]))
    segmento(d.t, (st + 2, b - 24), (st - 2, b - 36), 5, 4.4, man, "collo")
    segmento(d.t, (st - 3, b - 37), (st - 11, b - 32), 4.2, 3.0, man, "muso", uniti=("collo",))
    L.riga(d.t, (st - 4, b - 38), (st - 4, b - 38), 0.8, "ink", "muso")
    segmento(d.t, (st + 1, b - 41), (st + 6, b - 30), 1.8, 1.4, K["nero"], "criniera")
    for i in range(larg):
        x = d.x0 + 16 + i * 62
        if all(x + 28 < a or x - 10 > z for a, z in (p, (st - 24, st + 24))) and x + 22 < d.x1:
            d.fin(x, d.gronda_y + 24, 19, 20, luce=1 if d.si(0.5) else None, ante=d.uno(SCURI), fiori=d.uno(FIORI) if d.si(0.5) else None)
    for a, z in _liberi(d, p, (st - 24, st + 24)):
        if z - a > 40 and d.si(0.7):                    # balle di fieno
            for i, (dx, dy) in enumerate(((0, 0), (22, 0), (11, -14))):
                d.paglia(d.qua(int(a) + 8 + dx, b - 14 + dy, 20, 14), K["ottone"], f"balla{i}", strato=7)
        else:
            _roba(d, [(a, z)], 1)
    return d.fine()


def fienile(larg, fondo, seme):
    d = _G(larg, 2, 92, seme, sopra=60)
    b = d.terra_y
    r = d.uno((K["rosso"], K["cotto"], K["legno"], K["verde"]))
    r = Rampa("brown_dd", "red_d", "red") if r is K["rosso"] else r
    ch = d.uno(("bruno", "legno", "ardesia"))
    cima = int(min(d.x1 - d.x0, 250) * 0.3)
    d.tetto_capanna(d.scandole, *TETTI[ch], cima)
    fac = d.poli((d.x0, b), (d.x0, d.gronda_y + 6), (d.cx, d.gronda_y - cima + 1), (d.x1, d.gronda_y + 6), (d.x1, b))
    d.assi(fac, r, "muro", largo=11)
    s = cima / (d.cx - d.x0)
    for q in (d.x0 - 8, d.x1 + 8):
        segmento(d.t, (d.cx, d.gronda_y - cima), (q, d.gronda_y + 8 * s), 3, 3, K["bianco"], "gro", uniti=("gro",))
    for x in (d.x0, d.x1 - 6):
        d.rett(x, d.gronda_y + 10, 6, b - d.gronda_y - 10, K["bianco"].toni[1], f"sp{x}", separa=True)
    px = min(d.porta_x, d.x1 - 44)
    w, h = 66, 68
    d.rett(px - w // 2 - 4, b - h - 4, w + 8, h + 4, K["bianco"].toni[1], "stip", separa=True)
    aperto = d.si(0.5)
    d.posa(d.qua(px - w // 2, b - h, w, h), d._tre(K["terra"], d.Y < b - 34, d.Y > b - 8), "vano")
    d.paglia(d.poli((px - 30, b), (px - 24, b - 20), (px - 4, b - 32), (px + 18, b - 22), (px + 28, b)), K["ottone"], "fieno")
    for e in (-1, 1):
        x0 = px + (0 if e > 0 else -w // 2) + (e * 20 if aperto else 0)
        d.assi(d.qua(x0, b - h, w // 2, h), r, f"anta{e}", largo=8)
        for a in (-1, 1):
            segmento(d.t, (x0 + 3, b - h // 2 - a * 28), (x0 + w // 2 - 3, b - h // 2 + a * 28), 1.8, 1.8, K["bianco"], f"x{e}{a}")
        for y in (b - h + 1, b - 4):
            d.rett(x0, y, w // 2, 3, K["bianco"].toni[1], f"y{e}{y}", separa=False)
    cx, cy = d.cx, int(d.gronda_y - cima * 0.42)        # il finestrone del fieno
    d.fin(cx - 11, cy - 2, 22, 22, telaio=K["bianco"], croce=False)
    d.paglia(d.poli((cx - 11, cy + 20), (cx - 8, cy + 8), (cx + 3, cy + 5), (cx + 11, cy + 20)), K["ottone"], "fieno2")
    x, y = d.cx, d.gronda_y - cima                     # la banderuola
    segmento(d.t, (x, y), (x, y - 18), 1.2, 1.0, K["nero"], "asta")
    L.pezza(d.t, [(x - 9, y - 18), (x + 3, y - 22), (x + 10, y - 27), (x + 8, y - 17), (x + 2, y - 14), (x - 6, y - 14)], K["nero"], "gallo")
    _roba(d, _liberi(d, (px - w // 2 - 24, px + w // 2 + 24)), 2)
    return d.fine()


GLIFI = (("..#..", ".#.#.", "#...#", ".#.#.", "..#.."), ("#...#", "##.##", "#.#.#", "#...#", "#...#"), ("..#..", "..#..", "#####", ".#.#.", "#...#"), ("####.", "#..#.", "####.", "#....", "#...."), (".###.", "#.#.#", "#####", "#.#.#", ".###."))


def antica(larg, fondo, seme):
    """Il centro antico: arenaria e mosaici di una citta' piu' vecchia della citta'. Terrazze rotte, archi, colonne, un fregio di
    glifi che nessuno sa leggere, e la gente che ci ha messo dentro porte, tende e piante."""
    d = _G(larg, 2, 104 if fondo <= 3 else 150, seme)
    b, ty, gy = d.terra_y, d.tetto_y + 6, d.gronda_y
    ar = d.uno((Rampa("brown", "tan", "cream"), Rampa("brown_d", "brown", "tan"), Rampa("skin_m", "skin_l", "cream"), Rampa("orange_d", "tan", "cream")))
    forma = d.uno(("terrazza", "cupole", "rovina", "terrazza"))
    d.muro(d.qua(d.x0 + 4, ty, d.x1 - d.x0 - 8, gy - ty), ar, "lastrico", bw=26, bh=18, varia=0.3)
    d.ombra(d.qua(d.x0 + 4, ty, d.x1 - d.x0 - 8, 12) | d.qua(d.x0 + 4, ty, 10, gy - ty))
    d.muro(d.qua(d.x0, gy - 4, d.x1 - d.x0, b - gy + 4), ar, "muro", bw=24, bh=13, varia=0.36)
    for x in (d.x0 - 2, d.x1 - 8):
        d.muro(d.qua(x, ty - 2, 10, gy - ty + 2), ar, f"par{x}", bw=10, bh=9)
    d.muro(d.qua(d.x0 - 2, ty - 6, d.x1 - d.x0 + 4, 10), ar, "par_n", bw=16, bh=10)
    if forma == "cupole":
        q = min(30, (d.x1 - d.x0) // (2 * larg) + 4)
        for i in range(max(1, larg - 1)):
            cx = int(d.x0 + (d.x1 - d.x0) * (i + 0.5) / max(1, larg - 1))
            m = (d.ell(cx, gy - 30, q, q) & (d.Y < gy - 30)) | d.qua(cx - q, gy - 30, 2 * q, 10)
            k = d.uno((K["azzurro"], K["calce"], Rampa("teal_d", "blue_d", "blue"), ar))
            d.posa(m, d._tre(k, (d.X > cx + q * 0.45) | (d.Y % 9 == 0) & (k is not K["calce"]), d.X < cx - q * 0.35), f"cup{i}")
            segmento(d.t, (cx, gy - 30 - q), (cx, gy - 40 - q), 1.8, 0.7, K["ottone"], f"pun{i}")
    else:
        for i in range(d.r.randint(1, 4)):             # piante, un tavolino, un telo contro il sole
            x, y = d.x0 + 24 + d.r.randint(0, max(1, d.x1 - d.x0 - 50)), ty + 30 + d.r.randint(0, max(1, gy - ty - 44))
            d.vaso(x, y, d.uno((K["cotto"], K["azzurro"])), 1.2, nome=f"tp{i}")
        if d.si(0.6):
            x = d.x0 + 18 + d.r.randint(0, max(1, d.x1 - d.x0 - 84))
            k = d.uno((K["rosso"], K["azzurro"], K["ottone"], K["viola"]))
            for e in (0, 52):
                segmento(d.t, (x + e, ty + 56), (x + e, ty + 22), 1.4, 1.4, K["legno"], f"asta{e}")
            for i in range(4):
                L.pezza(d.t, [(x + i * 13, ty + 16), (x + 13 + i * 13, ty + 16), (x + 13 + i * 13, ty + 42), (x + i * 13, ty + 42)], k if i % 2 else K["tela"], f"sole{i}")
    d.fregio(d.x0 + 2, gy - 2, d.x1 - d.x0 - 4, ar, "fregio", motivo=GLIFI[seme % len(GLIFI)], passo=d.uno((10, 12)))
    if d.si(0.5):                                      # una fascia a mosaico
        v = d._dado(d.X // 4, d.Y // 4)
        c = d._tre(d.uno((K["azzurro"], K["rosso"], K["blu"])), v < 0.4, v > 0.8)
        c[v < 0.14] = colore("cream")
        d.posa(d.qua(d.x0 + 2, gy + 9, d.x1 - d.x0 - 4, 8), c, "mosaico")
    y0 = gy + 24
    if b - gy > 130:                                   # il piano alto: finestre ad arco o una loggia
        loggia = d.si(0.5)
        for i in range(larg * (2 if loggia else 1)):
            n = larg * (2 if loggia else 1)
            x = int(d.x0 + (d.x1 - d.x0) * (i + 0.5) / n)
            if loggia:
                d.uscio(x, 20, 40, arco=True, cornice=ar, terra=y0 + 42, buio=True, gradino=False, nome=f"log{i}")
                d.rett(x - 14, y0 + 30, 28, 12, ar.toni[1], f"pl{i}", separa=True)
            else:
                d.fin(x - 10, y0, 20, 30, arco=True, telaio=K["pietra_c"] if d.si(0.4) else K["legno"], luce=1 if d.si(0.4) else None, ante=d.uno(SCURI) if d.si(0.4) else None)
    p = _passo(d, 34, 58)
    for i in range(larg):
        x = int(d.x0 + (d.x1 - d.x0) * (i + 0.5) / larg)
        if x + 16 < p[0] or x - 16 > p[1]:
            k = d.r.randint(3)
            if k == 0:                                 # arco murato, con una finestrella in mezzo
                d.uscio(x, 30, 56, r=ar, arco=True, cornice=ar, nome=f"mur{i}", gradino=False, assi=11)
                d.muro(d.qua(x - 14, b - 40, 28, 40), ar, f"mur{i}", bw=12, bh=8, separa=False)
                d.fin(x - 6, b - 38, 12, 12, luce=1 if d.si(0.5) else None)
            elif k == 1:
                d.fin(x - 9, b - 50, 18, 26, arco=True, luce=1 if d.si(0.4) else None, telaio=K["legno"], fiori=d.uno(FIORI) if d.si(0.5) else None)
            else:                                      # una tenda al posto della porta
                d.uscio(x, 28, 50, arco=True, cornice=ar, buio=True, nome=f"ten{i}", gradino=False)
                k2 = d.uno((K["rosso"], K["viola"], K["azzurro"], K["ottone"]))
                L.pezza(d.t, [(x - 13, b - 44), (x + 13, b - 44), (x + 11, b - 4), (x + 4, b - 9), (x - 4, b - 3), (x - 12, b - 7)], k2, f"tend{i}")
    for x in (d.x0 + 2, d.x1 - 2):                     # le mezze colonne, una spezzata
        rotta = d.si(0.4)
        h = 34 if rotta else 64
        segmento(d.t, (x, b - 4), (x, b - h), 6.4, 5.8, ar, f"col{x}", tappi=False)
        d.rett(x - 8, b - 6, 16, 6, ar.toni[2], f"base{x}", separa=True)
        if not rotta:
            d.rett(x - 8, b - h - 5, 16, 6, ar.toni[2], f"cap{x}", separa=True)
        else:
            L.pezza(d.t, [(x - 9, b + 2), (x + 4, b - 2), (x + 10, b + 3), (x - 2, b + 5)], ar, f"pezzo{x}")
    d.crepe(d.x0 + 8, gy + 22, d.x1 - d.x0 - 16, b - gy - 40, 2 + larg, ar.toni[0], "crepe")
    if forma == "rovina":                              # l'angolo caduto, con l'erba dentro
        e = d.uno((0, 1))
        ax = d.x1 + 4 if e else d.x0 - 4
        s = -1 if e else 1
        L.buco(d.t, [(ax, ty - 14), (ax + s * 50, ty - 14), (ax + s * 38, ty + 12), (ax + s * 28, ty + 20), (ax + s * 20, ty + 40), (ax + s * 6, ty + 48), (ax, ty + 62)])
        for i in range(7):
            d.pixel([(int(ax + s * (8 + i * 6)), int(ty + 50 - i * 7 + k)) for k in range(4)], colore("green_m"), "erbetta") if d.t.a[int(ty + 50 - i * 7), int(ax + s * (12 + i * 6))] else None
    if d.si(0.6):
        _rampicante(d, d.uno((d.x0 + 6, d.x1 - 6)), (b - gy) * d.r.uniform(0.5, 1.0))
    d.muschio(d.x0 + 6, b - 14, d.x1 - d.x0 - 12, 8, larg + 1, K["foglia"], "muschio")
    _roba(d, _liberi(d, p), d.r.randint(0, 2))
    return d.fine()


def torre(larg, fondo, seme):
    d = _G(larg, 2, 210, seme, sopra=30)
    b = d.terra_y
    d.muro(d.qua(d.x0 + 6, d.tetto_y + 30, d.x1 - d.x0 - 12, d.gronda_y - d.tetto_y - 26), K["pietra_c"], "cima", bw=20, bh=14, varia=0.2)
    d.muro(d.qua(d.x0 + 6, d.gronda_y, d.x1 - d.x0 - 12, b - d.gronda_y), K["pietra"], "muro", bw=20, bh=12, varia=0.36)
    d.ombra(d.qua(d.x1 - 34, d.gronda_y, 28, b - d.gronda_y))
    for i in range(larg * 2):
        d.muro(d.qua(d.x0 + 4 + i * 32, d.gronda_y - 16, 20, 18), K["pietra_c"], f"merlo{i}", bw=20, bh=9)
    d.rett(d.x0 + 2, d.gronda_y + 2, d.x1 - d.x0 - 4, 7, K["pietra_c"].toni[1], "cornice", separa=True)
    segmento(d.t, (d.cx, d.gronda_y + 20), (d.cx + 40, d.tetto_y + 26), 9, 11, K["ottone"], "cannocchiale", tappi=False)
    segmento(d.t, (d.cx + 32, d.tetto_y + 40), (d.cx + 40, d.tetto_y + 26), 12.4, 12.8, K["rame"], "bocchettone", tappi=False)
    for y, l in ((d.gronda_y + 34, 1), (d.gronda_y + 92, None)):
        for e in (-1, 1):
            d.fin(d.cx + e * 34 - 8, y, 16, 30, luce=l, arco=True, telaio=K["pietra_c"])
    L.pezza(d.t, [(d.cx - 13, d.gronda_y + 30), (d.cx + 13, d.gronda_y + 30), (d.cx + 13, d.gronda_y + 96), (d.cx, d.gronda_y + 84), (d.cx - 13, d.gronda_y + 96)], K["blu"], "stendardo")
    for i in range(5):
        L.punto(d.t, d.cx - 6 + i * 3, d.gronda_y + 46 + (i * 7 % 24), 1.4, None, "stendardo", "yellow", separa=False)
    _passo(d, 34, 60)
    return d.fine()


TIPI = {f.__name__: f for f in (casa, palazzo, bottega, baracca, capanna, magazzino, villa, casale, fienile, torre, antica)}


def edificio(tipo, larg, fondo, seme):
    return TIPI[tipo](larg, fondo, seme)
