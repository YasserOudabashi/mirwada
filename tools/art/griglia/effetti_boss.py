"""Gli effetti delle mosse dei boss (US-1508): un foglio per zona (balance.json boss.<id>.mosse[].zone[].effetto), nello
stesso stile delle figure (Tela: 3 toni, contorno nero di 1 px, luce in alto a sinistra) e coi loro colori veri. Vista
verso destra per le strisce (`gira`: il gioco le ruota), da davanti per gli altri. Niente caso: semi fissi.

    python tools/art/build_griglia.py --mosse         # -> assets/vfx/mossa_<id>.png (frame in colonne)
"""
import math

import numpy as np

from .pixel import Rampa, Tela, colore, griglia, segmento

FERRO = Rampa("slate", "grey", "grey_l", riflesso="white")
LEGNO = Rampa("brown_dd", "brown_d", "brown")
TERRA = Rampa("brown_dd", "brown_d", "brown")
PIETRA = Rampa("slate_d", "slate", "grey")
FILO = colore("red")


def fotogrammi(n, w, h, disegna):
    """n fotogrammi di w x h: disegna(tela, k, t) con t = k / (n - 1)."""
    out = []
    for k in range(n):
        t = Tela(w, h)
        disegna(t, k, k / max(n - 1, 1))
        t.contorno()
        out.append(t.immagine())
    return out


def punto(t, x, y, r, rampa, gruppo, fisso=None, separa=True):
    segmento(t, (x, y), (x, y), r, r, rampa, gruppo, separa=separa, colore_fisso=fisso)


def linea(t, a, b, r, col, gruppo, separa=False, r2=None):
    segmento(t, a, b, r, r if r2 is None else r2, None, gruppo, separa=separa, colore_fisso=col)


# --- Re dei Ratti -----------------------------------------------------------------------------------------------------------
PELO = (Rampa("brown_dd", "brown_d", "brown"), Rampa("slate_d", "slate", "grey"), Rampa("ink", "slate_d", "slate"))


def ratto(t, x, y, passo, nome, pelo=0, verso=1, s=1.0):
    """Un ratto che corre: corpo, testa a punta, orecchio, coda rosa, zampe che si alternano, l'occhio rosso."""
    R = PELO[pelo % 3]
    salto = abs(math.sin(passo * math.pi)) * 2.2 * s
    y -= salto
    v = verso * s
    segmento(t, (x - 5 * v, y + 0.5), (x - 13 * v, y - 2 + 3 * math.sin(passo * 6)), 1.1 * s, 0.6 * s, None, nome,
             colore_fisso=colore("pink"))
    for dx, f in ((-3.5, 0), (4.0, 0.5)):
        a = math.sin((passo + f) * 2 * math.pi) * 3.2
        segmento(t, (x + dx * v, y + 2 * s), (x + (dx + a) * v, y + 5.5 * s + salto * 0.6), 1.2 * s, 0.9 * s, None, nome,
                 uniti=(nome,), colore_fisso=colore("pink"))
    segmento(t, (x - 3.5 * v, y), (x + 4 * v, y - 0.8 * s), 4.2 * s, 3.4 * s, R, nome, uniti=(nome,))
    segmento(t, (x + 7 * v, y - 1 * s), (x + 10.5 * v, y + 0.4 * s), 2.7 * s, 1.0 * s, R, nome, uniti=(nome,))
    punto(t, x + 5.5 * v, y - 4 * s, 1.5 * s, None, nome, colore("pink"), separa=False)
    punto(t, x + 8 * v, y - 1.6 * s, 0.7 * s, None, nome, colore("red"), separa=False)


def imbastitura(n=7, S=64):
    """L'ago grande quanto un braccio cade e buca il terreno, tirandosi dietro il filo; resta il punto a croce."""
    cx, cy = S / 2, S - 16

    def d(t, k, u):
        if k >= 2:                                     # la croce di filo rosso, che poi si stringe
            r = 9 if k < 5 else 6
            for s in (-1, 1):
                linea(t, (cx - r, cy - r * 0.55 * s), (cx + r, cy + r * 0.55 * s), 1.3, FILO, "filo")
            for dx, dy in ((-r, -r * 0.55), (r, r * 0.55), (-r, r * 0.55), (r, -r * 0.55)):
                punto(t, cx + dx, cy + dy, 1.5, None, "buco", colore("ink"), separa=False)
        if k < 5:                                      # l'ago: in alto, piantato, che risale
            y = (cy - 24, cy - 2, cy + 1, cy - 4, cy - 20)[k]
            segmento(t, (cx + 8, y - 30), (cx, y), 2.8, 0.5, FERRO, "ago")
            punto(t, cx + 8.4, y - 31, 3.2, FERRO, "ago", separa=False)
            punto(t, cx + 8.4, y - 31, 1.3, None, "ago", colore("ink"), separa=False)
            linea(t, (cx + 8, y - 27), (cx + 15, max(y - 38, 3)), 0.8, FILO, "coda")
        if k in (1, 2):                                # la terra che salta
            for i, (dx, dy) in enumerate(((-9, -5), (10, -6), (-13, -1), (14, 0))):
                punto(t, cx + dx * (0.7 + k * 0.3), cy + dy * k * 0.8, 1.6, TERRA, f"zolla{i}")
    return fotogrammi(n, S, S, d)


def marea_di_ratti(n=8, W=380, H=88):
    """Il branco che attraversa l'arena: una dozzina di ratti in corsa, legati l'uno all'altro da un filo rosso."""
    rng = np.random.RandomState(3)
    posti = [(rng.randint(-170, 90), 16 + i % 5 * 15 + rng.randint(-3, 4), rng.rand(), i % 3, 1.15 + rng.rand() * 0.55) for i in range(24)]

    def d(t, k, u):
        corsa = u * (W + 130) - 10
        vivi = sorted((y, x + corsa, p, c, s) for x, y, p, c, s in posti)
        prima = None
        for y, x, p, c, s in sorted(vivi, key=lambda q: q[1]):
            if prima is not None and -20 < x < W + 20 and abs(x - prima[0]) < 60:
                linea(t, prima, (x - 3, y - 2), 0.6, FILO, "filo")
            prima = (x, y - 2)
        for i, (y, x, p, c, s) in enumerate(vivi):
            if -18 < x < W + 18:
                ratto(t, x, y, p + k * 0.37, f"r{i}", c, 1, s)
                for j in range(2):                     # la polvere dietro
                    punto(t, x - 16 - j * 6, y + 4 - j * 2, 1.8 - j * 0.6, None, f"p{i}{j}", colore("tan"), separa=False)
    return fotogrammi(n, W, H, d)


def punto_e_tiro(n=7, W=320, H=32):
    """L'uncino da sarto lanciato col filo: si allunga di colpo, si aggancia, poi il filo si tende e torna."""
    cy = H / 2

    def d(t, k, u):
        x = (90, 220, W - 12, W - 12, W - 60, 170, 70)[k]
        teso = k in (2, 3, 4)
        punti = [(4 + (x - 12) * i / 24, cy + (0 if teso else math.sin(i * 0.8 + k) * 5 * (1 - abs(i / 12 - 1)))) for i in range(25)]
        for a, b in zip(punti, punti[1:]):
            linea(t, a, b, 1.1, FILO if (int(a[0]) // 12) % 2 or teso else colore("red_d"), "filo")
        segmento(t, (x - 10, cy), (x, cy), 1.6, 1.4, FERRO, "uncino")
        for a, b in (((x, cy), (x + 5, cy - 5)), ((x + 5, cy - 5), (x + 1, cy - 9)), ((x, cy), (x + 5, cy + 5)), ((x + 5, cy + 5), (x + 1, cy + 9))):
            segmento(t, a, b, 1.5, 1.0, FERRO, "uncino", uniti=("uncino",))
        if k == 3:
            for a in range(0, 360, 60):
                r = math.radians(a)
                linea(t, (x + 4 + math.cos(r) * 7, cy + math.sin(r) * 7), (x + 4 + math.cos(r) * 11, cy + math.sin(r) * 11), 0.8, colore("yellow"), "scoppio")
    return fotogrammi(n, W, H, d)


def scucitura(n=8, W=150, H=104):
    """Salta fuori dal terreno dove sei tu: i punti si strappano e i ratti schizzano da tutte le parti."""
    cx, cy = W / 2, H - 38

    def d(t, k, u):
        r = 10 + u * 52
        for i in range(8):                             # lo strappo, come una cucitura che si apre a stella
            a = i * math.pi / 4 + 0.2
            q = min(1.0, u * 2.2) * 40
            linea(t, (cx, cy), (cx + math.cos(a) * q, cy + math.sin(a) * q * 0.45), 2.0 * (1 - u * 0.6), colore("brown_dd"), "strappo", r2=0.6)
            if 0.1 < u < 0.8:
                m = (cx + math.cos(a) * q * 0.6, cy + math.sin(a) * q * 0.27)
                linea(t, (m[0] - 3, m[1] - 2), (m[0] + 3, m[1] + 2), 0.8, FILO, "punti")
        for i in range(9):
            a = i * 2 * math.pi / 9 + 0.35
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.5 - 24 * 4 * u * (1 - u)
            if 8 < x < W - 8 and k < n - 1:
                ratto(t, x, y, i * 0.3 + k * 0.4, f"r{i}", i, 1 if math.cos(a) > 0 else -1, 1.0)
    return fotogrammi(n, W, H, d)


# --- Madre delle Radici -----------------------------------------------------------------------------------------------------
VIVE = Rampa("brown_d", "brown", "tan")
CORTECCIA = Rampa("brown_dd", "brown_d", "brown")
FOGLIA = Rampa("green_d", "green_m", "green")
FIORE = Rampa("grey_l", "white", "white")


def radici_in_cerca(n=7, W=72, H=110):
    """Una radice grossa buca il terreno e si torce verso l'alto con le punte aperte come dita, poi si ritira."""
    cx, cy = W / 2, H - 20

    def d(t, k, u):
        alto = (10, 46, 74, 78, 70, 40, 8)[k]
        for i, (dx, dy) in enumerate(((-15, 2), (13, 4), (-6, 7), (8, -3))):      # la terra che si apre
            q = min(1.0, 0.4 + u)
            segmento(t, (cx + dx * q, cy + dy * q), (cx + dx * q * 1.4, cy + dy * q), 4.0, 2.6, TERRA, f"terra{i}")
        for j, (x0, piega, h, r) in enumerate(((0, 9, 1.0, 7.0), (-12, -10, 0.62, 4.6), (12, 11, 0.7, 4.8))):
            a = (cx + x0, cy + 2)
            m = (cx + x0 + piega * 0.8, cy - alto * h * 0.55)
            z = (cx + x0 - piega * 0.5, cy - alto * h)
            segmento(t, a, m, r, r * 0.72, VIVE, f"radice{j}")
            segmento(t, m, z, r * 0.72, 0.6, VIVE, f"radice{j}", uniti=(f"radice{j}",))
            if 1 < k < 6:
                segmento(t, m, (m[0] + (7 if piega > 0 else -7), m[1] - 8), 2.0, 0.6, VIVE, f"radice{j}", uniti=(f"radice{j}",))
                segmento(t, (z[0] + 2, z[1] + 12), (z[0] + 7, z[1] + 8), 1.8, 0.7, FOGLIA, f"foglia{j}")
        if k in (1, 2):
            for i in range(6):
                a = i * 1.05
                punto(t, cx + math.cos(a) * (14 + k * 6), cy - 12 * k + math.sin(a) * 10, 2.0, TERRA, f"zolla{i}")
    return fotogrammi(n, W, H, d)


def culla(n=9, S=330):
    """Un cerchio di rami che si stringe attorno a te: ogni ramo cresce, si piega verso l'interno e si intreccia."""
    c = S / 2

    def d(t, k, u):
        r = 140 + (26 - 140) * u
        q = 18
        for i in sorted(range(q), key=lambda i: math.sin(i * 2 * math.pi / q)):
            a = i * 2 * math.pi / q + u * 0.5
            x, y = c + math.cos(a) * r, c + math.sin(a) * r
            h = 26 + 10 * (i % 3) + u * 6
            m = (x + math.cos(a + 1.2) * 6, y - h * 0.55)
            z = (x - math.cos(a) * (10 + 10 * u), y - h)
            segmento(t, (x, y + 2), m, 3.8, 2.8, CORTECCIA if i % 2 else VIVE, f"ramo{i}")
            segmento(t, m, z, 2.8, 0.7, CORTECCIA if i % 2 else VIVE, f"ramo{i}", uniti=(f"ramo{i}",))
            if i % 3 == 0:
                segmento(t, m, (m[0] + 6, m[1] - 4), 2.2, 0.9, FOGLIA, f"foglia{i}")
            if i % 3 == 1 and u > 0.3:
                punto(t, z[0], z[1], 2.2, FIORE, f"fiore{i}")
    return fotogrammi(n, S, S, d)


def ninna_nanna(n=8, S=480):
    """Un'onda di petali bianchi e foglie che si allarga girando piano, come una giostrina."""
    c = S / 2

    def d(t, k, u):
        r = 14 + 218 * (k + 0.5) / n
        q = 14 + 3 * k
        for i in range(q):
            a = i * 2 * math.pi / q + k * 0.22
            rr = r + 5 * math.sin(i * 2.6)
            x, y = c + math.cos(a) * rr, c + math.sin(a) * rr
            b = a + 1.2 + k * 0.5
            segmento(t, (x, y), (x + math.cos(b) * 10, y + math.sin(b) * 10), 5.0, 1.4, FIORE if i % 4 else FOGLIA, f"petalo{i}")
            if i % 2 == 0:                             # una seconda fila di petali piccoli, un po' indietro
                segmento(t, (c + (x - c) * 0.88, c + (y - c) * 0.88), (c + (x - c) * 0.88 + 4, c + (y - c) * 0.88 + 3), 3.0, 1.0, FIORE, f"petalino{i}")
            if i % 5 == 0:                             # una nota ogni tanto, nel vento
                punto(t, x + 11, y - 8, 3.0, None, f"nota{i}", colore("green_d"))
                linea(t, (x + 13, y - 8), (x + 13, y - 20), 1.0, colore("green_d"), f"nota{i}")
    return fotogrammi(n, S, S, d)


# nome del foglio (senza "mossa_") -> (funzione, fotogrammi)
EFFETTI = {"imbastitura": (imbastitura, 7), "marea_di_ratti": (marea_di_ratti, 8), "punto_e_tiro": (punto_e_tiro, 7),
           "scucitura": (scucitura, 8),
           "radici_in_cerca": (radici_in_cerca, 7), "culla": (culla, 9), "ninna_nanna": (ninna_nanna, 8)}
