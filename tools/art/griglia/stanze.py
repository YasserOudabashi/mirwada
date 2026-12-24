"""Le stanze degli interni a griglia (US-8C36), 64 px per casella: pavimento, pareti viste di fronte, cima dei muri, soppalchi, scale,
passerelle e acqua, da una pianta a caratteri. Ogni interno ha il suo stile (STILI): materiali, colori, zerbino, angoli tondi.

Legenda della pianta: # muro, . pavimento, "," secondo pavimento, + soglia di un passaggio, ~ acqua, ^ il salto di un soppalco (sopra il
piano alto, sotto quello basso: non si passa), = scala se tocca un ^, passerella altrimenti, o buio (un vuoto nel pavimento).
La parete segue la forma del pavimento pixel per pixel: una stanza tonda o uno scafo hanno i muri curvi ("tondo": raggio in pixel).
3 toni per materiale, contorno #181425, luce in alto a sinistra: niente retini."""
import numpy as np
from PIL import Image, ImageFilter

from .case import K, SCURO
from .pixel import Rampa, colore

PX = 64
ALTA = 84                      # quanto e' alta una parete vista di fronte (meno, se dietro c'e' un'altra stanza)
CIMA = 11                      # lo spessore della cima dei muri
PIEDI = set(".,=+")

R = {**K,
     "assi_c": Rampa("brown", "tan", "cream"), "assi_m": Rampa("brown_d", "brown", "tan"), "assi_s": Rampa("brown_dd", "brown_d", "brown"), "assi_g": Rampa("slate_d", "slate", "grey"),
     "marmo": Rampa("grey", "grey_l", "white"), "ardesia_p": Rampa("navy", "slate_d", "slate"), "notte": Rampa("ink", "navy", "slate_d"), "muschio": Rampa("teal_d", "green_d", "green_m"),
     "sabbia": Rampa("brown", "tan", "cream"), "viola_s": Rampa("ink", "navy", "purple_d"), "salvia": Rampa("teal_d", "green_d", "green_m"), "terracotta": Rampa("red_d", "rust", "orange_d"),
     "carbone": Rampa("ink", "brown_dd", "slate_d"), "neve": Rampa("grey", "grey_l", "white"), "nebbia": Rampa("slate", "grey", "grey_l"), "vino": Rampa("brown_dd", "red_d", "red"),
     "carta_a": Rampa("blue_d", "slate", "grey"), "rosa": Rampa("skin_m", "skin_l", "cream"), "oliva": Rampa("green_d", "green_m", "green"), "petrolio": Rampa("navy", "teal_d", "green_d")}

_CASO = np.random.RandomState(1136).rand(211, 211)


def _d(i, j):
    return _CASO[np.asarray(j, int) % 211, np.asarray(i, int) % 211]


def _macchie(X, Y, g):
    """Macchie larghe e morbide (0..1): il caso interpolato fra punti distanti g pixel."""
    x, y = X / g, Y / g
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (_d(i, j) * (1 - u) + _d(i + 1, j) * u) * (1 - v) + (_d(i, j + 1) * (1 - u) + _d(i + 1, j + 1) * u) * v


# --- tessiture: da (X, Y) al tono 0 (ombra), 1 (base), 2 (luce) ----------------------------------------------------------------

def _toni(scuro, chiaro):
    return np.where(scuro, 0, np.where(chiaro, 2, 1))


def assi(X, Y, largo=16, lungo=112, vert=False):
    A, B = (X, Y) if vert else (Y, X)
    i = A // largo
    b = B + (_d(i, 7) * lungo).astype(int)
    v = _d(i, b // lungo + 40)
    vena = (_d(i * 5 + A % largo // 3, b // 13) > 0.9) & (A % largo > 2) & (A % largo < largo - 2)
    chiodo = ((b % lungo == 4) | (b % lungo == lungo - 5)) & ((A % largo == 4) | (A % largo == largo - 5))
    return _toni((A % largo == 0) | (b % lungo == 0) | vena | chiodo | (v < 0.03), (A % largo == 1) | (v > 0.9))


def spina(X, Y, largo=12):
    """Parquet a spina di pesce."""
    u = np.where((X // 24) % 2 == 0, X + Y, X - Y)
    i = u // largo
    return _toni((u % largo == 0) | (X % 24 == 0), (u % largo == 1) | (_d(i, X // 24) > 0.76))


def lastre(X, Y, bw=32, bh=32, sfalsa=True, varia=0.2):
    j = Y // bh
    x = X + (j % 2) * (bw // 2) * sfalsa
    v = _d(x // bw, j)
    return _toni((Y % bh == 0) | (x % bw == 0) | (v < varia * 0.6), (Y % bh == 1) | (x % bw == 1) | (v > 1 - varia))


def esagoni(X, Y, r=16):
    """Piastrelle a sei lati."""
    h = r * 2
    j = Y // (r + r // 2)
    x = X + (j % 2) * r
    i, xx, yy = x // h, x % h - r, Y % (r + r // 2)
    bordo = (np.abs(xx) >= r - 1) & (yy >= r // 2) | (np.abs(np.abs(xx) - (r - yy * 2)) < 1.6) & (yy < r // 2)
    v = _d(i, j)
    return _toni(bordo | (v < 0.1), (v > 0.76) | (yy == r // 2 + 1))


def terra(X, Y):
    m, s = _macchie(X, Y, 26), _d(X // 2, Y // 2)
    return _toni((m < 0.3) & (s > 0.4) | (s < 0.012), (m > 0.72) & (s > 0.45) | (s > 0.985))


def erba(X, Y):
    m, g = _macchie(X, Y, 34), _d(X // 2, Y // 5)
    return _toni((g < 0.13) | (m < 0.26) & (g < 0.5), (g > 0.86) | (m > 0.74) & (g > 0.55))


def roccia(X, Y):
    m, f = _macchie(X, Y, 40), _macchie(X + 300, Y * 2, 15)
    crepa = np.abs(_macchie(X + 90, Y + 40, 30) - 0.5) < 0.012
    return _toni(crepa | (m < 0.34) & (f < 0.55), (m > 0.62) & (f > 0.5))


def stuoia(X, Y):
    k = (X // 6 + Y // 6) % 2
    return _toni(np.where(k == 0, X % 6 == 0, Y % 6 == 0), np.where(k == 0, X % 6 == 2, Y % 6 == 2))


def scacchi(X, Y, lato=32):
    k = (X // lato + Y // lato) % 2 == 0
    v = _d(X // lato, Y // lato)
    return _toni(~k, k & (v > 0.7) | k & (Y % lato == 0))


def mosaico(X, Y):
    v = _d(X // 8, Y // 8)
    m = np.sin(X / 40.0) + np.cos(Y / 34.0)
    return _toni((X % 8 == 0) | (Y % 8 == 0) | (v < 0.12), (m > 0.7) & (v > 0.35))


PAVIMENTI = {"assi": assi, "assi_v": lambda X, Y: assi(X, Y, vert=True), "assi_l": lambda X, Y: assi(X, Y, largo=24, lungo=170), "spina": spina, "lastre": lastre,
             "lastroni": lambda X, Y: lastre(X, Y, 64, 48), "cotto": lambda X, Y: lastre(X, Y, 24, 24, False), "esagoni": esagoni, "terra": terra, "erba": erba, "roccia": roccia, "stuoia": stuoia,
             "scacchi": scacchi, "mosaico": mosaico, "listelli": lambda X, Y: assi(X, Y, largo=10, lungo=64), "ciottoli": lambda X, Y: esagoni(X, Y, 8)}


# --- pareti: ly = altezza dal piede (0 in basso); rende i toni e, se c'e', una seconda rampa con la sua maschera --------------------

def m_intonaco(X, ly, h):
    m = _macchie(X, ly + 500, 30)
    return _toni((m < 0.22) | (ly > h - 9), m > 0.7), None


def m_assi(X, ly, h):
    return np.where(ly > h - 8, 0, assi(X, ly, largo=12, lungo=300, vert=True)), None


def m_scafo(X, ly, h):
    """Il fasciame di una barca: corsi orizzontali, chiodi, costole ogni due caselle."""
    t = _toni((ly % 14 == 0) | (ly > h - 8), ly % 14 == 13)
    chiodo = (X % 40 == 6) & (ly % 14 == 7)
    return np.where(chiodo, 0, t), (X + 10) % 128 < 13


def m_mattoni(X, ly, h):
    return np.where(ly > h - 8, 0, lastre(X, ly, 20, 10, True, 0.3)), None


def m_pietra(X, ly, h):
    return np.where(ly > h - 8, 0, lastre(X, ly, 34, 18, True, 0.3)), None


def m_tronchi(X, ly, h):
    k = ly % 15
    testa = (X % 240 < 3)
    return _toni((k < 3) | (ly > h - 7) | testa, (k > 9) & (k < 13)), None


def m_libri(X, ly, h):
    """Scaffali fino al soffitto: i dorsi sono la seconda rampa (colori diversi, in stanza())."""
    k = ly % 25
    dorso = (k > 4) & (k < 14 + (_d(X // 6, ly // 25) * 9).astype(int)) & (X % 6 != 0) & (X % 64 > 3)
    return _toni(~dorso & (k > 4) | (k == 0), k == 4), dorso


def m_radici(X, ly, h):
    x = X + (np.sin(ly / 11.0 + X // 40) * 5).astype(int)
    k = x % 11
    return _toni((k < 2) | (ly > h - 6), (k > 3) & (k < 6)), _macchie(X, ly, 16) > 0.72


def m_roccia(X, ly, h):
    return np.where(ly > h - 6, 0, roccia(X, ly)), None


def m_carta(X, ly, h):
    """Carta da parati a righe sopra, boiserie sotto (la seconda rampa)."""
    bo = ly < 28
    return np.where(bo, _toni((X % 16 == 0) | (ly == 24) | (ly < 4), (X % 16 == 1) | (ly > 25)), _toni((X % 20 == 0) | (ly > h - 7), X % 20 < 9)), bo


def m_fiori(X, ly, h):
    j = ly // 16
    x = X + (j % 2) * 10
    f = (np.abs(x % 20 - 10) + np.abs(ly % 16 - 8)) < 4
    bo = ly < 24
    return np.where(bo, _toni((X % 14 == 0) | (ly == 20), (X % 14 == 1) | (ly > 21)), _toni((ly > h - 7), f)), bo


def m_nebbia(X, ly, h):
    m = _macchie(X, ly * 2, 40) + ly / h * 0.35
    return _toni(m < 0.4, m > 0.75), None


def m_tenda(X, ly, h):
    k = (X + (np.sin(ly / 26.0) * 2).astype(int)) % 18
    return _toni(k < 4, (k > 7) & (k < 12)), ly < 5


MURI = {"intonaco": m_intonaco, "assi": m_assi, "scafo": m_scafo, "mattoni": m_mattoni, "pietra": m_pietra, "tronchi": m_tronchi, "libri": m_libri, "radici": m_radici, "roccia": m_roccia,
        "carta": m_carta, "fiori": m_fiori, "nebbia": m_nebbia, "tenda": m_tenda}
LIBRI = ("red_d", "blue_d", "green_m", "purple_d", "amber", "teal_d", "rust", "cream")

# pavimento, secondo pavimento, muro (e la rampa del suo rivestimento), cima dei muri, zerbino, angoli tondi
STILI = {}


def stile(nome, pav, muro, pav2=None, riv=None, cima="legno_s", zerbino=("red_d", "red"), tondo=0, alzata=None, scala=None):
    STILI[nome] = {"pav": pav, "pav2": pav2 or pav, "muro": muro, "riv": riv, "cima": cima, "zerbino": zerbino, "tondo": tondo, "alzata": alzata or ("assi", "assi_s"), "scala": scala or "assi_m"}


def _tinta(toni, rampa):
    r = np.array([colore_ for colore_ in R[rampa].toni])
    return r[toni]


def _scurisci(img, m):
    fatti = np.zeros(m.shape, bool)
    for a, b in SCURO.items():
        s = m & ~fatti & (img == colore(a)).all(-1)
        img[s] = colore(b)
        fatti |= s


def _allarga(m, n):
    im = Image.fromarray((m * 255).astype(np.uint8))
    return np.array(im.filter(ImageFilter.MaxFilter(2 * n + 1))) > 127


def _bordo(m, fuori):
    """I pixel di `fuori` che toccano m (4 vicini)."""
    d = np.zeros_like(m)
    d[1:] |= m[:-1]
    d[:-1] |= m[1:]
    d[:, 1:] |= m[:, :-1]
    d[:, :-1] |= m[:, 1:]
    return d & fuori


def stanza(doc):
    """La stanza senza arredi: un'immagine RGB grande quanto la pianta, 64 px per casella."""
    st = STILI[doc["stile"]]
    mappa = doc["mappa"]
    h, w = len(mappa), len(mappa[0])
    H, W = h * PX, w * PX
    Y, X = np.mgrid[0:H, 0:W]
    ch = np.array([list(r) for r in mappa])
    casella = ch[Y // PX, X // PX]

    # dove si sta: tutto quello che non e' muro (acqua, salti e buio compresi), con gli angoli tondi se lo stile li vuole
    aperto = casella != "#"
    sx, sy = doc["spawn"]
    uscita = next(((dx, dy) for dx, dy in ((0, 1), (-1, 0), (1, 0), (0, -1)) if 0 <= sx + dx < w and 0 <= sy + dy < h and mappa[sy + dy][sx + dx] == "#"), None)
    if st["tondo"]:
        im = Image.fromarray((aperto * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(st["tondo"]))
        aperto = np.array(im) > 127
        casella = np.where(aperto & (casella == "#"), ".", casella)
    porta = np.zeros((H, W), bool)
    if uscita and uscita != (0, -1):                             # il varco nel muro, largo tre quarti di casella
        ux, uy = sx + uscita[0], sy + uscita[1]
        if uscita[0] == 0:
            porta = (np.abs(X - (ux + 0.5) * PX) < 24) & (Y >= uy * PX - 20) & (Y < uy * PX + CIMA + 9)
        else:
            porta = (np.abs(Y - (uy + 0.62) * PX) < 24) & ((X >= ux * PX - 20) if uscita[0] > 0 else (X < (ux + 1) * PX + 20)) \
                & ((X < ux * PX + CIMA + 9) if uscita[0] > 0 else (X >= (ux + 1) * PX - CIMA - 9))
    pieno = aperto | porta

    # la parete vista di fronte: i pixel sopra il bordo nord del pavimento
    giu = np.full((H, W), 9999, int)                             # quanti pixel sotto comincia il pavimento
    corr = np.full(W, 9999, int)
    for y in range(H - 1, -1, -1):
        corr = np.where(aperto[y], 0, corr + 1)
        giu[y] = corr
    su = np.full((H, W), 9999, int)
    corr = np.full(W, 9999, int)
    for y in range(H):
        corr = np.where(pieno[y], 0, corr + 1)
        su[y] = corr
    fronte = ~pieno & (giu <= ALTA) & (su > CIMA)
    cima = _allarga(pieno | fronte, CIMA) & ~pieno & ~fronte

    img = np.zeros((H, W, 3), np.uint8)
    img[:] = colore("ink")

    # --- pavimenti
    for car, voce in ((".", st["pav"]), (",", st["pav2"])):
        m = pieno & (casella == car) if car == "," else pieno
        if m.any():
            img[m] = _tinta(PAVIMENTI[voce[0]](X, Y), voce[1])[m]
    if (casella == ",").any():                                   # il bordo fra i due pavimenti
        due = pieno & (casella == ",")
        img[_bordo(due, pieno & ~due)] = colore("ink")

    # --- i materiali di una stanza sola ("materiali": [{rect, pav, muro, riv}] nei dati dell'interno)
    zone = doc.get("materiali", [])
    for z in zone:
        if "pav" in z:
            x0, y0, zw, zh = z["rect"]
            m = pieno & (casella != ",") & (X >= x0 * PX) & (X < (x0 + zw) * PX) & (Y >= y0 * PX) & (Y < (y0 + zh) * PX)
            img[m] = _tinta(PAVIMENTI[z["pav"][0]](X, Y), z["pav"][1])[m]

    # --- acqua e vuoti
    for car, voce in (("~", None), ("o", None)):
        m = pieno & (casella == car)
        if not m.any():
            continue
        if car == "o":
            img[m] = colore("ink")
            bordo = _bordo(pieno & ~m, m)
            for _ in range(5):
                img[bordo] = R[st["cima"]].toni[0]
                bordo |= _bordo(bordo, m)
        else:
            onda = np.sin(X / 13.0 + np.sin(Y / 9.0) * 2) * 3
            t = _toni(_macchie(X, Y, 40) < 0.35, ((Y + onda).astype(int) % 17 == 0) & (_macchie(X, Y, 22) > 0.45))
            img[m] = _tinta(t, "acqua")[m]
            riva = _bordo(pieno & ~m, m)
            img[riva] = colore("ink")
            for k, c in ((2, "white"), (4, "cyan")):
                r2 = _bordo(_allarga(pieno & ~m, k - 1), m & ~_allarga(pieno & ~m, k - 1))
                img[r2] = colore(c)

    # --- ombre sul pavimento: sotto le pareti e lungo il muro a ovest
    muro = ~pieno
    om = np.zeros((H, W), bool)
    for k in range(1, 12):
        om[k:] |= muro[:-k]
        if k < 8:
            om[:, k:] |= muro[:, :-k]
    _scurisci(img, om & pieno & (casella != "o") & ~porta)

    # --- salti e scale
    for y, riga in enumerate(mappa):
        for x, c in enumerate(riga):
            q = (slice(y * PX, (y + 1) * PX), slice(x * PX, (x + 1) * PX))
            yy, xx = Y[q] - y * PX, X[q] - x * PX
            vicini = [mappa[y + b][x + a] if 0 <= y + b < h and 0 <= x + a < w else "#" for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))]
            sub = img[q]
            ok = pieno[q]
            if c == "^":
                faccia = (yy >= 22) & ok
                kind, rampa = st["alzata"]
                t = MURI[kind](X[q], 42 - (yy - 22), 60)[0]
                sub[faccia] = _tinta(t, rampa)[faccia]
                sub[ok & (yy >= 17) & (yy < 22)] = R[st["cima"]].toni[2]
                sub[ok & ((yy == 16) | (yy == 22) | (yy == 63))] = colore("ink")
                _scurisci(sub, ok & (yy > 22) & (yy < 28))
            elif c == "=":
                r = R[st["scala"]].toni
                if "^" in vicini:                                # scala: gradini di fronte
                    k = yy % 13
                    sub[ok] = np.where((k < 7)[..., None], r[2], np.where((k < 11)[..., None], r[1], r[0]))[ok]
                    sub[ok & ((xx < 4) | (xx > 59))] = r[0]
                    sub[ok & ((xx == 4) | (xx == 59) | (k == 12))] = colore("ink")
                else:                                            # passerella: assi di traverso alla direzione
                    oriz = vicini[0] in "=.,+" and vicini[1] in "=.,+"
                    a, b = (xx, yy) if oriz else (yy, xx)
                    v = _d(a // 11 + x * 7, y * 5 + 3)
                    t = np.where((a % 11 == 0)[..., None], colore("ink"), np.where((v > 0.7)[..., None], r[2], np.where((v < 0.2)[..., None], r[0], r[1])))
                    m = ok & (b > 7) & (b < 57)
                    sub[m] = t[m]
                    sub[ok & ((b == 7) | (b == 57))] = colore("ink")
                    sub[ok & (b > 57) & (b < 61)] = colore("navy")
            elif c == "+":                                       # la soglia: un'asse di legno di traverso
                r = R["assi_s"].toni
                m = ok & ((np.abs(xx - 32) < 9) if vicini[2] == "#" and vicini[3] == "#" else (np.abs(yy - 32) < 9))
                e = ok & ((np.abs(np.abs(xx - 32) - 9) < 1) if vicini[2] == "#" and vicini[3] == "#" else (np.abs(np.abs(yy - 32) - 9) < 1))
                sub[m] = r[1]
                sub[e] = colore("ink")

    # --- pareti di fronte
    ly = giu - 1
    alta = np.minimum(ALTA, giu + su - 1 - CIMA)
    piede = Y + giu                                              # la riga del pavimento sotto ogni pixel di parete
    for z in [{"muro": st["muro"], "riv": st["riv"]}] + [z for z in zone if "muro" in z]:
        fr = fronte
        if "rect" in z:
            x0, y0, zw, zh = z["rect"]
            fr = fronte & (X >= x0 * PX) & (X < (x0 + zw) * PX) & (piede >= y0 * PX) & (piede < (y0 + zh) * PX)
        kind, rampa = z["muro"]
        t, due = MURI[kind](X, ly, alta)
        img[fr] = _tinta(t, rampa)[fr]
        if kind == "libri":
            d = _d(X // 6 + 11, ly // 25 + 3)
            for k, c in enumerate(LIBRI):
                m = fr & due & ((d * len(LIBRI)).astype(int) == k)
                img[m] = colore(c)
                _scurisci(img, m & (X % 6 == 5))
        elif due is not None and z.get("riv"):
            m = fr & due
            img[m] = _tinta(t, z["riv"])[m]
    ov = np.zeros((H, W), bool)                                  # il lato in ombra: dove la parete gira a est
    for k in range(1, 9):
        ov[:, k:] |= ~fronte[:, :-k]
    _scurisci(img, fronte & ov & (ly > 5))
    zocc = fronte & (ly < 5)
    img[zocc] = R[st["cima"]].toni[1]
    img[fronte & (ly == 5)] = colore("ink")

    # --- cima dei muri
    r = R[st["cima"]].toni
    img[cima] = r[1]
    img[_bordo(pieno | fronte, cima)] = colore("ink")
    luce = cima & ~_bordo(pieno | fronte, cima)
    img[_bordo(_allarga(pieno | fronte, 1), luce)] = r[2]
    img[_bordo(~(cima | pieno | fronte), cima)] = r[0]
    img[_bordo(pieno, fronte)] = colore("ink")
    img[_bordo(cima, fronte)] = colore("ink")

    # --- l'uscita: zerbino, o scala a pioli se si esce verso l'alto
    if uscita == (0, -1):
        cx, y1 = sx * PX + 32, sy * PX
        buio = (np.abs(X - cx) < 17) & (Y < y1 - 2) & (Y > y1 - ALTA + 6)
        img[buio] = colore("ink")
        for gx in (cx - 14, cx + 12):
            img[buio & (X >= gx) & (X < gx + 3)] = colore("brown")
        img[buio & (np.abs(X - cx) < 13) & ((y1 - Y) % 11 < 3)] = colore("tan")
    elif uscita:
        a, b = st["zerbino"]
        zx, zy = sx * PX + 32, sy * PX + (40 if uscita[0] == 0 else 34)
        z = (np.abs(X - zx) < 23) & (np.abs(Y - zy) < 14)
        img[z] = colore(a)
        img[z & ((Y - zy) % 6 < 2) & (np.abs(X - zx) < 17)] = colore(b)
        img[z & ((np.abs(X - zx) == 22) | (np.abs(Y - zy) == 13))] = colore("ink")
    return img


# --- gli stili: uno per interno, dalla storia di chi ci sta -------------------------------------------------------------------

stile("casa_registro", ("assi_l", "assi_c"), ("carta", "carta"), pav2=("cotto", "terracotta"), riv="salvia", cima="legno", zerbino=("blue_d", "cream"), alzata=("assi", "salvia"), scala="assi_m")
