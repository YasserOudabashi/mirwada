"""Il Re dei Ratti (boss delle fogne di Mirwada), a griglia, cella 160: era Baldo Refe, il sarto della statua, e adesso e' un
uomo enorme cucito al suo branco. Corona di ferro arrugginito a punte, capelli grigi sporchi, faccia malata piena di
cuciture, occhi rossi, denti gialli; manto di pelli di ratto a brandelli, braccia nude cucite col filo rosso, un paio di
forbici da sarto grandi come un uomo, un metro da sarto al collo, due ratti vivi sulle spalle e uno al fianco. Cuce il
terreno con l'ago, fischia e arriva il branco, ti pesca col filo e l'uncino, e alla fine si scuce lui: si disfa in un
mucchio di ratti e si ricuce dove sei tu. Pose sue.
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

NEL_GIOCO = True             # boss_re_dei_ratti_<anim>.png (US-1509)
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=23.0, busto=27.0, spalle=15.0, fianchi=6.5, braccio=12.0, avambraccio=11.0,
              coscia=11.5, stinco=11.5, piede=4.8, collo=1.0)
R = {"pelle": Rampa("brown", "skin_m", "skin_l"), "pelli": Rampa("ink", "slate_d", "slate"),
     "stracci": Rampa("ink", "brown_dd", "brown_d"), "cuoio": Rampa("brown_dd", "brown_d", "brown"),
     "ruggine": Rampa("brown_dd", "rust", "orange_d"), "ratto": Rampa("brown_dd", "brown_d", "brown"), "capelli": Rampa("slate", "grey", "grey_l"), "lame": Rampa("slate", "grey", "grey_l", riflesso="white"), "ottone": Rampa("orange_d", "amber", "yellow"),
     "metro": Rampa("amber", "yellow", "cream"), "filo": Rampa("red_d", "red", "red"),
     "coda": Rampa("red_d", "pink", "pink"), "sangue": Rampa("red_d", "red_d", "red"),
     "luce": Rampa("red_d", "red", "pink")}
M = {"Y": colore("amber"), "O": colore("rust"), "h": colore("grey"), "H": colore("slate"), "S": colore("skin_l"),
     "d": colore("skin_m"), "x": colore("red_d"), "K": colore("ink"), "E": colore("red"), "w": colore("cream"),
     "m": colore("red_d"), "g": colore("grey")}
_CORONA = ["...Y....Y...Y....Y..", "..YOY..YOY.YOY..YOY.", "..YOOYYOOOYOOOYYOOY.", ".OOOOOOOOOOOOOOOOOO."]
# la testa grande (3 teste anche per lui) e' disegnata a pezzi tondi in _testa: la griglia di Enel resta vuota
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA


def _testa(tela, v, g, posa):
    """Testa grossa e tonda: capelli grigi sporchi, faccia malata con le cuciture, occhi rossi (che si accendono nel
    tell), bocca larga coi denti gialli, corona di ferro arrugginito a punte."""
    c = g["testa"] + g["su"] * 11.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)
    faccia_a_terra = posa.get("cade", 0) < -45

    def f():
        x, y = v.xy(c)
        dolore = posa.get("faccia") == "dolore"
        if v.dir == "up" or faccia_a_terra:
            segmento(tela, (x, y), (x, y), 12.0, 12.0, R["capelli"], "testa")
        else:
            segmento(tela, (x - lato * 3, y - 2), (x - lato * 3, y - 2), 12.0, 12.0, R["capelli"], "testa")
            segmento(tela, (x + lato * 2, y + 1.5), (x + lato * 2, y + 1.5), 10.5, 10.5, R["pelle"], "testa",
                     uniti=("testa",), separa=False)
            occhio = ["KKKK", "KEEE", "KEE."] if not dolore else ["KK..", ".KKK", "..KK"]
            mo = M if not posa.get("lampo") else {**M, "E": colore("white")}
            occhi = (-6, 2) if lato == 0 else ((-8,) if lato < 0 else (5,))
            for ox in occhi:
                griglia(tela, occhio if ox < 0 or lato > 0 else [r[::-1] for r in occhio], mo, int(round(x + ox)),
                        int(round(y)), "occhi", separa=False)
            bx = x - 4 + lato * 3
            griglia(tela, ["wmwmwmw", "mmmmmmm", ".wmwmw."] if not dolore else [".mmmmm.", "mKKKKKm", ".mmmmm."], M,
                    int(round(bx)), int(round(y + 5)), "bocca", separa=False)
            for k in range(4):                     # la cucitura storta sulla guancia
                griglia(tela, ["x", "."], M, int(round(x + 3 - lato * 2 + k)), int(round(y - 3 + k * 2)), "cucitura",
                        separa=False)
                griglia(tela, ["x"], M, int(round(x + 2 - lato * 2 + k)), int(round(y - 2 + k * 2)), "cucitura",
                        separa=False)
        if faccia_a_terra:                         # la corona gli rotola via davanti
            x, y = v.xy(np.array([-15.0, c[1] + 10.0, -12.0]))
        griglia(tela, _CORONA, M, int(round(x - 10)), int(round(y - 16)), "corona")
    return (v.prof(g["testa"]) + 1.2, 3, f)


S = dict(P.S, falde=16.0, sciarpa=False, fiale=False, busto="pelli", braccio="pelle", avambraccio="pelle",
         gamba="stracci", piede="stracci", camicia=None, larghezza=(12.5, 16.0), spessore=2.4, testa_su=9.0,
         arma=dict(manico=8.0, guardia=0, lama=0, spessa=(1.4, 1.4), punta=0, rampa="lame", elsa="cuoio", metallo="ruggine"))


def _ratto(tela, v, c, verso, nome):
    """Un ratto piccolo appollaiato: corpo, testa col punto rosso, coda rosa che pende."""
    x, y = v.xy(c)
    segmento(tela, (x, y), (x + 5.0 * verso, y - 1.5), 4.4, 3.2, R["ratto"], nome)
    segmento(tela, (x + 7.0 * verso, y - 2.0), (x + 7.0 * verso, y - 2.0), 2.6, 2.6, R["ratto"], nome, uniti=(nome,))
    segmento(tela, (x + 5.0 * verso, y - 4.5), (x + 5.0 * verso, y - 4.5), 1.0, 1.0, R["coda"], nome, uniti=(nome,))
    segmento(tela, (x - 3.0 * verso, y + 0.5), (x - 6.5 * verso, y + 8.0), 0.8, 0.5, R["coda"], nome, uniti=(nome,))
    segmento(tela, (x + 6.6 * verso, y - 2.6), (x + 6.6 * verso, y - 2.6), 0.6, 0.6, R["luce"], nome, separa=False)


def _ratti(tela, v, g, posa):
    """I suoi ratti: saltellano sulle spalle e nel manto (`ratti`), e quando muore scappano via (`ratti_via`)."""
    n, via = int(posa.get("ratti") or 0), posa.get("ratti_via") or 0
    salto = lambda k: (0.0, 1.6, 2.6, 1.2)[(n + k) % 4]

    def f():
        if via:                                      # giu' dal corpo, a zampettate, ognuno dalla sua parte
            for i, (x, y) in enumerate(((1, 0.35), (-1, 0.1), (-0.8, 0.75))):
                p = np.array([x * (14 + via * 8.5), y * (10 + via * 5), 4.5 + 2.2 * ((via + i) % 2)])
                verso = 1 if v.xy(p)[0] >= v.cx else -1
                if abs(v.xy(p)[0] - v.cx) < 66:
                    _ratto(tela, v, p, verso, f"ratto_{i}")
            return
        fuori = {"down": -1, "up": 1, "left": 0, "right": 0}[v.dir]       # da che parte dello schermo sta la sua destra
        for i, (s, nome) in enumerate(((1, "ratto_d"), (-1, "ratto_s"))):
            p = g[f"spalla_{'r' if s > 0 else 'l'}"] + g["su"] * 7.0 + g["destra"] * s * 2.5 + np.array([0, 0, salto(i * 2)])
            if not fuori:                            # di profilo: solo quello sulla spalla vicina, dietro la testa
                if v.lato_visibile() != ("r" if s > 0 else "l"):
                    continue
                p = p - np.cross(g["su"], g["destra"]) * 12.0 - g["su"] * 2.0
            _ratto(tela, v, p, s * fuori or (-1 if v.dir == "left" else 1), nome)
        p = g["bacino"] - g["destra"] * 15.0 + g["su"] * 3.0 + np.array([0, 0, salto(1) * 0.6])     # al fianco sinistro
        _ratto(tela, v, p, -fuori or (-1 if v.dir == "left" else 1), "ratto_m")
    return (v.prof(g["spalle_c"]) + (9.0 if not via else 30.0), 3.5, f)


def _cuciture(tela, v, g, posa):
    """Cuciture rosse sulle braccia nude: tre punti per braccio."""
    def f():
        for lato in "lr":
            for k in range(3):
                p = g[f"gomito_{lato}"] + (g[f"mano_{lato}"] - g[f"gomito_{lato}"]) * (0.2 + k * 0.3)
                x, y = v.xy(p)
                segmento(tela, (x - 1.2, y), (x + 1.2, y), 0.4, 0.4, R["sangue"], "cuciture", separa=False)
    return (99, 1, f)


def _pancia(tela, v, g, posa):
    """La pancia nuda cucita che sporge dal manto, col metro da sarto che gli pende dal collo."""
    avanti = np.cross(g["su"], g["destra"])
    pc = g["bacino"] + g["su"] * 6.5 + avanti * 2.5

    def f():
        if v.dir == "up":
            return
        x, y = v.xy(pc)
        segmento(tela, (x, y), (x, y + 2), 8.0, 8.5, R["pelle"], "pancia")
        for k in range(3):
            segmento(tela, (x - 4 + k * 3, y - 2 + k * 3), (x - 2 + k * 3, y - 1 + k * 3), 0.4, 0.4, R["sangue"],
                     "pancia_c", separa=False)
        for s in ((-1, 1) if v.dir == "down" else (1,)):            # il metro giallo, a tacche
            a, b = v.xy(g["collo"] + g["destra"] * s * 7 + avanti * 3), v.xy(pc + g["destra"] * s * 8 + avanti * 6 - g["su"] * 4)
            segmento(tela, a, b, 1.3, 1.3, R["metro"], "metro")
            for k in range(1, 6):
                q = (a[0] + (b[0] - a[0]) * k / 6, a[1] + (b[1] - a[1]) * k / 6)
                segmento(tela, (q[0] - 1, q[1]), (q[0] + 0.6, q[1]), 0.4, 0.4, None, "metro", separa=False, colore_fisso=colore("brown_dd"))
    return (v.prof(pc) + 0.4, 1.2, f)


def _perp(d):
    p = np.cross(d, np.array([0, 0, 1.0]))
    if np.linalg.norm(p) < 0.35:
        p = np.cross(d, np.array([0, 1.0, 0]))
    return p / np.linalg.norm(p)


def _forbici(tela, v, g, posa):
    """Le forbici da sarto: due lame lunghe che si aprono sul perno (`apri` 0..1) e i due occhielli d'ottone. Con `ago` in
    mano restano infilate nella cintura, dietro."""
    ago = posa.get("ago") or posa.get("lancio")
    d, pomo = g["arma_d"], g["arma_pomo"]
    if ago:
        d = -g["su"] * 0.6 - np.cross(g["su"], g["destra"]) * 0.2 - g["destra"] * 0.7
        d = d / np.linalg.norm(d)
        pomo = g["bacino"] + g["destra"] * 12 + g["su"] * 7 - np.cross(g["su"], g["destra"]) * 7
    p = _perp(d)
    if posa.get("taglio"):                 # il piano in cui si aprono: di taglio si vedono sempre
        p = np.array([0, 0, 1.0]) - d * d[2]
        p /= max(np.linalg.norm(p), 1e-6)
    perno = pomo + d * 11.0
    a = np.radians(3 + 30 * (posa.get("apri") or 0))

    def f():
        if posa.get("mucchio"):
            return
        for s in (-1, 1):                              # ogni lama continua nell'occhiello dall'altra parte
            u = d * np.cos(a) + p * s * np.sin(a)
            segmento(tela, v.xy(perno), v.xy(perno + u * 13), 3.0, 2.6, R["lame"], f"lama{s}", uniti=("lama-1",))
            segmento(tela, v.xy(perno + u * 13), v.xy(perno + u * 27), 2.6, 0.5, R["lame"], f"lama{s}", uniti=("lama-1", f"lama{s}"))
            segmento(tela, v.xy(perno + u * 4), v.xy(perno + u * 22), 0.5, 0.5, R["ruggine"], f"lama{s}", separa=False)
            w = perno - (d * np.cos(a * 0.9) + p * s * np.sin(a * 0.9 + 0.35)) * 9.0
            segmento(tela, v.xy(perno), v.xy(w), 1.6, 1.6, R["ottone"], f"manico{s}")
            segmento(tela, v.xy(w), v.xy(w), 4.0, 4.0, R["ottone"], f"manico{s}", uniti=(f"manico{s}",))
            segmento(tela, v.xy(w), v.xy(w), 2.0, 2.0, None, f"manico{s}", separa=False, colore_fisso=colore("ink"))
        segmento(tela, v.xy(perno), v.xy(perno), 1.8, 1.8, R["ottone"], "perno")
    return (v.prof(perno + d * 8) + (0.1 if not ago else -6.0), 2.6, f)


def _ago(tela, v, g, posa):
    """L'ago da materassi (`ago` 1) o l'uncino (`ago` 2) nella destra, col filo rosso che gli esce dal polso."""
    k = posa.get("ago")
    d, m = g["arma_d"], g["mano_r"]

    def f():
        if posa.get("lancio"):                         # il filo teso fra le due mani e fuori, verso chi ha preso
            for a, b in ((g["mano_l"], m), (m, m + np.array([0, 34.0, -4.0]))):
                segmento(tela, v.xy(a), v.xy(b), 0.8, 0.8, R["filo"], "filo", separa=False)
        if not k:
            return
        if k == 1:
            segmento(tela, v.xy(m - d * 9), v.xy(m + d * 24), 1.9, 0.5, R["lame"], "ago")
            segmento(tela, v.xy(m - d * 9), v.xy(m - d * 9), 2.6, 2.6, R["lame"], "ago", uniti=("ago",))
            segmento(tela, v.xy(m - d * 9), v.xy(m - d * 9), 1.0, 1.0, None, "ago", separa=False, colore_fisso=colore("ink"))
            coda = m - d * 9
        else:
            segmento(tela, v.xy(m), v.xy(m + d * 10), 1.3, 1.3, R["lame"], "ago")
            for s in (-1, 1):
                q = m + d * 10 + _perp(d) * s * 4 - d * 1.0
                segmento(tela, v.xy(m + d * 10), v.xy(q), 1.3, 1.1, R["lame"], "ago", uniti=("ago",))
                segmento(tela, v.xy(q), v.xy(q - d * 4), 1.1, 0.6, R["lame"], "ago", uniti=("ago",))
            coda = m
        a, b = v.xy(coda), v.xy(g["mano_l"])
        c = ((a[0] + b[0]) / 2, max(a[1], b[1]) + 9)               # il filo pende fra le due mani
        segmento(tela, a, c, 0.7, 0.7, R["filo"], "filo", separa=False)
        segmento(tela, c, b, 0.7, 0.7, R["filo"], "filo", separa=False)
    return (v.prof(m + d * 6) + 0.6, 2.8, f)


def _mucchio(tela, v, posa):
    """Scucito: un mucchio di ratti con la corona in cima (`mucchio` 1: tutto a terra, verso 0 si ricuce in piedi)."""
    m, fase = posa["mucchio"], posa.get("ratti") or 0
    for i in range(19):
        a = i * 2.399
        r = (3 + (i % 7) * 3.3) * (0.55 + 0.55 * m)
        z = 3 + (18 - i) * 3.4 * (1 - m) + max(0, 9 - i) * 1.1
        p = np.array([np.cos(a) * r, np.sin(a) * r * 0.8, z + (1.5 if (i + fase) % 3 == 0 else 0)])
        _ratto(tela, v, p, 1 if np.cos(a + fase * 0.4) > 0 else -1, f"m{i}")
    x, y = v.xy(np.array([0.0, 0.0, 7 + 66 * (1 - m)]))
    griglia(tela, _CORONA, M, int(round(x - 10)), int(round(y - 14)), "corona")


EXTRA = (_testa, _ratti, _cuciture, _pancia, _forbici, _ago)
_B = dict(piega=16, gamba_l=(10, 9, 16), gamba_r=(-8, 9, 14), braccio_l=(16, 24, 34), braccio_r=(28, 22, 20), arma=(-52, 20),
          presa=6.0)
_DUE = dict(due_mani=True, presa_sx=-6.0, presa=8.0, taglio=1)
_PIANTA = dict(piega=44, braccio_r=(70, -8, 0), arma=(-66, 0), ago=1, gamba_l=(52, 9, 74), gamba_r=(-20, 10, 26), braccio_l=(20, 34, 40))
_ALZA = dict(piega=20, braccio_r=(150, 14, 40), arma=(-70, 0), ago=1, gamba_l=(30, 9, 40), gamba_r=(-12, 10, 16), braccio_l=(36, 26, 60))
ANIM = {
    **{k: _mosse.RE_DEI_RATTI[k] for k in ("idle", "walk", "stagger", "death")},
    # apre le forbici davanti a se', poi: zac
    "anticipo": _mosse.serie(_B, [
        dict(_DUE, piega=20, gira=10, braccio_r=(40, 18, 40), arma=(-6, 10), apri=0.3, gamba_l=(22, 10, 30), lampo=True, ratti=0),
        dict(_DUE, piega=24, gira=14, braccio_r=(30, 22, 60), arma=(4, 6), apri=0.7, gamba_l=(28, 10, 40), lampo=True, ratti=1),
        dict(_DUE, piega=26, gira=16, braccio_r=(20, 24, 74), arma=(6, 2), apri=1.0, gamba_l=(32, 10, 48), lampo=True, ratti=2),
        dict(_DUE, piega=28, gira=16, braccio_r=(16, 24, 78), arma=(6, 2), apri=1.0, gamba_l=(34, 10, 52), lampo=True, ratti=3)], False),
    "attack": _mosse.serie(_B, [
        dict(_DUE, piega=28, gira=8, braccio_r=(40, 18, 56), arma=(4, 0), apri=1.0, avanti=2, gamba_l=(36, 9, 50), gamba_r=(-20, 10, 14), ratti=1),
        dict(_DUE, piega=32, gira=-4, braccio_r=(84, 8, 14), arma=(0, 0), apri=0.8, avanti=6, gamba_l=(42, 9, 50), gamba_r=(-28, 10, 12), ratti=2),
        dict(_DUE, piega=34, gira=-8, braccio_r=(100, 4, 0), arma=(-4, 0), apri=0.0, avanti=7, gamba_l=(48, 9, 54), gamba_r=(-36, 10, 8), ratti=3),
        dict(_DUE, piega=35, gira=-8, braccio_r=(100, 4, 0), arma=(-6, 0), apri=0.05, avanti=7, gamba_l=(50, 9, 58), gamba_r=(-36, 10, 8), ratti=2),
        dict(_DUE, piega=28, braccio_r=(70, 12, 20), arma=(-20, 6), apri=0.2, avanti=4, gamba_l=(34, 9, 44), gamba_r=(-20, 10, 12), ratti=1),
        dict(ratti=0)], False),
    # tira fuori l'ago e cuce il terreno: tre punti, uno dietro l'altro
    "imbastitura": _mosse.serie(_B, [
        dict(ago=1, piega=18, braccio_r=(60, 20, 70), braccio_l=(60, 4, 80), arma=(60, 0), lampo=True, ratti=0),
        dict(_ALZA, lampo=True, ratti=1), dict(_ALZA, piega=16, braccio_r=(158, 12, 34), lampo=True, ratti=2),
        dict(_ALZA, piega=15, braccio_r=(162, 12, 30), lampo=True, ratti=3), dict(_PIANTA, avanti=2, ratti=2),
        dict(_ALZA, piega=26, braccio_r=(120, 10, 40), arma=(-60, 0), avanti=3, ratti=1), dict(_PIANTA, avanti=4, ratti=0),
        dict(_ALZA, piega=26, braccio_r=(120, 10, 40), arma=(-60, 0), avanti=5, ratti=1), dict(_PIANTA, avanti=6, piega=46, ratti=2),
        dict(_PIANTA, avanti=5, piega=44, ratti=1), dict(ago=1, piega=24, braccio_r=(50, 18, 40), arma=(-40, 10), avanti=2, ratti=0)], False),
    # due dita in bocca, un fischio, e indica: li' passa il branco
    "marea_di_ratti": _mosse.serie(_B, [
        dict(braccio_l=(60, -6, 90), piega=18, ratti=0), dict(braccio_l=(92, -26, 128), piega=10, testa_off=(0, 0, 1), lampo=True, ratti=1),
        dict(braccio_l=(98, -28, 134), piega=6, testa_off=(0, 0, 2.5), lampo=True, ratti=3), dict(braccio_l=(98, -28, 134), piega=5, testa_off=(0, 0, 3), lampo=True, ratti=1),
        dict(braccio_l=(80, 20, 80), piega=14, gira=14, lampo=True, ratti=3), dict(braccio_l=(104, 0, 0), piega=24, gira=20, avanti=4, gamba_l=(32, 9, 34), gamba_r=(-22, 10, 12), ratti=2),
        dict(braccio_l=(106, 0, 0), piega=26, gira=22, avanti=5, gamba_l=(34, 9, 36), gamba_r=(-24, 10, 12), ratti=3),
        dict(braccio_l=(104, 0, 0), piega=25, gira=22, avanti=5, gamba_l=(34, 9, 36), gamba_r=(-24, 10, 12), ratti=1), dict(braccio_l=(50, 14, 30), piega=20, avanti=2, ratti=0)], False),
    # fa girare l'uncino sopra la testa, lo lancia e tira la lenza a due mani
    "punto_e_tiro": _mosse.serie(_B, [
        dict(ago=2, piega=16, braccio_r=(110, 24, 40), arma=(10, 60), lampo=True, ratti=0), dict(ago=2, piega=14, braccio_r=(160, 18, 10), arma=(6, 160), lampo=True, ratti=1),
        dict(ago=2, piega=14, braccio_r=(164, 16, 8), arma=(6, 260), lampo=True, ratti=2), dict(ago=2, piega=16, braccio_r=(160, 16, 14), arma=(10, 180), lampo=True, ratti=3),
        dict(ago=2, piega=20, gira=16, braccio_r=(140, 18, 50), arma=(30, 176), avanti=1, lampo=True, gamba_l=(26, 9, 32), gamba_r=(-16, 10, 14), ratti=1),
        dict(piega=34, gira=-14, braccio_r=(104, 2, 0), arma=(-90, 0), avanti=3, gamba_l=(46, 9, 48), gamba_r=(-32, 10, 8), ratti=2, lancio=1),
        dict(piega=34, gira=-14, braccio_r=(104, 2, 0), arma=(-90, 0), avanti=3, gamba_l=(46, 9, 48), gamba_r=(-32, 10, 8), ratti=3, lancio=1),
        dict(piega=18, gira=10, braccio_r=(50, 10, 70), braccio_l=(80, -12, 30), arma=(-90, 0), avanti=2, gamba_l=(40, 9, 56), gamba_r=(-24, 10, 26), ratti=1, lancio=1),
        dict(piega=14, gira=18, braccio_r=(16, 14, 96), braccio_l=(40, -12, 70), arma=(-90, 0), avanti=-2, gamba_l=(44, 9, 66), gamba_r=(-20, 10, 34), ratti=2, lancio=1),
        dict(piega=18, ratti=0)], False),
    # i punti saltano: si disfa in un mucchio di ratti, sparisce sotto terra e si ricuce sotto i tuoi piedi
    "scucitura": _mosse.serie(_B, [
        dict(piega=10, braccio_l=(60, 60, 10), braccio_r=(60, 60, 10), arma=(-30, 60), lampo=True, ratti=1, sangue=0.6), dict(piega=30, braccio_l=(40, 40, 60), braccio_r=(40, 40, 60), lampo=True, ratti=3, sangue=1.4, gamba_l=(50, 9, 86), gamba_r=(36, 9, 80)),
        dict(mucchio=0.45, ratti=1), dict(mucchio=0.8, ratti=2), dict(mucchio=1.0, ratti=3), dict(mucchio=1.0, sotto=0.5, ratti=4), dict(mucchio=1.0, sotto=0.9, ratti=5),
        dict(mucchio=0.7, ratti=6), dict(mucchio=0.35, ratti=7), dict(mucchio=0.12, ratti=8),
        dict(piega=6, braccio_l=(150, 40, 10), braccio_r=(150, 40, 10), arma=(80, 40), taglio=1, apri=1.0, ratti=1), dict(piega=16, ratti=0)], False),
}


def disegna(tela, v, g, posa):
    if posa.get("mucchio"):
        q = posa.get("sotto") or 0                    # sprofonda: il mucchio si abbassa e si stringe
        if q < 0.85:
            _mucchio(tela, v, posa)
        if q:                                         # il buco nel terreno, coi bordi strappati
            x, y = v.xy(np.zeros(3))
            segmento(tela, (x - 15, y), (x + 15, y), 5.0, 5.0, R["ruggine"], "buco")
            segmento(tela, (x - 14, y + 0.5), (x + 14, y + 0.5), 3.6, 3.6, None, "buco", separa=False, colore_fisso=colore("ink"))
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
