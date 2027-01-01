"""The page for the owner: that of ``tools/pagina.py`` with what detailed models need.

    python 3d/models/hacer_pagina.py <folder to write in> <group> "<title>" <id> [<id> ...]

* The pictures of the list are drawn here and go inside the page: making thirty detailed models on a phone takes too long.
* One can come closer (two fingers, or the buttons) and look from above, and it says «Preparando…» while a model is made.
* On a slow phone it draws with fewer points instead of stuttering.

While at it, in the same turn of browser, it opens every model, plays every movement, takes the page at the width of a phone and
writes ``comprobado.json`` (triangles, milliseconds, errors) next to the page.
"""
import json, pathlib, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tools")]
from mirar import turn
import pagina

IDS = sys.argv[4:]
WHO = json.loads((HERE.parent / "config.json").read_text(encoding="utf-8")); WHO = WHO.get("session") or WHO["tool"] + "_3D"
CDN = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
CHANGES = [
    # the pictures of the list, drawn twice as big and made smaller; the light goes with the camera, so a still is drawn twice
    ("R.setPixelRatio(1);R.setSize(px,px,false);R.render(scene,cam);", "R.setPixelRatio(1);R.setSize(px,px,false);R.render(scene,cam);R.render(scene,cam);"),
    ("$('foto-'+i).src=shot({id:i,stage:d.stages?d.stages[0]:'adulta',view:.4,eyes:opt.eyes},300).toDataURL('image/webp',.85)", "const c=document.createElement('canvas'),x=c.getContext('2d');c.width=c.height=340;x.imageSmoothingQuality='high';x.drawImage(shot({id:i,stage:d.stages?d.stages[0]:'adulta',view:.4},680),0,0,340,340);$('foto-'+i).src=c.toDataURL('image/webp',.88)"),
    # pictures already made
    ("const start=()=>{size();if(ids.length)show(ids[0],true);requestAnimationFrame(frame);window.visor.first=true;const left=ids.slice(),",
     "const start=()=>{const done=PAGINA.fotos;if(done)ids.forEach(i=>$('foto-'+i).src=done[i]);size();setTimeout(()=>{if(ids.length)show(ids[0],false);$('espera').hidden=true;requestAnimationFrame(frame);window.visor.first=true;const left=done?[]:ids.slice(),"),
    ("setTimeout(next,120)};", "setTimeout(next,120)},60)};"),
    ("else if(d.ver){show(d.id,true);", "else if(d.ver){paso(()=>show(d.id,true));"),
    ("$('etapa').onchange=e=>{opt.stage=e.target.value;show(m.id,true)}", "$('etapa').onchange=e=>{opt.stage=e.target.value;paso(()=>show(m.id,true))}"),
    # closer, and from above
    ("function size(){", "let zoom=1,tilt=.14,slow=0,sharp=1,wide=1.42,calm=4000;const paso=f=>{$('espera').hidden=false;setTimeout(()=>{zoom=1;tilt=.14;slow=0;sharp=1;size();f();calm=performance.now()+2500;lens();$('espera').hidden=true},50)},lens=()=>{zoom=Math.max(1,Math.min(5,zoom));$('lienzo').style.touchAction=zoom>1?'none':'pan-y';$('menos').disabled=zoom<=1;dirty=true};\nfunction size(){"),
    ("m.tick(clock);draw()}", "if(ms>calm){slow+=(dt-slow)*.04;if(slow>.042&&sharp>.6){sharp*=.8;slow=0;size()}}wide+=((m.now?1.75:1.42)-wide)*Math.min(1,dt*4);m.tick(clock);draw()}"),
    ("aim(fit,yaw,.14,e.clientWidth/e.clientHeight,1.75);", "aim(fit,yaw,tilt,e.clientWidth/e.clientHeight,wide/zoom);"),
    ("R.setPixelRatio(crisp(e));", "R.setPixelRatio(crisp(e)*sharp);"),
    ("else if(b.id==='linea'){", "else if(b.id==='mas'||b.id==='menos'){zoom*=b.id==='mas'?1.45:1/1.45;lens()}\n  else if(b.id==='linea'){"),
    ("cv.onpointerdown=e=>{drag=e.clientX;cv.setPointerCapture(e.pointerId)};cv.onpointermove=e=>{if(drag===null)return;vy=(drag-e.clientX)*.008;yaw+=vy;drag=e.clientX;dirty=true};cv.onpointerup=cv.onpointercancel=()=>drag=null;",
     "const at=new Map();let gap=0;cv.onpointerdown=e=>{at.set(e.pointerId,e);gap=0;drag=e.clientX;cv.setPointerCapture(e.pointerId)};cv.onpointermove=e=>{const old=at.get(e.pointerId);if(!old)return;at.set(e.pointerId,e);if(at.size>1){const [a,b]=[...at.values()],g=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);if(gap){zoom*=g/gap;lens()}gap=g;return}vy=(drag-e.clientX)*.008/Math.sqrt(zoom);yaw+=vy;drag=e.clientX;dirty=true;if(e.pointerType==='mouse'||zoom>1){tilt=Math.max(-.25,Math.min(1.1,tilt+(e.clientY-old.clientY)*.006))}};cv.onpointerup=cv.onpointercancel=e=>{at.delete(e.pointerId);gap=0;drag=at.size?[...at.values()][0].clientX:null};cv.ontouchstart=e=>{if(e.touches.length>1)e.preventDefault()};"),
]
PAGE = [
    ('<button type="button" id="linea" aria-pressed="true">Con línea</button>', '<button type="button" id="linea" aria-pressed="true">Con línea</button><button type="button" id="mas">Acercar</button><button type="button" id="menos" disabled>Alejar</button>'),
    ("<canvas id=\"lienzo\"", "<script>window.M3D_FINE=.95</script><canvas id=\"lienzo\""),  # rounder than on a screen of the shop
    ("</style>", "#ojos,#linea,#arco{display:none!important}#espera{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:#fff;border:3px solid var(--ink);border-radius:14px;padding:8px 18px;font-weight:700}.m button:disabled{opacity:.45}\n</style>"),
    ("<figure id=\"hoy\">", "<div id=\"espera\" role=\"status\">Preparando…</div><figure id=\"hoy\">"),
    ("<p>Toca uno para verlo arriba.", "<p>Toca uno para verlo arriba. Gíralo con el dedo y acércate con dos dedos o con «Acercar»."),
]


def make(out, group, title):
    page = pagina.build(group, title, out, IDS)
    html = page.read_text(encoding="utf-8")
    for old, new in CHANGES + PAGE:
        assert html.count(old) == 1, (html.count(old), old[:70])
        html = html.replace(old, new)
    page.write_text(html, encoding="utf-8")
    return page, html


def look(page, html):
    """Every picture, movement and error, in a real browser."""
    from playwright.sync_api import sync_playwright

    local = pathlib.Path(tempfile.mkdtemp()) / "pagina.html"
    local.write_text(html.replace(CDN, (HERE.parent / "vendor/three.min.js").as_uri()), encoding="utf-8")
    errors, report, start = [], {}, time.time()
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--headless=new", "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg.on("console", lambda m: errors.append(m.text[:600]) if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: errors.append("PAGE " + str(e)[:600]))
        pg.goto(local.as_uri(), wait_until="commit", timeout=90000)
        pg.wait_for_function("window.visor&&window.visor.ready", timeout=330000)
        photos = pg.evaluate("Object.fromEntries(visor.ids.map(i=>[i,document.getElementById('foto-'+i).src]))")
        for i in IDS:
            report[i] = pg.evaluate("""i=>{const K=m3d,d=K.defs[i],t=performance.now(),m=K.make(i,{stage:d.stages?d.stages[0]:undefined}),ms=Math.round(performance.now()-t),s=m.stats(),mv=m.moves;
              m.dispose();return{triangulos:s.tris,mallas:s.calls,ms,gestos:mv}}""", i)
        pg.screenshot(path=str(page.parent / "movil.png"))
        wide = pg.evaluate("document.documentElement.scrollWidth")
        b.close()
    data = {"errores": list(dict.fromkeys(errors)), "ancho_en_movil": wide, "segundos": round(time.time() - start), "modelos": report}
    (page.parent / "comprobado.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return photos, data


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    page, html = make(*sys.argv[1:4])
    print(page, len(html) // 1024, "KB without pictures")
    if not any(turn("pedir", WHO) for _ in range(40)):
        sys.exit("No turn yet: the page is there, without its pictures.")
    try:
        photos, data = look(page, html)
    finally:
        turn("soltar", WHO)
    html = html.replace("const PAGINA={", "const PAGINA={\"fotos\":" + json.dumps(photos) + ",", 1)
    page.write_text(html, encoding="utf-8")
    print(page, len(html) // 1024, "KB;", "errors:", data["errores"] or "none", "| width on a phone", data["ancho_en_movil"], "|", data["segundos"], "s")
