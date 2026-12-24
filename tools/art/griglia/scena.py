"""Le cose che raccontano i luoghi (US-8C13), a griglia, 64 px per casella: le bancarelle del mercato, il piedistallo rotto della
piazza, le navi sullo scalo, i resti del campo di battaglia. Ogni funzione rende (immagine, ancora x, ancora y); quelle piatte
(sangue, crateri, tracce) hanno l'ancora in alto, cosi' chi ci cammina sopra le copre. Le posa edifici_mondo.py da
data/world/scene.json."""
import numpy as np

from .case import K, SCURO, Casa
from .citta import MESTIERI
from .figure import _libera as L
from .pixel import Rampa, colore, segmento

PIATTI = set()
MARGINE = 26


def _d(larg, alto, seme):
    return Casa(larg, 1, muro=alto, sopra=0, seme=seme)


def piatto(f):
    PIATTI.add(f.__name__)
    return f


# --- la piazza -------------------------------------------------------------------------------------------------------
def _bancarella(mestiere, t1, t2, seme):
    """Un banco del mercato: quattro pali, il telo a strisce, la merce in vista e l'insegnina."""
    ins, tinta, (merce, colori) = MESTIERI[mestiere]
    d = _d(2, 84, seme)
    b = d.terra_y
    r = np.random.RandomState(seme)
    for x in (d.x0 + 8, d.x1 - 8):
        segmento(d.t, (x, b - 6), (x, b - 78), 2.2, 2.0, K["legno"], f"dietro{x}")
    d.rett(d.x0 + 6, b - 62, 116, 42, colore("brown_dd"), "fondo", separa=True)
    for i in range(9):                                 # la merce appesa dietro
        x = d.x0 + 16 + i * 12
        if merce in ("pagnotta", "prosciutto", "scarpa", "cappello", "pesce"):
            segmento(d.t, (x, b - 55), (x, b - 46), 2.4, 3.6, Rampa(*(colori[i % len(colori)],) * 3), f"app{i}")
    for f, (y, n, s) in enumerate(((b - 34, 9, 0.9), (b - 24, 8, 1.15))):      # le cassette in due file
        d.assi(d.qua(d.x0 + 2 - f * 3, y, 124 + f * 6, 11), K["legno_c"], f"cassetta{f}", largo=8, vert=False)
        for i in range(n):
            x = d.x0 + 10 + i * (112 / (n - 1)) - f * 1
            c = colori[(i + f) % len(colori)]
            k = Rampa(SCURO.get(c, c), c, "white" if c in ("grey_l", "cream", "yellow") else c)
            g = f"m{f}{i}"
            if merce in ("fiala", "tondo", "ruota", "fiore"):
                L.punto(d.t, x, y - 3 * s, 5 * s, k, g)
                if merce == "fiore":
                    L.punto(d.t, x, y - 3 * s, 1.8, None, g, "yellow", separa=False)
                elif merce == "fiala":
                    segmento(d.t, (x, y - 8 * s), (x, y - 12 * s), 1.5, 1.8, K["bianco"], g + "c")
            elif merce in ("lama", "candela", "chiave"):
                segmento(d.t, (x, y + 1), (x + (i % 3) - 1, y - 14 * s), 1.8, 1.0, k, g)
                L.punto(d.t, x, y - 1, 2.0, K["ottone"], g + "e")
            elif merce in ("rotolo", "libro"):
                d.rett(int(x - 5 * s), int(y - 9 * s), int(9 * s), int(10 * s), colore(c), g, separa=True)
                d.rett(int(x - 5 * s), int(y - 9 * s), int(9 * s), 2, colore("cream"), g, separa=False)
            else:
                segmento(d.t, (x - 3 * s, y - 3 * s), (x + 3 * s, y - 3.6 * s), 4 * s, 3 * s, k, g)
                L.riga(d.t, (x - 2, y - 5 * s), (x + 1, y - 5.4 * s), 0.7, "cream", g)
    telo = d.uno_seme(r, (K["verde"], K["blu"], K["cotto"], K["viola"])) if hasattr(d, "uno_seme") else (K["verde"], K["blu"], K["cotto"], K["viola"])[r.randint(4)]
    L.pezza(d.t, [(d.x0 - 2, b - 14), (d.x1 + 2, b - 14), (d.x1, b), (d.x0, b)], telo, "gonna")
    for i in range(1, 8):
        L.riga(d.t, (d.x0 + i * 16, b - 12), (d.x0 + i * 16 + (i % 2) * 2 - 1, b - 1), 0.6, "ink", "gonna")
    for i in range(9):                                 # il telo a strisce, a due falde
        a, z = d.x0 - 8 + i * 16, d.x0 + 8 + i * 16
        k = t1 if i % 2 else t2
        L.pezza(d.t, [(a + 4, b - 100), (z + (4 if i < 8 else -4), b - 100), (z, b - 78), (a, b - 78)], k, f"telo{i}")
        L.pezza(d.t, [(a, b - 79), (z, b - 79), (z, b - 70), ((a + z) / 2, b - 64), (a, b - 70)], k, f"telof{i}")
    w = max(len(q) for q in ins) * 2 + 8
    x = d.cx - w // 2
    d.rett(x, b - 98, w, len(ins) * 2 + 7, K["calce"].toni[2], "insegna", separa=True)
    d.foto(ins, x + 4, b - 95, {"#": tinta}, "insegna", k=2, separa=False)
    return d


def _bancarelle():
    tinte = {"pane": (K["ottone"], K["calce"]), "pesce": (K["azzurro"], K["calce"]), "fiala": (K["viola"], K["ottone"]), "stoffa": (K["rosso"], K["calce"]), "fiore": (K["erba"], K["calce"]), "formaggio": (K["cotto"], K["ottone"]),
             "libro": (K["blu"], K["calce"]), "carne": (K["rosso"], K["bianco"]), "candela": (K["nero"], K["ottone"]), "spada": (K["ferro"], K["rosso"])}
    out = {}
    for i, (m, (a, b)) in enumerate(tinte.items()):
        def f(m=m, a=a, b=b, i=i):
            return _bancarella(m, a, b, 500 + i)
        f.__name__ = "bancarella_" + m
        out[f.__name__] = (f, (2, 1), True)
    return out


def piedistallo():
    """La statua su cui tutti prendevano le misure si ruppe in cento pezzi in questa piazza: sul piedistallo sono rimasti i piedi."""
    d = _d(3, 60, 520)
    b, cx = d.terra_y, d.cx
    for i, (w, h) in enumerate(((92, 12), (76, 12), (60, 12))):
        d.muro(d.qua(cx - w // 2 * 1 - 0, b - 12 * (i + 1), w, h), K["pietra_c"], f"grad{i}", bw=19, bh=12, varia=0.2)
        d.rett(cx - w // 2, b - 12 * (i + 1), w, 2, colore("white"), f"grad{i}", separa=False)
    d.muro(d.qua(cx - 24, b - 72, 48, 38), Rampa("grey", "grey_l", "white"), "dado", bw=24, bh=19, varia=0.2)
    d.rett(cx - 28, b - 76, 56, 7, K["bianco"].toni[2], "cimasa", separa=True)
    d.rett(cx - 14, b - 62, 28, 14, K["ottone"].toni[1], "targa", separa=True)
    for i in range(3):
        d.rett(cx - 11, b - 59 + i * 4, 22 - i * 5, 1, colore("brown_d"), "targa", separa=False)
    for e in (-1, 1):                                  # i piedi di marmo, rotti alla caviglia, saldati d'oro
        segmento(d.t, (cx + e * 9 - 3, b - 79), (cx + e * 9 + 6, b - 79), 4.4, 3.2, K["bianco"], f"piede{e}")
        segmento(d.t, (cx + e * 9 - 3, b - 82), (cx + e * 9 - 3, b - 92 - 3 * (e > 0)), 4.6, 4.2, K["bianco"], f"piede{e}", uniti=(f"piede{e}",))
        L.riga(d.t, (cx + e * 9 - 7, b - 86), (cx + e * 9 + 1, b - 84), 0.8, "amber", f"piede{e}")
    r = np.random.RandomState(9)
    for i in range(15):                                # i pezzi attorno
        x, y = cx + (r.rand() - 0.5) * 168, b - r.rand() * 10
        s = 3 + r.rand() * 4
        L.pezza(d.t, [(x - s, y), (x - s * 0.3, y - s * 1.2), (x + s, y - s * 0.5), (x + s * 0.6, y + s * 0.4)], K["bianco"], f"pz{i}")
    L.punto(d.t, cx - 58, b - 8, 8, K["bianco"], "testa")      # mezza testa: un occhio che guarda ancora
    L.riga(d.t, (cx - 62, b - 9), (cx - 58, b - 9), 0.8, "slate", "testa")
    L.riga(d.t, (cx - 64, b - 14), (cx - 54, b - 13), 1.2, "grey", "testa")
    return d


def fontana():
    """La fontana della piazza: due vasche e quattro bocche, coi gettoni sul fondo."""
    d = _d(3, 50, 521)
    b, cx = d.terra_y, d.cx
    d.posa(d.ell(cx, b - 22, 88, 26), d._tre(K["pietra_c"], d.Y > b - 12, d.Y < b - 38), "vasca")
    d.posa(d.ell(cx, b - 25, 78, 20), d._tre(K["azzurro"], (d.X // 6 + d.Y // 3) % 5 == 0, (d.X // 7 + d.Y // 2) % 7 == 0), "acqua")
    d.muro(d.ell(cx, b - 22, 88, 26) & (d.Y > b - 22) & ~d.ell(cx, b - 30, 88, 26), K["pietra_c"], "bordo", bw=22, bh=8, varia=0.3, uniti=("vasca",))
    segmento(d.t, (cx, b - 24), (cx, b - 58), 7, 5, K["pietra_c"], "fusto")
    d.posa(d.ell(cx, b - 58, 36, 10), d._tre(K["pietra_c"], d.Y > b - 54, d.Y < b - 64), "vaschetta")
    d.posa(d.ell(cx, b - 60, 30, 6), d._tre(K["azzurro"], (d.X // 5) % 3 == 0, (d.X // 5) % 4 == 1), "acqua2", separa=False)
    for i in range(5):                                 # gli zampilli
        for e in (-1, 1):
            t = np.linspace(0, 1, 9)
            pts = [(cx + e * (8 + i * 7) * q, b - 72 - 14 * np.sin(q * np.pi) * (1 - i * 0.12) + 40 * q * q * (0.3 + i * 0.12)) for q in t]
            for p, q in zip(pts, pts[1:]):
                segmento(d.t, p, q, 1.1, 1.0, K["acqua"] if False else Rampa("blue", "cyan", "white"), f"zam{i}{e}", separa=False)
    L.punto(d.t, cx, b - 74, 6, K["ottone"], "pesce")
    for i in range(9):
        q = (cx - 60 + i * 15, b - 24 + (i * 5 % 9))
        L.riga(d.t, q, q, 0.9, "yellow", "gettoni")
    return d


def carretto():
    """Un carretto di zucche e cavoli, con le stanghe per terra."""
    d = _d(2, 44, 522)
    b = d.terra_y
    segmento(d.t, (d.x0 + 4, b - 20), (d.x0 - 16, b - 2), 1.8, 1.6, K["legno"], "stanga")
    d.assi(d.poli((d.x0 + 2, b - 36), (d.x1 - 8, b - 36), (d.x1 - 14, b - 16), (d.x0 + 8, b - 16)), K["legno_c"], "cassone", largo=7, vert=False)
    for i in range(7):
        k = Rampa("rust", "orange", "amber") if i % 2 else K["foglia"]
        L.punto(d.t, d.x0 + 14 + i * 15, b - 40 - (i % 3) * 3, 9, k, f"v{i}")
    for i in range(3):
        L.punto(d.t, d.x0 + 30 + i * 24, b - 52, 8, K["foglia"] if i % 2 else Rampa("rust", "orange", "amber"), f"w{i}")
    for x in (d.x0 + 34, d.x1 - 34):
        for i in range(16):
            a = i * np.pi / 8
            L.punto(d.t, x + np.cos(a) * 13, b - 13 + np.sin(a) * 13, 2.2, K["legno"], f"ruota{x}", uniti=(f"ruota{x}",))
        for i in range(4):
            a = i * np.pi / 4
            L.riga(d.t, (x - np.cos(a) * 12, b - 13 - np.sin(a) * 12), (x + np.cos(a) * 12, b - 13 + np.sin(a) * 12), 1.0, "brown", f"ruota{x}")
        L.punto(d.t, x, b - 13, 3, K["ferro"], f"mozzo{x}")
    return d


def lampione():
    d = _d(1, 96, 523)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x - 8, b - 1), (x + 8, b - 1), 3, 3, K["nero"], "base")
    segmento(d.t, (x, b - 2), (x, b - 78), 3.0, 2.0, K["nero"], "palo")
    for y in (b - 24, b - 60):
        d.rett(x - 4, y, 8, 3, K["nero"].toni[2], "anelli", separa=False)
    for e in (-1, 1):
        segmento(d.t, (x, b - 74), (x + e * 13, b - 80), 1.4, 1.2, K["nero"], f"br{e}")
        d.lanterna(x + e * 14, b - 68, 0.8, nome=f"pic{e}")
    d.lanterna(x, b - 90, 1.3, nome="lume")
    return d


# --- il cantiere --------------------------------------------------------------------------------------------------------
def nave_scheletro():
    """Una nave appena impostata: la chiglia sui ceppi, le costole di legno chiaro, il primo fasciame, il ponteggio."""
    d = _d(6, 130, 530)
    b = d.terra_y
    x0, x1 = d.x0 + 6, d.x1 - 6
    for x in (x0 + 26, d.cx - 40, d.cx + 60, x1 - 40):   # il ponteggio dietro
        segmento(d.t, (x, b - 4), (x, b - 128), 2.6, 2.4, K["legno"], f"pd{x}")
    for y in (b - 118, b - 74):
        d.assi(d.qua(x0 + 12, y, x1 - x0 - 30, 7), K["legno_c"], f"pass{y}", largo=12)
    chiglia = lambda t: (x0 + 20 + (x1 - x0 - 40) * t, b - 22 - 34 * max(0, t - 0.82) ** 1.3 * 12 - 20 * max(0, 0.1 - t) * 5)
    n = 17
    for i in range(n):                                 # le costole
        t = 0.05 + i / (n - 1) * 0.9
        cx, cy = chiglia(t)
        h = 82 + 26 * (2 * t - 1) ** 2
        w = 12 * np.sqrt(max(0.05, 1 - (2 * t - 1) ** 2))
        pt = [(cx + w * np.sin(q * np.pi * 0.62) - w * 0.2, cy - h * q) for q in np.linspace(0, 1, 9)]
        for p, q in zip(pt, pt[1:]):
            segmento(d.t, p, q, 3.0, 2.8, Rampa("brown", "tan", "cream"), f"costa{i}", uniti=(f"costa{i}",))
    for j in range(4):                                 # il primo fasciame, dalla chiglia in su
        fino = 0.98 - j * 0.12
        pts = [(chiglia(t)[0] + 4, chiglia(t)[1] - 8 - j * 11) for t in np.linspace(0.04, fino, 24)]
        for p, q in zip(pts, pts[1:]):
            segmento(d.t, p, q, 5.4, 5.4, Rampa("brown_d", "orange_d", "tan") if j % 2 else K["legno_c"], f"fascia{j}", uniti=(f"fascia{j}",))
    pts = [chiglia(t) for t in np.linspace(0, 1, 26)]
    for p, q in zip(pts, pts[1:]):
        segmento(d.t, p, q, 6, 6, K["legno"], "chiglia", uniti=("chiglia",))
    segmento(d.t, chiglia(1.0), (chiglia(1.0)[0] + 20, b - 132), 5, 3.4, K["legno"], "ruota_prua", uniti=("chiglia",))
    for i in range(6):                                 # i ceppi e i puntelli
        x = x0 + 44 + i * 50
        d.rett(x - 9, b - 15, 18, 15, K["legno"].toni[1], f"ceppo{i}", separa=True)
        segmento(d.t, (x + 20, b), (x + 6, b - 44), 2.2, 2.0, K["legno_c"], f"puntello{i}")
    d.scala(x0 + 4, b, x0 + 14, b - 74, larga=10)
    for i in range(3):
        segmento(d.t, (x1 - 58 + i * 7, b - 2 - i * 5), (x1 - 8 + i * 7, b - 4 - i * 5), 3.4, 3.4, Rampa("brown", "tan", "cream"), f"tavola{i}")
    return d


def nave_scalo():
    """Una nave quasi pronta sullo scalo: lo scafo dipinto di verde e rosso, la polena, l'albero maestro con la bandiera, il
    secchio di pece che fuma. Sulla poppa manca ancora il nome."""
    d = _d(6, 210, 531)
    b = d.terra_y
    x0, x1 = d.x0 + 4, d.x1 - 10
    for i, x in enumerate((d.cx - 66, d.cx + 58)):       # gli alberi
        h = 208 if i else 176
        segmento(d.t, (x, b - 70), (x, b - h), 4.4, 2.4, K["legno_c"], f"albero{i}")
        segmento(d.t, (x - 42, b - h + 34), (x + 42, b - h + 34), 2.4, 2.4, K["legno"], f"pennone{i}")
        segmento(d.t, (x - 38, b - h + 38), (x + 38, b - h + 38), 4.6, 4.6, K["tela"], f"vela{i}")
        for e in (-1, 1):
            L.riga(d.t, (x, b - h + 4), (x + e * 52, b - 82), 0.6, "brown_d", f"sartia{i}{e}")
    L.pezza(d.t, [(d.cx + 58, b - 212), (d.cx + 88, b - 206), (d.cx + 82, b - 200), (d.cx + 90, b - 192), (d.cx + 58, b - 196)], K["blu"], "bandiera")
    bordo = [(x0 + 6, b - 104), (x0 + 60, b - 92), (d.cx - 20, b - 80), (d.cx + 70, b - 82), (x1 - 34, b - 96), (x1 + 4, b - 116)]
    scafo = bordo + [(x1 - 14, b - 74), (x1 - 40, b - 34), (x1 - 74, b - 16), (x0 + 54, b - 16), (x0 + 24, b - 38), (x0 + 10, b - 72)]
    m = d.poli(*scafo)
    alt = b - d.Y
    curva = alt + 14 * ((d.X - d.cx) / 190.0) ** 2 * -1
    d.posa(m, d._tre(K["cotto"], curva.astype(int) % 9 == 0, curva.astype(int) % 9 == 1), "scafo")
    d.posa(m & (curva > 34), d._tre(K["verde"], curva.astype(int) % 9 == 0, curva.astype(int) % 9 == 1), "scafo", separa=False)
    d.posa(m & (curva > 62) & (curva < 72), d._tre(K["ottone"], curva < 64, curva > 69), "scafo", separa=False)
    d.ombra(m & (d.X > x1 - 70 + (b - d.Y) * 0.3))
    for p, q in zip(bordo, bordo[1:]):
        segmento(d.t, p, q, 4, 4, K["legno_c"], "murata", uniti=("murata",))
    for i in range(6):                                 # i portelli
        x = x0 + 66 + i * 40
        d.rett(int(x), b - 62, 15, 13, K["ottone"].toni[1], f"port{i}", separa=True)
        d.rett(int(x) + 2, b - 60, 11, 9, colore("ink"), f"port{i}", separa=False)
    segmento(d.t, (x1 + 2, b - 112), (x1 + 30, b - 130), 3.4, 1.8, K["legno_c"], "bompresso")
    segmento(d.t, (x1 - 2, b - 104), (x1 + 10, b - 92), 4.4, 2.6, K["ottone"], "polena")
    L.punto(d.t, x1 + 12, b - 97, 4.2, K["ottone"], "polena", uniti=("polena",))
    d.muro(d.poli((x0 + 2, b - 126), (x0 + 48, b - 116), (x0 + 50, b - 90), (x0 + 8, b - 98)), K["legno_c"], "castello", bw=14, bh=9)
    for i in range(3):
        d.fin(x0 + 10 + i * 13, b - 114 + i * 2, 8, 9, luce=1, croce=False, telaio=K["ottone"])
    d.rett(x0 + 16, b - 86, 40, 9, K["legno"].toni[1], "targa_vuota", separa=True)
    for i in range(7):                                 # l'invasatura e i puntelli
        x = x0 + 40 + i * 44
        segmento(d.t, (x - 16 + i * 2, b), (x, b - 38), 2.8, 2.4, K["legno_c"], f"punt{i}")
        d.rett(int(x) - 12, b - 12, 24, 12, K["legno"].toni[1], f"cep{i}", separa=True)
    px = x1 - 2                                        # la pece che bolle
    segmento(d.t, (px - 7, b - 9), (px + 7, b - 9), 7, 7, K["nero"], "paiolo")
    d.posa(d.qua(px - 9, b - 4, 18, 5), d._tre(K["brace"], (d.X + d.Y) % 3 == 0, (d.X * 2 + d.Y) % 5 == 0), "fuoco")
    for i in range(3):
        L.punto(d.t, px + 2 + i * 4, b - 24 - i * 9, 4 + i * 1.5, K["grigio"], f"fu{i}")
    return d


def gru():
    """La gru del cantiere, a ruota: dentro la ruota ci cammina un uomo."""
    d = _d(3, 170, 532)
    b, cx = d.terra_y, d.cx
    for e in (-1, 1):
        segmento(d.t, (cx + e * 34, b), (cx + e * 6, b - 120), 4, 3.4, K["legno"], f"gamba{e}")
    segmento(d.t, (cx - 28, b - 24), (cx + 28, b - 24), 3, 3, K["legno_c"], "traversa")
    segmento(d.t, (cx - 6, b - 118), (cx + 84, b - 176), 4.4, 3, K["legno_c"], "braccio")
    segmento(d.t, (cx + 4, b - 84), (cx + 44, b - 148), 2.6, 2.4, K["legno"], "saetta")
    for i in range(24):
        a = i * np.pi / 12
        L.punto(d.t, cx + np.cos(a) * 28, b - 62 + np.sin(a) * 28, 3, K["legno_c"], "ruota", uniti=("ruota",))
    for i in range(6):
        a = i * np.pi / 6
        L.riga(d.t, (cx - np.cos(a) * 27, b - 62 - np.sin(a) * 27), (cx + np.cos(a) * 27, b - 62 + np.sin(a) * 27), 0.8, "brown_d", "ruota")
    segmento(d.t, (cx - 2, b - 48), (cx + 2, b - 60), 4, 3.6, K["blu"], "omino")
    L.punto(d.t, cx + 4, b - 67, 4, K["tela"], "omino_t")
    for e in (-3, 5):
        segmento(d.t, (cx - 1, b - 46), (cx + e, b - 38), 1.8, 1.6, K["legno"], f"omino{e}")
    L.riga(d.t, (cx + 82, b - 174), (cx + 82, b - 70), 0.8, "ink", "fune")
    for i in range(3):
        segmento(d.t, (cx + 58, b - 58 - i * 6), (cx + 106, b - 60 - i * 6), 3, 3, Rampa("brown", "tan", "cream"), f"carico{i}")
    for e in (-18, 18):
        L.riga(d.t, (cx + 82, b - 88), (cx + 82 + e, b - 72), 0.7, "ink", "fune")
    return d


def catasta():
    """Assi, un cavalletto con la sega, il barile dei chiodi."""
    d = _d(2, 40, 533)
    b = d.terra_y
    for r in range(4):
        for c in range(3):
            d.rett(d.x0 + 2 + c * 19 + r * 3, b - 8 - r * 8, 18, 8, Rampa("brown", "tan", "cream").toni[(r + c) % 3], f"a{r}{c}", separa=True)
    for e in (0, 34):
        for q in (-1, 1):
            segmento(d.t, (d.x1 - 44 + e, b - 24), (d.x1 - 44 + e + q * 7, b), 1.8, 1.8, K["legno"], f"cav{e}{q}")
    segmento(d.t, (d.x1 - 54, b - 27), (d.x1, b - 27), 3.4, 3.4, K["legno_c"], "trave")
    L.pezza(d.t, [(d.x1 - 34, b - 44), (d.x1 - 8, b - 30), (d.x1 - 12, b - 26), (d.x1 - 37, b - 38)], K["ferro"], "sega")
    L.punto(d.t, d.x1 - 36, b - 44, 4, K["legno"], "impugnatura")
    return d


# --- il campo di battaglia ---------------------------------------------------------------------------------------------
_RUG = Rampa("brown_d", "rust", "orange_d")


def spada_piantata():
    d = _d(1, 50, 540)
    b, x = d.terra_y, d.cx
    L.pezza(d.t, [(x - 10, b + 1), (x - 4, b - 4), (x + 6, b - 5), (x + 11, b + 1)], K["terra_c"], "zolla")
    segmento(d.t, (x - 2, b - 3), (x + 5, b - 40), 2.6, 2.4, K["ferro"], "lama")
    segmento(d.t, (x - 4, b - 41), (x + 14, b - 37), 1.8, 1.8, _RUG, "guardia")
    segmento(d.t, (x + 5, b - 41), (x + 7, b - 52), 1.8, 1.8, K["cuoio"] if "cuoio" in K else K["legno"], "elsa")
    L.punto(d.t, x + 7, b - 54, 2.6, _RUG, "pomo")
    L.pezza(d.t, [(x + 7, b - 48), (x + 20, b - 44), (x + 17, b - 38), (x + 22, b - 30), (x + 8, b - 36)], K["mattone"], "straccio")
    return d


def lance():
    """Un fascio di lance e un elmo appeso sopra: qualcuno e' tornato a mettere un segno."""
    d = _d(1, 80, 541)
    b, x = d.terra_y, d.cx
    for i, (a, h) in enumerate(((-13, 78), (0, 86), (12, 74))):
        segmento(d.t, (x + a * 0.8, b), (x - a * 0.5, b - h), 1.6, 1.4, K["legno"], f"asta{i}")
        segmento(d.t, (x - a * 0.5, b - h), (x - a * 0.62, b - h - 13), 2.8, 0.6, K["ferro"], f"punta{i}")
    segmento(d.t, (x - 5, b - 46), (x + 5, b - 46), 2, 2, K["tela"], "corda")
    d.posa(d.ell(x + 1, b - 52, 9, 11) & (d.Y < b - 48), d._tre(_RUG, d.X > x + 5, d.X < x - 3), "elmo")
    d.rett(x - 10, b - 50, 22, 4, _RUG.toni[1], "elmo_t", separa=True)
    return d


def stendardo_strappato():
    d = _d(1, 110, 542)
    b, x = d.terra_y, d.cx - 6
    segmento(d.t, (x - 2, b), (x + 6, b - 116), 2.4, 1.8, K["legno"], "asta")
    segmento(d.t, (x - 6, b - 108), (x + 34, b - 112), 1.8, 1.6, K["legno"], "traversa")
    L.pezza(d.t, [(x - 3, b - 106), (x + 32, b - 110), (x + 30, b - 74), (x + 22, b - 82), (x + 18, b - 58), (x + 11, b - 72), (x + 4, b - 52), (x - 1, b - 70)], K["mattone"], "drappo")
    d.posa(d.ell(x + 15, b - 92, 7, 7) & ~d.ell(x + 18, b - 94, 6, 6), d._tre(K["ottone"], d.X < 0, d.X > 0), "stemma", separa=False)
    for q in ((x + 24, b - 96), (x + 6, b - 78)):
        L.punto(d.t, *q, 2.6, None, "drappo", "ink", separa=False)
    return d


def scheletro_soldato():
    """Un soldato seduto contro il suo scudo, da allora."""
    d = _d(1, 40, 543)
    b, x = d.terra_y, d.cx
    osso = K["carta"]
    L.punto(d.t, x + 9, b - 16, 15, _RUG, "scudo")
    L.punto(d.t, x + 9, b - 16, 4, K["ferro"], "umbone")
    segmento(d.t, (x - 2, b - 5), (x + 2, b - 24), 3, 2.6, osso, "spina")
    for i in range(4):
        segmento(d.t, (x - 7, b - 12 - i * 4), (x + 7, b - 13 - i * 4), 1.0, 1.0, osso, f"costola{i}")
    for q, z in (((x - 3, b - 5), (x - 17, b - 9)), ((x - 17, b - 9), (x - 25, b))):
        segmento(d.t, q, z, 1.8, 1.5, osso, "gamba", uniti=("gamba",))
    segmento(d.t, (x - 1, b - 4), (x - 20, b - 1), 1.8, 1.5, osso, "gamba2")
    segmento(d.t, (x + 5, b - 23), (x - 8, b - 14), 1.4, 1.3, osso, "braccio")
    L.punto(d.t, x + 1, b - 32, 6.4, osso, "teschio")
    for e in (-2.4, 1.6):
        L.riga(d.t, (x + e, b - 32), (x + e, b - 31.4), 1.3, "ink", "teschio")
    d.posa(d.ell(x + 1, b - 34, 8.4, 9) & (d.Y < b - 35), d._tre(K["ferro"], d.X > x + 4, d.X < x - 3), "elmo")
    segmento(d.t, (x - 26, b - 3), (x - 6, b - 8), 1.4, 0.8, K["ferro"], "spada")
    return d


def carro_rovesciato():
    d = _d(3, 60, 544)
    b = d.terra_y
    d.assi(d.poli((d.x0 + 14, b), (d.x0 + 36, b - 52), (d.x1 - 30, b - 60), (d.x1 - 12, b - 6)), K["legno"], "fondo", largo=11)
    d.ombra(d.poli((d.x0 + 14, b), (d.x0 + 24, b - 24), (d.x1 - 18, b - 28), (d.x1 - 12, b - 6)))
    for x, y, r in ((d.x0 + 52, b - 62, 21), (d.x1 - 34, b - 22, 21)):
        for i in range(20):
            if (i, x) in ((3, d.x0 + 52), (4, d.x0 + 52)):
                continue
            a = i * np.pi / 10
            L.punto(d.t, x + np.cos(a) * r, y + np.sin(a) * r, 2.6, K["legno_c"], f"r{x}", uniti=(f"r{x}",))
        for i in range(4):
            a = i * np.pi / 4 + 0.2
            L.riga(d.t, (x - np.cos(a) * r, y - np.sin(a) * r), (x + np.cos(a) * r * (0.3 if i == 1 else 1), y + np.sin(a) * r * (0.3 if i == 1 else 1)), 1.2, "brown", f"r{x}")
        L.punto(d.t, x, y, 4, K["ferro"], f"m{x}")
    for i in range(5):                                 # le frecce che lo hanno fermato
        q = (d.x0 + 56 + i * 17, b - 26 - (i * 7 % 17))
        segmento(d.t, q, (q[0] - 10, q[1] - 20), 0.9, 0.9, K["legno_c"], f"fr{i}")
        L.pezza(d.t, [(q[0] - 8, q[1] - 18), (q[0] - 13, q[1] - 19), (q[0] - 13, q[1] - 26), (q[0] - 9, q[1] - 23)], K["bianco"], f"pen{i}")
    d.barile(d.x0 + 12, b + 2, 0.8, nome="barile")
    L.pezza(d.t, [(d.x1 - 26, b - 2), (d.x1 + 6, b - 8), (d.x1 + 12, b + 1), (d.x1 - 14, b + 4)], K["tela"], "telo")
    return d


def cannone_rotto():
    d = _d(2, 40, 545)
    b = d.terra_y
    segmento(d.t, (d.x0 + 22, b - 16), (d.x1 - 22, b - 32), 11, 8, K["nero"], "canna", tappi=False)
    L.punto(d.t, d.x0 + 20, b - 15, 11, K["nero"], "culatta", uniti=("canna",))
    segmento(d.t, (d.x1 - 26, b - 31), (d.x1 - 20, b - 33), 10, 10, K["nero"], "bocca", tappi=False)
    L.punto(d.t, d.x1 - 18, b - 33, 5.4, None, "anima", "ink")
    for i in range(18):
        a = i * np.pi / 9
        L.punto(d.t, d.x0 + 50 + np.cos(a) * 16, b - 14 + np.sin(a) * 15, 2.6, K["legno"], "ruota", uniti=("ruota",))
    for i in range(4):
        a = i * np.pi / 4
        L.riga(d.t, (d.x0 + 50 - np.cos(a) * 15, b - 14 - np.sin(a) * 14), (d.x0 + 50 + np.cos(a) * 15, b - 14 + np.sin(a) * 14), 1.2, "brown", "ruota")
    for i, (x, y) in enumerate(((0, 0), (11, 0), (22, 0), (5, -9), (16, -9), (11, -18))):
        L.punto(d.t, d.x1 - 34 + x, b - 5 + y, 5.4, K["nero"], f"palla{i}")
    for i in range(5):                                 # l'erba che se lo prende
        segmento(d.t, (d.x0 + 6 + i * 26, b + 1), (d.x0 + 9 + i * 26, b - 9 - i % 2 * 5), 2.0, 0.6, K["foglia"], f"er{i}")
    return d


def tomba_elmo():
    """Un tumulo di sassi con un elmo sopra e un fiore fresco: Greta ci passa una volta al mese."""
    d = _d(1, 34, 546)
    b, x = d.terra_y, d.cx
    r = np.random.RandomState(3)
    for f, (n, y) in enumerate(((7, 0), (5, -7), (3, -13))):
        for i in range(n):
            L.punto(d.t, x + (i - (n - 1) / 2) * 7.4 + r.rand() * 2, b - 4 + y, 5 + r.rand() * 1.4, K["pietra_c"] if (i + f) % 2 else K["pietra"], f"s{f}{i}")
    segmento(d.t, (x, b - 18), (x, b - 38), 1.6, 1.6, K["legno"], "croce")
    d.posa(d.ell(x, b - 36, 8.6, 10) & (d.Y < b - 33), d._tre(K["ferro"], d.X > x + 4, d.X < x - 3), "elmo")
    d.rett(x - 10, b - 34, 20, 3, K["ferro"].toni[1], "tesa", separa=True)
    segmento(d.t, (x + 10, b - 2), (x + 13, b - 14), 1.2, 1.0, K["foglia"], "gambo")
    L.punto(d.t, x + 13, b - 16, 3.6, K["ottone"], "fiore")
    L.punto(d.t, x + 13, b - 16, 1.2, None, "fiore", "white", separa=False)
    return d


@piatto
def sangue():
    d = _d(2, 0, 547)
    y = d.terra_y - 32
    r = np.random.RandomState(5)
    k = Rampa("ink", "brown_dd", "red_d")
    for i in range(9):
        q = (d.cx + (r.rand() - 0.5) * 60, y + (r.rand() - 0.5) * 24)
        d.posa(d.ell(q[0], q[1], 9 + r.rand() * 14, 4 + r.rand() * 6), d._tre(k, d._dado(d.X // 3, d.Y // 2) < 0.4, d._dado(d.X // 4, d.Y // 2) > 0.86), "macchia", separa=False)
    for i in range(12):
        q = (d.cx + (r.rand() - 0.5) * 112, y + (r.rand() - 0.5) * 40)
        L.punto(d.t, q[0], q[1], 1.2 + r.rand() * 1.6, None, "macchia", "brown_dd", separa=False)
    return d


@piatto
def cratere():
    d = _d(2, 0, 548)
    y = d.terra_y - 30
    d.posa(d.ell(d.cx, y, 58, 24), d._tre(K["terra_c"], d._dado(d.X // 3, d.Y // 2) < 0.4, d._dado(d.X // 3, d.Y // 2) > 0.9), "orlo", separa=False)
    d.posa(d.ell(d.cx + 2, y + 3, 44, 16), d._tre(K["terra"], d.Y < y, d.Y > y + 12), "buca", separa=False)
    d.posa(d.ell(d.cx + 3, y + 6, 28, 8), d._tre(Rampa("ink", "ink", "brown_dd"), d.Y < y, d.Y > y + 11), "fondo", separa=False)
    for i in range(8):
        a = i * 0.8
        segmento(d.t, (d.cx + np.cos(a) * 52, y + np.sin(a) * 20), (d.cx + np.cos(a) * 72, y + np.sin(a) * 29), 2.4, 0.6, None, "raggi", separa=False, colore_fisso=colore("brown_dd"))
    return d


@piatto
def armi_a_terra():
    """Quello che nessuno ha raccolto: spade spezzate, frecce, un guanto, un elmo rotolato."""
    d = _d(2, 0, 549)
    y = d.terra_y - 26
    segmento(d.t, (d.x0 + 8, y + 6), (d.x0 + 44, y - 8), 2.2, 1.6, K["ferro"], "sp1")
    segmento(d.t, (d.x0 + 6, y), (d.x0 + 12, y + 12), 1.8, 1.8, _RUG, "gu1")
    segmento(d.t, (d.x0 + 60, y + 14), (d.x0 + 84, y + 8), 2.2, 2.0, K["ferro"], "sp2")
    for i in range(4):
        q = (d.x0 + 52 + i * 14, y - 14 + (i * 7 % 13))
        segmento(d.t, q, (q[0] + 20, q[1] + 6 - i * 3), 0.9, 0.9, K["legno"], f"fr{i}")
        L.punto(d.t, q[0] + 20, q[1] + 6 - i * 3, 1.5, K["ferro"], f"fr{i}p")
    d.posa(d.ell(d.x1 - 16, y + 2, 10, 9), d._tre(_RUG, d.X > d.x1 - 11, d.X < d.x1 - 20), "elmo")
    d.posa(d.ell(d.x1 - 13, y + 4, 6, 5), d._tre(K["nero"], d.X > 0, d.X < 0), "elmo_d")
    return d


@piatto
def ossa_sparse():
    d = _d(1, 0, 550)
    y, x = d.terra_y - 22, d.cx
    for i, (dx, dy, a, l) in enumerate(((-16, 4, 0.3, 16), (4, 10, -0.5, 14), (8, -8, 1.0, 13), (-10, -10, 2.4, 12))):
        p, q = (x + dx, y + dy), (x + dx + np.cos(a) * l, y + dy + np.sin(a) * l * 0.6)
        segmento(d.t, p, q, 1.6, 1.6, K["carta"], f"o{i}")
        for z in (p, q):
            L.punto(d.t, *z, 2.3, K["carta"], f"o{i}", uniti=(f"o{i}",))
    L.punto(d.t, x + 14, y - 2, 6, K["carta"], "teschio")
    for e in (-2, 2):
        L.riga(d.t, (x + 14 + e, y - 2), (x + 14 + e, y - 1.6), 1.2, "ink", "teschio")
    return d


SCENA = {**_bancarelle(), **{f.__name__: (f, m, bl) for f, m, bl in (
    (piedistallo, (3, 1), True), (fontana, (3, 1), True), (carretto, (2, 1), True), (lampione, (1, 1), True), (nave_scheletro, (6, 1), True), (nave_scalo, (6, 1), True), (gru, (3, 1), True), (catasta, (2, 1), True),
    (spada_piantata, (1, 1), False), (lance, (1, 1), False), (stendardo_strappato, (1, 1), False), (scheletro_soldato, (1, 1), False), (carro_rovesciato, (3, 1), True), (cannone_rotto, (2, 1), True), (tomba_elmo, (1, 1), True),
    (sangue, (2, 1), False), (cratere, (2, 1), False), (armi_a_terra, (2, 1), False), (ossa_sparse, (1, 1), False))}}


def disegna(nome):
    """L'immagine ritagliata al suo riquadro e l'ancora (in basso al centro; in alto per le cose piatte)."""
    d = SCENA[nome][0]()
    im = d.fine() if nome not in PIATTI else d.t.immagine()
    x0, y0, x1, y1 = im.getbbox()
    return im.crop((x0, y0, x1, y1)), d.cx - x0, (0 if nome in PIATTI else d.terra_y - y0)
