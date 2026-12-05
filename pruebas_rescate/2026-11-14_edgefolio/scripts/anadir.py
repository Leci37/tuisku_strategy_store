"""Añade a mano un paso a resultados/<slug>.json (antes del que empieza por `antes`, o al final).

Uso desde otro script: add("e07", {...}, before="8.10")
"""
import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "resultados"


def add(slug, step, before=None):
    p = RESULTS / f"{slug}.json"
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    d = [s for s in d if s["title"] != step["title"]]
    step = {"shot": None, "note": "", "block": "", **step}
    idx = len(d)
    if before:
        for i, s in enumerate(d):
            if s["title"].startswith(before):
                idx = i
                break
    d.insert(idx, step)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def patch(slug, prefix, **changes):
    p = RESULTS / f"{slug}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    for s in d:
        if s["title"].startswith(prefix):
            s.update(changes)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    add("e07", {
        "title": "8.11 El recibo por correo",
        "did": "Leer `<datos>/mail/` después de pagar y de recargar Gracias",
        "got": "Un solo `edgefolio-receipt.eml`, a buyer@example.com (el correo que da el PayPal simulado), «Tu pedido de "
               "Edgefolio FAKE-9DBFF0346D19»: cada línea a 55.20 USD (69 US$ − 20 % del código; 138 US$ no llega al tramo de "
               "160), «Total pagado con PayPal: 110.40 USD», el enlace a Mis estrategias y sales@tuisku.ai",
        "mark": "✅",
        "note": "Los importes van a la inglesa («110.40 USD») también en español: está pedido al núcleo (lo dice la guía). "
                "El texto dice «entra con este correo», pero entrar no basta: hay que confirmar el correo en «¿Compraste "
                "sin cuenta?» (§10).",
        "block": "Gracias por tu compra en Edgefolio.\n\nPedido: FAKE-9DBFF0346D19\n"
                 "- Airbnb (ABNB · 1SUP · 1Day): 55.20 USD\n- Amazon.com (AMZN · 1SQU · 1Day): 55.20 USD\n\n"
                 "Total pagado con PayPal: 110.40 USD\n\n"
                 "Descarga tus estrategias en Mis estrategias (entra con este correo): http://localhost:5105/mine\n"
                 "Cada enlace vale 7 días y hasta 10 descargas; allí puedes pedir enlaces nuevos.",
    }, before="8.10")
