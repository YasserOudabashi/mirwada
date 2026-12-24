"""Gli arredi delle case dei personaggi (US-8C14), a griglia, 64 px per casella: la cosa che in quella stanza racconta chi ci
abita. Stessa mano delle case (case.py). Li disegna build_interni.py accanto a quelli di sempre; nel gioco a mezza grandezza."""
import numpy as np

from .case import K, Casa
from .figure import _libera as L
from .pixel import Rampa, colore, segmento


def _d(larg, alto, seme):
    return Casa(larg, 1, muro=alto, sopra=0, seme=seme)


def _ripiani(d, ys, r=K["legno"], spalle=True):
    if spalle:
        d.assi(d.qua(d.x0 + 3, ys[0] - 26, d.x1 - d.x0 - 6, d.terra_y - ys[0] + 26), K["legno_s"], "fondo", largo=11)
        for x in (d.x0 + 2, d.x1 - 8):
            d.rett(x, ys[0] - 28, 6, d.terra_y - ys[0] + 28, r.toni[1], f"spalla{x}", separa=True)
    for i, y in enumerate(ys):
        d.rett(d.x0 + 2, y, d.x1 - d.x0 - 4, 5, r.toni[2], f"ripiano{i}", separa=True)
        d.rett(d.x0 + 2, y + 3, d.x1 - d.x0 - 4, 2, r.toni[0], f"ripiano{i}", separa=False)


def lampioni_scorta():
    """Una rastrelliera di lampioni di scorta, tutti accesi: Mirco non sa spegnerli."""
    d = _d(2, 70, 401)
    b = d.terra_y
    segmento(d.t, (d.x0 + 8, b), (d.x0 + 8, b - 78), 2.6, 2.4, K["legno"], "palo1")
    segmento(d.t, (d.x1 - 8, b), (d.x1 - 8, b - 78), 2.6, 2.4, K["legno"], "palo2")
    segmento(d.t, (d.x0 + 2, b - 76), (d.x1 - 2, b - 76), 2.6, 2.6, K["legno_c"], "asta")
    for i in range(5):
        d.lanterna(d.x0 + 20 + i * 22, b - 50 + (i % 2) * 14, 1.1 - 0.1 * (i % 3), catena=14 + (i % 2) * 14, nome=f"l{i}")
    d.barile(d.x0 + 34, b, 0.8)
    for i in range(3):
        segmento(d.t, (d.x1 - 46 + i * 9, b), (d.x1 - 42 + i * 9, b - 26), 1.5, 1.2, K["nero"], f"palo_r{i}")
    return d.fine()


def culla():
    """La culla del figlio di Mirco: rifatta, con la cuffietta azzurra sul cuscino. Dondola ancora se ci passi vicino."""
    d = _d(1, 40, 402)
    b, cx = d.terra_y, d.cx
    segmento(d.t, (cx - 24, b - 4), (cx, b + 1), 2.4, 2.4, K["legno_c"], "dondolo")
    segmento(d.t, (cx, b + 1), (cx + 24, b - 4), 2.4, 2.4, K["legno_c"], "dondolo", uniti=("dondolo",))
    L.pezza(d.t, [(cx - 25, b - 26), (cx + 25, b - 26), (cx + 20, b - 5), (cx - 20, b - 5)], K["legno_c"], "cassa")
    for i in range(5):
        L.riga(d.t, (cx - 16 + i * 8, b - 24), (cx - 14 + i * 7, b - 7), 0.6, "brown_d", "cassa")
    L.pezza(d.t, [(cx - 23, b - 34), (cx + 23, b - 34), (cx + 24, b - 24), (cx - 24, b - 24)], K["bianco"], "coperta")
    L.pezza(d.t, [(cx - 4, b - 34), (cx + 23, b - 34), (cx + 24, b - 22), (cx - 5, b - 22)], K["azzurro"], "coperta2")
    segmento(d.t, (cx - 17, b - 31), (cx - 9, b - 31), 4.6, 4.6, K["bianco"], "cuscino")
    L.punto(d.t, cx - 13, b - 33, 4.0, K["azzurro"], "cuffietta")
    segmento(d.t, (cx - 25, b - 26), (cx - 22, b - 44), 2.6, 2.6, K["legno_c"], "testiera")
    segmento(d.t, (cx - 22, b - 46), (cx - 8, b - 48), 2.8, 2.4, K["tela"], "velo")
    return d.fine()


def mensola_voci():
    """Lo scaffale di Sidon: i vasi delle voci. Quelle che costano hanno il tappo d'oro; quelle vere non hanno il tappo."""
    d = _d(2, 76, 403)
    ys = [d.terra_y - 56, d.terra_y - 30, d.terra_y - 5]
    _ripiani(d, ys)
    tin = ("rosso", "azzurro", "erba", "viola", "ottone", "cotto", "fumo_v", "blu")
    for r, y in enumerate(ys):
        for i in range(6):
            x = d.x0 + 18 + i * 18
            k = K[tin[(i * 3 + r * 2) % 8]]
            f = (i + r) % 3
            if f == 0:
                L.punto(d.t, x, y - 8, 7, k, f"v{r}{i}")
                segmento(d.t, (x, y - 14), (x, y - 19), 2.6, 3.4, k, f"v{r}{i}", uniti=(f"v{r}{i}",))
            elif f == 1:
                segmento(d.t, (x, y - 4), (x, y - 14), 5.4, 3.4, k, f"v{r}{i}")
                L.riga(d.t, (x - 4, y - 7), (x + 4, y - 7), 0.9, "cream", f"v{r}{i}")
            else:
                segmento(d.t, (x, y - 6), (x, y - 15), 5.8, 5.4, k, f"v{r}{i}", tappi=True)
            if (i * r) % 2 == 0:
                L.punto(d.t, x, y - (21 if f == 0 else 19), 2.0, K["ottone"], f"tappo{r}{i}")
            elif f == 0:                               # la voce vera che scappa
                L.riga(d.t, (x, y - 22), (x + 3, y - 25), 0.6, "white", f"voce{r}{i}")
    return d.fine()


def tavolo_cure():
    """Il tavolo di Vesna: il lenzuolo pulito, gli aghi in fila, la bacinella, la lampada bassa. Da una parte il legno e' graffiato
    da cinque unghie che non erano d'uomo."""
    d = _d(2, 50, 404)
    b = d.terra_y
    for x in (d.x0 + 8, d.x1 - 14):
        d.rett(x, b - 26, 6, 26, K["legno_c"].toni[0], f"g{x}", separa=True)
    d.assi(d.qua(d.x0 + 2, b - 44, 124, 20), K["legno_c"], "piano", vert=False, largo=8)
    d.rett(d.x0 + 2, b - 25, 124, 5, K["legno"].toni[1], "bordo", separa=True)
    L.pezza(d.t, [(d.x0 + 20, b - 46), (d.x0 + 92, b - 46), (d.x0 + 94, b - 16), (d.x0 + 84, b - 12), (d.x0 + 60, b - 16), (d.x0 + 36, b - 11), (d.x0 + 18, b - 16)], K["bianco"], "lenzuolo")
    L.riga(d.t, (d.x0 + 20, b - 25), (d.x0 + 93, b - 25), 0.7, "grey", "lenzuolo")
    for i in range(6):
        L.riga(d.t, (d.x0 + 32 + i * 6, b - 42), (d.x0 + 32 + i * 6, b - 33 - (i % 2) * 2), 0.6, "slate", "aghi")
    segmento(d.t, (d.x0 + 76, b - 39), (d.x0 + 84, b - 39), 5.0, 5.0, K["ferro"], "bacinella")
    segmento(d.t, (d.x0 + 77, b - 40), (d.x0 + 83, b - 40), 3.0, 3.0, K["azzurro"], "acqua", separa=False)
    for i in range(5):
        L.riga(d.t, (d.x1 - 26 + i * 4, b - 43), (d.x1 - 24 + i * 4, b - 28), 0.8, "brown_dd", "graffi")
    d.lanterna(d.x0 + 11, b - 52, 0.9, nome="lampada")
    L.punto(d.t, d.x1 - 8, b - 47, 3.4, K["foglia"], "erbe")
    segmento(d.t, (d.x1 - 8, b - 46), (d.x1 - 15, b - 55), 2.2, 1.0, K["foglia"], "erbe", uniti=("erbe",))
    return d.fine()


def rastrelliera():
    """La rastrelliera di Aldo: cinque spade in ordine di peso e un gancio vuoto, quello della spada che ha dato a Enel."""
    d = _d(2, 66, 405)
    b = d.terra_y
    for x in (d.x0 + 6, d.x1 - 12):
        d.rett(x, b - 66, 6, 66, K["legno"].toni[1], f"m{x}", separa=True)
    for y in (b - 60, b - 20):
        d.rett(d.x0 + 2, y, 124, 6, K["legno"].toni[2], f"t{y}", separa=True)
    for i in range(6):
        x = d.x0 + 20 + i * 18
        if i == 4:
            L.punto(d.t, x, b - 57, 1.8, K["ferro"], "gancio")
            continue
        segmento(d.t, (x, b - 50), (x, b - 8 - (i % 3) * 3), 2.2 - 0.2 * i, 1.0, K["ferro"], f"lama{i}")
        segmento(d.t, (x - 5, b - 51), (x + 5, b - 51), 1.6, 1.6, K["ottone"], f"guardia{i}")
        segmento(d.t, (x, b - 53), (x, b - 62), 1.6, 1.6, K[("rosso", "legno", "blu", "verde", "nero", "viola")[i]], f"elsa{i}")
        L.punto(d.t, x, b - 64, 2.2, K["ottone"], f"pomo{i}")
    return d.fine()


def manichino():
    """Il manichino di paglia di Aldo: tutte le stoccate sono nello stesso punto, tranne una."""
    d = _d(1, 60, 406)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x - 14, b - 1), (x + 14, b - 1), 3, 3, K["legno"], "base")
    segmento(d.t, (x, b), (x, b - 24), 2.4, 2.4, K["legno"], "palo")
    segmento(d.t, (x, b - 22), (x, b - 44), 10, 11.4, K["ottone"], "busto")
    segmento(d.t, (x - 20, b - 44), (x + 20, b - 44), 3.8, 3.8, K["ottone"], "braccia", uniti=("busto",))
    L.punto(d.t, x, b - 62, 8.2, K["tela"], "testa")
    L.riga(d.t, (x - 5, b - 54), (x + 5, b - 54), 1.4, "brown", "legaccio")
    for y in (b - 26, b - 48):
        L.riga(d.t, (x - 10, y), (x + 10, y), 1.0, "brown", "busto")
    L.punto(d.t, x + 1, b - 38, 4.4, None, "busto", "red", separa=False)
    L.punto(d.t, x + 1, b - 38, 2.2, None, "busto", "cream", separa=False)
    for i in range(6):
        q = (x + 1 + (i * 5 % 4) - 1.4, b - 38 + (i * 3 % 4) - 1.6)
        L.riga(d.t, q, q, 0.7, "brown_dd", "busto")
    L.riga(d.t, (x - 3, b - 63), (x - 2, b - 62), 1.0, "brown_dd", "testa")
    return d.fine()


def leggio_registro():
    """Il leggio di Ottavia: il registro dei nomi, incatenato, aperto alla pagina che non vuole girare."""
    d = _d(1, 56, 407)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x - 12, b - 1), (x + 12, b - 1), 3.2, 3.2, K["legno"], "base")
    segmento(d.t, (x, b - 2), (x, b - 36), 4, 3, K["legno"], "colonna")
    L.pezza(d.t, [(x - 24, b - 36), (x + 24, b - 36), (x + 20, b - 58), (x - 20, b - 58)], K["legno_c"], "piano")
    L.pezza(d.t, [(x - 21, b - 40), (x, b - 38), (x + 21, b - 40), (x + 18, b - 60), (x, b - 57), (x - 18, b - 60)], K["rosso"], "copertina")
    for e in (-1, 1):
        L.pezza(d.t, [(x, b - 40), (x + e * 19, b - 42), (x + e * 16, b - 61), (x, b - 58)], K["carta"], f"pag{e}")
        for i in range(5):
            L.riga(d.t, (x + e * 3, b - 54 + i * 3), (x + e * (14 - i % 2 * 3), b - 55 + i * 3), 0.5, "slate_d" if (e, i) != (1, 3) else "red", f"pag{e}")
    for i in range(9):
        L.punto(d.t, x + 22 - i * 0.6, b - 36 + i * 4, 1.6, K["ferro"], "catena", uniti=("catena",))
    segmento(d.t, (x + 9, b - 50), (x + 17, b - 68), 0.8, 2.4, K["bianco"], "penna")
    return d.fine()


def amaca():
    """L'amaca di Bruno, fatta con una rete: sotto, nascosta male, la cassa senza mittente."""
    d = _d(2, 60, 408)
    b = d.terra_y
    for x in (d.x0 + 6, d.x1 - 6):
        segmento(d.t, (x, b), (x, b - 62), 3.4, 3.0, K["legno"], f"palo{x}")
    d.cassa(d.x0 + 44, b, 40, 24)
    L.pezza(d.t, [(d.x0 + 52, b - 26), (d.x0 + 70, b - 27), (d.x0 + 74, b - 12), (d.x0 + 60, b - 9), (d.x0 + 50, b - 14)], K["tela"], "telo")
    pts = [(d.x0 + 8 + 112 * t, b - 56 + 34 * np.sin(t * np.pi)) for t in np.linspace(0, 1, 15)]
    L.pezza(d.t, pts + [(x, y - 9 * np.sin(i / 14 * np.pi)) for i, (x, y) in reversed(list(enumerate(pts)))], K["blu"], "coperta")
    for p, q in zip(pts, pts[1:]):
        segmento(d.t, p, q, 1.8, 1.8, K["tela"], "rete", uniti=("rete",))
    for i, (x, y) in enumerate(pts[2:-2]):
        L.riga(d.t, (x, y - 8), (x + 3, y), 0.5, "cream", "maglie")
    segmento(d.t, (d.x0 + 24, b - 46), (d.x0 + 34, b - 40), 4.6, 4.6, K["bianco"], "cuscino")
    return d.fine()


def lavagna_giorni():
    """La lavagna di Lena: un segno per ogni giorno, e in mezzo il disegno di oggi: lei, la nonna, e un ratto con la corona."""
    d = _d(2, 60, 409)
    b = d.terra_y
    for x in (d.x0 + 16, d.x1 - 20):
        d.rett(x, b - 12, 5, 12, K["legno_c"].toni[1], f"g{x}", separa=True)
    d.rett(d.x0 + 4, b - 62, 120, 52, K["legno_c"].toni[1], "cornice", separa=True)
    d.rett(d.x0 + 4, b - 62, 120, 3, K["legno_c"].toni[2], "cornice", separa=False)
    d.posa(d.qua(d.x0 + 9, b - 57, 110, 42), d._tre(K["nero"], d._dado(d.X // 5, d.Y // 3) < 0.3, d._dado(d.X // 4, d.Y // 4) > 0.93), "ardesia", separa=False)
    for i in range(11):
        x = d.x0 + 14 + (i % 6) * 5
        y = b - 53 + (i // 6) * 11
        d.rett(x, y, 1, 8, colore("white"), "tacca", separa=False)
    L.riga(d.t, (d.x0 + 12, b - 45), (d.x0 + 38, b - 53), 0.6, "white", "tacca")
    for x, h, c in ((d.x0 + 60, 10, "yellow"), (d.x0 + 76, 16, "white")):
        L.riga(d.t, (x, b - 20), (x, b - 20 - h), 0.7, c, "omini")
        for i in range(8):
            a = i * 0.785
            q = (x + np.cos(a) * 3.4, b - 24 - h + np.sin(a) * 3.4)
            L.riga(d.t, q, q, 0.5, c, "omini")
        L.riga(d.t, (x - 5, b - 17 - h * 0.6), (x + 5, b - 20 - h * 0.6), 0.6, c, "omini")
    d.foto(["#.#.#......", "#####......", ".##.#......", "#.#.######.", "##########.", ".#########.", "..#.#.#.#.#"], d.x1 - 38, b - 42, {"#": "pink"}, "ratto", k=2, separa=False)
    for i, c in enumerate(("white", "yellow", "cyan", "pink")):
        d.rett(d.x0 + 40 + i * 12, b - 13, 8, 3, colore(c), f"gesso{i}", separa=True)
    return d.fine()


def bacheca_indagine():
    """La bacheca di Doran: facce, mappe, un filo rosso che le lega tutte e finisce fuori dal bordo, dove non c'e' ancora niente."""
    d = _d(2, 74, 410)
    b = d.terra_y
    for x in (d.x0 + 10, d.x1 - 15):
        d.rett(x, b - 14, 5, 14, K["legno"].toni[1], f"g{x}", separa=True)
    d.rett(d.x0 + 1, b - 76, 126, 64, K["legno"].toni[1], "cornice", separa=True)
    d.posa(d.qua(d.x0 + 5, b - 72, 118, 56), d._tre(K["legno_c"], d._dado(d.X, d.Y) < 0.14, d._dado(d.X, d.Y) > 0.88), "sughero", separa=False)
    fogli = ((9, 68, 16, 18), (34, 64, 22, 16), (64, 70, 16, 18), (90, 62, 26, 18), (14, 42, 24, 18), (48, 40, 16, 19), (76, 38, 18, 16), (102, 36, 14, 16))
    nodi = []
    for i, (x, h, w, a) in enumerate(fogli):
        x0, y0 = d.x0 + x, b - h
        L.pezza(d.t, [(x0, y0), (x0 + w, y0 + (i % 3) - 1), (x0 + w, y0 + a), (x0, y0 + a - (i % 2))], K["carta"], f"foglio{i}")
        nodi.append((x0 + w / 2, y0 + 2))
        if i in (0, 2, 5, 7):                          # le facce
            L.punto(d.t, x0 + w / 2, y0 + a * 0.45, 3.4, None, f"foglio{i}", ("skin_m", "slate", "brown", "ink")[i % 4 if i < 7 else 3], separa=False)
            segmento(d.t, (x0 + w / 2 - 3, y0 + a - 3), (x0 + w / 2 + 3, y0 + a - 3), 2, 2, None, f"foglio{i}", separa=False, colore_fisso=colore("slate_d"))
        elif i in (3, 4):                              # le mappe
            L.riga(d.t, (x0 + 3, y0 + 6), (x0 + w - 4, y0 + a - 5), 0.8, "blue", f"foglio{i}")
            L.riga(d.t, (x0 + 4, y0 + a - 5), (x0 + w - 6, y0 + 7), 0.6, "green_m", f"foglio{i}")
        else:
            for j in range(3):
                L.riga(d.t, (x0 + 3, y0 + 6 + j * 3), (x0 + w - 4 - j * 2, y0 + 6 + j * 3), 0.5, "slate", f"foglio{i}")
    for i, j in ((0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (2, 5), (5, 6), (3, 7), (6, 7)):
        L.riga(d.t, nodi[i], nodi[j], 0.6, "red", "filo")
    L.riga(d.t, nodi[7], (d.x1 + 8, b - 20), 0.6, "red", "filo")
    for n in nodi:
        L.punto(d.t, n[0], n[1], 1.3, None, "filo", "red_d", separa=False)
    return d.fine()


def serra():
    """La serra di Rosalba: tre cassette dove tutto cresce di traverso, e una coperta di lana a meta'."""
    d = _d(2, 60, 411)
    b = d.terra_y
    for x in (d.x0 + 6, d.x1 - 11):
        d.rett(x, b - 22, 5, 22, K["legno_c"].toni[0], f"g{x}", separa=True)
    d.rett(d.x0 + 2, b - 8, 124, 4, K["legno_c"].toni[1], "sotto", separa=True)
    for i, c in enumerate(("rosso", "calce", "rosso", "verde")):
        segmento(d.t, (d.x0 + 74, b - 11 - i * 3), (d.x0 + 104, b - 11 - i * 3), 1.9, 1.9, K[c], f"lana{i}")
    d.assi(d.qua(d.x0 + 1, b - 34, 126, 15), K["legno_c"], "cassetta", vert=False, largo=8)
    d.posa(d.qua(d.x0 + 5, b - 38, 118, 5), d._tre(K["terra_c"], d.X % 5 == 0, d.X % 7 == 2), "terra")
    r = np.random.RandomState(4)
    for i in range(13):
        x = d.x0 + 11 + i * 9
        h = 12 + r.randint(0, 22)
        z = (x + r.randint(-7, 8), b - 38 - h)
        segmento(d.t, (x, b - 37), z, 1.5, 1.0, K["foglia"], f"gambo{i}")
        for e in (-1, 1):
            m = (x + (z[0] - x) * 0.6, b - 38 - h * 0.6)
            segmento(d.t, m, (m[0] + e * 5, m[1] - 3), 2.4, 0.8, K["foglia"], f"gambo{i}", uniti=(f"gambo{i}",))
        if i % 3 == 0:
            L.punto(d.t, z[0], z[1], 4.0, K[("rosso", "ottone", "fumo_v")[i // 3 % 3]], f"fiore{i}")
            L.punto(d.t, z[0], z[1], 1.4, None, f"fiore{i}", "yellow", separa=False)
        elif i % 3 == 1:
            L.punto(d.t, z[0], z[1], 2.6, K["foglia"], f"gambo{i}", uniti=(f"gambo{i}",))
    return d.fine()


def mano_colosso():
    """La mano di ferro del primo colosso, nella fucina di Bram: aperta, col palmo in su, e dentro ci tiene i chiodi."""
    d = _d(2, 56, 412)
    b, cx = d.terra_y, d.cx
    r, sc = Rampa("brown_d", "rust", "orange"), K["ferro"]
    segmento(d.t, (cx + 34, b - 10), (cx + 56, b - 9), 9, 10, sc, "polso", tappi=False)
    for i in range(3):
        d.rett(cx + 38 + i * 7, b - 20, 3, 21, colore("slate_d"), "polso", separa=False)
    segmento(d.t, (cx - 2, b - 13), (cx + 30, b - 13), 13, 14, r, "palmo")
    for i, (dx, dy, l) in enumerate(((-10, -30, 30), (-22, -22, 34), (-28, -11, 34), (-24, -1, 26))):
        m = (cx - 6 + dx * 0.9, b - 13 + dy * 0.72 + 8)
        z = (m[0] - l * 0.45, m[1] - 9)
        segmento(d.t, (cx + 2, b - 14 + dy * 0.3), m, 5.4, 4.8, r, f"dito{i}", uniti=("palmo",))
        segmento(d.t, m, z, 4.8, 3.8, r, f"dito{i}b")
        L.punto(d.t, m[0], m[1], 4.2, sc, f"nocca{i}")
    segmento(d.t, (cx + 16, b - 24), (cx + 4, b - 44), 5.6, 4.2, r, "pollice")
    for i in range(12):
        x, y = cx + 4 + (i * 7 % 22), b - 18 + (i * 5 % 8)
        L.riga(d.t, (x, y), (x + 4, y - 3), 0.8, "grey_l", "chiodi")
    return d.fine()


def scudi_vecchi():
    """Il muro di scudi di Fenwick: quelli troppo belli per farne tegole. Dietro il terzo c'e' un cassetto."""
    d = _d(2, 74, 413)
    b = d.terra_y
    d.assi(d.qua(d.x0 + 3, b - 74, 122, 74), K["legno_s"], "pannello", largo=12)
    d.rett(d.x0 + 3, b - 76, 122, 5, K["legno"].toni[2], "cornice", separa=True)
    def tondo(x, y, k, m):
        L.punto(d.t, x, y, 17, K["ferro"], f"s{x}")
        L.punto(d.t, x, y, 14.6, K[k], f"s{x}i")
        if m == 0:
            L.riga(d.t, (x - 13, y), (x + 13, y), 2.4, "cream", f"s{x}i")
        elif m == 1:
            for e in (-1, 1):
                L.riga(d.t, (x - 9, y - 9 * e), (x + 9, y + 9 * e), 2.0, "yellow", f"s{x}i")
        L.punto(d.t, x, y, 4.2, K["ferro"], f"s{x}u")
    tondo(d.x0 + 24, b - 52, "rosso", 0)
    tondo(d.x1 - 24, b - 52, "blu", 1)
    x, y = d.cx, b - 56
    L.pezza(d.t, [(x - 16, y - 16), (x + 16, y - 16), (x + 16, y + 6), (x, y + 24), (x - 16, y + 6)], K["ferro"], "mand")
    L.pezza(d.t, [(x - 13, y - 13), (x + 13, y - 13), (x + 13, y + 5), (x, y + 20), (x - 13, y + 5)], K["verde"], "mandi")
    d.foto(["..#..", "#####", "..#..", "..#..", ".###."], x - 5, y - 8, {"#": "yellow"}, "mandi", k=2, separa=False)
    d.rett(x - 14, b - 24, 28, 14, K["legno_c"].toni[1], "cassetto", separa=True)
    L.punto(d.t, x, b - 17, 2, K["ottone"], "pomello")
    segmento(d.t, (x + 6, b - 24), (x + 12, b - 33), 1.6, 1.6, K["ottone"], "elsa")      # un'elsa che non ci sta
    for i, xx in enumerate((d.x0 + 16, d.x1 - 26)):
        segmento(d.t, (xx, b - 3), (xx + 10, b - 26), 1.4, 1.2, K["legno_c"], f"manico{i}")
        L.pezza(d.t, [(xx + 8, b - 28), (xx + 22, b - 24), (xx + 24, b - 14), (xx + 17, b - 20)], K["ferro"], f"falce{i}")
    return d.fine()


def elmi_nomi():
    """Lo scaffale di Greta: un elmo per ogni soldato che ha trovato, col nome appeso sotto. Due posti sono vuoti: tornati a casa."""
    d = _d(2, 78, 414)
    ys = [d.terra_y - 56, d.terra_y - 31, d.terra_y - 6]
    _ripiani(d, ys)
    for r, y in enumerate(ys):
        for i in range(4):
            x = d.x0 + 22 + i * 28
            if (r, i) in ((0, 2), (2, 1)):
                segmento(d.t, (x, y - 2), (x, y - 4), 2.2, 1.6, K["bianco"], f"candela{r}{i}")
                segmento(d.t, (x, y - 7), (x, y - 11), 1.6, 0.4, K["luce"], f"fiamma{r}{i}")
                continue
            k = K[("ferro", "rame", "pietra_c", "ferro")[(r + i) % 4]]
            d.posa(d.ell(x, y - 6, 10, 13) & (d.Y < y - 4), d._tre(k, d.X > x + 5, (d.X < x - 2) & (d.Y < y - 10)), f"elmo{r}{i}")
            d.rett(int(x - 12), y - 5, 24, 4, k.toni[1], f"tesa{r}{i}", separa=True)
            if (r + i) % 2:
                segmento(d.t, (x, y - 18), (x, y - 22), 2.0, 3.2, K["rosso"], f"cimiero{r}{i}")
            if (i + r) % 3 == 0:
                L.riga(d.t, (x + 2, y - 16), (x + 5, y - 9), 0.6, "ink", f"elmo{r}{i}")
            segmento(d.t, (x, y + 3), (x, y + 6), 2.0, 2.0, K["bianco"], f"nome{r}{i}")
    return d.fine()


def distilleria():
    """La distilleria di Orsolya: tre palloni in fila, tre colori, un tubo che torna indietro e una macchia di bruciato sul muro."""
    d = _d(2, 72, 415)
    b = d.terra_y
    for x in (d.x0 + 6, d.x1 - 11):
        d.rett(x, b - 24, 5, 24, K["legno"].toni[1], f"g{x}", separa=True)
    d.assi(d.qua(d.x0 + 1, b - 30, 126, 9), K["legno"], "piano", vert=False, largo=9)
    p = []
    for i, (x, r, c) in enumerate(((d.x0 + 22, 14, "foglia"), (d.x0 + 62, 11, "ottone"), (d.x0 + 98, 15, "fumo_v"))):
        y = b - 36 - r
        for e in (-1, 1):
            segmento(d.t, (x + e * r * 0.6, y + r * 0.7), (x + e * r * 0.8, b - 30), 1.2, 1.2, K["ferro"], f"tp{i}{e}")
        L.punto(d.t, x, y, r, K["bianco"], f"pallone{i}")
        m = d.ell(x, y, r - 2.6, r - 2.6)
        d.posa(m, d._tre(K["vetro"], d.Y > y, d.X < x - r * 0.4), f"dentro{i}", separa=False)
        d.posa(m & (d.Y > y - 1 + (i % 2) * 3), d._tre(K[c], d.Y > y + r * 0.6, d.X < x - 1), f"dentro{i}", separa=False)
        for j in range(3):
            q = (x - 4 + j * 4, y + 3 + (j * 5 % 5))
            L.riga(d.t, q, q, 1.0, "white", f"dentro{i}")
        segmento(d.t, (x, y - r + 1), (x, y - r - 8), 3.4, 2.6, K["bianco"], f"collo{i}")
        p.append((x, y - r - 8))
        d.posa(d.qua(int(x - 5), b - 37, 10, 6), d._tre(K["brace"], (d.X + d.Y) % 3 == 0, (d.X * 2 + d.Y) % 5 == 0), f"fuoco{i}") if i != 1 else None
    for a, q in ((p[0], p[1]), (p[1], p[2])):
        c = ((a[0] + q[0]) / 2, min(a[1], q[1]) - 12)
        segmento(d.t, a, c, 2.2, 2.2, K["rame"], "tubo", uniti=("tubo",))
        segmento(d.t, c, q, 2.2, 2.2, K["rame"], "tubo", uniti=("tubo",))
    for i in range(3):
        L.punto(d.t, p[2][0] + 6 + i * 5, p[2][1] - 5 - i * 6, 3 + i, K["fumo_v"], f"puf{i}")
    return d.fine()


def porta_incatenata():
    """La porta di Dario: quella a cui ha bussato. L'ha portata su per non lasciarla sola, e l'ha legata per lo stesso motivo."""
    d = _d(2, 78, 416)
    b, x = d.terra_y, d.cx
    d.muro(d.qua(x - 38, b - 80, 76, 80), K["pietra_c"], "stipite", bw=16, bh=12, varia=0.4)
    d.assi(d.qua(x - 26, b - 70, 52, 70), K["legno_s"], "anta", largo=13)
    for y in (b - 58, b - 14):
        d.rett(x - 26, y, 52, 5, colore("slate_d"), "ferri", separa=False)
    for a, q in (((x - 36, b - 66), (x + 36, b - 8)), ((x + 36, b - 66), (x - 36, b - 8))):
        for i in range(15):
            t = i / 14
            L.punto(d.t, a[0] + (q[0] - a[0]) * t, a[1] + (q[1] - a[1]) * t, 2.5, K["ferro"], "catena", uniti=("catena",))
    segmento(d.t, (x, b - 36), (x, b - 32), 7, 7, K["ottone"], "lucchetto")
    L.riga(d.t, (x, b - 35), (x, b - 31), 1.2, "ink", "lucchetto")
    L.riga(d.t, (x - 22, b - 1), (x + 22, b - 1), 1.0, "yellow", "spiraglio")
    for i in range(3):                                 # le nocche dall'altra parte
        L.punto(d.t, x - 6 + i * 5, b - 50, 2.2, None, "anta", "brown", separa=False)
    for i in range(4):
        L.punto(d.t, x - 34 + i * 22, b - 2, 5 - i % 2, K["pietra"], f"sasso{i}")
    return d.fine()


ARREDI = {f.__name__: (f, larg) for f, larg in ((lampioni_scorta, 2), (culla, 1), (mensola_voci, 2), (tavolo_cure, 2), (rastrelliera, 2), (manichino, 1), (leggio_registro, 1), (amaca, 2),
                                               (lavagna_giorni, 2), (bacheca_indagine, 2), (serra, 2), (mano_colosso, 2), (scudi_vecchi, 2), (elmi_nomi, 2), (distilleria, 2), (porta_incatenata, 2))}
