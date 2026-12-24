"""Pezzi di vestiario e attrezzi che servono a piu' abitanti (US-8C28): gonne, grembiuli, aste in mano, sacchi. Ogni funzione
restituisce un EXTRA per personaggio.disegna: (tela, v, g, posa) -> (profondita', ordine, disegno)."""
import numpy as np

from . import _libera as L
from ..pixel import segmento


def davanti(v, g):
    return max(v.prof(g["ginocchio_l"]), v.prof(g["ginocchio_r"]))


def gonna(rampe, tinta, lunga=11.0, largo=8.0, orlo=None, balza=None):
    """Una gonna (o una tunica lunga) che segue le gambe: `lunga` dal bacino in giu', `largo` mezza larghezza all'orlo."""
    def extra(tela, v, g, posa):
        def f():
            s = L.lato(v)
            a = v.xy(g["bacino"] + g["su"] * 2.5)
            c = (np.array(v.xy(g["caviglia_l"])) + np.array(v.xy(g["caviglia_r"]))) / 2
            y = min(a[1] + 2.5 + lunga, v.piedi - 0.5)
            m = a[0] * 0.55 + c[0] * 0.45
            w0, w1 = (5.2, largo) if not s else (3.8, largo * 0.78)
            o = posa.get("gonna") or 0                 # ondeggia
            pti = [(a[0] - w0, a[1]), (a[0] + w0, a[1]), (a[0] + w0 + 1.2, a[1] + 4), (m + w1 + o, y - 1), (m + w1 * 0.4 + o, y + 1), (m - w1 * 0.4 + o, y + 1), (m - w1 + o, y - 1), (a[0] - w0 - 1.2, a[1] + 4)]
            L.pezza(tela, pti, rampe[tinta], "gonna", uniti=("busto",))
            if orlo:
                segmento(tela, (m - w1 + 1.4 + o, y - 1.4), (m + w1 - 1.4 + o, y - 1.4), 1.0, 1.0, rampe[orlo], "gonna", uniti=("gonna",))
            if balza:
                for k in (-0.35, 0.3):
                    L.riga(tela, (a[0] + k * w0, a[1] + 4), (m + k * w1 * 1.2 + o, y - 3), 0.4, balza, "gonna")
        return (max(davanti(v, g) + 0.35, v.prof(g["bacino"]) + 0.5), 1.2, f)
    return extra


def grembiule(rampe, tinta, lungo=9.0, largo=4.6, su=8.0, macchie=()):
    def extra(tela, v, g, posa):
        avanti = np.cross(g["su"], g["destra"])
        s = L.lato(v)

        def f():
            if v.dir == "up":                          # da dietro solo il laccio
                a = v.xy(g["bacino"] + g["su"] * 2)
                L.riga(tela, (a[0] - 5, a[1]), (a[0] + 5, a[1]), 0.8, "tan", "laccio")
                return
            a, b = v.xy(g["bacino"] + g["su"] * su + avanti * 3), v.xy(g["bacino"] + avanti * 3)
            w = largo if not s else largo * 0.5
            c = (b[0] + s * 1.0, min(b[1] + lungo, v.piedi - 2))
            L.pezza(tela, [(a[0] - w * 0.75, a[1]), (a[0] + w * 0.75, a[1]), (b[0] + w, b[1]), (c[0] + w * 1.1, c[1]), (c[0] - w * 1.1, c[1]), (b[0] - w, b[1])], rampe[tinta], "grembiule", uniti=("busto",))
            for dx, dy, col in macchie:
                L.riga(tela, (b[0] + dx * w, b[1] + dy), (b[0] + dx * w + 0.6, b[1] + dy), 0.7, col, "grembiule")
        return (max(davanti(v, g) + 0.5, v.prof(g["bacino"]) + 2.6), 1.4, f)
    return extra


def verso(av=0.0, la=0.0):
    """La direzione di un'asta: `av` gradi in avanti, `la` gradi verso la sua destra; 0,0 = dritta in su."""
    a, b = np.radians(av), np.radians(la)
    return np.array([np.sin(b), np.sin(a) * np.cos(b), np.cos(a) * np.cos(b)])


def dentro(tela, p, m=4):
    return (min(max(p[0], m), tela.w - 1 - m), min(max(p[1], m), tela.h - 1 - m))
