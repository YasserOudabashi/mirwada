#!/usr/bin/env bash
# Suite headless + controllo sugli errori nascosti.
#
#   bash tools/run_tests.sh            (GODOT=/percorso/godot per un binario diverso; PARTI=1 per una sola istanza)
#   bash tools/run_tests.sh test_boss test_boss_mosse     solo questi file
#   MISCHIA=7 bash tools/run_tests.sh  stessi test in un altro ordine (7 = seme): nessuno deve contare sul file prima
#
# I file dei test si dividono in PARTI istanze di Godot insieme (4), ognuna con la sua cartella dei salvataggi: stessi
# test, un quarto del tempo.
#
# GDScript non ha eccezioni: un errore di script dentro un test lo interrompe a
# meta' e tests/run_tests.gd lo conta come superato (succedeva a 3 test fino al
# 2026-10-25). Qui la suite fallisce anche se nell'output compare un errore di
# script o di formattazione. Gli ERROR di push_error() voluti dai test non contano.
set -u
GODOT="${GODOT:-godot}"
PARTI="${PARTI:-4}"
RADICE="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(mktemp -d)"
if [ $# -gt 0 ]; then FILE=("$@"); PARTI=1; else
	# test_mondo e' il piu' lungo: si fa a pezzi (nome#pezzo/pezzi)
	mapfile -t FILE < <(cd "$RADICE/tests" && ls test_*.gd | grep -v '^test_case.gd$' | sed 's/\.gd$//' \
		| sed 's|^test_mondo$|test_mondo#1/3\ntest_mondo#2/3\ntest_mondo#3/3|')
	[ -z "${MISCHIA:-}" ] || mapfile -t FILE < <(printf '%s\n' "${FILE[@]}" | shuf --random-source=<(yes "$MISCHIA"))
fi
# Blocchi contigui (l'ordine fra i file resta quello di sempre) che durano circa uguale: i secondi dei file lunghi, 0.4 gli altri.
mapfile -t PARTE_DI < <(printf '%s\n' "${FILE[@]}" | awk -v n="$PARTI" '
	{ p = 0.4; if (/^test_mondo#/) p = 13; else if (/^test_main_boot$/) p = 11; else if (/^test_(base_fuori|pet_mondo|luce|slice_fase_3)$/) p = 5.5
	  else if (/^test_(duelli|edifici_mondo|forzieri|luoghi_rituali|nemici_sparsi|fauna|cannocchiale)$/) p = 3; peso[NR] = p; tot += p }
	END { for (i = 1; i <= NR; i++) { print int((s + peso[i] / 2) / tot * n); s += peso[i] } }')
for ((i = 0; i < PARTI; i++)); do
	parte=(); for k in "${!FILE[@]}"; do [ "${PARTE_DI[k]}" = "$i" ] && parte+=("${FILE[k]}"); done
	[ ${#parte[@]} -gt 0 ] || { echo 0 > "$OUT/$i.esito"; : > "$OUT/$i.log"; continue; }
	mkdir -p "$OUT/dati_$i"
	(XDG_DATA_HOME="$OUT/dati_$i" "$GODOT" --headless --path "$RADICE" --script res://tests/run_tests.gd -- "${parte[@]}" \
		> "$OUT/$i.log" 2>&1; echo $? > "$OUT/$i.esito") &
done
wait
cat "$OUT"/*.log
CODICE=0
for ((i = 0; i < PARTI; i++)); do [ "$(cat "$OUT/$i.esito")" = 0 ] || CODICE=1; done
if grep -hnE "SCRIPT ERROR|not all arguments converted|not enough arguments for format string" "$OUT"/*.log; then
	echo ""
	echo "ERRORI DI SCRIPT NEI TEST (righe sopra): un test interrotto a meta' risulta superato. Vanno corretti."
	CODICE=1
fi
echo ""
echo "Totale: $(cat "$OUT"/*.log | grep -c '^  ok ') test passati, $(cat "$OUT"/*.log | grep -c '^  FAIL ') falliti."
rm -rf "$OUT"
exit "$CODICE"
