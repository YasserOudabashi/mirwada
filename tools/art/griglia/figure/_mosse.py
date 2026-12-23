"""Le mosse dei nemici umani e dei boss: ognuno combatte a modo suo, con la sua arma (US-8C20, richiesta dell'utente del
2026-12-23: prima avevano tutti il fendente di Enel).

Una posa per ogni fotogramma di data/animations.json nemico_base (idle 6, walk 8, anticipo 4, attack 6 col colpo al
terzo, stagger 4, death 10), ai tempi esatti: fra una posa e l'altra non si interpola niente. Chi cambia il numero di
fotogrammi nei dati deve riscrivere le pose qui.

Da ricordare: l'angolo vero del braccio e' `avanti - 0.6 * piega` (il busto chinato lo porta indietro); mai chinarsi
all'indietro per attaccare; il tell e' il lampo negli occhi; a cella 64 la punta dell'arma sta entro 30 px dal centro.

I pezzi animati che stanno per terra o in aria (crepe, dardo, braci, glifo, radici, libri) sono EXTRA delle figure e
leggono la posa: `crepe`, `dardo`, `corda`, `braci`, `libro`, `glifo`, `radici`, `giro`...
"""
import numpy as np

from ..pixel import colore, segmento

FOTOGRAMMI = {"idle": (6, True), "walk": (8, True), "anticipo": (4, False), "attack": (6, False),
              "stagger": (4, False), "death": (10, False)}
# quello che vale una chiave che una posa non dice (le altre: 0, cioe' spento)
NEUTRO = {"arma_su": "mano", "a_terra": True, "faccia": None, "testa": (0, 0), "testa_via": None, "testa_quarti": None,
          "per_vista": {}, "presa_sx": -2.0, "braccio_l": (4, 10, 14), "braccio_r": (4, 10, 14), "arma": (-60, 20)}


def serie(base, pose, ciclo):
    """Le pose una per fotogramma, sopra `base`; ogni posa dice tutte le chiavi, cosi' niente passa da una all'altra."""
    tutte = [{**base, **p} for p in pose]
    nomi = set().union(*tutte)
    n = len(tutte)
    for p in tutte:
        for k in nomi:
            p.setdefault(k, NEUTRO.get(k, 0))
    return {"chiavi": [(i / n if ciclo else i / (n - 1), p) for i, p in enumerate(tutte)]}


def mosse(base, **anim):
    out = {}
    for nome, (n, ciclo) in FOTOGRAMMI.items():
        assert len(anim[nome]) == n, f"{nome}: {len(anim[nome])} pose, ne servono {n}"
        out[nome] = serie(base, anim[nome], ciclo)
    return out


def con(pose, **extra):
    """Le stesse pose con qualcosa in piu'."""
    return [{**p, **extra} for p in pose]


_PASSO = ((28, 4), (18, 18), (4, 6), (-12, 8), (-24, 14), (-16, 34), (38, 90), (28, 46))


def passi(k=1.0, acc=0, alza=1.0, fuori=3):
    """Gli 8 fotogrammi delle gambe: `k` lunghezza del passo, `acc` quanto sta accucciato, `alza` il ginocchio."""
    def gamba(i):
        a, g = _PASSO[i % 8]
        return (a * k + acc, fuori, g * alza + acc * 1.7)
    return [dict(gamba_l=gamba(i), gamba_r=gamba(i + 4)) for i in range(8)]


def unisci(*liste):
    return [{k: x for p in pezzi for k, x in p.items()} for pezzi in zip(*liste)]


def di_enel(anim):
    """Le mosse di Enel per Aldo, Doran e Vesna (quelle che non hanno di loro): l'arma con una mano, chi muore steso sopra il
    terreno (le falde e il fodero non escono dalla cella), in barca il fodero indietro e non dentro lo scafo."""
    out = {}
    for nome, a in anim.items():
        chiavi = []
        for t, p in a["chiavi"]:
            p = {k: x for k, x in p.items() if k != "due_mani"}
            if nome == "death":
                p["alza"] = 5.0 * float(np.sin(np.radians(p.get("cade", 0))))
                p["fodero_giu"] = 0.5 if p.get("cade", 0) < 30 else -0.35
            if nome == "sail":
                p["fodero_giu"] = 0.05
            chiavi.append((t, p))
        out[nome] = {**a, "chiavi": chiavi}
    return out


# --- Colpiti e morti -----------------------------------------------------------------------------------------------------
# visto da davanti chi va giu' a faccia avanti sarebbe solo una nuca con due gambe dietro: cade seduto all'indietro
SUPINO = dict(cade=90, alza=0, braccio_l=(112, 62, 8), braccio_r=(106, 50, 12), gamba_l=(12, 14, 12), gamba_r=(4, 6, 6))


def _a_terra(verso, s):
    """Il corpo steso resta nella cella in ogni vista. verso +1: sulla schiena, -1: a faccia in giu'. s: grandezza."""
    if verso > 0:
        return dict(cade=90, scivola=18 * s, per_vista={"down": {"scivola": 5 * s}, "up": {"scivola": 30 * s}})
    return dict(cade=-90, scivola=-18 * s, alza=4.5 * s,
                per_vista={"down": dict(SUPINO, scivola=5 * s), "left": {"alza": 6 * s},
                           "up": {"scivola": -8 * s, "testa_quarti": 0}})


def morte_indietro(colpo, braccia=((110, 55, 10), (110, 55, 10)), s=1.0, cade_arma=4):
    """Colpito al petto, le ginocchia cedono, cade sulla schiena. `colpo`: la prima posa (dove si tiene)."""
    bl, br = braccia
    steso = _a_terra(1, s)
    pose = [
        dict(colpo, piega=16, avanti=-1 * s, sangue=0.9, gamba_l=(14, 4, 22), gamba_r=(-10, 4, 18)),
        dict(colpo, piega=24, avanti=-2 * s, sangue=1.5, gamba_l=(24, 4, 44), gamba_r=(6, 4, 46)),
        dict(colpo, piega=26, avanti=-2 * s, sangue=1.0, gamba_l=(48, 6, 84), gamba_r=(30, 6, 84), pozza=0.5 * s),
        dict(piega=14, gamba_l=(66, 6, 104), gamba_r=(52, 6, 108), braccio_l=(20, 24, 16), braccio_r=(16, 26, 16),
             pozza=1.0 * s),
        dict(piega=4, gamba_l=(70, 6, 100), gamba_r=(56, 6, 104), braccio_l=(50, 34, 14), braccio_r=(46, 36, 14),
             cade=24, scivola=4 * s, pozza=1.4 * s, per_vista={"down": {"scivola": 1 * s}, "up": {"scivola": 8 * s}}),
        dict(gamba_l=(58, 6, 70), gamba_r=(44, 6, 74), braccio_l=(84, 40, 10), braccio_r=(80, 42, 10),
             cade=58, scivola=10 * s, pozza=2.0 * s, per_vista={"down": {"scivola": 3 * s}, "up": {"scivola": 19 * s}}),
        dict(steso, gamba_l=(34, 5, 40), gamba_r=(18, 5, 26), braccio_l=bl, braccio_r=br, pozza=2.6 * s),
        dict(steso, gamba_l=(16, 5, 18), gamba_r=(8, 5, 12), braccio_l=bl, braccio_r=br, pozza=3.1 * s),
        dict(steso, gamba_l=(10, 6, 10), gamba_r=(4, 5, 6), braccio_l=bl, braccio_r=br, pozza=3.6 * s),
        dict(steso, gamba_l=(10, 6, 10), gamba_r=(4, 5, 6), braccio_l=bl, braccio_r=br, pozza=4.0 * s)]
    return [dict(p, faccia="dolore", arma_a_terra=i >= cade_arma) for i, p in enumerate(pose)]


def morte_avanti(colpo, s=1.0, cade_arma=4, tenuta=None):
    """In ginocchio, resta li' un momento (con `tenuta`: appoggiato all'arma), poi va giu' a faccia avanti."""
    ten = tenuta or dict(braccio_l=(16, 12, 10), braccio_r=(14, 14, 10))
    steso = _a_terra(-1, s)
    ginocchio = dict(gamba_l=(26, 8, 112), gamba_r=(20, 8, 108))
    pose = [
        dict(colpo, piega=18, avanti=-1 * s, sangue=0.9, gamba_l=(14, 4, 24), gamba_r=(-8, 4, 20)),
        dict(colpo, piega=28, avanti=-1 * s, sangue=1.5, gamba_l=(40, 6, 74), gamba_r=(20, 6, 74)),
        dict(ten, piega=22, sangue=0.8, pozza=0.6 * s, **ginocchio),
        dict(ten, piega=28, testa_off=(0, 0.8 * s, -0.8 * s), pozza=1.0 * s, **ginocchio),
        dict(ten, piega=34, testa_off=(0, 1.2 * s, -1.4 * s), pozza=1.4 * s, **ginocchio),
        dict(piega=30, cade=-34, scivola=-5 * s, gamba_l=(24, 7, 84), gamba_r=(18, 7, 80), braccio_l=(70, 24, 20),
             braccio_r=(66, 26, 20), pozza=1.8 * s,
             per_vista={"down": dict(SUPINO, cade=72, scivola=4 * s, piega=8, gamba_l=(44, 9, 56), gamba_r=(34, 7, 52)),
                        "up": {"scivola": -2 * s, "testa_quarti": 0}}),
        dict(steso, piega=6, gamba_l=(-2, 6, 40), gamba_r=(-4, 6, 26), braccio_l=(164, 26, 6), braccio_r=(164, 30, 6),
             pozza=2.4 * s),
        dict(steso, gamba_l=(4, 34, 24), gamba_r=(-4, 10, 8), braccio_l=(172, 24, 4), braccio_r=(10, 30, -4),
             pozza=3.0 * s),
        dict(steso, gamba_l=(6, 44, 26), gamba_r=(0, 12, 2), braccio_l=(176, 28, 2), braccio_r=(4, 32, -2),
             pozza=3.6 * s),
        dict(steso, gamba_l=(6, 44, 26), gamba_r=(0, 12, 2), braccio_l=(176, 28, 2), braccio_r=(4, 32, -2),
             pozza=4.0 * s)]
    return [dict(p, faccia="dolore", arma_a_terra=i >= cade_arma) for i, p in enumerate(pose)]


# --- Tagliaborse: accucciato, fa roteare il pugnale, affondo basso --------------------------------------------------------
_B = dict(piega=22, gamba_l=(48, 10, 74), gamba_r=(14, 12, 62), braccio_r=(50, 34, 34), braccio_l=(66, 2, 46),
          arma=(10, 10))
_GIU = dict(gamba_l=(54, 10, 86), gamba_r=(20, 12, 74))
TAGLIABORSE = mosse(
    _B,
    idle=[dict(), dict(_GIU, arma=(84, 10), braccio_r=(58, 36, 36), lato=0.6),
          dict(_GIU, arma=(30, 180), braccio_r=(60, 36, 36), lato=1.0), dict(arma=(-66, 180), lato=0.6),
          dict(arma=(-58, 0), braccio_r=(48, 34, 32)), dict(arma=(-14, 6), lato=-0.6)],
    walk=unisci(passi(0.85, 26, 0.8), [dict(piega=30, braccio_l=(74, 6, 36), braccio_r=(2, 24, 62), arma=(-4, 14),
                                            lato=x) for x in (0.6, 0.8, 0.6, 0, -0.6, -0.8, -0.6, 0)]),
    anticipo=con([
        dict(piega=26, braccio_r=(10, 30, 66), braccio_l=(84, 2, 24), arma=(6, 0)),
        dict(piega=32, gira=18, braccio_r=(-24, 34, 84), braccio_l=(100, -4, 10), arma=(4, 0),
             gamba_l=(60, 10, 92), gamba_r=(8, 12, 72)),
        dict(piega=36, gira=28, braccio_r=(-34, 36, 90), braccio_l=(106, -8, 6), arma=(2, 0),
             gamba_l=(68, 10, 106), gamba_r=(6, 12, 80)),
        dict(piega=38, gira=30, braccio_r=(-38, 36, 92), braccio_l=(108, -8, 4), arma=(2, 0), avanti=0.5,
             gamba_l=(72, 10, 112), gamba_r=(4, 12, 82))], lampo=True),
    attack=[
        dict(piega=40, gira=16, braccio_r=(-14, 26, 80), braccio_l=(96, 0, 14), arma=(0, 0), avanti=1.5,
             gamba_l=(66, 8, 84), gamba_r=(-20, 8, 44)),
        dict(piega=42, gira=-6, braccio_r=(70, 10, 34), braccio_l=(40, 20, 20), arma=(-4, 0), avanti=2.5,
             gamba_l=(70, 6, 66), gamba_r=(-46, 6, 14)),
        dict(piega=45, gira=-24, braccio_r=(112, 0, 0), braccio_l=(-20, 30, 10), arma=(-8, 0), avanti=3.0,
             gamba_l=(74, 5, 74), gamba_r=(-58, 5, 6)),
        dict(piega=47, gira=-26, braccio_r=(110, 0, 0), braccio_l=(-30, 32, 10), arma=(-10, 0), avanti=3.0,
             gamba_l=(76, 5, 78), gamba_r=(-60, 5, 4)),
        dict(piega=36, gira=-8, braccio_r=(70, 14, 44), braccio_l=(30, 16, 36), arma=(0, 6), avanti=1.5,
             gamba_l=(58, 8, 82), gamba_r=(-14, 8, 44)),
        dict()],
    stagger=con([
        dict(piega=28, avanti=-1.5, gira=-14, braccio_l=(50, -24, 76), braccio_r=(20, 60, 20), arma=(20, 80), sangue=0.8,
             gamba_l=(24, 6, 40), gamba_r=(-6, 8, 34)),
        dict(piega=36, avanti=-2.5, gira=-20, braccio_l=(54, -28, 84), braccio_r=(16, 72, 16), arma=(30, 90), sangue=1.4,
             gamba_l=(34, 6, 62), gamba_r=(6, 8, 58)),
        dict(piega=34, avanti=-2, gira=-10, braccio_l=(54, -28, 84), braccio_r=(20, 44, 30), arma=(0, 40), sangue=0.7,
             gamba_l=(44, 8, 76), gamba_r=(14, 10, 68)),
        dict(piega=26, avanti=-1, braccio_l=(54, -20, 80))], faccia="dolore"),
    death=morte_avanti(dict(braccio_l=(50, -26, 80), braccio_r=(24, 40, 24), arma=(-20, 30)), cade_arma=3))


# --- Scaricatore ubriaco: barcolla, si carica largo e tira una bottigliata che lo porta via -------------------------------
_B = dict(piega=8, gamba_l=(6, 9, 10), gamba_r=(-4, 9, 8), braccio_l=(10, 20, 14), braccio_r=(16, 20, 26), arma=(-40, 30))
SCARICATORE = mosse(
    _B,
    idle=[dict(lato=0, inclina=0), dict(lato=1.4, inclina=8, braccio_l=(6, 30, 10), testa_off=(0.8, 0, 0)),
          dict(lato=2.2, inclina=13, braccio_l=(4, 42, 8), testa_off=(1.6, 0, -0.6), gamba_l=(4, 14, 4)),
          dict(lato=0.6, inclina=3, piega=14, testa_off=(0.4, 0.8, -0.8)),
          dict(lato=-1.4, inclina=-8, braccio_r=(14, 34, 22), testa_off=(-0.8, 0, 0)),
          dict(lato=-1.8, inclina=-11, braccio_r=(12, 42, 20), testa_off=(-1.4, 0, -0.6), gamba_r=(-4, 14, 4))],
    walk=unisci(passi(0.9, 0, 0.7, 8), [
        dict(piega=14, lato=l, inclina=i, braccio_l=(a, 34 + i, 14), braccio_r=(-a + 14, 34 - i, 22), testa_off=(i * 0.08, 0.5, 0))
        for l, i, a in ((0.5, 2, -20), (2.0, 9, -10), (2.8, 13, 6), (1.8, 7, 18), (-0.5, -2, 24), (-2.0, -9, 14),
                        (-2.8, -13, 0), (-1.8, -7, -14))]),
    anticipo=con([
        dict(piega=14, gira=14, braccio_r=(50, 50, 20), arma=(0, 60), braccio_l=(50, 6, 30), gamba_l=(20, 8, 24),
             gamba_r=(-10, 9, 12)),
        dict(piega=18, gira=34, inclina=6, braccio_r=(74, 78, 10), arma=(8, 110), braccio_l=(70, 0, 20),
             gamba_l=(28, 9, 36), gamba_r=(-14, 10, 14)),
        dict(piega=22, gira=50, inclina=8, braccio_r=(84, 84, 6), arma=(10, 140), braccio_l=(84, -10, 14),
             gamba_l=(34, 10, 46), gamba_r=(-16, 11, 16)),
        dict(piega=24, gira=54, inclina=10, braccio_r=(88, 86, 4), arma=(12, 146), braccio_l=(88, -12, 10),
             gamba_l=(36, 10, 50), gamba_r=(-18, 11, 16), avanti=0.6)], lampo=True),
    attack=[
        dict(piega=24, gira=40, braccio_r=(94, 76, 4), arma=(4, 120), braccio_l=(70, 10, 16), avanti=1.5,
             gamba_l=(38, 9, 44), gamba_r=(-26, 9, 14)),
        dict(piega=24, gira=8, braccio_r=(100, 50, 0), arma=(0, 60), braccio_l=(30, 40, 12), avanti=3,
             gamba_l=(30, 8, 34), gamba_r=(-20, 8, 30)),
        dict(piega=28, gira=-26, inclina=-6, braccio_r=(106, 16, 0), arma=(-4, 0), braccio_l=(-20, 56, 10), avanti=4,
             gamba_l=(36, 8, 36), gamba_r=(-34, 8, 14)),
        dict(piega=34, gira=-58, inclina=-12, braccio_r=(104, -24, 4), arma=(-14, -70), braccio_l=(-40, 60, 10), avanti=3.5,
             lato=-1.5, gamba_l=(40, 8, 44), gamba_r=(-30, 12, 20), testa_off=(-1, 0.5, -0.5)),
        dict(piega=28, gira=-36, inclina=-14, braccio_r=(60, -10, 20), arma=(-30, -40), braccio_l=(10, 60, 10), avanti=2,
             lato=-2.5, gamba_l=(10, 14, 10), gamba_r=(20, -4, 50), testa_off=(-1.4, 0, -0.6)),
        dict(piega=14, lato=-1, inclina=-6)],
    stagger=con([
        dict(piega=16, avanti=-1.5, inclina=10, braccio_l=(30, 60, 10), braccio_r=(26, 56, 10), sangue=0.8,
             gamba_l=(20, 10, 30), gamba_r=(-12, 10, 10), testa_off=(1, 0, 0)),
        dict(piega=24, avanti=-2.5, inclina=16, lato=1.5, braccio_l=(40, 72, 8), braccio_r=(30, 66, 8), sangue=1.4,
             gamba_l=(34, 12, 50), gamba_r=(-10, 14, 20), testa_off=(2, 0, -0.6)),
        dict(piega=26, avanti=-2, inclina=-8, lato=-1, braccio_l=(30, 50, 20), braccio_r=(20, 44, 20), sangue=0.6,
             gamba_l=(20, 10, 40), gamba_r=(10, 12, 36), testa_off=(-1.2, 0, -0.6)),
        dict(piega=16, avanti=-1, inclina=-4, braccio_l=(14, 30, 20))], faccia="dolore"),
    death=morte_indietro(dict(braccio_l=(30, 50, 14), braccio_r=(26, 48, 14), arma=(-20, 40), inclina=8),
                         ((100, 80, 6), (104, 74, 6)), cade_arma=3))


# --- Guardia corrotta: tira in aria una moneta, marcia con l'alabarda in spalla, affondo a due mani --------------------------
_B = dict(piega=2, gamba_l=(3, 6, 4), gamba_r=(-3, 6, 4), braccio_r=(26, 26, 62), braccio_l=(8, 12, 18), arma=(87, 0),
          presa=11.0)
_IMB = dict(due_mani=True, piega=18, gamba_l=(34, 7, 44), gamba_r=(-14, 9, 16))       # imbracciata al fianco
GUARDIA = mosse(
    _B,
    idle=[dict(braccio_l=(30, 14, 64), moneta=0.1), dict(braccio_l=(36, 14, 74), moneta=5, testa_off=(0, 0, 0.3)),
          dict(braccio_l=(32, 14, 66), moneta=9, testa_off=(0, 0.2, 0.6)),
          dict(braccio_l=(30, 14, 64), moneta=7, testa_off=(0, 0, 0.3)),
          dict(braccio_l=(28, 14, 60), moneta=0.1), dict(braccio_l=(34, -6, 84), respiro=0.8)],
    walk=unisci(passi(1.0, 0, 1.1), [
        dict(piega=3, arma=(52 + d, 172), braccio_r=(44, 14, 108), braccio_l=(a, 10, 16), presa=9.0)
        for a, d in ((-30, 0), (-18, -2), (0, 1), (20, 2), (32, 0), (20, -2), (0, 1), (-20, 2))]),
    anticipo=con([
        dict(_IMB, piega=10, arma=(48, 6), braccio_r=(22, 28, 62), presa=13, presa_sx=8, gamba_l=(20, 7, 24)),
        dict(_IMB, arma=(12, 2), braccio_r=(-8, 30, 74), presa=16, presa_sx=9, gira=12),
        dict(_IMB, piega=22, arma=(4, 0), braccio_r=(-30, 32, 82), presa=17, presa_sx=9, gira=24,
             gamba_l=(44, 8, 62), gamba_r=(-12, 10, 20)),
        dict(_IMB, piega=24, arma=(3, 0), braccio_r=(-36, 32, 84), presa=17, presa_sx=9, gira=28,
             gamba_l=(48, 8, 70), gamba_r=(-12, 10, 22))], lampo=True),
    attack=[
        dict(_IMB, piega=24, arma=(2, 0), braccio_r=(-20, 26, 74), presa=17, presa_sx=8, gira=16, avanti=1.5),
        dict(_IMB, piega=26, arma=(0, 0), braccio_r=(46, 14, 36), presa=17, presa_sx=6, gira=0, avanti=1.5,
             gamba_l=(44, 6, 42), gamba_r=(-34, 7, 10)),
        dict(_IMB, piega=28, arma=(-2, 0), braccio_r=(100, 4, 2), presa=19.5, presa_sx=2.5, gira=-14, avanti=1.5,
             gamba_l=(54, 6, 54), gamba_r=(-46, 6, 4)),
        dict(_IMB, piega=28, arma=(-3, 0), braccio_r=(102, 4, 0), presa=19.5, presa_sx=2.5, gira=-16, avanti=0.8,
             gamba_l=(56, 6, 58), gamba_r=(-48, 6, 2)),
        dict(_IMB, piega=20, arma=(8, 0), braccio_r=(30, 18, 50), presa=16, presa_sx=7, avanti=2),
        dict(_IMB, piega=8, arma=(54, 6), braccio_r=(24, 26, 60), presa=12, presa_sx=6, gamba_l=(14, 6, 16),
             gamba_r=(-6, 6, 8))],
    stagger=con([
        dict(piega=20, avanti=-1.5, braccio_l=(44, -20, 80), arma=(70, 60), sangue=0.8, gamba_l=(12, 5, 22),
             gamba_r=(-12, 5, 18)),
        dict(piega=28, avanti=-2.5, braccio_l=(48, -24, 86), arma=(62, 70), sangue=1.4, gamba_l=(26, 6, 50),
             gamba_r=(-4, 6, 40)),
        dict(piega=26, avanti=-2, due_mani=True, presa_sx=4, arma=(80, 20), braccio_r=(44, 14, 50), sangue=0.6,
             gamba_l=(34, 7, 62), gamba_r=(6, 7, 54)),
        dict(piega=14, avanti=-1, due_mani=True, presa_sx=4, arma=(86, 0), braccio_r=(38, 18, 56),
             gamba_l=(16, 6, 28), gamba_r=(-4, 6, 20))], faccia="dolore"),
    death=morte_avanti(dict(braccio_l=(46, -22, 82), arma=(74, 30)), cade_arma=5,
                       tenuta=dict(due_mani=True, presa_sx=4, braccio_r=(62, 10, 40), arma=(87, 0), presa=9.0)))


# --- Alfiere spettrale: lo stendardo che sventola, spazzata larga -----------------------------------------------------------
_B = dict(piega=2, gamba_l=(4, 5, 6), gamba_r=(-4, 5, 6), due_mani=True, presa_sx=5.0, braccio_r=(44, 16, 62), arma=(88, 0),
          presa=11.0, drappo=(0.72, -0.6, -0.12))
_LARGO = dict(presa=20.0, presa_sx=5.0, piega=16, gamba_l=(26, 9, 34), gamba_r=(-14, 10, 16))
_ALTO = {"right": {"presa": 7.0, "drappo": (-0.7, -0.7, 0.0)}}            # verso destra il drappo gli coprirebbe la faccia
ALFIERE = mosse(
    _B,
    idle=[dict(onda=i / 6, respiro=r, testa_off=(0, 0, -r * 0.5), drappo=(0.72, -0.6, -0.12 - 0.1 * r), per_vista=_ALTO)
          for i, r in enumerate((0, 0.4, 0.8, 1.0, 0.7, 0.3))],
    walk=unisci(passi(0.8, 0, 0.8), [dict(piega=8, onda=i / 4, drappo=(0.5, -0.9, 0.0), arma=(82 + d, 0), lato=l, per_vista=_ALTO)
                                     for i, (d, l) in enumerate(((0, 0.4), (2, 0.7), (4, 0.4), (2, 0), (0, -0.4),
                                                                 (2, -0.7), (4, -0.4), (2, 0)))]),
    anticipo=con([
        dict(_LARGO, piega=8, arma=(62, 60), braccio_r=(50, 40, 50), gira=12, onda=0.0, presa=13, drappo=(-0.7, -0.5, -0.2)),
        dict(_LARGO, arma=(30, 92), braccio_r=(60, 62, 34), gira=30, onda=0.25, drappo=(-0.6, -0.4, -0.5)),
        dict(_LARGO, piega=20, arma=(12, 112), braccio_r=(66, 74, 26), gira=44, onda=0.5, drappo=(-0.4, 0.3, -0.7),
             gamba_l=(32, 10, 44)),
        dict(_LARGO, piega=22, arma=(8, 120), braccio_r=(68, 78, 24), gira=50, onda=0.75, drappo=(-0.4, 0.3, -0.8),
             gamba_l=(36, 10, 50))], lampo=True),
    attack=[
        dict(_LARGO, piega=22, arma=(5, 100), braccio_r=(80, 66, 14), gira=38, onda=0.0, drappo=(-0.4, -0.9, 0.1), avanti=0.5),
        dict(_LARGO, piega=22, arma=(2, 52), braccio_r=(90, 40, 8), gira=12, onda=0.3, drappo=(0.2, -0.9, 0.1), avanti=0.5,
             gamba_l=(34, 8, 38), gamba_r=(-22, 8, 12)),
        dict(_LARGO, piega=24, arma=(-2, 4), braccio_r=(98, 14, 2), gira=-14, onda=0.6, drappo=(0.9, -0.4, 0.1), avanti=0.5,
             gamba_l=(40, 7, 42), gamba_r=(-32, 7, 8)),
        dict(_LARGO, piega=24, arma=(-3, -62), braccio_r=(90, -20, 14), gira=-46, onda=0.9, drappo=(0.6, 0.8, 0.1),
             avanti=1, gamba_l=(38, 8, 42), gamba_r=(-30, 9, 10)),
        dict(_LARGO, piega=18, arma=(16, -84), braccio_r=(74, -24, 34), gira=-40, onda=1.2, drappo=(0.3, 0.6, -0.6), avanti=1),
        dict(piega=6, arma=(62, -40), braccio_r=(54, 4, 56), gira=-12, onda=1.5, presa=13, drappo=(0.7, 0.2, -0.4))],
    stagger=con([
        dict(piega=20, avanti=-1.5, arma=(70, 40), sangue=0.8, onda=0.0, gamba_l=(12, 5, 22), gamba_r=(-12, 5, 18)),
        dict(piega=28, avanti=-2.5, inclina=8, arma=(58, 60), sangue=1.4, onda=0.3, gamba_l=(24, 6, 46), gamba_r=(-6, 6, 36)),
        dict(piega=24, avanti=-2, inclina=4, arma=(70, 40), sangue=0.6, onda=0.6, gamba_l=(26, 6, 50), gamba_r=(0, 6, 42)),
        dict(piega=12, avanti=-1, arma=(82, 10), onda=0.9)], faccia="dolore"),
    death=unisci(morte_avanti(dict(arma=(74, 30)), cade_arma=5,
                              tenuta=dict(due_mani=True, presa_sx=4, braccio_r=(66, 10, 40), arma=(87, 0), presa=8.0)),
                 [dict(onda=i / 5, due_mani=i < 5, drappo=(0.7, -0.5, -0.4) if i < 5 else (-0.75, 0.0, 0.0))
                  for i in range(10)]))


# --- Devoto fuori controllo: il turibolo pende, rotea sopra la testa e sputa braci ------------------------------------------
_B = dict(piega=8, gamba_l=(5, 6, 8), gamba_r=(-4, 6, 8), braccio_r=(52, 20, 44), braccio_l=(48, -16, 104), arma=(-88, 0),
          presa=0.6)
_SU = dict(braccio_r=(166, 16, 6), piega=8)
DEVOTO = mosse(
    _B,
    idle=[dict(arma=(-88, 0), piega=6, fumo=0), dict(arma=(-66, 0), piega=9, fumo=1), dict(arma=(-54, 0), piega=13, fumo=2,
                                                                              testa_off=(0, 0.6, -0.6)),
          dict(arma=(-80, 0), piega=13, fumo=3, testa_off=(0, 0.6, -0.6)), dict(arma=(-66, 180), piega=9, fumo=4),
          dict(arma=(-74, 180), piega=6, fumo=5)],
    walk=unisci(passi(1.1, 6, 1.0, 5), [
        dict(piega=18, arma=(-e, d), braccio_l=(120 + a, 30, 20), braccio_r=(56, 30, 30), inclina=a * 0.3, fumo=i)
        for i, (e, d, a) in enumerate(((52, 90, 0), (66, 90, 10), (88, 90, 16), (66, 270, 10), (52, 270, 0), (66, 270, -10),
                                       (88, 90, -16), (66, 90, -10)))]),
    anticipo=con([
        dict(piega=10, braccio_r=(110, 24, 20), arma=(-30, 60), braccio_l=(60, 30, 50), fumo=0),
        dict(_SU, piega=12, arma=(4, 90), braccio_l=(80, 36, 30), fumo=1, gamba_l=(18, 7, 22), gamba_r=(-10, 8, 12), ruota=1),
        dict(_SU, piega=14, arma=(4, 200), braccio_l=(90, 36, 20), fumo=2, gamba_l=(24, 8, 30), gamba_r=(-12, 9, 14), ruota=1),
        dict(_SU, piega=16, arma=(4, 320), braccio_l=(96, 30, 14), fumo=3, gamba_l=(28, 8, 36), gamba_r=(-14, 9, 16),
             ruota=1)], lampo=True),
    attack=[
        dict(_SU, piega=16, arma=(30, 180), braccio_l=(96, 20, 10), avanti=0.5, gamba_l=(28, 8, 34), gamba_r=(-16, 8, 14)),
        dict(piega=20, braccio_r=(136, 10, 10), arma=(44, 0), braccio_l=(60, 30, 14), avanti=1.5,
             gamba_l=(32, 7, 36), gamba_r=(-24, 7, 12)),
        dict(piega=26, braccio_r=(108, 4, 0), arma=(2, 0), braccio_l=(-10, 40, 10), avanti=2, braci=0.35,
             gamba_l=(38, 7, 40), gamba_r=(-32, 7, 8)),
        dict(piega=30, braccio_r=(96, 4, 0), arma=(-24, 0), braccio_l=(-20, 40, 10), avanti=2.5, braci=0.8,
             gamba_l=(40, 7, 44), gamba_r=(-34, 7, 6)),
        dict(piega=24, braccio_r=(76, 10, 10), arma=(-66, 0), braccio_l=(10, 26, 30), avanti=1.5, braci=1.3,
             gamba_l=(26, 7, 34), gamba_r=(-16, 7, 14)),
        dict(piega=12, arma=(-70, 180), braccio_l=(40, 0, 80))],
    stagger=con([
        dict(piega=18, avanti=-1.5, arma=(-40, 60), braccio_l=(120, 40, 20), braccio_r=(50, 50, 20), sangue=0.8,
             gamba_l=(14, 6, 24), gamba_r=(-12, 6, 14)),
        dict(piega=28, avanti=-2.5, inclina=-10, arma=(-20, 90), braccio_l=(130, 44, 30), braccio_r=(40, 64, 16), sangue=1.4,
             gamba_l=(24, 7, 44), gamba_r=(-4, 7, 32)),
        dict(piega=26, avanti=-2, arma=(-50, 270), braccio_l=(90, 10, 90), braccio_r=(40, 30, 30), sangue=0.6,
             gamba_l=(26, 7, 48), gamba_r=(2, 7, 40)),
        dict(piega=14, avanti=-1, arma=(-74, 0), braccio_l=(70, -14, 110))], faccia="dolore"),
    death=morte_avanti(dict(braccio_l=(120, 34, 20), braccio_r=(60, 50, 20), arma=(-50, 60)), cade_arma=4,
                       tenuta=dict(braccio_l=(84, -22, 90), braccio_r=(80, -10, 70), arma=(-88, 0))))


# --- Contrabbandiere: balestra imbracciata, mira in ginocchio, dardo e rinculo ----------------------------------------------
_B = dict(piega=6, due_mani=True, presa_sx=5.5, presa=3.0, braccio_r=(18, 26, 76), arma=(-24, -34), gamba_l=(8, 7, 12),
          gamba_r=(-8, 7, 10), corda=1, dardo=0.1)
_GIN = dict(gamba_l=(84, 6, 92), gamba_r=(4, 8, 94), piega=12)
_MIRA = dict(_GIN, braccio_r=(44, 34, 96), arma=(1, 0), presa=4.0, presa_sx=6.0)
BALESTRA = mosse(
    _B,
    idle=[dict(), dict(gira=-12, respiro=0.5, testa_off=(-0.6, 0, 0)), dict(gira=-18, respiro=0.8, testa_off=(-1, 0, 0)),
          dict(respiro=0.4), dict(gira=14, testa_off=(0.6, 0, 0)), dict(gira=18, respiro=0.5, testa_off=(1, 0, 0))],
    walk=unisci(passi(0.95, 10, 0.85), [dict(piega=16, arma=(-14, -16 + d), braccio_r=(20, 26, 78), lato=d * 0.08)
                                        for d in (0, 4, 6, 4, 0, -4, -6, -4)]),
    anticipo=con([
        dict(piega=14, arma=(-14, -10), gamba_l=(40, 7, 60), gamba_r=(6, 8, 50)),
        dict(_GIN, arma=(-4, 0), braccio_r=(32, 32, 88)),
        dict(_MIRA, testa_off=(0.6, 0.6, -0.6)),
        dict(_MIRA, piega=14, testa_off=(0.8, 0.8, -0.8))], lampo=True),
    attack=[
        dict(_MIRA, piega=14, testa_off=(0.8, 0.8, -0.8)), dict(_MIRA, piega=14, testa_off=(0.8, 0.8, -0.8)),
        dict(_MIRA, arma=(9, 0), braccio_r=(34, 36, 104), avanti=-1, corda=0, dardo=6, scoppio=1),
        dict(_MIRA, arma=(20, 0), braccio_r=(30, 36, 110), avanti=-1.6, corda=0, dardo=14),
        dict(_GIN, arma=(-10, -10), braccio_r=(30, 30, 84), corda=0, dardo=0),
        dict(piega=12, arma=(-24, -24), gamba_l=(36, 7, 56), gamba_r=(2, 8, 46), corda=0, dardo=0)],
    stagger=con([
        dict(piega=20, avanti=-1.5, due_mani=False, braccio_l=(46, -20, 84), braccio_r=(20, 50, 30), arma=(-10, 60),
             sangue=0.8, gamba_l=(12, 5, 22), gamba_r=(-12, 5, 16)),
        dict(piega=30, avanti=-2.5, inclina=8, due_mani=False, braccio_l=(50, -26, 90), braccio_r=(16, 60, 24),
             arma=(0, 76), sangue=1.4, gamba_l=(28, 6, 52), gamba_r=(-2, 6, 40)),
        dict(piega=26, avanti=-2, due_mani=False, braccio_l=(50, -26, 90), arma=(-30, 20), sangue=0.6,
             gamba_l=(28, 7, 54), gamba_r=(4, 7, 46)),
        dict(piega=14, avanti=-1)], faccia="dolore"),
    death=unisci(morte_indietro(dict(braccio_l=(48, -24, 86), braccio_r=(30, 40, 30), arma=(-20, 40)),
                                ((70, 30, 90), (110, 66, 10)), cade_arma=3),
                 [dict(due_mani=False, corda=int(i < 3), dardo=0) for i in range(10)]))


# --- Custode della cripta: appoggiato alla mazza, la trascina, la schianta a terra -------------------------------------------
_B = dict(piega=14, due_mani=True, presa_sx=-1.6, presa=1.8, braccio_r=(52, -26, 14), arma=(-83, 0), gamba_l=(4, 9, 6),
          gamba_r=(-4, 9, 6))
_SCHIANTO = dict(due_mani=True, presa_sx=-2.2, presa=3.4, piega=42, braccio_r=(82, -16, 2), arma=(-52, 0),
                 gamba_l=(46, 9, 66), gamba_r=(-20, 10, 22), per_vista={"down": {"avanti": -9}})
CUSTODE = mosse(
    _B,
    idle=[dict(respiro=r, piega=14 + r * 3, testa_off=(0, r * 0.6, -r * 0.7), braccio_r=(52 + r * 8, -26, 14 + r * 2)) for r in (0, 0.5, 1.1, 1.5, 1.1, 0.5)],
    walk=unisci(passi(0.75, 4, 0.7, 5), [
        dict(due_mani=False, piega=16, presa=2.4, braccio_r=(-6, 16, 4), arma=(-52 + d, 168), braccio_l=(a, 14, 16),
             inclina=i, lato=i * 0.18, volo=0)
        for d, a, i in ((0, -22, 2), (2, -12, 6), (0, 4, 8), (-2, 16, 5), (0, 26, -1), (2, 16, -5), (0, 0, -7), (-2, -14, -3))]),
    anticipo=con([
        dict(piega=24, gira=20, presa=3.0, braccio_r=(20, 24, 10), arma=(-44, 150), gamba_l=(30, 9, 44), gamba_r=(6, 10, 34)),
        dict(piega=18, gira=20, presa=3.4, presa_sx=-2.4, braccio_r=(96, 30, 60), arma=(20, 158), gamba_l=(26, 9, 36),
             gamba_r=(-8, 10, 20)),
        dict(piega=14, gira=8, presa=3.4, presa_sx=-2.4, braccio_r=(126, 6, 56), arma=(44, 172), gamba_l=(24, 9, 30),
             gamba_r=(-12, 10, 14)),
        dict(piega=14, presa=3.4, presa_sx=-2.4, braccio_r=(132, 0, 56), arma=(48, 178), gamba_l=(26, 9, 32),
             gamba_r=(-14, 10, 14), avanti=0.6)], lampo=True),
    attack=[
        dict(piega=16, presa=3.4, presa_sx=-2.4, braccio_r=(146, -4, 24), arma=(62, 176), avanti=0, gamba_l=(28, 9, 32),
             gamba_r=(-18, 9, 12)),
        dict(piega=26, presa=3.4, presa_sx=-2.4, braccio_r=(120, -10, 16), arma=(40, 0), avanti=-1, per_vista={"down": {"avanti": -4}}, gamba_l=(36, 9, 44),
             gamba_r=(-20, 9, 14)),
        dict(_SCHIANTO, crepe=0.6, sassi=0.35),
        dict(_SCHIANTO, piega=42, crepe=1.0, sassi=0.8, gamba_l=(50, 9, 74)),
        dict(_SCHIANTO, piega=38, crepe=1.0, sassi=0),
        dict(piega=24, braccio_r=(64, -20, 8), arma=(-76, 0), presa=2.0, gamba_l=(24, 9, 34), gamba_r=(-6, 9, 14), crepe=0.7, per_vista={"down": {"avanti": -7}})],
    stagger=con([
        dict(piega=24, avanti=-1, due_mani=False, braccio_l=(40, 30, 30), arma=(-50, 60), sangue=0.8, inclina=5),
        dict(piega=32, avanti=-2, due_mani=False, braccio_l=(50, 44, 20), arma=(-44, 60), sangue=1.3, inclina=10, gamba_l=(24, 9, 46),
             gamba_r=(0, 9, 34)),
        dict(piega=28, avanti=-1.5, sangue=0.5, arma=(-66, 30), braccio_r=(66, -6, 20), inclina=4, gamba_l=(22, 9, 42), gamba_r=(2, 9, 34)),
        dict(piega=20, avanti=-0.6, braccio_r=(60, -6, 18))], faccia="dolore"),
    death=morte_avanti(dict(arma=(-36, 70), due_mani=False), cade_arma=5, s=1.1,
                       tenuta=dict(due_mani=True, presa_sx=-1.6, presa=1.8, braccio_r=(74, 4, 24), arma=(-24, 70))))


# --- Lettore proibito: legge, il libro si alza e brilla, parte un glifo ------------------------------------------------------
_B = dict(piega=14, gamba_l=(4, 4, 6), gamba_r=(-3, 4, 6), braccio_l=(62, -18, 58), braccio_r=(20, 14, 30), arma=(-60, 20),
          testa_off=(0, 0.8, -0.8), brilla=0.2)
_APERTE = dict(piega=6, testa_off=(0, 0, 0.4))
_LIBRO_SU = {"up": {"libro": (0, 12, 13)}, "down": {"libro": (0, 11, -2)}}       # di spalle si alza sopra la testa
LETTORE = mosse(
    _B,
    idle=[dict(pagina=0), dict(pagina=0, respiro=0.6), dict(pagina=1, braccio_r=(62, -20, 64), arma=(10, -40)),
          dict(pagina=2, braccio_r=(66, -34, 68), arma=(10, -60), respiro=0.5), dict(pagina=3, braccio_r=(46, -6, 50), arma=(-20, -10)),
          dict(pagina=0, testa_off=(0, 0.2, 0.4), piega=10)],
    walk=unisci(passi(0.6, 4, 0.55), [dict(piega=18, braccio_r=(a, 14, 24), pagina=p, brilla=0.2 + 0.1 * (i % 2))
                                      for i, (a, p) in enumerate(((14, 0), (8, 0), (0, 1), (-6, 2), (-10, 3), (-6, 0), (2, 0),
                                                                  (10, 0)))]),
    anticipo=con([
        dict(piega=10, braccio_l=(70, 6, 50), braccio_r=(66, 10, 50), arma=(40, 0), libro=(-1, 9, 1), brilla=0.5, pagina=1),
        dict(_APERTE, braccio_l=(84, 24, 40), braccio_r=(84, 24, 40), arma=(60, 0), libro=(0, 12, 2), per_vista=_LIBRO_SU, brilla=1.0, pagina=2),
        dict(_APERTE, braccio_l=(100, 34, 36), braccio_r=(100, 34, 36), arma=(70, 0), libro=(0, 12.5, 3), per_vista=_LIBRO_SU, brilla=1.5, pagina=3),
        dict(_APERTE, piega=8, braccio_l=(110, 38, 34), braccio_r=(110, 38, 34), arma=(76, 0), libro=(0, 13, 4), per_vista=_LIBRO_SU, brilla=2.0,
             pagina=1, gamba_l=(14, 5, 16), gamba_r=(-10, 5, 10))], lampo=True),
    attack=[
        dict(_APERTE, piega=10, braccio_l=(116, 34, 30), braccio_r=(116, 34, 30), arma=(70, 0), libro=(0, 13, 4), per_vista=_LIBRO_SU, brilla=2.2,
             pagina=2, glifo=(17, 0.5), gamba_l=(16, 5, 18), gamba_r=(-12, 5, 10)),
        dict(piega=16, braccio_l=(108, 16, 14), braccio_r=(108, 16, 14), arma=(30, 0), libro=(0, 13, 3), per_vista=_LIBRO_SU, brilla=2.0,
             pagina=3, glifo=(19, 0.75), testa_off=(0, 0, 0), avanti=1, gamba_l=(22, 5, 22), gamba_r=(-18, 5, 8)),
        dict(piega=20, braccio_l=(104, 8, 0), braccio_r=(104, 8, 0), arma=(8, 0), libro=(0, 12, 2), per_vista=_LIBRO_SU, brilla=1.4, pagina=1,
             glifo=(21, 1.0), testa_off=(0, 0, 0), avanti=2, gamba_l=(28, 5, 26), gamba_r=(-24, 5, 6)),
        dict(piega=20, braccio_l=(102, 8, 0), braccio_r=(102, 8, 0), arma=(6, 0), libro=(0, 11, 1), per_vista=_LIBRO_SU, brilla=0.8, pagina=2,
             glifo=(24, 1.0), testa_off=(0, 0, 0), avanti=2, gamba_l=(28, 5, 26), gamba_r=(-24, 5, 6)),
        dict(piega=16, braccio_l=(80, -6, 30), braccio_r=(60, 10, 30), arma=(-20, 0), libro=(-1, 9, 1), brilla=0.4, pagina=0,
             avanti=1, gamba_l=(16, 5, 16), gamba_r=(-12, 5, 8)),
        dict(pagina=0)],
    stagger=con([
        dict(piega=22, avanti=-1.5, braccio_l=(60, 30, 40), braccio_r=(50, -20, 84), arma=(20, -40), sangue=0.8,
             libro=(-6, 6, 4), gamba_l=(12, 4, 24), gamba_r=(-10, 4, 18)),
        dict(piega=32, avanti=-2.5, braccio_l=(70, 44, 30), braccio_r=(54, -26, 90), arma=(20, -50), sangue=1.4,
             libro=(-9, 7, 7), gamba_l=(26, 5, 50), gamba_r=(0, 5, 42), pagina=2),
        dict(piega=30, avanti=-2, braccio_l=(76, 24, 30), braccio_r=(54, -26, 90), arma=(20, -50), sangue=0.6,
             libro=(-6, 7, 3), gamba_l=(26, 5, 50), gamba_r=(2, 5, 44), pagina=3),
        dict(piega=20, avanti=-1)], faccia="dolore"),
    death=unisci(morte_avanti(dict(braccio_l=(70, 30, 30), braccio_r=(52, -24, 88), arma=(-20, 0)), cade_arma=3,
                              tenuta=dict(braccio_l=(70, 14, 20), braccio_r=(30, 10, 20), arma=(-40, 20))),
                 [dict(libro=l, brilla=b, pagina=i % 4) for i, (l, b) in enumerate(
                     (((-4, 6, 4), 0.4), ((-6, 8, 6), 0.4), ((-8, 9, 2), 0.3)) + (("terra", 0.2),) * 3 + (("terra", 0),) * 4)]))


# --- Soldato caduto: dietro lo scudo, spallata di scudo e poi il fendente -----------------------------------------------------
_B = dict(piega=10, gamba_l=(18, 6, 20), gamba_r=(-14, 7, 14), braccio_l=(74, -10, 46), braccio_r=(4, 24, 66), arma=(24, 12))
SOLDATO = mosse(
    _B,
    idle=[dict(), dict(respiro=0.6), dict(respiro=1.0, braccio_r=(40, 0, 60), arma=(46, -40)),
          dict(respiro=0.8, braccio_r=(56, -10, 50), arma=(34, -64)), dict(respiro=0.4, braccio_r=(40, 0, 60), arma=(46, -40)),
          dict()],
    walk=unisci(passi(0.8, 8, 0.85), [dict(piega=16, braccio_l=(84, -8, 38), braccio_r=(-4, 26, 74), arma=(22, 10), lato=l)
                                      for l in (0.4, 0.7, 0.4, 0, -0.4, -0.7, -0.4, 0)]),
    anticipo=con([
        dict(piega=14, braccio_l=(88, -8, 30), braccio_r=(50, 34, 70), arma=(50, 100), gamba_l=(26, 7, 30)),
        dict(piega=18, gira=12, braccio_l=(98, -6, 14), braccio_r=(96, 40, 70), arma=(56, 140), gamba_l=(32, 7, 40),
             gamba_r=(-14, 8, 16)),
        dict(piega=22, gira=20, braccio_l=(104, -4, 8), braccio_r=(116, 40, 74), arma=(52, 160), gamba_l=(38, 8, 52),
             gamba_r=(-14, 8, 18)),
        dict(piega=24, gira=22, braccio_l=(106, -4, 6), braccio_r=(120, 40, 76), arma=(50, 164), gamba_l=(40, 8, 56),
             gamba_r=(-14, 8, 18))], lampo=True),
    attack=[
        dict(piega=26, gira=16, braccio_l=(108, 0, 0), braccio_r=(124, 34, 66), arma=(58, 160), avanti=3,
             gamba_l=(44, 6, 44), gamba_r=(-34, 7, 8)),
        dict(piega=22, gira=2, braccio_l=(70, 44, 34), braccio_r=(134, 18, 30), arma=(64, 20), avanti=1.5,
             gamba_l=(40, 6, 40), gamba_r=(-30, 7, 8)),
        dict(piega=26, gira=-20, braccio_l=(30, 50, 40), braccio_r=(84, 6, 18), arma=(-10, -8), avanti=-0.6,
             gamba_l=(46, 6, 48), gamba_r=(-38, 7, 6)),
        dict(piega=32, gira=-34, braccio_l=(16, 52, 40), braccio_r=(78, -10, 0), arma=(-42, -30), avanti=1,
             gamba_l=(50, 6, 56), gamba_r=(-40, 7, 6)),
        dict(piega=22, gira=-14, braccio_l=(50, 20, 44), braccio_r=(44, 6, 30), arma=(-20, -10), avanti=2,
             gamba_l=(30, 6, 34), gamba_r=(-20, 7, 12)),
        dict()],
    stagger=con([
        dict(piega=18, avanti=-1.5, gira=16, braccio_l=(70, 30, 30), braccio_r=(10, 50, 24), arma=(-10, 60), sangue=0.8,
             gamba_l=(12, 6, 22), gamba_r=(-14, 6, 16)),
        dict(piega=28, avanti=-2.5, gira=26, braccio_l=(60, 46, 30), braccio_r=(0, 60, 20), arma=(-20, 70), sangue=1.4,
             gamba_l=(28, 6, 52), gamba_r=(-4, 6, 40)),
        dict(piega=26, avanti=-2, braccio_l=(80, 0, 50), braccio_r=(20, 30, 20), arma=(-50, 20), sangue=0.6,
             gamba_l=(40, 7, 72), gamba_r=(4, 7, 56)),
        dict(piega=16, avanti=-1)], faccia="dolore"),
    death=morte_avanti(dict(braccio_l=(60, 40, 30), braccio_r=(10, 44, 20), arma=(-30, 40)), cade_arma=5,
                       tenuta=dict(braccio_l=(30, 30, 20), braccio_r=(80, 14, 24), arma=(-44, 44))))


# --- Pirata naufrago: sciabola in spalla, camminata da barca, fendente orizzontale --------------------------------------------
_B = dict(piega=2, gamba_l=(8, 10, 10), gamba_r=(-4, 7, 2), braccio_r=(48, 20, 58), braccio_l=(-22, 46, 84), arma=(76, 20),
          inclina=3)
PIRATA = mosse(
    _B,
    idle=[dict(), dict(respiro=0.4, inclina=4, arma=(62, 10)), dict(respiro=0.8, inclina=5, arma=(56, 172)),   # se la batte sulla spalla
          dict(respiro=0.8, inclina=5, arma=(66, 176)), dict(respiro=0.4, inclina=4, arma=(56, 172)), dict(inclina=2, arma=(86, 20))],
    walk=unisci(passi(1.05, 0, 0.9, 9), [
        dict(piega=4, inclina=i, lato=i * 0.2, braccio_l=(a, 30, 24), braccio_r=(48, 20, 58), arma=(74 + i * 0.8, 20))
        for i, a in ((0, -30), (6, -18), (9, 0), (6, 18), (0, 30), (-6, 18), (-9, 0), (-6, -18))]),
    anticipo=con([
        dict(piega=10, gira=10, braccio_r=(70, 40, 60), arma=(40, 110), braccio_l=(40, 10, 40), gamba_l=(20, 8, 24),
             gamba_r=(-8, 9, 10)),
        dict(piega=16, gira=30, braccio_r=(80, 70, 24), arma=(14, 120), braccio_l=(74, -8, 26), gamba_l=(30, 8, 38),
             gamba_r=(-12, 10, 14)),
        dict(piega=20, gira=46, braccio_r=(84, 80, 14), arma=(8, 142), braccio_l=(92, -14, 14), gamba_l=(36, 9, 48),
             gamba_r=(-14, 10, 16)),
        dict(piega=22, gira=50, braccio_r=(86, 82, 12), arma=(6, 150), braccio_l=(96, -16, 10), gamba_l=(40, 9, 54),
             gamba_r=(-14, 10, 18))], lampo=True, inclina=0),
    attack=con([
        dict(piega=22, gira=36, braccio_r=(92, 70, 8), arma=(4, 112), braccio_l=(80, 10, 14), avanti=1.5,
             gamba_l=(40, 8, 44), gamba_r=(-24, 8, 12)),
        dict(piega=24, gira=6, braccio_r=(100, 44, 4), arma=(2, 56), braccio_l=(40, 36, 20), avanti=1,
             gamba_l=(42, 7, 42), gamba_r=(-32, 8, 8)),
        dict(piega=26, gira=-22, braccio_r=(104, 12, 0), arma=(0, 2), braccio_l=(0, 50, 20), avanti=0.4,
             gamba_l=(46, 7, 46), gamba_r=(-38, 8, 6)),
        dict(piega=26, gira=-54, braccio_r=(98, -22, 10), arma=(-4, -72), braccio_l=(-20, 54, 20), avanti=1.5,
             gamba_l=(46, 7, 48), gamba_r=(-36, 9, 6)),
        dict(piega=18, gira=-40, braccio_r=(80, -26, 40), arma=(16, -96), braccio_l=(0, 40, 40), avanti=1.5,
             gamba_l=(28, 8, 32), gamba_r=(-18, 9, 10)),
        dict(piega=8, gira=-6, braccio_r=(60, 10, 90), arma=(74, 60))], inclina=0),
    stagger=con([
        dict(piega=18, avanti=-1.5, inclina=-8, braccio_l=(50, 40, 20), braccio_r=(20, 56, 20), arma=(0, 70), sangue=0.8,
             gamba_l=(14, 6, 26), gamba_r=(-12, 6, 14)),
        dict(piega=28, avanti=-2.5, inclina=-14, braccio_l=(60, 50, 16), braccio_r=(16, 70, 14), arma=(10, 86), sangue=1.4,
             gamba_l=(28, 8, 50), gamba_r=(-4, 8, 36)),
        dict(piega=26, avanti=-2, inclina=-6, braccio_l=(50, -22, 86), braccio_r=(20, 40, 24), arma=(-30, 40), sangue=0.6,
             gamba_l=(30, 8, 54), gamba_r=(2, 8, 44)),
        dict(piega=14, avanti=-1, inclina=0, braccio_l=(48, -20, 84), braccio_r=(20, 24, 40), arma=(-20, 20))], faccia="dolore"),
    death=con(morte_indietro(dict(braccio_l=(48, -22, 84), braccio_r=(20, 50, 20), arma=(0, 60)),
                             ((108, 66, 8), (112, 40, 60)), cade_arma=4), inclina=0))


# --- Scheletro delle catacombe: scatti da burattino, fendente che schiocca, crolla in un mucchio d'ossa -----------------------
_B = dict(piega=10, gamba_l=(8, 7, 14), gamba_r=(-8, 7, 14), braccio_l=(10, 16, 20), braccio_r=(24, 16, 24), arma=(-24, 20))
_STORTA = dict(testa_off=(1.6, 0, -0.8), inclina=-6)
SCHELETRO = mosse(
    _B,
    idle=[dict(), dict(_STORTA), dict(_STORTA, braccio_l=(60, 30, 80)), dict(testa_off=(-1.4, 0, -0.6), inclina=7,
                                                                       braccio_l=(60, 30, 80)),
          dict(inclina=7, braccio_r=(50, 34, 70), arma=(40, 60)), dict(piega=16, testa_off=(0, 1.2, -1.4))],
    walk=[dict(p, piega=12, inclina=i, braccio_l=(a, 20, 8), braccio_r=(-a + 10, 20, 8), arma=(-50, 10 + a * 0.5),
               testa_off=(t, 0.4, -abs(t) * 0.5))
          for p, i, a, t in zip([passi(1.05, 0, 0.5, 5)[k] for k in (0, 0, 2, 3, 4, 4, 6, 7)],
                                (6, 6, 2, -2, -6, -6, -2, 2), (-30, -30, -8, 14, 30, 30, 8, -14),
                                (1.4, 1.4, 0, -0.6, -1.4, -1.4, 0, 0.6))],
    anticipo=con([
        dict(piega=14, braccio_r=(70, 40, 90), arma=(70, 90), testa_off=(1, 0, 0), gamba_l=(20, 8, 28)),
        dict(piega=18, gira=20, braccio_r=(120, 44, 90), arma=(40, 170), braccio_l=(70, 6, 10), gamba_l=(26, 9, 36),
             gamba_r=(-14, 9, 18), testa_off=(-1, 0, 0)),
        dict(piega=20, gira=28, braccio_r=(134, 40, 96), arma=(28, 178), braccio_l=(88, 0, 4), gamba_l=(30, 9, 42),
             gamba_r=(-14, 9, 18), testa_off=(1, 0, 0), lato=0.6),
        dict(piega=20, gira=28, braccio_r=(134, 40, 96), arma=(28, 178), braccio_l=(88, 0, 4), gamba_l=(30, 9, 42),
             gamba_r=(-14, 9, 18), testa_off=(-1, 0, 0), lato=-0.6)], lampo=True),
    attack=[
        dict(piega=20, gira=28, braccio_r=(134, 40, 96), arma=(28, 178), braccio_l=(88, 0, 4), gamba_l=(30, 9, 42),
             gamba_r=(-14, 9, 18)),
        dict(piega=22, gira=16, braccio_r=(150, 24, 40), arma=(70, 100), braccio_l=(60, 20, 10), avanti=1.5,
             gamba_l=(36, 8, 38), gamba_r=(-26, 8, 8)),
        dict(piega=30, gira=-24, braccio_r=(106, 0, 0), arma=(-14, -8), braccio_l=(-30, 40, 0), avanti=0.5,
             gamba_l=(48, 7, 46), gamba_r=(-42, 7, 2), testa_off=(0, 1, 0)),
        dict(piega=44, gira=-44, braccio_r=(84, -16, 0), arma=(-54, -40), braccio_l=(-60, 44, -10), avanti=1,
             gamba_l=(50, 7, 52), gamba_r=(-44, 7, 0), testa_off=(-1.4, 1, -1)),
        dict(piega=40, gira=-40, braccio_r=(60, -16, 0), arma=(-50, -40), braccio_l=(-20, 30, 0), avanti=0,
             gamba_l=(40, 7, 46), gamba_r=(-30, 7, 8), testa_off=(1, 1, -1)),
        dict(piega=16)],
    stagger=con([
        dict(piega=16, avanti=-1.5, testa_off=(-2, -1, 1.5), braccio_l=(60, 60, 0), braccio_r=(50, 60, 0), arma=(10, 80),
             sangue=0.7, gamba_l=(18, 8, 10), gamba_r=(-14, 8, 6)),
        dict(piega=24, avanti=-2.5, inclina=14, testa_off=(2.4, -1, 2), braccio_l=(80, 74, -10), braccio_r=(20, 74, 0),
             arma=(-20, 90), sangue=1.3, gamba_l=(26, 10, 40), gamba_r=(-10, 8, 20)),
        dict(piega=22, avanti=-2, inclina=-10, testa_off=(-1.6, 0, 0), braccio_l=(20, 40, 60), braccio_r=(10, 40, 10),
             arma=(-50, 40), sangue=0.6, gamba_l=(20, 8, 40), gamba_r=(4, 8, 40)),
        dict(piega=14, avanti=-1, testa_off=(0.8, 0, -0.4))], faccia="dolore"),
    death=[
        dict(piega=12, avanti=-1, sangue=0.8, testa_off=(1, 0, 1), braccio_l=(50, 50, 0), braccio_r=(50, 50, 0), arma=(0, 60)),
        dict(piega=8, inclina=-10, testa_off=(0, 0, 4.5), braccio_l=(90, 70, 0), braccio_r=(80, 70, 0), arma=(20, 80),
             gamba_l=(10, 14, 10), gamba_r=(-10, 14, 10)),
        dict(piega=26, inclina=12, testa_via=(2, 4, 34), braccio_l=(10, 30, 0), braccio_r=(10, 34, 0), arma_a_terra=True,
             gamba_l=(50, 14, 84), gamba_r=(30, 14, 84)),
        dict(mucchio=0.35, testa_via=(4, 6, 24), arma_a_terra=True), dict(mucchio=0.7, testa_via=(6, 7, 11), arma_a_terra=True,
                                                                       testa_quarti=1),
        dict(mucchio=1.0, testa_via=(8, 8, 5.5), arma_a_terra=True, testa_quarti=2),
        dict(mucchio=1.0, testa_via=(10, 9, 9), arma_a_terra=True, testa_quarti=3),
        dict(mucchio=1.0, testa_via=(12, 9.5, 5.5), arma_a_terra=True, testa_quarti=0),
        dict(mucchio=1.0, testa_via=(14, 10, 5.5), arma_a_terra=True, testa_quarti=1),
        dict(mucchio=1.0, testa_via=(14, 10, 5.5), arma_a_terra=True, testa_quarti=1)])


# --- Boss (cella 160, piedi a 125): Re dei Ratti ------------------------------------------------------------------------------
_B = dict(piega=16, gamba_l=(10, 9, 16), gamba_r=(-8, 9, 14), braccio_l=(16, 24, 34), braccio_r=(28, 22, 20), arma=(-52, 20),
          presa=4.0)
_RE_GIU = dict(due_mani=True, presa_sx=-3.4, presa=6.0, piega=46, braccio_r=(72, -16, 0), arma=(-54, 0), gamba_l=(58, 9, 86),
               gamba_r=(-28, 10, 34))
RE_DEI_RATTI = mosse(
    _B,
    idle=[dict(respiro=r, piega=16 + r * 2.2, braccio_l=(16, 24 - r * 3, 34), testa_off=(0, r * 0.8, -r), ratti=i)
          for i, r in enumerate((-1.2, 0.2, 1.8, 3.0, 1.8, 0.2))],
    walk=unisci(passi(0.8, 6, 0.8, 7), [
        dict(piega=18, inclina=i, lato=i * 0.5, braccio_l=(a, 26, 26), braccio_r=(18 - a * 0.3, 24, 16), arma=(-46, 20), ratti=n)
        for n, (i, a) in enumerate(((1, -24), (5, -14), (7, 2), (4, 16), (-1, 26), (-5, 16), (-7, 0), (-4, -14)))]),
    anticipo=con([
        dict(piega=24, gira=20, due_mani=True, presa_sx=-3.4, presa=6, braccio_r=(30, 24, 30), arma=(-20, 130),
             gamba_l=(24, 10, 34), gamba_r=(-4, 11, 20), ratti=0),
        dict(piega=20, gira=20, due_mani=True, presa_sx=-3.4, presa=6, braccio_r=(96, 28, 60), arma=(26, 160),
             gamba_l=(28, 10, 38), gamba_r=(-10, 11, 18), ratti=1),
        dict(piega=18, gira=8, due_mani=True, presa_sx=-3.4, presa=6, braccio_r=(140, 16, 44), arma=(56, 174),
             gamba_l=(30, 10, 40), gamba_r=(-14, 11, 16), ratti=2),
        dict(piega=18, due_mani=True, presa_sx=-3.4, presa=6, braccio_r=(150, 10, 38), arma=(64, 178), avanti=2,
             gamba_l=(32, 10, 42), gamba_r=(-16, 11, 16), ratti=3)], lampo=True),
    attack=[
        dict(piega=20, due_mani=True, presa_sx=-3.4, presa=6, braccio_r=(154, 0, 20), arma=(70, 176), avanti=2,
             gamba_l=(34, 10, 40), gamba_r=(-20, 10, 14), ratti=1),
        dict(piega=30, due_mani=True, presa_sx=-3.4, presa=6, braccio_r=(124, -8, 6), arma=(34, 0), avanti=2,
             gamba_l=(40, 9, 48), gamba_r=(-22, 10, 14), ratti=2),
        dict(_RE_GIU, crepe=0.6, sassi=0.35, ratti=3), dict(_RE_GIU, piega=47, crepe=1.0, sassi=0.8, ratti=2),
        dict(_RE_GIU, piega=40, crepe=1.0, sassi=0, ratti=1),
        dict(piega=26, braccio_r=(50, 14, 14), arma=(-46, 10), gamba_l=(26, 9, 36), gamba_r=(-10, 9, 14), crepe=0.7, ratti=0)],
    stagger=con([
        dict(piega=24, avanti=-3, braccio_l=(60, -20, 90), sangue=1.6, inclina=5, ratti=2),
        dict(piega=34, avanti=-6, braccio_l=(66, -26, 96), sangue=2.8, inclina=10, gamba_l=(28, 9, 52), gamba_r=(0, 9, 38),
             ratti=3),
        dict(piega=30, avanti=-4, braccio_l=(66, -26, 96), sangue=1.2, inclina=4, gamba_l=(26, 9, 48), gamba_r=(2, 9, 38),
             ratti=1),
        dict(piega=22, avanti=-2, braccio_l=(50, -10, 80), ratti=0)], faccia="dolore"),
    death=con(morte_avanti(dict(braccio_l=(60, -22, 92), braccio_r=(30, 30, 20), arma=(-52, 20)), s=2.15, cade_arma=5,
                           tenuta=dict(due_mani=True, presa_sx=-3.4, presa=3.0, braccio_r=(66, -4, 20), arma=(-72, 0))),
              ratti_via=0))
for _i, (_t, _p) in enumerate(RE_DEI_RATTI["death"]["chiavi"]):     # i ratti saltano giu' e scappano
    _p["ratti_via"] = max(0, _i - 3)


# --- Madre delle Radici: braccia al cielo, le radici escono da terra ------------------------------------------------------------
_B = dict(piega=6, gamba_l=(4, 9, 6), gamba_r=(-4, 9, 6), braccio_l=(16, 26, 24), braccio_r=(16, 26, 24))
_PROFILO = dict(braccio_l=(128, 26, 16), braccio_r=(134, 26, 16))      # di profilo le braccia alzate stanno davanti alla chioma
_CIELO = dict(braccio_l=(168, 30, 8), braccio_r=(168, 30, 8), piega=6, per_vista={"left": _PROFILO, "right": _PROFILO})
_SCAVA = dict(piega=38, braccio_l=(84, 14, 4), braccio_r=(84, 14, 4), avanti=4, gamba_l=(40, 10, 58), gamba_r=(-16, 11, 22))
MADRE = mosse(
    _B,
    idle=[dict(inclina=i, braccio_l=(16 + a, 26 + i * 1.5, 24), braccio_r=(16 - a, 26 - i * 1.5, 24), foglie=n / 6,
               testa_off=(i * 0.3, 0, 0))
          for n, (i, a) in enumerate(((0, 0), (3.5, 6), (5, 8), (0, 0), (-3.5, -6), (-5, -8)))],
    walk=unisci(passi(0.6, 4, 0.5, 9), [
        dict(piega=12, inclina=i, lato=i * 0.4, braccio_l=(a + 16, 30, 26), braccio_r=(-a + 16, 30, 26), foglie=n / 8, passo=n)
        for n, (i, a) in enumerate(((0, -14), (4, -8), (6, 0), (4, 8), (0, 14), (-4, 8), (-6, 0), (-4, -8)))]),
    anticipo=con([
        dict(piega=24, braccio_l=(50, 14, 10), braccio_r=(50, 14, 10), gamba_l=(20, 10, 34), gamba_r=(6, 10, 30), foglie=0.1),
        dict(piega=14, braccio_l=(100, 40, 24), braccio_r=(100, 40, 24), foglie=0.3, suolo=0.3),
        dict(_CIELO, braccio_l=(140, 36, 20), braccio_r=(140, 36, 20), foglie=0.5, suolo=0.6),
        dict(_CIELO, foglie=0.7, suolo=1.0, testa_off=(0, 0, 1))], lampo=True),
    attack=[
        dict(_CIELO, piega=12, avanti=2, suolo=1.0, foglie=0.8),
        dict(piega=26, braccio_l=(124, 18, 6), braccio_r=(124, 18, 6), avanti=3, suolo=1.0, radici=0.15, gamba_l=(28, 10, 38),
             gamba_r=(-10, 11, 18)),
        dict(_SCAVA, suolo=1.0, radici=0.75, sassi=0.35), dict(_SCAVA, piega=40, suolo=1.0, radici=1.0, sassi=0.8),
        dict(_SCAVA, piega=34, suolo=1.0, radici=0.7),
        dict(piega=18, braccio_l=(50, 22, 14), braccio_r=(50, 22, 14), suolo=0.6, radici=0.25, foglie=0.2)],
    stagger=con([
        dict(piega=20, avanti=-3, inclina=8, braccio_l=(70, 50, 30), braccio_r=(40, 60, 20), sangue=1.6, foglie=0.2),
        dict(piega=30, avanti=-6, inclina=14, braccio_l=(90, 60, 40), braccio_r=(40, 74, 16), sangue=2.8, foglie=0.5,
             gamba_l=(22, 10, 40), gamba_r=(-4, 10, 26)),
        dict(piega=26, avanti=-4, inclina=-6, braccio_l=(60, 40, 40), braccio_r=(60, 40, 40), sangue=1.2, foglie=0.8,
             gamba_l=(20, 10, 38), gamba_r=(0, 10, 30)),
        dict(piega=14, avanti=-2, foglie=0.95)], faccia="dolore"),
    death=con(morte_avanti(dict(braccio_l=(110, 50, 30), braccio_r=(60, 60, 20)), s=2.15, cade_arma=99), due_mani=False))
for _i, (_t, _p) in enumerate(MADRE["death"]["chiavi"]):            # perde le foglie finche' l'ultima e' a terra
    _p["foglie"] = 0.1 + _i * 0.1 if _i < 8 else -1


# --- Archivista Capo: i libri gli girano intorno, poi volano in avanti -------------------------------------------------------------
_B = dict(piega=4, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_r=(34, 24, 66), braccio_l=(40, 10, 74), arma=(82, 12), presa=13.0)
_LANCIO = dict(piega=20, avanti=3, braccio_l=(102, 16, 0), braccio_r=(106, 8, 0), arma=(6, 0), presa=12.0, gamba_l=(30, 6, 28),
               gamba_r=(-24, 6, 8), testa_off=(0, 1, 0))
ARCHIVISTA = mosse(
    _B,
    idle=[dict(giro=i / 6, respiro=r, braccio_l=(40 + r * 3, 10, 74 + r * 4), testa_off=(0, 0, -r * 0.5))
          for i, r in enumerate((0, 0.8, 1.6, 2.0, 1.4, 0.6))],
    walk=unisci(passi(0.55, 0, 0.5), [dict(piega=9, giro=i / 8, arma=(78 + d, 10), braccio_l=(30 + d * 2, 14, 60), vento=2)
                                      for i, d in enumerate((0, 2, 4, 2, 0, -2, -4, -2))]),
    anticipo=con([
        dict(piega=8, giro=0.2, chiama=0.2, braccio_l=(70, 24, 40), arma=(74, 10)),
        dict(piega=10, giro=0.6, chiama=0.5, braccio_l=(110, 34, 24), braccio_r=(80, 30, 50), arma=(64, 20)),
        dict(piega=10, giro=1.1, chiama=0.8, braccio_l=(140, 34, 14), braccio_r=(120, 30, 40), arma=(50, 40), presa=16),
        dict(piega=12, giro=1.1, chiama=1.0, braccio_l=(148, 34, 10), braccio_r=(128, 30, 38), arma=(46, 44), presa=16,
             gamba_l=(16, 6, 18), gamba_r=(-10, 6, 10))], lampo=True),
    attack=[
        dict(piega=14, giro=1.1, chiama=1.0, braccio_l=(144, 28, 8), braccio_r=(134, 20, 26), arma=(54, 20), presa=16, avanti=1,
             gamba_l=(20, 6, 20), gamba_r=(-14, 6, 8)),
        dict(_LANCIO, piega=16, giro=1.1, chiama=1.0, volano=0.25, braccio_l=(124, 20, 4), braccio_r=(120, 14, 10), arma=(24, 4),
             avanti=2),
        dict(_LANCIO, giro=1.1, chiama=1.0, volano=0.65), dict(_LANCIO, piega=22, giro=1.1, chiama=1.0, volano=1.0),
        dict(_LANCIO, piega=14, giro=1.4, chiama=0.7, volano=0.3, braccio_l=(80, 20, 30), braccio_r=(70, 16, 30), arma=(40, 8),
             avanti=1),
        dict(piega=6, giro=1.8, chiama=0.2, arma=(76, 12))],
    stagger=con([
        dict(piega=18, avanti=-3, giro=0.3, braccio_l=(60, -20, 92), sangue=1.6, arma=(66, 50), cadono=0.3, gamba_l=(12, 5, 20),
             gamba_r=(-10, 5, 14)),
        dict(piega=28, avanti=-6, giro=0.4, braccio_l=(66, -24, 98), sangue=2.8, arma=(58, 64), cadono=0.7, gamba_l=(26, 6, 48),
             gamba_r=(-2, 6, 34)),
        dict(piega=24, avanti=-4, giro=0.6, braccio_l=(66, -24, 98), sangue=1.2, arma=(70, 40), cadono=0.4, gamba_l=(24, 6, 44),
             gamba_r=(0, 6, 34)),
        dict(piega=14, avanti=-2, giro=0.8, cadono=0.1)], faccia="dolore"),
    death=morte_avanti(dict(braccio_l=(60, -22, 94), arma=(76, 20)), s=2.2, cade_arma=5,
                       tenuta=dict(due_mani=True, presa_sx=5, presa=12.0, braccio_r=(62, 8, 40), arma=(86, 0))))
for _i, (_t, _p) in enumerate(ARCHIVISTA["death"]["chiavi"]):       # i libri smettono di girare e cadono a terra
    _p["giro"], _p["cadono"] = 0.2 + min(_i, 5) * 0.08, min(1.0, _i / 5)


# --- Pezzi animati comuni -------------------------------------------------------------------------------------------------------------
def crepe(tela, v, g, posa, dove=(0.0, 17.0), s=1.0):
    """Il terreno spaccato dove cade la botta (`crepe` 0..1: quanto si apre)."""
    k = posa.get("crepe", 0) or 0
    c = np.array([dove[0], dove[1] + posa.get("avanti", 0.0), 0.0])

    def f():
        if k:
            for i, (a, lungo) in enumerate(((10, 9), (62, 7), (118, 7), (170, 9), (228, 6), (312, 6))):
                r = np.radians(a)
                p1 = c + np.array([np.cos(r), np.sin(r) * 1.1, 0]) * lungo * 0.5 * k * s
                r2 = r + (0.45 if i % 2 else -0.45)
                p2 = p1 + np.array([np.cos(r2), np.sin(r2) * 1.1, 0]) * lungo * 0.5 * k * s
                for a_, b_, sp in ((c, p1, 0.9), (p1, p2, 0.6)):
                    segmento(tela, v.xy(a_), v.xy(b_), sp * s ** 0.5, sp * 0.7 * s ** 0.5, None, "crepe", separa=False,
                             colore_fisso=colore("brown_d"))
    return (-60, -8, f)


def sassi(tela, v, g, posa, dove=(0.0, 17.0), s=1.0):
    """I sassi che saltano dalla botta (`sassi` 0..1: salgono e ricadono)."""
    k = posa.get("sassi", 0) or 0
    c = np.array([dove[0], dove[1] + posa.get("avanti", 0.0), 0.0])

    def f():
        for i, (dx, dy, su) in enumerate(((-6, 1, 9), (6, 2, 11), (-2.5, 4, 14), (3, -3, 7), (-8, -2, 5), (8, -1, 6)) if k else ()):
            h = su * 4 * k * (1 - k) + 1.0
            x, y = v.xy(c + np.array([dx * (0.5 + k * 0.6), dy * (0.5 + k * 0.6), h]) * s)
            r = (1.3 if i % 2 else 0.9) * s ** 0.6
            segmento(tela, (x, y), (x, y), r, r, None, f"sasso{i}", separa=False,
                     colore_fisso=colore("tan" if i % 3 else "brown"))
    return (v.prof(c) + 1.0, 4, f)
