#!/usr/bin/env bash
# Suite headless + controllo sugli errori nascosti.
#
#   bash tools/run_tests.sh            (GODOT=/percorso/godot per un binario diverso; PARTI=1 per una sola istanza)
#   bash tools/run_tests.sh test_boss test_boss_mosse     solo questi file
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
	mapfile -t FILE < <(cd "$RADICE/tests" && ls test_*.gd | grep -v '^test_case.gd$' | sed 's/\.gd$//')
fi
for ((i = 0; i < PARTI; i++)); do
	da=$((i * ${#FILE[@]} / PARTI)); a=$(((i + 1) * ${#FILE[@]} / PARTI))
	parte=("${FILE[@]:da:a-da}")               # blocchi contigui: l'ordine fra i file resta quello di sempre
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
