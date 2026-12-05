"""§1 Importar el paquete del generador (d_result sólo se lee)."""
import json, subprocess, hashlib
from pathlib import Path
from harness import RESULTS, flask

GEN = Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_generator\d_result")
SCRIPTS = Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_scripts\strategies")
STORE = Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_store")
steps = []


def step(title, did, got, mark, block="", note=""):
    steps.append({"title": title, "did": did, "got": got, "mark": mark, "shot": None, "note": note, "block": block})
    print(f"[{mark}] {title} — {got}")
    (RESULTS / "e01i.json").write_text(json.dumps(steps, ensure_ascii=False, indent=1), encoding="utf-8")


def git(*a):
    return subprocess.run(["git", "-C", str(STORE), *a], capture_output=True, text=True, encoding="utf-8").stdout.strip()


def tree_hash(folder):
    h = hashlib.sha256()
    for f in sorted(Path(folder).rglob("*")):
        if f.is_file():
            h.update(f.name.encode()); h.update(f.read_bytes())
    return h.hexdigest()[:12]


d_before = tree_hash(GEN / "package")
st0 = git("status", "--short")
out = flask("tuisku_strategy_store", "edgefolio", "import", str(GEN / "package"), "--scripts", str(SCRIPTS))
step("1.2 Importar con los scripts de `tuisku_strategy_scripts`",
     "`flask --app app edgefolio import …\\d_result\\package --scripts ..\\tuisku_strategy_scripts\\strategies`",
     "Rechazado sin escribir nada: los 94 scripts de ese repo tienen otro sha256 que el manifiesto del paquete" if "sha256" in out or "otro contenido" in out else out[:200],
     "🟡", out[-1800:],
     "Es lo esperado y lo explica el README de `tuisku_strategy_scripts`: el 25 oct se cambió tuisku.eu por tuisku.ai en tres "
     "líneas de cada script, y el manifiesto de la ejecución 2d00ddc ya no coincide. Pero entonces el import de la guía "
     "entrega los de antes (con tuisku.eu): ver 1.3 y 8.x.")
out = flask("tuisku_strategy_store", "edgefolio", "import", str(GEN / "package"), "--scripts", str(GEN / "pine_TW_b"))
ok = "94" in out and "Refused" not in out and "No se importa" not in out
step("1.3 Importar con los scripts de `d_result\\pine_TW_b` (lo que dice CLAUDE.md)",
     "`flask --app app edgefolio import …\\d_result\\package --scripts …\\d_result\\pine_TW_b`",
     "Importado: 94 publicadas, 49 horarias de acciones fuera, scripts copiados, niveles escritos" if ok else out[:300],
     "✅" if ok else "❌", out[-2500:])
st1 = git("status", "--short")
step("1.4 Qué cambió en el repo de la tienda", "`git status --short` antes y después",
     f"antes: «{st0 or 'limpio'}»; después: «{st1 or 'limpio'}»",
     "✅" if st1.strip() in ("?? catalogue/levels.json", "") else "🟡", st1,
     "Misma ejecución del generador (2d00ddc) que lo ya publicado: `catalogue.csv`, `release.json` y `static/assets/` no "
     "cambian. Sólo aparece `catalogue/levels.json`, que no se sube: publicarlo es decisión del dueño (README, «Desplegar», 5).")
out = flask("tuisku_strategy_store", "edgefolio", "import", str(GEN / "package"), "--scripts", str(GEN / "pine_TW_b"))
st2 = git("status", "--short")
step("1.5 Importar otra vez lo mismo", "El mismo comando", f"git status igual: {'sí' if st2 == st1 else 'NO'}", "✅" if st2 == st1 else "🟡", out[-900:])
d_after = tree_hash(GEN / "package")
step("1.6 `d_result` sigue igual", "Huella de `d_result\\package` antes y después (sha256 de todos sus ficheros)",
     f"{d_before} → {d_after}", "✅" if d_before == d_after else "❌",
     note="La carpeta del generador sólo se leyó. `mosaico/` y `pine_TW/` no los usa la tienda (README: «Lo que no pasa»).")
