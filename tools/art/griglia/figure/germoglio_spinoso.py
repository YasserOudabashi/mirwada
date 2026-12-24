"""Il germoglio spinoso (nemico_base, aspetto germoglio_spinoso), a griglia: un seme piantato da Ilda, che crede che tu sia
l'acqua. Un bulbo verde a spicchi con le spine rosse, una bocca a petali rosa, due foglie che usa come mani e le radici che gli
fanno da piedi. Da fermo si gira verso di te con la bocca aperta, come un pulcino; per colpire si gonfia, trattiene, e sputa le
spine col rinculo. Senza acqua si affloscia, perde i petali e di lui resta un seme."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, colore, segmento

CORPO = L.Libera()
R = {"bulbo": Rampa("teal_d", "green_d", "green_m"), "chiaro": Rampa("green_d", "green_m", "green"), "petalo": Rampa("purple_d", "purple", "pink"), "spina": Rampa("red_d", "red", "pink"),
     "radice": Rampa("brown_dd", "brown_d", "brown"), "gola": Rampa("ink", "purple_d", "purple"), "sangue": Rampa("green_d", "green_m", "green"), "secco": Rampa("brown_d", "brown", "tan")}
_P = dict(gonfio=0.0, apre=0.5, piega=0.0, bob=0.0, foglie=0.3, passo=0.0, lampo=False, sputa=0.0, sangue=0.0, secca=0.0, seme=0)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s, y0 = L.lato(v), v.piedi - 1
    if p["seme"]:                                      # resta il seme, coi petali attorno
        for i in range(6):
            a = i * 1.05
            segmento(tela, (v.cx + np.cos(a) * 9, y0 + np.sin(a) * 3), (v.cx + np.cos(a) * 13, y0 + np.sin(a) * 4), 1.7, 0.7, R["petalo"], f"p{i}")
        segmento(tela, (v.cx, y0 - 1), (v.cx + 1, y0 - 5), 3.4, 1.0, R["secco"], "seme")
        return
    d = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    q = 1 - p["secca"]
    r = (9.0 + 4.0 * p["gonfio"]) * (0.55 + 0.45 * q)
    base = np.array([v.cx, y0 - 3])
    c = base + np.array([d[0] * p["piega"] * 9, -(r + 6) * (0.45 + 0.55 * q) - p["bob"] + abs(p["piega"]) * 2 + d[1] * p["piega"] * 5])
    for i in range(6):                                 # le radici-piedi
        a = (i - 2.5) * 0.42
        al = max(0, np.sin(p["passo"] * 2 * np.pi + i * 2.1)) * 2.4
        z = (v.cx + np.sin(a) * 13, y0 + 1 - al + (i % 2))
        segmento(tela, tuple(base + (0, 1)), z, 2.4, 0.8, R["radice"], f"radice{i}")
    segmento(tela, tuple(base), tuple(c + (0, r * 0.5)), 3.4, 3.0, R["bulbo"], "gambo")
    for k in (-1, 1):                                  # le foglie-mani
        a = np.radians(p["foglie"] * 80 - 15)
        o = base + np.array([k * 2, -3])
        z = o + np.array([k * np.cos(a) * 13, -np.sin(a) * 13])
        m = (o + z) / 2 + np.array([0, -3])
        segmento(tela, tuple(o), tuple(m), 1.2, 3.0, R["chiaro"] if q > 0.5 else R["secco"], f"foglia{k}")
        segmento(tela, tuple(m), tuple(z), 3.0, 0.5, R["chiaro"] if q > 0.5 else R["secco"], f"foglia{k}", uniti=(f"foglia{k}",))
    L.punto(tela, c[0], c[1], r, R["bulbo"] if q > 0.4 else R["secco"], "bulbo")
    for i in (-1, 0, 1):                               # gli spicchi
        L.riga(tela, (c[0] + i * r * 0.55, c[1] - r * 0.7), (c[0] + i * r * 0.62, c[1] + r * 0.75), 0.5, "teal_d", "bulbo")
    for i in range(7):                                 # le spine
        a = np.radians(-168 + i * 26 + (8 if s else 0))
        if s and np.cos(a) * s > 0.55:
            continue
        o = (c[0] + np.cos(a) * r, c[1] + np.sin(a) * r)
        segmento(tela, o, (c[0] + np.cos(a) * (r + 3.4 + 2 * p["gonfio"]), c[1] + np.sin(a) * (r + 3.4 + 2 * p["gonfio"])), 1.3, 0.4, R["spina"], f"spina{i}")
    if v.dir != "up":                                  # la bocca a petali
        b = c + np.array([d[0] * r * 0.72, d[1] * r * 0.15 - (1 if s else 0)])
        ap = p["apre"]
        for i in range(6):
            a = i * np.pi / 3 + 0.3
            l = 2.6 + 4.2 * ap
            z = (b[0] + np.cos(a) * l * (0.55 if s else 1), b[1] + np.sin(a) * l)
            segmento(tela, tuple(b), z, 2.2, 1.6 - 0.6 * ap, R["petalo"], f"petalo{i}")
        L.punto(tela, b[0], b[1], 1.2 + 2.6 * ap, None, "gola", "ink", uniti=tuple(f"petalo{i}" for i in range(6)))
        for k in ((-1, 1) if not s else (1,)):         # gli occhietti neri, da pulcino
            e = (c[0] + (k * r * 0.55 if not s else -s * 0.5), c[1] - r * 0.5)
            L.riga(tela, e, e, 1.1, "white" if not p["lampo"] else "yellow", f"occhio{k}")
            L.riga(tela, (e[0] + d[0] * 0.6, e[1] + 0.3), (e[0] + d[0] * 0.6, e[1] + 0.3), 0.6, "ink", f"occhio{k}")
            if p["lampo"]:
                L.lampo(tela, e[0], e[1], f"lampo{k}", 0.8)
        if p["sputa"]:
            for i in range(4):
                t = p["sputa"] * 13 + i * 2.5
                n = (-d[1] * (i - 1.5) * 2.4, d[0] * (i - 1.5) * 2.4)
                o = (min(max(b[0] + d[0] * t + n[0], 4), tela.w - 5), min(b[1] + d[1] * t + n[1], tela.h - 5))
                segmento(tela, o, (min(max(o[0] + d[0] * 4, 3), tela.w - 4), min(o[1] + d[1] * 4, tela.h - 4)), 1.2, 0.4, R["spina"], f"sputo{i}")
    if p["secca"] > 0.3:
        for i in range(4):
            a = i * 1.6
            z = (v.cx + np.cos(a) * 13, y0 - 6 + 6 * p["secca"] + i)
            segmento(tela, z, (z[0] + 3, z[1]), 1.5, 0.6, R["petalo"], f"caduto{i}")
    L.gocce(tela, c[0], c[1], p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(apre=a, bob=b, piega=q, foglie=f) for a, b, q, f in ((0.5, 0, 0, 0.3), (0.8, 1, 0.12, 0.5), (1.0, 1.6, 0.18, 0.7), (0.6, 1, 0.05, 0.5), (0.2, 0, -0.1, 0.2), (0.3, -0.6, -0.08, 0.2))], True),
    "walk": _mosse.serie(_B, [dict(passo=i / 8, bob=1.8 * abs(np.sin(i * np.pi / 4)), piega=0.25 + 0.15 * np.sin(i * np.pi / 2), apre=0.6, foglie=0.4 + 0.4 * np.sin(i * np.pi / 4)) for i in range(8)], True),
    # si gonfia, chiude la bocca e trattiene
    "anticipo": _mosse.serie(_B, [dict(gonfio=0.3, apre=0.2, piega=-0.2, foglie=0.6, lampo=True), dict(gonfio=0.7, apre=0.0, piega=-0.4, foglie=0.9, lampo=True), dict(gonfio=1.0, apre=0.0, piega=-0.5, foglie=1.0, lampo=True, bob=1), dict(gonfio=1.15, apre=0.0, piega=-0.55, foglie=1.1, lampo=True)], False),
    "attack": _mosse.serie(_B, [dict(gonfio=0.7, apre=0.7, piega=0.4, foglie=0.2), dict(gonfio=0.2, apre=1.2, piega=0.75, foglie=-0.2, sputa=0.3), dict(gonfio=-0.15, apre=1.3, piega=0.8, foglie=-0.3, sputa=0.8), dict(gonfio=-0.2, apre=1.1, piega=0.3, foglie=0.1), dict(gonfio=-0.1, apre=0.8, piega=-0.3, foglie=0.4), dict(apre=0.5)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-0.8, apre=1.0, foglie=1.1, sangue=0.8), dict(piega=-1.0, apre=0.8, bob=-3, foglie=0.0, sangue=1.3, gonfio=-0.2), dict(piega=-0.7, apre=0.4, bob=-2, foglie=-0.2), dict(piega=-0.2, apre=0.4)], False),
    "death": _mosse.serie(_B, [dict(piega=-0.7, apre=1.1, foglie=1.1, sangue=1.2), dict(piega=0.5, apre=1.0, foglie=0.9, sangue=0.8, secca=0.15), dict(piega=0.7, apre=0.8, foglie=0.4, secca=0.35), dict(piega=0.9, apre=0.6, foglie=0.0, secca=0.55), dict(piega=1.0, apre=0.4, foglie=-0.2, secca=0.72), dict(piega=1.1, apre=0.2, foglie=-0.3, secca=0.86), dict(piega=1.1, apre=0.1, foglie=-0.3, secca=0.95), dict(seme=1), dict(seme=1), dict(seme=1)], False),
}
