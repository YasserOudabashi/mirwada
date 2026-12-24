"""Aiuti per le figure senza scheletro (US-8C23..27): uccelli, ombre, melme, carte, porte. La figura si disegna intera in
`disegna(tela, v, g, posa)` coi parametri della posa; qui ci sono lo scheletro vuoto, i poligoni a tre toni e i pezzi che
servono a molte (occhi, piume, gocce, il lampo del segnale)."""
import numpy as np
from PIL import Image, ImageDraw

from ..pixel import Rampa, colore, segmento

INK = colore("ink")


class Libera:
    def giunture(self, posa):
        return {}


def lato(v):
    return {"left": -1, "right": 1}.get(v.dir, 0)


def _maschera(tela, punti):
    im = Image.new("L", (tela.w * tela.k, tela.h * tela.k), 0)
    ImageDraw.Draw(im).polygon([(float(x) * tela.k, float(y) * tela.k) for x, y in punti], fill=255)
    return np.asarray(im) > 0


def pezza(tela, punti, rampa, nome, uniti=(), separa=True, luce=0.33, buio=0.72):
    """Un poligono pieno a tre toni: chiaro in alto a sinistra, scuro in basso a destra."""
    mask = _maschera(tela, punti)
    if not mask.any():
        return
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    Y, X = np.mgrid[0:tela.h * tela.k, 0:tela.w * tela.k]
    t = 0.6 * (X - x0) / max(x1 - x0, 1) + 0.4 * (Y - y0) / max(y1 - y0, 1)
    col = np.zeros((*Y.shape, 3), np.uint8)
    col[:] = rampa.toni[1]
    col[t < luce] = rampa.toni[2]
    col[t > buio] = rampa.toni[0]
    tela.metti(mask, col, nome, uniti=uniti, separa=separa)


def buco(tela, punti):
    tela.a[_maschera(tela, punti)] = False


def punto(tela, x, y, r, rampa, nome, fisso=None, separa=True, uniti=()):
    segmento(tela, (x, y), (x, y), r, r, rampa, nome, separa=separa, uniti=uniti, colore_fisso=colore(fisso) if fisso else None)


def riga(tela, a, b, r, col, nome, separa=False, r2=None):
    segmento(tela, a, b, r, r if r2 is None else r2, None, nome, separa=separa, colore_fisso=colore(col))


def lampo(tela, x, y, nome="lampo", s=1.0):
    """Il segnale: due raggi a croce sull'occhio."""
    for dx, dy in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        riga(tela, (x, y), (x + dx * s, y + dy * s), 0.6, "yellow", nome, r2=0.3)
    riga(tela, (x, y), (x, y), 0.9, "white", nome)


def gocce(tela, x, y, k, rampa, nome="gocce", n=6):
    """Schizzi attorno a un colpo preso (`k` 0..2)."""
    for i in range(n if k else 0):
        a = i * 2 * np.pi / n + 0.4
        r = 3 + 5 * k
        punto(tela, x + np.cos(a) * r, y + np.sin(a) * r * 0.7, 1.2 - 0.2 * (i % 2), rampa, f"{nome}{i}", separa=False)
