"""Films movements of the models, for a screen: a fluid MP4 on the colour of that screen, and an animated WebP with a clear background.

    python 3d/models/filmar.py <folder> <id[:stage]>!<movement> [...] [--mp4 "#dff3ff"] [--px 320] [--kb 100] [--rest 0.6] [--still 2.5]

- **MP4** (``--mp4`` with the colour behind it): 30 pictures a second, seen in every phone, and the lightest. The first choice.
- **WebP**, clear background, 15 pictures a second: for a place whose colour changes. It lowers its quality until it weighs ``--kb``.
- **``…_quieta.webp``**: the last picture, for who asks for less movement and while the film loads.

``<id>!<movement>`` films one movement from start to end, then rests. ``<id>!quieto`` films what the model does on its own, for
``--still`` seconds; if that is meant to repeat (a wait), make its idle start and end alike. ``<id>!vuelta`` turns it all the way round.
A movement with ``loop`` is filmed in its second round and repeats with no rest; any other plays once and stays in its last pose
(``--again 1`` makes its WebP repeat), and starts where its story starts, without coming from the pose at rest. A model can say from
where it is filmed: ``shot: [turn, height]``.
One hidden browser, with its turn. It says the size of each file and which one goes over ``--kb``.
"""
import base64, io, json, pathlib, shutil, subprocess, sys, tempfile, time

from PIL import Image, ImageChops

from mirar import CONF, HERE, M3D, turn

JS = """
const K=window.m3d,T=THREE,R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(26,1,.1,80),floor=new T.Mesh(new T.CircleGeometry(4,48),new T.ShadowMaterial({opacity:.2}));K.lights(scene);floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
let m=null,fit=null;
function grow(b,o){const q=new T.Box3();o.updateMatrixWorld(true);o.traverse(c=>{if(!c.isMesh)return;let v=c;while(v){if(!v.visible)return;v=v.parent}c.geometry.computeBoundingBox();b.union(q.copy(c.geometry.boundingBox).applyMatrix4(c.matrixWorld))})}
const go=mv=>{m.play(mv);m.tick(0);m.tick(.2);m.tick(0)};
window.use=(id,stage,mv,still)=>{if(m)m.dispose();m=K.make(id,stage?{stage}:{});scene.add(m.root);const def=(K.defs[id].moves||{})[mv]||(K.MOVES||{})[mv],own=mv==='quieto'||mv==='vuelta',dur=own?still:def&&def.dur;if(!dur)return 0;
 const b=new T.Box3();m.stop();m.tick(0);grow(b,m.root);if(!own)go(mv);for(let i=0;i<=8;i++){m.tick(dur*i/8*.999);grow(b,m.root)}m.stop();
 const s=b.getSize(new T.Vector3()),c=b.getCenter(new T.Vector3());fit={h:Math.max(s.y,...[b.max.x,-b.min.x,b.max.z,-b.min.z].map(v=>v*1.9),.2)*1.16,y:c.y};window.loops=!!(def&&def.loop);return dur};
window.frame=(mv,t,dur,px)=>{const own=mv==='quieto'||mv==='vuelta';if(t===0){m.stop();m.tick(0);if(!own)go(mv)}m.tick(window.loops&&!own?t+dur:t);const [a0,up]=K.defs[m.id].shot||[.4,.14],a=mv==='vuelta'?t/dur*Math.PI*2+a0:a0,d=fit.h/2/Math.tan(13*Math.PI/180);
 cam.aspect=1;cam.updateProjectionMatrix();cam.position.set(Math.sin(a)*Math.cos(up)*d,fit.y+Math.sin(up)*d,Math.cos(a)*Math.cos(up)*d);cam.lookAt(0,fit.y,0);R.setPixelRatio(1);R.setSize(px*2,px*2,false);R.render(scene,cam);R.render(scene,cam);return R.domElement.toDataURL('image/png')};
window.ready=true;
"""


def edge(px):
    """What is near the edge of the picture goes away little by little: a long shadow must not end in a straight cut."""
    ramp = [min(255, 255 * min(i, px - 1 - i) // max(1, px // 14)) for i in range(px)]
    line = Image.new("L", (px, 1)); line.putdata(ramp)
    wide = line.resize((px, px)); return ImageChops.multiply(wide, wide.transpose(Image.Transpose.ROTATE_90))


def clean(im, mask):
    """Soft edges, and nothing hidden under what is clear: that weighs and is not seen."""
    alpha = ImageChops.multiply(im.getchannel("A"), mask).point(lambda v: 0 if v < 6 else v)
    new = Image.new("RGBA", im.size, (0, 0, 0, 0)); new.paste(im, (0, 0), alpha.point(lambda v: 255 if v else 0)); new.putalpha(alpha); return new


def write(out, name, turns, pics, fps, opt):
    px, most = pics[0].width, float(opt["kb"]); mask = edge(px); pics = [clean(im, mask) for im in pics]
    rest = 0 if turns else float(opt["rest"]); file = out / f"{name}_{px}.webp"
    pics[0 if turns else -1].save(out / f"{name}_{px}_quieta.webp", quality=86, method=5)
    half = pics[::2] if turns or len(pics) % 2 else pics[::2] + pics[-1:]
    for q in (70, 56, 42, 30):
        half[0].save(file, save_all=True, append_images=half[1:], duration=[round(2000 / fps)] * (len(half) - 1) + [round(2000 / fps + rest * 1000)], loop=0 if turns or "again" in opt else 1, quality=q, alpha_quality=min(60, q), method=4)
        kb = file.stat().st_size / 1024
        if kb <= most:
            break
    line = [f"{name}: {len(pics) / fps:.1f} s", f"WebP {kb:.0f} KB (quality {q})" + (f", OVER {most:.0f}" if kb > most else "")]
    if "mp4" in opt:
        tmp, video = pathlib.Path(tempfile.mkdtemp()), file.with_suffix(".mp4")
        for k, im in enumerate(pics + [pics[-1]] * round(rest * fps)):
            Image.alpha_composite(Image.new("RGBA", im.size, opt["mp4"]), im).convert("RGB").save(tmp / f"{k:04d}.png", compress_level=1)
        for crf in (21, 25, 29):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(tmp / "%04d.png"), "-c:v", "libx264", "-preset", "slow", "-pix_fmt", "yuv420p", "-crf", str(crf), "-movflags", "+faststart", str(video)], check=True)
            kb = video.stat().st_size / 1024
            if kb <= most:
                break
        shutil.rmtree(tmp); line.append(f"MP4 {kb:.0f} KB (crf {crf})" + (f", OVER {most:.0f}" if kb > most else ""))
    print(" | ".join(line) + (" | over the limit: a smaller --px or a shorter movement" if any("OVER" in x for x in line) else ""))


def main(out, args):
    from playwright.sync_api import sync_playwright

    opt, films, i = {"px": "320", "fps": "30", "kb": "100", "rest": "0.6", "still": "2.5"}, [], 0
    while i < len(args):
        if args[i].startswith("--"):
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
                n, turns = max(2, round(dur * fps)), move in ("quieto", "vuelta") or pg.evaluate("window.loops")
                done.append((f"{one}{'-' + stage if stage else ''}_{move}", turns, [pg.evaluate("a=>frame(...a)", [move, dur * k / n * (1 if turns else .999), dur, px]) for k in range(n)]))
            b.close()
    finally:
        turn("soltar", who)
    print(f"{time.time() - start:.0f} s with the turn | errors:", "\n".join(dict.fromkeys(errors)) or "none")
    for name, turns, shots in done:
        write(out, name, turns, [Image.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGBA").resize((px, px), Image.Resampling.LANCZOS) for u in shots], fps, opt)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1], sys.argv[2:])
