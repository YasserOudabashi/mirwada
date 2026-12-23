"""Disegno comune delle bestie a quattro zampe (fauna e nemici): lo scheletro Quadrupede e l'ordine delle parti.
Ogni specie ha il suo modulo con CORPO, R, M, TESTA (e APERTA), B (misure e coda) ed EXTRA (pezzi suoi: zanne,
corna, chele, aculei...). Come Enel per gli umani: lo scheletro e' comune, il disegno e' della specie.

B: zampa (raggio coscia anteriore, posteriore, stinco), corpo (raggio anche, spalle), collo (raggio o 0), coda
("folta", "corta", "sottile", "fiocco", "nessuna"), pancia (True: pancia chiara sotto), testa_dy (spostamento della
testa sullo schermo), macchie (n di macchie chiare sul dorso).
"""
import math

import numpy as np

from ..pixel import colore, griglia, segmento

SANGUE = {"r": colore("red"), "R": colore("red_d"), "p": colore("pink")}
LAMPO = ["..w..", ".wYw.", "wYWYw", ".wYw.", "..w.."]


def disegna(tela, v, g, posa, st):
    R, B = st.R, st.B
    parti = []
    vis = v.lato_visibile()
    za, zp, zs = B.get("zampa", (2.2, 2.8, 1.2))
    for nome in ("ant", "post"):
        for lato in "lr":
            def zampa(nome=nome, lato=lato):
                p = [v.xy(g[f"{nome}_{lato}_{i}"]) for i in range(4)]
                r = R["manto"] if lato == vis or vis is None else R["manto_scuro"]
                segmento(tela, p[0], p[1], za if nome == "ant" else zp, zs + 0.4, r, f"{nome}_{lato}")
                segmento(tela, p[1], p[2], zs + 0.2, zs, r, f"{nome}_{lato}")
                segmento(tela, p[2], p[3], zs + 0.1, zs, R["piede"], f"{nome}_{lato}")
            parti.append((v.prof(g[f"{nome}_{lato}_1"]) + (0.4 if lato == vis else 0), 0, zampa))

    tipo = B.get("coda", "corta")
    if tipo != "nessuna":
        def coda():
            a, b, c = (v.xy(g[f"coda_{i}"]) for i in range(3))
            rc = R.get("coda", R["manto"])
            if tipo == "folta":
                segmento(tela, a, b, 1.8, 3.0, rc, "coda")
                segmento(tela, b, c, 3.0, 1.0, rc, "coda", uniti=("coda",))
                segmento(tela, ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2), c, 1.6, 0.8, R.get("punta", rc), "coda",
                         uniti=("coda",), separa=False)
            elif tipo == "sottile":
                segmento(tela, a, b, 1.0, 0.8, rc, "coda")
                segmento(tela, b, c, 0.8, 0.5, rc, "coda", uniti=("coda",))
            elif tipo == "fiocco":
                m = (a[0] * 0.5 + b[0] * 0.5, a[1] * 0.5 + b[1] * 0.5)
                segmento(tela, a, m, 1.4, 1.6, rc, "coda")
                segmento(tela, m, m, 1.8, 1.8, R.get("punta", rc), "coda", uniti=("coda",))
            else:                                   # corta
                m = (a[0] * 0.6 + b[0] * 0.4, a[1] * 0.6 + b[1] * 0.4)
                segmento(tela, a, m, 1.4, 1.0, rc, "coda")
        parti.append((v.prof(g["coda_1"]), 0.5, coda))

    def corpo():
        a, s = v.xy(g["anche"]), v.xy(g["spalle"])
        ra, rs = B.get("corpo", (4.0, 4.6))
        arco = posa.get("arco", 0)
        if arco:                                     # la schiena si inarca (in su) o si stende: il corpo in due pezzi
            m, rm = v.xy((g["anche"] + g["spalle"]) / 2 + g["su"] * arco), (ra + rs) / 2
            segmento(tela, a, m, ra, rm, R["manto"], "corpo", piatto=0.2)
            segmento(tela, m, s, rm, rs, R["manto"], "corpo", piatto=0.2)
        else:
            segmento(tela, a, s, ra, rs, R["manto"], "corpo", piatto=0.2)
        if B.get("pancia") and v.dir != "up":
            pa, ps = v.xy(g["anche"] - g["su"] * ra * 0.5), v.xy(g["spalle"] - g["su"] * rs * 0.5)
            segmento(tela, pa, ps, ra * 0.45, rs * 0.45, R["pancia"], "pancia", uniti=("corpo",), separa=False)
        if B.get("macchie") and v.dir != "down":
            for k in range(B["macchie"]):
                p = g["anche"] + (g["spalle"] - g["anche"]) * (0.2 + k * 0.6 / B["macchie"]) + g["su"] * ra * 0.6 + \
                    np.array([(k % 2 - 0.5) * 1.6, 0, 0])
                x, y = v.xy(p)
                griglia(tela, ["c"], {"c": R["pancia"].toni[2]}, int(round(x)), int(round(y)), f"macchia{k}",
                        separa=False)
        if B.get("collo"):
            segmento(tela, s, v.xy(g["testa"]), B["collo"], B["collo"] * 0.8, R["manto"], "collo", uniti=("corpo",))
    parti.append((v.prof((g["anche"] + g["spalle"]) / 2), 1, corpo))

    def testa():
        aperta = posa.get("bocca", 0) > 0.5 and hasattr(st, "APERTA")
        fonte = st.APERTA if aperta else st.TESTA
        if v.dir in ("left", "right"):
            righe, spec = fonte.get("left", st.TESTA["left"]), v.dir == "right"
        else:
            righe, spec = fonte.get(v.dir, st.TESTA[v.dir]), False
        gira = (1 if v.dir != "right" else 3) if (abs(posa.get("cade", 0)) > 50 or posa.get("bruca", 0) > 0.6) \
            and v.dir in ("left", "right") else 0
        x, y = v.xy(g["testa"])
        w, h = len(righe[0]), len(righe)
        if gira:
            w, h = h, w
        dx = {"left": -B.get("muso", 2), "right": B.get("muso", 2)}.get(v.dir, 0)
        mappa = st.M
        if posa.get("lampo_occhi"):
            mappa = {**st.M, "K": colore("yellow"), "E": colore("white")}
        if posa.get("senza_luna"):                  # morto: occhi spenti
            mappa = {**st.M, "E": colore("slate_d")}
        griglia(tela, righe, mappa, int(round(x - w / 2 + dx)), int(round(y - h / 2 + B.get("testa_dy", 0))), "testa",
                specchia=spec, ruota=gira, uniti=("collo", "corpo"))
    parti.append((v.prof(g["testa"]) + (8.0 if v.dir == "up" else 2.0), 3, testa))

    for extra in getattr(st, "EXTRA", ()):
        parti.append(extra(tela, v, g, posa))

    if posa.get("erba"):                          # il ciuffo che strappa brucando
        def ciuffo():
            x, y = v.xy(np.array([0.0, g["testa"][1] + 1.5, 0.0]))
            for dx in (-2, 0, 2):
                segmento(tela, (x + dx, y + 1), (x + dx * 1.5, y - 2.2 - posa["erba"]), 0.6, 0.5, None, "erba", separa=False,
                         colore_fisso=colore("green_m" if dx else "green"))
        parti.append((v.prof(g["testa"]) + (2.2 if v.dir != "up" else -1.0), 3.4, ciuffo))
    zolle = posa.get("zolle", 0)
    if zolle:                                      # la terra che schizza (scava, raspa, grufola): da dove, verso dove, quanto
        da, verso, t = zolle

        def terra():
            for i, (dx, dy, dz) in enumerate(((-3, 3, 4), (2.5, 7, 10), (4, 1, 6), (-2, 11, 7), (0.5, 8, 2))):
                h = dz * 4 * t * (1 - t) + 0.8
                x, y = v.xy(np.array([dx * (0.6 + t), da + verso * dy * (0.4 + t), h]))
                r = 1.4 if i % 2 else 1.0
                segmento(tela, (x, y), (x, y), r, r, None, f"zolla{i}", separa=False,
                         colore_fisso=colore("brown_d" if i % 2 else "brown"))
        parti.append((v.prof(np.array([0.0, da, 0.0])) + 1.0, 4, terra))

    if posa.get("lampo_occhi") and v.dir != "up":   # il tell: bagliore attorno agli occhi
        def bagliore():
            x, y = v.xy(g["testa"])
            dx = {"left": -B.get("muso", 2) - 2, "right": B.get("muso", 2) + 2}.get(v.dir, 0)
            for px in ((-3, 3) if v.dir == "down" else (0,)):
                griglia(tela, LAMPO, {"w": colore("yellow"), "Y": colore("white"), "W": colore("white")},
                        int(round(x + dx + px - 2)), int(round(y - 3 + B.get("testa_dy", 0))), "bagliore", separa=False)
        parti.append((99, 8, bagliore))
    sangue = posa.get("sangue", 0)
    if sangue:
        def gocce():
            c = (g["anche"] + g["spalle"]) / 2 + g["su"] * 2
            for i, (dx, dz) in enumerate(((1.0, 0.6), (1.6, -0.2), (0.6, 1.2), (2.0, 0.4), (1.3, -0.8))):
                p = c + np.array([(i - 2) * 2.2 * sangue, -dx * sangue * 2.0, 2.0 + dz * sangue * 3.0])
                x, y = v.xy(p)
                griglia(tela, ["pr", "rR"] if i % 2 else [".r.", "rRr", ".R."], SANGUE, int(round(x)), int(round(y)),
                        "sangue", separa=False)
        parti.append((99, 7, gocce))
    pozza = posa.get("pozza", 0)
    if pozza:
        def pozza_a_terra():
            x, y = v.xy((g["anche"] + g["spalle"]) / 2 * np.array([1, 1, 0]))
            segmento(tela, (x - pozza * 2.6, y), (x + pozza * 2.6, y), pozza * 1.3, pozza * 1.3, R["sangue"], "pozza",
                     separa=False)
        parti.append((-99, -9, pozza_a_terra))

    for _, _, f in sorted(parti, key=lambda p: (p[0], p[1])):
        f()


# --- Pose (US-8C21): ogni animale ha il suo gesto da fermo e la sua andatura -------------------------------------------
# Una posa per fotogramma, ai tempi esatti (fauna: idle 4, fuga 6; nemici: come nemico_base). Le andature si calcolano:
# ogni zampa ha la sua fase, un tratto di appoggio (scorre all'indietro col piede a terra) e uno di volo (torna avanti
# piegata); quando nessuna zampa tocca terra il corpo e' in aria.
FERMO = dict(ant_l=(0, 2, 0), ant_r=(0, 2, 0), post_l=(0, 2, 0), post_r=(0, 2, 0), coda=(10, 0))


NEUTRO = dict(FERMO, piega=0, testa=(0, 0), avanti=0, bob=0, volo=0, arco=0, bruca=0.0, bruca_z=3.0, cade=0, bocca=0,
              sangue=0, pozza=0, a_terra=True, lampo_occhi=False, senza_luna=False, erba=0, zolle=None, corna_avanti=0.0, ghianda=0, testa_off=None, per_vista={})


def serie(pose, ciclo=True):
    """Le pose una per fotogramma: ognuna dice tutte le chiavi (niente passa da una all'altra)."""
    n = len(pose)
    return {"chiavi": [(i / n if ciclo else i / (n - 1), {**NEUTRO, **p}) for i, p in enumerate(pose)]}


# fase di ogni zampa (a che punto del ciclo tocca terra), quanto resta in appoggio, a che punto cade il primo fotogramma
ANDATURE = {
    "galoppo": (dict(post_l=0.0, post_r=0.1, ant_l=0.5, ant_r=0.6), 0.30, 0.11),    # dietro, disteso in aria, davanti, raccolto
    "balzi": (dict(post_l=0.0, post_r=0.03, ant_l=0.55, ant_r=0.62), 0.20, 0.02),   # tutte e due le posteriori insieme, volo lungo
    "trotto": (dict(ant_l=0.0, post_r=0.0, ant_r=0.5, post_l=0.5), 0.45, 0.13),     # in diagonale, due a due
    "passo": (dict(post_l=0.0, ant_l=0.25, post_r=0.5, ant_r=0.75), 0.64, 0.05),    # una alla volta, sempre tre a terra
}


def _zampa(fase, appoggio, ampia, alza, davanti):
    fase %= 1.0
    if fase < appoggio:
        return (ampia * (1 - 2 * fase / appoggio), 2, 0 if davanti else 4)
    s = (fase - appoggio) / (1 - appoggio)
    su = math.sin(math.pi * s)
    a = -ampia + 2 * ampia * s * s * (3 - 2 * s)
    return (a + su * alza * 0.3, 2, -su * alza if davanti else su * alza * 0.8 + 4)


def andatura(nome, n=6, ampia=34, dietro=None, alza=70, alto=3.0, becco=8, coda=(40, 0), testa=0, arco=0.0, dondola=0, **resto):
    """Un ciclo di corsa in `n` fotogrammi. ampia/dietro: quanto oscillano le zampe davanti e dietro; alza: quanto si
    piegano tornando avanti; alto: il volo in pixel; becco: quanto il corpo beccheggia; arco: la schiena che si inarca
    raccolta e si stende in volo; dondola: la testa di qua e di la'."""
    fasi, appoggio, primo = ANDATURE[nome]
    a_terra = lambda t: any((t - f) % 1.0 < appoggio for f in fasi.values())
    pose = []
    for i in range(n):
        t = (i / n + primo) % 1.0
        p = {z: _zampa(t - f, appoggio, ampia if z.startswith("ant") else (dietro or ampia), alza, z.startswith("ant"))
             for z, f in fasi.items()}
        volo = 0.0
        if not a_terra(t):                           # a che punto del volo siamo
            giu = next(d for d in range(1, 101) if a_terra((t - d / 100) % 1.0))
            su = next(d for d in range(1, 101) if a_terra((t + d / 100) % 1.0))
            u = giu / (giu + su)
            volo = alto * (0.45 + 0.55 * 4 * u * (1 - u)) * min(1.0, (giu + su) / 16)
        onda = math.cos(2 * math.pi * (t - 0.2))      # -1..1: davanti in su quando spingono le posteriori
        disteso = math.cos(2 * math.pi * (t - 0.44))  # 1 quando e' lungo in aria, -1 raccolto
        due = math.sin(4 * math.pi * t) if nome in ("trotto", "passo") else onda
        pose.append(dict(p, volo=volo, piega=-becco * (onda if nome not in ("trotto", "passo") else due * 0.4),
                         arco=-arco * disteso, coda=(coda[0] + 10 * due, coda[1] + 14 * math.sin(2 * math.pi * t)),
                         testa=(testa + becco * 0.6 * due, dondola * math.sin(2 * math.pi * t)), **resto))
    return serie(pose)


def seduto(corpo, post=(74, 10, 112), ant=(-8, 2, 0)):
    """Seduto: le posteriori piegate sotto, le anteriori dritte. L'inclinazione del corpo si trova da sola, cosi' i
    piedi davanti e dietro toccano terra insieme."""
    def scarto(piega):
        g = corpo.giunture(dict(piega=piega, a_terra=False, post_l=post, post_r=post, ant_l=ant, ant_r=ant))
        return g["ant_l_2"][2] - g["post_l_2"][2]
    basso, alto = -80.0, 0.0
    for _ in range(30):
        m = (basso + alto) / 2
        basso, alto = (m, alto) if scarto(m) > 0 else (basso, m)
    return dict(piega=(basso + alto) / 2, post_l=post, post_r=post, ant_l=ant, ant_r=ant)


def ritto(piega=-76, zampe=(38, 6, -50), post=(4, 6, 8)):
    """In piedi sulle zampe di dietro, quelle davanti che penzolano sul petto."""
    return dict(piega=piega, post_l=post, post_r=post, ant_l=zampe, ant_r=zampe)


def steso(**p):
    """Rovesciato sul fianco. Di profilo si vede sempre la schiena (verso destra cade dall'altra parte: e' lo specchio);
    da davanti e da dietro le zampe vengono verso chi guarda: sta un poco piu' su, dentro la cella."""
    return dict(p, per_vista={"down": {"volo": 3.2}, "up": {"volo": 3.2}, "right": {"cade": -p["cade"]}})


def fauna(idle, fuga):
    assert len(idle) == 4 and len(fuga["chiavi"]) == 6
    return {"idle": serie(idle), "fuga": fuga}
