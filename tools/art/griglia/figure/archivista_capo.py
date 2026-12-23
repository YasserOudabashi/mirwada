"""L'Archivista Capo (boss dell'Archivio Sepolto), a griglia, cella 160: era Anselmo Vei, l'allievo che leggeva ad alta voce
per il suo maestro. Veste blu notte lunga fino a terra, cappuccio profondo, una maschera di carta scritta con gli occhi
gialli, una penna d'oca lunga come una lancia; sulla schiena, incatenato, il libro in cui il maestro e' sparito, col
segnalibro rosso che gli pende. Tre libri gli girano intorno. Fa piovere i volumi, cancella una riga di mondo con
l'inchiostro, zittisce tutti tranne chi gli sta addosso, e alla fine chiude il libro: due pagine grandi come la sala.
Pose sue.
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

NEL_GIOCO = True             # boss_archivista_capo_<anim>.png (US-1511)
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=24.0, busto=26.0, spalle=11.0, fianchi=5.0, braccio=13.0, avambraccio=12.0,
              coscia=12.0, stinco=12.0, piede=4.0, collo=2.0)
R = {"pelle": Rampa("grey", "grey_l", "white"), "veste": Rampa("ink", "navy", "blue_d"),
     "oro": Rampa("orange_d", "amber", "yellow"), "carta": Rampa("grey_l", "white", "white"),
     "libro": Rampa("brown_dd", "red_d", "red"), "pagine": Rampa("tan", "cream", "white"),
     "penna": Rampa("grey", "grey_l", "white"), "argento": Rampa("slate", "grey_l", "white", riflesso="white"),
     "cuoio": Rampa("brown_dd", "brown_d", "brown"), "tomo": Rampa("ink", "brown_dd", "red_d"), "segno": Rampa("red_d", "red", "red"), "inchiostro": Rampa("ink", "ink", "navy"), "sangue": Rampa("slate", "grey", "grey_l"),
     "luce": Rampa("orange_d", "yellow", "white")}
M = {"K": colore("ink"), "E": colore("yellow"), "k": colore("slate_d")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=24.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="pelle",
         gamba="veste", piede="veste", camicia="oro", larghezza=(10.0, 13.0), spessore=1.9, testa_su=10.0,
         arma=dict(manico=6.0, guardia=0, lama=34.0, spessa=(1.0, 0.8), punta=4.0, rampa="argento", elsa="penna",
                   metallo="oro"))


def _cappuccio(tela, v, g, posa):
    """Il cappuccio profondo e la maschera di carta scritta con gli occhi gialli."""
    c = g["testa"] + g["su"] * 11.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)

    def f():
        x, y = v.xy(c)
        segmento(tela, (x - lato * 2, y - 2), (x - lato * 3, y + 6), 13.0, 12.0, R["veste"], "cappuccio")
        if v.dir != "up" and posa.get("cade", 0) > -45:
            mx = x + lato * 3
            segmento(tela, (mx, y + 2), (mx, y + 6), 7.0, 6.0, R["carta"], "maschera", separa=False)
            mo = M if not posa.get("lampo") else {**M, "E": colore("white")}
            occhi = (-4, 2) if lato == 0 else ((-4,) if lato < 0 else (2,))
            for ox in occhi:
                griglia(tela, ["KKK", "KEK"], mo, int(round(mx + ox)), int(round(y + 1)), "occhi", separa=False)
            for k in range(3):                       # le righe d'inchiostro sulla maschera
                griglia(tela, ["k.k.k"], M, int(round(mx - 3 + k)), int(round(y + 6 + k * 2)), "scritte", separa=False)
        segmento(tela, (x - 9, y + 11), (x + 9, y + 11), 1.0, 1.0, R["oro"], "bordo", separa=False)
    return (v.prof(g["testa"]) + 1.2, 3, f)


def _libro(k):
    """Uno dei tre libri aperti, ognuno alla sua profondita' (quello dall'altra parte passa dietro la testa). `giro`: gli
    girano intorno (1 = un terzo di giro: con tre libri il ciclo si chiude); `chiama`: li raduna in alto davanti a se';
    `volano`: partono in avanti, uno dopo l'altro; `cadono`: scendono a terra."""
    def pezzo(tela, v, g, posa):
        giro, chiama = posa.get("giro") or 0, posa.get("chiama") or 0
        volano, cadono = posa.get("volano") or 0, posa.get("cadono") or 0
        a = (k + giro) * 2 * np.pi / 3 + 0.5
        avanti = np.cross(g["su"], g["destra"])
        p = g["spalle_c"] - g["su"] * 8.0 + g["destra"] * np.cos(a) * 25 + avanti * np.sin(a) * 25
        p[2] += np.sin(a * 2) * 2.0
        x0 = (k - 1) * 17.0
        p = p * (1 - chiama) + np.array([x0, 24.0 + x0 * 0.7, 88.0 - abs(x0) * 0.4]) * chiama
        t = float(np.clip(volano * 1.5 - (abs(k - 1)) * 0.35, 0, 1))
        p = p * (1 - t) + np.array([x0 * 0.9, 58.0 - abs(x0) * 0.4, 26.0]) * t
        p[2] = p[2] * (1 - cadono) + 2.0 * cadono
        cielo = posa.get("cielo") or 0                # salgono e spariscono in alto: poi piovono
        p[2] += 24.0 * cielo
        batte = (int(round(giro * 12)) + k) % 2      # le copertine battono come ali

        def f():
            if cielo > 0.9:
                return
            x, y = v.xy(p)
            su = (3.2 if batte else -1.0) * (1 - cadono)
            if chiama > 0.7 and not cadono:           # brillano d'oro quando li ha chiamati
                segmento(tela, (x, y), (x, y), 6.0, 6.0, None, f"alone{k}", separa=False, colore_fisso=R["oro"].toni[1])
            if t > 0:                                # le pagine strappate che restano dietro
                for n in range(3):
                    q = v.xy(p - np.array([(n - 1) * 3.0, 9.0 + n * 6.0, -2.0 - n * 2.5]))
                    segmento(tela, (q[0] - 1, q[1]), (q[0] + 1, q[1] - 1), 1.0, 1.0, R["pagine"], f"strappo{k}{n}", separa=False)
            for s in (-1, 1):
                segmento(tela, (x, y + 1), (x + s * 5.6, y + 1 - su), 2.0, 2.0, R["libro"], f"libro{k}", uniti=(f"libro{k}",))
                segmento(tela, (x + s * 0.6, y - 0.2), (x + s * 5.0, y - 0.4 - su), 1.3, 1.3, R["pagine"], f"libro{k}",
                         separa=False)
            segmento(tela, (x, y - 0.6), (x, y + 1.6), 0.5, 0.5, None, f"libro{k}", separa=False, colore_fisso=colore("brown_dd"))
        return (v.prof(p) + (3.0 if t > 0 else 0), 2, f)
    return pezzo


def _piuma(tela, v, g, posa):
    """La piuma bianca in fondo alla penna (dietro la mano)."""
    d = g["arma_d"]
    pomo = g["arma_pomo"]

    def f():
        segmento(tela, v.xy(pomo), v.xy(pomo - d * 9), 2.6, 0.6, R["penna"], "piuma")
    return (v.prof(pomo) - 0.2, 2.4, f)


def _tomo(tela, v, g, posa):
    """Il libro del maestro, grande come una porta, incatenato alla schiena; `aperto` 0..1: la catena cede e si apre un poco,
    e dentro c'e' luce."""
    avanti = np.cross(g["su"], g["destra"])
    k = posa.get("aperto") or 0
    c = g["spalle_c"] - avanti * 9.0 - g["su"] * 9.0
    su = g["su"]

    def f():
        lato = {"left": 1, "right": -1}.get(v.dir, 0)
        a, b = v.xy(c + su * 13), v.xy(c - su * 13)
        if lato == 0:
            largo = 14.0
            segmento(tela, a, b, largo, largo, R["tomo"], "tomo", tappi=False, piatto=0.8)
            if v.dir == "up":
                x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                for dx in (-1, 1):                     # gli angoli d'oro
                    for q in (a, b):
                        segmento(tela, (q[0] + dx * 11.5, q[1]), (q[0] + dx * 11.5, q[1]), 2.6, 2.6, R["oro"], "tomo", separa=False)
                segmento(tela, (x, y - 1), (x, y - 1), 4.6, 4.6, R["oro"], "tomo", separa=False)
                segmento(tela, (x, y - 1), (x, y - 1), 1.8, 1.8, None, "tomo", separa=False, colore_fisso=colore("ink"))
                for dx in (-1, 1):                     # la catena a croce
                    for n in range(6):
                        t = n / 5
                        q = (x + dx * (14 - 28 * t), a[1] + (b[1] - a[1]) * t)
                        segmento(tela, q, q, 1.4, 1.4, R["argento"], f"catena{dx}{n}")
        else:
            d = lato * (1.0 + 3.0 * k)
            segmento(tela, (a[0] + d * 3, a[1]), (b[0] + d * 3, b[1]), 2.0, 2.0, R["tomo"], "tomo", tappi=False)
            segmento(tela, (a[0] + d, a[1] + 1), (b[0] + d, b[1] - 1), 2.6 + k, 2.6 + k, R["pagine"] if k < 0.4 else R["luce"], "tomo", tappi=False, separa=False)
            segmento(tela, (a[0] - lato * 1.5, a[1]), (b[0] - lato * 1.5, b[1]), 1.6, 1.6, R["tomo"], "tomo", tappi=False, separa=False)
            if k < 0.4:
                x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                segmento(tela, (x - 3, y), (x + 4 * lato + 3, y), 1.2, 1.2, R["argento"], "catena")
        if k > 0.2 and lato == 0:                      # la luce che esce attorno alla schiena
            for n in range(7):
                an = np.pi * (n + 0.5) / 7
                q = v.xy(c + su * 6)
                segmento(tela, (q[0] + np.cos(an) * 16, q[1] - np.sin(an) * 14), (q[0] + np.cos(an) * (18 + 9 * k), q[1] - np.sin(an) * (16 + 9 * k)),
                         1.4, 0.5, R["luce"], f"raggio{n}")
        x, y = b                                       # il segnalibro rosso
        o = np.sin((posa.get("giro") or 0) * 2 * np.pi) * 2
        segmento(tela, (x + lato * 3, y), (x + lato * 4 + o, y + 13), 1.4, 1.4, R["segno"], "segnalibro")
    return (v.prof(c) - (4.0 if v.dir != "up" else -6.0), 2.2, f)


def _tratto(tela, v, g, posa):
    """La riga d'inchiostro che la penna lascia nell'aria (`tratto` 0..1: quanto e' lunga)."""
    k = posa.get("tratto") or 0
    p = g["mano_r"] + g["arma_d"] * 30

    def f():
        if not k:
            return
        a = np.array([26.0 * (1 if v.dir != "up" else 1), 22.0, 14.0])
        pti = [a * (1 - t) + p * t + np.array([0, 0, 10 * np.sin(t * np.pi)]) for t in np.linspace(1 - k, 1, 7)]
        for i in range(6):
            segmento(tela, v.xy(pti[i]), v.xy(pti[i + 1]), 1.0 + i * 0.5, 1.5 + i * 0.5, R["inchiostro"], "tratto", uniti=("tratto",))
    return (v.prof(p) + 4.0, 4, f)


EXTRA = (_tomo, _cappuccio, _libro(0), _libro(1), _libro(2), _piuma, _tratto)
_B = dict(piega=4, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_r=(34, 24, 66), braccio_l=(40, 10, 74), arma=(82, 12), presa=13.0)
_ALTO = dict(braccio_l=(150, 30, 10), braccio_r=(140, 28, 24), arma=(40, 40), presa=16.0, piega=0)
_ZITTO = dict(braccio_l=(100, -26, 136), braccio_r=(30, 26, 60), arma=(80, 14))            # il dito sulla maschera
_LARGO = dict(braccio_l=(88, 78, 4), braccio_r=(88, 74, 6), arma=(84, 6), presa=16.0)
_BATTE = dict(braccio_l=(92, -14, 14), braccio_r=(92, -10, 14), arma=(84, 0), presa=16.0, piega=18)
ANIM = {
    **_mosse.ARCHIVISTA,
    # alza le braccia: i libri salgono e spariscono; le cala e piovono
    "pioggia_di_libri": _mosse.serie(_B, [
        dict(giro=0.1, chiama=0.4, braccio_l=(90, 26, 40), braccio_r=(80, 26, 50), arma=(70, 20), lampo=True),
        dict(_ALTO, giro=0.5, chiama=1.0, lampo=True), dict(_ALTO, giro=0.9, chiama=1.0, cielo=0.4, lampo=True, piega=-2, testa_off=(0, 0, 1)),
        dict(_ALTO, giro=1.3, chiama=1.0, cielo=0.8, lampo=True, piega=-2, testa_off=(0, 0, 2)), dict(_ALTO, cielo=1.0, chiama=1.0, lampo=True, piega=-2, testa_off=(0, 0, 2)),
        dict(piega=22, cielo=1.0, braccio_l=(60, 26, 10), braccio_r=(56, 26, 16), arma=(60, 20), gamba_l=(16, 6, 22), gamba_r=(-10, 6, 10)),
        dict(piega=24, cielo=1.0, braccio_l=(54, 28, 10), braccio_r=(50, 28, 16), arma=(62, 20), gamba_l=(16, 6, 24), gamba_r=(-10, 6, 12)),
        dict(piega=20, cielo=1.0, braccio_l=(50, 26, 20), braccio_r=(46, 26, 26), arma=(66, 16)), dict(piega=12, cielo=0.4, chiama=1.0, giro=0.5),
        dict(piega=6, cielo=0.2, chiama=0.4, giro=0.8)], False),
    # intinge la penna, la porta dietro e cancella una riga di mondo, a due mani
    "cancellatura": _mosse.serie(_B, [
        dict(giro=0.1, piega=14, braccio_r=(50, 10, 40), arma=(-40, 10), lampo=True),
        dict(giro=0.2, piega=10, gira=30, due_mani=True, presa_sx=-7, braccio_r=(70, 50, 40), arma=(-10, 70), lampo=True, gamba_l=(10, 8, 14), gamba_r=(-10, 6, 10)),
        dict(giro=0.3, piega=10, gira=42, due_mani=True, presa_sx=-7, braccio_r=(76, 60, 36), arma=(-6, 84), lampo=True, gamba_l=(14, 8, 18), gamba_r=(-14, 6, 12)),
        dict(giro=0.4, piega=9, gira=46, due_mani=True, presa_sx=-7, braccio_r=(78, 62, 36), arma=(-4, 88), lampo=True, gamba_l=(16, 8, 20), gamba_r=(-16, 6, 12)),
        dict(giro=0.5, piega=20, gira=4, due_mani=True, presa_sx=-7, braccio_r=(88, 14, 10), arma=(-8, 6), tratto=0.6, avanti=3, gamba_l=(26, 6, 28), gamba_r=(-20, 6, 8)),
        dict(giro=0.6, piega=24, gira=-34, due_mani=True, presa_sx=-7, braccio_r=(84, -20, 10), arma=(-10, -60), tratto=1.0, avanti=5, gamba_l=(30, 6, 30), gamba_r=(-24, 6, 8)),
        dict(giro=0.7, piega=24, gira=-38, due_mani=True, presa_sx=-7, braccio_r=(82, -24, 10), arma=(-12, -66), tratto=1.0, avanti=5, gamba_l=(30, 6, 32), gamba_r=(-24, 6, 8)),
        dict(giro=0.8, piega=18, gira=-24, braccio_r=(66, -6, 20), arma=(-20, -30), tratto=0.5, avanti=3, gamba_l=(20, 6, 22), gamba_r=(-14, 6, 8)),
        dict(giro=0.9, piega=8, arma=(40, 10))], False),
    # il dito sulla maschera: silenzio
    "silenzio": _mosse.serie(_B, [
        dict(giro=0.1, braccio_l=(70, -10, 110)), dict(_ZITTO, giro=0.2, lampo=True, piega=8), dict(_ZITTO, giro=0.2, lampo=True, piega=12, testa_off=(0, 1, -0.5), aperto=0.2),
        dict(_ZITTO, giro=0.2, lampo=True, piega=14, testa_off=(0, 1.5, -0.5), aperto=0.4), dict(_ZITTO, giro=0.2, lampo=True, piega=15, testa_off=(0, 1.5, -0.5), aperto=0.5),
        dict(piega=10, giro=0.2, braccio_l=(96, 14, 0), braccio_r=(40, 40, 40), arma=(90, 0), aperto=0.9, gamba_l=(16, 6, 18), gamba_r=(-12, 6, 8), avanti=1),
        dict(piega=11, giro=0.2, braccio_l=(98, 14, 0), braccio_r=(40, 40, 40), arma=(90, 0), aperto=1.0, gamba_l=(16, 6, 18), gamba_r=(-12, 6, 8), avanti=1),
        dict(piega=9, giro=0.3, braccio_l=(90, 14, 10), braccio_r=(38, 34, 50), arma=(88, 4), aperto=0.7), dict(giro=0.6, braccio_l=(60, 12, 50), aperto=0.2)], False),
    # apre le braccia come due pagine e le batte: il libro si chiude
    "chiudi_il_libro": _mosse.serie(_B, [
        dict(giro=0.1, chiama=0.3, braccio_l=(80, 40, 20), braccio_r=(80, 40, 20), arma=(84, 6), lampo=True, aperto=0.3), dict(_LARGO, giro=0.4, chiama=0.7, lampo=True, aperto=0.6, piega=-1),
        dict(_LARGO, giro=0.7, chiama=1.0, lampo=True, aperto=0.8, piega=-3), dict(_LARGO, giro=0.9, chiama=1.0, lampo=True, aperto=1.0, piega=-4, braccio_l=(92, 84, 0), braccio_r=(92, 80, 2)),
        dict(_LARGO, giro=1.0, chiama=1.0, lampo=True, aperto=1.0, piega=-4, braccio_l=(92, 86, 0), braccio_r=(92, 82, 2)),
        dict(_BATTE, giro=1.1, chiama=1.0, avanti=2, aperto=0.4, gamba_l=(16, 6, 18), gamba_r=(-12, 6, 8)), dict(_BATTE, piega=22, giro=1.1, chiama=1.0, avanti=3, gamba_l=(20, 6, 22), gamba_r=(-14, 6, 8)),
        dict(_BATTE, piega=20, giro=1.1, chiama=0.9, avanti=3, gamba_l=(20, 6, 22), gamba_r=(-14, 6, 8)), dict(giro=1.5, chiama=0.4, piega=10, braccio_l=(60, 10, 40)), dict(giro=1.9)], False),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
