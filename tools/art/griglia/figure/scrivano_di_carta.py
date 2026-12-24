"""Lo scrivano di carta (nemico_base, aspetto scrivano_di_carta), a griglia: colleghi di Anselmo, che li ha scritti nel libro per
salvarli, e li ha salvati male. Un omino di fogli piegati, piatto: di fronte e' un foglio largo pieno di righe, di profilo e'
sottile come una lama. Ha una faccina disegnata a penna, la piuma dietro l'orecchio, e il mucchio di carte sotto il braccio.
Cammina frusciando a zig-zag; per colpire si strappa un foglio di dosso, lo piega in un aeroplanino e te lo lancia. Muore
accartocciandosi in una palla di carta, da cui spunta la penna."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"carta": Rampa("tan", "cream", "white"), "retro": Rampa("grey", "grey_l", "white"), "penna": Rampa("blue_d", "blue", "cyan"), "inch": Rampa("ink", "ink", "navy"), "sangue": Rampa("ink", "ink", "navy"), "segno": Rampa("red_d", "red", "red")}
_P = dict(piega=0.0, bob=0.0, passo=0.0, braccio=0.2, lampo=False, aereo=0.0, foglio=0, sangue=0.0, palla=0.0, zig=0.0, x=0.0, bocca=0.0)


def _aereo(tela, x, y, d, nome="aereo", s=1.0):
    ux, uy = d
    nx, ny = -uy, ux
    P2 = lambda a, b: (min(max(x + ux * a * s + nx * b * s, 2), tela.w - 3), min(max(y + uy * a * s + ny * b * s, 2), tela.h - 3))
    L.pezza(tela, [P2(8, 0), P2(-5, 5), P2(-3, 0.5)], R["carta"], nome)
    L.pezza(tela, [P2(8, 0), P2(-3, 0.5), P2(-5, -5)], R["retro"], nome + "b", uniti=(nome,))


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    y0 = v.piedi - 1
    if p["palla"]:                                     # accartocciato: una palla che rimbalza e si ferma
        k = p["palla"]
        y = y0 - 7 - max(0, (1 - k)) * 14 * abs(np.sin(k * 9))
        rng = np.random.RandomState(3)
        L.punto(tela, v.cx, y, 8.0, R["carta"], "palla")
        for i in range(9):
            a, b = rng.rand() * 6.28, rng.rand() * 6.28
            L.riga(tela, (v.cx + np.cos(a) * 6, y + np.sin(a) * 6), (v.cx + np.cos(b) * 4, y + np.sin(b) * 4), 0.5, ("grey", "tan", "ink")[i % 3], "palla")
        segmento(tela, (v.cx + 3, y - 5), (v.cx + 9, y - 14), 0.7, 0.5, R["inch"], "penna")
        segmento(tela, (v.cx + 7, y - 11), (v.cx + 11, y - 18), 1.8, 0.5, R["penna"], "piuma")
        for i in range(3 if k > 0.7 else 0):
            L.pezza(tela, [(v.cx - 17 + i * 13, y0), (v.cx - 10 + i * 13, y0 - 2), (v.cx - 6 + i * 13, y0 + 1), (v.cx - 13 + i * 13, y0 + 3)], R["retro"], f"brandello{i}")
        return
    cx = v.cx + p["x"] * u[0] + p["zig"] * (2 if not s else 0.5)
    b = p["bob"]
    inc = p["piega"] * (s if s else 0)                 # piega in avanti: solo di lato si vede
    giu = p["piega"] * (0 if s else 3)
    w = 2.8 if s else 11.0                             # di profilo e' sottile
    alto = y0 - 11 - b
    X = lambda h: cx + inc * h * 0.45
    for k in (-1, 1):                                  # le gambe: strisce piegate a fisarmonica
        a = np.sin(p["passo"] * 2 * np.pi + (0 if k > 0 else np.pi))
        hx, fx = cx + k * (1.2 if s else 5), cx + k * (1 if s else 5) + (u[0] * a * 6 if s else 0)
        fy = y0 - max(0, a) * 3
        m = ((hx + fx) / 2 + (-u[0] * 2.5 if s else k * 2.5), (alto + fy) / 2)
        segmento(tela, (hx, alto), m, 1.5, 1.5, R["retro"], f"gamba{k}", tappi=False)
        segmento(tela, m, (fx, fy), 1.5, 1.5, R["carta"], f"gamba{k}", uniti=(f"gamba{k}",))
        segmento(tela, (fx, fy), (fx + (u[0] * 3 if s else k), fy + 0.4), 1.1, 1.0, R["carta"], f"gamba{k}", uniti=(f"gamba{k}",))
    dietro = v.dir == "up"
    # il corpo: il foglio, con l'angolo piegato
    q = [(X(0) - w, alto + 1), (X(0) + w, alto + 1), (X(20) + w * 0.94, alto - 20 + giu), (X(20) - w * 0.94, alto - 20 + giu)]
    if p["foglio"]:                                    # se n'e' strappato un pezzo
        q = q[:1] + [(X(0) + w * 0.4, alto + 1), (X(6) + w * 0.55, alto - 7), (X(10) + w, alto - 9)] + q[2:]
    L.pezza(tela, q, R["retro"] if dietro else R["carta"], "corpo")
    if not s:
        for i in range(5):                             # le righe scritte
            y = alto - 3 - i * 3.6
            l = (0.8, 0.55, 0.72, 0.45, 0.66)[i] * w
            if not dietro and not (p["foglio"] and i < 2):
                L.riga(tela, (cx - w * 0.75, y), (cx - w * 0.75 + l * 1.7, y), 0.5, "slate_d", "corpo")
            if dietro:
                L.riga(tela, (cx - 2, y), (cx + 2, y), 0.4, "grey", "corpo")
        L.riga(tela, (cx - w * 0.75, alto - 8.5), (cx - w * 0.1, alto - 9.5), 0.6, "red", "corpo")
    # la testa: un foglio piccolo piegato in due con la faccina a penna
    hy, hw = alto - 21 + giu * 1.4, (3.4 if s else 7.0)
    hx = X(23) + (u[0] * 1.5 if s else 0)
    L.pezza(tela, [(hx - hw, hy + 1), (hx + hw, hy + 1), (hx + hw * 0.9, hy - 9.5), (hx, hy - 12), (hx - hw * 0.9, hy - 9.5)], R["retro"] if dietro else R["carta"], "testa")
    if not dietro:
        for k in ((-1, 1) if not s else (1,)):
            e = (hx + (k * 2.9 if not s else u[0] * 1.6), hy - 5.6)
            L.riga(tela, (e[0] - 0.6, e[1]), (e[0] + 0.6, e[1]), 0.8, "ink", f"occhio{k}")
            L.riga(tela, (e[0] - 1.6 * k, e[1] - 2.6), (e[0] + 1.6 * k, e[1] - 1.8), 0.5, "ink", f"ciglio{k}")
            if p["lampo"]:
                L.lampo(tela, e[0], e[1], f"lampo{k}", 0.9)
        if p["bocca"]:
            L.punto(tela, hx + (u[0] if s else 0), hy - 2, 1.3, None, "bocca", "ink", separa=False)
        else:
            L.riga(tela, (hx - (1.8 if not s else 0.4), hy - 1.8), (hx + 1.8, hy - 2.2), 0.45, "ink", "bocca")
    pz = (hx + (5.5 if not s else -u[0] * 2), hy - 8)  # la piuma dietro l'orecchio
    segmento(tela, pz, (pz[0] + (5 if not s else -u[0] * 6), pz[1] - 4.5), 1.8, 0.5, R["penna"], "piuma")
    for k in (-1, 1):                                  # le braccia di carta: la destra lancia, la sinistra tiene il mucchio
        sp = (X(17) + (k * w * 0.9 if not s else 0), alto - 16 + giu)
        if k > 0:
            a = np.radians(-70 + 150 * p["braccio"])
            m = (sp[0] + (np.cos(a) * 9 * (u[0] if s else 1)), sp[1] - np.sin(a) * 9 + (u[1] * 3 * p["braccio"] if not s else 0))
        else:
            m = (sp[0] + (u[0] * 5 if s else -2.5), sp[1] + 9)
        segmento(tela, sp, m, 1.5, 1.4, R["retro"], f"braccio{k}")
        if k < 0:
            for i in range(3):
                L.pezza(tela, [(m[0] - 4, m[1] - i * 1.6), (m[0] + 4, m[1] - 1 - i * 1.6), (m[0] + 4.4, m[1] + 1.4 - i * 1.6), (m[0] - 3.6, m[1] + 2.4 - i * 1.6)], R["carta"], f"mucchio{i}")
        elif p["foglio"] == 1:                         # in mano il foglio strappato, che diventa un aeroplanino
            _aereo(tela, m[0], m[1] - 2, u if s else (0.5, 0.8 * u[1]), s=0.75)
    if p["aereo"]:
        t = p["aereo"]
        _aereo(tela, cx + u[0] * (12 + 13 * t) + (0 if s else 7), alto - 15 + u[1] * (6 + 14 * t) + (3 * t if s else 0), u)
    L.gocce(tela, cx, alto - 10, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(bob=b, braccio=a, zig=z) for b, a, z in ((0, 0.2, 0), (0.8, 0.25, 0.4), (1.2, 0.3, 0.6), (0.8, 0.55, 0.3), (0.4, 0.6, -0.4), (0, 0.3, -0.6))], True),
    "walk": _mosse.serie(_B, [dict(passo=i / 8, bob=1.6 * abs(np.sin(i * np.pi / 4)), zig=1.6 * (-1) ** (i // 2), piega=0.3, braccio=0.2 + 0.25 * np.sin(i * np.pi / 4)) for i in range(8)], True),
    # si strappa un foglio di dosso e lo piega
    "anticipo": _mosse.serie(_B, [dict(braccio=-0.1, bocca=1, lampo=True, piega=0.1), dict(braccio=0.4, foglio=1, lampo=True, bocca=1), dict(braccio=0.85, foglio=1, lampo=True, piega=-0.35), dict(braccio=1.05, foglio=1, lampo=True, piega=-0.5)], False),
    "attack": _mosse.serie(_B, [dict(braccio=0.8, foglio=1, piega=0.2), dict(braccio=0.45, foglio=2, piega=0.7, x=2, aereo=0.15), dict(braccio=0.2, foglio=2, piega=0.8, x=2, aereo=0.8), dict(braccio=0.1, foglio=2, piega=0.6, x=1.5), dict(braccio=0.1, foglio=2, piega=0.2), dict(foglio=0)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-0.8, x=-3, bocca=1, sangue=0.9, braccio=1.0), dict(piega=-0.9, x=-4, bob=-3, bocca=1, sangue=1.4, braccio=0.8), dict(piega=-0.6, x=-3, bob=-2, bocca=1, braccio=0.5), dict(piega=-0.2, x=-1)], False),
    "death": _mosse.serie(_B, [dict(piega=-0.8, x=-2, bocca=1, sangue=1.2, braccio=1.0), dict(piega=0.4, bob=-3, bocca=1, sangue=1.6, foglio=2, braccio=0.6), dict(piega=0.9, bob=-6, bocca=1, foglio=2, braccio=0.2), dict(palla=0.1), dict(palla=0.25), dict(palla=0.45), dict(palla=0.65), dict(palla=0.85), dict(palla=1.0), dict(palla=1.0)], False),
}
