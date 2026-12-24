"""Le case dei personaggi (US-8C14): una per ognuno, presa da `lore.npc.<id>.casa`; si capisce di chi sono dalla forma, non solo
dal colore. Stessa grana e stessa vista degli altri edifici (edifici.py: 64 px per casella, tetto dall'alto e facciata davanti),
con pezzi piu' ricchi: tetti a capanna o curvi, gronda che fa ombra, finestre accese, e la roba di chi ci abita."""
import numpy as np

from .edifici import Disegno
from .figure import _libera as L
from .pixel import Rampa, colore, segmento

# il tono piu' scuro di ogni colore della palette: le ombre restano in palette
SCURO = {"white": "grey_l", "grey_l": "grey", "grey": "slate", "slate": "slate_d", "slate_d": "navy", "navy": "ink", "cream": "tan", "tan": "brown", "brown": "brown_d", "brown_d": "brown_dd",
         "brown_dd": "ink", "rust": "red_d", "red": "red_d", "red_d": "brown_dd", "pink": "red", "orange": "rust", "orange_d": "brown_d", "amber": "orange_d", "yellow": "amber", "green": "green_m",
         "green_m": "green_d", "green_d": "teal_d", "teal_d": "navy", "blue": "blue_d", "blue_d": "navy", "cyan": "blue", "purple": "purple_d", "purple_d": "navy", "skin_l": "skin_m", "skin_m": "brown"}

K = {
    "coppi": Rampa("brown_dd", "red_d", "rust"), "coppi_s": Rampa("ink", "brown_dd", "red_d"), "ardesia": Rampa("slate_d", "slate", "grey"), "ardesia_s": Rampa("navy", "slate_d", "slate"),
    "legno": Rampa("brown_dd", "brown_d", "brown"), "legno_c": Rampa("brown_d", "brown", "tan"), "legno_s": Rampa("ink", "brown_dd", "brown_d"), "grigio": Rampa("slate_d", "slate", "grey"),
    "calce": Rampa("tan", "cream", "white"), "pietra": Rampa("slate_d", "slate", "grey"), "pietra_c": Rampa("slate", "grey", "grey_l"), "cotto": Rampa("red_d", "rust", "orange_d"), "mattone": Rampa("brown_dd", "red_d", "rust"),
    "verde": Rampa("teal_d", "green_d", "green_m"), "erba": Rampa("green_d", "green_m", "green"), "blu": Rampa("navy", "blue_d", "blue"), "azzurro": Rampa("blue_d", "blue", "cyan"), "viola": Rampa("navy", "purple_d", "purple"),
    "rosso": Rampa("red_d", "red", "pink"), "ottone": Rampa("orange_d", "amber", "yellow"), "rame": Rampa("brown_d", "orange_d", "amber"), "ferro": Rampa("slate_d", "slate", "grey_l"), "carta": Rampa("tan", "cream", "white"),
    "terra": Rampa("ink", "brown_dd", "brown_d"), "terra_c": Rampa("brown_dd", "brown_d", "brown"), "tela": Rampa("tan", "cream", "white"), "vetro": Rampa("navy", "blue_d", "blue"), "luce": Rampa("orange", "yellow", "white"),
    "fumo": Rampa("grey", "grey_l", "white"), "fumo_v": Rampa("purple_d", "purple", "pink"), "bianco": Rampa("grey", "grey_l", "white"), "brace": Rampa("red_d", "orange", "yellow"), "acqua": Rampa("navy", "blue_d", "blue"),
    "foglia": Rampa("green_d", "green_m", "green"), "nero": Rampa("ink", "navy", "slate_d"),
}


class Casa(Disegno):
    def __init__(self, larg, prof, muro, sopra=40, seme=1):
        super().__init__(larg, prof, muro, sopra=sopra, margine=26, seme=seme)
        self.Y, self.X = np.mgrid[0:self.h, 0:self.w]
        self.caso = np.random.RandomState(seme + 77).rand(97, 97)
        self.cx = (self.x0 + self.x1) // 2

    # --- maschere e tessiture ---------------------------------------------------------------------------------------
    def poli(self, *pts):
        return L._maschera(self.t, pts)

    def ell(self, cx, cy, rx, ry):
        return ((self.X + 0.5 - cx) / rx) ** 2 + ((self.Y + 0.5 - cy) / ry) ** 2 <= 1

    def qua(self, x, y, w, h):
        return (self.X >= x) & (self.X < x + w) & (self.Y >= y) & (self.Y < y + h)

    def _dado(self, i, j):
        return self.caso[np.asarray(j, int) % 97, np.asarray(i, int) % 97]

    def posa(self, mask, col, gruppo, separa=True, uniti=()):
        self.t.metti(mask, col, gruppo, separa=separa, uniti=uniti)

    def _tre(self, r, scuro, chiaro):
        c = np.zeros((self.h, self.w, 3), np.uint8)
        c[:] = r.toni[1]
        c[chiaro] = r.toni[2]
        c[scuro] = r.toni[0]
        return c

    def tegole_m(self, mask, r, gruppo, passo=10, fila=8, storto=0.0, varia=0.14, **k):
        """Coppi tondi a file sfalsate, col bordo basso ad arco; qualche tegola piu' chiara o piu' scura."""
        Y = self.Y + (self.X - self.cx) * storto
        Y = np.floor(Y).astype(int)
        j, yy = Y // fila, Y % fila
        X = self.X + (j % 2) * (passo // 2)
        i, xx = X // passo, X % passo
        cur = np.abs(xx - passo / 2 + 0.5)
        orlo = fila - 2 - (cur > passo / 2 - 2.0) * 2
        v = self._dado(i, j)
        chiaro = (yy <= 2) & (xx < passo * 0.55) & (cur < passo / 2 - 1) | (v > 1 - varia) & (yy < orlo)
        scuro = (yy >= orlo) | (v < varia * 0.7) & (yy > 1)
        self.posa(mask, self._tre(r, scuro, chiaro), gruppo, **k)

    def scandole(self, mask, r, gruppo, passo=9, fila=11, **k):
        """Assicelle di legno sfalsate, ognuna del suo tono e un po' piu' lunga o piu' corta."""
        j = self.Y // fila
        X = self.X + (j * 5) % passo
        i = X // passo
        v = self._dado(i, j)
        yy = self.Y % fila
        scuro = (X % passo == 0) | (yy >= fila - 1 - (v * 3).astype(int)) | (v < 0.16)
        self.posa(mask, self._tre(r, scuro, (v > 0.66) & (yy < fila - 3)), gruppo, **k)

    def assi(self, mask, r, gruppo, largo=10, vert=True, nodi=True, **k):
        A, B = (self.X, self.Y) if vert else (self.Y, self.X)
        i = A // largo
        v = self._dado(i, B // 47)
        vena = (self._dado(i * 7 + A % largo, B // 9) > 0.86) & (A % largo > 1)
        scuro = (A % largo == 0) | vena | ((B % 47 == 0) & (v > 0.4))
        self.posa(mask, self._tre(r, scuro, (A % largo == 1) | ((v > 0.72) & ~vena)), gruppo, **k)

    def muro(self, mask, r, gruppo, bw=16, bh=9, varia=0.24, **k):
        """Conci o mattoni sfalsati; `varia` quanti sono piu' chiari o piu' scuri."""
        j = self.Y // bh
        X = self.X + (j % 2) * (bw // 2)
        i = X // bw
        v = self._dado(i, j)
        malta = (self.Y % bh == 0) | (X % bw == 0)
        self.posa(mask, self._tre(r, malta | (v < varia * 0.5), (self.Y % bh == 1) & (X % bw > 1) | (v > 1 - varia)), gruppo, **k)

    def intonaco(self, mask, r, gruppo, **k):
        """Intonaco steso a mano: macchie larghe, qualche graffio."""
        v = self._dado(self.X // 13 + self.Y // 29, self.Y // 9)
        g = self._dado(self.X // 3, self.Y)
        self.posa(mask, self._tre(r, (g < 0.02) | (v < 0.06), v > 0.82), gruppo, **k)

    def paglia(self, mask, r, gruppo, strato=17, **k):
        o = (self._dado(self.X // 2, self.Y // strato) * 7).astype(int)
        yy = (self.Y + o) % strato
        g = self._dado(self.X, self.Y // 5)
        self.posa(mask, self._tre(r, (yy >= strato - 3) | (g < 0.14), (yy < 6) & (g > 0.45)), gruppo, **k)

    def erba(self, mask, r, gruppo, **k):
        g, v = self._dado(self.X, self.Y // 3), self._dado(self.X // 9, self.Y // 7)
        self.posa(mask, self._tre(r, (g < 0.2) | (v < 0.14), (g > 0.78) | (v > 0.86)), gruppo, **k)

    def ombra(self, mask):
        """Scurisce di un tono, restando in palette, quello che c'e' gia'."""
        q = mask & self.t.a
        for a, b in SCURO.items():
            s = q & (self.t.col == colore(a)).all(-1)
            self._cambi = getattr(self, "_cambi", [])
            self._cambi.append((s, b))
        for s, b in self._cambi:
            self.t.col[s] = colore(b)
        self._cambi = []

    # --- tetti --------------------------------------------------------------------------------------------------------
    def tetto_piano(self, tx, r, rs, sporge=6, colmo=None, stretto=0, nome="tetto", **k):
        """Due falde col colmo da est a ovest: quella dietro piu' scura, la gronda sporge e fa ombra sul muro."""
        ty, gy, a, b = self.tetto_y, self.gronda_y + 4, self.x0 - sporge, self.x1 + sporge
        c = colmo or ty + (gy - ty) // 3
        tx(self.poli((a + stretto + 5, ty), (b - stretto - 5, ty), (b - stretto, c), (a + stretto, c)), rs, nome + "_n", **k)
        tx(self.poli((a + stretto, c), (b - stretto, c), (b, gy), (a, gy)), r, nome + "_s", uniti=(nome + "_n",), **k)
        segmento(self.t, (a + stretto, c), (b - stretto, c), 2.6, 2.6, r, nome + "_c", tappi=False)
        self.rett(a, gy - 1, b - a, 3, r.toni[0], nome + "_g", separa=True)
        self.ombra(self.qua(self.x0, gy + 2, self.x1 - self.x0, 7))
        return c

    def tetto_capanna(self, tx, r, rs, cima, sporge=8, nome="tetto", cx=None, x0=None, x1=None, gy=None, **k):
        """Il colmo va da nord a sud: davanti si vede il timpano. `cima` = quanto la punta sta sopra la gronda."""
        cx, x0, x1 = cx or self.cx, self.x0 if x0 is None else x0, self.x1 if x1 is None else x1
        gy = gy or self.gronda_y
        ay = gy - cima
        lung = max(self.gronda_y - self.tetto_y - cima // 2, 24)
        s = cima / (cx - x0)
        a, b = x0 - sporge, x1 + sporge
        ya = gy + int(sporge * s)
        tx(self.poli((cx, ay - lung), (cx, ay), (a, ya), (a, ya - lung)), r, nome + "_o", storto=0.0, **k) if tx == self.tegole_m else tx(self.poli((cx, ay - lung), (cx, ay), (a, ya), (a, ya - lung)), r, nome + "_o", **k)
        tx(self.poli((cx, ay - lung), (cx, ay), (b, ya), (b, ya - lung)), rs, nome + "_e", **k)
        segmento(self.t, (cx, ay - lung), (cx, ay), 2.6, 2.6, r, nome + "_c", tappi=False)
        for q in (a, b):                               # la tavola di gronda davanti
            segmento(self.t, (cx, ay), (q, ya), 2.6, 2.6, K["legno_c"], nome + "_t", uniti=(nome + "_t",))
        return ay

    def timpano(self, cima, **k):
        return self.poli((self.x0, self.terra_y), (self.x0, self.gronda_y), (self.cx, self.gronda_y - cima), (self.x1, self.gronda_y), (self.x1, self.terra_y))

    @property
    def accese(self):
        """Le finestre e le lanterne accese disegnate finora: [(x, y, gruppo, i pixel della luce)]."""
        return self.__dict__.setdefault("_accese", [])

    def fine(self):
        im = super().fine()
        # fa luce solo la fonte che si vede: una lanterna coperta da una colonna o da un panno no (nota dell'utente)
        im.info["accese"] = [(x, y) for x, y, n, m in self.accese if (self.t.grp[m] == self.t.gid(n)).mean() > 0.6]
        return im

    # --- aperture -----------------------------------------------------------------------------------------------------
    def fin(self, x, y, w, h, luce=None, telaio=None, ante=None, arco=False, fiori=None, nome=None, croce=True):
        """Una finestra (x, y in alto a sinistra): vetro buio col riflesso o acceso, telaio, scuri, davanzale, fiori."""
        n = nome or f"fin{x}_{y}"
        te = telaio or K["legno"]
        m = self.qua(x, y + (w // 2 if arco else 0), w, h - (w // 2 if arco else 0))
        c = self.qua(x - 2, y - 2 + (w // 2 if arco else 0), w + 4, h + 4 - (w // 2 if arco else 0))
        if arco:
            m |= self.ell(x + w / 2, y + w // 2, w / 2, w / 2)
            c |= self.ell(x + w / 2, y + w // 2, w / 2 + 2, w / 2 + 2)
        self.posa(c, self._tre(te, self.Y > y + h, self.X < x), n)
        v = K["luce"] if luce else K["vetro"]
        d = (self.X - x) + (self.Y - y)
        if luce:
            col = self._tre(Rampa("orange_d", "amber", "yellow"), (self.Y > y + h - 3), (self.Y < y + h * 0.6) & (np.abs(self.X - x - w / 2) < w * 0.36))
        else:
            col = self._tre(v, self.Y < y + 3, (d % 17 < 3) & (self.Y > y + 3))
        self.posa(m, col, n, separa=False)
        if luce:                                       # di notte fa luce davvero (mondo.json sprite "luci")
            self.accese.append((float(x + w / 2), float(y + h / 2), n, m))
        if croce:
            self.posa(m & ((self.X == x + w // 2) | (self.Y == y + h // 2)), self._tre(te, m, ~m), n, separa=False)
        if ante:
            for q, e in ((x - 2 - w // 2, -1), (x + w + 2, 1)):
                a = self.qua(q, y - 1, w // 2, h + 2)
                self.posa(a, self._tre(ante, (self.Y % 4 == 0) | (self.X == q + w // 2 - 1), self.X == q), f"{n}a{e}")
        self.rett(x - 4, y + h + 2, w + 8, 3, te.toni[2], n + "d", separa=True)
        if fiori:
            for i in range(0, w + 6, 4):
                L.punto(self.t, x - 2 + i, y + h, 2.4, K["foglia"], n + "f", uniti=(n + "f",))
            for i, q in enumerate(range(0, w + 6, 5)):
                L.punto(self.t, x - 1 + q, y + h - 2 - i % 2, 1.4, None, n + "f", fiori[i % len(fiori)], separa=False)

    def uscio(self, cx, w, h, r=None, arco=True, cornice=None, terra=None, gradino=True, buio=False, nome="uscio", assi=6):
        """La porta: cornice, battente di assi (o vano `buio` aperto), maniglia, gradino."""
        r, cor = r or K["legno"], cornice or K["pietra_c"]
        b = terra or self.terra_y
        q = w / 2
        def forma(g):
            m = self.qua(int(cx - q - g), int(b - h + (q if arco else -g)), int(w + 2 * g), int(h - (q if arco else -g)))
            return m | (self.ell(cx, b - h + q, q + g, q + g) if arco else m)
        f = forma(4) & (self.Y < b)
        self.posa(f, self._tre(cor, (self.X > cx + q) | ((self.X + self.Y) % 9 == 0), self.X < cx - q - 1), nome + "_c")
        m = forma(0) & (self.Y < b)
        if buio:
            self.posa(m, self._tre(Rampa("ink", "brown_dd", "brown_d"), self.Y < b - h * 0.5, self.Y > b - 4), nome)
        else:
            k = (self.X - int(cx - q)) % assi
            self.posa(m, self._tre(r, k == 0, k == 1), nome)
            for y in (b - h * 0.24, b - h * 0.66):
                self.rett(int(cx - q), int(y), int(w), 2, colore("slate_d"), nome, separa=False)
            L.punto(self.t, cx + q - 4, b - h * 0.42, 1.8, K["ottone"], nome + "_m")
        if gradino:
            self.rett(int(cx - q - 7), b - 4, int(w + 14), 5, cor.toni[2], nome + "_g", separa=True)
            self.rett(int(cx - q - 7), b, int(w + 14), 2, cor.toni[0], nome + "_g", separa=False)
        return m

    # --- roba -----------------------------------------------------------------------------------------------------------
    def lanterna(self, x, y, s=1.0, catena=0, nome=None, acceso=True):
        n = nome or f"lan{x}_{y}"
        if acceso:
            self.accese.append((float(x), float(y), n, self.ell(x, y, 3 * s, 4 * s)))
        if catena:
            L.riga(self.t, (x, y - 5 * s - catena), (x, y - 5 * s), 0.6, "ink", n)
        if acceso:                                     # alone a puntini
            a = self.ell(x, y, 13 * s, 13 * s) & ((self.X + self.Y) % 4 == 0) & (self.X % 2 == 0)
            self.t.col[a & self.t.a] = colore("yellow")
        segmento(self.t, (x, y - 2 * s), (x, y + 2.5 * s), 3.4 * s, 3.0 * s, K["luce"] if acceso else K["vetro"], n)
        self.rett(int(x - 4 * s), int(y - 6 * s), int(8 * s) + 1, max(int(2 * s), 1), colore("slate_d"), n + "t", separa=True)
        self.rett(int(x - 3 * s), int(y + 5 * s), int(6 * s) + 1, max(int(2 * s), 1), colore("slate_d"), n + "b", separa=True)
        if s > 0.8:
            L.riga(self.t, (x, y - 4 * s), (x, y + 4 * s), 0.4, "orange_d", n)

    def barile(self, x, y, s=1.0, r=None, nome=None):
        n = nome or f"bar{x}_{y}"
        r = r or K["legno_c"]
        segmento(self.t, (x, y - 20 * s), (x, y - 3 * s), 8 * s, 8 * s, r, n, tappi=False)
        segmento(self.t, (x, y - 11 * s), (x, y - 11 * s), 9 * s, 9 * s, r, n, uniti=(n,))
        for h in (18, 5):
            self.rett(int(x - 8 * s), int(y - h * s), int(16 * s), 2, colore("slate_d"), n, separa=False)

    def cassa(self, x, y, w, h, r=None, nome=None):
        n = nome or f"cas{x}_{y}"
        r = r or K["legno_c"]
        self.assi(self.qua(x, y - h, w, h), r, n, largo=7, vert=False)
        for q in (x, x + w - 3):
            self.rett(q, y - h, 3, h, r.toni[0], n, separa=False)
        L.riga(self.t, (x + 3, y - 2), (x + w - 3, y - h + 2), 1.0, "brown_d", n)

    def camino(self, x, y, w, h, r=None, fumo="fumo", sbuffi=3, nome="camino"):
        r = r or K["mattone"]
        self.muro(self.qua(x, y - h, w, h), r, nome, bw=10, bh=5)
        self.ombra(self.qua(x + w - w // 3, y - h, w // 3, h))
        self.rett(x - 3, y - h - 4, w + 6, 6, r.toni[2], nome + "_c", separa=True)
        for i in range(sbuffi if fumo else 0):
            L.punto(self.t, x + w / 2 + 2 + i * 5 + (i % 2) * 2, y - h - 10 - i * 9, 4 + i * 1.7, K[fumo], f"{nome}f{i}")

    def vaso(self, x, y, r, s=1.0, pianta=True, nome=None):
        n = nome or f"vas{x}_{y}"
        L.pezza(self.t, [(x - 5 * s, y - 9 * s), (x + 5 * s, y - 9 * s), (x + 3.5 * s, y), (x - 3.5 * s, y)], r, n)
        if pianta:
            for i in range(5):
                a = np.pi * (0.1 + 0.2 * i)
                segmento(self.t, (x, y - 9 * s), (x + np.cos(a) * 7 * s, y - 9 * s - np.sin(a) * 9 * s), 1.6 * s, 0.7, K["foglia"], n + "p", uniti=(n + "p",))

    def scala(self, x, y, x2, y2, larga=9, passo=8, r=None, nome="scala"):
        r = r or K["legno_c"]
        d = np.array([x2 - x, y2 - y], float)
        lung = np.linalg.norm(d)
        d /= lung
        for e in (0, larga):
            segmento(self.t, (x + e, y), (x2 + e, y2), 1.5, 1.4, r, f"{nome}{e}")
        for i in range(1, int(lung // passo)):
            q = np.array([x, y]) + d * i * passo
            segmento(self.t, tuple(q), (q[0] + larga, q[1]), 1.1, 1.1, r, nome + "p", uniti=(f"{nome}0", f"{nome}{larga}"))

    def foto(self, forma, x, y, mappa, gruppo, k=2, separa=True):
        """Un disegnino a lettere, a `k` pixel per punto."""
        h, w = len(forma), max(len(r) for r in forma)
        m = np.zeros((self.h, self.w), bool)
        c = np.zeros((self.h, self.w, 3), np.uint8)
        for j, riga in enumerate(forma):
            for i, ch in enumerate(riga):
                if ch != ".":
                    m[y + j * k:y + (j + 1) * k, x + i * k:x + (i + 1) * k] = True
                    c[y + j * k:y + (j + 1) * k, x + i * k:x + (i + 1) * k] = colore(mappa[ch])
        self.posa(m, c, gruppo, separa=separa)


def mirco():
    """La casa di Mirco Lanterna: stretta, in piazza, coi lampioni di scorta appesi fuori, sempre accesi. Timpano ripido, sei
    lanterne tutte diverse sui bracci di ferro, la scala a pioli appoggiata al muro, il suo lampione accanto alla porta; in
    alto la cameretta con le tende tirate e una sola finestra che non accende mai."""
    d = Casa(2, 2, muro=150, sopra=46, seme=301)
    cima = 62
    d.tetto_capanna(d.tegole_m, K["ardesia"], K["ardesia_s"], cima)
    d.intonaco(d.timpano(cima - 1), K["calce"], "muro", uniti=("tetto_t",))
    for q in (d.x0 - 8, d.x1 + 8):                     # la tavola di gronda davanti al muro
        segmento(d.t, (d.cx, d.gronda_y - cima), (q, d.gronda_y + 8 * cima // 64), 2.6, 2.6, K["legno_c"], "gronda", uniti=("gronda",))
    d.muro(d.qua(d.x0, d.terra_y - 46, 128, 46), K["pietra"], "zoccolo", bw=18, bh=11, uniti=("muro",))
    d.ombra(d.poli((d.x0, d.gronda_y + 12), (d.cx, d.gronda_y - cima + 16), (d.x1, d.gronda_y + 12), (d.x1, d.gronda_y), (d.cx, d.gronda_y - cima), (d.x0, d.gronda_y)))
    for x in (d.x0, d.x1 - 6):
        d.rett(x, d.gronda_y + 4, 6, 100, K["verde"].toni[1], f"trave{x}", separa=True)
    d.rett(d.x0, d.gronda_y + 6, 128, 6, K["verde"].toni[1], "trave", separa=True)
    d.rett(d.x0, d.gronda_y + 60, 128, 6, K["verde"].toni[1], "trave2", separa=True)
    d.fin(d.cx - 9, d.gronda_y - 30, 18, 24, arco=True, telaio=K["verde"])                         # la cameretta, spenta
    d.posa(d.qua(d.cx - 9, d.gronda_y - 24, 7, 18) | d.qua(d.cx + 2, d.gronda_y - 24, 7, 18), d._tre(K["azzurro"], d.X % 3 == 0, d.X % 3 == 1), "tende", separa=False)
    d.fin(d.x0 + 22, d.gronda_y + 22, 20, 26, luce=1, telaio=K["verde"], ante=K["verde"])
    d.fin(d.x1 - 42, d.gronda_y + 22, 20, 26, luce=1, telaio=K["verde"], ante=K["verde"])
    d.uscio(d.cx + 14, 30, 56, r=K["verde"], arco=True)
    d.scala(d.x0 + 12, d.terra_y, d.x0 + 22, d.gronda_y - 6, larga=12)
    for i, (x, y, s) in enumerate(((d.x0 - 6, d.gronda_y + 34, 1.0), (d.x1 + 6, d.gronda_y + 30, 1.1), (d.cx, d.gronda_y + 30, 0.9), (d.x1 + 7, d.gronda_y + 78, 0.85), (d.cx + 14, d.terra_y - 72, 1.0), (d.x0 - 7, d.gronda_y + 76, 0.8))):
        m = d.cx if abs(x - d.cx) < 20 else (d.x0 if x < d.cx else d.x1)
        if m != d.cx:
            segmento(d.t, (m, y - 14), (x, y - 14), 1.2, 1.0, K["nero"], f"braccio{i}")
        d.lanterna(x, y, s, catena=7, nome=f"lampione{i}")
    x = d.x1 + 4                                       # il suo lampione
    segmento(d.t, (x, d.terra_y), (x, d.terra_y - 46), 2.0, 1.4, K["nero"], "palo")
    segmento(d.t, (x - 4, d.terra_y), (x + 4, d.terra_y), 2.6, 2.6, K["nero"], "piede_l")
    d.lanterna(x, d.terra_y - 52, 1.2, nome="lampione_g")
    return d.fine()


def sidon():
    """La casa di Sidon Trebisonda: una bottega su palafitte coi vasi colorati in finestra. Palafitta di legno, muri turchesi, una
    cupola viola a spicchi col puntale d'oro, due finestre ad arco piene di vasi illuminati, la tenda a frange; sul pontile una
    sedia vuota che guarda il mare, e una campanella."""
    d = Casa(3, 2, muro=118, sopra=70, seme=302)
    b = d.terra_y - 24                                 # il pavimento sui pali
    for i in range(6):
        segmento(d.t, (d.x0 + 6 + i * 36, b), (d.x0 + 6 + i * 36, d.terra_y - 5), 3.6, 3.6, K["legno"], f"palo{i}", tappi=False)
    d.tetto_piano(d.tegole_m, K["azzurro"], K["blu"], colmo=d.tetto_y + 34)
    d.intonaco(d.qua(d.x0, d.gronda_y + 6, 192, b - d.gronda_y - 6), Rampa("teal_d", "blue", "cyan"), "muro")
    d.ombra(d.qua(d.x0, d.gronda_y + 6, 192, 8))
    cx, cy = d.cx, d.gronda_y - 18                      # la cupola a spicchi
    cup = d.poli(*[(cx + np.cos(a) * 50 * (1 - 0.18 * np.sin(a) ** 6), cy - np.sin(a) * 74 * (1 if np.sin(a) < 0.93 else 1.08)) for a in np.linspace(0, np.pi, 40)], (cx - 50, cy + 10), (cx + 50, cy + 10))
    u = (d.X - cx) / np.maximum(50 * np.sqrt(np.clip(1 - ((cy - d.Y) / 78.0) ** 2, 0.02, 1)), 1)
    sp = np.floor((u + 1) * 4).astype(int)
    tinte = [K["viola"], Rampa("purple_d", "purple", "pink")]
    col = np.where((sp % 2 == 0)[..., None], d._tre(tinte[0], u > 0.6, u < -0.55), d._tre(tinte[1], u > 0.6, u < -0.3))
    d.posa(cup, col.astype(np.uint8), "cupola")
    d.rett(cx - 54, cy + 6, 108, 7, K["ottone"].toni[1], "fascia", separa=True)
    for i in range(9):
        L.punto(d.t, cx - 48 + i * 12, cy + 15, 2.4, K["ottone"], f"pendente{i}")
    segmento(d.t, (cx, cy - 78), (cx, cy - 92), 3.0, 0.8, K["ottone"], "puntale")
    L.punto(d.t, cx, cy - 82, 4.0, K["ottone"], "puntale", uniti=("puntale",))
    for k, fx in enumerate((d.x0 + 16, d.x1 - 60)):     # le finestre dei vasi
        d.fin(fx, d.gronda_y + 26, 44, 48, luce=1, arco=True, telaio=K["ottone"], croce=False, nome=f"vetrina{k}")
        d.rett(fx, d.gronda_y + 54, 44, 2, colore("brown_d"), f"mensola{k}", separa=False)
        for i in range(8):
            r = K[("rosso", "azzurro", "erba", "viola", "ottone", "cotto", "blu", "fumo_v")[(i * 3 + k) % 8]]
            vx, vy = fx + 6 + (i % 4) * 11, d.gronda_y + (54 if i < 4 else 74)
            L.punto(d.t, vx, vy - 4.4, 3.9, r, f"vaso{k}{i}")
            segmento(d.t, (vx, vy - 8), (vx, vy - 11), 1.7, 2.2, r, f"vaso{k}{i}", uniti=(f"vaso{k}{i}",))
    d.uscio(d.cx, 32, 62, r=K["viola"], arco=True, cornice=K["ottone"], terra=b)
    for i in range(10):                                # la tenda a frange
        x = d.cx - 34 + i * 7
        L.pezza(d.t, [(x, d.gronda_y + 10), (x + 7, d.gronda_y + 10), (x + 7, d.gronda_y + 23), (x + 3.5, d.gronda_y + 28), (x, d.gronda_y + 23)], K["rosso"] if i % 2 else K["calce"], f"tenda{i}")
    d.assi(d.qua(d.x0 - 14, b, 222, 9), K["legno_c"], "pontile", largo=12)
    for i in range(3):                                 # la scaletta dal pontile alla banchina
        d.rett(d.cx - 20 - i * 2, b + 8 + i * 6, 40 + i * 4, 6, K["legno_c"].toni[1 + i % 2], f"scalino{i}", separa=True)
    x, y = d.x1 + 4, b                                 # la sedia che guarda il mare
    for e in (-6, 5):
        segmento(d.t, (x + e, y - 1), (x + e, y - 13), 1.2, 1.2, K["legno"], f"gamba{e}")
    segmento(d.t, (x - 7, y - 13), (x + 6, y - 13), 2.0, 2.0, K["cotto"], "seduta")
    segmento(d.t, (x - 7, y - 13), (x - 9, y - 32), 1.6, 1.6, K["legno"], "schienale")
    d.lanterna(d.x0 - 4, d.gronda_y + 34, 1.0, catena=8, nome="lanterna")
    return d.fine()


def ottavia():
    """La casa di Ottavia Pergami: una casa di libri, letteralmente; i ripiani reggono il tetto. Il tetto e' un librone aperto a
    faccia in giu', con la costola per colmo e le pagine che sporgono dalla gronda; la facciata e' uno scaffale, i pilastri sono
    pile di volumi, la porta e' una copertina con la serratura, e un segnalibro rosso pende dal tetto."""
    d = Casa(3, 2, muro=136, sopra=40, seme=303)
    cima = 44
    lung = 84
    ay, a, b, ya = d.gronda_y - cima, d.x0 - 12, d.x1 + 12, d.gronda_y + 6
    for i, (dx, dy) in enumerate(((0, 8), (0, 4), (0, 0))):     # le pagine sotto la copertina
        for e, q in ((-1, a + 6), (1, b - 6)):
            m = d.poli((d.cx, ay + dy), (q, ya + dy), (q, ya + dy + 7), (d.cx, ay + dy + 7))
            d.posa(m, d._tre(K["carta"], (d.Y + (d.X - d.cx) * e * 0) % 3 == 0, d.X % 7 == 0), "pagine", uniti=("pagine",))
    for e, q, r in ((-1, a, K["rosso"]), (1, b, Rampa("brown_dd", "red_d", "red"))):
        m = d.poli((d.cx, ay - lung), (d.cx, ay), (q, ya), (q, ya - lung))
        bordo = m & ~d.poli((d.cx - e * -7, ay - lung + 7 + 2), (d.cx + e * 7, ay - 6), (q - e * 8, ya - 9), (q - e * 8, ya - lung + 7))
        d.posa(m, d._tre(r, (d._dado(d.X // 3, d.Y // 3) < 0.06), d._dado(d.X // 5, d.Y // 2) > 0.94), f"copertina{e}")
        interno = d.poli((d.cx + e * 12, ay - lung + 14), (d.cx + e * 12, ay - 8), (q - e * 10, ya - 14), (q - e * 10, ya - lung + 10)) & ~d.poli((d.cx + e * 15, ay - lung + 18), (d.cx + e * 15, ay - 10), (q - e * 13, ya - 18), (q - e * 13, ya - lung + 14))
        d.posa(interno, d._tre(K["ottone"], d.Y % 9 == 0, d.Y % 9 == 4), f"copertina{e}", separa=False)
        L.pezza(d.t, [((d.cx + q) / 2, (ay + ya) / 2 - lung / 2 - 12), ((d.cx + q) / 2 + 10, (ay + ya) / 2 - lung / 2), ((d.cx + q) / 2, (ay + ya) / 2 - lung / 2 + 12), ((d.cx + q) / 2 - 10, (ay + ya) / 2 - lung / 2)], K["ottone"], f"rombo{e}")
    segmento(d.t, (d.cx, ay - lung), (d.cx, ay + 2), 7, 7, K["mattone"], "costola", tappi=False)
    for i in range(4):
        d.rett(d.cx - 7, ay - lung + 12 + i * 20, 14, 3, colore("amber"), f"nervo{i}", separa=False)
    fac = d.poli((d.x0, d.terra_y), (d.x0, d.gronda_y + 12), (d.cx, ay + 18), (d.x1, d.gronda_y + 12), (d.x1, d.terra_y))
    prima = d.t.a.copy()
    d.assi(fac, K["legno_s"], "muro", largo=12)
    tinte = ("rosso", "blu", "verde", "viola", "cotto", "ottone", "azzurro", "calce", "legno_c", "mattone", "erba")
    for r_, y in enumerate(range(d.gronda_y + 8, d.terra_y - 28, 29)):      # i ripiani pieni
        x = d.x0 + 20
        i = 0
        while x < d.x1 - 24:
            w = 5 + int(d.caso[r_, i % 97] * 5)
            h = 17 + int(d.caso[r_ + 9, i % 97] * 7)
            tin = K[tinte[int(d.caso[r_ + 31, i % 97] * 11)]]
            q = d.qua(x, y + 25 - h, w, h) & fac & (d.Y > ay + 24 + np.abs(d.X - d.cx) * cima / 96)
            if d.caso[r_ + 50, i % 97] > 0.12:
                d.posa(q, d._tre(tin, (d.X == x + w - 1) | (d.Y == y + 25 - h + 4), d.X == x + 1), f"libro{r_}{i}", separa=True)
            x += w + 1
            i += 1
        d.rett(d.x0 + 14, y + 25, d.x1 - d.x0 - 28, 4, K["legno_c"].toni[1], f"ripiano{r_}", separa=True)
    for e, x in ((0, d.x0 - 2), (1, d.x1 - 20)):       # i pilastri: pile di volumi
        for i, y in enumerate(range(d.terra_y - 12, d.gronda_y + 10, -12)):
            o = int(d.caso[i + 3, e * 40 + 7] * 7) - 3
            r = K[tinte[int(d.caso[i + 60, e * 30 + 2] * 11)]]
            m = d.qua(x + o, y, 22, 12)
            d.posa(m, d._tre(r, d.Y == y + 11, d.Y == y + 1), f"pila{e}{i}")
            d.posa(d.qua(x + o + (19 if e == 0 else 0), y + 3, 3, 7), d._tre(K["carta"], d.Y % 2 == 0, d.Y % 2 == 1), f"pila{e}{i}", separa=False)
    d.uscio(d.cx, 36, 66, r=K["blu"], arco=False, cornice=K["ottone"], assi=36)
    for q in ((-13, -60, 4, 4), (9, -60, 4, 4), (-13, -10, 4, 4), (9, -10, 4, 4)):
        d.rett(d.cx + q[0], d.terra_y + q[1], q[2], q[3], colore("yellow"), "angoli", separa=False)
    L.punto(d.t, d.cx, d.terra_y - 38, 7, K["ottone"], "occhio")
    L.punto(d.t, d.cx, d.terra_y - 38, 2.6, None, "occhio", "ink", separa=False)
    d.fin(d.x0 + 34, d.gronda_y + 40, 24, 26, luce=1, arco=True, telaio=K["legno_c"])
    L.pezza(d.t, [(d.x1 - 44, ya - 10), (d.x1 - 34, ya - 6), (d.x1 - 34, ya + 46), (d.x1 - 39, ya + 40), (d.x1 - 44, ya + 46)], K["rosso"], "segnalibro")
    d.scala(d.x1 - 62, d.terra_y, d.x1 - 66, d.gronda_y + 26, larga=12)
    return d.fine()


def bruno():
    """La casa di Bruno Calafato: una barca capovolta sul molo, con la porta nella chiglia. Lo scafo a pancia in su fa da tetto e
    da muro, con le assi curve calafatate e la chiglia per colmo; oblo' di ottone, il tubo della stufa, la rete, e casse coperte
    da un telo che non chiede niente a nessuno."""
    d = Casa(4, 2, muro=74, sopra=30, seme=304)
    b = d.terra_y
    d.assi(d.qua(d.x0 - 12, b - 8, 280, 8), K["grigio"], "molo", largo=16)
    cx, y0 = d.cx, b - 8
    scafo = [(d.x0 - 8, y0), (d.x0 - 2, y0 - 44), (d.x0 + 20, y0 - 92), (d.x0 + 62, y0 - 128), (cx, y0 - 140), (d.x1 - 62, y0 - 132), (d.x1 - 18, y0 - 104), (d.x1 + 8, y0 - 60), (d.x1 + 14, y0 - 30), (d.x1 + 4, y0)]
    m = d.poli(*scafo)
    alt = (y0 - d.Y) / (138.0 * np.sqrt(np.clip(1 - ((d.X - cx) / 152.0) ** 2, 0.05, 1)))      # le assi seguono la curva
    k = np.floor(alt * 11)
    fr = alt * 11 - k
    v = d._dado(d.X // 43 + (k * 5).astype(int), (k + 3).astype(int))
    giunto = ((d.X + (k * 17).astype(int)) % 43 == 0)
    d.posa(m, d._tre(K["legno"], (fr < 0.14) | giunto, (fr > 0.72) & (alt > 0.25) | (v > 0.8)), "scafo")
    d.posa(m & (alt > 0.0) & (alt < 0.2), d._tre(K["verde"], fr < 0.14, v > 0.7), "scafo", separa=False)      # la striscia verniciata
    d.ombra(m & (d.X > d.x1 - 40 + (d.Y - y0) * 0.2))
    cur = [(d.x0 + 16, y0 - 88), (d.x0 + 36, y0 - 110), (d.x0 + 66, y0 - 130), (cx - 20, y0 - 141), (cx + 20, y0 - 142), (d.x1 - 60, y0 - 134), (d.x1 - 34, y0 - 118), (d.x1 - 16, y0 - 104)]
    for p_, q_ in zip(cur, cur[1:]):                   # la chiglia, che segue la curva
        segmento(d.t, p_, q_, 4.4, 4.4, K["legno_c"], "chiglia", uniti=("chiglia",))
    L.pezza(d.t, [(d.x1 - 22, y0 - 108), (d.x1 + 6, y0 - 122), (d.x1 + 12, y0 - 96), (d.x1 - 4, y0 - 88)], K["legno_c"], "timone")
    for i, x in enumerate((d.x0 + 44, cx + 52, d.x1 - 42)):      # gli oblo'
        L.punto(d.t, x, y0 - 62, 13, K["ottone"], f"oblo{i}")
        L.punto(d.t, x, y0 - 62, 9.4, K["luce"] if i == 1 else K["vetro"], f"vetro{i}")
        for a in range(6):
            q = (x + np.cos(a * 1.047) * 11.2, y0 - 62 + np.sin(a * 1.047) * 11.2)
            L.riga(d.t, q, q, 0.8, "brown_d", f"oblo{i}")
    d.uscio(cx - 8, 34, 60, r=K["blu"], arco=True, cornice=K["legno_c"], terra=y0)
    segmento(d.t, (cx + 40, y0 - 128), (cx + 40, y0 - 158), 4, 4, K["ferro"], "tubo", tappi=False)
    segmento(d.t, (cx + 33, y0 - 160), (cx + 47, y0 - 160), 3, 3, K["ferro"], "cappello")
    for i in range(3):
        L.punto(d.t, cx + 44 + i * 6, y0 - 170 - i * 7, 4 + i * 1.4, K["fumo"], f"fumo{i}")
    for i in range(9):                                 # la rete stesa sullo scafo coi galleggianti
        for j in range(6):
            q = (d.x0 + 78 + i * 6 - j * 2, y0 - 122 + j * 9 + abs(i - 4) * 1.6)
            L.riga(d.t, q, (q[0] + 6, q[1] + 6), 0.4, "tan", "rete")
            L.riga(d.t, (q[0] + 6, q[1]), (q[0], q[1] + 6), 0.4, "tan", "rete")
    for i in range(5):
        L.punto(d.t, d.x0 + 66 + i * 13, y0 - 64 + (i % 2) * 3, 3, K["rosso"], f"gall{i}")
    d.cassa(d.x1 - 34, b, 30, 26)                      # le casse col telo
    d.cassa(d.x1 - 6, b, 24, 20)
    L.pezza(d.t, [(d.x1 - 38, b - 28), (d.x1 + 4, b - 30), (d.x1 + 20, b - 20), (d.x1 + 16, b - 9), (d.x1 - 2, b - 14), (d.x1 - 20, b - 10), (d.x1 - 38, b - 14)], K["tela"], "telo")
    d.lanterna(d.x0 + 6, y0 - 34, 1.0, nome="lanterna", acceso=False)
    segmento(d.t, (d.x0 - 6, b), (d.x0 - 6, b - 18), 4.4, 4.0, K["grigio"], "bitta")
    segmento(d.t, (d.x0 - 11, b - 8), (d.x0 - 1, b - 8), 2, 2, K["carta"], "corda")
    return d.fine()


def lena():
    """La casa di Lena: una casa operaia con un disegno a gesso per ogni giorno. Mattoni scuri, tre piani storti, il tetto con
    l'abbaino della nonna acceso; dal marciapiede fin dove arriva il suo braccio il muro e' pieno di disegni (il sole, la casa,
    il gatto, un ratto con la corona), a terra la campana, e la palla e' finita sulla tettoia."""
    d = Casa(2, 2, muro=158, sopra=40, seme=305)
    d.tetto_piano(d.tegole_m, K["ardesia"], K["ardesia_s"])
    ax, ay = d.cx + 6, d.gronda_y - 20                  # l'abbaino della nonna
    d.intonaco(d.poli((ax - 18, ay + 18), (ax - 18, ay - 8), (ax, ay - 26), (ax + 18, ay - 8), (ax + 18, ay + 18)), K["calce"], "abbaino")
    for e in (-1, 1):
        segmento(d.t, (ax, ay - 28), (ax + e * 23, ay - 5), 3, 3, K["ardesia"], "abbaino_t", uniti=("abbaino_t",))
    d.fin(ax - 8, ay - 10, 16, 20, luce=1, nome="nonna")
    d.camino(d.x0 + 14, d.tetto_y + 52, 18, 34)
    d.muro(d.qua(d.x0, d.gronda_y + 6, 128, d.terra_y - d.gronda_y - 6), K["mattone"], "muro", bw=12, bh=6, varia=0.3)
    d.ombra(d.qua(d.x0, d.gronda_y + 6, 128, 7))
    d.ombra(d.qua(d.x1 - 14, d.gronda_y + 12, 14, 200))
    for p in range(2):
        for k in range(2):
            d.fin(d.x0 + 22 + k * 58, d.gronda_y + 20 + p * 42, 20, 24, telaio=K["pietra_c"], luce=1 if (p, k) == (1, 0) else None, fiori=("red", "yellow") if (p, k) == (0, 1) else None)
    segmento(d.t, (d.x0 + 4, d.gronda_y + 52), (d.x1 - 4, d.gronda_y + 54), 0.6, 0.6, K["carta"], "corda")
    for i, (c, w) in enumerate((("calce", 12), ("ottone", 14), ("azzurro", 10), ("calce", 13), ("rosso", 11))):
        x = d.x0 + 10 + i * 23
        L.pezza(d.t, [(x, d.gronda_y + 53), (x + w, d.gronda_y + 53), (x + w - 1, d.gronda_y + 66 + (i % 2) * 4), (x + 1, d.gronda_y + 66 + (i % 2) * 4)], K[c], f"panno{i}")
    d.uscio(d.cx + 20, 28, 50, r=K["ottone"], arco=False, cornice=K["pietra_c"])
    d.tegole_m(d.poli((d.cx, d.terra_y - 66), (d.cx + 40, d.terra_y - 66), (d.cx + 46, d.terra_y - 56), (d.cx - 6, d.terra_y - 56)), K["ardesia"], "tettoia")
    L.punto(d.t, d.cx + 34, d.terra_y - 70, 5, K["rosso"], "palla")
    g = "white"                                        # i disegni a gesso
    y = d.terra_y - 50
    d.foto(["...#...#...", "....###....", "#..#####..#", "...#####...", "....###....", "...#...#..."], d.x0 + 6, y - 2, {"#": "yellow"}, "gesso1", k=2, separa=False)
    d.foto(["....#....", "...#.#...", "..#...#..", ".#######.", ".#..#..#.", ".#..#..#.", ".#######."], d.x0 + 34, y, {"#": g}, "gesso2", k=2, separa=False)
    d.foto(["#.#.#......", "#####......", ".####......", "#.#.######.", "##########.", ".#########.", "..#.#.#.#.#", "..........."], d.x0 + 6, y + 20, {"#": "cyan"}, "gesso3", k=2, separa=False)
    d.foto(["#.....#..", "##...##..", "#######..", "#.#.#.#..", "#######.#", ".#######.", ".#.#.#..."], d.x0 + 34, y + 24, {"#": "pink"}, "gesso4", k=2, separa=False)
    for i in range(5):
        d.rett(d.x1 - 14 + (i % 3) * 3, d.terra_y - 14 - i * 6, 2, 5, colore(g), "tacche", separa=False)
    for i in range(4):                                 # la campana per terra
        d.foto(["#####", "#...#", "#...#", "#####"], d.x0 + 6 + i * 11, d.terra_y + 2, {"#": g}, f"campana{i}", k=2, separa=False)
    return d.fine()


def rosalba():
    """La casa di Rosalba Muschi: una casa col tetto d'erba, dove l'orto comincia sopra la porta. Una collinetta con una porta tonda:
    sul tetto crescono cavoli, zucche, carote e un girasole che guarda chi arriva; muri di sasso, un'arnia, i mazzi ad
    asciugare, e la coperta della prossima luna gia' piegata sulla panca."""
    d = Casa(3, 2, muro=88, sopra=52, seme=306)
    b = d.terra_y
    cx = d.cx
    colle = d.poli((d.x0 - 14, b), (d.x0 - 12, b - 62), (d.x0 + 4, d.gronda_y - 34), (d.x0 + 36, d.tetto_y + 16), (cx, d.tetto_y - 8), (d.x1 - 34, d.tetto_y + 14), (d.x1 - 2, d.gronda_y - 32), (d.x1 + 13, b - 60), (d.x1 + 14, b))
    d.erba(colle, K["erba"], "erba")
    d.ombra(colle & (d.Y < d.tetto_y + 40 + ((d.X - cx) / 11.0) ** 2) & (d._dado(d.X, d.Y // 2) > 0.3))
    fac = d.poli((d.x0 + 6, b), (d.x0 + 8, b - 58), (d.x0 + 34, b - 86), (cx, b - 98), (d.x1 - 34, b - 86), (d.x1 - 8, b - 58), (d.x1 - 6, b))
    d.muro(fac, K["pietra_c"], "muro", bw=17, bh=12, varia=0.5)
    orlo = [(d.x0 + 4, b - 56), (d.x0 + 34, b - 88), (cx, b - 101), (d.x1 - 34, b - 88), (d.x1 - 4, b - 56)]
    for p, q in zip(orlo, orlo[1:]):                   # la trave curva e l'erba che pende
        segmento(d.t, p, q, 4.4, 4.4, K["legno"], "trave", uniti=("trave",))
    for i in range(38):
        t = i / 37 * 4
        k = min(int(t), 3)
        x, y = (orlo[k][0] + (orlo[k + 1][0] - orlo[k][0]) * (t - k), orlo[k][1] + (orlo[k + 1][1] - orlo[k][1]) * (t - k))
        segmento(d.t, (x, y - 5), (x + (i % 3) - 1, y + 2 + (i * 7 % 6)), 2.8, 0.7, K["erba"], "frangia", uniti=("frangia", "erba"))
    L.punto(d.t, cx, b - 34, 34, K["ottone"], "cornice")                 # la porta tonda
    m = d.ell(cx, b - 34, 29, 29)
    d.posa(m, d._tre(K["verde"], (d.X - cx) % 10 == 0, (d.X - cx) % 10 == 1), "uscio")
    d.posa(d.qua(cx - 30, b - 5, 60, 6), d._tre(K["pietra_c"], d.Y == b, d.Y == b - 5), "gradino")
    L.punto(d.t, cx, b - 34, 3.0, K["ottone"], "pomo")
    d.fin(d.x0 + 26, b - 54, 22, 24, luce=1, arco=True, fiori=("pink", "white", "yellow"))
    d.fin(d.x1 - 48, b - 54, 22, 24, luce=1, arco=True, fiori=("yellow", "purple", "white"))
    y = d.tetto_y + 58                                 # l'orto sul tetto, a filari
    for f in range(3):
        yy = y + f * 19
        d.posa(d.poli((cx - 62 - f * 8, yy + 4), (cx + 62 + f * 8, yy + 4), (cx + 64 + f * 8, yy + 9), (cx - 64 - f * 8, yy + 9)), d._tre(K["terra_c"], d.X % 5 == 0, d.X % 9 == 3), f"solco{f}")
        for i in range(8 + f):
            x = cx - 56 - f * 8 + i * 16
            if f == 0:                                 # cavoli
                L.punto(d.t, x, yy, 5.6, K["foglia"], f"cavolo{i}")
                L.punto(d.t, x - 0.6, yy - 0.6, 2.8, Rampa("green_m", "green", "yellow"), f"cavolo{i}", separa=False)
            elif f == 1:                               # zucche
                for e in (-3, 3, 0):
                    segmento(d.t, (x + e, yy - 2), (x + e, yy + 2), 3.4, 3.4, Rampa("rust", "orange", "amber"), f"zucca{i}", uniti=(f"zucca{i}",))
                L.riga(d.t, (x, yy - 5), (x + 1.6, yy - 8), 0.9, "green_d", f"zucca{i}")
            else:                                      # ciuffi di carote
                for e in (-1, 0, 1):
                    segmento(d.t, (x, yy + 3), (x + e * 4, yy - 7), 1.2, 0.7, K["foglia"], f"carota{i}", uniti=(f"carota{i}",))
                L.punto(d.t, x, yy + 3, 2.2, Rampa("rust", "orange", "amber"), f"carota{i}")
    gx, gy = cx + 74, d.tetto_y + 44                   # il girasole
    segmento(d.t, (gx, gy + 30), (gx + 3, gy - 14), 2.0, 1.6, K["foglia"], "gambo")
    for i in range(12):
        a = i * np.pi / 6
        segmento(d.t, (gx + 3, gy - 18), (gx + 3 + np.cos(a) * 13, gy - 18 + np.sin(a) * 13), 3.2, 1.2, K["ottone"], "petali", uniti=("petali",))
    L.punto(d.t, gx + 3, gy - 18, 6.4, K["legno"], "cuore")
    d.camino(cx - 66, d.tetto_y + 34, 16, 28, r=K["pietra"], sbuffi=2)
    ax = d.x1 + 2                                      # l'arnia
    for i in range(4):
        segmento(d.t, (ax - 9 + i * 1.6, b - 9 - i * 7), (ax + 9 - i * 1.6, b - 9 - i * 7), 4.4, 4.4, K["ottone"], f"arnia{i}")
    L.punto(d.t, ax, b - 13, 2.4, None, "buca", "brown_dd")
    d.rett(ax - 12, b - 4, 24, 4, K["legno"].toni[1], "assicella", separa=True)
    x = d.x0 + 2                                       # la panca con la coperta
    d.rett(x - 6, b - 14, 34, 4, K["legno_c"].toni[1], "panca", separa=True)
    for e in (-3, 21):
        d.rett(x + e, b - 10, 4, 10, K["legno_c"].toni[0], f"gambe{e}", separa=True)
    for i, c in enumerate(("rosso", "calce", "rosso")):
        segmento(d.t, (x + 2, b - 17 - i * 4), (x + 17, b - 17 - i * 4), 2.4, 2.4, K[c], f"piega{i}")
    return d.fine()


def bram():
    """La casa di Bram Incudine: una fucina col camino piu' alto del quartiere e il pavimento sempre caldo. Pietra nera di
    fuliggine, il tetto di lastre, il camino di mattoni che sale il doppio della casa e fuma; la bocca della forgia spalancata con le
    braci, l'incudine sul ceppo, e di fianco, sotto un telo che non copre abbastanza, una mano di ferro grande come una porta."""
    d = Casa(3, 2, muro=104, sopra=128, seme=307)
    b = d.terra_y
    d.camino(d.x1 - 62, d.tetto_y + 60, 40, 150, sbuffi=0)
    for h in (30, 70, 112):
        d.rett(d.x1 - 65, d.tetto_y + 60 - h, 46, 4, colore("slate_d"), f"fascia{h}", separa=True)
    for i in range(4):
        L.punto(d.t, d.x1 - 42 - i * 13, d.tetto_y - 98 - (i % 2) * 5 - i * 3, 8 + i * 1.6, K["grigio"], f"fumata{i}")
    d.tetto_piano(d.scandole, K["ardesia"], K["ardesia_s"], passo=16, fila=13)
    d.muro(d.qua(d.x1 - 62, d.tetto_y + 40, 40, 40), K["mattone"], "camino2", bw=10, bh=5)
    d.ombra(d.qua(d.x1 - 36, d.tetto_y + 40, 14, 40))
    d.muro(d.qua(d.x0, d.gronda_y + 6, 192, b - d.gronda_y - 6), K["pietra"], "muro", bw=22, bh=13, varia=0.34)
    d.ombra(d.qua(d.x0, d.gronda_y + 6, 192, 9))
    d.ombra(d.qua(d.x1 - 80, d.gronda_y + 6, 70, 34) & (d._dado(d.X // 2, d.Y // 2) > 0.35))
    fx = d.x1 - 52                                     # la bocca della forgia
    bocca = d.ell(fx, b - 38, 34, 34) | d.qua(fx - 34, b - 38, 68, 38)
    corn = d.ell(fx, b - 38, 41, 41) | d.qua(fx - 41, b - 38, 82, 38)
    d.muro(corn & (d.Y < b), K["mattone"], "cornice", bw=9, bh=9)
    prof = np.hypot((d.X - fx) / 34.0, (d.Y - b + 6) / 62.0)
    col = np.zeros((d.h, d.w, 3), np.uint8)
    for s, c in ((9, "ink"), (0.95, "brown_dd"), (0.74, "red_d"), (0.55, "red"), (0.38, "orange"), (0.24, "yellow")):
        col[prof < s] = colore(c)
    d.posa(bocca & (d.Y < b), col, "bocca")
    for i in range(13):
        x = fx - 28 + i * 4.6
        L.punto(d.t, x, b - 6 - (i * 5 % 5), 3.6, K["terra"] if i % 3 else K["brace"], f"carbone{i}")
    for i, (x, h) in enumerate(((-12, 26), (4, 36), (14, 22), (-3, 20))):
        segmento(d.t, (fx + x, b - 8), (fx + x + 2, b - 8 - h), 4.6, 0.7, K["brace"], f"fiamma{i}")
    d.uscio(d.x0 + 36, 34, 60, r=K["ferro"], arco=True, cornice=K["pietra_c"])
    for i in range(24):                                # il pavimento caldo: la luce esce da sotto
        L.riga(d.t, (d.x0 + 4 + i * 8, b + 1), (d.x0 + 9 + i * 8, b + 1), 1.0, "orange" if i % 3 else "yellow", "caldo")
    d.fin(d.x0 + 72, d.gronda_y + 26, 20, 22, luce=1, telaio=K["ferro"])
    ax = d.x0 + 84                                     # l'incudine sul ceppo
    segmento(d.t, (ax, b - 2), (ax, b - 14), 10, 9, K["legno"], "ceppo", tappi=False)
    L.pezza(d.t, [(ax - 9, b - 15), (ax + 9, b - 15), (ax + 6, b - 21), (ax + 14, b - 23), (ax + 14, b - 30), (ax - 12, b - 30), (ax - 24, b - 27), (ax - 10, b - 22)], K["ferro"], "incudine")
    x, y = d.x0 - 4, b                                 # la mano del colosso sotto il telo
    R_ = Rampa("brown_d", "rust", "orange")
    segmento(d.t, (x - 2, y - 14), (x + 4, y - 24), 13, 14, R_, "mano")
    for i, (dx, h) in enumerate(((-9, 46), (-1, 54), (7, 52), (15, 42))):
        segmento(d.t, (x + dx, y - 28), (x + dx + 1, y - h), 4.4, 3.6, R_, f"dito{i}", uniti=("mano",))
        L.riga(d.t, (x + dx - 3, y - 38), (x + dx + 4, y - 38), 0.7, "brown_dd", f"dito{i}")
    L.pezza(d.t, [(x - 13, y), (x - 13, y - 30), (x + 2, y - 37), (x + 18, y - 31), (x + 20, y)], K["tela"], "telo")
    for k in (-4, 5, 12):
        L.riga(d.t, (x + k, y - 32), (x + k + 2, y - 2), 0.5, "tan", "telo")
    return d.fine()


def fenwick():
    """La casa di Fenwick Tizzo: una fucina all'aperto sotto una tettoia di scudi vecchi. Quattro pali di quercia e un tetto fatto di
    scudi di ogni guerra, inchiodati come tegole; sotto, la forgia di sassi, il mantice, falci e ferri di cavallo appesi in bella
    vista, e un barile coperto da un sacco da cui spuntano sei else di spada."""
    d = Casa(3, 2, muro=92, sopra=24, seme=308)
    b = d.terra_y
    fondo = d.qua(d.x0 + 6, d.gronda_y + 4, 180, 52)     # il muretto di dietro
    d.muro(fondo, K["pietra"], "fondo", bw=20, bh=12, varia=0.4)
    d.ombra(fondo)
    d.posa(d.qua(d.x0 + 6, d.gronda_y + 56, 180, b - d.gronda_y - 56), d._tre(K["terra_c"], d._dado(d.X // 3, d.Y // 2) < 0.2, d._dado(d.X // 4, d.Y // 2) > 0.84), "terra")
    fx = d.x0 + 52                                     # la forgia
    d.muro(d.poli((fx - 30, b - 8), (fx + 30, b - 8), (fx + 26, b - 40), (fx - 26, b - 40)), K["pietra_c"], "forgia", bw=14, bh=10, varia=0.5)
    d.posa(d.ell(fx, b - 41, 26, 8), d._tre(K["brace"], d._dado(d.X // 3, d.Y // 2) < 0.3, d._dado(d.X // 3, d.Y // 2) > 0.7), "braci")
    for i, (x, h) in enumerate(((-13, 18), (-3, 30), (8, 24), (15, 14))):
        segmento(d.t, (fx + x, b - 42), (fx + x + 2, b - 42 - h), 4.4, 0.7, K["brace"], f"fiamma{i}")
    for i, x in enumerate((d.x0 + 108, d.x0 + 134)):     # le falci appese
        L.riga(d.t, (x, d.gronda_y + 24), (x + 6, d.gronda_y + 66), 1.2, "brown", f"manico{i}")
        L.pezza(d.t, [(x - 1, d.gronda_y + 27), (x + 13, d.gronda_y + 28), (x + 21, d.gronda_y + 40), (x + 12, d.gronda_y + 34), (x, d.gronda_y + 34)], K["ferro"], f"falce{i}")
    for i in range(3):                                 # i ferri di cavallo
        q = (d.x1 - 54 + i * 15, d.gronda_y + 38 - (i % 2) * 4)
        for a in range(7):
            t = np.radians(-30 + a * 40)
            L.punto(d.t, q[0] + np.cos(t) * 4.6, q[1] + np.sin(t) * 4.6, 1.4, K["ferro"], f"ferro{i}", uniti=(f"ferro{i}",))
    ty, gy = d.tetto_y + 10, d.gronda_y + 14            # il tetto di scudi
    base = d.poli((d.x0 - 4, ty), (d.x1 + 4, ty), (d.x1 + 12, gy), (d.x0 - 12, gy))
    d.assi(base, K["legno_s"], "impalcato", largo=9)
    tinte = [K["rosso"], K["blu"], K["ferro"], K["legno_c"], K["verde"], K["ottone"], K["ferro"], K["viola"], K["calce"], K["ruggine"] if "ruggine" in K else K["cotto"]]
    n = 0
    for f in range(8):
        y = ty + 8 + f * (gy - ty - 8) / 7
        for i in range(11):
            x = d.x0 - 2 + i * 19.6 + (9 if f % 2 else 0) - (f * 0.8)
            if x > d.x1 + 8 + f * 0.6:
                continue
            v = d.caso[f + 5, i + 3]
            r = tinte[int(d.caso[f + 11, i + 21] * 10)]
            nm = f"scudo{f}_{i}"
            if v < 0.6:                                # tondo con l'umbone
                L.punto(d.t, x, y, 11, r, nm)
                if v < 0.3:
                    L.riga(d.t, (x - 8, y), (x + 8, y), 1.4, "cream", nm)
                    L.riga(d.t, (x, y - 8), (x, y + 8), 1.4, "cream", nm)
                L.punto(d.t, x, y, 3.0, K["ferro"], nm + "u")
            else:                                      # a mandorla
                L.pezza(d.t, [(x - 9, y - 10), (x + 9, y - 10), (x + 9, y + 2), (x, y + 13), (x - 9, y + 2)], r, nm)
                L.riga(d.t, (x, y - 9), (x, y + 10), 1.0, "cream" if v > 0.8 else "ink", nm)
            n += 1
    for i, x in enumerate((d.x0 - 2, d.x1 + 2)):         # i pali davanti
        segmento(d.t, (x, gy + 4), (x, b), 4.6, 4.8, K["legno"], f"palo{i}", tappi=False)
        d.rett(x - 7, b - 6, 14, 6, K["pietra_c"].toni[1], f"plinto{i}", separa=True)
    ax = d.x0 + 112                                    # l'incudine piccola
    segmento(d.t, (ax, b - 2), (ax, b - 14), 9, 8, K["legno"], "ceppo", tappi=False)
    L.pezza(d.t, [(ax - 8, b - 15), (ax + 8, b - 15), (ax + 5, b - 20), (ax + 12, b - 22), (ax + 12, b - 28), (ax - 10, b - 28), (ax - 20, b - 25), (ax - 8, b - 21)], K["ferro"], "incudine")
    bx = d.x1 - 30                                     # il barile delle spade nascoste
    for i in range(6):
        x = bx - 7 + i * 3
        segmento(d.t, (x, b - 20), (x + (i - 2.5) * 1.6, b - 40 - (i * 5 % 7)), 1.0, 1.0, K["ferro"], f"spada{i}")
        q = (x + (i - 2.5) * 1.5, b - 38 - (i * 5 % 7))
        segmento(d.t, (q[0] - 3, q[1]), (q[0] + 3, q[1]), 1.0, 1.0, K["ottone"], f"elsa{i}")
        L.punto(d.t, q[0] + (i - 2.5) * 0.4, q[1] - 7, 1.4, K["ottone"], f"pomo{i}")
    d.barile(bx, b, 1.1, nome="barile")
    L.pezza(d.t, [(bx - 11, b - 24), (bx + 11, b - 26), (bx + 13, b - 14), (bx + 5, b - 17), (bx - 2, b - 11), (bx - 12, b - 15)], K["tela"], "sacco")
    return d.fine()


def greta():
    """La casa di Greta Soma: un carro senza ruote diventato bottega. Il telone rattoppato su cinque centine, il cassone rosso su
    quattro sassi, una ruota appoggiata e una usata come tavolo; dagli elmi appesi crescono i gerani, le bandiere dei
    reggimenti stanno ad asciugare, e sul davanti c'e' una fila di piastrine lucidate, ognuna col suo chiodo."""
    d = Casa(3, 2, muro=70, sopra=52, seme=309)
    b = d.terra_y
    x0, x1 = d.x0 + 4, d.x1 - 10
    cy = b - 62
    m = d.poli((x0 - 8, cy), (x0 - 6, cy - 60), (x0 + 14, cy - 104), (x0 + 40, cy - 118), (x1 - 34, cy - 118), (x1 - 8, cy - 102), (x1 + 10, cy - 58), (x1 + 10, cy))
    u = (d.Y - cy + 118) / 118.0
    piega = np.abs(((d.X - x0) % 43) - 21.5) / 21.5
    d.posa(m, d._tre(K["tela"], (piega > 0.86) | (u > 0.9), (piega < 0.4) & (u < 0.55)), "telone")
    d.ombra(m & (d.X > x1 - 18))
    for i in range(5):                                 # le centine
        x = x0 + i * 43
        L.riga(d.t, (x, cy), (x + (2.4 - i) * 0.6, cy - 100 - 16 * (0 < i < 4)), 1.0, "brown", "telone")
    for i, (x, y, w, h, c) in enumerate(((x0 + 14, cy - 82, 20, 18, "azzurro"), (x0 + 108, cy - 98, 24, 16, "cotto"), (x0 + 76, cy - 54, 18, 20, "verde"))):
        d.posa(d.qua(x, y, w, h), d._tre(K[c], (d.X + d.Y) % 6 == 0, d.Y == y + 1), f"toppa{i}")
        for q in range(0, w, 5):
            d.rett(x + q, y - 2, 2, 4, colore("brown_dd"), f"punto{i}{q}", separa=False)
    d.posa(d.poli((x0 + 60, cy), (x0 + 60, cy - 46), (x0 + 72, cy - 62), (x0 + 100, cy - 62), (x0 + 112, cy - 46), (x0 + 112, cy)), d._tre(K["terra"], d.Y < cy - 40, d.Y > cy - 8), "dentro")
    for i, r in enumerate(("ferro", "rame", "ferro", "ferro2" if "ferro2" in K else "pietra_c")):      # dentro: gli elmi in fila
        L.punto(d.t, x0 + 68 + i * 12, cy - 12, 5.6, K[r], f"elmo{i}")
        d.rett(x0 + 62 + i * 12, cy - 10, 12, 2, K[r].toni[0], f"elmo{i}", separa=False)
    d.lanterna(x0 + 86, cy - 42, 0.9, catena=6, nome="lume")
    d.assi(d.qua(x0 - 12, cy, x1 - x0 + 28, 34), K["rosso"], "cassone", largo=11, vert=False)
    for x in (x0 - 12, x0 + 52, x0 + 118, x1 + 10):
        d.rett(x, cy - 2, 6, 38, K["ottone"].toni[1], f"montante{x}", separa=True)
    for i in range(15):                                # le piastrine
        x = x0 + i * 11.6
        L.riga(d.t, (x, cy + 8), (x, cy + 12), 0.4, "ink", f"filo{i}")
        segmento(d.t, (x, cy + 14), (x, cy + 17), 2.3, 2.3, K["bianco"], f"piastrina{i}")
    for i, x in enumerate((x0, x0 + 58, x0 + 116, x1 + 2)):      # i sassi al posto delle ruote
        L.punto(d.t, x, b - 13, 11, K["pietra_c"], f"sasso{i}")
        L.punto(d.t, x + 6, b - 7, 8, K["pietra"], f"sasso{i}b")
    def ruota(cx, y, r, sch=1.0, n="ruota"):
        for i in range(20):
            a = i * np.pi / 10
            L.punto(d.t, cx + np.cos(a) * r, y + np.sin(a) * r * sch, 2.4, K["legno_c"], n, uniti=(n,))
        for i in range(4):
            a = i * np.pi / 4
            L.riga(d.t, (cx - np.cos(a) * r, y - np.sin(a) * r * sch), (cx + np.cos(a) * r, y + np.sin(a) * r * sch), 1.1, "brown_d", n)
        L.punto(d.t, cx, y, 3.4, K["ferro"], n + "m")
    ruota(x0 - 8, b - 20, 18, n="ruota1")
    ruota(d.x1 + 0, b - 21, 15, 0.42, n="ruota2")
    segmento(d.t, (d.x1, b - 18), (d.x1, b), 3, 4, K["legno"], "gambo_t", tappi=False)
    d.vaso(d.x1 - 4, b - 24, K["ferro"], 0.7, nome="tazza", pianta=False)
    for i in range(3):                                 # la scaletta
        d.rett(x0 + 72 - i * 3, cy + 36 + i * 9, 28 + i * 6, 7, K["legno_c"].toni[1 + (i % 2)], f"gradino{i}", separa=True)
    for i, (x, c) in enumerate(((x0 + 4, "rosso"), (x1 - 4, "blu"))):      # le bandiere
        y = cy - 112 + 8 * i
        segmento(d.t, (x, y + 34), (x, y - 24), 1.4, 1.2, K["legno"], f"asta{i}")
        L.pezza(d.t, [(x + 2, y - 22), (x + 26, y - 18), (x + 22, y - 11), (x + 27, y - 3), (x + 2, y - 5)], K[c], f"bandiera{i}")
        L.riga(d.t, (x + 6, y - 13), (x + 20, y - 11), 1.2, "cream", f"bandiera{i}")
    for i, x in enumerate((x0 + 36, x0 + 134)):        # i gerani negli elmi
        L.riga(d.t, (x, cy - 40), (x, cy - 22), 0.6, "ink", f"catena{i}")
        for e in range(5):
            L.punto(d.t, x - 8 + e * 4, cy - 23 - (e % 2) * 4, 3.4, K["foglia"], f"geranio{i}", uniti=(f"geranio{i}",))
        for e in range(4):
            L.punto(d.t, x - 6 + e * 4, cy - 26 - (e % 2) * 3, 1.7, K["rosso"], f"geranio{i}", separa=False)
        segmento(d.t, (x - 4, cy - 14), (x + 4, cy - 14), 5, 5, K["ferro"], f"elmo_v{i}")
    return d.fine()


def dario():
    """La casa di Dario Scavi: mezza interrata, con l'insegna fatta di cocci. Un tetto di lastre che spunta da un cumulo di terra, sei
    gradini che scendono alla porta, i muri di scavo con dentro anfore, ossa e una zampa di pietra; l'insegna e' un mosaico a
    forma di pala. Da una parte, distesa, incatenata e coi sassi sopra, c'e' una vecchia porta: quella a cui ha bussato."""
    d = Casa(4, 2, muro=70, sopra=30, seme=310)
    b = d.terra_y
    colle = d.poli((d.x0 - 14, b), (d.x0 - 10, b - 38), (d.x0 + 20, b - 74), (d.x0 + 50, b - 96), (d.x1 - 56, b - 98), (d.x1 - 24, b - 70), (d.x1 + 12, b - 34), (d.x1 + 14, b))
    strato = ((d.Y + 5 * np.sin(d.X / 23.0)).astype(int)) // 13
    v = d._dado(d.X // 4, d.Y // 3)
    col = d._tre(K["terra_c"], v < 0.18, v > 0.86)
    col2 = d._tre(Rampa("brown", "tan", "cream"), v < 0.2, v > 0.9)
    col3 = d._tre(K["cotto"], v < 0.2, v > 0.9)
    col = np.where((strato % 4 == 1)[..., None], col2, np.where((strato % 4 == 3)[..., None], col3, col)).astype(np.uint8)
    d.posa(colle, col, "scavo")
    erba = colle & ~d.poli((d.x0 - 14, b), (d.x0 - 10, b - 30), (d.x0 + 22, b - 65), (d.x0 + 52, b - 87), (d.x1 - 58, b - 89), (d.x1 - 26, b - 61), (d.x1 + 12, b - 26), (d.x1 + 14, b))
    d.erba(erba, K["erba"], "erba", uniti=("scavo",))
    d.gronda_y, d.x0, d.x1 = b - 74, d.x0 + 44, d.x1 - 44     # il tetto che spunta
    d.tetto_piano(d.scandole, K["ardesia"], K["ardesia_s"], passo=18, fila=12)
    d.x0, d.x1 = d.x0 - 44, d.x1 + 44
    d.camino(d.cx + 34, d.tetto_y + 34, 16, 26, r=K["pietra"], sbuffi=2)
    fx = d.cx - 4                                      # la fossa coi gradini
    fossa = d.poli((fx - 40, b), (fx - 36, b - 66), (fx + 36, b - 66), (fx + 40, b))
    d.muro(fossa, K["pietra"], "fossa", bw=16, bh=9, varia=0.4)
    d.uscio(fx, 34, 50, r=K["cotto"], arco=True, terra=b - 16, gradino=False)
    for i in range(3):
        d.rett(fx - 26 - i * 5, b - 17 + i * 6, 52 + i * 10, 6, K["pietra_c"].toni[2 - i % 2], f"gradino{i}", separa=True)
    segmento(d.t, (fx - 44, b - 68), (fx + 44, b - 68), 4, 4, K["legno"], "architrave", tappi=False)
    for e in (-42, 42):
        segmento(d.t, (fx + e, b - 68), (fx + e, b), 3.4, 3.6, K["legno"], f"puntello{e}", tappi=False)
    ins = d.qua(fx - 25, b - 104, 50, 34)               # l'insegna di cocci: una pala
    v = d._dado(d.X // 5 + d.Y // 5 * 3, d.Y // 5)
    c = np.zeros((d.h, d.w, 3), np.uint8)
    for s, n in ((0, "cream"), (0.35, "tan"), (0.62, "white"), (0.84, "grey_l")):
        c[v >= s] = colore(n)
    pala = (np.abs(d.X - fx) <= 2) & (d.Y < b - 84) | d.poli((fx - 9, b - 90), (fx + 9, b - 90), (fx + 9, b - 81), (fx, b - 73), (fx - 9, b - 81)) | d.qua(fx - 6, b - 101, 13, 3)
    cp = np.zeros_like(c)
    for s, n in ((0, "blue"), (0.4, "cyan"), (0.75, "blue_d")):
        cp[v >= s] = colore(n)
    c = np.where(pala[..., None], cp, c)
    c[((d.X % 5 == 0) | (d.Y % 5 == 0))] = colore("brown")
    d.posa(ins, c, "insegna")
    for i, (x, y, r) in enumerate(((d.x0 + 14, b - 20, "cotto"), (d.x0 + 34, b - 48, "azzurro"), (d.x1 - 36, b - 52, "cotto"))):      # anfore a meta' fra gli strati
        L.punto(d.t, x, y, 9, K[r], f"anfora{i}")
        segmento(d.t, (x, y - 8), (x, y - 15), 3.4, 4.4, K[r], f"anfora{i}", uniti=(f"anfora{i}",))
        L.riga(d.t, (x - 7, y), (x + 7, y), 1.0, "cream", f"anfora{i}")
    for i in range(4):                                 # le ossa
        q = (d.x0 + 58 + i * 7, b - 26 - (i % 2) * 5)
        segmento(d.t, q, (q[0] + 5, q[1] + 9), 1.4, 1.2, K["carta"], f"costola{i}")
    x, y = d.x1 - 26, b                                # la porta a cui ha bussato
    d.assi(d.poli((x - 42, y - 6), (x + 28, y - 2), (x + 34, y - 20), (x - 34, y - 25)), K["legno_s"], "vecchia", largo=11, vert=False)
    L.pezza(d.t, [(x - 42, y - 6), (x + 28, y - 2), (x + 28, y + 2), (x - 42, y - 1)], K["terra"], "spessore")
    for a, q in (((x - 38, y - 5), (x + 30, y - 19)), ((x - 32, y - 24), (x + 24, y - 3))):
        for i in range(12):
            t = i / 11
            L.punto(d.t, a[0] + (q[0] - a[0]) * t, a[1] + (q[1] - a[1]) * t, 1.9, K["ferro"], "catena", uniti=("catena",))
    L.punto(d.t, x - 2, y - 13, 5, K["ottone"], "lucchetto")
    for i, (dx, dy) in enumerate(((-24, -20), (14, -17), (-10, -6))):
        L.punto(d.t, x + dx, y + dy, 6 - i, K["pietra_c"], f"peso{i}")
    d.lanterna(fx + 33, b - 50, 0.9, nome="lanterna")
    segmento(d.t, (d.x0 + 60, b), (d.x0 + 52, b - 34), 1.4, 1.4, K["legno_c"], "manico_p")      # la sua pala
    L.pezza(d.t, [(d.x0 + 54, b - 9), (d.x0 + 66, b - 9), (d.x0 + 64, b + 1), (d.x0 + 60, b + 5), (d.x0 + 56, b + 1)], K["ferro"], "pala_v")
    return d.fine()


def orsolya():
    """La casa di Orsolya Vitriol: una torre di alambicchi col tetto annerito in tre punti diversi. Una torre tonda di pietra viola con
    il tetto a cono (tre buchi, tre toppe), un tubo di rame che le gira intorno a spirale e finisce in un pallone di vetro verde
    che bolle; gli oblo' cambiano colore, e la pagina strappata sta attaccata alla porta con un coltello."""
    d = Casa(2, 2, muro=190, sopra=96, seme=311)
    b, cx = d.terra_y, d.cx
    cima = d.gronda_y + 4
    t = np.clip((b - d.Y) / (b - cima), 0, 1)
    meta = 54 - t * 12 + 4 * (t < 0.06)
    u = (d.X + 0.5 - cx) / meta
    torre = (np.abs(u) <= 1) & (d.Y >= cima - 10) & (d.Y < b)
    d.muro(torre, Rampa("purple_d", "slate", "grey"), "torre", bw=15, bh=10, varia=0.36)
    d.ombra(torre & (u > 0.55))
    d.ombra(torre & (u > 0.82))
    d.ombra(torre & (d.Y < cima + 10))
    py = cima - 118                                    # il cono
    cono = d.poli((cx, py), (cx + 62, cima), (cx + 40, cima + 9), (cx, cima + 13), (cx - 40, cima + 9), (cx - 62, cima))
    d.tegole_m(cono, Rampa("navy", "teal_d", "green_d"), "cono", passo=11, fila=9)
    d.ombra(cono & (d.X > cx + (d.Y - py) * 0.22))
    for i, (x, y, r) in enumerate(((cx - 24, cima - 24, 12), (cx + 17, cima - 46, 10), (cx + 6, cima - 78, 8))):      # i tre botti
        bru = d.ell(x, y, r + 5, r * 0.8 + 4) & cono & (d._dado(d.X // 2, d.Y // 2) > 0.2)
        d.posa(bru, d._tre(K["nero"], bru, ~bru), "cono", separa=False)
        d.posa(d.ell(x, y, r, r * 0.8), d._tre(K["terra"], d.Y > y, d.Y < y - r * 0.5), f"buco{i}")
        d.assi(d.poli((x - r - 3, y - 3), (x + r + 1, y - 7), (x + r + 3, y + 1), (x - r - 1, y + 5)), K["legno_c"], f"toppa{i}", largo=5, vert=False)
        for e in (-1, 1):
            L.punto(d.t, x + e * r, y - 1, 1.0, K["ferro"], f"chiodo{i}{e}", separa=False)
    for i in range(4):
        L.punto(d.t, cx + 20 + i * 8, cima - 60 - i * 13, 4.6 + i * 1.5, K["fumo_v"], f"puf{i}")
    segmento(d.t, (cx, py + 3), (cx, py - 12), 2.4, 1.2, K["rame"], "puntale")
    L.punto(d.t, cx, py - 13, 3.6, K["rame"], "puntale", uniti=("puntale",))
    for i, (y, c) in enumerate(((cima + 34, "fumo_v"), (cima + 84, "ottone"), (cima + 128, "azzurro"))):      # gli oblo'
        x = cx + (-20, 16, -26)[i]
        L.punto(d.t, x, y, 12, K["rame"], f"oblo{i}")
        L.punto(d.t, x, y, 8.6, K[c], f"vetro{i}")
        L.riga(d.t, (x - 4, y - 4), (x - 1, y - 6), 1.0, "white", f"vetro{i}")
    ya = None                                          # il tubo a spirale
    for i in range(72):
        a = i / 71
        y = cima + 14 + a * 128
        ang = a * 2.5 * 2 * np.pi + 0.6
        q = (cx + np.cos(ang) * (50 + a * 10), y + np.sin(ang) * 7)
        if ya is not None and np.sin((ang + pa) / 2) > -0.25:
            segmento(d.t, ya, q, 3.6, 3.6, K["rame"], "tubo", uniti=("tubo",))
        ya, pa = q, ang
    gx, gy = d.x1 + 0, b - 26                          # il pallone di vetro che bolle
    segmento(d.t, (cx + 50, b - 62), (gx + 2, gy - 22), 3.6, 3.4, K["rame"], "tubo2")
    L.punto(d.t, gx, gy, 21, K["bianco"], "pallone")
    m = d.ell(gx, gy, 17, 17)
    d.posa(m, d._tre(K["foglia"], d.Y > gy + 9, d.Y < gy - 3), "liquido", separa=False)
    d.posa(m & (d.Y < gy - 6), d._tre(K["vetro"], d.Y < gy - 13, d.X < gx - 6), "liquido", separa=False)
    for i in range(5):
        L.punto(d.t, gx - 9 + i * 4.6, gy + 6 - (i * 7 % 12), 2.0, None, "liquido", "yellow", separa=False)
    segmento(d.t, (gx, gy - 20), (gx, gy - 27), 5, 6, K["bianco"], "collo")
    for e in (-12, 12):
        segmento(d.t, (gx + e, gy + 14), (gx + e * 1.2, b), 1.8, 1.8, K["ferro"], f"treppiede{e}")
    d.posa(d.qua(gx - 7, b - 6, 14, 6), d._tre(K["brace"], (d.X + d.Y) % 3 == 0, (d.X * 2 + d.Y) % 5 == 0), "fuocherello")
    d.uscio(cx - 4, 34, 60, r=K["viola"], arco=True, cornice=K["rame"])
    L.pezza(d.t, [(cx - 11, b - 46), (cx + 4, b - 47), (cx + 5, b - 28), (cx - 2, b - 25), (cx - 6, b - 29), (cx - 11, b - 26)], K["carta"], "pagina")
    for i in range(3):
        L.riga(d.t, (cx - 8, b - 42 + i * 4), (cx + 2 - i * 2, b - 42 + i * 4), 0.5, "brown", "pagina")
    segmento(d.t, (cx - 3, b - 45), (cx + 1, b - 53), 1.4, 1.8, K["cotto"], "coltello")
    for i in range(5):                                 # le bottiglie sul gradino
        r = K[("rosso", "foglia", "azzurro", "ottone", "fumo_v")[i]]
        x = d.x0 - 8 + i * 7
        L.punto(d.t, x, b - 5, 3.6, r, f"bott{i}")
        segmento(d.t, (x, b - 8), (x, b - 13), 1.3, 1.6, K["bianco"], f"bott{i}c")
    return d.fine()


def vesna():
    """La casa di Vesna Dragan: ai margini, coi mazzi d'erbe ad asciugare e la porta sul retro sempre aperta. Casa bassa a travi
    verdi, il tetto di paglia tenuto da sassi legati; sotto la gronda venti mazzi d'erba, sul filo le bende lavate, un secchio
    con gli aghi a bollire; di lato la porta aperta con la luce accesa, e due sgabelli: uno per chi cuce, uno per chi trema."""
    d = Casa(3, 2, muro=98, sopra=34, seme=312)
    b = d.terra_y
    d.tetto_piano(d.paglia, K["ottone"], Rampa("brown_d", "orange_d", "amber"), sporge=10, stretto=8)
    for i in range(7):                                 # i sassi legati che tengono la paglia
        x = d.x0 + 4 + i * 31
        L.riga(d.t, (x + 2, d.tetto_y + 46), (x, d.gronda_y + 2), 0.8, "brown", f"fune{i}")
        L.punto(d.t, x, d.gronda_y + 2, 4.4, K["pietra_c"], f"sasso{i}")
    d.camino(d.x0 + 30, d.tetto_y + 50, 20, 38, r=K["pietra_c"], sbuffi=3)
    d.intonaco(d.qua(d.x0, d.gronda_y + 7, 192, b - d.gronda_y - 7), K["calce"], "muro")
    d.ombra(d.qua(d.x0, d.gronda_y + 7, 192, 8))
    tr = K["verde"]
    for x in (d.x0, d.x0 + 58, d.x0 + 124, d.x1 - 7):
        d.rett(x, d.gronda_y + 10, 7, b - d.gronda_y - 10, tr.toni[1], f"trave{x}", separa=True)
    d.rett(d.x0, d.gronda_y + 48, 192, 6, tr.toni[1], "traversa", separa=True)
    segmento(d.t, (d.x0 + 8, b - 3), (d.x0 + 58, d.gronda_y + 56), 3, 3, tr, "saetta")
    d.uscio(d.x0 + 92, 32, 60, r=K["verde"], arco=False, cornice=K["legno_c"])
    d.foto(["..#..", "..#..", "#####", "..#..", "..#.."], d.x0 + 87, b - 52, {"#": "white"}, "croce", k=2)
    d.fin(d.x0 + 18, d.gronda_y + 22, 26, 22, luce=1, ante=K["verde"], fiori=("purple", "white", "pink"))
    px = d.x1 - 34                                     # la porta di lato, aperta con la luce
    m = d.qua(px - 13, b - 56, 26, 56)
    d.rett(px - 17, b - 60, 34, 60, K["legno_c"].toni[1], "stipite", separa=True)
    d.posa(m, d._tre(Rampa("orange_d", "amber", "yellow"), d.X > px + 8, (d.Y < b - 14) & (d.X < px + 2)), "luce")
    L.pezza(d.t, [(px + 13, b - 57), (px + 30, b - 50), (px + 30, b + 4), (px + 13, b)], K["verde"], "anta")
    d.posa(d.poli((px - 13, b), (px + 13, b), (px + 6, b + 9), (px - 24, b + 9)) & ((d.X + d.Y) % 2 == 0), d._tre(K["luce"], d.X < 0, d.X < 0), "alone", separa=False)
    for i in range(17):                                # i mazzi ad asciugare
        x = d.x0 + 9 + i * 11
        r = K[("foglia", "verde", "fumo_v", "erba", "ottone")[i % 5]]
        L.riga(d.t, (x, d.gronda_y + 8), (x, d.gronda_y + 13), 0.5, "brown_dd", f"spago{i}")
        for e in (-1, 0, 1):
            segmento(d.t, (x, d.gronda_y + 13), (x + e * 3.2, d.gronda_y + 24 + (i % 3) * 2), 1.4, 1.9, r, f"mazzo{i}", uniti=(f"mazzo{i}",))
    segmento(d.t, (d.x0 - 10, b), (d.x0 - 10, b - 52), 1.8, 1.6, K["legno"], "palo")      # il filo delle bende
    L.riga(d.t, (d.x0 - 10, b - 50), (d.x0 + 12, b - 54), 0.5, "ink", "filo")
    for i in range(3):
        x = d.x0 - 7 + i * 7
        L.pezza(d.t, [(x, b - 50 - i), (x + 5, b - 51 - i), (x + 5, b - 28 + i * 3), (x, b - 30 + i * 3)], K["bianco"], f"benda{i}")
        if i == 1:
            L.riga(d.t, (x + 2, b - 38), (x + 3, b - 34), 1.2, "red", f"benda{i}")
    for i, x in enumerate((px - 40, px - 24)):         # i due sgabelli e il secchio
        d.rett(x - 7, b - 11, 14, 4, K["legno_c"].toni[1 + i], f"sgabello{i}", separa=True)
        for e in (-5, 3):
            d.rett(x + e, b - 7, 3, 8, K["legno_c"].toni[0], f"sg{i}{e}", separa=True)
    sx = d.x0 + 66
    L.pezza(d.t, [(sx - 9, b - 14), (sx + 9, b - 14), (sx + 6, b), (sx - 6, b)], K["ferro"], "secchio")
    for i in range(3):
        L.punto(d.t, sx - 4 + i * 5, b - 20 - i * 5, 2.4 + i * 0.6, K["fumo"], f"vapore{i}")
    return d.fine()


def aldo():
    """La casa di Aldo Ferri: una stanza in affitto sopra la sala d'armi. Sotto, tre archi con le vetrate e due spade incrociate per
    insegna, i manichini di paglia pieni di buchi; una scala di ferro sale di fuori fino alla sua porta, l'unica finestra col letto
    rifatto e la luce accesa, e intorno a quella finestra il muro e' tutto punteggiato di stoccate."""
    d = Casa(3, 2, muro=150, sopra=36, seme=313)
    b = d.terra_y
    d.tetto_piano(d.tegole_m, K["coppi"], K["coppi_s"])
    mezzo = d.gronda_y + 70
    d.intonaco(d.qua(d.x0, d.gronda_y + 6, 192, mezzo - d.gronda_y - 6), K["calce"], "alto")
    d.ombra(d.qua(d.x0, d.gronda_y + 6, 192, 7))
    d.muro(d.qua(d.x0, mezzo, 192, b - mezzo), K["cotto"], "basso", bw=14, bh=7, varia=0.26)
    d.rett(d.x0 - 3, mezzo - 4, 198, 8, K["pietra_c"].toni[1], "marcapiano", separa=True)
    d.rett(d.x0 - 3, mezzo - 4, 198, 2, K["pietra_c"].toni[2], "marcapiano", separa=False)
    for i in range(3):                                 # la sala d'armi
        x = d.x0 + 14 + i * 47
        if i == 1:
            continue
        d.fin(x, mezzo + 16, 34, 50, arco=True, telaio=K["pietra_c"], luce=1 if i == 0 else None, nome=f"vetrata{i}")
    d.uscio(d.x0 + 78, 34, 64, r=K["rosso"], arco=True, cornice=K["pietra_c"])
    cx = d.x0 + 31                                     # l'ombra di uno che tira di scherma dietro il vetro
    for p, q, r in (((0, -30), (0, -14), 4.0), ((0, -14), (-9, -1), 2.6), ((0, -14), (8, -1), 2.6), ((0, -26), (11, -30), 1.8), ((11, -30), (19, -36), 0.7)):
        segmento(d.t, (cx + p[0] - 3, b - 12 + p[1]), (cx + q[0] - 3, b - 12 + q[1]), r, r, None, "ombra_s", separa=False, colore_fisso=colore("brown_d"))
    L.punto(d.t, cx - 3, b - 47, 4, None, "ombra_s", "brown_d", separa=False)
    sx, sy = d.x0 + 95, mezzo + 1                      # l'insegna: due spade incrociate su uno scudo
    L.pezza(d.t, [(sx - 13, sy - 14), (sx + 13, sy - 14), (sx + 13, sy + 2), (sx, sy + 17), (sx - 13, sy + 2)], K["blu"], "stemma")
    for e in (-1, 1):
        segmento(d.t, (sx - e * 15, sy + 14), (sx + e * 15, sy - 18), 1.7, 1.2, K["ferro"], f"spada{e}")
        segmento(d.t, (sx - e * 14, sy + 6), (sx - e * 7, sy + 12), 1.4, 1.4, K["ottone"], f"guardia{e}")
    wx, wy = d.x0 + 26, d.gronda_y + 20                # la finestra di Aldo e le stoccate
    v = d._dado(d.X // 3, d.Y // 3)
    colpi = d.qua(wx - 20, wy - 6, 78, 52) & (v < 0.10) & (d.X % 3 == 1) & (d.Y % 3 != 0)
    d.posa(colpi, d._tre(K["legno"], colpi, ~colpi), "stoccate", separa=False)
    d.fin(wx, wy, 32, 30, luce=1, ante=K["blu"], nome="aldo")
    segmento(d.t, (wx + 5, wy + 25), (wx + 27, wy + 25), 3, 3, K["bianco"], "letto", separa=False)
    L.punto(d.t, wx + 6, wy + 21, 2.8, K["bianco"], "cuscino", separa=False)
    d.uscio(d.x1 - 30, 26, 50, r=K["blu"], arco=False, cornice=K["legno_c"], terra=mezzo - 2, gradino=False, nome="uscio_a")
    d.fin(d.x0 + 100, wy, 24, 28, ante=K["blu"])
    d.rett(d.x1 - 58, mezzo - 3, 66, 4, colore("slate_d"), "ballatoio", separa=True)      # la scala di ferro
    for i in range(11):
        t = i / 10
        q = (d.x1 + 4 - t * 64, mezzo + 3 + t * (b - mezzo - 4))
        d.rett(int(q[0]) - 8, int(q[1]), 18, 3, K["ferro"].toni[1], f"scalino{i}", separa=True)
    for o in (0, 1):
        segmento(d.t, (d.x1 + 6, mezzo - 18), (d.x1 - 58, b - 20), 1.0, 1.0, K["nero"], "corrimano")
    for x in range(d.x1 - 56, d.x1 + 8, 8):
        segmento(d.t, (x, mezzo - 3), (x, mezzo - 17), 0.8, 0.8, K["nero"], "ringhiera", uniti=("ringhiera",))
    segmento(d.t, (d.x1 - 58, mezzo - 18), (d.x1 + 6, mezzo - 18), 1.0, 1.0, K["nero"], "ringhiera", uniti=("ringhiera",))
    for k, x in enumerate((d.x0 - 4,)):                # il manichino
        segmento(d.t, (x, b), (x, b - 22), 1.8, 1.8, K["legno"], "palo_m")
        segmento(d.t, (x, b - 20), (x, b - 38), 7.4, 8.4, K["ottone"], "paglia")
        segmento(d.t, (x - 13, b - 36), (x + 13, b - 36), 2.8, 2.8, K["ottone"], "braccia", uniti=("paglia",))
        L.punto(d.t, x, b - 50, 6.0, K["tela"], "testa_m")
        L.punto(d.t, x, b - 32, 3.4, None, "paglia", "red", separa=False)
        for i in range(7):
            q = (x - 5 + (i * 7 % 11), b - 24 - (i * 5 % 16))
            L.riga(d.t, q, q, 0.8, "brown_dd", "paglia")
    return d.fine()


def doran():
    """La casa di Doran Valgrave: un ufficio al secondo piano con la finestra illuminata tutta la notte. Un palazzo stretto di pietra
    grigia con la mansarda d'ardesia, la bottega di sotto chiusa da anni; tutte le finestre sono buie tranne una, e dietro il vetro
    c'e' lui, il cappello in testa, che guarda in strada. La targa d'ottone, la scala antincendio, un gatto sul cornicione."""
    d = Casa(2, 2, muro=196, sopra=36, seme=314)
    b = d.terra_y
    ty, gy = d.tetto_y + 18, d.gronda_y + 4             # la mansarda
    d.posa(d.poli((d.x0 + 14, ty), (d.x1 - 14, ty), (d.x1 - 10, ty + 34), (d.x0 + 10, ty + 34)), d._tre(K["ardesia_s"], d.X % 14 == 0, d.Y == ty + 1), "terrazza")
    d.tegole_m(d.poli((d.x0 + 8, ty + 34), (d.x1 - 8, ty + 34), (d.x1 + 5, gy), (d.x0 - 5, gy)), K["ardesia"], "mansarda", passo=9, fila=7)
    d.rett(d.x0 + 6, ty + 31, 116, 4, K["ferro"].toni[1], "cresta", separa=True)
    for k in range(2):                                 # gli abbaini
        x = d.x0 + 34 + k * 60
        d.muro(d.qua(x - 13, gy - 40, 26, 34), K["pietra_c"], f"abb{k}", bw=13, bh=8)
        L.pezza(d.t, [(x - 17, gy - 39), (x, gy - 52), (x + 17, gy - 39)], K["ardesia"], f"abb_t{k}")
        d.fin(x - 7, gy - 35, 14, 20, telaio=K["bianco"], nome=f"abb_f{k}")
    d.camino(d.x1 - 26, ty + 22, 14, 34, r=K["pietra"], sbuffi=0)
    d.muro(d.qua(d.x0, gy, 128, b - gy), K["pietra"], "muro", bw=20, bh=11, varia=0.3)
    d.ombra(d.qua(d.x0, gy, 128, 7))
    d.ombra(d.qua(d.x1 - 16, gy, 16, b - gy))
    d.rett(d.x0 - 4, gy - 2, 136, 6, K["pietra_c"].toni[1], "cornicione", separa=True)
    for p in range(3):
        y = gy + 16 + p * 46
        d.rett(d.x0, y + 36, 128, 4, K["pietra_c"].toni[1], f"fascia{p}", separa=True) if p < 2 else None
        for k in range(3 if p < 2 else 0):
            x = d.x0 + 14 + k * 38
            acceso = (p, k) == (1, 1)
            if acceso:                                 # la finestra di Doran, piu' larga
                d.fin(x - 6, y - 3, 34, 33, luce=1, telaio=K["bianco"], nome="doran", croce=False)
                cx = x + 13
                segmento(d.t, (cx, y + 28), (cx, y + 20), 8, 6.4, None, "sagoma", separa=False, colore_fisso=colore("brown_dd"))
                L.punto(d.t, cx, y + 12, 4.6, None, "sagoma", "brown_dd", separa=False)
                d.rett(cx - 8, y + 8, 17, 2, colore("brown_dd"), "sagoma", separa=False)
                d.rett(cx - 4, y + 3, 9, 6, colore("brown_dd"), "sagoma", separa=False)
                for i in range(3):
                    L.riga(d.t, (cx + 9 + i, y + 10 - i * 4), (cx + 10 + i, y + 9 - i * 4), 0.8, "cream", "sagoma")
                L.riga(d.t, (cx - 14, y - 2), (cx - 14, y + 29), 0.8, "cream", "sagoma")
            else:
                d.fin(x, y, 22, 28, telaio=K["bianco"], nome=f"buia{p}{k}")
                if (p + k) % 2:
                    d.posa(d.qua(x, y, 22, 12), d._tre(K["carta"], d.Y % 3 == 0, d.Y % 3 == 1), f"tapparella{p}{k}", separa=False)
    y = b - 58                                         # la bottega chiusa
    d.rett(d.x0 - 2, y - 6, 132, 8, K["nero"].toni[2], "insegna_v", separa=True)
    sar = d.qua(d.x0 + 8, y + 6, 62, 46)
    d.posa(sar, d._tre(K["grigio"], d.Y % 5 == 0, d.Y % 5 == 1), "saracinesca")
    L.pezza(d.t, [(d.x0 + 24, y + 16), (d.x0 + 46, y + 14), (d.x0 + 47, y + 33), (d.x0 + 25, y + 35)], K["carta"], "avviso")
    for i in range(3):
        L.riga(d.t, (d.x0 + 28, y + 20 + i * 4), (d.x0 + 42 - i * 3, y + 19 + i * 4), 0.6, "slate", "avviso")
    d.uscio(d.x1 - 28, 28, 50, r=K["verde"], arco=False, cornice=K["pietra_c"])
    d.rett(d.x1 - 52, y + 20, 9, 12, K["ottone"].toni[1], "targa", separa=True)
    for i in range(2):
        d.rett(d.x1 - 50, y + 23 + i * 4, 5, 1, colore("brown_d"), "targa", separa=False)
    for k in range(3):                                 # la scala antincendio
        yy = gy + 40 + k * 46
        if k < 2:
            d.rett(d.x1 - 4, yy, 18, 3, colore("slate_d"), f"piano{k}", separa=True)
            d.scala(d.x1 - 2, yy + 46, d.x1 + 4, yy + 3, larga=7, passo=7, r=K["nero"], nome=f"antinc{k}")
    gx, gyy = d.x0 + 18, gy - 4                        # il gatto sul cornicione
    segmento(d.t, (gx, gyy - 4), (gx + 9, gyy - 5), 4.0, 3.4, K["nero"], "gatto")
    L.punto(d.t, gx - 3, gyy - 10, 3.6, K["nero"], "gatto", uniti=("gatto",))
    for e in (-5, -1):
        segmento(d.t, (gx + e, gyy - 12), (gx + e - 0.4, gyy - 16), 1.2, 0.5, K["nero"], "gatto", uniti=("gatto",))
    for e in (-4.4, -1.8):
        L.riga(d.t, (gx + e, gyy - 10), (gx + e, gyy - 10), 0.6, "yellow", "gatto")
    segmento(d.t, (gx + 12, gyy - 4), (gx + 15, gyy + 9), 1.5, 1.0, K["nero"], "coda_g")
    x = d.x0 - 7                                       # il lampione di strada
    segmento(d.t, (x, b), (x, b - 60), 2.2, 1.4, K["nero"], "lampione")
    d.lanterna(x, b - 66, 1.1, nome="lume")
    return d.fine()


def giocatore():
    """La casa di Enel, l'impiegato della dogana: la facciata e' una pagina del suo registro, assi chiare con le righe azzurre e il
    margine rosso; il tetto verde a capanna con la penna d'oca come banderuola. Alla finestra accesa lo scrittoio col libro bianco
    aperto e la lampada; accanto alla porta la cassa senza mittente, aperta, con la paglia fuori e il coperchio con l'etichetta vuota."""
    d = Casa(3, 2, muro=132, sopra=50, seme=315)
    b, cima = d.terra_y, 70
    ay = d.tetto_capanna(d.tegole_m, K["verde"], Rampa("navy", "teal_d", "green_d"), cima)
    tim = d.timpano(cima - 1)
    righe = d.Y % 11
    d.posa(tim, d._tre(Rampa("tan", "cream", "white"), tim & (righe == 10), righe == 0), "muro", uniti=("tetto_t",))
    d.posa(tim & (righe == 9), d._tre(K["azzurro"], tim, ~tim), "muro", separa=False)              # le righe del quaderno
    for q in (d.x0 - 8, d.x1 + 8):                     # la tavola di gronda davanti al muro
        segmento(d.t, (d.cx, d.gronda_y - cima), (q, d.gronda_y + 8 * cima // 96), 2.8, 2.8, K["legno"], "gronda", uniti=("gronda",))
    d.ombra(tim & d.poli((d.x0, d.gronda_y + 12), (d.cx, d.gronda_y - cima + 14), (d.x1, d.gronda_y + 12), (d.x1, d.gronda_y - 2), (d.cx, d.gronda_y - cima), (d.x0, d.gronda_y - 2)))
    d.rett(d.x0 + 18, d.gronda_y - 4, 2, b - d.gronda_y + 4, colore("red"), "margine", separa=False)       # il margine rosso
    d.muro(d.qua(d.x0, b - 16, 192, 17), K["pietra"], "zoccolo", bw=20, bh=8, uniti=("muro",))
    for x in (d.x0, d.x1 - 6):
        d.rett(x, d.gronda_y + 2, 6, b - d.gronda_y - 18, K["legno"].toni[1], f"canto{x}", separa=True)
    # la soffitta: una finestra tonda, coi registri vecchi accatastati dietro il vetro
    y = d.gronda_y - 18
    d.posa(d.ell(d.cx, y, 15, 15), d._tre(K["verde"], d.X > d.cx + 8, d.X < d.cx - 6), "occhio")
    d.posa(d.ell(d.cx, y, 11, 11), d._tre(K["vetro"], d.Y < y - 6, (d.X - d.cx + d.Y - y) % 17 < 3), "occhio", separa=False)
    for i, r in enumerate(("rosso", "blu", "legno_c")):
        d.posa(d.qua(d.cx - 7 + i, y + 7 - i * 4, 13 - i * 2, 4) & d.ell(d.cx, y, 11, 11), d._tre(K[r], d.X % 7 == 0, d.X % 7 < 3), "occhio", separa=False)
    d.posa(d.ell(d.cx, y, 11, 11) & (d.X == d.cx), d._tre(K["verde"], tim, ~tim), "occhio", separa=False)
    # piano di sopra: due finestre, spente (abita solo)
    for x in (d.x0 + 40, d.x1 - 60):
        d.fin(x, d.gronda_y + 14, 20, 26, telaio=K["verde"], ante=K["verde"])
    # la finestra dello scrittoio, larga e accesa
    x, y, w, h = d.x0 + 26, b - 62, 40, 34
    d.fin(x, y, w, h, luce=1, telaio=K["legno"], croce=False, nome="studio")
    d.rett(x, y + h - 9, w, 9, colore("brown_d"), "studio", separa=False)                          # il piano dello scrittoio
    d.rett(x, y + h - 9, w, 1, colore("brown"), "studio", separa=False)
    L.pezza(d.t, [(x + 10, y + h - 16), (x + 19, y + h - 13), (x + 19, y + h - 6), (x + 9, y + h - 8)], K["bianco"], "libro")
    L.pezza(d.t, [(x + 19, y + h - 13), (x + 28, y + h - 16), (x + 29, y + h - 8), (x + 19, y + h - 6)], K["bianco"], "libro", uniti=("libro",))
    for i in range(2):
        d.rett(x + 12, y + h - 13 + i * 3, 5, 1, colore("slate"), "libro", separa=False)
    segmento(d.t, (x + 28, y + h - 10), (x + 34, y + h - 26), 0.9, 2.2, K["bianco"], "penna")       # la penna, che scrive da sola
    segmento(d.t, (x + 5, y + h - 9), (x + 5, y + h - 14), 2.6, 1.6, K["ottone"], "lampada")
    d.posa(d.ell(x + 5, y + h - 19, 4, 5), d._tre(K["luce"], d.X > x + 7, d.Y < y + h - 19), "lampada_v")
    # la porta, con la cassetta delle lettere e il numero di registro
    px = d.cx + 2                                      # la soglia e' la casella di mezzo
    d.uscio(px, 34, 58, r=K["blu"], arco=True, cornice=K["legno_c"])
    d.rett(px - 7, b - 27, 14, 4, K["ottone"].toni[1], "buca", separa=True)
    d.rett(px - 5, b - 26, 10, 1, colore("brown_dd"), "buca", separa=False)
    d.rett(px - 9, b - 76, 18, 9, K["ottone"].toni[1], "targa", separa=True)
    for i in range(3):
        d.rett(px - 6 + i * 5, b - 73, 2, 4, colore("brown_d"), "targa", separa=False)
    d.lanterna(px + 30, b - 62, 0.95, catena=5, nome="lume")
    # la cassa senza mittente
    cx, w = d.x1 - 52, 34
    d.cassa(cx, b + 4, w, 21, nome="cassa_m")
    d.posa(d.qua(cx + 3, b - 18, w - 6, 4), d._tre(K["nero"], tim, ~tim), "cassa_m", separa=False)
    for i in range(9):                                 # la paglia dell'imballo
        q = cx + 3 + i * 3.4
        segmento(d.t, (q, b - 15), (q + (i * 7 % 5 - 2) * 1.6, b - 22 - i * 5 % 4), 0.9, 0.7, K["ottone"], "paglia", uniti=("paglia",))
    L.pezza(d.t, [(cx + w + 1, b + 4), (cx + w + 5, b + 4), (cx + w + 13, b - 24), (cx + w + 9, b - 25)], K["legno_c"], "coperchio")
    L.pezza(d.t, [(cx + 10, b - 11), (cx + 24, b - 11), (cx + 24, b - 3), (cx + 10, b - 3)], K["bianco"], "etichetta")
    # la banderuola: una penna d'oca
    segmento(d.t, (d.cx, ay - 2), (d.cx, ay - 40), 1.6, 1.1, K["ferro"], "asta")
    L.punto(d.t, d.cx, ay - 3, 3.4, K["ferro"], "asta", uniti=("asta",))
    segmento(d.t, (d.cx - 19, ay - 34), (d.cx + 6, ay - 37), 0.9, 1.2, K["ottone"], "banderuola")
    segmento(d.t, (d.cx + 5, ay - 37), (d.cx + 24, ay - 43), 4.4, 1.4, K["bianco"], "piuma")
    d.camino(d.x1 - 44, d.gronda_y - 34, 18, 34, r=K["mattone"], sbuffi=3)
    return d.fine()


CASE = {n: f for n, f in (("mirco", mirco), ("sidon", sidon), ("vesna", vesna), ("aldo", aldo), ("ottavia", ottavia), ("bruno", bruno), ("lena", lena), ("doran", doran),
                          ("rosalba", rosalba), ("bram", bram), ("fenwick", fenwick), ("greta", greta), ("orsolya", orsolya), ("dario", dario), ("giocatore", giocatore))}
