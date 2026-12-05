# -*- coding: utf-8 -*-
"""Lo que gastaron las tomas de voz de este vídeo: el historial de ElevenLabs no da el texto de cada
petición, así que cada toma se busca por su hora (la más cercana a la de ../salida*/toma.mp3, a 5 s como mucho: otras sesiones piden voz a la vez). Y el total del mes.
La clave no se escribe.

    python -X utf8 gasto.py
"""
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "2026-11-24_solar_video" / "scripts"))
from voz_eleven import call, key  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
k = key()
items = json.loads(call("/history?page_size=100", k)).get("history", [])
total = 0
for mp3 in sorted(HERE.glob("salida*/toma.mp3")):
    t = mp3.stat().st_mtime
    near = sorted((it for it in items if abs(it["date_unix"] - t) <= 5), key=lambda it: abs(it["date_unix"] - t))[:1]
    for it in near:
        cost = it["character_count_change_to"] - it["character_count_change_from"]
        total += cost
        when = datetime.datetime.fromtimestamp(it["date_unix"]).strftime("%d-%m %H:%M:%S")
        print(f"{mp3.parent.name}/toma.mp3  {when}  {cost} créditos")
    if not near:
        print(f"{mp3.parent.name}/toma.mp3  sin entrada en las 100 últimas del historial")
print(f"tomas de este vídeo: {total} créditos")
sub = json.loads(call("/user/subscription", k))
print(f"el mes: usados {sub.get('character_count')} de {sub.get('character_limit')}")
