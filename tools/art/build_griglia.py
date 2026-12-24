#!/usr/bin/env python3
"""Figure a griglia (scelte artistiche del 2026-11-18): pixel art su scheletro, una figura per file in griglia/figure/.

    python tools/art/build_griglia.py                       # tutte le figure a griglia
    python tools/art/build_griglia.py --only personaggio
    python tools/art/build_griglia.py --effetti             # effetti unici -> assets/vfx/
    python tools/art/build_griglia.py --mosse               # effetti delle mosse dei boss -> assets/vfx/mossa_*.png
    python tools/art/build_griglia.py --edifici             # edifici a griglia -> arte/prova/ (da giudicare)
    python tools/art/build_griglia.py --oggetti             # un'icona per ogni oggetto -> assets/icone/oggetti/propri/
    python tools/art/generate_all.py --only personaggio     # poi in assets/ (con il tell del nemico)

Scrive arte/sprite/<categoria>[_<aspetto>]_<anim>.png (frame in colonne, direzioni in righe down, up, left, right)
e un foglio di controllo ingrandito in arte/revisione/griglia_<id>.png. Frame, tempi e loop da data/animations.json;
le pose dalle chiavi della figura. Niente caso: stessi file, stessi PNG.
"""
import argparse
import importlib
import glob
import json
import multiprocessing
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from griglia.corpo import DIREZIONI, Vista  # noqa: E402
from griglia.pixel import Tela, foglio  # noqa: E402
from griglia.pose import frame  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "arte", "sprite")
REV = os.path.join(ROOT, "arte", "revisione")
PROVA = os.path.join(ROOT, "arte", "prova")          # versioni da scegliere: non vanno nel gioco

# id -> (modulo in griglia/figure, categoria di animations.json, aspetto: "" per il foglio base della categoria)
FIGURE = {
    "personaggio": ("personaggio", "personaggio", ""),
    "lupo_della_luna": ("lupo_della_luna", "nemico_base", "lupo_della_luna"),
    "mercante": ("mercante", "personaggio", "mercante"),
    "cervo": ("cervo", "fauna", "cervo"),
    "rivale": ("rivale", "personaggio", "rivale"),
    "lepre": ("lepre", "fauna", "lepre"),
    "volpe": ("volpe", "fauna", "volpe"),
    "cinghiale": ("cinghiale", "fauna", "cinghiale"),
    "capra": ("capra", "fauna", "capra"),
    "orso": ("orso", "fauna", "orso"),
    "scheletro_catacombe": ("scheletro_catacombe", "nemico_base", "scheletro_catacombe"),
    "pirata_naufrago": ("pirata_naufrago", "nemico_base", "pirata_naufrago"),
    "soldato_caduto": ("soldato_caduto", "nemico_base", "soldato_caduto"),
    "ratto_delle_fogne": ("ratto_delle_fogne", "nemico_base", "ratto_delle_fogne"),
    "granchio_corazzato": ("granchio_corazzato", "nemico_base", "granchio_corazzato"),
    "re_dei_ratti": ("re_dei_ratti", "boss_re_dei_ratti", ""),
    "doran": ("doran", "personaggio", "investigatore"),
    "vesna": ("vesna", "personaggio", "guaritrice"),
    "tagliaborse": ("tagliaborse", "nemico_base", "tagliaborse"),
    "scaricatore_ubriaco": ("scaricatore_ubriaco", "nemico_base", "scaricatore_ubriaco"),
    "guardia_corrotta": ("guardia_corrotta", "nemico_base", "guardia_corrotta"),
    "devoto_fuori_controllo": ("devoto_fuori_controllo", "nemico_base", "devoto_fuori_controllo"),
    "contrabbandiere_balestra": ("contrabbandiere_balestra", "nemico_base", "contrabbandiere_balestra"),
    "alfiere_spettrale": ("alfiere_spettrale", "nemico_base", "alfiere_spettrale"),
    "custode_della_cripta": ("custode_della_cripta", "nemico_base", "custode_della_cripta"),
    "lettore_proibito": ("lettore_proibito", "nemico_base", "lettore_proibito"),
    "cervo_corna_rosse": ("cervo_corna_rosse", "nemico_base", "cervo_corna_rosse"),
    "belva_dei_moli": ("belva_dei_moli", "nemico_base", "belva_dei_moli"),
    "corvo_della_battaglia": ("corvo_della_battaglia", "nemico_base", "corvo_della_battaglia"),
    "ombra_strisciante": ("ombra_strisciante", "nemico_base", "ombra_strisciante"),
    "colosso_arrugginito": ("colosso_arrugginito", "nemico_base", "colosso_arrugginito"),
    "capitano_senza_riposo": ("capitano_senza_riposo", "nemico_base", "capitano_senza_riposo"),
    "germoglio_spinoso": ("germoglio_spinoso", "nemico_base", "germoglio_spinoso"),
    "guardiana_delle_radici": ("guardiana_delle_radici", "nemico_base", "guardiana_delle_radici"),
    "sciame_di_spore": ("sciame_di_spore", "nemico_base", "sciame_di_spore"),
    "madre_dei_lupi": ("madre_dei_lupi", "nemico_base", "madre_dei_lupi"),
    "scrivano_di_carta": ("scrivano_di_carta", "nemico_base", "scrivano_di_carta"),
    "automa_custode": ("automa_custode", "nemico_base", "automa_custode"),
    "glifo_vivente": ("glifo_vivente", "nemico_base", "glifo_vivente"),
    "bibliotecario_muto": ("bibliotecario_muto", "nemico_base", "bibliotecario_muto"),
    "custode_del_sapere": ("custode_del_sapere", "nemico_base", "custode_del_sapere"),
    "maschera_senza_volto": ("maschera_senza_volto", "nemico_base", "maschera_senza_volto"),
    "viandante_delle_porte": ("viandante_delle_porte", "nemico_base", "viandante_delle_porte"),
    "marionetta_del_teatro": ("marionetta_del_teatro", "nemico_base", "marionetta_del_teatro"),
    "ladro_di_tempo": ("ladro_di_tempo", "nemico_base", "ladro_di_tempo"),
    "il_doppio": ("il_doppio", "nemico_base", "il_doppio"),
    "melma": ("melma", "nemico_base", "melma"),
    "pipistrello_cieco": ("pipistrello_cieco", "nemico_base", "pipistrello_cieco"),
    "gabbiano_ladro": ("gabbiano_ladro", "nemico_base", "gabbiano_ladro"),
    "voce_dell_acqua": ("voce_dell_acqua", "nemico_base", "voce_dell_acqua"),
    "barca_fantasma": ("barca_fantasma", "nemico_base", "barca_fantasma"),
    "brigante": ("brigante", "nemico_base", "brigante"),
    "coccodrillo_di_strada": ("coccodrillo_di_strada", "nemico_base", "coccodrillo_rapper"),
    "mirco": ("mirco", "personaggio", "amico"),
    "ottavia": ("ottavia", "personaggio", "archivista"),
    "bruno": ("bruno", "personaggio", "contrabbandiere"),
    "lena": ("lena", "personaggio", "bambina"),
    "rosalba": ("rosalba", "personaggio", "erborista"),
    "bram": ("bram", "personaggio", "fabbro"),
    "fenwick": ("fenwick", "personaggio", "fabbro_b"),
    "greta": ("greta", "personaggio", "mercante_b"),
    "dario": ("dario", "personaggio", "scavatore"),
    "orsolya": ("orsolya", "personaggio", "alchimista"),
    "soglia_01": ("soglia_01", "personaggio", "soglia_01"),
    "soglia_02": ("soglia_02", "personaggio", "soglia_02"),
    "soglia_03": ("soglia_03", "personaggio", "soglia_03"),
    "soglia_04": ("soglia_04", "personaggio", "soglia_04"),
    "soglia_05": ("soglia_05", "personaggio", "soglia_05"),
    "soglia_06": ("soglia_06", "personaggio", "soglia_06"),
    "soglia_07": ("soglia_07", "personaggio", "soglia_07"),
    "soglia_08": ("soglia_08", "personaggio", "soglia_08"),
    "soglia_09": ("soglia_09", "personaggio", "soglia_09"),
    "soglia_10": ("soglia_10", "personaggio", "soglia_10"),
    "popolano_a": ("popolano_a", "personaggio", "popolano_a"),
    "popolano_b": ("popolano_b", "personaggio", "popolano_b"),
    "popolano_c": ("popolano_c", "personaggio", "popolano_c"),
    "soglia": ("soglia", "personaggio", "soglia"),
    "cavallo": ("cavallo", "fauna", "cavallo"),
    "mucca": ("mucca", "fauna", "mucca"),
    "pecora": ("pecora", "fauna", "pecora"),
    "maiale": ("maiale", "fauna", "maiale"),
    "cane": ("cane", "fauna", "cane"),
    "gatto": ("gatto", "fauna", "gatto"),
    "tasso": ("tasso", "fauna", "tasso"),
    "riccio": ("riccio", "fauna", "riccio"),
    "scoiattolo": ("scoiattolo", "fauna", "scoiattolo"),
    "lontra": ("lontra", "fauna", "lontra"),
    "lupo_cinereo": ("lupo_cinereo", "pet", "lupo_cinereo"),
    "corvo_veggente": ("corvo_veggente", "pet", "corvo_veggente"),
    "capra_lunare": ("capra_lunare", "pet", "capra_lunare"),
    "arma_luce": ("arma_luce", "personaggio", "arma_luce"),
    "gigante": ("gigante", "personaggio", "gigante"),
    "madre_delle_radici": ("madre_delle_radici", "boss_madre_delle_radici", ""),
    "archivista_capo": ("archivista_capo", "boss_archivista_capo", ""),
    "custode_senza_nome": ("custode_senza_nome", "boss_custode_senza_nome", ""),
    "gigante_sul_trono": ("gigante_sul_trono", "boss_gigante_sul_trono", ""),
    "burattinaio": ("burattinaio", "boss_burattinaio", ""),
    "figura_nera": ("figura_nera", "boss_figura_nera", ""),
    "ammiraglia_vuota": ("ammiraglia_vuota", "boss_ammiraglia_vuota", ""),
    "uscio": ("uscio", "boss_belva_dei_moli", ""),
    "coccodrillo_rapper": ("coccodrillo_rapper", "boss_coccodrillo_rapper", ""),
}


def rendi(mod, posa, direzione, lato):
    if "per_vista" in posa:                      # valori diversi per direzione (chi e' sdraiato resta nella cella)
        posa = {**posa, **posa["per_vista"].get(direzione, {})}
    t = Tela(lato, lato)
    v = Vista(direzione, cx=lato / 2, piedi=getattr(mod, "PIEDI", 54) * lato / 64)
    g = mod.CORPO.giunture(posa)
    mod.disegna(t, v, g, posa)
    t.contorno()
    im = t.immagine()
    if posa.get("scia"):                         # copie scure dietro (la schivata "ombra"): sagome piene, sotto
        fondo = Image.new("RGBA", im.size)
        for k in range(int(posa["scia"]), 0, -1):
            p2 = dict(posa, scia=0, avanti=posa.get("avanti", 0) - 7 * k)
            sag = rendi(mod, p2, direzione, lato).split()[3]
            col = ((104, 56, 108, 255), (58, 68, 102, 255), (38, 43, 68, 255))[min(k - 1, 2)]   # viola, poi blu
            fondo.paste(Image.new("RGBA", im.size, col), (0, 0), sag)
        fondo.alpha_composite(im)
        im = fondo
    return im


def _riga(lavoro):
    """Una riga di un foglio (un'animazione in una direzione), in un processo a parte."""
    nome_mod, pose, d, lato = lavoro
    mod = importlib.import_module(f"griglia.figure.{nome_mod}")
    return [rendi(mod, p, d, lato) for p in pose]


def righe_di(nome_mod, pose, direzioni, lato):
    global _POOL
    if _POOL is None:
        _POOL = multiprocessing.Pool()
    return _POOL.map(_riga, [(nome_mod, pose[i:i + 3], d, lato) for d in direzioni for i in range(0, len(pose), 3)], chunksize=1)


_POOL = None


def costruisci(fid, spec):
    nome_mod, cat, asp = FIGURE[fid]
    mod = importlib.import_module(f"griglia.figure.{nome_mod}")
    lato = getattr(mod, "CELLA", 64)
    pre = f"{cat}_{asp}_" if asp else f"{cat}_"
    fogli = []
    for nome, a in spec[cat].items():
        if not isinstance(a, dict) or "frames" not in a:
            continue
        if nome not in getattr(mod, "SOLO", (nome,)):      # gli NPC hanno solo idle e walk
            continue
        if nome not in mod.ANIM:
            sys.exit(f"{fid}: manca l'animazione {nome} in griglia/figure/{nome_mod}.py")
        an = mod.ANIM[nome]
        base = {k: v for k, v in an.items() if k not in ("chiavi", "vista")}
        n = int(a["frames"])
        pose = frame(an["chiavi"], n, bool(a.get("loop")), base)
        righe = DIREZIONI if a.get("direzionale") else (an.get("vista", "down"),)
        pezzi = [im for r in righe_di(nome_mod, pose, righe, lato) for im in r]
        im = foglio([pezzi[i * n:(i + 1) * n] for i in range(len(righe))], n)
        dove = PROVA if getattr(mod, "PROVA", False) else OUT      # i boss (celle grandi) restano in prova
        os.makedirs(dove, exist_ok=True)
        im.save(os.path.join(dove, f"{pre}{nome}.png"))
        if hasattr(mod, "SOLO") or cat == "fauna" or getattr(mod, "NEL_GIOCO", False):       # NPC e fauna: come build_npc/build_fauna, dritti nel gioco
            im.save(os.path.join(ROOT, "assets", "placeholder", f"{pre}{nome}.png"))
        fogli.append((nome, im))
        print(f"  {pre}{nome}.png  {n} frame x {len(righe)}")
    for anim, vv in getattr(mod, "VARIANTI", {}).items():   # versioni da scegliere -> arte/prova/
        a = spec[cat][anim]
        n = int(a["frames"])
        for vid, an in vv.items():
            pose = frame(an["chiavi"], n, bool(a.get("loop")), {})
            righe = DIREZIONI if a.get("direzionale") else (an.get("vista", "down"),)
            pezzi = [im for r in righe_di(nome_mod, pose, righe, lato) for im in r]
            im = foglio([pezzi[i * n:(i + 1) * n] for i in range(len(righe))], n)
            os.makedirs(PROVA, exist_ok=True)
            im.save(os.path.join(PROVA, f"{pre}{anim}_{vid}.png"))
            fogli.append((f"{anim} ({vid})", im))
            print(f"  prova: {pre}{anim}_{vid}.png")
    controllo(fid, fogli, lato)


def controllo(fid, fogli, lato, k=3):
    """Tutte le animazioni una sotto l'altra, x3, su fondo chiaro a sinistra e scuro a destra."""
    w = max(im.width for _, im in fogli)
    h = sum(im.height + 10 for _, im in fogli)
    out = Image.new("RGBA", (w * 2 * k + 20, h * k), (0, 0, 0, 255))
    dr = ImageDraw.Draw(out)
    y = 0
    for nome, im in fogli:
        big = im.resize((im.width * k, im.height * k), Image.NEAREST)
        for i, fondo in enumerate(((200, 208, 186, 255), (38, 43, 68, 255))):
            x0 = i * (w * k + 20)
            dr.rectangle([x0, y, x0 + big.width - 1, y + big.height + 10 * k - 1], fill=fondo)
            out.alpha_composite(big, (x0, y + 10 * k))
        dr.text((4, y + 2), nome, fill=(0, 0, 0, 255))
        y += big.height + 10 * k
    os.makedirs(REV, exist_ok=True)
    out.save(os.path.join(REV, f"griglia_{fid}.png"))


def effetti():
    """Gli effetti unici a 4 grigi -> assets/vfx/<nome>.png (frame in colonne, una riga)."""
    from griglia.effetti import EFFETTI
    dest = os.path.join(ROOT, "assets", "vfx")
    for nome, (f, n) in EFFETTI.items():
        fr = f(n)
        im = foglio([fr], n)
        im.save(os.path.join(dest, f"{nome}.png"))
        print(f"  {nome}.png  {n} frame {fr[0].width}x{fr[0].height}")


def mosse(solo=None):
    """Gli effetti delle mosse dei boss -> assets/vfx/mossa_<nome>.png (colori veri, frame in colonne)."""
    from griglia.effetti_boss import EFFETTI
    dest = os.path.join(ROOT, "assets", "vfx")
    for nome, (f, n) in EFFETTI.items():
        if solo and nome not in solo:
            continue
        fr = f(n)
        im = foglio([fr], n)
        im.save(os.path.join(dest, f"mossa_{nome}.png"))
        print(f"  mossa_{nome}.png  {n} frame {fr[0].width}x{fr[0].height}")


def edifici():
    """Gli edifici a griglia (griglia/edifici.py) -> arte/prova/edificio_<id>.png (da giudicare prima di andare nel
    mondo) e un controllo x2 su prato in arte/revisione/griglia_edifici.png."""
    from griglia.edifici import EDIFICI
    from griglia.case import CASE
    EDIFICI = {**EDIFICI, **{"npc_" + n: f for n, f in CASE.items()}}      # US-8C14: le case dei personaggi
    os.makedirs(PROVA, exist_ok=True)
    ims = []
    for nome, f in EDIFICI.items():
        im = f()
        im.save(os.path.join(PROVA, f"edificio_{nome}.png"))
        ims.append(im)
        print(f"  prova: edificio_{nome}.png  {im.width}x{im.height}")
    w, h = sum(i.width for i in ims) + 20 * len(ims), max(i.height for i in ims)
    out = Image.new("RGBA", (w, h), (110, 150, 90, 255))
    x = 0
    for im in ims:
        out.alpha_composite(im, (x, h - im.height))
        x += im.width + 20
    out.resize((w * 2, h * 2), Image.NEAREST).save(os.path.join(REV, "griglia_edifici.png"))


def oggetti():
    """Le icone degli oggetti, 32x32, una per oggetto di data/items/ (US-8C32): le trenta disegnate a mano libera in griglia/oggetti.py,
    le altre dalla loro scheda (griglia/icone_schede.py). Nel gioco assets/icone/oggetti/propri/<id>.png (e propri/cupo/ coi colori
    della modalita' cupa); foglio di controllo in arte/revisione/icone_oggetti.png. Si ferma se due icone si confondono."""
    from edifici_mondo import cupo
    from griglia.icone_schede import SCHEDE, disegna as da_scheda, doppioni
    from griglia.oggetti import OGGETTI, disegna
    dest = os.path.join(ROOT, "assets", "icone", "oggetti", "propri")
    os.makedirs(os.path.join(dest, "cupo"), exist_ok=True)
    os.makedirs(PROVA, exist_ok=True)
    rarita = {o["id"]: o.get("rarita", "comune") for f in sorted(glob.glob(os.path.join(ROOT, "data", "items", "*.json"))) for o in json.load(open(f, encoding="utf-8")).get("items", [])}
    ims = {}
    for oid in rarita:
        if oid not in OGGETTI and oid not in SCHEDE:
            raise SystemExit(f"{oid}: manca la scheda in griglia/icone_schede.py")
        ims[oid] = disegna(oid) if oid in OGGETTI else da_scheda(oid, rarita[oid])
    uguali = doppioni(ims)
    if uguali:
        raise SystemExit(f"icone che si confondono: {uguali}")
    for oid, im in ims.items():
        im.save(os.path.join(dest, oid + ".png"))
        cupo(im).save(os.path.join(dest, "cupo", oid + ".png"))
        if oid in OGGETTI:
            im.save(os.path.join(PROVA, f"oggetto_{oid}.png"))
    print(f"  {len(ims)} icone, nessuna uguale a un'altra")
    out = Image.new("RGBA", (24 * 36, (len(ims) + 23) // 24 * 36), (226, 206, 166, 255))
    for i, im in enumerate(ims.values()):
        out.alpha_composite(im, (i % 24 * 36 + 2, i // 24 * 36 + 2))
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(os.path.join(REV, "icone_oggetti.png"), optimize=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", choices=sorted(FIGURE))
    ap.add_argument("--effetti", action="store_true", help="solo gli effetti (griglia/effetti.py)")
    ap.add_argument("--mosse", nargs="*", help="gli effetti delle mosse dei boss (griglia/effetti_boss.py), tutti o i nomi dati")
    ap.add_argument("--edifici", action="store_true", help="solo gli edifici (griglia/edifici.py) -> arte/prova/")
    ap.add_argument("--oggetti", action="store_true", help="solo le icone degli oggetti -> assets/icone/oggetti/propri/")
    a = ap.parse_args()
    if a.effetti:
        effetti()
        return
    if a.mosse is not None:
        mosse(a.mosse)
        return
    if a.edifici:
        edifici()
        return
    if a.oggetti:
        oggetti()
        return
    with open(os.path.join(ROOT, "data", "animations.json"), encoding="utf-8") as fh:
        spec = json.load(fh)
    for fid in FIGURE:
        if a.only and fid != a.only:
            continue
        if not os.path.isfile(os.path.join(HERE, "griglia", "figure", f"{FIGURE[fid][0]}.py")):
            continue
        print(fid)
        costruisci(fid, spec)


if __name__ == "__main__":
    main()
