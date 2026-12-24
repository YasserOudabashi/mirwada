"""Le cose dei luoghi, seconda parte (US-8C13): cimitero, cattedrale, Archivio, isole, Frontiera, passo, campagna. Ognuna racconta un
pezzo di data/lore/storia.json: la fossa che nessuno sa per chi e', gli stivali di chi scese dalla nave a cercare la corrente,
le porte senza stanza. Stesse regole di scena.py, che le aggiunge al suo elenco."""
import numpy as np

from .case import K
from .figure import _libera as L
from .pixel import Rampa, colore, segmento
from .scena import _d, piatto

LAPIDE = {"c": Rampa("slate", "grey", "grey_l"), "s": Rampa("slate_d", "slate", "grey")}
OSSO = K["carta"]


def _erba(d, x0, x1, n, seme=0):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        segmento(d.t, (x, d.terra_y + 1), (x + (i % 3) - 1, d.terra_y - 6 - (i * 5 + seme) % 6), 1.8, 0.5, K["foglia"], f"erba{i}")


def _edera(d, x, su):
    """L'edera che sale da un angolo."""
    for i in range(int(su / 5)):
        t = i / (su / 5)
        L.punto(d.t, x + 4 + np.sin(i * 1.3) * 7 * (1 - t * 0.3), d.terra_y - 3 - i * 5, 5.4 - 2.6 * t, K["foglia"], "edera", uniti=("edera",))


def _scritta(d, x, y, w, n=3, c="slate_d"):
    for i in range(n):
        d.rett(int(x - w / 2 + (i % 2) * 2), int(y + i * 5), int(w - (i % 2) * 4 - (i == n - 1) * w * 0.4), 1, colore(c), "scritta", separa=False)


def _fiamma(d, x, y, s=1.0, nome="fiamma"):
    segmento(d.t, (x, y), (x + 1, y - 10 * s), 3.6 * s, 0.8 * s, K["brace"], nome)
    segmento(d.t, (x, y), (x, y - 4 * s), 1.6 * s, 0.6 * s, None, nome, separa=False, colore_fisso=colore("white"))


# --- cimitero ---------------------------------------------------------------------------------------------------------------
def lapide_tonda():
    d = _d(1, 50, 601)
    b, x = d.terra_y, d.cx
    d.muro(d.qua(x - 15, b - 34, 30, 34) | d.ell(x, b - 34, 15, 13), LAPIDE["c"], "lapide", bw=40, bh=40, varia=0)
    d.ombra(d.qua(x + 8, b - 46, 8, 46))
    _scritta(d, x, b - 32, 18)
    _erba(d, x - 18, x + 18, 5)
    return d


def lapide_storta():
    d = _d(1, 50, 602)
    b, x = d.terra_y, d.cx
    d.muro(d.poli((x - 9, b), (x - 18, b - 36), (x - 3, b - 46), (x + 11, b - 41), (x + 19, b)), LAPIDE["s"], "lapide", bw=50, bh=50, varia=0)
    L.riga(d.t, (x - 12, b - 34), (x + 2, b - 14), 0.8, "navy", "lapide")
    L.riga(d.t, (x + 2, b - 14), (x - 2, b - 4), 0.8, "navy", "lapide")
    d.muschio(x - 14, b - 40, 22, 14, 4, K["foglia"], "muschio")
    _erba(d, x - 18, x + 20, 5, 3)
    return d


def lapide_croce():
    """La croce di ferro battuto, coi fiori freschi."""
    d = _d(1, 60, 603)
    b, x = d.terra_y, d.cx
    d.muro(d.qua(x - 13, b - 10, 26, 10), LAPIDE["c"], "base", bw=30, bh=30, varia=0)
    segmento(d.t, (x, b - 10), (x, b - 54), 2.4, 2.4, K["nero"], "croce")
    segmento(d.t, (x - 13, b - 40), (x + 13, b - 40), 2.2, 2.2, K["nero"], "croce", uniti=("croce",))
    for q in ((x, b - 56), (x - 15, b - 40), (x + 15, b - 40)):
        L.punto(d.t, *q, 3.2, K["nero"], "croce", uniti=("croce",))
    for i, c in enumerate(("rosso", "bianco", "ottone")):
        segmento(d.t, (x - 7 + i * 6, b - 1), (x - 9 + i * 7, b - 11), 1, 1, K["foglia"], f"g{i}")
        L.punto(d.t, x - 9 + i * 7, b - 13, 3.2, K[c], f"f{i}")
    return d


def lapide_doppia():
    """Due nomi, una sola data scritta."""
    d = _d(2, 50, 604)
    b, x = d.terra_y, d.cx
    for e in (-1, 1):
        d.muro(d.qua(x + e * 17 - 16, b - 32, 32, 32) | d.ell(x + e * 17, b - 32, 16, 10), LAPIDE["c"], f"lap{e}", bw=50, bh=50, varia=0)
    _scritta(d, x - 17, b - 30, 20)
    _scritta(d, x + 17, b - 30, 20, 1)
    segmento(d.t, (x - 8, b - 19), (x + 8, b - 19), 2.2, 2.2, K["ottone"], "mani")
    d.ombra(d.qua(x + 25, b - 44, 9, 44))
    _erba(d, x - 36, x + 36, 8)
    return d


def fossa_aperta():
    """L'ultima fossa del Primo Necroforo: scavata, con la pala piantata, e nessuno sa per chi e'."""
    d = _d(3, 60, 605)
    b, x = d.terra_y, d.cx
    d.posa(d.poli((x - 62, b), (x - 54, b - 34), (x + 24, b - 34), (x + 32, b)), d._tre(K["terra_c"], d._dado(d.X // 3, d.Y // 2) < 0.4, d._dado(d.X // 3, d.Y // 2) > 0.9), "orlo")
    d.posa(d.poli((x - 52, b - 4), (x - 46, b - 29), (x + 17, b - 29), (x + 23, b - 4)), d._tre(Rampa("ink", "ink", "brown_dd"), d.Y > 0, d.Y < b - 25), "buca")
    r = np.random.RandomState(4)
    for i in range(16):
        L.punto(d.t, x + 58 + r.randn() * 12, b - 7 - abs(r.randn()) * 6 - (i % 4) * 5, 8, K["terra_c"], "mucchio", uniti=("mucchio",))
    segmento(d.t, (x + 52, b - 22), (x + 44, b - 70), 2, 1.8, K["legno_c"], "manico")
    segmento(d.t, (x + 38, b - 71), (x + 50, b - 69), 2, 2, K["legno_c"], "manico", uniti=("manico",))
    L.pezza(d.t, [(x + 46, b - 30), (x + 58, b - 28), (x + 57, b - 12), (x + 50, b - 8), (x + 46, b - 14)], K["ferro"], "pala")
    d.muro(d.qua(x - 26, b - 66, 26, 32) | d.ell(x - 13, b - 66, 13, 8), LAPIDE["c"], "lapide", bw=40, bh=40, varia=0)
    return d


def angelo():
    """L'angelo che piange: qualcuno gli ha messo una sciarpa."""
    d = _d(2, 110, 606)
    b, x = d.terra_y, d.cx
    k = LAPIDE["c"]
    d.muro(d.qua(x - 24, b - 28, 48, 28), LAPIDE["s"], "dado", bw=24, bh=14)
    d.rett(x - 27, b - 32, 54, 5, colore("grey"), "cimasa", separa=True)
    for e in (-1, 1):                                  # le ali
        for i in range(5):
            segmento(d.t, (x + e * 6, b - 82), (x + e * (34 - i * 3), b - 104 + i * 13), 5, 2.4, k, f"ala{e}", uniti=(f"ala{e}",))
    L.pezza(d.t, [(x - 9, b - 88), (x + 9, b - 88), (x + 16, b - 33), (x - 16, b - 33)], k, "veste")
    for q in (-6, 2, 8):
        L.riga(d.t, (x + q * 0.6, b - 74), (x + q, b - 36), 0.8, "slate", "veste")
    L.punto(d.t, x, b - 96, 9, k, "testa")
    for e in (-1, 1):                                  # le mani sul viso
        segmento(d.t, (x + e * 15, b - 72), (x + e * 5, b - 90), 3.6, 3, k, f"br{e}")
    segmento(d.t, (x - 9, b - 79), (x + 9, b - 79), 3.2, 3.2, K["rosso"], "sciarpa")
    segmento(d.t, (x + 7, b - 78), (x + 11, b - 56), 3.2, 2.6, K["rosso"], "sciarpa", uniti=("sciarpa",))
    d.muschio(x - 24, b - 30, 48, 20, 6, K["foglia"], "muschio")
    return d


def letto_di_pietra():
    """Il letto dove si addormento' per far riposare il mondo: le coperte sono ancora tirate da una parte."""
    d = _d(3, 60, 607)
    b, x = d.terra_y, d.cx
    d.muro(d.qua(x - 78, b - 66, 26, 66) | d.ell(x - 65, b - 66, 13, 10), LAPIDE["s"], "testata", bw=26, bh=16)
    d.muro(d.qua(x - 56, b - 24, 122, 24), LAPIDE["s"], "base", bw=30, bh=12)
    d.muro(d.qua(x + 62, b - 38, 14, 38), LAPIDE["s"], "piedi", bw=20, bh=16)
    L.pezza(d.t, [(x - 54, b - 44), (x + 64, b - 40), (x + 64, b - 22), (x - 54, b - 22)], K["bianco"], "lenzuolo")
    L.pezza(d.t, [(x - 10, b - 46), (x + 66, b - 42), (x + 66, b - 8), (x + 30, b - 2), (x + 6, b - 14), (x - 22, b - 30)], Rampa("ink", "navy", "purple_d"), "coperta")
    for i in range(9):
        q = (x - 2 + (i * 23 % 62), b - 38 + (i * 11 % 26))
        L.riga(d.t, q, q, 0.9, "yellow" if i % 3 else "white", "coperta")
    L.pezza(d.t, [(x - 52, b - 52), (x - 26, b - 50), (x - 24, b - 38), (x - 54, b - 40)], K["bianco"], "cuscino")
    d.posa(d.ell(x - 65, b - 58, 7, 7) & ~d.ell(x - 62, b - 60, 6, 6), d._tre(K["ottone"], d.X < 0, d.X > 0), "luna", separa=False)
    return d


def cripta():
    d = _d(3, 120, 608)
    b, x = d.terra_y, d.cx
    d.muro(d.qua(x - 58, b - 74, 116, 74), LAPIDE["s"], "muro", bw=22, bh=12)
    d.muro(d.poli((x - 68, b - 74), (x, b - 112), (x + 68, b - 74)), LAPIDE["c"], "timpano", bw=26, bh=12)
    d.rett(x - 68, b - 78, 136, 6, colore("grey_l"), "cornice", separa=True)
    d.posa(d.qua(x - 19, b - 50, 38, 50) | d.ell(x, b - 50, 19, 14), d._tre(Rampa("ink", "ink", "navy"), d.X < 0, d.Y > b - 6), "buio")
    for i in range(5):                                 # il cancello, socchiuso
        segmento(d.t, (x - 17 + i * 5, b), (x - 17 + i * 5, b - 54 - 4 * (i == 2)), 1.2, 1.2, K["ferro"], f"sbarra{i}")
    segmento(d.t, (x - 18, b - 30), (x + 4, b - 30), 1.2, 1.2, K["ferro"], "traversa")
    for e in (-1, 1):
        d.muro(d.qua(x + e * 42 - 8, b - 72, 16, 72), LAPIDE["c"], f"lesena{e}", bw=20, bh=18)
        _fiamma(d, x + e * 42, b - 50, 0.8, f"fi{e}")
    L.punto(d.t, x, b - 90, 7, OSSO, "teschio")
    for e in (-2.6, 2.6):
        L.punto(d.t, x + e, b - 91, 1.7, None, "teschio", "ink", separa=False)
    _edera(d, x - 58, 60)
    return d


def inferriata():
    d = _d(2, 40, 609)
    b = d.terra_y
    for e in (d.x0 + 2, d.x1 - 2):
        d.muro(d.qua(int(e) - 5, b - 42, 10, 42), LAPIDE["s"], f"pil{e}", bw=12, bh=11)
        L.punto(d.t, e, b - 46, 5, LAPIDE["c"], f"palla{e}")
    for i in range(9):
        x = d.x0 + 14 + i * 12.5
        segmento(d.t, (x, b - 1), (x, b - 38), 1.2, 1.2, K["nero"], f"s{i}")
        segmento(d.t, (x, b - 38), (x, b - 45), 2, 0.5, K["nero"], f"s{i}", uniti=(f"s{i}",))
    for y in (b - 8, b - 31):
        segmento(d.t, (d.x0 + 6, y), (d.x1 - 6, y), 1.2, 1.2, K["nero"], f"tr{y}")
    return d


# --- cattedrale, archivio, torre ---------------------------------------------------------------------------------------------
def campana_caduta():
    """La campana che si e' staccata la notte dell'eclissi: nessuno l'ha rimessa su, ma suona lo stesso."""
    d = _d(3, 80, 611)
    b, x = d.terra_y, d.cx
    d.muro(d.qua(x - 62, b - 14, 124, 14), LAPIDE["c"], "base", bw=31, bh=14)
    prof = [(x - 48, b - 14), (x - 42, b - 26), (x - 30, b - 48), (x - 22, b - 74), (x + 4, b - 86), (x + 26, b - 78), (x + 36, b - 50), (x + 44, b - 28), (x + 52, b - 14)]
    m = d.poli(*prof)
    d.posa(m, d._tre(K["rame"], d.X > x + 16, d.X < x - 22), "campana")
    for y, c in ((b - 30, "brown_d"), (b - 34, "yellow"), (b - 66, "brown_d")):
        d.posa(m & (d.Y >= y) & (d.Y < y + 2), d._tre(Rampa(c, c, c), d.X < 0, d.X < 0), "campana", separa=False)
    d.posa(m & d.poli((x + 6, b - 14), (x + 12, b - 34), (x + 4, b - 46), (x + 16, b - 60), (x + 18, b - 44), (x + 24, b - 32), (x + 22, b - 14)), d._tre(Rampa("ink", "ink", "navy"), d.X < 0, d.X < 0), "campana", separa=False)
    segmento(d.t, (x - 2, b - 86), (x + 10, b - 87), 5, 5, K["legno"], "ceppo")
    for i in range(6):                                 # i ceri attorno
        q = x - 56 + i * 22
        segmento(d.t, (q, b), (q, b - 8 - i % 3 * 3), 2.6, 2.6, K["carta"], f"cero{i}")
        _fiamma(d, q, b - 12 - i % 3 * 3, 0.5, f"fc{i}")
    return d


def banco_di_ceri():
    d = _d(2, 40, 612)
    b = d.terra_y
    for f in range(3):
        y = b - 10 - f * 9
        d.rett(d.x0 + 6 + f * 3, y, 116 - f * 6, 4, K["ferro"].toni[1], f"ripiano{f}", separa=True)
        for i in range(9 - f):
            x = d.x0 + 14 + f * 6 + i * 12.6
            h = 5 + (i * 7 + f * 3) % 6
            segmento(d.t, (x, y - 1), (x, y - h), 1.9, 1.9, K["carta"] if (i + f) % 4 else K["rosso"], f"c{f}{i}")
            if (i * 5 + f) % 6:
                _fiamma(d, x, y - h - 3, 0.42, f"f{f}{i}")
    for x in (d.x0 + 8, d.x1 - 8):
        segmento(d.t, (x, b), (x, b - 12), 1.8, 1.8, K["ferro"], f"g{x}")
    return d


def lettore_di_pietra():
    """Un lettore di pietra curvo sul libro: gli occhi si sono consumati a forza di leggere."""
    d = _d(2, 90, 613)
    b, x = d.terra_y, d.cx
    k = LAPIDE["c"]
    d.muro(d.qua(x - 30, b - 18, 60, 18), LAPIDE["s"], "base", bw=30, bh=18)
    L.pezza(d.t, [(x - 20, b - 66), (x + 8, b - 70), (x + 22, b - 18), (x - 26, b - 18)], k, "manto")
    for q in (-14, -4, 8):
        L.riga(d.t, (x + q * 0.7, b - 60), (x + q * 1.3, b - 20), 0.8, "slate", "manto")
    L.punto(d.t, x + 2, b - 74, 12, k, "cappuccio")
    L.punto(d.t, x + 6, b - 71, 7, None, "cappuccio", "slate_d", separa=False)
    segmento(d.t, (x - 8, b - 56), (x + 18, b - 44), 5, 4, k, "braccio")
    L.pezza(d.t, [(x + 4, b - 44), (x + 24, b - 52), (x + 26, b - 48), (x + 6, b - 39)], K["blu"], "libro_c")
    L.pezza(d.t, [(x + 5, b - 48), (x + 15, b - 54), (x + 25, b - 53), (x + 14, b - 46)], K["carta"], "libro")
    d.muschio(x - 30, b - 60, 50, 40, 7, K["foglia"], "muschio")
    return d


def pila_di_libri():
    d = _d(1, 60, 614)
    b, x = d.terra_y, d.cx
    r = np.random.RandomState(8)
    y = b
    for i, k in enumerate(("rosso", "blu", "verde", "ottone", "viola", "cotto", "blu", "verde")):
        h, w, o = 6 + r.randint(0, 3), 32 - i * 1.4 + r.randint(-3, 4), r.randint(-3, 4)
        d.rett(int(x - w / 2 + o), y - h, int(w), h, K[k].toni[1], f"l{i}", separa=True)
        d.rett(int(x - w / 2 + o) + 3, y - h + 2, int(w) - 3, h - 4, colore("cream"), f"l{i}", separa=False)
        y -= h
    L.pezza(d.t, [(x - 14, y - 1), (x, y - 5), (x + 14, y - 1), (x, y + 2)], K["carta"], "aperto")
    d.lanterna(x + 1, y - 14, 0.7)
    return d


def scaffale_sepolto():
    """Uno scaffale che esce di traverso dalla terra: l'Archivio e' tutto li' sotto."""
    d = _d(3, 80, 615)
    b, x = d.terra_y, d.cx
    telaio = d.poli((x - 60, b), (x - 44, b - 68), (x + 52, b - 84), (x + 66, b))
    d.assi(telaio, K["legno"], "scaffale", largo=12)
    r = np.random.RandomState(6)
    for f in range(3):
        y0 = b - 6 - f * 23
        for i in range(12):
            if r.rand() < 0.2:
                continue
            q = x - 48 + f * 5 + i * 8
            c = ("rosso", "blu", "verde", "viola", "cotto", "ottone")[r.randint(6)]
            yy = y0 - (q - x) * 0.16
            segmento(d.t, (q, yy), (q + 1.5 + r.randint(-1, 2), yy - 13 - r.randint(0, 3)), 2.9, 2.9, K[c], f"b{f}{i}", tappi=False)
        segmento(d.t, (x - 56 + f * 5, y0 + 5), (x + 62 - f * 4, y0 - 14), 2, 2, K["legno_c"], f"rip{f}")
    for i in range(11):
        L.punto(d.t, x - 66 + i * 13, b - 1 - (i * 5 % 4), 8, K["terra_c"], "terra", uniti=("terra",))
    for i in range(3):
        L.pezza(d.t, [(x + 60 + i * 6, b - 40 - i * 18), (x + 70 + i * 6, b - 44 - i * 18), (x + 72 + i * 6, b - 34 - i * 18), (x + 62 + i * 6, b - 31 - i * 18)], K["carta"], f"pag{i}")
    return d


@piatto
def pagine_a_terra():
    d = _d(2, 0, 616)
    y = d.terra_y - 28
    r = np.random.RandomState(12)
    for i in range(9):
        x, q, a = d.cx + (r.rand() - 0.5) * 100, y + (r.rand() - 0.5) * 36, r.rand() * 3
        c, s = np.cos(a), np.sin(a) * 0.7
        L.pezza(d.t, [(x - 7 * c + 4 * s, q - 7 * s - 4 * c), (x + 7 * c + 4 * s, q + 7 * s - 4 * c), (x + 7 * c - 4 * s, q + 7 * s + 4 * c), (x - 7 * c - 4 * s, q - 7 * s + 4 * c)], K["carta"], f"p{i}")
        for e in (-1.6, 1):
            L.riga(d.t, (x - 4 * c + e * s, q - 4 * s - e * c), (x + 4 * c + e * s, q + 4 * s - e * c), 0.5, "slate", f"p{i}")
    return d


def sfera_armillare():
    """La sfera dell'osservatorio: segna ancora la luna di quella notte."""
    d = _d(2, 90, 617)
    b, x = d.terra_y, d.cx
    d.muro(d.qua(x - 20, b - 22, 40, 22), LAPIDE["c"], "base", bw=20, bh=11)
    segmento(d.t, (x, b - 22), (x, b - 32), 4, 3, K["ottone"], "gambo")
    for i, (rx, ry, inc) in enumerate(((32, 32, 0), (32, 11, 0.5), (12, 32, 0.3))):
        pr = None
        for t in np.linspace(0, 2 * np.pi, 40):
            q = (x + rx * np.cos(t) * np.cos(inc) - ry * np.sin(t) * np.sin(inc), b - 62 + rx * np.cos(t) * np.sin(inc) + ry * np.sin(t) * np.cos(inc))
            if pr:
                segmento(d.t, pr, q, 1.8, 1.8, K["ottone"], f"an{i}", uniti=(f"an{i}",))
            pr = q
    L.punto(d.t, x, b - 62, 8, K["azzurro"], "mondo")
    L.punto(d.t, x + 24, b - 78, 4.4, K["bianco"], "luna")
    return d


# --- rovine, Marche, Frontiera -----------------------------------------------------------------------------------------------
def colonna_intera():
    d = _d(1, 120, 621)
    b, x = d.terra_y, d.cx
    d.rett(x - 18, b - 8, 36, 8, colore("grey"), "plinto", separa=True)
    d.muro(d.qua(x - 12, b - 104, 24, 96), LAPIDE["c"], "fusto", bw=30, bh=24, varia=0.1)
    for q in (-6, 0, 6):
        L.riga(d.t, (x + q, b - 100), (x + q, b - 10), 0.7, "slate", "fusto")
    d.ombra(d.qua(x + 6, b - 104, 7, 96))
    d.rett(x - 18, b - 114, 36, 10, colore("grey_l"), "capitello", separa=True)
    _edera(d, x - 14, 70)
    return d


def colonna_rotta():
    d = _d(2, 60, 622)
    b, x = d.terra_y, d.cx - 26
    d.rett(x - 18, b - 8, 36, 8, colore("grey"), "plinto", separa=True)
    d.muro(d.poli((x - 12, b - 8), (x - 12, b - 48), (x - 4, b - 42), (x + 3, b - 54), (x + 12, b - 44), (x + 12, b - 8)), LAPIDE["c"], "fusto", bw=30, bh=24, varia=0.1)
    for q in (-5, 2):
        L.riga(d.t, (x + q, b - 42), (x + q, b - 10), 0.7, "slate", "fusto")
    for i in range(3):                                 # i rocchi per terra
        q = x + 34 + i * 20
        L.punto(d.t, q, b - 11, 11, LAPIDE["c"], f"r{i}")
        L.punto(d.t, q, b - 11, 5, None, f"r{i}", "slate", separa=False)
    _erba(d, x - 18, x + 80, 8)
    return d


def arco_in_rovina():
    d = _d(4, 150, 623)
    b, x = d.terra_y, d.cx
    d.muro(d.qua(x - 92, b - 116, 34, 116), LAPIDE["c"], "pilastro1", bw=22, bh=14)
    d.muro(d.poli((x + 58, b), (x + 58, b - 92), (x + 70, b - 82), (x + 80, b - 98), (x + 92, b - 86), (x + 92, b)), LAPIDE["c"], "pilastro2", bw=22, bh=14)
    arco = (d.ell(x, b - 104, 92, 62) & ~d.ell(x, b - 100, 58, 38) & (d.Y < b - 100) & (d.X < x + 26 + (d.Y % 13)))
    d.muro(arco, LAPIDE["c"], "arco", bw=18, bh=15)
    _edera(d, x - 92, 90)
    for i in range(5):
        q = x + 12 + i * 11
        L.pezza(d.t, [(q - 8, b), (q - 5, b - 11), (q + 6, b - 13 + i), (q + 9, b)], LAPIDE["c"], f"masso{i}")
    return d


def testa_di_statua():
    """Mezza testa di una statua enorme: guarda ancora dove guardava."""
    d = _d(3, 90, 624)
    b, x = d.terra_y, d.cx
    k = LAPIDE["c"]
    m = d.ell(x, b - 40, 56, 54) & (d.Y < b) & ~d.poli((x + 20, b - 100), (x + 70, b - 96), (x + 70, b - 40), (x + 44, b - 52), (x + 36, b - 74))
    d.posa(m, d._tre(k, (d.X > x + 26) | (d._dado(d.X // 4, d.Y // 4) < 0.05), (d.X < x - 24) & (d.Y < b - 20)), "testa")
    for i in range(6):                                 # i ricci
        L.punto(d.t, x - 46 + i * 13, b - 82 + abs(i - 2) * 5, 10, k, "capelli", uniti=("capelli",))
    for e in (-22, 12):
        L.pezza(d.t, [(x + e - 11, b - 46), (x + e, b - 53), (x + e + 11, b - 46), (x + e, b - 40)], Rampa("grey", "grey_l", "white"), f"occhio{e}")
        L.riga(d.t, (x + e - 13, b - 58), (x + e + 12, b - 58), 2, "slate", "testa")
    L.pezza(d.t, [(x - 8, b - 50), (x - 1, b - 50), (x + 5, b - 24), (x - 14, b - 24)], k, "naso")
    L.riga(d.t, (x - 20, b - 12), (x + 12, b - 12), 1.6, "slate_d", "testa")
    L.riga(d.t, (x + 20, b - 68), (x + 2, b - 36), 0.9, "slate_d", "testa")
    d.muschio(x - 50, b - 88, 60, 40, 9, K["foglia"], "muschio")
    _erba(d, x - 58, x + 58, 11)
    return d


def sedia_vuota():
    """Una Sedia vuota, davanti a niente. Attorno la polvere non si posa."""
    d = _d(2, 110, 625)
    b, x = d.terra_y, d.cx
    k, o = Rampa("ink", "navy", "slate_d"), K["ottone"]
    d.posa(d.ell(x, b - 4, 60, 9), d._tre(Rampa("slate_d", "slate_d", "slate"), d.Y < 0, d.Y < b - 9), "pedana")
    for e in (-1, 1):
        segmento(d.t, (x + e * 23, b - 3), (x + e * 21, b - 40), 3.6, 3.6, k, f"gamba{e}")
    d.muro(d.poli((x - 24, b - 44), (x - 28, b - 104), (x, b - 122), (x + 28, b - 104), (x + 24, b - 44)), k, "spalliera", bw=60, bh=60, varia=0)
    d.posa(d.poli((x - 17, b - 50), (x - 20, b - 98), (x, b - 110), (x + 20, b - 98), (x + 17, b - 50)), d._tre(Rampa("navy", "purple_d", "purple"), d.X > x + 6, d.X < x - 10), "velluto")
    L.pezza(d.t, [(x - 30, b - 46), (x + 30, b - 46), (x + 34, b - 32), (x - 34, b - 32)], Rampa("navy", "purple_d", "purple"), "sedile")
    for e in (-1, 1):
        segmento(d.t, (x + e * 30, b - 66), (x + e * 32, b - 44), 3, 3, k, f"br{e}")
        L.punto(d.t, x + e * 30, b - 68, 4.6, o, f"pomo{e}")
        L.punto(d.t, x + e * 28, b - 106, 4, o, f"cima{e}")
    for i in range(10):                                # dieci chiodi d'oro: uno per Sedia, uno manca
        a = np.pi * (0.1 + i * 0.089)
        if i != 6:
            L.punto(d.t, x - np.cos(a) * 23, b - 92 - np.sin(a) * 20, 1.8, None, "spalliera", "yellow", separa=False)
    return d


def braciere():
    d = _d(1, 70, 626)
    b, x = d.terra_y, d.cx
    for e in (-13, 0, 13):
        segmento(d.t, (x + e, b), (x + e * 0.4, b - 32), 1.8, 1.8, K["nero"], f"g{e}")
    d.posa(d.ell(x, b - 36, 18, 11) & (d.Y > b - 38), d._tre(K["nero"], d.X > x + 6, d.X < x - 8), "coppa")
    d.rett(x - 19, b - 40, 38, 4, K["ferro"].toni[1], "orlo", separa=True)
    for i, (e, s) in enumerate(((-9, 1.1), (9, 1.2), (0, 1.8))):
        _fiamma(d, x + e, b - 42, s, f"fi{i}")
    return d


def guardia_di_pietra():
    """Le guardie della soglia: di pietra, ma una ha la spada affilata di fresco."""
    d = _d(1, 130, 627)
    b, x = d.terra_y, d.cx
    k = LAPIDE["s"]
    d.muro(d.qua(x - 22, b - 18, 44, 18), LAPIDE["c"], "base", bw=22, bh=18)
    for e in (-1, 1):
        segmento(d.t, (x + e * 8, b - 18), (x + e * 7, b - 50), 6, 6, k, f"gamba{e}")
    L.pezza(d.t, [(x - 19, b - 94), (x + 19, b - 94), (x + 14, b - 46), (x - 14, b - 46)], k, "corazza")
    for e in (-1, 1):
        L.punto(d.t, x + e * 19, b - 90, 9, k, f"spalla{e}")
        segmento(d.t, (x + e * 20, b - 84), (x + e * 4, b - 66), 4.6, 4.2, k, f"braccio{e}")
    d.posa(d.ell(x, b - 108, 12, 14), d._tre(k, d.X > x + 5, d.X < x - 5), "elmo")
    d.rett(x - 8, b - 110, 16, 3, colore("ink"), "elmo", separa=False)
    d.rett(x - 1, b - 110, 3, 12, colore("ink"), "elmo", separa=False)
    segmento(d.t, (x, b - 124), (x, b - 134), 3, 1, K["mattone"], "cresta")
    segmento(d.t, (x, b - 62), (x, b - 20), 3.4, 2, K["ferro"], "spada")
    segmento(d.t, (x - 9, b - 64), (x + 9, b - 64), 2.2, 2.2, k, "guardia")
    segmento(d.t, (x, b - 66), (x, b - 76), 2, 2, k, "elsa")
    return d


def _porta(col, semi, extra):
    d = _d(1, 100, semi)
    b, x = d.terra_y, d.cx
    d.rett(x - 24, b - 84, 48, 84, K["legno_s"].toni[1], "telaio", separa=True)
    d.rett(x - 27, b - 90, 54, 8, K["legno_c"].toni[1], "architrave", separa=True)
    d.assi(d.qua(x - 19, b - 79, 38, 79), K[col], "anta", largo=13)
    for y in (b - 70, b - 34):
        d.rett(x - 14, y, 28, 26, K[col].toni[0], "anta", separa=False)
        d.rett(x - 13, y + 1, 26, 24, K[col].toni[1], "anta", separa=False)
        d.rett(x - 13, y + 1, 26, 1, K[col].toni[2], "anta", separa=False)
    L.punto(d.t, x + 14, b - 40, 2.8, K["ottone"], "pomo")
    extra(d, x, b)
    return d


def porta_sola_rossa():
    """Una porta in piedi da sola, senza muro e senza stanza. Lo zerbino dice bentornato."""
    def f(d, x, b):
        d.rett(x - 20, b - 1, 40, 6, K["cotto"].toni[1], "zerbino", separa=True)
        d.lanterna(x, b - 98, 0.7)
    return _porta("rosso", 631, f)


def porta_sola_blu():
    """Socchiusa: dentro si vede un cielo che non e' questo."""
    def f(d, x, b):
        d.posa(d.poli((x - 19, b - 79), (x - 5, b - 75), (x - 5, b + 1), (x - 19, b)), d._tre(Rampa("navy", "purple_d", "purple"), d.Y < b - 50, d.Y > b - 20), "cielo")
        for i in range(6):
            q = (x - 17 + (i * 5 % 11), b - 70 + i * 11)
            L.riga(d.t, q, q, 0.8, "white" if i % 2 else "yellow", "cielo")
    return _porta("blu", 632, f)


def porta_sola_verde():
    """Con otto serrature e la gattaiola consumata: qualcuno bussava piano."""
    def f(d, x, b):
        for i in range(8):
            d.rett(x - 17 + (i % 2) * 5, b - 72 + i * 7, 5, 4, K["ferro"].toni[2], f"serr{i}", separa=True)
        d.posa(d.ell(x, b - 6, 8, 8) & (d.Y < b), d._tre(Rampa("ink", "ink", "navy"), d.X < 0, d.X < 0), "gattaiola")
    return _porta("verde", 633, f)


def orologio_fermo():
    """Un orologio da stazione a due facce: segnano due ore diverse e nessuna delle due e' adesso."""
    d = _d(1, 110, 634)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x - 9, b - 1), (x + 9, b - 1), 3, 3, K["nero"], "base")
    segmento(d.t, (x, b - 2), (x, b - 68), 3.4, 2.4, K["nero"], "palo")
    L.punto(d.t, x, b - 84, 19, K["ottone"], "cassa")
    L.punto(d.t, x, b - 84, 15.5, K["bianco"], "quadrante", )
    for i in range(12):
        a = i * np.pi / 6
        q = (x + np.cos(a) * 12.5, b - 84 + np.sin(a) * 12.5)
        L.riga(d.t, q, q, 0.8, "ink", "quadrante")
    L.riga(d.t, (x, b - 84), (x - 6, b - 91), 1.2, "ink", "quadrante")
    L.riga(d.t, (x, b - 84), (x + 3, b - 73), 0.8, "red_d", "quadrante")
    L.riga(d.t, (x + 5, b - 96), (x - 2, b - 80), 0.6, "slate", "quadrante")
    segmento(d.t, (x, b - 103), (x, b - 112), 2.4, 0.8, K["ottone"], "punta")
    return d


def fila_di_poltrone():
    """La prima fila: cinque poltrone di velluto rosso, una con il cappello sopra."""
    d = _d(5, 50, 635)
    b = d.terra_y
    for i in range(5):
        x = d.x0 + 32 + i * 64
        d.posa(d.qua(x - 22, b - 44, 44, 36) | d.ell(x, b - 44, 22, 9), d._tre(K["rosso"], d.X > x + 10, d.X < x - 12), f"sch{i}")
        for q in (-9, 0, 9):
            L.riga(d.t, (x + q, b - 40), (x + q, b - 30), 0.6, "red_d", f"sch{i}")
        L.pezza(d.t, [(x - 20, b - 24), (x + 20, b - 24), (x + 24, b - 10), (x - 24, b - 10)], K["rosso"], f"sed{i}")
        for e in (-1, 1):
            segmento(d.t, (x + e * 24, b - 28), (x + e * 24, b - 4), 3, 3, K["legno_s"], f"br{i}{e}")
        L.punto(d.t, x, b - 48, 2.6, K["ottone"], f"num{i}")
    x = d.x0 + 32 + 3 * 64
    d.rett(x - 14, b - 30, 28, 3, colore("ink"), "tesa", separa=True)
    d.rett(x - 8, b - 45, 17, 15, K["nero"].toni[1], "cilindro", separa=True)
    d.rett(x - 8, b - 34, 17, 3, colore("red_d"), "cilindro", separa=False)
    return d


# --- isole -------------------------------------------------------------------------------------------------------------------
def relitto_prua():
    """La prua di una nave infilata nella sabbia, con la lanterna ancora accesa."""
    d = _d(5, 160, 641)
    b, x = d.terra_y, d.cx
    scafo = d.poli((x - 120, b), (x - 92, b - 58), (x - 40, b - 84), (x + 60, b - 104), (x + 128, b - 128), (x + 96, b - 60), (x + 60, b))
    linee = (d.Y + ((d.X - x) * 0.17).astype(int)) % 12
    d.posa(scafo, d._tre(K["legno"], linee < 2, linee == 3), "scafo")
    for q in ((x - 30, b - 34, 26, 18), (x + 40, b - 58, 15, 12)):
        d.posa(d.ell(*q[:2], q[2], q[3]) & scafo, d._tre(Rampa("ink", "ink", "brown_dd"), d.X < 0, d.Y > q[1] + q[3] * 0.5), f"falla{q[0]}")
        for i in range(4):
            segmento(d.t, (q[0] - q[2] + i * q[2] * 0.6, q[1] - q[3]), (q[0] - q[2] * 0.8 + i * q[2] * 0.62, q[1] + q[3]), 1.8, 1.8, K["legno_c"], f"costa{q[0]}{i}")
    for i in range(5):
        p, q = (x - 92 + i * 44, b - 60 - i * 13), (x - 48 + i * 44, b - 78 - i * 12)
        if i != 2:
            segmento(d.t, p, q, 3, 3, K["legno_c"], "murata", uniti=("murata",))
    segmento(d.t, (x + 122, b - 124), (x + 160, b - 150), 4, 2, K["legno_c"], "bompresso")
    segmento(d.t, (x - 14, b - 86), (x - 34, b - 158), 4.4, 3.4, K["legno"], "albero")
    L.pezza(d.t, [(x - 30, b - 146), (x + 16, b - 130), (x + 4, b - 118), (x + 12, b - 104), (x - 18, b - 108)], K["tela"], "vela")
    d.lanterna(x + 132, b - 112, 1.1, catena=8)
    for i in range(16):
        L.punto(d.t, x - 128 + i * 13, b - 1 - (i * 7 % 4), 7, Rampa("orange_d", "tan", "cream"), "sabbia", uniti=("sabbia",))
    d.muschio(x - 100, b - 40, 160, 30, 12, K["verde"], "alghe")
    return d


def stivali_in_fila():
    """Dieci paia di stivali in fila sulla riva, coi calzini dentro: scesero uno alla volta a cercare la corrente."""
    d = _d(3, 24, 642)
    b = d.terra_y
    for i in range(8):
        x = d.x0 + 14 + i * 23
        for e in (0, 9):
            k = K["legno"] if i % 3 else K["nero"]
            segmento(d.t, (x + e, b - 3), (x + e, b - 19), 3.4, 3.8, k, f"s{i}{e}")
            segmento(d.t, (x + e, b - 2.6), (x + e + 5, b - 2.6), 2.8, 2.4, k, f"s{i}{e}", uniti=(f"s{i}{e}",))
            segmento(d.t, (x + e - 2.4, b - 21), (x + e + 2.4, b - 21), 1.6, 1.6, (K["rosso"], K["bianco"], K["blu"])[i % 3], f"c{i}{e}")
    return d


def falo():
    d = _d(1, 50, 643)
    b, x = d.terra_y, d.cx
    for i in range(7):
        a = np.pi * i / 6
        L.punto(d.t, x - np.cos(a) * 21, b - 5 + np.sin(a) * 3 - 3, 5, K["pietra"], f"p{i}")
    for e in (-1, 1):
        segmento(d.t, (x - e * 15, b - 5), (x + e * 13, b - 14), 3.4, 3, K["legno"], f"ceppo{e}")
    for i, (e, s) in enumerate(((-8, 1.5), (8, 1.4), (0, 2.6))):
        _fiamma(d, x + e, b - 13, s, f"fi{i}")
    return d


def tenda():
    d = _d(3, 80, 644)
    b, x = d.terra_y, d.cx
    L.pezza(d.t, [(x - 74, b), (x - 6, b - 78), (x + 74, b)], K["tela"], "telo")
    L.pezza(d.t, [(x - 6, b - 78), (x + 74, b), (x + 30, b)], Rampa("brown", "tan", "cream"), "telo2")
    d.posa(d.poli((x - 24, b), (x - 6, b - 60), (x + 14, b)), d._tre(Rampa("ink", "ink", "brown_dd"), d.X < 0, d.Y > b - 8), "buio")
    L.pezza(d.t, [(x - 6, b - 60), (x + 14, b), (x + 24, b), (x + 6, b - 40)], K["tela"], "lembo")
    segmento(d.t, (x - 6, b - 74), (x - 8, b - 90), 2.2, 1.8, K["legno"], "palo")
    L.pezza(d.t, [(x - 46, b - 22), (x - 30, b - 30), (x - 26, b - 16), (x - 42, b - 10)], K["cotto"], "toppa")
    for e in (-1, 1):
        L.riga(d.t, (x - 6 + e * 40, b - 32), (x + e * 92, b), 0.8, "brown", "corda")
    return d


def bandiera_pirata():
    d = _d(1, 130, 645)
    b, x = d.terra_y, d.cx - 8
    for i in range(6):
        L.punto(d.t, x - 14 + i * 6, b - 3 - (i % 2) * 5, 6, K["pietra_c"], f"s{i}")
    segmento(d.t, (x, b - 8), (x + 3, b - 126), 2.8, 2, K["legno"], "asta")
    L.pezza(d.t, [(x + 3, b - 124), (x + 44, b - 116), (x + 38, b - 102), (x + 48, b - 88), (x + 20, b - 82), (x + 3, b - 86)], K["nero"], "drappo")
    L.punto(d.t, x + 22, b - 106, 7, OSSO, "teschio", separa=False)
    for e in (-2.6, 2.6):
        L.punto(d.t, x + 22 + e, b - 107, 1.7, None, "teschio", "ink", separa=False)
    for e in (-1, 1):
        L.riga(d.t, (x + 22 - e * 10, b - 97), (x + 22 + e * 10, b - 90), 1.2, "cream", "drappo")
    return d


def scavo_del_tesoro():
    """Una buca, una pala, un forziere vuoto, un biglietto: «Preso io. A.»"""
    d = _d(3, 50, 646)
    b, x = d.terra_y, d.cx
    d.posa(d.ell(x - 30, b - 12, 42, 13), d._tre(Rampa("ink", "brown_dd", "brown_d"), d.Y < b - 10, d.Y > b - 4), "buca")
    for i in range(12):
        L.punto(d.t, x - 74 + i * 7, b - 22 - (i * 5 % 7), 7, Rampa("orange_d", "tan", "cream"), "mucchio", uniti=("mucchio",))
    segmento(d.t, (x - 48, b - 28), (x - 58, b - 66), 2, 1.8, K["legno_c"], "manico")
    L.pezza(d.t, [(x - 52, b - 34), (x - 42, b - 36), (x - 40, b - 22), (x - 47, b - 18)], K["ferro"], "pala")
    d.assi(d.qua(x + 24, b - 24, 48, 24), K["legno"], "forziere", largo=12, vert=False)
    d.posa(d.poli((x + 24, b - 24), (x + 72, b - 24), (x + 68, b - 33), (x + 28, b - 33)), d._tre(Rampa("ink", "ink", "brown_dd"), d.X < 0, d.X < 0), "vuoto")
    d.assi(d.poli((x + 27, b - 33), (x + 69, b - 33), (x + 65, b - 52), (x + 31, b - 52)), K["legno_c"], "coperchio", largo=12)
    for q in (x + 30, x + 62):
        d.rett(q, b - 24, 4, 24, K["ferro"].toni[2], f"ban{q}", separa=False)
    L.pezza(d.t, [(x + 42, b - 34), (x + 54, b - 37), (x + 56, b - 25), (x + 44, b - 23)], K["carta"], "biglietto")
    L.riga(d.t, (x + 46, b - 31), (x + 52, b - 32), 0.6, "ink", "biglietto")
    return d


@piatto
def ics_rossa():
    d = _d(1, 0, 647)
    y = d.terra_y - 20
    for a, c in (((-16, -10), (16, 10)), ((-16, 10), (16, -10))):
        segmento(d.t, (d.cx + a[0], y + a[1]), (d.cx + c[0], y + c[1]), 3.2, 2.4, None, "ics", separa=False, colore_fisso=colore("red_d"))
    return d


def totem():
    """Tre facce una sull'altra; quella in mezzo ride di una cosa che non dice."""
    d = _d(1, 130, 648)
    b, x = d.terra_y, d.cx
    for i, k in enumerate(("cotto", "verde", "ottone")):
        y = b - i * 38
        d.assi(d.qua(x - 18 + i, y - 38, 36 - 2 * i, 38), K["legno"], f"t{i}", largo=18)
        for e in (-8, 8):
            L.punto(d.t, x + e, y - 25, 4.6, K["bianco"], f"o{i}{e}")
            L.punto(d.t, x + e, y - 25, 1.8, None, f"o{i}{e}", "ink", separa=False)
        d.rett(x - 14, y - 34, 28, 4, K[k].toni[1], f"ciglia{i}", separa=False)
        if i == 1:
            d.posa(d.ell(x, y - 13, 13, 8) & (d.Y > y - 14), d._tre(Rampa("ink", "ink", "red_d"), d.X < 0, d.Y > y - 9), "bocca1")
            d.rett(x - 9, y - 14, 18, 3, colore("white"), "bocca1", separa=False)
        else:
            d.rett(x - 10, y - 13, 20, 6, colore("ink"), f"bocca{i}", separa=True)
            for q in range(4):
                d.rett(x - 9 + q * 5, y - 13, 3, 3, colore("white"), f"bocca{i}", separa=False)
    for e in (-1, 1):
        L.pezza(d.t, [(x + e * 16, b - 100), (x + e * 44, b - 112), (x + e * 40, b - 92), (x + e * 17, b - 84)], K["cotto"], f"ala{e}")
    segmento(d.t, (x, b - 114), (x, b - 126), 5, 2, K["ottone"], "becco")
    return d


def nido():
    """Un nido largo come una stanza, con le uova: una e' gia' rotta, da dentro."""
    d = _d(4, 60, 649)
    b, x = d.terra_y, d.cx
    r = np.random.RandomState(3)
    d.posa(d.ell(x, b - 20, 108, 26), d._tre(K["legno_s"], d.Y > b - 10, d.Y < b - 34), "fondo")
    for i in range(3):
        u = x - 44 + i * 42
        if i < 2:
            d.posa(d.ell(u, b - 40, 19, 25), d._tre(Rampa("grey", "cream", "white"), d.X > u + 7, d.X < u - 6), f"uovo{i}")
            for q in range(6):
                L.punto(d.t, u - 10 + (q * 9 % 21), b - 56 + q * 6, 2, None, f"uovo{i}", "teal_d", separa=False)
        else:
            d.posa(d.poli((u - 18, b - 24), (u - 19, b - 40), (u - 10, b - 34), (u - 4, b - 46), (u + 4, b - 35), (u + 12, b - 44), (u + 18, b - 28), (u + 14, b - 18)), d._tre(Rampa("grey", "cream", "white"), d.X > u + 7, d.X < u - 6), "uovo2")
    for i in range(46):
        t = i / 45 * np.pi
        p = (x - np.cos(t) * 104 * r.uniform(0.86, 1.03), b - 20 + np.sin(t) * 22 * r.uniform(0.6, 1.1))
        a = r.uniform(-0.5, 0.5)
        segmento(d.t, (p[0] - 15 * np.cos(a), p[1] - 15 * np.sin(a)), (p[0] + 15 * np.cos(a), p[1] + 15 * np.sin(a)), 2, 1.4, K["legno"] if i % 3 else K["legno_c"], f"r{i}")
    return d


def costole_enormi():
    """La gabbia di una cosa morta prima che ci fosse un nome per chiamarla: ci si passa in mezzo."""
    d = _d(6, 160, 650)
    b, x = d.terra_y, d.cx
    for i in range(6):
        q = x - 150 + i * 56
        h = 150 - abs(i - 2) * 20
        p0 = None
        for t in np.linspace(0, 1, 12):
            p = (q + 46 * np.sin(t * np.pi * 0.8), b - h * t)
            if p0:
                segmento(d.t, p0, p, 8 - 5 * t, 7.6 - 5 * t, OSSO, f"c{i}", uniti=(f"c{i}",))
            p0 = p
    for i in range(9):
        L.punto(d.t, x - 152 + (i // 2) * 56 + (i % 2) * 14, b - 2, 7 - i % 3, K["terra_c"], f"t{i}")
    return d


def cristallo_ghiaccio():
    d = _d(2, 100, 651)
    b, x = d.terra_y, d.cx
    k = Rampa("blue", "cyan", "white")
    for i, (e, h, w, v) in enumerate(((-30, 44, 10, -9), (30, 52, 11, 12), (-12, 74, 13, -6), (13, 92, 15, 5))):
        q = x + e
        L.pezza(d.t, [(q - w, b), (q - w + v * 0.6, b - h * 0.72), (q + v, b - h), (q + w + v * 0.6, b - h * 0.66), (q + w, b)], k, f"cr{i}")
        L.riga(d.t, (q + v, b - h + 4), (q + 2, b - 4), 0.8, "white", f"cr{i}")
    return d


def esploratore_nel_ghiaccio():
    """Un esploratore dentro un blocco di ghiaccio, col braccio alzato: indica ancora la rotta."""
    d = _d(2, 100, 652)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x - 6, b - 10), (x - 5, b - 34), 5, 5, K["legno"], "g1")
    segmento(d.t, (x + 7, b - 10), (x + 5, b - 34), 5, 5, K["legno"], "g2")
    L.pezza(d.t, [(x - 13, b - 64), (x + 13, b - 64), (x + 15, b - 30), (x - 15, b - 30)], K["mattone"], "giubba")
    segmento(d.t, (x + 10, b - 60), (x + 26, b - 82), 4.4, 3.6, K["mattone"], "braccio")
    segmento(d.t, (x - 11, b - 60), (x - 17, b - 40), 4.4, 3.6, K["mattone"], "braccio2")
    L.punto(d.t, x, b - 73, 9, Rampa("brown", "tan", "cream"), "viso")
    segmento(d.t, (x - 9, b - 80), (x + 9, b - 80), 5, 5, K["carta"], "cappuccio")
    for e in (-3, 3):
        L.riga(d.t, (x + e, b - 74), (x + e, b - 74), 1, "ink", "viso")
    m = d.poli((x - 40, b), (x - 44, b - 52), (x - 30, b - 92), (x + 4, b - 104), (x + 38, b - 94), (x + 46, b - 48), (x + 40, b))
    a = d.t.a & m
    fuori = m & ~a
    d.posa(fuori, d._tre(Rampa("blue", "cyan", "white"), (d.X + d.Y // 2) % 37 < 3, ((d.X - d.Y // 2) % 41 < 4) | (d.X < x - 34)), "ghiaccio")
    for i in range(5):
        L.riga(d.t, (x - 34 + i * 16, b - 84 + i * 7), (x - 40 + i * 17, b - 60 + i * 9), 1.0, "white", "vena")
    return d


def fumarola():
    d = _d(2, 90, 653)
    b, x = d.terra_y, d.cx
    L.pezza(d.t, [(x - 44, b), (x - 16, b - 34), (x + 14, b - 34), (x + 44, b)], Rampa("ink", "brown_dd", "brown_d"), "cono")
    d.posa(d.ell(x - 1, b - 34, 15, 5), d._tre(K["brace"], d.X > x + 6, (d.X + d.Y) % 4 == 0), "bocca")
    for e, v in ((-6, -26), (8, 24)):
        segmento(d.t, (x + e, b - 32), (x + v, b - 3), 3, 2, K["brace"], f"colata{e}")
    for i in range(6):
        L.punto(d.t, x + 4 + np.sin(i * 1.1) * 9, b - 46 - i * 9, 6 + i * 1.6, K["fumo"] if i % 2 else K["bianco"], f"fu{i}")
    return d


def ossidiana():
    d = _d(1, 70, 654)
    b, x = d.terra_y, d.cx
    k = Rampa("ink", "navy", "purple_d")
    for i, (e, h, w) in enumerate(((-13, 34, 9), (13, 44, 9), (0, 64, 12))):
        L.pezza(d.t, [(x + e - w, b), (x + e - 4, b - h), (x + e + 4, b - h * 0.86), (x + e + w, b)], k, f"o{i}")
        L.riga(d.t, (x + e - 3, b - h + 4), (x + e - w + 4, b - 6), 0.9, "purple", f"o{i}")
    for q in (-20, 0, 18):
        L.riga(d.t, (x + q, b), (x + q + 5, b), 1.2, "orange", "lava", separa=True)
    return d


def capanna_naufrago():
    """Due pali, una vela per tetto, le tacche dei giorni: si fermano a centodue."""
    d = _d(3, 80, 655)
    b, x = d.terra_y, d.cx
    for e in (-58, -8, 48):
        segmento(d.t, (x + e, b), (x + e + 3, b - 60 - (e == -8) * 14), 3, 2.6, K["legno"], f"palo{e}")
    L.pezza(d.t, [(x - 72, b - 52), (x - 8, b - 82), (x + 62, b - 56), (x + 66, b - 42), (x + 10, b - 58), (x - 68, b - 38)], K["tela"], "vela")
    L.pezza(d.t, [(x + 18, b - 70), (x + 34, b - 64), (x + 32, b - 54), (x + 16, b - 58)], K["cotto"], "toppa")
    d.assi(d.qua(x - 40, b - 36, 34, 26), K["legno_c"], "tavola", largo=34)
    for i in range(14):
        q = (x - 37 + (i % 7) * 4.4, b - 32 + (i // 7) * 11)
        L.riga(d.t, q, (q[0], q[1] + 6), 0.6, "ink", "tavola")
    d.barile(x + 30, b, 0.9)
    segmento(d.t, (x + 4, b - 4), (x + 24, b - 4), 4, 4, K["foglia"], "giaciglio")
    return d


def faro_vecchio():
    """Il faro di prima del faro: spento, tagliato a meta' da un fulmine."""
    d = _d(3, 210, 656)
    b, x = d.terra_y, d.cx
    m = d.poli((x - 46, b), (x - 32, b - 176), (x - 14, b - 164), (x - 2, b - 190), (x + 12, b - 168), (x + 28, b - 180), (x + 44, b))
    fasce = ((b - d.Y) // 34) % 2 == 0
    d.muro(m, K["bianco"], "torre", bw=20, bh=11)
    d.posa(m & fasce, d._tre(K["cotto"], (d.X > x + 14) | (d._dado(d.X // 20, d.Y // 11) < 0.14), d._dado(d.X // 18, d.Y // 11) > 0.86), "torre", separa=False)
    d.ombra(m & (d.X > x + 16))
    pr = (x + 6, b - 172)
    for q in ((x - 4, b - 140), (x + 9, b - 118), (x - 6, b - 88), (x + 4, b - 62)):
        segmento(d.t, pr, q, 1.8, 1.4, None, "torre", separa=False, colore_fisso=colore("ink"))
        pr = q
    d.uscio(int(x), 26, 40, r=K["legno"], buio=True)
    for y in (b - 126, b - 78):
        d.fin(int(x) - 22, y, 12, 16, luce=0, arco=True)
    for i in range(7):
        q = x + 40 + i * 11
        L.pezza(d.t, [(q - 8, b), (q - 5, b - 12), (q + 5, b - 14 + i), (q + 8, b)], K["cotto"] if i % 2 else K["bianco"], f"m{i}")
    _edera(d, x - 44, 90)
    return d


# --- porto, passo, citta', campagna --------------------------------------------------------------------------------------------
def reti_stese():
    d = _d(3, 60, 661)
    b = d.terra_y
    for x in (d.x0 + 6, d.cx, d.x1 - 6):
        segmento(d.t, (x, b), (x, b - 58), 2.6, 2.2, K["legno"], f"p{x}")
    for a, z in ((d.x0 + 6, d.cx), (d.cx, d.x1 - 6)):
        for i in range(8):
            t = i / 7
            cade = 10 * np.sin(np.pi * t)
            L.riga(d.t, (a + (z - a) * t, b - 54 + cade), (a + (z - a) * t + 3, b - 12 + cade * 0.4), 0.6, "tan", "rete", separa=False)
        for j in range(6):
            pr = None
            for t in np.linspace(0, 1, 9):
                q = (a + (z - a) * t, b - 54 + j * 8 + 10 * np.sin(np.pi * t) * (1 - j * 0.1))
                if pr:
                    L.riga(d.t, pr, q, 0.8 if j else 1.4, "tan" if j else "brown", "rete")
                pr = q
        for i in range(4):
            L.punto(d.t, a + (z - a) * (i + 0.5) / 4, b - 10, 3, K["rosso"] if i % 2 else K["ottone"], f"sug{a}{i}")
    return d


def casse_e_barili():
    d = _d(2, 60, 662)
    b = d.terra_y
    d.cassa(d.x0 + 4, b - 30, 38, 30)
    d.cassa(d.x0 + 44, b - 26, 34, 26)
    d.cassa(d.x0 + 18, b - 56, 32, 26)
    d.barile(d.x0 + 96, b, 1.3)
    segmento(d.t, (d.x0 + 56, b - 32), (d.x0 + 70, b - 32), 5, 5, K["tela"], "sacco")
    return d


def ancora_vecchia():
    d = _d(2, 70, 663)
    b, x = d.terra_y, d.cx
    k = Rampa("brown_d", "rust", "orange_d")
    segmento(d.t, (x, b - 8), (x + 8, b - 66), 4.6, 3.6, k, "fusto")
    segmento(d.t, (x - 14, b - 58), (x + 28, b - 52), 3, 3, k, "ceppo")
    pr = None
    for t in np.linspace(0.05, 0.95, 12):
        q = (x - 34 * np.cos(t * np.pi), b - 22 + 16 * np.sin(t * np.pi))
        if pr:
            segmento(d.t, pr, q, 4.2, 4.2, k, "marre", uniti=("marre", "fusto"))
        pr = q
    for e in (-1, 1):
        L.pezza(d.t, [(x + e * 40, b - 18), (x + e * 32, b - 40), (x + e * 24, b - 22)], k, f"patta{e}")
    L.punto(d.t, x + 9, b - 71, 6, k, "cicala")
    L.punto(d.t, x + 9, b - 71, 2.6, None, "cicala", "ink", separa=False)
    for i in range(6):
        L.punto(d.t, x + 18 + i * 7, b - 66 + i * i * 2.1, 3.2, K["ferro"], f"an{i}")
    return d


def bitta_catena():
    """La bitta dove Uscio doveva aspettare: la catena e' rotta, la ciotola e' lucida."""
    d = _d(2, 40, 664)
    b, x = d.terra_y, d.cx - 22
    segmento(d.t, (x, b - 5), (x, b - 28), 9, 7, K["nero"], "bitta")
    segmento(d.t, (x - 10, b - 32), (x + 10, b - 32), 6, 6, K["nero"], "testa")
    for i in range(7):
        L.punto(d.t, x + 10 + i * 6, b - 9 + (i % 2) * 2, 3.4, Rampa("brown_d", "rust", "orange_d"), f"an{i}")
        L.punto(d.t, x + 10 + i * 6, b - 9 + (i % 2) * 2, 1.2, None, f"an{i}", "ink", separa=False)
    q = d.x1 - 20
    d.posa(d.poli((q - 14, b), (q - 17, b - 10), (q + 17, b - 10), (q + 14, b)), d._tre(K["azzurro"], d.X > q + 6, d.X < q - 7), "ciotola")
    d.rett(q - 17, b - 12, 34, 3, colore("white"), "ciotola", separa=False)
    return d


def ometto_di_sassi():
    d = _d(1, 50, 665)
    b, x = d.terra_y, d.cx
    y = b
    for i, (w, h) in enumerate(((20, 13), (16, 11), (13, 10), (9, 8), (5, 6))):
        d.posa(d.ell(x + (i % 2) * 3 - 1, y - h / 2, w, h * 0.62), d._tre(K["pietra_c"] if i % 2 else K["pietra"], d.X > x + w * 0.4, d.X < x - w * 0.3), f"s{i}")
        y -= h
    segmento(d.t, (x + 12, b - 34), (x + 26, b - 38), 1, 1, K["rosso"], "nastro")
    return d


def cartello():
    d = _d(1, 70, 666)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x, b), (x, b - 70), 3, 2.8, K["legno"], "palo")
    for i, (e, c) in enumerate(((1, "legno_c"), (-1, "legno_c"), (1, "legno"))):
        y = b - 64 + i * 16
        L.pezza(d.t, [(x - e * 16, y), (x + e * 18, y), (x + e * 27, y + 6), (x + e * 18, y + 12), (x - e * 16, y + 12)], K[c], f"f{i}")
        for q in range(4 - i):
            L.riga(d.t, (x - 11 + q * 6, y + 6), (x - 8 + q * 6, y + 6), 0.9, "brown_dd", f"f{i}")
    _erba(d, x - 12, x + 12, 4)
    return d


def panchina():
    d = _d(2, 36, 667)
    b = d.terra_y
    for x in (d.x0 + 18, d.x1 - 18):
        segmento(d.t, (x - 6, b), (x - 4, b - 20), 2, 2, K["nero"], f"g{x}")
        segmento(d.t, (x + 6, b), (x + 4, b - 36), 2, 2, K["nero"], f"h{x}")
    for i, y in enumerate((b - 36, b - 28)):
        d.rett(d.x0 + 8, y, 112, 6, K["legno_c"].toni[1], f"sch{i}", separa=True)
        d.rett(d.x0 + 8, y, 112, 1, K["legno_c"].toni[2], f"sch{i}", separa=False)
    d.rett(d.x0 + 6, b - 19, 116, 7, K["legno_c"].toni[1], "sed", separa=True)
    d.rett(d.x0 + 6, b - 19, 116, 2, K["legno_c"].toni[2], "sed", separa=False)
    L.pezza(d.t, [(d.x1 - 44, b - 22), (d.x1 - 28, b - 25), (d.x1 - 24, b - 19), (d.x1 - 42, b - 17)], K["bianco"], "giornale")
    return d


def aiuola():
    d = _d(3, 30, 668)
    b = d.terra_y
    d.muro(d.qua(d.x0 + 4, b - 12, 184, 12), K["pietra_c"], "bordo", bw=23, bh=12)
    d.rett(d.x0 + 8, b - 18, 176, 7, colore("brown_dd"), "terra", separa=True)
    r = np.random.RandomState(5)
    for i in range(30):
        x, y = d.x0 + 12 + i * 5.8, b - 18 - r.randint(0, 5)
        segmento(d.t, (x, b - 13), (x + r.randint(-3, 4), y - 5), 1.8, 0.8, K["foglia"], f"s{i}")
        if i % 2:
            L.punto(d.t, x + r.randint(-2, 3), y - 8, 3.4, K[("rosso", "ottone", "viola", "bianco")[r.randint(4)]], f"f{i}")
    return d


def bidone_acceso():
    """Un bidone col fuoco dentro, e i guanti a scaldare."""
    d = _d(1, 50, 669)
    b, x = d.terra_y, d.cx
    d.posa(d.qua(x - 15, b - 34, 30, 34), d._tre(Rampa("brown_d", "rust", "orange_d"), (d.X > x + 5) | (d._dado(d.X // 4, d.Y // 3) < 0.1), d.X < x - 9), "bidone")
    for y in (b - 12, b - 24):
        d.rett(x - 15, y, 30, 2, colore("brown_dd"), "bidone", separa=False)
    for i in range(6):
        L.punto(d.t, x - 9 + (i % 3) * 9, b - 9 - (i // 3) * 12, 1.7, None, "bidone", "orange", separa=False)
    d.rett(x - 17, b - 37, 34, 4, colore("brown_dd"), "orlo", separa=True)
    for i, (e, s) in enumerate(((-8, 1.2), (8, 1.1), (0, 1.9))):
        _fiamma(d, x + e, b - 38, s, f"fi{i}")
    return d


def panni_stesi():
    d = _d(3, 70, 670)
    b = d.terra_y
    for x in (d.x0 + 4, d.x1 - 4):
        segmento(d.t, (x, b), (x, b - 70), 2.6, 2.4, K["legno"], f"p{x}")
    f = lambda x: b - 66 + 8 * np.sin(np.pi * (x - d.x0) / (d.x1 - d.x0))
    for i in range(24):
        a = d.x0 + 4 + i * 7.7
        L.riga(d.t, (a, f(a)), (a + 7.7, f(a + 7.7)), 0.7, "cream", "corda", separa=True)
    for i, (w, h, k) in enumerate(((24, 34, "bianco"), (18, 24, "rosso"), (30, 30, "blu"), (14, 38, "ottone"), (22, 26, "bianco"), (16, 18, "verde"))):
        x = d.x0 + 14 + i * 29
        L.pezza(d.t, [(x, f(x)), (x + w, f(x + w)), (x + w + 2, f(x) + h), (x + w * 0.5, f(x) + h - 3), (x + 2, f(x) + h + 1)], K[k], f"panno{i}")
        for q in (x + 2, x + w - 2):
            L.riga(d.t, (q, f(q) - 3), (q, f(q) + 3), 1, "tan", f"panno{i}")
    return d


def spaventapasseri():
    """Lo spaventapasseri della Valle. I corvi gli tengono compagnia."""
    d = _d(2, 100, 671)
    b, x = d.terra_y, d.cx
    segmento(d.t, (x, b), (x, b - 78), 3, 2.6, K["legno"], "palo")
    segmento(d.t, (x - 44, b - 62), (x + 44, b - 60), 2.6, 2.6, K["legno"], "braccia")
    L.pezza(d.t, [(x - 34, b - 68), (x + 34, b - 66), (x + 34, b - 52), (x + 16, b - 50), (x + 20, b - 20), (x + 8, b - 26), (x - 2, b - 18), (x - 12, b - 26), (x - 18, b - 18), (x - 16, b - 50), (x - 34, b - 54)], K["blu"], "giacca")
    L.pezza(d.t, [(x - 10, b - 40), (x, b - 42), (x - 1, b - 32), (x - 9, b - 31)], K["cotto"], "toppa")
    L.punto(d.t, x, b - 80, 13, K["tela"], "testa")
    for e in (-5, 5):
        L.riga(d.t, (x + e - 2, b - 84), (x + e + 2, b - 80), 0.8, "ink", "testa")
        L.riga(d.t, (x + e + 2, b - 84), (x + e - 2, b - 80), 0.8, "ink", "testa")
    L.riga(d.t, (x - 6, b - 74), (x + 6, b - 74), 0.8, "ink", "testa")
    d.rett(x - 20, b - 92, 40, 4, K["ottone"].toni[0], "tesa", separa=True)
    L.pezza(d.t, [(x - 12, b - 92), (x - 5, b - 110), (x + 8, b - 108), (x + 12, b - 92)], K["ottone"], "cappello")
    for e in (-1, 1):
        for i in range(4):
            segmento(d.t, (x + e * 36, b - 60), (x + e * (46 + i * 2), b - 66 + i * 5), 1.2, 0.6, K["ottone"], f"paglia{e}{i}")
    q = (x + 34, b - 70)
    segmento(d.t, (q[0] - 5, q[1] + 2), (q[0] + 4, q[1] - 3), 3.6, 4.4, K["nero"], "corvo")
    L.punto(d.t, q[0] + 7, q[1] - 8, 3.4, K["nero"], "corvo", uniti=("corvo",))
    segmento(d.t, (q[0] + 9, q[1] - 8), (q[0] + 15, q[1] - 7), 1.4, 0.5, K["ottone"], "becco")
    return d


def covone():
    d = _d(2, 70, 672)
    b, x = d.terra_y, d.cx
    m = d.poli((x - 44, b), (x - 40, b - 30), (x - 18, b - 58), (x, b - 70), (x + 18, b - 58), (x + 40, b - 30), (x + 44, b))
    d.paglia(m, K["ottone"], "covone", strato=15)
    segmento(d.t, (x - 30, b - 26), (x + 30, b - 26), 2, 2, K["legno_c"], "corda")
    segmento(d.t, (x + 34, b - 4), (x + 56, b - 62), 1.8, 1.6, K["legno"], "forca")
    for i in (-1, 0, 1):
        segmento(d.t, (x + 34 + i * 4, b - 6), (x + 32 + i * 5, b + 2), 1, 0.7, K["ferro"], f"dente{i}")
    return d


def pozzo():
    d = _d(2, 90, 673)
    b, x = d.terra_y, d.cx
    for e in (-1, 1):
        segmento(d.t, (x + e * 28, b - 24), (x + e * 28, b - 78), 3, 3, K["legno"], f"p{e}")
    d.posa(d.ell(x, b - 28, 34, 9), d._tre(Rampa("ink", "navy", "blue_d"), d.Y < b - 28, d.Y > b - 22), "acqua")
    d.muro(d.qua(x - 36, b - 28, 72, 28) & ~d.ell(x, b - 30, 32, 7), K["pietra_c"], "muro", bw=18, bh=10)
    segmento(d.t, (x - 30, b - 62), (x + 30, b - 62), 3.4, 3.4, K["legno_c"], "rullo")
    L.riga(d.t, (x, b - 60), (x, b - 42), 0.8, "tan", "fune", separa=True)
    d.posa(d.poli((x - 8, b - 44), (x + 8, b - 44), (x + 6, b - 31), (x - 6, b - 31)), d._tre(K["legno"], d.X > x + 3, d.X < x - 3), "secchio")
    d.tegole_m(d.poli((x - 44, b - 74), (x - 30, b - 98), (x + 30, b - 98), (x + 44, b - 74)), K["coppi"], "tetto")
    return d


def orto_vivo():
    """Cavoli, pomodori e una zucca che sembra ascoltare."""
    d = _d(3, 40, 674)
    b = d.terra_y
    for f in range(2):
        y = b - 3 - f * 17
        d.posa(d.ell(d.cx, y, 92, 6), d._tre(K["terra"], d.Y > y + 2, d.Y < y - 3), f"solco{f}")
        for i in range(7):
            x = d.x0 + 18 + i * 26
            if f:
                segmento(d.t, (x, y), (x, y - 24), 1.2, 1, K["legno_c"], f"canna{i}")
                for q in range(3):
                    L.punto(d.t, x + (q % 2) * 7 - 3, y - 7 - q * 7, 5, K["foglia"], f"po{i}")
                    L.punto(d.t, x + (q % 2) * 5 - 1, y - 6 - q * 7, 2.4, None, f"po{i}", "red", separa=False)
            elif i == 4:
                L.punto(d.t, x, y - 8, 10, Rampa("rust", "orange", "amber"), "zucca")
                for e in (-4, 4):
                    L.riga(d.t, (x + e, y - 16), (x + e, y - 1), 0.7, "rust", "zucca")
                segmento(d.t, (x, y - 17), (x + 3, y - 22), 1.6, 1, K["foglia"], "picciolo")
            else:
                for q in ((-5, -3), (5, -3), (0, -8)):
                    L.punto(d.t, x + q[0], y + q[1], 6, K["foglia"], f"cav{i}", uniti=(f"cav{i}",))
                L.punto(d.t, x, y - 5, 4, Rampa("green_m", "green", "cream"), f"cuore{i}")
    return d


def tavolata():
    """La tavola lunga del villaggio: apparecchiata per uno di piu'."""
    d = _d(4, 40, 675)
    b = d.terra_y
    for x in (d.x0 + 20, d.x1 - 20):
        segmento(d.t, (x - 7, b - 6), (x + 5, b - 28), 2.6, 2.6, K["legno"], f"a{x}")
        segmento(d.t, (x + 7, b - 6), (x - 5, b - 28), 2.6, 2.6, K["legno"], f"b{x}")
    L.pezza(d.t, [(d.x0 + 12, b - 38), (d.x1 - 12, b - 38), (d.x1 - 4, b - 22), (d.x0 + 4, b - 22)], K["tela"], "tovaglia")
    for i in range(7):
        x = d.x0 + 28 + i * 34
        L.punto(d.t, x, b - 30, 5, K["azzurro"], f"piatto{i}")
        L.punto(d.t, x, b - 30, 2.6, None, f"piatto{i}", "white" if i == 5 else "orange", separa=False)
        if i % 2:
            segmento(d.t, (x + 14, b - 32), (x + 14, b - 43), 3, 1.6, K["verde"] if i % 4 == 1 else K["cotto"], f"bott{i}")
    L.pezza(d.t, [(d.cx - 16, b - 34), (d.cx + 8, b - 36), (d.cx + 12, b - 30), (d.cx - 14, b - 28)], K["ottone"], "pane")
    d.rett(d.x0 + 10, b - 9, 236, 5, K["legno_c"].toni[1], "panca", separa=True)
    for x in (d.x0 + 24, d.cx, d.x1 - 24):
        d.rett(int(x) - 2, b - 5, 5, 5, K["legno"].toni[1], f"pp{x}", separa=True)
    return d


LUOGHI = {f.__name__: (f, m, bl) for f, m, bl in (
    (lapide_tonda, (1, 1), True), (lapide_storta, (1, 1), True), (lapide_croce, (1, 1), True), (lapide_doppia, (2, 1), True), (fossa_aperta, (3, 1), True), (angelo, (2, 1), True), (letto_di_pietra, (3, 1), True), (cripta, (3, 1), True),
    (inferriata, (2, 1), True), (campana_caduta, (3, 1), True), (banco_di_ceri, (2, 1), True), (lettore_di_pietra, (2, 1), True), (pila_di_libri, (1, 1), True), (scaffale_sepolto, (3, 1), True), (pagine_a_terra, (2, 1), False),
    (sfera_armillare, (2, 1), True), (colonna_intera, (1, 1), True), (colonna_rotta, (2, 1), True), (arco_in_rovina, (4, 1), True), (testa_di_statua, (3, 1), True), (sedia_vuota, (2, 1), True), (braciere, (1, 1), True),
    (guardia_di_pietra, (1, 1), True), (porta_sola_rossa, (1, 1), True), (porta_sola_blu, (1, 1), True), (porta_sola_verde, (1, 1), True), (orologio_fermo, (1, 1), True), (fila_di_poltrone, (5, 1), True), (relitto_prua, (5, 1), True),
    (stivali_in_fila, (3, 1), True), (falo, (1, 1), True), (tenda, (3, 1), True), (bandiera_pirata, (1, 1), True), (scavo_del_tesoro, (3, 1), True), (ics_rossa, (1, 1), False), (totem, (1, 1), True), (nido, (4, 1), True),
    (costole_enormi, (6, 1), False), (cristallo_ghiaccio, (2, 1), True), (esploratore_nel_ghiaccio, (2, 1), True), (fumarola, (2, 1), True), (ossidiana, (1, 1), True), (capanna_naufrago, (3, 1), True), (faro_vecchio, (3, 1), True),
    (reti_stese, (3, 1), True), (casse_e_barili, (2, 1), True), (ancora_vecchia, (2, 1), True), (bitta_catena, (2, 1), True), (ometto_di_sassi, (1, 1), True), (cartello, (1, 1), True), (panchina, (2, 1), True), (aiuola, (3, 1), True),
    (bidone_acceso, (1, 1), True), (panni_stesi, (3, 1), True), (spaventapasseri, (2, 1), True), (covone, (2, 1), True), (pozzo, (2, 1), True), (orto_vivo, (3, 1), True), (tavolata, (4, 1), True))}
