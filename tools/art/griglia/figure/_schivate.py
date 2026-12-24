"""Le dieci schivate, una per Pathway (US-8C18, risposta dell'utente del 2026-12-24). Stessi fotogrammi, stessi tempi e stessa
invulnerabilita' di "dash" in data/animations.json: cambia solo come si vede. Quale Pathway usa quale e' un dato (data/balance.json
combattimento.schivata.per_pathway). Le quattro gia' approvate vengono da personaggio.VARIANTI e restano com'erano.

Ogni voce: (nome, chiavi della posa, finitura). La finitura riceve il fotogramma gia' disegnato e ci aggiunge fumo, porte, foglie..."""
import math

import numpy as np
from PIL import Image

from . import personaggio as P
from ..pixel import INK, colore

AVANTI = {"down": (0, 1), "up": (0, -1), "left": (-1, 0), "right": (1, 0)}
SCH, V = P.SCH, P.VARIANTI["dash"]


def _xy():
    y, x = np.mgrid[0:64, 0:64]
    return x + 0.5, y + 0.5


X, Y = _xy()


def _dado(seme):
    """Rumore a quadretti di 2 pixel (mai pixel isolati)."""
    return np.kron(np.random.RandomState(seme).rand(32, 32), np.ones((2, 2)))


def _posa(sotto, mask, col, contorno=True):
    """Dipinge `mask` (col = un colore o una matrice di colori) su una tela RGBA; col contorno nero di 1 px fuori dalla forma."""
    if contorno:
        d = mask.copy()
        d[1:] |= mask[:-1]; d[:-1] |= mask[1:]; d[:, 1:] |= mask[:, :-1]; d[:, :-1] |= mask[:, 1:]
        sotto[d & ~mask] = (*INK, 255)
    sotto[mask, :3] = col[mask] if getattr(col, "ndim", 1) == 3 else col
    sotto[mask, 3] = 255


def _tonda(cx, cy, r, toni):
    """Una pallina a tre toni con la luce in alto a sinistra."""
    q = ((X - cx) * -0.6 + (Y - cy) * -0.7) / max(r, 0.1)
    c = np.zeros((64, 64, 3), np.uint8)
    for s, t in ((-9, toni[0]), (-0.25, toni[1]), (0.35, toni[2])):
        c[q > s] = colore(t)
    return np.hypot(X - cx, Y - cy) <= r, c


def _sopra(a, b):
    """b sopra a (due matrici RGBA)."""
    o = a.copy()
    m = b[..., 3] > 0
    o[m] = b[m]
    return o


def _vuota():
    return np.zeros((64, 64, 4), np.uint8)


def fumo(im, d, t):
    """Si disfa in fumo, scivola basso, si ricompone."""
    f, (dx, dy) = np.array(im), AVANTI[d]
    quanto = np.interp(t, [0, 1 / 7, 2 / 7, 3 / 7, 4 / 7, 5 / 7, 6 / 7, 1], [1, 0.72, 0.3, 0.1, 0.1, 0.4, 0.85, 1])
    corpo = f.copy()
    corpo[_dado(3 + int(t * 7)) > quanto] = 0
    if quanto < 0.8:                                 # quel che resta del corpo prende i colori del fumo
        lum = corpo[..., :3].astype(int).sum(-1)
        for s, c in ((-1, "ink"), (90, "slate_d"), (330, "slate"), (520, "grey_l")):
            corpo[(corpo[..., 3] > 0) & (lum > s), :3] = colore(c)
    nuvole = _vuota()
    if 0 < t < 1:
        forza, tutta, colori = math.sin(math.pi * t), np.zeros((64, 64), bool), np.zeros((64, 64, 3), np.uint8)
        for j in range(9):                           # una nuvola sola, bassa e lunga: le palline si fondono
            on = math.sin(j * 1.9 + t * 8)
            cx = 32 + dx * 7 - dx * j * 4.6 * forza + on * (4.5 if dy else 1.5)
            cy = 51 - (j % 3) * 5.5 * forza - (dy * j * 2.4 * forza if dy > 0 else -dy * -3) - (2 if j == 4 else 0) * forza
            m, c = _tonda(cx, min(cy, 53), (8.2 - j * 0.62) * (0.35 + 0.65 * forza), ("navy", "slate_d", "slate") if j % 3 else ("slate_d", "slate", "grey"))
            colori[m & ~tutta] = c[m & ~tutta]
            tutta |= m
        bucata = tutta & ~((_dado(21 + int(t * 7)) < 0.10 + 0.25 * t) & (np.roll(tutta, -3, 1) ^ tutta | np.roll(tutta, 3, 0) ^ tutta))      # sfrangiata ai bordi
        _posa(nuvole, bucata, colori)
    return Image.fromarray(_sopra(nuvole, corpo) if quanto > 0.6 else _sopra(corpo, nuvole))


def porta(im, d, t):
    """Un taglio di luce si apre, lui ci entra di lato, e ne esce un passo piu' in la'."""
    f, (dx, dy) = np.array(im), AVANTI[d]
    i = int(round(t * 7))
    largo = (1.2, 6.5, 3.0, 0.8, 0.8, 6.5, 2.6, 0)[i]
    if i in (2, 3, 4):
        f[:] = 0
    elif i == 1:                                     # meta' e' gia' di la'
        f[(X - 32) * (dx or 1) > 0] = 0
    elif i == 5:
        f[(X - 32) * (dx or 1) < 0] = 0
    luce = _vuota()
    if largo:
        cx = 32 + (dx * 9 if i in (0,) else -dx * 7 if i == 6 else 0)
        q = np.abs(X - cx) / largo + (np.abs(Y - 33) / 21.5) ** 2.6
        _posa(luce, q <= 1, colore("purple"))
        _posa(luce, q <= 0.72, colore("pink"), False)
        _posa(luce, q <= 0.42, colore("white"), False)
        for k in range(5):                           # scintille lungo il bordo
            y = 14 + k * 9 + (i * 3) % 7
            _posa(luce, (np.abs(X - (cx + (largo + 3) * (1 if (k + i) % 2 else -1))) < 0.6) & (np.abs(Y - y) < 1.1), colore("pink"))
    return Image.fromarray(_sopra(f, luce) if i in (2, 3, 4) or (i == 0 and dx) else _sopra(luce, f))


def sdoppio(im, d, t):
    """Per un attimo sono in due, e nessuno dei due e' al posto giusto."""
    f = np.array(im)
    i = int(round(t * 7))
    if i in (0, 7):
        return im
    out = _vuota()
    lum = f[..., :3].astype(int).sum(-1)
    apri = (0, 4, 8, 11, 11, 8, 4, 0)[i]
    for segno, toni in ((-1, ("red_d", "red", "pink")), (1, ("rust", "orange", "yellow"))):
        c = np.zeros((64, 64, 3), np.uint8)
        c[:] = colore(toni[0])
        c[lum > 200] = colore(toni[1])
        c[lum > 480] = colore(toni[2])
        c[lum < 95] = INK
        s = np.zeros_like(out)
        s[..., :3], s[..., 3] = c, f[..., 3]
        out = _sopra(out, np.roll(s, segno * apri, 1))
    r = np.random.RandomState(40 + i)
    vero = f.copy()
    if i in (3, 4):
        vero[(np.arange(64) // 2 % 2 == i % 2)] = 0          # quello vero sfarfalla
    for _ in range(4):                                       # strisce fuori posto
        y, h = r.randint(12, 50), r.randint(2, 5)
        vero[y:y + h] = np.roll(vero[y:y + h], r.choice((-5, -3, 3, 5)), 1)
        out[y:y + h] = np.roll(out[y:y + h], r.choice((-4, 4)), 1)
    return Image.fromarray(_sopra(out, vero))


def sigillo(im, d, t):
    """Un cerchio di rune gli scorre sotto i piedi: scivola su quello."""
    s = _vuota()
    if 0 < t < 1:
        k = math.sin(math.pi * min(t * 1.15, 1))
        rx, ry, a = 7 + 15 * k, 3 + 6 * k, np.arctan2((Y - 53) * 2.4, X - 32)
        q = np.hypot((X - 32) / rx, (Y - 53) / ry)
        _posa(s, (q <= 1) & (q >= 1 - 3.0 / rx), colore("orange_d"))
        _posa(s, (q <= 0.62) & (q >= 0.62 - 2.0 / rx), colore("amber"), False)
        _posa(s, (q <= 1) & (q >= 0.62) & (np.cos(a * 6 + t * 8) > 0.93), colore("yellow"), False)
        _posa(s, (q <= 1) & (q >= 1 - 2.0 / rx) & (np.cos(a * 3 - t * 9) > 0.5), colore("yellow"), False)
    return Image.fromarray(_sopra(s, np.array(im)))


def artigli(im, d, t):
    """Il salto della bestia: tre graffi pallidi restano nell'aria dietro."""
    s, (dx, dy) = _vuota(), AVANTI[d]
    if 0.15 < t < 0.9:
        for j, (lungo, dopo) in enumerate(((13, 5), (19, 0), (11, 7))):      # curvi e di lunghezza diversa: graffi, non una forchetta
            L = lungo * math.sin(math.pi * t)
            tutto, col = np.zeros((64, 64), bool), np.zeros((64, 64, 3), np.uint8)
            for k in range(14):
                u = k / 13
                lato = (j - 1) * 7 + 6 * math.sin(u * 1.5) - 3
                m = np.hypot(X - (32 - dx * (11 + dopo + L * u) + (lato if dy else 0)), Y - (40 - dy * (9 + dopo + L * u) + (lato if dx else 0))) <= 1.7 * math.sin(math.pi * min(u + 0.12, 1)) ** 0.8
                col[m & ~tutto] = colore("white" if u < 0.55 else "cyan")
                tutto |= m
            _posa(s, tutto, col)
    return Image.fromarray(_sopra(s, np.array(im)))


def foglie(im, d, t):
    """Si chiude in una palla di foglie che rotola, e le perde per strada."""
    f, (dx, dy) = np.array(im), AVANTI[d]
    i = int(round(t * 7))
    out = f if i in (0, 1, 6, 7) else _vuota()
    s = _vuota()
    if i in (2, 3, 4, 5):
        cx, cy, r, giro = 32, 43 - (2 if i in (3, 4) else 0), 11.5, i * 1.15 * (dx or 1)
        m, c = _tonda(cx, cy, r, ("green_d", "green_m", "green"))
        _posa(s, m, c)
        for k in range(9):                           # le foglie a spirale, che girano con la palla
            a = giro + k * 2.4
            q = 3.2 + k * 0.95
            x, y = cx + math.cos(a) * q, cy + math.sin(a) * q
            u, w = (X - x) * math.cos(a + 0.8) + (Y - y) * math.sin(a + 0.8), -(X - x) * math.sin(a + 0.8) + (Y - y) * math.cos(a + 0.8)
            fo = (u / 3.4) ** 2 + (w / 1.7) ** 2 <= 1
            _posa(s, fo & m, colore(("teal_d", "green", "green_d")[k % 3]), False)
        for a, q, col in ((giro, 8.2, "red"), (giro + 0.4, 8.6, "red"), (giro + 3.2, 8.4, "brown"), (giro + 3.6, 8.0, "brown_d"), (giro + 1.7, 7.4, "skin_l")):
            _posa(s, np.hypot(X - (cx + math.cos(a) * q), Y - (cy + math.sin(a) * q)) <= 1.9, colore(col), False)      # sciarpa, coppola, una mano
    if 0 < i < 7:
        r = np.random.RandomState(9)
        for k in range(7):                           # foglie che restano indietro
            v = i / 7
            x = 32 - dx * (6 + k * 3.2 * v) + r.uniform(-12, 12) * (1.4 if dy else 0.5) * v
            y = 48 - r.uniform(0, 26) * v - dy * (4 + k * 2.6 * v)
            _posa(s, ((X - x) / 2.4) ** 2 + ((Y - y) / 1.3) ** 2 <= 1, colore(("green", "green_m", "amber")[k % 3]))
    return Image.fromarray(_sopra(s, out) if i in (6, 7, 0) else _sopra(out, s))


def molla(im, d, t):
    """Una molla d'ottone sotto le suole: si schiaccia, scatta, e l'ingranaggio continua a girare."""
    f = np.array(im)
    i = int(round(t * 7))
    s = _vuota()
    alt = (0, 3, 13, 15, 11, 6, 0, 0)[i]
    ys = np.nonzero(f[..., 3])[0]
    if alt and len(ys):
        cima = min(ys.max() + 1, 54 - 1)
        base, spire = 56, 2 if alt < 9 else 3
        cima = min(cima, base - 3)
        for k in range(spire * 2):
            y0, y1 = base - (base - cima) * k / (spire * 2), base - (base - cima) * (k + 1) / (spire * 2)
            x0, x1 = (26, 38) if k % 2 else (38, 26)
            u = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
            _posa(s, np.hypot(X - (x0 + u * (x1 - x0)), Y - (y0 + u * (y1 - y0))) <= 1.1, colore("amber" if k % 2 else "orange_d"))
        _posa(s, (np.abs(X - 32) <= 9) & (np.abs(Y - base) <= 1.1), colore("tan"))
    if 0 < i < 7:                                    # l'ingranaggio che gira dietro
        dx, dy = AVANTI[d]
        cx, cy = 32 - dx * 13 + (13 if dy else 0), 40
        a, r = np.arctan2(Y - cy, X - cx), np.hypot(X - cx, Y - cy)
        denti = 5.2 + 1.7 * (np.cos(a * 6 + i * 0.9) > 0.1)
        g = _vuota()
        _posa(g, (r <= denti) & (r >= 1.9), colore("amber"))
        _posa(g, (r <= 4.4) & (r >= 3.2), colore("orange_d"), False)
        s = _sopra(g, s)
    return Image.fromarray(_sopra(s, f))


_BALZO = dict(SCH, a_terra=False)
SCHIVATE = {
    "affondo": ("Affondo in avanti", V["affondo"]["chiavi"], None),
    "ombra": ("Passo d'ombra", V["ombra"]["chiavi"], None),
    "capriola": ("Capriola", V["capriola"]["chiavi"], None),
    "sigillo": ("Scivolata sul sigillo", V["scivolata"]["chiavi"], sigillo),
    "fumo": ("Scivola come fumo", [
        (0.0, dict(SCH, piega=14, gamba_l=(20, 4, 30), gamba_r=(-10, 4, 30), braccio_l=(-10, 16, 20), braccio_r=(-10, 16, 20))),
        (3 / 7, dict(SCH, piega=34, gamba_l=(50, 4, 110), gamba_r=(-20, 4, 110), braccio_l=(-50, 20, 10), braccio_r=(-50, 20, 10), avanti=3, vento=4)),
        (1.0, dict(SCH, piega=8, gamba_l=(12, 4, 14), gamba_r=(-8, 4, 10), braccio_l=(-6, 14, 18), braccio_r=(-6, 14, 18)))], fumo),
    "porta": ("Sparisce e ricompare", [
        (0.0, dict(SCH, piega=14, gamba_l=(30, 3, 20), gamba_r=(-22, 3, 10), braccio_l=(-20, 12, 20), braccio_r=(50, 6, 20), vento=1)),
        (1 / 7, dict(SCH, piega=22, gamba_l=(38, 3, 14), gamba_r=(-34, 3, 10), braccio_l=(-30, 12, 20), braccio_r=(80, 4, 6), avanti=2, vento=3)),
        (5 / 7, dict(SCH, piega=18, gamba_l=(34, 3, 24), gamba_r=(-28, 3, 14), braccio_l=(-24, 12, 20), braccio_r=(20, 10, 30), avanti=1, vento=3)),
        (1.0, dict(SCH, piega=6, gamba_l=(12, 4, 12), gamba_r=(-8, 4, 10), braccio_l=(-6, 14, 18), braccio_r=(-6, 14, 18)))], porta),
    "sdoppio": ("Si sdoppia e sfarfalla", [
        (0.0, dict(SCH, piega=12, gamba_l=(24, 4, 30), gamba_r=(-10, 4, 30), braccio_l=(-14, 20, 24), braccio_r=(-14, 20, 24))),
        (3 / 7, dict(SCH, piega=20, gira=30, inclina=10, gamba_l=(34, 6, 30), gamba_r=(-30, 6, 20), braccio_l=(40, 50, 20), braccio_r=(-40, 40, 20), avanti=2, vento=3)),
        (4 / 7, dict(SCH, piega=20, gira=-30, inclina=-10, gamba_l=(-30, 6, 20), gamba_r=(34, 6, 30), braccio_l=(-40, 40, 20), braccio_r=(40, 50, 20), avanti=3, vento=3)),
        (1.0, dict(SCH, piega=8, gamba_l=(12, 4, 12), gamba_r=(-8, 4, 10), braccio_l=(-6, 14, 18), braccio_r=(-6, 14, 18)))], sdoppio),
    "balzo": ("Salto da bestia", [
        (0.0, dict(SCH, piega=62, gamba_l=(88, 10, 138), gamba_r=(80, 10, 138), braccio_l=(44, 16, 4), braccio_r=(50, 16, 4))),
        (1 / 7, dict(SCH, piega=70, gamba_l=(40, 8, 60), gamba_r=(30, 8, 60), braccio_l=(100, 12, 6), braccio_r=(108, 12, 6), avanti=2)),
        (2 / 7, dict(_BALZO, piega=84, gamba_l=(-62, 8, 24), gamba_r=(-74, 8, 10), braccio_l=(166, 12, 0), braccio_r=(150, 12, 6), avanti=2, bob=5, vento=4)),
        (4 / 7, dict(_BALZO, piega=88, gamba_l=(-52, 8, 50), gamba_r=(-66, 8, 30), braccio_l=(150, 14, 4), braccio_r=(160, 14, 0), avanti=2, bob=6, vento=4)),
        (5 / 7, dict(SCH, piega=74, gamba_l=(60, 10, 110), gamba_r=(46, 10, 110), braccio_l=(74, 14, 4), braccio_r=(66, 14, 6), avanti=3, vento=2)),
        (1.0, dict(SCH, piega=26, gamba_l=(50, 8, 80), gamba_r=(34, 8, 80), braccio_l=(30, 22, 40), braccio_r=(24, 22, 40), avanti=2))], artigli),
    "foglie": ("Rotolata tra le foglie", [
        (0.0, dict(SCH, piega=30, gamba_l=(50, 6, 90), gamba_r=(40, 6, 90), braccio_l=(40, 14, 40), braccio_r=(40, 14, 40))),
        (1 / 7, dict(SCH, piega=54, gamba_l=(70, 6, 130), gamba_r=(60, 6, 130), braccio_l=(70, 8, 90), braccio_r=(70, 8, 90), avanti=1)),
        (6 / 7, dict(SCH, piega=36, gamba_l=(66, 6, 118), gamba_r=(56, 6, 118), braccio_l=(50, 20, 40), braccio_r=(50, 20, 40), avanti=2)),
        (1.0, dict(SCH, piega=10, gamba_l=(20, 6, 30), gamba_r=(10, 6, 30), braccio_l=(10, 16, 20), braccio_r=(10, 16, 20)))], foglie),
    "molla": ("Scatto a molla", [
        (0.0, dict(SCH, piega=26, gamba_l=(64, 6, 118), gamba_r=(58, 6, 118), braccio_l=(-30, 18, 20), braccio_r=(-30, 18, 20))),
        (1 / 7, dict(SCH, piega=34, gamba_l=(80, 6, 146), gamba_r=(74, 6, 146), braccio_l=(-46, 18, 14), braccio_r=(-46, 18, 14))),
        (2 / 7, dict(SCH, a_terra=False, bob=9, piega=20, gamba_l=(4, 4, 6), gamba_r=(-14, 4, 6), braccio_l=(120, 16, 10), braccio_r=(-50, 20, 10), vento=2)),
        (3 / 7, dict(SCH, a_terra=False, bob=10, piega=26, gamba_l=(46, 4, 70), gamba_r=(-26, 4, 20), braccio_l=(110, 16, 20), braccio_r=(-60, 20, 10), avanti=1, vento=4)),
        (5 / 7, dict(SCH, a_terra=False, bob=4, piega=22, gamba_l=(40, 4, 50), gamba_r=(-10, 4, 30), braccio_l=(60, 20, 20), braccio_r=(-30, 20, 20), avanti=1, vento=3)),
        (6 / 7, dict(SCH, piega=24, gamba_l=(56, 6, 100), gamba_r=(44, 6, 100), braccio_l=(10, 22, 30), braccio_r=(-10, 22, 30))),
        (1.0, dict(SCH, piega=8, gamba_l=(14, 4, 14), gamba_r=(-8, 4, 10), braccio_l=(-6, 14, 18), braccio_r=(-6, 14, 18)))], molla),
}
