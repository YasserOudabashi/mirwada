#!/usr/bin/env python3
"""Riscrive data/world/interni/<id>.json in forma leggibile (una riga per arredo): python tools/art/scrivi_interno.py [id ...]"""
import glob
import json
import os
import sys

DATI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "world", "interni")


def scrivi(doc, path):
    j = lambda v: json.dumps(v, ensure_ascii=False)                                     # noqa: E731
    voci = []
    for k, v in doc.items():
        if k == "mappa" or (isinstance(v, list) and v and isinstance(v[0], dict)):
            voci.append(f"  {j(k)}: [\n" + ",\n".join("    " + j(q) for q in v) + "\n  ]")
        elif k == "stanze":
            st = []
            for t, s in v.items():
                lv = ",\n".join("      [" + ", ".join(j(a) for a in q) + "]" for q in s["livelli"])
                st.append(f"    {j(t)}: {{\"rect\": {j(s['rect'])}, \"livelli\": [\n{lv}\n    ]}}")
            voci.append('  "stanze": {\n' + ",\n".join(st) + "\n  }")
        else:
            voci.append(f"  {j(k)}: {j(v)}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(voci) + "\n}\n")


if __name__ == "__main__":
    for p in sorted(glob.glob(os.path.join(DATI, "*.json"))):
        if not sys.argv[1:] or os.path.basename(p)[:-5] in sys.argv[1:]:
            scrivi(json.load(open(p, encoding="utf-8")), p)
