"""Films movements of the models: a light animated picture (WebP, clear background) and, if asked, an MP4 on a plain colour.

    python 3d/models/filmar.py <folder> <id[:stage]>!<movement> [...] [--px 320] [--fps 24] [--rest 0.6] [--still 2.5] [--mp4 "#dff3ff"]

``<id>!<movement>`` films one movement from start to end, then rests. ``<id>!quieto`` films what the model does on its own, for
``--still`` seconds; if that is meant to repeat (a wait), make its idle start and end alike. ``<id>!vuelta`` turns it all the way round.
A movement with ``loop`` is filmed in its second round and repeats with no rest; any other plays once and stays in its last pose
(``--again`` makes it repeat).
One hidden browser, with its turn. It says the size of each file: what goes on a screen should stay under 100 KB.
"""
import base64, io, json, pathlib, shutil, subprocess, sys, tempfile, time

from PIL import Image

from mirar import CONF, HERE, M3D, turn

JS = """
const K=window.m3d,T=THREE,R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(26,1,.1,80),floor=new T.Mesh(new T.CircleGeometry(4,48),new T.ShadowMaterial({opacity:.2}));K.lights(scene);floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
let m=null,fit=null;
function grow(b,o){const q=new T.Box3();o.updateMatrixWorld(true);o.traverse(c=>{if(!c.isMesh)return;let v=c;while(v){if(!v.visible)return;v=v.parent}c.geometry.computeBoundingBox();b.union(q.copy(c.geometry.boundingBox).applyMatrix4(c.matrixWorld))})}
window.use=(id,stage,mv,still)=>{if(m)m.dispose();m=K.make(id,stage?{stage}:{});scene.add(m.root);const def=(K.defs[id].moves||{})[mv]||(K.MOVES||{})[mv],own=mv==='quieto'||mv==='vuelta',dur=own?still:def&&def.dur;if(!dur)return 0;
 const b=new T.Box3();m.stop();m.tick(0);grow(b,m.root);if(!own){m.play(mv);m.tick(0)}for(let i=0;i<=8;i++){m.tick(dur*i/8*.999);grow(b,m.root)}m.stop();
 const s=b.getSize(new T.Vector3()),c=b.getCenter(new T.Vector3());fit={h:Math.max(s.y,...[b.max.x,-b.min.x,b.max.z,-b.min.z].map(v=>v*1.9),.2)*1.16,y:c.y};window.loops=!!(def&&def.loop);return dur};
window.frame=(mv,t,dur,px)=>{const own=mv==='quieto'||mv==='vuelta';if(t===0){m.stop();m.tick(0);if(!own)m.play(mv);m.tick(0)}const q=(K.defs[m.id].moves||{})[mv]||{},[a0,up]=K.defs[m.id].shot||[.4,.14];m.tick(q.loop?t+dur:t);const a=mv==='vuelta'?t/dur*Math.PI*2+.4:a0,d=fit.h/2/Math.tan(13*Math.PI/180);
 cam.aspect=1;cam.updateProjectionMatrix();cam.position.set(Math.sin(a)*Math.cos(up)*d,fit.y+Math.sin(up)*d,Math.cos(a)*Math.cos(up)*d);cam.lookAt(0,fit.y,0);R.setPixelRatio(1);R.setSize(px*2,px*2,false);R.render(scene,cam);R.render(scene,cam);return R.domElement.toDataURL('image/png')};
window.ready=true;
"""


def main(out, args):
    from playwright.sync_api import sync_playwright

    opt, films, i = {"px": "320", "fps": "24", "rest": "0.6", "still": "2.5"}, [], 0
    while i < len(args):
        if args[i] == "--again":
            opt["again"] = True; i += 1
        elif args[i].startswith("--"):
            opt[args[i][2:]] = args[i + 1]; i += 2
        else:
            films.append(args[i]); i += 1
    px, fps, out = int(opt["px"]), int(opt["fps"]), pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    code = [M3D / "vendor/three.min.js", M3D / "kit.js", *sorted(HERE.glob("_*.js")), *[p for p in sorted(HERE.glob("*.js")) if not p.name.startswith("_")]]
    page = pathlib.Path(tempfile.mkdtemp()) / "filmar.html"
    page.write_text(f"<!DOCTYPE html><meta charset=utf-8><script>window.M3D_FINE=true;window.M3D_INK=parseInt('{CONF['ink'][1:]}',16)</script>" + "".join(f"<script src='{p.as_uri()}'></script>" for p in code) + f"<script>{JS}</script>", encoding="utf-8")
    who, errors, done = CONF.get("session") or CONF["tool"] + "_3D", [], []
    if not any(turn("pedir", who) or time.sleep(15) for _ in range(40)):
        sys.exit("No turn yet: try again in a while.")
    start = time.time()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=["--headless=new", "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"])
            pg = b.new_page()
            pg.on("console", lambda m: errors.append(m.text[:600]) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errors.append("PAGE " + str(e)[:600]))
            pg.goto(page.as_uri())
            pg.wait_for_function("window.ready", timeout=60000)
            for film in films:
                one, move = film.split("!")
                one, stage = (one.split(":") + [""])[:2]
                dur = pg.evaluate("a=>use(...a)", [one, stage, move, float(opt["still"])])
                if not dur:
                    errors.append(f"{one} has no movement called {move}"); continue
                n, loop = max(2, round(dur * fps)), move in ("quieto", "vuelta") or pg.evaluate("window.loops")
                done.append((f"{one}{'-' + stage if stage else ''}_{move}", dur, [pg.evaluate("a=>frame(...a)", [move, dur * k / n * (1 if loop else .999), dur, px]) for k in range(n)], loop))
            b.close()
    finally:
        turn("soltar", who)
    print(f"{time.time() - start:.0f} s with the turn | errors:", "\n".join(dict.fromkeys(errors)) or "none")
    for name, dur, shots, loop in done:
        pics = [Image.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGBA").resize((px, px), Image.Resampling.LANCZOS) for u in shots]
        rest = 0 if loop else float(opt["rest"])
        file = out / f"{name}_{px}.webp"
        pics[0].save(file, save_all=True, append_images=pics[1:], duration=[round(1000 / fps)] * (len(pics) - 1) + [round(1000 / fps + rest * 1000)], loop=0 if loop or "again" in opt else 1, quality=int(opt.get("quality", 74)), method=4)
        line = f"{name}: {dur:.1f} s, {len(pics)} frames, {file.stat().st_size / 1024:.0f} KB"
        if "mp4" in opt:
            tmp = pathlib.Path(tempfile.mkdtemp())
            for k, im in enumerate(pics + [pics[-1]] * round(rest * fps)):
                Image.alpha_composite(Image.new("RGBA", im.size, opt["mp4"]), im).convert("RGB").save(tmp / f"{k:04d}.png")
            video = file.with_suffix(".mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(tmp / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", str(video)], check=True)
            shutil.rmtree(tmp)
            line += f", MP4 {video.stat().st_size / 1024:.0f} KB"
        print(line)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1], sys.argv[2:])
