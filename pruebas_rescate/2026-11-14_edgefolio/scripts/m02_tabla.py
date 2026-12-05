"""Mejoras: la tabla de dónde está cada cosa, comprobada de verdad: ``git branch -r --contains`` de cada commit y el
run de la CI (``gh run list``) del push que lo subió. Escribe resultados/m02_tabla.md y lo pega en MEJORAS.md donde
dice {TABLA}."""
import json
import pathlib
import subprocess

STORE = pathlib.Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_store")
SCRIPTS = pathlib.Path(r"C:\Users\leci\Documents\tuisku\tuisku_strategy_scripts")
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = pathlib.Path(r"C:\Users\leci\AppData\Local\Temp\claude\034075f8ceb17ef9\eff30474-9928-476d-bf8a-550a9b0d2752\scratchpad")
TODAY = json.loads((S / "topics2_commits.json").read_text(encoding="utf-8")) if (S / "topics2_commits.json").is_file() else {}

HERE = "aquí (esta sesión)"
CHROMIUM = (S / "chromium_commit.txt").read_text().strip() if (S / "chromium_commit.txt").is_file() else ""
# (id, qué, de dónde salió, dónde se arregló, repo, commits, por qué no se hizo)
ITEMS = [
    ("I1", "La CI de `_ztool_dev` en rojo con el núcleo 0.35 (clave repetida y dos pruebas)", "INFORME, Pendiente 0", HERE, "store", ["c10bfa5a", "7db6d949"], ""),
    ("I2", "`tools/design_update.py` falla en Windows", "INFORME §15.1", HERE + ", antes de la auditoría", "store", ["ed56698f"], ""),
    ("I3", "Dos pruebas suponían Linux", "INFORME §15.1", HERE + ", antes de la auditoría", "store", ["8c961a1e"], ""),
    ("N1", "El núcleo a `v0.35.0` (`requirements.txt`, README)", "CORRECCIONES, dueño 1", HERE, "store", ["77fc53e3"], ""),
    ("N2", "Cobrar con los pagos del núcleo en vez del PayPal propio", "CHANGELOG del núcleo 0.35; dueño 1", "—", "", [], "El dueño: se apunta, no se hace"),
    ("A1", "Un cobro hecho y no apuntado no se recupera y dice «No se te ha cobrado nada»", "AUDITORÍA", HERE, "store", ["c229e8de"], ""),
    ("A2", "Un cobro `PENDING` queda `FAILED` para siempre", "AUDITORÍA", HERE, "store", ["c229e8de"], ""),
    ("A3", "Las vistas previas enseñan modelos enteros que se venden", "AUDITORÍA", HERE, "store", ["d348f711"], ""),
    ("M1", "Un pack encarece el carrito (dueño 7)", "AUDITORÍA; CORRECCIONES, dueño 7", HERE, "store", [TODAY.get("M1", "")], ""),
    ("M2", "Una gratis que pasa a ser de pago (dueño 8)", "AUDITORÍA; CORRECCIONES, dueño 8", HERE, "store", [TODAY.get("M2", "")], ""),
    ("M3", "Las novedades se confirman con un GET", "AUDITORÍA; CORRECCIONES, dueño 9", "—", "", [], "Espera el diseño: un botón nuevo en la página"),
    ("M4", "Un `HEAD` gasta descargas", "AUDITORÍA", HERE, "store", ["cfb0d63e"], ""),
    ("M5", "Dejar a otra dirección sin sus gratis; una cuenta veía lo pedido para cualquier dirección (dueño 10)", "AUDITORÍA; CORRECCIONES, dueño 10", HERE, "store", [TODAY.get("M5", ""), TODAY.get("M5b", "")], ""),
    ("M6", "«Confirma tu correo» cada minuto a la misma dirección", "AUDITORÍA", HERE, "store", ["83deddef"], ""),
    ("M7", "Los códigos de descuento se adivinan", "AUDITORÍA", HERE, "store", ["83deddef"], ""),
    ("M8", "Un código de precio fijo sube el total y se salta el tope (dueño 11)", "AUDITORÍA; CORRECCIONES, dueño 11", HERE, "store", [TODAY.get("M8M9", "")], ""),
    ("M9", "La v2 de una caducada no se puede comprar suelta (dueño 11)", "AUDITORÍA; CORRECCIONES, dueño 11", HERE, "store", [TODAY.get("M8M9", "")], ""),
    ("M10", "Las miniaturas, en caché un año aunque cambien", "AUDITORÍA", HERE, "store", ["39567bff"], ""),
    ("M11", "Sin baja de las novedades; lo no confirmado no se borra (dueño 12)", "AUDITORÍA; CORRECCIONES, dueño 12", HERE, "store", [TODAY.get("M11", "")], ""),
    ("B1", "Un enlace `#s=` mal formado deja la página en blanco", "AUDITORÍA", HERE, "store", ["f4282154"], ""),
    ("B2", "Un código de más de 64 caracteres atasca el carrito", "AUDITORÍA", HERE, "store", ["f4282154"], ""),
    ("B3", "Con el presupuesto caído, el carrito enseña el total de antes", "AUDITORÍA; CORRECCIONES, dueño 9", "—", "", [], "Espera el diseño: un estado «sin calcular»"),
    ("B4", "El cobro da a cualquiera el dominio del correo de PayPal", "AUDITORÍA", HERE, "store", ["b31031c4"], ""),
    ("B5", "`import --skip-scripts` vacía `levels.json`", "AUDITORÍA", HERE, "store", ["53d0cb23"], ""),
    ("B6", "Lo retirado mientras se paga se cobra y no se entrega", "AUDITORÍA", HERE, "store", ["3967436c"], ""),
    ("B7", "Los ajustes de dinero no se comprueban", "AUDITORÍA", HERE, "store", ["b49a17b9"], ""),
    ("B8a", "Los límites por IP tratan cada IPv6 aparte", "AUDITORÍA", HERE, "store", ["a2f2141d"], ""),
    ("B8b", "Los límites por IP son por proceso", "AUDITORÍA; CORRECCIONES 6.2", "—", "", [], "Grande: los límites a la base de datos, mejor en el núcleo"),
    ("B9a", "Fin de línea: el import reescribe las 94 vistas previas en Windows", "AUDITORÍA; CORRECCIONES 6.1", HERE, "store", [TODAY.get("B9", "")], ""),
    ("B9b", "Fin de línea: `tuisku_strategy_scripts`, 0 de 143 casan con su manifiesto en Windows", "AUDITORÍA; CORRECCIONES, dueño 2", HERE, "scripts", ["6dd1035"], ""),
    ("B9c", "Fin de línea: `restore-scripts` saca `\\r\\n`", "AUDITORÍA", "—", "", [], "No era un fallo: los scripts de `c3fa796` están así en git"),
    ("B10", "El «≈» con los cambios de ejemplo (dueño 14)", "AUDITORÍA; CORRECCIONES, dueño 14", HERE, "store", [TODAY.get("UI", "")], ""),
    ("B11a", "El redondeo por línea con códigos de tres decimales", "AUDITORÍA; CORRECCIONES 6.3", HERE, "store", [TODAY.get("B11a", "")], ""),
    ("B11b", "«Añade X…» no mira el tope", "AUDITORÍA", HERE, "store", ["58e36f41"], ""),
    ("B12a", "`/thumbs` da 500 sin su gráfico", "AUDITORÍA", HERE, "store", ["7c223eb4"], ""),
    ("B12b", "El recuento de niveles del import cuenta las que deja fuera", "AUDITORÍA; CORRECCIONES 6.4", HERE, "store", [TODAY.get("B12count", "")], ""),
    ("B12c", "Dos «Pedir un enlace nuevo» a la vez dan dos", "AUDITORÍA; CORRECCIONES 6.4", HERE, "store", [TODAY.get("B12renew", "")], ""),
    ("B12d", "«Novedades» con la fecha local; la caducidad, con la UTC", "AUDITORÍA; CORRECCIONES 6.4", HERE, "store", [TODAY.get("B12date", "")], ""),
    ("B12e", "Al cambiar de idioma, una respuesta tardía pisa la explicación", "AUDITORÍA; CORRECCIONES 6.4", "—", "", [], "Baja; su prueba pide retener una respuesta en el navegador: queda apuntada"),
    ("B12f", "Latentes: una opción vacía en Pro, un ticker con punto", "AUDITORÍA", "—", "", [], "Latentes: ningún dato de hoy los provoca"),
    ("B13", "Las pruebas de un correo no caducan (dueño 15: 12 meses)", "AUDITORÍA; CORRECCIONES, dueño 15", HERE, "store", [TODAY.get("B13", "")], ""),
    ("B14", "El PayPal simulado en varios procesos (dueño 16)", "AUDITORÍA; CORRECCIONES, dueño 16", HERE, "store", [TODAY.get("B14", "")], ""),
    ("I4", "El paquete de `d_result` trae tuisku.eu", "INFORME, Pendiente 1", "—", "", [], "La carpeta del generador sólo se lee: volver a escribir el paquete es del generador"),
    ("I5", "El import rechaza los scripts de `tuisku_strategy_scripts` (otro sha256)", "INFORME §1.2", "—", "", [], "Sus scripts son los de tuisku.ai y el manifiesto del paquete, los de tuisku.eu: va con I4"),
    ("I6", "`catalogue/levels.json` sin publicar (dueño 3)", "INFORME, Pendiente 2; CORRECCIONES, dueño 3", HERE, "store", [TODAY.get("LEVELS", "")], ""),
    ("I7", "«Novedades · 0» (dueño 4)", "INFORME, Pendiente 3; CORRECCIONES, dueño 4", HERE, "store", [TODAY.get("UI", "")], ""),
    ("I8", "PayPal `sandbox` sin probar (dueño 5)", "INFORME, Pendiente 4", "—", "", [], "Necesita las claves del dueño en el `.env`"),
    ("I9", "El recibo dice «entra con este correo» (dueño 6)", "INFORME, Pendiente 5; CORRECCIONES, dueño 6", HERE, "store", [TODAY.get("I9", "")], ""),
    ("I10", "`errBundleOverlap` sin probar en la página", "INFORME, Pendiente 6", "—", "", [], "No es un fallo: ningún par de lotes comparte estrategia"),
    ("I11", "Los importes del recibo, a la inglesa", "INFORME, Para el núcleo", "—", "", [], "Del núcleo"),
    ("I12", "«Sin ZLECITOOL_FACTOR_KEY…» en cada comando", "INFORME, Para el núcleo", "—", "", [], "Del núcleo"),
    ("I13", "El kit de pruebas elige un puerto que Chromium bloquea", "INFORME, Para el núcleo", "—", "", [], "Del núcleo"),
    ("I14a", "README: el núcleo de `../zlecitool-core`, lo que da un enlace, la vista previa", "INFORME, Propuestas para la guía", HERE, "store", [TODAY.get("README", "")], ""),
    ("I14b", "`docs/`: «Novedades · 94», capturas, el recibo en `fake`, las rutas nuevas", "INFORME, Propuestas; CORRECCIONES, dueño 13", "—", "", [], "`docs/` no se toca: el texto propuesto, en «Para `docs/`»"),
    ("I14c", "`CLAUDE.md`: avisar del paquete de `2d00ddc` y contar `tuisku_strategy_scripts`", "INFORME, Propuestas para la guía", "—", "", [], "Son las instrucciones de las sesiones: el texto propuesto, en «Para `docs/`»"),
    ("I15", "`/zt/i18n.json` pesa 656 KB en cada página", "AUDITORÍA, Para el núcleo", "—", "", [], "Del núcleo"),
    ("CH1", "Un solo Chromium para toda la sesión de pytest (36 lanzamientos → 1), con una prueba que lo vigila", "Regla del dueño (15 nov), por la sesión de SolarVillage", HERE, "store", [CHROMIUM], ""),
    ("CH3", "Una carrera en la prueba de la v2 (de M9): contaba antes de que llegara lo de la cuenta", "Al medir lo del Chromium", HERE, "store", ["eda686ce"], ""),
    ("CH2", "La regla del Chromium, en el `CLAUDE.md` de Edgefolio (regla 24)", "Regla del dueño (15 nov); aprobada por él en persona", HERE, "store", ["63de2159"], ""),
    ("C1", "PR #1: `main` ← `claude/optimistic-babbage-b45m85` (5 oct)", "La nube", "nube (sesión de octubre)", "store", [], "Abierto contra `main`; lo suyo ya está en `_ztool_dev` (0 commits que no estén): no se toca"),
    ("C2", "`claude/wonderful-mayer-efzq8h`: 9 commits del 6 oct", "La nube", "nube (sesión de octubre)", "store", [], "No se fusiona: 7 ya están en `_ztool_dev` con otro hash y 2 son de antes (uno, «WIP (untested)»), con versiones más nuevas arriba"),
]


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True).stdout


def runs_of(repo):
    out = run(["gh", "run", "list", "--branch", "_ztool_dev", "--limit", "40", "--json",
               "databaseId,headSha,conclusion,status"], repo)
    return json.loads(out or "[]")


RUNS = runs_of(STORE)


def ci_for(sha):
    """El run del push que subió ``sha`` (el primero cuyo commit lo contiene) y, si no fue verde, el primero verde que
    lo contiene después."""
    runs = [r for r in sorted(RUNS, key=lambda r: r["databaseId"])
            if subprocess.run(["git", "merge-base", "--is-ancestor", sha, r["headSha"]], cwd=STORE).returncode == 0]
    if not runs:
        return "sin run"
    first = runs[0]
    if first["conclusion"] == "success":
        return f"verde (run {first['databaseId']})"
    green = next((r for r in runs if r["conclusion"] == "success"), None)
    return (f"rojo en su push (run {first['databaseId']}, por I1); verde desde el run {green['databaseId']}" if green
            else f"{first['conclusion'] or first['status']} (run {first['databaseId']})")


rows = ["| # | Qué | De dónde salió | Arreglado aquí o en la nube | Commit | ¿En `_ztool_dev`? | ¿Subido? | CI | Si no se hizo, por qué |",
        "|---|---|---|---|---|---|---|---|---|"]
# En el PDF, nueve columnas no caben en el ancho de la página: dos tablas con el mismo «#» (qué y por qué; dónde está)
WHAT = ["| # | Qué | De dónde salió | Arreglado aquí o en la nube | Si no se hizo, por qué |", "|---|---|---|---|---|"]
WHERE = ["| # | Commit | ¿En `_ztool_dev`? | ¿Subido? | CI |", "|---|---|---|---|---|"]
for ident, what, source, where, repo, commits, why in ITEMS:
    commits = [c for c in commits if c]
    if commits and repo == "store":
        remote = [set(run(["git", "branch", "-r", "--contains", c], STORE).split()) for c in commits]
        merged = all("origin/_ztool_dev" in r for r in remote)
        cell = ", ".join(f"`{c[:8]}`" for c in commits)
        ci = "; ".join(sorted({ci_for(c) for c in commits}))
        row = [ident, what, source, where, cell, "sí" if merged else "no", "sí" if merged else "no", ci, why or ""]
    elif commits and repo == "scripts":
        remote = set(run(["git", "branch", "-r", "--contains", commits[0]], SCRIPTS).split())
        up = "origin/main" in remote
        row = [ident, what, source, where + " (`tuisku_strategy_scripts`)", f"`{commits[0]}`",
               "no aplica: sólo tiene `main`", "sí, en `main`" if up else "no", "no tiene CI", why]
    else:
        row = [ident, what, source, where, "—", "—", "—", "—", why]
    rows.append("| " + " | ".join(row) + " |")
    WHAT.append("| " + " | ".join([row[0], row[1], row[2], row[3], row[8] or "—"]) + " |")
    if row[4] != "—":
        WHERE.append("| " + " | ".join([row[0], row[4], row[5], row[6], row[7]]) + " |")
full = "\n".join(rows) + "\n"
(ROOT / "resultados" / "m02_tabla_entera.md").write_text(full, encoding="utf-8")
table = (f"**3a · Qué es cada cosa, de dónde salió y, si no se hizo, por qué** (las {len(WHAT) - 2}):\n\n" +
         "\n".join(WHAT) + f"\n\n**3b · Dónde está cada commit** (las {len(WHERE) - 2} que tienen):\n\n" +
         "\n".join(WHERE) + "\n")
(ROOT / "resultados" / "m02_tabla.md").write_text(table, encoding="utf-8")
doc = ROOT / "MEJORAS.md"
if doc.is_file():
    text = doc.read_text(encoding="utf-8")
    if "{TABLA}" in text:
        text = text.replace("{TABLA}", table.rstrip("\n"))
    else:                                              # otra vez: la tabla de antes, por la de ahora
        a = text.index("**3a · ") if "**3a · " in text else text.index("| # | Qué | De dónde salió |")
        b = text.index("\n\n## 4 ·", a)
        text = text[:a] + table.rstrip("\n") + text[b:]
    doc.write_text(text, encoding="utf-8")
done = sum(1 for r in ITEMS if any(r[5]))
print(len(ITEMS), "filas;", done, "con commit;", len(ITEMS) - done, "sin")
