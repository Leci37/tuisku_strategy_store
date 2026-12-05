#!/usr/bin/env bash
# Correcciones: corre unas pruebas «sin el cambio». Copia el árbol de trabajo de la tienda (sin .git ni .venv) a una
# carpeta temporal, devuelve allí los ficheros dados a como están en HEAD (o en el commit de REF) y corre pytest con
# el venv de la tienda. El repo no se toca.
#   sin_cambio.sh <salida.txt> <fichero>... -- <argumentos de pytest>
set -u
REPO=/c/Users/leci/Documents/tuisku/tuisku_strategy_store
TMP=/c/Users/leci/AppData/Local/Temp/claude/034075f8ceb17ef9/eff30474-9928-476d-bf8a-550a9b0d2752/scratchpad/sin_cambio
OUT=$(realpath "$1"); shift
REF=${REF:-HEAD}
files=()
while [ "$1" != "--" ]; do files+=("$1"); shift; done
shift
rm -rf "$TMP" && mkdir -p "$TMP"
(cd "$REPO" && git ls-files -co --exclude-standard | grep -v '^\.venv/' | tar -cf - -T -) | (cd "$TMP" && tar -xf -)
for f in "${files[@]}"; do (cd "$REPO" && git show "$REF:$f") > "$TMP/$f"; done
cd "$TMP" && "$REPO/.venv/Scripts/python" -m pytest -q -p no:cacheprovider "$@" > "$OUT" 2>&1
echo "exit $?" >> "$OUT"
tail -n 15 "$OUT"
