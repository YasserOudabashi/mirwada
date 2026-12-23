#!/usr/bin/env python3
"""Accenti veri nei testi che legge il giocatore: "c'e'" -> "c'è", "perche'" -> "perché": data/i18n/it.json, dialoghi, lettere, quest,
oggetti, talenti e requisiti dei Pathway (solo le voci che si leggono: mai id, tag o note).

    python tools/accenti.py            # corregge e dice quanti; lanciarlo dopo aver scritto testi nuovi
"""
import glob
import json
import os
import re

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
F = os.path.join(DATA, "i18n", "it.json")
CARTELLE = ("dialogues", "lore", "quests", "items", "talents", "pathways", "abilities")
VOCI = re.compile(r'("(?:text|descrizione|desc|name|titolo|title)": ")((?:[^"\\\\]|\\\\.)*)(")')
TIENI = {"po'", "mo'", "di'", "da'", "fa'", "va'", "sta'", "to'", "be'"}          # troncamenti e imperativi, non accenti
ACUTE = re.compile(r"(?:ch|[Ss]|[Nn]|[Tt]r)e'$")                                  # perché, finché, sé, né, tré (ventitré)
VOCALI = dict(zip("aeiouAEIOU", "àèìòùÀÈÌÒÙ"))


def correggi(testo):
    def parola(m):
        w = m.group(0)
        if w.lower() in TIENI:
            return w
        if w[-2] in "eE" and ACUTE.search(w):
            return w[:-2] + ("é" if w[-2] == "e" else "É")
        return w[:-2] + VOCALI[w[-2]]
    return re.sub(r"\w*[aeiouAEIOU]'(?=[\s.,;:!?»)\"-]|$)", parola, testo)


def main():
    d = json.load(open(F, encoding="utf-8"))
    n = 0
    for k, v in d.items():
        if isinstance(v, str) and correggi(v) != v:
            d[k] = correggi(v)
            n += 1
    with open(F, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    for c in CARTELLE:
        for f in glob.glob(os.path.join(DATA, c, "**", "*.json"), recursive=True):
            t = open(f, encoding="utf-8").read()
            q = VOCI.sub(lambda m: m.group(1) + correggi(m.group(2)) + m.group(3), t)
            if q != t:
                n += sum(a != b for a, b in zip(t.splitlines(), q.splitlines()))
                open(f, "w", encoding="utf-8").write(q)
    print(f"accenti: {n} testi corretti")


if __name__ == "__main__":
    main()
