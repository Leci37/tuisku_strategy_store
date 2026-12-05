import json
from anadir import RESULTS, patch
p = RESULTS / "e11.json"
d = json.loads(p.read_text(encoding="utf-8"))
d = [s for s in d if s["title"] != "11.3 «Descargar mis datos»"]
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
patch("e11", "11.2", mark="✅", got="Dos cajas del núcleo: «Descargar mis datos» (un .zip con lo de cada herramienta, «Tarda unos minutos: te avisamos por correo y lo dejamos 7 días en Mis documentos») y «Borrar mi cuenta» (qué se queda sin nombre ni correo: las compras que pide la ley)")
print(len(d))
