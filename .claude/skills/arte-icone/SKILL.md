---
name: arte-icone
description: Icone degli oggetti di Mirwada, ognuna riconoscibile - niente due oggetti con lo stesso disegno, famiglie leggibili (minore/maggiore, ingredienti diversi). Usala prima di toccare tools/art/griglia/icone*.py o di aggiungere un oggetto a data/items/.
---


> Scelta dell'utente (2026-11-18): **ogni oggetto il suo disegno** 32x32 a griglia, contorno nero 1 px, 3 toni, famiglie riconoscibili (la maggiore piu' grande e decorata della minore).

# Icone riconoscibili

## Come si fa (dal 2026-12-24)
- Ogni oggetto ha una **scheda** in `tools/art/griglia/icone_schede.py`: `<forma> <tinta> [tinta2] [vN] [segno[:colore]]`.
- Forme comuni (fiala, polvere, chiave...) e segni in `icone.py`; un disegno che serve una volta sola in `icone_uniche.py`.
- `python tools/art/build_griglia.py --oggetti` disegna tutto in 5 secondi e **si ferma** se manca una scheda, se un disegno esce dal
  riquadro o se due icone si confondono (`doppioni`, almeno il 12% dei pixel diversi).
- Foglio di controllo `arte/revisione/icone_oggetti.png`; nel gioco `tests/manual/qa_libro.gd -- CARTELLA terra inventario`.

## Giudizio dell'utente (2026-11-18)
"la pozione di cura e la cura maggiore sono uguali, e un altro oggetto ha lo stesso disegno". Risolto: 359 disegni diversi.

## Regole
1. **Un oggetto, un'icona.** Il validator rifiuta due file uguali.
2. **Famiglie con gradi visibili**: minore = fiala piccola e stretta; maggiore = fiasco grande decorato d'oro; rara = stellina gialla;
   leggendaria = stellina grande e una piccola. La grandezza e la forma cambiano, non solo il colore.
3. **La forma viene da cio' che e'** (sangue = fiala col segno della bestia, radice = radice), il **segno** racconta il nome.
4. Si legge a 16 unita': niente dettagli sotto i 2 pixel che siano l'unica differenza.
5. Coerenza: stessa luce, contorno 1 px, palette Endesga 32. Righe sottili con `_riga` (un pixel esatto), non con segmenti da 0.4.
6. Cose imparate: la polvere in un cono di carta sembra un gelato; due punte di freccia che si toccano sembrano un papillon; un petalo
   simmetrico sembra un cuore; le lame delle forbici si riconoscono solo dagli anelli.
