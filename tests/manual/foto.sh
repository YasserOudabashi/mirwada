#!/usr/bin/env bash
# Foto dal gioco vero (tests/manual/qa_case.gd): bash tests/manual/foto.sh CARTELLA [notte] [cupo] luogo|npc_id|x,y|sotto:ingresso ...
# Fino a tre insieme: K=1 bash ... & K=2 bash ... (ognuna col suo salvataggio). GODOT = il binario se non e' sul PATH.
cd "$(dirname "$0")/../.." || exit 1
fuori=$1; shift
XDG_DATA_HOME="/tmp/mirwada_foto_${K:-0}" timeout 170 xvfb-run -a -s "-screen 0 1280x720x24" "${GODOT:-godot}" --display-driver x11 \
  --rendering-driver opengl3 --path . --script res://tests/manual/qa_case.gd -- "$fuori" "$@" 2>&1 | grep -E "SENZA|NON ENTRA|SCRIPT ERROR|^FOTO"
