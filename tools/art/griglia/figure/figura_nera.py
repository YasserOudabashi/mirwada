"""L'Ombra di Nessuno (boss segreto, di notte e senza luna), a griglia, cella 160: la Notte Che Fu si addormento', e la sua
ombra resto' in piedi accanto al letto. Una sagoma di buio alta il doppio di un uomo, coi bordi che fumano: coppola, sciarpa e
spada sono quelle di Enel, perche' ha gia' la sua forma. Niente faccia, solo due fessure bianche. A terra, dove dovrebbe avere
l'ombra, ha una figura chiara che dorme. Quando attacca lascia uscire tutte le ombre che ha provato addosso, e di lei resta
solo il contorno vuoto; poi le richiama in un colpo solo. A volte e' alta quanto te e fa le tue mosse, una per una. E alla
fine stringe la notte: resta chiaro solo attorno a lei. Pose sue.
"""
import sys
from types import SimpleNamespace

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento
from ..pose import frame

NEL_GIOCO = True             # boss_figura_nera_<anim>.png (US-1515)
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=28.0, busto=25.0, spalle=11.0, fianchi=4.5, braccio=14.0, avambraccio=14.0,
              coscia=14.0, stinco=14.0, piede=5.0, collo=2.5)
BUIO = Rampa("ink", "ink", "navy")
R = {"pelle": BUIO, "buio": BUIO, "orlo": Rampa("ink", "navy", "purple_d"), "viola": Rampa("ink", "navy", "purple_d"),
     "lama": Rampa("ink", "navy", "slate_d", riflesso="white"), "cuoio": BUIO, "sangue": Rampa("navy", "purple_d", "purple"),
     "chiaro": Rampa("grey", "grey_l", "white"), "luce": Rampa("purple_d", "purple", "white")}
M = {"K": colore("white")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=20.0, sciarpa=False, fiale=False, busto="buio", braccio="buio", avambraccio="buio",
         gamba="buio", piede="buio", camicia=None, larghezza=(9.5, 10.5), spessore=2.0, testa_su=10.0,
         arma=dict(manico=9.0, guardia=8.0, lama=44.0, spessa=(3.2, 2.6), punta=7.0, rampa="lama", elsa="viola", metallo="viola"))
# Enel fatto di buio: stesse griglie, stesse pose, solo la palette (la mossa "la tua forma")
_NERO = {k: BUIO for k in P.R}
_NERO.update(sciarpa=R["viola"], lama=R["lama"], cappotto=R["orlo"], luce=R["luce"])
_MN = {k: colore("ink") for k in P.M}
_MN.update({k: colore("navy") for k in "ChHs"}, **{k: colore("white") for k in "ewgE"})
OMBRA = SimpleNamespace(R=_NERO, M=_MN, TESTA=P.TESTA, DOLORE=getattr(P, "DOLORE", P.TESTA), S=P.S, CORPO=P.CORPO, EXTRA=getattr(P, "EXTRA", ()))


def dormiente(tela, x, y, k=1.0, sveglia=0.0):
    """La figura chiara stesa a terra al posto dell'ombra: una donna coi capelli lunghi, addormentata con le braccia aperte,
    schiacciata come un'ombra (`sveglia`: apre gli occhi)."""
    def p(u, n):                                       # lungo il corpo, di lato
        return (x + (u * 0.97 - n * 0.30) * k, y + (u * 0.20 + n * 0.46) * k)

    def d(a, b, r0, r1, col="grey_l"):
        segmento(tela, p(*a), p(*b), r0 * k, r1 * k, None, "dorme", colore_fisso=colore(col), uniti=("dorme",))
    for s_ in (-1, 1):
        d((2, s_ * 7), (22, s_ * 5), 1.7, 2.4)         # le gambe staccate
        d((40, s_ * 8), (30, s_ * 21), 1.6, 1.3)       # le braccia aperte
        d((30, s_ * 21), (22, s_ * 24), 1.3, 1.0)
    d((20, 0), (30, 0), 4.6, 3.0)                      # la gonna che si stringe in vita
    d((30, 0), (42, 0), 3.0, 4.0)
    for n in (-9, -3, 4, 10):                          # i capelli sparsi
        d((54, n * 0.4), (66, n * 1.3), 2.2, 0.6, "grey")
    d((46, 0), (52, 0), 2.0, 4.2, "white")
    d((52, 0), (54, 0), 4.6, 4.4, "white")
    if sveglia:
        for n in (-3, 3):
            d((53, n), (54, n), 0.7, 0.7, "ink")


def _terra(tela, v, g, posa):
    def f():
        if posa.get("enel") or posa.get("sciolta", 0) >= 1:
            return
        dormiente(tela, v.cx + 3, v.piedi - 2, 1.0, posa.get("sveglia") or 0)
    return (-95, -9, f)


def _testa(tela, v, g, posa):
    """La sagoma della testa con la coppola di Enel, due fessure bianche al posto degli occhi."""
    c = g["testa"] + g["su"] * 9.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)

    def f():
        x, y = v.xy(c)
        segmento(tela, (x, y - 1), (x + lato, y + 5), 9.0, 7.6, R["buio"], "testa")
        segmento(tela, (x - 6, y - 7), (x + 6, y - 8), 5.6, 5.2, R["orlo"], "coppola")
        segmento(tela, (x - 9 + lato * 4, y - 4), (x + 9 + lato * 4, y - 4), 2.0, 2.0, R["orlo"], "coppola", uniti=("coppola",))
        if v.dir != "up":
            for ox in ((-4, 4) if lato == 0 else (lato * 4,)):
                w = 1.7 if posa.get("lampo") else 1.0
                segmento(tela, (x + ox - 1.8, y + 1 + (0.8 if ox > 0 else -0.8) * (lato == 0)), (x + ox + 1.8, y + 1 - (0.8 if ox > 0 else -0.8) * (lato == 0)), w, w * 0.6, None, "occhi", separa=False, colore_fisso=colore("white"))
        p = v.xy(g["collo"])                           # la sciarpa di Enel, ma di fumo
        o = posa.get("vento") or 0
        segmento(tela, (p[0] - 7, p[1] + 1), (p[0] + 7, p[1] + 2), 3.4, 3.4, R["viola"], "sciarpa")
        k = -lato if lato else 1
        segmento(tela, (p[0] + k * 5, p[1] + 2), (p[0] + k * (17 + 3 * o), p[1] + 9 - 4 * o), 3.0, 0.8, R["viola"], "sciarpa", uniti=("sciarpa",))
    return (v.prof(g["testa"]) + 1.4, 3.1, f)


def _fumo(tela, v, g, posa):
    """I bordi che si sfilacciano verso l'alto; con `fumo` alto anche le gambe sono solo fumo."""
    fase = posa.get("fase") or 0

    def f():
        punti = [("spalla_l", 9), ("spalla_r", 9), ("gomito_l", 8), ("gomito_r", 8), ("ginocchio_l", 10), ("ginocchio_r", 10), ("collo", 8)]
        for i, (n, h) in enumerate(punti):
            t = (fase + i * 0.37) % 1.0
            x, y = v.xy(g[n])
            q = (x + (-1) ** i * (3 + 2 * np.sin(i * 2.3)) + np.sin(t * 6 + i) * 2, y - 2 - t * h * 1.5)
            segmento(tela, q, (q[0] + (-1) ** i * 1.5, q[1] - 5 * (1 - t) - 1), 3.0 * (1 - t) + 0.5, 0.4, R["orlo"] if i % 2 else R["buio"], f"fumo{i}")
        if posa.get("scivola_via"):                    # le gambe finiscono in fumo
            for i in range(5):
                x0 = v.cx + (i - 2) * 5
                segmento(tela, (x0, v.piedi - 13), (x0 + np.sin(fase * 6.28 + i) * 4, v.piedi - 1), 4.6, 1.2, R["buio"], f"coda{i}")
    return (v.prof(g["bacino"]) + 1.0, 1.8, f)


def _copie(tela, v, g, posa):
    """Le ombre che si staccano da lei (`copie` 0..1: quanto sono lontane): altri cappelli, altre spalle."""
    k = posa.get("copie") or 0

    def f():
        if not k:
            return
        for i, (dx, h, cap) in enumerate(((-1, 52, "alto"), (1, 58, "velo"), (-1.7, 44, "corna"), (1.7, 40, "nudo"))):
            x, y = v.cx + dx * 30 * k, v.piedi - 2 - (i % 2) * 3
            col = R["viola"] if i % 2 else R["orlo"]
            nome = f"copia{i}"
            segmento(tela, (x, y - 2), (x, y - h * 0.55), 6.5, 8.0, col, nome)
            segmento(tela, (x, y - h * 0.74), (x, y - h * 0.8), 5.4, 5.4, col, nome, uniti=(nome,))
            segmento(tela, (x - 6, y - h * 0.5), (x - 12 * np.sign(dx), y - h * 0.3), 2.6, 1.2, col, nome, uniti=(nome,))
            if cap == "alto":
                segmento(tela, (x, y - h * 0.92), (x, y - h * 1.14), 4.6, 4.6, col, nome, uniti=(nome,), tappi=False)
                segmento(tela, (x - 7, y - h * 0.92), (x + 7, y - h * 0.92), 1.4, 1.4, col, nome, uniti=(nome,))
            elif cap == "velo":
                segmento(tela, (x + 2, y - h * 0.86), (x + 7, y - h * 0.5), 5.0, 3.0, col, nome, uniti=(nome,))
            elif cap == "corna":
                for s in (-1, 1):
                    segmento(tela, (x + s * 3, y - h * 0.9), (x + s * 9, y - h * 1.14), 1.8, 0.5, col, nome, uniti=(nome,))
            for s in (-1, 1):
                segmento(tela, (x + s * 2 - 0.6, y - h * 0.78), (x + s * 2 + 0.6, y - h * 0.78), 0.6, 0.6, None, nome, separa=False, colore_fisso=colore("white"))
    return (-20, -3, f)


def _lama_grande(tela, v, g, posa):
    """La spada con dentro tutte le ombre: una foglia di buio larga e affilata, il filo bianco, i bordi che fiammeggiano."""
    k = posa.get("grande") or 0
    d, a = g["arma_d"], g["arma_pomo"] + g["arma_d"] * 9

    def f():
        if not k:
            return
        A = np.array(v.xy(a))
        w = np.array(v.xy(a + d * 10)) - A
        l = np.linalg.norm(w)
        if l < 1.0:
            return
        u = w / l
        n = np.array([-u[1], u[0]])
        L = (36 + 8 * k) * min(1.0, l / 8.5)
        P2 = lambda t, m=0.0: tuple(A + u * L * t + n * m)
        for i in range(6):                             # le fiamme sul dorso
            t = 0.12 + i * 0.13
            segmento(tela, P2(t, 3 + 2 * k), P2(t + 0.10, (8 + 5 * k) * (1 - t * 0.6)), 2.6, 0.4, R["viola"], f"fiamma{i}")
        segmento(tela, P2(0), P2(0.45), 3.0, 4.0 + 3.0 * k, R["orlo"], "lamona", tappi=False)
        segmento(tela, P2(0.45), P2(1.0), 4.0 + 3.0 * k, 0.4, R["orlo"], "lamona", uniti=("lamona",))
        segmento(tela, P2(0.02, -2.6), P2(0.45, -3.4 - 2.6 * k), 0.6, 0.7, None, "lamona", separa=False, colore_fisso=colore("white"))
        segmento(tela, P2(0.45, -3.4 - 2.6 * k), P2(0.97, 0), 0.7, 0.5, None, "lamona", separa=False, colore_fisso=colore("white"))
        segmento(tela, P2(0, -8), P2(0, 8), 1.8, 1.8, R["viola"], "guardia")
    return (v.prof(a + d * 20) + 0.6, 2.7, f)


EXTRA = (_terra, _copie, _testa, _fumo, _lama_grande)
_B = dict(piega=8, gamba_l=(4, 6, 6), gamba_r=(-4, 6, 6), braccio_l=(16, 20, 16), braccio_r=(18, 22, 20), arma=(-58, 10), presa=3.0)
_DIETRO = dict(due_mani=True, presa_sx=-5.0, gira=40, braccio_r=(70, 54, 60), arma=(20, 130))
_TAGLIO = dict(due_mani=True, presa_sx=-5.0, gira=-36, piega=26, braccio_r=(80, -14, 10), arma=(-6, -70), avanti=5, gamba_l=(38, 7, 42), gamba_r=(-28, 7, 10))


def _enel(anim, n, quali):
    a = P.ANIM[anim]
    base = {k: v for k, v in a.items() if k not in ("chiavi", "vista")}
    tutti = frame(a["chiavi"], n, False, base)
    return [dict(enel=tutti[i]) for i in quali]


ANIM = {
    "idle": _mosse.serie(_B, [dict(fase=i / 6, vento=v, inclina=n, testa_off=(n * 0.4, 0, 0)) for i, (v, n) in enumerate(((0, 0), (0.5, 0), (1, 0), (0.6, 9), (0.3, 9), (0, 0)))], True),
    "walk": _mosse.serie(_B, [dict(fase=i / 8, vento=0.7 + 0.3 * (i % 2), piega=16, bob=1.5 * np.sin(i * np.pi / 4), volo=3, scivola_via=1, gamba_l=(10, 4, 20), gamba_r=(2, 4, 26), braccio_l=(-14, 18, 20), braccio_r=(-6, 20, 20), arma=(-40, 170)) for i in range(8)], True),
    "anticipo": _mosse.serie(_B, [dict(gira=20, braccio_r=(50, 40, 50), arma=(0, 90), fase=0.1, lampo=True), dict(_DIETRO, fase=0.3, lampo=True, gamba_l=(16, 7, 20)), dict(_DIETRO, gira=52, fase=0.5, lampo=True, gamba_l=(22, 7, 28), gamba_r=(-14, 7, 14)),
        dict(_DIETRO, gira=56, fase=0.7, lampo=True, vento=1, gamba_l=(24, 7, 32), gamba_r=(-16, 7, 16))], False),
    "attack": _mosse.serie(_B, [dict(_TAGLIO, gira=16, braccio_r=(88, 20, 10), arma=(0, 20), avanti=2, fase=0.1, vento=1), dict(_TAGLIO, gira=-10, braccio_r=(86, 4, 6), arma=(-4, -20), avanti=4, fase=0.2, vento=1), dict(_TAGLIO, fase=0.4, vento=1), dict(_TAGLIO, piega=28, fase=0.6),
        dict(_TAGLIO, gira=-20, piega=18, avanti=2, fase=0.8, gamba_l=(22, 7, 26), gamba_r=(-14, 7, 8)), dict(fase=0.9)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-3, braccio_l=(60, 50, 30), braccio_r=(60, 50, 30), copie=0.25, fase=0.2, sangue=1.2), dict(piega=20, avanti=-6, copie=0.5, gamba_l=(34, 7, 62), gamba_r=(4, 7, 46), fase=0.5, sveglia=1, sangue=1.8),
        dict(piega=24, avanti=-5, copie=0.35, gamba_l=(34, 7, 62), gamba_r=(6, 7, 48), fase=0.7, sveglia=1), dict(piega=14, avanti=-2, copie=0.1, fase=0.9)], False),
    # si apre, le ombre se ne vanno una per una, e la donna che dorme a terra apre gli occhi e svanisce con lei
    "death": _mosse.serie(_B, [dict(piega=-8, braccio_l=(60, 60, 20), braccio_r=(60, 60, 20), copie=0.3, fase=0.1, sangue=1.6), dict(piega=14, copie=0.6, gamba_l=(40, 7, 76), gamba_r=(10, 7, 66), fase=0.3, sveglia=1), dict(piega=20, copie=0.9, gamba_l=(72, 8, 104), gamba_r=(14, 8, 104), fase=0.5, sveglia=1),
        dict(piega=26, copie=0.0, gamba_l=(72, 8, 104), gamba_r=(14, 8, 104), fase=0.7, sveglia=1, vuota=1), dict(sciolta=1.0), dict(sciolta=1.3), dict(sciolta=1.55), dict(sciolta=1.8), dict(sciolta=2.0), dict(sciolta=2.0)], False),
    # lascia uscire tutte le ombre che ha provato: di lei resta il contorno
    "tante": _mosse.serie(_B, [
        dict(piega=20, braccio_l=(60, -10, 70), braccio_r=(60, -10, 70), arma=(-60, 0), fase=0.1, lampo=True), dict(piega=30, braccio_l=(70, -20, 90), braccio_r=(70, -20, 90), arma=(-60, 0), fase=0.2, lampo=True, copie=0.1), dict(piega=34, braccio_l=(70, -22, 94), braccio_r=(70, -22, 94), arma=(-60, 0), fase=0.3, lampo=True, copie=0.2),
        dict(piega=36, braccio_l=(70, -22, 96), braccio_r=(70, -22, 96), arma=(-60, 0), fase=0.4, lampo=True, copie=0.25), dict(piega=-8, braccio_l=(86, 80, 6), braccio_r=(86, 66, 6), arma=(40, 70), fase=0.5, copie=0.8, vento=1), dict(piega=-6, braccio_l=(80, 76, 6), braccio_r=(80, 62, 6), arma=(40, 70), vuota=1, fase=0.6),
        dict(piega=0, braccio_l=(50, 50, 16), braccio_r=(50, 50, 16), arma=(-20, 60), vuota=1, fase=0.7), dict(piega=6, vuota=1, fase=0.8), dict(piega=8, vuota=1, fase=0.9), dict(copie=0.5, fase=0.95), dict(copie=0.15, fase=0.0)], False),
    # le richiama tutte: la lama diventa enorme e taglia mezzo mondo
    "una_sola": _mosse.serie(_B, [
        dict(gira=20, braccio_r=(60, 40, 50), arma=(20, 90), fase=0.1, copie=0.8, lampo=True), dict(_DIETRO, fase=0.2, copie=0.6, lampo=True, grande=0.2), dict(_DIETRO, gira=56, fase=0.3, copie=0.4, lampo=True, grande=0.5, gamba_l=(20, 7, 26)), dict(_DIETRO, gira=62, fase=0.4, copie=0.2, lampo=True, grande=0.8, gamba_l=(24, 7, 32), gamba_r=(-16, 7, 16)),
        dict(_DIETRO, gira=64, fase=0.5, lampo=True, grande=1.0, vento=1, gamba_l=(24, 7, 34), gamba_r=(-16, 7, 18)), dict(_TAGLIO, gira=6, avanti=0, piega=20, braccio_r=(80, 10, 30), arma=(-2, 0), presa=8.0, fase=0.6, grande=1.0, vento=1), dict(_TAGLIO, gira=-50, braccio_r=(80, -24, 10), arma=(-6, -90), fase=0.7, grande=1.0, vento=1),
        dict(_TAGLIO, gira=-52, braccio_r=(78, -26, 12), arma=(-8, -96), fase=0.8, grande=0.7), dict(_TAGLIO, gira=-40, piega=20, fase=0.9, grande=0.3), dict(fase=0.0)], False),
    # diventa alta quanto te e fa le tue mosse: due fendenti, poi lo scatto
    "la_tua_forma": _mosse.serie(_B, [dict(fase=0.1, lampo=True, scivola_via=1, volo=2, piega=20), dict(sciolta=1.5)], False),
    # si inginocchia, pianta la spada e tira a se' la notte come una coperta
    "notte_si_stringe": _mosse.serie(_B, [
        dict(piega=0, braccio_r=(120, 14, 30), arma=(70, 0), presa=14.0, fase=0.1, lampo=True), dict(piega=-4, braccio_r=(134, 10, 24), arma=(76, 0), presa=18.0, fase=0.2, lampo=True, vento=1), dict(piega=-5, braccio_r=(138, 10, 22), arma=(76, 0), presa=18.0, fase=0.3, lampo=True, vento=0.6),
        dict(piega=30, due_mani=True, presa_sx=-5.0, braccio_r=(66, 2, 34), arma=(-88, 0), presa=18.0, gamba_l=(72, 8, 96), gamba_r=(8, 8, 98), fase=0.4, crepe=0.6), *[dict(piega=30 + 3 * (i % 2), inclina=3 * (-1) ** i, due_mani=True, presa_sx=-5.0, braccio_r=(66, 2, 34), arma=(-88, 0), presa=18.0, gamba_l=(72, 8, 96), gamba_r=(8, 8, 98), fase=0.5 + i * 0.13, crepe=1.0, vento=i % 2, sveglia=1) for i in range(6)],
        dict(piega=20, gamba_l=(34, 7, 48), gamba_r=(0, 7, 36), arma=(-40, 60), fase=0.3), dict(fase=0.4)], False),
}
_T = [dict(fase=0.1, lampo=True, scivola_via=1, volo=2, piega=20), dict(sciolta=1.5), *_enel("attack_light", 8, (0, 1, 2, 3, 4, 5)), *_enel("attack_light", 8, (1, 3, 5)), *_enel("dash", 6, (1, 3)), dict(sciolta=1.5), dict(fase=0.5, copie=0.2)]
ANIM["la_tua_forma"] = {"chiavi": [(i / (len(_T) - 1), {**({} if "enel" in p else _B), **p, "tieni": True}) for i, p in enumerate(_T)]}


def _pozza(tela, v, k):
    """Sciolta (1..2): una pozza di buio a terra con le fessure bianche, che si stringe; la dormiente non c'e' piu'."""
    q = 1 - (k - 1)
    x, y = v.cx, v.piedi - 1
    if q > 0.02:
        for i in range(6):
            a = i * 1.05
            segmento(tela, (x + np.cos(a) * 15 * q, y + np.sin(a) * 5 * q), (x + np.cos(a) * 19 * q, y + np.sin(a) * 6 * q), 5 * q + 1, 3 * q + 1, R["buio"], f"pozza{i}", uniti=tuple(f"pozza{j}" for j in range(6)))
        segmento(tela, (x - 12 * q, y), (x + 12 * q, y), 6.5 * q + 1, 6.5 * q + 1, R["buio"], "pozza0", uniti=tuple(f"pozza{j}" for j in range(6)))
        for s in (-1, 1):
            segmento(tela, (x + s * 5 * q - 1.5, y - 1), (x + s * 5 * q + 1.5, y - 1), 0.8, 0.8, None, "occhi", separa=False, colore_fisso=colore("white"))
    for i in range(3):
        segmento(tela, (x - 9 + i * 9, y - 6 - 10 * (1 - q) - i % 2 * 4), (x - 9 + i * 9, y - 11 - 13 * (1 - q)), 2.4 * q + 0.6, 0.4, R["orlo"], f"fumo{i}")
    if q <= 0.02:                                      # resta la coppola di Enel, per terra
        segmento(tela, (x - 6, y - 2), (x + 6, y - 2), 3.4, 3.0, R["orlo"], "coppola")


def disegna(tela, v, g, posa):
    if (posa.get("sciolta") or 0) >= 1:
        _pozza(tela, v, posa["sciolta"])
        return
    if posa.get("enel"):
        p = posa["enel"]
        if "per_vista" in p:
            p = {**p, **p["per_vista"].get(v.dir, {})}
        P.disegna(tela, v, P.CORPO.giunture(p), p, st=OMBRA)
        return
    st = sys.modules[__name__]
    if posa.get("grande"):                             # la lama cresce con le ombre che le tornano dentro
        a = dict(S["arma"], guardia=0, lama=0, punta=0)
        st = SimpleNamespace(**{k: getattr(st, k) for k in ("R", "M", "TESTA", "DOLORE", "CORPO", "EXTRA")}, S=dict(S, arma=a))
    P.disegna(tela, v, g, posa, st=st)
    if posa.get("vuota"):                              # solo il contorno: dentro non c'e' niente
        dentro = tela.a.copy()
        for _ in range(2):
            d = dentro.copy()
            d[1:] &= dentro[:-1]
            d[:-1] &= dentro[1:]
            d[:, 1:] &= dentro[:, :-1]
            d[:, :-1] &= dentro[:, 1:]
            dentro = d
        chiaro = (tela.col[..., 0] > 150) & (tela.col[..., 2] > 180)
        tela.a[dentro & ~chiaro] = False
