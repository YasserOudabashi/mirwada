#!/usr/bin/env python3
"""Un foglio con tante foto e il nome sotto, per guardarle insieme: python tools/art/contatto.py OUT.png COLONNE FILE..."""
import os
import sys

from PIL import Image, ImageDraw


def foglio(out, colonne, file):
    ims = [Image.open(f).convert("RGB") for f in file]
    w, h = max(i.width for i in ims) + 6, max(i.height for i in ims) + 18
    f = Image.new("RGB", (w * colonne, h * -(-len(ims) // colonne)), "#181425")
    d = ImageDraw.Draw(f)
    for k, (i, nome) in enumerate(zip(ims, file)):
        x, y = k % colonne * w, k // colonne * h
        f.paste(i, (x, y))
        d.text((x + 4, y + h - 15), os.path.splitext(os.path.basename(nome))[0], fill="#ffffff")
    f.save(out)


if __name__ == "__main__":
    foglio(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
