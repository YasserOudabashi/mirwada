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


# --- Archivista Capo ------------------------------------------------------------------------------------------------------
COPERTE = (Rampa("brown_dd", "red_d", "red"), Rampa("ink", "navy", "blue_d"), Rampa("brown_dd", "brown_d", "brown"))
PAGINE = Rampa("tan", "cream", "white")
INCHIOSTRO = Rampa("ink", "ink", "navy")
ORO = Rampa("orange_d", "amber", "yellow")


def _pagina(t, x, y, a, nome, s=1.0):
    """Un foglio che vola: un rombo bianco con una riga di scritte."""
    dx, dy = math.cos(a) * 5 * s, math.sin(a) * 3 * s
    segmento(t, (x - dx, y - dy), (x + dx, y + dy), 3.4 * s, 3.0 * s, PAGINE, nome)
    linea(t, (x - dx * 0.6, y - dy * 0.6), (x + dx * 0.5, y + dy * 0.5), 0.5, colore("slate_d"), nome)


def pioggia_di_libri(n=8, W=84, H=150):
    """Un volume grosso precipita di costa, si schianta aperto e sparge le pagine."""
    cx, cy = W / 2, H - 22

    def d(t, k, u):
        rng = np.random.RandomState(9)
        if k < 2:                                          # cade: le strisce dell'aria e il libro chiuso di spigolo
            y = (18, cy - 34)[k]
            for dx in (-9, 0, 9):
                linea(t, (cx + dx, max(2, y - 34)), (cx + dx, y - 16), 0.9, colore("grey_l"), f"aria{dx}")
            segmento(t, (cx - 10, y - 8), (cx + 10, y + 8), 12.0, 12.0, COPERTE[0], "libro", tappi=False)
            segmento(t, (cx - 9, y + 3), (cx + 4, y + 13), 3.0, 3.0, PAGINE, "libro", tappi=False, separa=False)
            return
        q = (k - 2) / (n - 3)
        for s in (-1, 1):                                  # aperto a terra, a faccia in su
            segmento(t, (cx + s * 2, cy + 3), (cx + s * 25, cy - 2 + 3 * q), 9.5, 9.0, COPERTE[0], "libro", uniti=("libro",), tappi=False)
            segmento(t, (cx + s * 2, cy), (cx + s * 22, cy - 5 + 3 * q), 7.6, 7.0, PAGINE, f"pag{s}", tappi=False)
            for r in range(4):
                linea(t, (cx + s * 6, cy - 4 + r * 2.4), (cx + s * 18, cy - 7 + r * 2.4 + 3 * q), 0.5, colore("slate_d"), f"pag{s}")
        segmento(t, (cx, cy - 7), (cx, cy + 9), 1.0, 1.0, None, "piega", separa=False, colore_fisso=colore("tan"))
        for i in range(9):                                 # le pagine strappate salgono e ricadono
            a = rng.rand() * 6.28
            vx, vy = (rng.rand() - 0.5) * 66, 46 + rng.rand() * 46
            x, y = cx + vx * min(q * 1.4, 1), cy - 6 - vy * 4 * (q * 0.9 + 0.1) * (1 - q * 0.9)
            if 4 < x < W - 4 and k < n - 1:
                _pagina(t, x, y, a + q * 4, f"foglio{i}", 0.8)
        if k == 2:
            for i in range(8):
                a = i * 0.785
                punto(t, cx + math.cos(a) * 34, cy + 2 + math.sin(a) * 12, 3.0, PAGINE, f"polvere{i}")
    return fotogrammi(n, W, H, d)


def cancellatura(n=12, W=380, H=84):
    """Una pennellata d'inchiostro larga come una strada, coi bordi di setole e gli schizzi; resta, gocciola, si asciuga."""
    rng = np.random.RandomState(4)
    bordi = [(rng.rand(), rng.rand()) for _ in range(40)]
    schizzi = [(rng.randint(10, W - 10), rng.choice([-1, 1]) * rng.randint(30, 39), 1.2 + rng.rand() * 2.4) for _ in range(26)]

    def d(t, k, u):
        lungo = (0.42, 0.85, 1.0)[min(k, 2)] * (W - 14)
        asciutto = max(0, k - 7) / 4
        cy = H / 2
        for i in range(11):                                # setole: strisce affiancate, ognuna finisce dove vuole
            y = cy - 25 + i * 5.0
            f = 1 - bordi[i][0] * 0.14
            a = 6 + bordi[i][1] * 12 + asciutto * bordi[i + 11][0] * 150
            b = lungo * f - asciutto * bordi[i + 22][0] * 150
            if b > a + 6:
                r = 3.4 * (1 - asciutto * 0.6)
                segmento(t, (a, y + math.sin(i) * 1.5), (b, y + math.sin(i * 2.1) * 2), r, r * 0.8, INCHIOSTRO, "riga", uniti=("riga",), separa=False)
        if asciutto < 0.6:
            for i in range(5):                             # il lucido dell'inchiostro bagnato
                x = 26 + i * 70
                if x + 40 < lungo:
                    linea(t, (x, cy - 13 + (i % 3) * 9), (x + 30, cy - 14 + (i % 3) * 9), 0.9, colore("blue"), "riga")
        for x, y, r in schizzi:
            if x < lungo and asciutto < 0.9:
                punto(t, x, cy + y * (1 if k else 0.8), r * (1 - asciutto * 0.7), INCHIOSTRO, f"schizzo{x}{y}")
        if k < 2:                                          # il pennino che corre in testa
            segmento(t, (lungo - 4, cy + 4), (lungo + 10 if lungo < W - 30 else W - 6, cy - 14), 4.0, 0.8, FERRO, "pennino")
    return fotogrammi(n, W, H, d)


LETTERE = ("X.X XXX X.X", "XXX X.X XXX", "XXX X.. XXX", "XX. X.X XX.", "X.. X.. XXX", "XXX .X. XXX", "X.X .X. X.X", "XXX X.. X..")


def silenzio(n=8, S=480):
    """Un anello di parole che scoppiano in aria: compaiono, una riga rossa le cancella, cadono in cenere. Il centro resta vuoto."""
    c = S / 2
    rng = np.random.RandomState(12)
    parole = []
    for giro, r in enumerate((104, 156, 208)):
        q = 7 + giro * 4
        for i in range(q):
            a = (i + rng.rand() * 0.35 + giro * 0.3) * 2 * math.pi / q
            parole.append((c + math.cos(a) * r, c + math.sin(a) * r, [int(rng.randint(8)) for _ in range(rng.randint(2, 5))], rng.rand()))

    def d(t, k, u):
        if k < 4:                                          # l'onda che le spegne
            r = 80 + k * 50
            q = 22 + k * 8
            for i in range(q):
                a = i * 2 * math.pi / q
                punto(t, c + math.cos(a) * r, c + math.sin(a) * r, 2.6, ORO, f"onda{i}")
        for i, (x, y, lettere, z) in enumerate(parole):
            if k == 0 and z > 0.6 or k >= 5 and z < (k - 4) * 0.33:
                continue
            giu = max(0, k - 4) * 5 * z
            largo = len(lettere) * 11
            x0, y0 = min(max(x - largo / 2, 6), S - largo - 6), min(max(y - 5, 6), S - 22) + giu
            for j, l in enumerate(lettere):
                for ry, riga in enumerate(LETTERE[l].split()):
                    for rx, ch in enumerate(riga):
                        if ch == "X":
                            q = (x0 + j * 11 + rx * 3 + 1, y0 + ry * 3.6 + 1)
                            segmento(t, q, (q[0] + 1.5, q[1] + 2), 1.2, 1.2, None, f"p{i}", separa=False,
                                     colore_fisso=colore("white" if ry < 2 else "tan"))
            if k >= 2:                                     # cancellata di rosso
                linea(t, (x0 - 5, y0 + 8), (x0 - 5 + min(1, (k - 1) / 2) * (largo + 7), y0 + 3), 1.8, colore("red"), f"riga{i}", separa=True)
    return fotogrammi(n, S, S, d)


def chiudi_il_libro(n=8, W=660, H=300):
    """Una pagina grande come mezza sala si abbatte: foglio pieno di righe scritte, la cornice d'oro, poi si stacca e svanisce."""
    rng = np.random.RandomState(21)
    righe = [(rng.randint(30, 80), rng.randint(W - 170, W - 34), rng.rand()) for _ in range(16)]

    def d(t, k, u):
        largo = (0.35, 1.0, 1.0, 1.0, 1.0, 0.8, 0.5, 0.22)[k]    # si apre di scatto, si richiude
        cy, h = H / 2, (H / 2 - 5) * largo
        segmento(t, (8, cy), (W - 8, cy), h, h, PAGINE, "foglio", tappi=False, piatto=0.9)
        for s in (-1, 1):                                  # cornice
            linea(t, (16, cy + s * h * 0.88), (W - 16, cy + s * h * 0.88), 1.2, colore("amber"), "foglio")
        for x in (16, W - 16):
            linea(t, (x, cy - h * 0.88), (x, cy + h * 0.88), 1.2, colore("amber"), "foglio")
        for i, (a, b, z) in enumerate(righe):
            y = cy + (i - 7.5) * h * 0.108
            x = a
            while x < b:                                   # parole lunghe e corte
                l = 10 + ((i * 7 + int(x)) % 5) * 7
                linea(t, (x, y), (min(x + l, b), y), 1.2 if largo > 0.7 else 0.7, colore("ink"), "foglio")
                x += l + 9
            if z > 0.75 and k > 1:                         # qualche riga cancellata in rosso
                linea(t, (a - 6, y + 2), (b, y - 2), 1.4, colore("red"), "foglio")
        if k in (1, 2):                                    # lo schianto: polvere ai bordi
            for i in range(22):
                x = 14 + i * (W - 28) / 21
                for s in (-1, 1):
                    punto(t, x, cy + s * (H / 2 - 5), 2.0 + (i % 3), PAGINE, f"polvere{i}{s}")
    return fotogrammi(n, W, H, d)


# --- Custode senza Nome ---------------------------------------------------------------------------------------------------
ANIMA = Rampa("blue_d", "cyan", "white")
OTTONE = Rampa("brown_d", "orange_d", "amber", riflesso="yellow")
LAPIDE = Rampa("slate_d", "slate", "grey_l")


def _spettro(t, x, y, a, nome, s=1.0):
    """Una faccia fredda con la coda: due occhi e la bocca aperta, che vola nel verso `a`."""
    dx, dy = math.cos(a), math.sin(a)
    segmento(t, (x, y), (x - dx * 15 * s, y - dy * 15 * s), 5.0 * s, 0.6, ANIMA, nome)
    for o in (-1, 1):
        punto(t, x + dx * 1.2 - dy * o * 2 * s, y + dy * 1.2 + dx * o * 2 * s - 1, 0.9 * s, None, nome, colore("ink"), separa=False)
    punto(t, x + dx * 1.2, y + dy * 1.2 + 2.4 * s, 1.1 * s, None, nome, colore("ink"), separa=False)


def _onda(n, S, torna):
    c = S / 2

    def d(t, k, u):
        r = 24 + (S / 2 - 34) * ((k + 0.5) / n if not torna else 1 - (k + 0.5) / n)
        q = max(10, int(r / 9))
        if not torna:                                      # il suono: un cerchio d'ottone spezzato, doppio
            for g, (rr, sp) in enumerate(((r, 2.6), (r * 0.9, 1.4))):
                for i in range(q):
                    a0, a1 = (i + 0.12 * g) * 2 * math.pi / q, (i + 0.68) * 2 * math.pi / q
                    segmento(t, (c + math.cos(a0) * rr, c + math.sin(a0) * rr), (c + math.cos(a1) * rr, c + math.sin(a1) * rr), sp, sp, OTTONE, f"o{g}{i}")
        else:                                              # l'eco: tornano loro
            for i in range(max(8, int(r / 18))):
                m = max(8, int(r / 18))
                a = i * 2 * math.pi / m + 0.3
                _spettro(t, c + math.cos(a) * r, c + math.sin(a) * r, a + math.pi, f"e{i}", 1.9)
    return fotogrammi(n, S, S, d)


def rintocco(n=8, S=560):
    """Il colpo di campana che si allarga: due cerchi d'ottone spezzati."""
    return _onda(n, S, False)


def rintocco_eco(n=8, S=560):
    """L'eco che torna indietro: un cerchio di facce fredde che si stringe verso di lei."""
    return _onda(n, S, True)


def lapidi(n=8, W=64, H=92):
    """Una lapide senza nome spunta storta dalla terra, trema e si sbriciola."""
    cx, cy = W / 2, H - 16

    def d(t, k, u):
        alto = (12, 44, 58, 56, 56, 56, 34, 10)[k]
        st = (0, 3, -2, 1, 0, 0, 4, 0)[k]
        for i, dx in enumerate((-18, -8, 6, 17)):          # la zolla
            punto(t, cx + dx, cy + 3 + (i % 2) * 3, 5.0, TERRA, f"zolla{i}")
        segmento(t, (cx, cy + 2), (cx + st, cy - alto + 14), 14.0, 14.0, LAPIDE, "lapide", tappi=False, piatto=0.6)
        if alto > 20:
            segmento(t, (cx + st, cy - alto + 14), (cx + st, cy - alto + 14), 14.0, 14.0, LAPIDE, "lapide", uniti=("lapide",), piatto=0.6)
            segmento(t, (cx + st - 7, cy - alto + 20), (cx + st + 7, cy - alto + 20), 3.4, 3.4, None, "lapide", separa=False, colore_fisso=colore("slate_d"))
            linea(t, (cx + st - 7, cy - alto + 20), (cx + st + 7, cy - alto + 20), 2.0, colore("grey"), "lapide")
            linea(t, (cx - 6, cy - 6), (cx - 2, cy - 18), 0.6, colore("ink"), "lapide")
            linea(t, (cx - 2, cy - 18), (cx - 5, cy - 26), 0.6, colore("ink"), "lapide")
        for i, dx in enumerate((-15, -4, 9, 16)):          # erba e terriccio davanti
            punto(t, cx + dx, cy + 7, 3.6, TERRA, f"davanti{i}")
        if k in (1, 2, 6):
            for i in range(7):
                a = i * 0.9
                punto(t, cx + math.cos(a) * (18 + k), cy - 12 - abs(math.sin(a)) * 18, 1.8, LAPIDE if k == 6 else TERRA, f"sasso{i}")
    return fotogrammi(n, W, H, d)


def fossa(n=9, W=150, H=168):
    """Sotto i piedi si apre la fossa: un rettangolo di buio con le mani che cercano una caviglia, poi la terra si richiude."""
    cx, cy = W / 2, H / 2

    def d(t, k, u):
        q = (0.35, 0.8, 1, 1, 1, 1, 0.85, 0.55, 0.25)[k]
        segmento(t, (cx - 38 * q, cy), (cx + 38 * q, cy), 27 * q, 27 * q, TERRA, "bordo", tappi=False)
        segmento(t, (cx - 32 * q, cy + 2), (cx + 32 * q, cy + 2), 21 * q, 21 * q, None, "buio", tappi=False, colore_fisso=colore("ink"))
        for i in range(12):                                # la terra ammucchiata attorno
            a = i * 2 * math.pi / 12
            punto(t, cx + math.cos(a) * 50 * q, cy + math.sin(a) * 31 * q, 5.5 + (i % 3), TERRA, f"zolla{i}")
        for i, (dx, h) in enumerate(((-24, 38), (-9, 52), (7, 44), (22, 34))):
            alto = h * max(0, math.sin(min(1, max(0, (k - 1) / 6)) * math.pi)) * (0.85 + 0.15 * ((k + i) % 2))
            if alto < 6:
                continue
            x = cx + dx + math.sin(k * 1.3 + i * 2) * 3
            segmento(t, (cx + dx, cy + 14), (x, cy + 14 - alto), 3.2, 2.4, ANIMA, f"braccio{i}")
            for e in (-1, 0, 1, 2):
                segmento(t, (x, cy + 14 - alto), (x + e * 3.4 - 1.5, cy + 5 - alto + abs(e) * 1.5), 1.5, 0.7, ANIMA, f"braccio{i}", uniti=(f"braccio{i}",))
        for i in range(4):                                 # il bordo davanti copre le braccia
            punto(t, cx - 27 * q + i * 18 * q, cy + 27 * q, 6.0, TERRA, f"davanti{i}")
    return fotogrammi(n, W, H, d)


def la_porta(n=8, W=380, H=96):
    """Il solco della carica: la terra aperta in due, le zolle che saltano ai lati, il freddo che resta."""
    rng = np.random.RandomState(8)
    zolle = [(rng.randint(12, W - 14), rng.choice([-1, 1]), rng.rand()) for _ in range(34)]

    def d(t, k, u):
        testa = min(1.0, (k + 1) / 3) * (W - 16)
        coda = max(0, k - 4) / 4 * (W - 60)
        cy = H / 2
        if testa > coda + 40:
            segmento(t, (22 + coda, cy), (testa - 14, cy), 20 * (1 - u * 0.4), 24 * (1 - u * 0.4), TERRA, "solco")
            segmento(t, (24 + coda, cy + 1), (testa - 18, cy + 1), 12 * (1 - u * 0.5), 15 * (1 - u * 0.5), None, "solco", separa=False, colore_fisso=colore("ink"))
        for i, (x, s, z) in enumerate(zolle):
            eta = (testa - x) / 130 + max(0, k - 2) * 0.35
            if 0 < eta < 1.6 and x > coda:
                y = cy + s * (22 + eta * 18)
                punto(t, x, min(max(y - math.sin(min(eta, 1) * math.pi) * 9, 5), H - 6), 2.2 + z * 2.6, TERRA if i % 4 else ANIMA, f"z{i}")
    return fotogrammi(n, W, H, d)


def sepoltura(n=9, W=310, H=300):
    """Le mani di tutti quelli che ha rimandato indietro: escono a ventaglio, afferrano e tornano a lei tirando."""
    cy = H / 2

    def d(t, k, u):
        lungo = (0.3, 0.7, 1, 1, 0.92, 0.75, 0.55, 0.32, 0.12)[k]
        for i in range(9):
            a = math.radians(-27 + i * 6.75)
            l = (W - 26) * lungo * (0.78 + 0.22 * ((i * 5) % 4) / 3)
            pti = []
            for j in range(9):
                r = 8 + l * j / 8
                o = math.sin(j * 1.1 + k * 1.2 + i * 1.7) * 6 * (j / 8)
                pti.append((math.cos(a) * r - math.sin(a) * o, cy + math.sin(a) * r + math.cos(a) * o))
            for j in range(8):
                segmento(t, pti[j], pti[j + 1], 2.2 + j * 0.18, 2.4 + j * 0.18, ANIMA, f"b{i}", uniti=(f"b{i}",))
            x, y = pti[-1]
            chiusa = k >= 3
            for e in range(4):                             # le dita: aperte all'andata, a pugno al ritorno
                b = a + (e - 1.5) * (0.5 if not chiusa else 1.0)
                f = 11 if not chiusa else 6
                segmento(t, (x, y), (x + math.cos(b) * f, y + math.sin(b) * f), 2.3, 1.1, ANIMA, f"b{i}", uniti=(f"b{i}",))
    return fotogrammi(n, W, H, d)


def chiusura(n=7, S=150):
    """La corazza che si richiude: uno schianto di ferro, scintille fredde e il coperchio disegnato a terra dalla polvere."""
    c = S / 2

    def d(t, k, u):
        r = 16 + 48 * min(1, (k + 1) / 4)
        for i in range(18):
            a = i * 2 * math.pi / 18
            if (i + k) % 3 or k < 3:
                punto(t, c + math.cos(a) * r, c + math.sin(a) * r * 0.9, max(0.6, 6.5 * (1 - u)), Rampa("slate", "grey", "grey_l"), f"p{i}")
        if k < 4:
            for i in range(10):
                a = i * 2 * math.pi / 10 + 0.3
                l0, l1 = 18 + k * 9, 30 + k * 12
                segmento(t, (c + math.cos(a) * l0, c + math.sin(a) * l0), (c + math.cos(a) * l1, c + math.sin(a) * l1), 2.2 - k * 0.4, 0.4, ANIMA if i % 2 else OTTONE, f"s{i}")
    return fotogrammi(n, S, S, d)


# --- Gigante sul Trono ----------------------------------------------------------------------------------------------------
def trono_vuoto(n=1, W=192, H=150):
    """Il trono che resta quando lui si alza (balance.json fasi[].lascia): lo stesso disegno della figura seduta."""
    from .figure.gigante_sul_trono import spade_a_terra, trono

    def d(t, k, u):
        trono(t, W / 2, H - 0.0)
        spade_a_terra(t, W / 2, H - 6, 2)
    return fotogrammi(n, W, H, d)


def spade_dei_ladri(n=8, W=480, H=44):
    """Una spada di ladro lanciata di piatto: vola dritta, si pianta in fondo e resta li' a tremare."""
    from .figure.gigante_sul_trono import spada

    def d(t, k, u):
        cy = H / 2
        if k < 4:
            x = (40, 170, 310, 420)[k]
            for i, dy in enumerate((-8, 0, 8)):
                segmento(t, (max(4, x - 110 - i * 14), cy + dy), (x - 34, cy + dy), 0.4, 1.3, None, f"aria{i}", colore_fisso=colore("cream"))
            spada(t, (x - 30, cy), (x + 34, cy), "spada", 3.6)
        else:
            st = (6, -4, 2, 0)[k - 4]
            for i in range(5):
                punto(t, W - 34 + (i - 2) * 6, cy + 12 + (i % 2) * 2, 3.0, TERRA, f"zolla{i}")
            spada(t, (W - 38 + st, cy - 17), (W - 33, cy + 13), "spada", 3.0)
            if k == 4:
                for i in range(6):
                    a = i * 1.05
                    punto(t, W - 34 + math.cos(a) * 17, cy + 6 + math.sin(a) * 9, 2.0, TERRA, f"s{i}")
    return fotogrammi(n, W, H, d)


def manata(n=9, W=170, H=344):
    """La mano del Gigante che cade dall'alto, si apre a terra e lascia l'impronta."""
    PELLE = Rampa("brown_d", "brown", "tan")
    cx, cy = W / 2, H / 2

    def mano(t, x, y, s, polso):
        segmento(t, (x, y - 22 * s), (x, y - polso), 14 * s, 17 * s, PELLE, "polso")
        segmento(t, (x - 12 * s, y), (x + 12 * s, y), 20 * s, 20 * s, PELLE, "mano", uniti=("polso",))
        for i in range(4):
            a = math.radians(38 + i * 34)
            m = (x + math.cos(a) * 24 * s, y + 6 * s + math.sin(a) * 12 * s)
            segmento(t, m, (x + math.cos(a) * 50 * s, y + 8 * s + math.sin(a) * 34 * s), 8 * s, 6.5 * s, PELLE, f"dito{i}")
            z = (x + math.cos(a) * 52 * s, y + 9 * s + math.sin(a) * 36 * s)
            segmento(t, z, z, 3.4 * s, 3.0 * s, Rampa("tan", "cream", "white"), f"dito{i}", separa=False)
        segmento(t, (x - 24 * s, y - 4 * s), (x - 46 * s, y + 8 * s), 8 * s, 6.5 * s, PELLE, "pollice")
        for i in range(3):
            linea(t, (x - 14 * s + i * 12 * s, y - 6 * s), (x - 10 * s + i * 12 * s, y + 2 * s), 0.8, colore("brown_d"), "mano")

    def d(t, k, u):
        if k == 0:
            mano(t, cx, cy - 88, 0.9, 120)
        elif k < 5:
            for i in range(16):                            # la polvere che scappa
                a = i * 2 * math.pi / 16
                r = 54 + k * 7
                punto(t, cx + math.cos(a) * min(r, 78), cy + 10 + math.sin(a) * r * 0.55, max(1, 9 - k * 1.8), Rampa("brown_d", "tan", "cream"), f"p{i}")
            mano(t, cx, cy, (1.06, 1.0, 1.0, 1.0)[k - 1], 160)
        else:                                              # l'impronta: palmo e dita incavati, che si richiudono
            q = 1 - (k - 5) / 4
            segmento(t, (cx - 12, cy + 4), (cx + 12, cy + 4), 21 * q, 21 * q, None, "buca", colore_fisso=colore("brown_dd"))
            for i in range(4):
                a = math.radians(38 + i * 34)
                segmento(t, (cx + math.cos(a) * 24, cy + 6 + math.sin(a) * 12), (cx + math.cos(a) * 50, cy + 8 + math.sin(a) * 34), 8 * q, 6 * q, None, "buca", uniti=("buca",), colore_fisso=colore("brown_dd"))
            for i in range(9):
                a = i * 0.7
                punto(t, cx + math.cos(a) * 44, cy + 8 + math.sin(a) * 30, 3.0 * q, TERRA, f"z{i}")
    return fotogrammi(n, W, H, d)


def passo_del_gigante(n=8, W=390, H=60):
    """Una crepa che corre dritta dal piede: la terra si spacca, i massi saltano, poi si richiude."""
    rng = np.random.RandomState(31)
    pti = [(8 + i * 34, H / 2 + (rng.rand() - 0.5) * 16) for i in range(12)]
    pti[0] = (6, H / 2)

    def d(t, k, u):
        q = min(12, (5, 10, 12, 12, 12, 12, 12, 12)[k])
        largo = (1.0, 1.0, 1.0, 1.0, 0.85, 0.65, 0.4, 0.2)[k]
        for i in range(q - 1):
            r = (9 - i * 0.55) * largo
            segmento(t, pti[i], pti[i + 1], r + 2.4, r + 1.8, TERRA, "bordo", uniti=("bordo",))
        for i in range(q - 1):
            r = (9 - i * 0.55) * largo
            segmento(t, pti[i], pti[i + 1], max(0.4, r - 1.5), max(0.4, r - 2), None, "crepa", separa=False, colore_fisso=colore("ink"))
        for i in range(1, q - 1, 1):                       # massi che saltano fuori uno dopo l'altro
            e = k - i * 0.35
            if 0 <= e < 3.2:
                y = pti[i][1] - math.sin(e / 3.2 * math.pi) * 18 + (6 if i % 2 else -6)
                punto(t, pti[i][0] + (i % 3) * 4, max(6, y), 4.6 - i * 0.2, PIETRA, f"masso{i}")
    return fotogrammi(n, W, H, d)


def _scudo_vola(n, W, H, torna):
    from .figure.gigante_sul_trono import disco

    def d(t, k, u):
        x = 34 + (W - 72) * (u if not torna else 1 - u)
        cy = H / 2
        v = -1 if not torna else 1
        for i in range(4):                                 # la scia a mezzelune
            q = x + v * (22 + i * 24)
            if 10 < q < W - 10:
                for s in (-1, 1):
                    segmento(t, (q, cy + s * (24 - i * 3)), (q + v * 16, cy + s * (18 - i * 3)), 2.0 - i * 0.35, 0.5, None, f"scia{i}{s}", colore_fisso=colore("yellow"))
        disco(t, x, cy, 27.0, 1.0, giro=k * 1.1 * -v)
        if k in (0, n - 1):
            for i in range(8):
                a = i * math.pi / 4
                segmento(t, (x + math.cos(a) * 30, cy + math.sin(a) * 28), (x + math.cos(a) * 38, cy + math.sin(a) * 33), 1.8, 0.5, Rampa("orange", "yellow", "white"), f"botta{i}")
    return fotogrammi(n, W, H, d)


def scudo_va(n=8, W=520, H=72):
    """Lo scudo del Gigante che rotola via come un disco."""
    return _scudo_vola(n, W, H, False)


def scudo_torna(n=8, W=520, H=72):
    """E che torna indietro al suo braccio."""
    return _scudo_vola(n, W, H, True)


def tramonto(n=6, W=400, H=290):
    """Uno spicchio di sole basso: raggi arancio e oro che entrano di taglio, il terreno che si accende e si spegne."""
    cy = H / 2

    def d(t, k, u):
        forza = (0.5, 1.0, 1.0, 0.8, 0.5, 0.25)[k]
        for i in range(9):
            a = math.radians(-18.5 + i * 4.6)
            l = (W - 16) * (0.84 + 0.16 * ((i * 3 + k) % 4) / 3) * (0.55 if k == 0 else 1)
            r = (15 if i % 2 else 11) * forza * l / W
            col = Rampa("rust", "orange", "amber") if i % 2 else Rampa("orange", "amber", "yellow")
            segmento(t, (12, cy), (12 + math.cos(a) * l, cy + math.sin(a) * l), 1.2, r, col, f"raggio{i}", piatto=0.6)
        if k in (1, 2):
            for i in range(12):
                a = math.radians(-18 + (i * 37 % 37))
                l = 80 + (i * 53) % (W - 110)
                punto(t, 12 + math.cos(a) * l, cy + math.sin(a) * l, 2.4, Rampa("yellow", "white", "white"), f"scintilla{i}")
    return fotogrammi(n, W, H, d)


# --- Burattinaio ---------------------------------------------------------------------------------------------------------
LUCE_P = Rampa("orange", "yellow", "white")
VELLUTO = Rampa("brown_dd", "red_d", "red")


def fili(n=8, W=760, H=56):
    """Un fascio di fili che cala teso da una parte all'altra della sala: scattano, vibrano, brillano, si allentano."""
    cy = H / 2

    def d(t, k, u):
        amp = (0, 5, 3.4, 2.2, 1.2, 0.6, 4, 9)[k]
        lungo = (0.55, 1, 1, 1, 1, 1, 1, 1)[k] * (W - 20)
        for j, dy in enumerate((-14, -5, 5, 14)):
            if k == 7 and j % 2:
                continue
            pti = [(10 + lungo * q / 24, cy + dy + math.sin(q * 1.3 + k * 2.1 + j) * amp) for q in range(25)]
            for a, b in zip(pti, pti[1:]):
                segmento(t, a, b, 1.1, 1.1, Rampa("grey", "grey_l", "white"), f"filo{j}", uniti=(f"filo{j}",))
        if 0 < k < 6:
            for q in range(7):                             # le crocette di legno e le scintille dove tagliano
                x = 60 + q * 105 + (k % 2) * 14
                segmento(t, (x - 8, cy), (x + 8, cy), 2.0, 2.0, LEGNO, f"croce{q}")
                segmento(t, (x, cy - 17), (x, cy + 17), 1.8, 1.8, LEGNO, f"croce{q}", uniti=(f"croce{q}",))
                if k < 3:
                    for e in range(4):
                        a = e * 1.57 + 0.6
                        segmento(t, (x + 24 + math.cos(a) * 4, cy + math.sin(a) * 4), (x + 24 + math.cos(a) * 12, cy + math.sin(a) * 12), 1.6, 0.4, LUCE_P, f"scint{q}{e}")
    return fotogrammi(n, W, H, d)


def botola(n=9, W=110, H=150):
    """Una botola si spalanca, una molla scatta su con un Arlecchino a braccia larghe e i coriandoli, poi rientra."""
    from .figure.burattinaio import pupazzo
    cx, cy = W / 2, H - 28

    def d(t, k, u):
        apre = (0.4, 1, 1, 1, 1, 1, 1, 0.7, 0.3)[k]
        segmento(t, (cx - 24, cy), (cx + 24, cy), 15 * apre + 2, 15 * apre + 2, None, "buca", tappi=False, colore_fisso=colore("ink"))
        for s in (-1, 1):                                  # le due ante di legno ribaltate
            segmento(t, (cx + s * 26, cy), (cx + s * (26 + 13 * apre), cy - 3), 16, 15, LEGNO, f"anta{s}", tappi=False)
            linea(t, (cx + s * 28, cy - 12), (cx + s * 28, cy + 12), 0.9, colore("brown_dd"), f"anta{s}")
        su = (0, 26, 74, 88, 80, 84, 66, 30, 0)[k]
        if su:
            for i in range(9):                             # la molla
                y = cy + 4 - su * i / 9 * 0.72
                segmento(t, (cx + (-6 if i % 2 else 6), y), (cx + (6 if i % 2 else -6), y - su * 0.08), 1.5, 1.5, FERRO, "molla", uniti=("molla",))
            pupazzo(t, cx, cy - su * 0.72 - 14, "arlecchino", 0.25 * k, "pup", 1.7)
        if 2 <= k <= 7:
            rng = np.random.RandomState(5)
            for i in range(20):
                a, v0 = rng.rand() * 6.28, rng.rand()
                e = (k - 1) / 6
                x, y = cx + math.cos(a) * (12 + 46 * e * (0.4 + v0)), cy - 74 - math.sin(a) * 24 * e - 26 * math.sin(e * 3.1) + 62 * e * e
                if 3 < x < W - 3 and y < H - 5:
                    punto(t, x, y, 1.7, None, f"c{i}", colore(("red", "yellow", "green", "blue", "pink")[i % 5]))
        segmento(t, (cx - 23, cy + 15 * apre + 2), (cx + 23, cy + 15 * apre + 2), 2.4, 2.4, Rampa("orange_d", "amber", "yellow"), "bordo")
    return fotogrammi(n, W, H, d)


def occhio_di_bue(n=8, S=130):
    """Il cerchio del riflettore: chi c'e' dentro e' salvo, e dal pubblico gli arrivano le rose."""
    c = S / 2

    def d(t, k, u):
        r = 54 * (0.7, 1, 1, 1, 1, 1, 0.9, 0.5)[k]
        for q, col in ((1.0, "amber"), (0.9, "yellow"), (0.68, "cream")):      # piatto: e' luce per terra
            punto(t, c, c, r * q, None, "luce", colore(col), separa=q == 1.0)
        for i in range(12):                                # il bordo che trema
            a = i * 2 * math.pi / 12 + k * 0.2
            linea(t, (c + math.cos(a) * r * 0.8, c + math.sin(a) * r * 0.8), (c + math.cos(a) * r * 0.95, c + math.sin(a) * r * 0.95), 1.0, colore("white"), "luce")
        for i in range(5):                                 # le rose che cadono
            a = i * 1.26 + 0.4
            x, y0 = c + math.cos(a) * 32, c + math.sin(a) * 30
            y = y0 - max(0, (3 - k + (i % 3)) * 15)
            if y < 6:
                continue
            segmento(t, (x, y), (x + 5, y + 9), 1.0, 0.8, Rampa("green_d", "green_m", "green"), f"gambo{i}")
            punto(t, x, y, 3.6, VELLUTO, f"rosa{i}")
            punto(t, x - 0.6, y - 0.6, 1.2, None, f"rosa{i}", colore("pink"), separa=False)
    return fotogrammi(n, S, S, d)


def giostra(n=7, W=280, H=92):
    """Una marionetta lanciata in cerchio in fondo ai suoi fili: il braccio della giostra che spazza la sala."""
    from .figure.burattinaio import pupazzo

    def d(t, k, u):
        lungo = (0.45, 0.85, 1, 1, 0.95, 0.75, 0.4)[k] * (W - 44)
        cy = H / 2
        for dy in (-9, 0, 9):
            pti = [(6 + lungo * q / 8, cy + dy * q / 8 + math.sin(q * 0.8) * (6 if k % 2 else -4)) for q in range(9)]
            for a, b in zip(pti, pti[1:]):
                linea(t, a, b, 0.7, colore("grey_l"), f"filo{dy}")
        pupazzo(t, lungo + 14, cy - 12, "arlecchino" if k % 2 else "enel", k * 0.3, "pup", 1.9)
        for i in range(3):                                 # l'aria mossa
            a = 0.3 + i * 0.16
            segmento(t, (lungo - 10 - i * 22, cy + 30 - i * 3), (lungo + 14 - i * 22, cy + 36 - i * 4), 0.5, 1.8, None, f"aria{i}", colore_fisso=colore("cream"))
    return fotogrammi(n, W, H, d)


# --- Ombra di Nessuno ----------------------------------------------------------------------------------------------------
OMBRA_S = Rampa("ink", "ink", "navy")
OMBRA_V = Rampa("ink", "navy", "purple_d")


def tante(n=7, W=290, H=84):
    """Una delle ombre che si e' provata addosso: corre di traverso con la lama bassa, taglia e si sfilaccia."""
    def d(t, k, u):
        x = (26, 82, 146, 206, 250, 262, 268)[k]
        cy = H - 20
        sv = max(0, k - 4) / 2.0                           # svanisce
        for i in range(4):                                 # la scia di fumo
            q = x - 22 - i * 24
            if q > 4:
                segmento(t, (q, cy - 14 - i * 3), (q + 20, cy - 16 - i * 2), 0.8, 4.4 - i * 0.8, OMBRA_V, f"scia{i}")
        a = math.sin(k * 2.2) * 9
        c = OMBRA_S if k % 2 else OMBRA_V
        for s in (-1, 1):
            segmento(t, (x - 2, cy - 18), (x - 2 + s * a, cy - 2), 3.4 * (1 - sv * 0.6), 1.8, c, "corpo", uniti=("corpo",))
        segmento(t, (x - 3, cy - 18), (x + 9, cy - 36), 5.0 * (1 - sv * 0.6), 5.8 * (1 - sv * 0.6), c, "corpo", uniti=("corpo",))
        punto(t, x + 14, cy - 44, 5.6 * (1 - sv * 0.6), c, "corpo")
        segmento(t, (x + 8, cy - 48), (x + 22, cy - 47), 2.6, 2.0, OMBRA_V, "corpo", uniti=("corpo",))
        for dx in (1, 5):
            linea(t, (x + 12 + dx, cy - 44), (x + 14 + dx, cy - 44.5), 0.7, colore("white"), "corpo")
        if k < 5:                                          # la lama davanti, col filo bianco
            segmento(t, (x + 10, cy - 28), (x + 44, cy - 20), 2.4, 0.5, OMBRA_V, "lama")
            linea(t, (x + 14, cy - 28.5), (x + 42, cy - 21.5), 0.5, colore("white"), "lama")
    return fotogrammi(n, W, H, d)


def una_sola(n=7, W=210, H=400):
    """Un solo taglio per tutte: una falce di buio larga mezza sala, il filo bianco, i brandelli viola dietro."""
    cy = H / 2

    def d(t, k, u):
        fine = (-20, 46, 72, 72, 72, 72, 72)[k]
        inizio = (-72, -72, -72, -50, -14, 24, 54)[k]
        sp = (13, 17, 15, 12, 9, 6, 3)[k]
        passi = max(2, int((fine - inizio) / 5))
        for i in range(passi):
            a0, a1 = (math.radians(inizio + (fine - inizio) * (i + q) / passi) for q in (0, 1))
            g = math.sin((i + 0.5) / passi * math.pi) ** 0.6
            for r, l, col in ((150, sp * g, OMBRA_S), (150 + sp * g * 0.9, 1.4, None)):
                p0, p1 = (10 + math.cos(a0) * r, cy + math.sin(a0) * r), (10 + math.cos(a1) * r, cy + math.sin(a1) * r)
                segmento(t, p0, p1, max(0.6, l), max(0.6, l), col, "falce", uniti=("falce",), separa=col is not None,
                         colore_fisso=None if col else colore("white"))
        for i in range(9):                                 # brandelli
            a = math.radians(inizio + (fine - inizio) * (i + 0.5) / 9)
            r = 118 - k * 5 - (i % 3) * 8
            segmento(t, (10 + math.cos(a) * r, cy + math.sin(a) * r), (10 + math.cos(a - 0.14) * (r - 14), cy + math.sin(a - 0.14) * (r - 14)), 3.6 - k * 0.4, 0.5, OMBRA_V, f"br{i}")
    return fotogrammi(n, W, H, d)


def tua_forma(n=6, W=130, H=150):
    """Il tuo stesso fendente, fatto di buio: la stessa curva, il filo bianco."""
    cy = H / 2

    def d(t, k, u):
        inizio, fine = ((-62, -10), (-62, 40), (-46, 62), (-10, 62), (26, 62), (46, 62))[k]
        passi = max(2, int((fine - inizio) / 9))
        for i in range(passi):
            a0, a1 = (math.radians(inizio + (fine - inizio) * (i + q) / passi) for q in (0, 1))
            g = math.sin((i + 0.6) / passi * math.pi * 0.9) * (1 - k * 0.1)
            segmento(t, (6 + math.cos(a0) * 88, cy + math.sin(a0) * 66), (6 + math.cos(a1) * 88, cy + math.sin(a1) * 66), 1 + 7 * max(g, 0), 1 + 7 * max(g, 0), OMBRA_V, "arco", uniti=("arco",))
            linea(t, (6 + math.cos(a0) * 95, cy + math.sin(a0) * 71), (6 + math.cos(a1) * 95, cy + math.sin(a1) * 71), 0.8, colore("white"), "filo")
    return fotogrammi(n, W, H, d)


# --- Santa Quiete ---------------------------------------------------------------------------------------------------------
ACQUA = Rampa("blue_d", "blue", "cyan")
SPUMA = Rampa("grey", "grey_l", "white")


def bordata(n=9, W=760, H=110):
    """Una fila di cannonate che cammina: le palle cadono una dietro l'altra lungo la riga e alzano colonne di terra e fumo."""
    cy = H - 30

    def d(t, k, u):
        for i in range(8):
            x = 46 + i * 95
            e = k - i * 0.32
            if e < 0:
                continue
            if e < 1:                                      # la palla in arrivo
                punto(t, x - 8 * (1 - e), cy - 58 * (1 - e) - 6, 5.0, FERRO, f"palla{i}")
            elif e < 5.4:
                q = (e - 1) / 4.4
                for j in range(5):
                    a = math.radians(-150 + j * 30)
                    l = 16 + 34 * min(1, q * 2)
                    segmento(t, (x + math.cos(a) * 6, cy + math.sin(a) * 4), (x + math.cos(a) * l, cy + math.sin(a) * l * (1 - q * 0.5)), 6 * (1 - q) + 1, 2.4 * (1 - q) + 0.5, TERRA if j % 2 else SPUMA, f"col{i}{j}")
                if q < 0.3:
                    punto(t, x, cy, 9, LUCE_P, f"vampa{i}")
                segmento(t, (x - 10, cy + 5), (x + 10, cy + 5), 5, 5, None, f"cratere{i}", colore_fisso=colore("ink"))
                for j in range(4):
                    punto(t, x + (j - 1.5) * 9, cy + 10 + (j % 2) * 2, 3.6, TERRA, f"orlo{i}{j}")
    return fotogrammi(n, W, H, d)


def ancora_gettata(n=9, W=390, H=96):
    """L'ancora che vola in fondo alla catena, morde il terreno e torna indietro arando."""
    from .figure.ammiraglia_vuota import ancora

    def d(t, k, u):
        x = (90, 220, 330, 348, 348, 300, 220, 140, 70)[k]
        cy = H / 2 + (0, -12, -6, 0, 0, 0, 0, 0, 0)[k]
        for i in range(int((x - 20) / 9)):                 # la catena
            q = 12 + i * 9
            sag = math.sin(q / max(x, 1) * math.pi) * (10 if k in (0, 1) else 3)
            segmento(t, (q, H / 2 + sag), (q + 4, H / 2 + sag), 2.2 if i % 2 else 1.4, 2.2 if i % 2 else 1.4, FERRO, f"anello{i}")
        if k >= 5:                                         # il solco dell'aratura
            segmento(t, (x + 20, H / 2 + 6), (352, H / 2 + 6), 7, 5, TERRA, "solco")
            segmento(t, (x + 24, H / 2 + 6), (346, H / 2 + 6), 3, 2, None, "solco", separa=False, colore_fisso=colore("ink"))
        for i in range(10):
            if k in (3, 4) or k >= 5 and i < 5:
                a = i * 0.63
                punto(t, x + math.cos(a) * (20 + (k - 2) * 5 if k < 5 else 16), H / 2 + math.sin(a) * (16 + (k - 2) * 4 if k < 5 else 13), 4.2 - (k - 3) * 0.6, TERRA, f"zolla{i}")
        ancora(t, x, cy, s=2.3)
    return fotogrammi(n, W, H, d)


def alta_marea(n=7, W=760, H=120):
    """Un muro d'acqua largo quanto l'arena: si alza, la cresta si arriccia, passa e lascia il bagnato."""
    from .figure.ammiraglia_vuota import pezza

    def d(t, k, u):
        alto = (22, 58, 78, 70, 46, 22, 8)[k]
        base = H - 18
        m = 39
        cima = [(i * W / (m - 1), base - alto + math.sin(i * 0.9 + k) * 6 + (i % 3) * 2) for i in range(m)]
        pezza(t, cima + [(W, base + 10), (0, base + 10)], ACQUA, "onda", luce=0.0, buio=2.0)
        for q, col in ((0.35, "cyan"), (0.68, "blue_d")):
            for i in range(0, m - 1, 2):
                a, b = cima[i], cima[i + 1]
                linea(t, (a[0], a[1] + alto * q), (b[0] + 6, b[1] + alto * q + 2), 1.6, colore(col), "onda")
        if k < 6:
            for i in range(m - 1):
                r = 6.0 if i % 3 == 0 else 4.0
                segmento(t, cima[i], cima[i + 1], r * min(1, alto / 40), 3.4 * min(1, alto / 40), SPUMA, "cresta", uniti=("cresta", "onda"))
        for i in range(0, m, 2):                           # la schiuma al piede
            punto(t, i * W / (m - 1), base + 10 + (i % 4), 5.0 if k < 5 else 3.0, SPUMA, f"piede{i}")
    return fotogrammi(n, W, H, d)


def lanterna_mina(n=12, W=56, H=92):
    """Una lanterna che galleggia sulla nebbia: dondola, sfarfalla, e chi la tocca (o alla fine, da sola) la fa scoppiare."""
    cx, cy = W / 2, H - 18

    def d(t, k, u):
        dy = math.sin(k * 0.9) * 3
        for i in range(4):
            punto(t, cx - 15 + i * 10, cy + 2 + (i % 2) * 2, 5.0, SPUMA, f"nebbia{i}")
        if k < 10:
            forte = k % 3 == 0
            y = cy - 30 + dy
            for i in range(8 if forte else 0):
                a = i * math.pi / 4
                segmento(t, (cx + math.cos(a) * 14, y + math.sin(a) * 14), (cx + math.cos(a) * 21, y + math.sin(a) * 21), 1.6, 0.5, LUCE_P, f"raggio{i}")
            segmento(t, (cx, y - 13), (cx, y - 17), 4.0, 1.2, FERRO, "tetto")
            segmento(t, (cx, y - 7), (cx, y + 6), 7.5, 7.5, LUCE_P, "vetro", tappi=False)
            for dx in (-7, 0, 7):
                linea(t, (cx + dx, y - 8), (cx + dx, y + 7), 0.9, colore("ink"), "vetro")
            segmento(t, (cx - 7, y + 9), (cx + 7, y + 9), 2.2, 2.2, FERRO, "fondo")
        else:
            e = k - 9
            for i in range(10):
                a = i * 0.63
                segmento(t, (cx + math.cos(a) * 6 * e, cy - 28 + math.sin(a) * 6 * e), (cx + math.cos(a) * (12 + 7 * e), cy - 28 + math.sin(a) * (12 + 7 * e)), 4.0 / e, 0.6, LUCE_P, f"scoppio{i}")
    return fotogrammi(n, W, H, d)


# --- Uscio, la Belva dei Moli ----------------------------------------------------------------------------------------------
def riporto(n=8, W=420, H=84):
    """La corsa di un cane enorme: le orme bagnate una dietro l'altra, gli spruzzi e la polvere che gli resta dietro."""
    cy = H / 2

    def d(t, k, u):
        testa = min(1.0, (k + 1) / 4) * (W - 20)
        for i in range(11):
            x = 22 + i * 37
            eta = (testa - x) / 95
            if eta <= 0 or eta > 4.4 and i % 2:
                continue
            s = 1 if i % 2 else -1
            q = max(0.0, 1 - max(0, k - 4) / 4)
            segmento(t, (x, cy + s * 13), (x + 5, cy + s * 13), 5.0 * q + 0.5, 4.4 * q + 0.5, ACQUA, f"orma{i}")
            for e in (-1, 0, 1):
                punto(t, x + 13, cy + s * 13 + e * 4.5, 2.1 * q + 0.4, ACQUA, f"dito{i}{e}")
            if eta < 1.6:
                for j in range(4):
                    a = math.radians(-150 + j * 40)
                    segmento(t, (x + math.cos(a) * 8 * eta, cy + s * 13 + math.sin(a) * 10 * eta), (x + math.cos(a) * 15 * eta, cy + s * 13 + math.sin(a) * 17 * eta), 2.4, 0.6, SPUMA if j % 2 else TERRA, f"sp{i}{j}")
    return fotogrammi(n, W, H, d)


def scrollata(n=7, W=190, H=44):
    """Uno spruzzo d'acqua che parte dal pelo come una frustata: gocce grosse davanti, piccole dietro."""
    cy = H / 2

    def d(t, k, u):
        x = 16 + (W - 34) * min(1, (k + 0.6) / 4)
        q = 1 - max(0, k - 3) / 4
        segmento(t, (max(8, x - 74), cy), (x, cy), 1.0, 7.0 * q, ACQUA, "getto")
        punto(t, x + 4, cy, 8.0 * q, ACQUA, "getto")
        segmento(t, (x - 8, cy - 3), (x + 3, cy - 4), 1.6 * q, 1.2 * q, None, "getto", separa=False, colore_fisso=colore("white"))
        for i in range(6):
            y = cy + (-1) ** i * (6 + i * 1.7)
            segmento(t, (x - 14 - i * 12, y), (x - 7 - i * 12, y), 0.8, (3.0 - i * 0.3) * q, SPUMA if i % 2 else ACQUA, f"g{i}")
    return fotogrammi(n, W, H, d)


def chiamata(n=9, S=460):
    """L'ululato: archi che si allargano, spezzati, e dentro le impronte di un uomo che non arriva mai."""
    c = S / 2

    def d(t, k, u):
        for g in range(2):
            r = 18 + (S / 2 - 30) * ((k + 0.5) / n) - g * 26
            if r < 14:
                continue
            for i in range(12):
                a0 = i * 2 * math.pi / 12 + g * 0.26
                for j in range(3):
                    b0, b1 = a0 + j * 0.11, a0 + (j + 1) * 0.11
                    sp = (2.0, 3.6, 2.0)[j] * (1 - 0.4 * g)
                    segmento(t, (c + math.cos(b0) * r, c + math.sin(b0) * r), (c + math.cos(b1) * r, c + math.sin(b1) * r), sp, sp, Rampa("tan", "cream", "white"), f"arco{g}{i}", uniti=(f"arco{g}{i}",))
    return fotogrammi(n, S, S, d)


# --- Il Coccodrillo che rima ----------------------------------------------------------------------------------------------
ORO_N = Rampa("orange_d", "amber", "yellow", riflesso="white")


def strofa(n=7, W=76, H=130):
    """Una nota d'oro grossa come un'incudine cade a tempo, si schiaccia, rimbalza e si rompe in note piccole."""
    cx, cy = W / 2, H - 20

    def nota(t, x, y, s, sq, nome):
        segmento(t, (x - 4 * s, y), (x + 4 * s, y - 1 * s), 6.5 * s * sq, 5.5 * s * sq, ORO_N, nome)
        segmento(t, (x + 9 * s, y - 2 * s), (x + 9 * s, y - 34 * s / sq), 1.8 * s, 1.8 * s, ORO_N, nome, uniti=(nome,))
        segmento(t, (x + 9 * s, y - 34 * s / sq), (x + 20 * s, y - 24 * s / sq), 3.0 * s, 1.2 * s, ORO_N, nome, uniti=(nome,))

    def d(t, k, u):
        if k < 5:
            y, sq = ((cy - 62, 0.9), (cy - 4, 1.5), (cy - 26, 0.9), (cy - 8, 1.2), (cy - 6, 1.0))[k]
            for i in range(9 if k in (1, 3) else 0):       # la botta
                a = i * 0.7
                segmento(t, (cx + math.cos(a) * 19, cy + 3 + math.sin(a) * 9), (cx + math.cos(a) * 31, cy + 3 + math.sin(a) * 14), 2.4, 0.5, LUCE_P if i % 2 else TERRA, f"b{i}")
            nota(t, cx - 4, y, 1.0, sq, "nota")
        else:
            for i in range(5):
                a = -2.8 + i * 0.6
                r = 18 + (k - 5) * 14
                nota(t, cx + math.cos(a) * r - 4, cy + math.sin(a) * r, 0.42, 1.0, f"n{i}")
    return fotogrammi(n, W, H, d)


def morso(n=6, W=150, H=170):
    """Le mascelle d'osso di un coccodrillo grande come una porta si chiudono: clac."""
    cy = H / 2

    def d(t, k, u):
        ap = (58, 40, 3, 3, 6, 16)[k]
        sv = (1, 1, 1, 1, 0.7, 0.35)[k]
        for s in (-1, 1):
            b = cy + s * ap
            segmento(t, (8, cy + s * ap * 0.35), (W - 34, b), 5.0 * sv, 8.0 * sv, Rampa("teal_d", "green_d", "green_m"), f"masc{s}")
            segmento(t, (W - 34, b), (W - 18, b - s * 3), 8.0 * sv, 6.0 * sv, Rampa("teal_d", "green_d", "green_m"), f"masc{s}", uniti=(f"masc{s}",))
            for i in range(7):
                q = (i + 1) / 8
                x, y = 12 + (W - 40) * q, cy + s * (ap * (0.35 + 0.65 * q) - 4)
                x += 6 if s > 0 else 0
                segmento(t, (x, y), (x + 1, y - s * 15 * sv), 3.6 * sv, 0.5, Rampa("tan", "cream", "white"), f"dente{s}{i}")
        if k in (2, 3):
            for i in range(10):
                a = i * 0.63
                segmento(t, (W * 0.55 + math.cos(a) * 34, cy + math.sin(a) * 30), (W * 0.55 + math.cos(a) * (46 + k * 5), cy + math.sin(a) * (42 + k * 5)), 2.4, 0.5, LUCE_P, f"clac{i}")
    return fotogrammi(n, W, H, d)


def _battuta(raggio):
    def fa(n=6, S=0):
        S = int(raggio * 4 + 84)
        c = S / 2
        rng = np.random.RandomState(raggio)
        q = max(10, int(raggio * 0.62))
        alti = [0.45 + 0.55 * rng.rand() for _ in range(q)]

        def d(t, k, u):
            su = (0.5, 1.0, 0.85, 0.6, 0.35, 0.12)[k]
            for i in sorted(range(q), key=lambda i: math.sin(i * 2 * math.pi / q)):
                a = i * 2 * math.pi / q
                x, y = c + math.cos(a) * raggio * 2, c + math.sin(a) * raggio * 2
                h = 30 * su * alti[(i * 3 + k) % q]
                r = Rampa("purple_d", "purple", "pink") if i % 3 == 0 else Rampa("green_d", "green_m", "green") if i % 3 == 1 else ORO_N
                segmento(t, (x, y + 3), (x, y - h), 4.6, 4.6, r, f"barra{i}", tappi=False)
                segmento(t, (x - 4, y - h), (x + 4, y - h), 1.6, 1.6, Rampa("cream", "white", "white"), f"barra{i}", uniti=(f"barra{i}",))
        return fotogrammi(n, S, S, d)
    fa.__doc__ = f"La terra a tempo di musica: colonnine colorate che saltano in cerchio (raggio {raggio}), come un equalizzatore."
    return fa


def colpo_di_coda(n=6, W=170, H=330):
    """La coda che spazza: una mezzaluna verde con la cresta, le pietre che volano e un colpo di piatti."""
    cy = H / 2
    V = Rampa("teal_d", "green_d", "green_m")

    def d(t, k, u):
        a0, a1 = ((-98, -40), (-98, 40), (-60, 98), (10, 98), (55, 98), (80, 98))[k]
        m = max(2, int((a1 - a0) / 9))
        for i in range(m):
            b0, b1 = (math.radians(a0 + (a1 - a0) * (i + q) / m) for q in (0, 1))
            g = math.sin((i + 0.7) / m * math.pi * 0.85) * (1 - k * 0.1)
            P2 = lambda b, r: (30 + math.cos(b) * r, cy + math.sin(b) * r)
            segmento(t, P2(b0, 106), P2(b1, 106), 2 + 11 * max(g, 0), 2 + 11 * max(g, 0), V, "coda", uniti=("coda",))
            if i % 2 == 0:
                segmento(t, P2(b1, 116), P2(b1, 126), 3.4 * max(g, 0.2), 0.5, Rampa("teal_d", "green_m", "green"), f"cresta{i}")
        for i in range(8):
            a = math.radians(a1 - i * 14)
            r = 84 + (i * 37 % 40)
            if a1 - i * 14 > a0:
                punto(t, 30 + math.cos(a) * r, cy + math.sin(a) * r, 3.4 - k * 0.4, TERRA if i % 2 else SPUMA, f"sasso{i}")
    return fotogrammi(n, W, H, d)


# nome del foglio (senza "mossa_") -> (funzione, fotogrammi)
EFFETTI = {"imbastitura": (imbastitura, 7), "marea_di_ratti": (marea_di_ratti, 8), "punto_e_tiro": (punto_e_tiro, 7),
           "scucitura": (scucitura, 8),
           "radici_in_cerca": (radici_in_cerca, 7), "culla": (culla, 9), "ninna_nanna": (ninna_nanna, 8),
           "pioggia_di_libri": (pioggia_di_libri, 8), "cancellatura": (cancellatura, 12), "silenzio": (silenzio, 8), "chiudi_il_libro": (chiudi_il_libro, 8),
           "rintocco": (rintocco, 8), "rintocco_eco": (rintocco_eco, 8), "lapidi": (lapidi, 8), "fossa": (fossa, 9), "la_porta": (la_porta, 8),
           "sepoltura": (sepoltura, 9), "chiusura": (chiusura, 7),
           "trono_vuoto": (trono_vuoto, 1), "spade_dei_ladri": (spade_dei_ladri, 8), "manata": (manata, 9), "passo_del_gigante": (passo_del_gigante, 8),
           "scudo_va": (scudo_va, 8), "scudo_torna": (scudo_torna, 8), "tramonto": (tramonto, 6),
           "fili": (fili, 8), "botola": (botola, 9), "occhio_di_bue": (occhio_di_bue, 8), "giostra": (giostra, 7),
           "tante": (tante, 7), "una_sola": (una_sola, 7), "tua_forma": (tua_forma, 6),
           "bordata": (bordata, 9), "ancora_gettata": (ancora_gettata, 9), "alta_marea": (alta_marea, 7), "lanterna_mina": (lanterna_mina, 12),
           "riporto": (riporto, 8), "scrollata": (scrollata, 7), "chiamata": (chiamata, 9),
           "strofa": (strofa, 7), "morso": (morso, 6), **{f"battuta_{r}": (_battuta(r), 6) for r in (26, 56, 86, 116)}, "colpo_di_coda": (colpo_di_coda, 6)}
