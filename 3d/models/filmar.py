"""Films movements of the models, for a screen: a fluid MP4 on the colour of that screen, and an animated WebP with a clear background.

    python 3d/models/filmar.py <folder> <id[:stage]>!<movement> [...] [--mp4 "#dff3ff"] [--px 320] [--kb 100] [--rest 0.6] [--still 2.5]

- **MP4** (``--mp4`` with the colour behind it): 30 pictures a second, seen in every phone, and the lightest. The first choice.
- **WebP**, clear background, 15 pictures a second: for a place whose colour changes. It lowers its quality until it
  weighs ``--kb`` and, if that is not enough, its size (never below ``--least``, 240); its name says
  the size it has. Only then, 10 pictures a second instead of 15.
- **``…_quieta.webp``**: the last picture, for who asks for less movement and while the film loads.

``<id>!<movement>`` films one movement from start to end, then rests. ``<id>!quieto`` films what the model does on its own, for
``--still`` seconds; if that is meant to repeat (a wait), make its idle start and end alike. ``<id>!vuelta`` turns it all the way round.
A movement with ``loop`` is filmed in its second round and repeats with no rest; any other plays once and stays in its last pose
(``--again 1`` makes its WebP repeat), and starts where its story starts, without coming from the pose at rest. A model can say from
where it is filmed: ``shot: [turn, height]``.
One hidden browser, with its turn. It says the size of each file and which one goes over ``--kb``.
"""
import base64, io, json, pathlib, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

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
 const turns=mv==='vuelta',c=b.getCenter(new T.Vector3()),[a0,up]=K.defs[id].shot||[.4,.14],k=Math.tan(13*Math.PI/180);if(turns)c.set(0,c.y,0);let d=0;for(let i=0;i<(turns?16:1);i++){const a=a0+i*Math.PI/8,u=new T.Vector3(Math.sin(a)*Math.cos(up),Math.sin(up),Math.cos(a)*Math.cos(up)),r=new T.Vector3(Math.cos(a),0,-Math.sin(a)),w=u.clone().cross(r);for(let j=0;j<8;j++){const v=new T.Vector3(j&1?b.max.x:b.min.x,j&2?b.max.y:b.min.y,j&4?b.max.z:b.min.z).sub(c);d=Math.max(d,v.dot(u)+Math.max(Math.abs(v.dot(r)),Math.abs(v.dot(w)))/k)}}fit={c,d:d*1.07};window.loops=!!(def&&def.loop);return dur};
window.frame=(mv,t,dur,px)=>{const own=mv==='quieto'||mv==='vuelta';if(t===0){m.stop();m.tick(0);if(!own)go(mv)}m.tick(window.loops&&!own?t+dur:t);const [a0,up]=K.defs[m.id].shot||[.4,.14],a=mv==='vuelta'?t/dur*Math.PI*2+a0:a0,{c,d}=fit;
 cam.aspect=1;cam.updateProjectionMatrix();cam.position.set(c.x+Math.sin(a)*Math.cos(up)*d,c.y+Math.sin(up)*d,c.z+Math.cos(a)*Math.cos(up)*d);cam.lookAt(c);R.setPixelRatio(1);R.setSize(px*2,px*2,false);R.render(scene,cam);R.render(scene,cam);return R.domElement.toDataURL('image/png')};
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
    """One film. A WebP over ``--kb`` loses quality first; then, size, step by step down to ``--least`` (240): small and clean before big and dirty."""
    full, most = pics[0].width, float(opt["kb"]); rest = 0 if turns else float(opt["rest"])
    sizes = [s for s in (full, *(round(full * k / 20) * 2 for k in (9, 8.25, 7.5))) if s >= min(full, int(opt["least"]))]
    for px, q, hop in [(s, q, 2) for s in sizes for q in ((70, 56, 46) if s != sizes[-1] else (70, 56, 46, 36, 28))] + [(sizes[-1], q, 3) for q in (70, 46, 36, 28)]:
        small = [clean(im if px == full else im.resize((px, px), Image.Resampling.LANCZOS), edge(px)) for im in pics] if q == 70 else small
        half = small[::hop] + ([] if turns or not (len(small) - 1) % hop else small[-1:]); tape = io.BytesIO()
        half[0].save(tape, "WEBP", save_all=True, append_images=half[1:], duration=[round(1000 * hop / fps)] * (len(half) - 1) + [round(1000 * hop / fps + rest * 1000)], loop=0 if turns or "again" in opt else 1, quality=q, alpha_quality=min(60, q), method=4, minimize_size=True)
        kb = len(tape.getvalue()) / 1024
        if kb <= most:
            break
    for old in out.glob(f"{name}_[0-9]*"):
        old.unlink()
    (out / f"{name}_{px}.webp").write_bytes(tape.getvalue()); small[0 if turns else -1].save(out / f"{name}_{px}_quieta.webp", quality=86, method=5)
    size, file, pics = px, out / f"{name}_{full}.webp", [clean(im, edge(full)) for im in pics]
    line = [f"{name}: {len(pics) / fps:.1f} s", f"WebP {size} px, {fps / hop:.0f} a second, {kb:.0f} KB (quality {q})" + (f", OVER {most:.0f}" if kb > most else "")]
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

    opt, films, i = {"px": "320", "fps": "30", "kb": "100", "rest": "0.6", "still": "2.5", "least": "240"}, [], 0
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
    sys.stdout.flush()
    with ThreadPoolExecutor(3) as some:
        list(some.map(lambda d: write(out, d[0], d[1], [Image.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGBA").resize((px, px), Image.Resampling.LANCZOS) for u in d[2]], fps, opt), done))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main(sys.argv[1], sys.argv[2:])
