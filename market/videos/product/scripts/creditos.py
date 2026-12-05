# -*- coding: utf-8 -*-
"""Cuántos créditos de ElevenLabs van gastados este mes (/v1/user/subscription). La clave no se escribe."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "2026-11-24_solar_video" / "scripts"))
from voz_eleven import call, key  # noqa: E402

sub = json.loads(call("/user/subscription", key()))
print(f"plan {sub.get('tier')}: usados {sub.get('character_count')} de {sub.get('character_limit')}")
