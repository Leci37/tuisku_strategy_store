#!/bin/sh
# Reinicia el servidor de esta carpeta (datos nuevos) en el 5206 y graba. Sólo para el servir.py de aquí.
cd "$(dirname "$0")"
PID=$(powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 5206 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess")
if [ -n "$PID" ]; then
  CMD=$(powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter 'ProcessId=$PID').CommandLine")
  case "$CMD" in *servir.py*) powershell -NoProfile -Command "Stop-Process -Id $PID -Force"; sleep 2;; *) echo "el 5206 es de otro: $CMD"; exit 1;; esac
fi
rm -rf ../video/_tmp_edgefolio_producto
../../../../tuisku_strategy_store/.venv/Scripts/python.exe -X utf8 servir.py > ../servidor.log 2>&1 &
for i in $(seq 1 40); do grep -q "listo:" ../servidor.log 2>/dev/null && break; sleep 1; done
tail -1 ../servidor.log
../../../../tuisku_strategy_store/.venv/Scripts/python.exe -X utf8 grabar.py 2>&1 | tee ../grabar.log
