/* What the models of Edgefolio share (``m3d.edge``): its colours, its letters, its printed faces and the pieces that appear in
   more than one scene (a candle, a file, an envelope, a padlock, a magnifier, the strategy box…).

   - ``E.model({...})``: like ``m3d.estudio.model``, but each piece stays inside the limits of ``look.js`` as it is, and
     ``{fine: true}`` (or ``window.M3D_FINE``) makes it smoother, for a film or a big picture.
   - ``E.reveal(...)``: a tube that is drawn little by little (a path that lights up). The movement says how much with the
     joint ``<name>_k``, axis ``x``; the model needs ``tick: E.tick``.
   - No object has eyes, nor anything like a face. Nothing here promises a gain: no coins, no rockets, no rising curves. */
(function () {
  "use strict";
  if (!window.m3d || !m3d.estudio) return;
  const K = m3d, S = K.estudio, T = K.T, PI = Math.PI, E = {}, clamp = S.clamp;
  const C = E.C = { BLUE: 0x0950e3, DEEP: 0x0a3aa6, NAVY: 0x13233d, INK: 0x0f1b2e, TEAL: 0x0e7c98, AQUA: 0x47f9e5, GREEN: 0x15803d, LEAF: 0x12b76a, RED: 0xc0392b, LIME: 0xdfe43e, PAPER: 0xffffff, CLOUD: 0xf4f8fb, MIST: 0xe2e9f0, GREY: 0xb9c4d1, STONE: 0x8d9cae, STEEL: 0xe3e9f1, BRASS: 0xf0c46a, WOOD: 0xc08a55, AMBER: 0xf79009 };
  S.mat("lacquer", { rough: .26, coat: 1, coatRough: .05, grain: "wobble", size: 6, relief: .0007 }); S.mat("shell", { rough: .36, coat: .6, coatRough: .14 }); S.mat("lamp", { rough: .35, coat: .8, coatRough: .08, glow: .42 }); S.mat("leafy", { rough: .44, coat: .5, coatRough: .2, grain: "paper", size: 40, relief: .0008, stain: .06 });
  S.mat("deck", { rough: .58, coat: .12, coatRough: .4, grain: "wobble", size: 6, relief: .0005 }); S.mat("sand", { rough: .95, grain: "stone", size: 190, relief: .0012, stain: .18 }); S.mat("glassy", { rough: .06, coat: 1, coatRough: .04 }); S.mat("sheetmetal", { rough: .4, metal: .85, grain: "frost", size: 420, relief: .00016, stain: .04 }); S.mat("gunmetal", { rough: .42, metal: .55, coat: .5, coatRough: .2, grain: "frost", size: 380, relief: .00018, stain: .05 }); S.mat("screen", { rough: .22, coat: 1, coatRough: .04 });

  /* ---------- for the movements ---------- */
  const unit = (k, a, b) => clamp((k - a) / (b - a), 0, 1), ease = (k, a, b) => { const q = unit(k, a, b); return q * q * (3 - 2 * q); }, hop = (k, a, b) => Math.sin(unit(k, a, b) * PI);
  const fall = (k, a, b) => { const q = unit(k, a, b); return q * q; }, pop = (k, a, b) => { const q = unit(k, a, b); return q === 0 ? 0 : 1 + 2.2 * Math.pow(q - 1, 3) + 1.2 * Math.pow(q - 1, 2); }, settle = (k, a, b, n = 3) => { const q = unit(k, a, b); return q >= 1 ? 0 : Math.sin(q * PI * n) * (1 - q) * (1 - q); };
  const size = (a, j, s) => { for (const x of ["sx", "sy", "sz"]) a(j, x, s - 1); };
  const mix = (p, q, u) => p.map((v, i) => v + (q[i] - v) * u);
  /* A joint goes from where it is at rest to ``p`` (x, y, z, rx, ry, rz), or to any point between two places. */
  const AX = ["x", "y", "z", "rx", "ry", "rz"], go = (a, j, rest, p) => AX.forEach((x, i) => { const d = (p[i] || 0) - (rest[i] || 0); if (d) a(j, x, d); });
  Object.assign(E, { unit, ease, hop, fall, pop, settle, size, mix, go });

  /* ---------- a model ---------- */
  E.model = d => ({ tick, ...d, build(k, o) { const q = S.q; S.q = o.light ? .45 : o.fine || window.M3D_FINE ? Math.max(window.M3D_FINE > 0 && window.M3D_FINE !== true ? window.M3D_FINE : 1.3, d.q || .62) : d.q || .62; try { const r = d.build(k, o); if (d.floor && o.floor !== false) S.floor(r, ...d.floor); return S.melt(r, d); } finally { S.q = q; } } });
  /* ``on(joint)``: a short way to put pieces there: on(geometry, colour, material, {p, r, s}). */
  E.on = g => (geo, color, mat, o) => S.put(g, geo, color, { mat, ...o });
  E.group = (g, p, r, s) => { const q = new T.Group(); q.position.set(...(p || [0, 0, 0])); q.rotation.set(...(r || [0, 0, 0])); if (s !== undefined) q.scale.setScalar(s); g.add(q); return q; };
  E.eyes = (r, g, p, s = .05) => { r.anchor("eyes", g, p).userData.size = s; };

  /* ---------- a path that lights up ---------- */
  E.reveal = (r, name, parent, pts, rad, color, mat = "lamp", o = {}) => {
    const j = r.add(name, parent, o.p), k = r.add(name + "_k", parent, [0, 0, 0]); S.put(j, S.tube(pts, rad, { n: o.n || 34, m: o.m || 9, ...o }), color, { mat, shade: o.shade }); k.position.x = o.full === undefined ? 1 : o.full; (r.reveals = r.reveals || []).push([j, k]); return j;
  };
  function tick(r) { for (const [j, k] of r.reveals || []) for (const m of j.children) { const g = m.geometry; if (!g || !g.index) continue; const n = Math.round(clamp(k.position.x, 0, 1) * g.index.count / 6) * 6; g.setDrawRange(0, n); m.visible = n > 0; } }
  E.tick = tick;

  /* ---------- outlines and letters ---------- */
  const area = p => { let s = 0; for (let i = 0, j = p.length - 1; i < p.length; j = i++) s += p[j][0] * p[i][1] - p[i][0] * p[j][1]; return s / 2; };
  const inside = (p, q) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if ((q[i][1] > p[1]) !== (q[j][1] > p[1]) && p[0] < (q[j][0] - q[i][0]) * (p[1] - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0]) c = !c; return c; };
  const far = (p, a, b) => { const x = b[0] - a[0], y = b[1] - a[1], l = x * x + y * y, t = l ? clamp(((p[0] - a[0]) * x + (p[1] - a[1]) * y) / l, 0, 1) : 0; return Math.hypot(p[0] - a[0] - t * x, p[1] - a[1] - t * y); };
  function thin(p, tol) {
    const q = [...p, p[0]], cut = (a, b) => { let m = 0, at = -1; for (let i = a + 1; i < b; i++) { const d = far(q[i], q[a], q[b]); if (d > m) { m = d; at = i; } } return m > tol ? [...cut(a, at), ...cut(at, b)] : [q[a]]; };
    let h = 0; p.forEach((v, i) => { if (Math.hypot(v[0] - p[0][0], v[1] - p[0][1]) > Math.hypot(p[h][0] - p[0][0], p[h][1] - p[0][1])) h = i; }); return h ? [...cut(0, h), ...cut(h, p.length)] : p;
  }
  function nest(rings) {
    const s = rings.map(area), wind = rings.map((p, i) => rings.reduce((w, q, j) => w + (j !== i && inside(p[0], q) ? Math.sign(s[j]) : 0), 0)), out = [];
    rings.forEach((p, i) => { if (!wind[i]) out.push({ pts: s[i] > 0 ? p : [...p].reverse(), holes: [], a: Math.abs(s[i]) }); });
    rings.forEach((p, i) => { if (wind[i] && !(wind[i] + Math.sign(s[i]))) { const home = out.filter(q => inside(p[0], q.pts)).sort((a, b) => a.a - b.a)[0]; if (home) home.holes.push(s[i] < 0 ? p : [...p].reverse()); } }); return out;
  }
  /* The ``d`` of an SVG path in the box [x, y, w, h] as [{pts, holes}], centred, 1 wide, y up; at most ``most`` points. */
  function outline(d, box, most = 90) {
    const k = 1 / Math.max(box[2], box[3]), rings = K.pathOf(d).path.subPaths.map(sub => { let p = sub.getPoints(8).map(v => [(v.x - box[0] - box[2] / 2) * k, (box[1] + box[3] / 2 - v.y) * k]).filter((v, i, a) => !i || Math.hypot(v[0] - a[i - 1][0], v[1] - a[i - 1][1]) > 1e-4); if (p.length > 2 && Math.hypot(p[0][0] - p[p.length - 1][0], p[0][1] - p[p.length - 1][1]) < 1e-3) p = p.slice(0, -1); return p; }).filter(p => p.length > 2 && Math.abs(area(p)) > 2e-5);
    let tol = .0012, few = rings.map(p => thin(p, tol)); while (few.reduce((n, p) => n + p.length, 0) > most && tol < .05) { tol *= 1.25; few = rings.map(p => thin(p, tol)); } return nest(few.filter(p => p.length > 2));
  }
  const move = (shapes, k, x = 0, y = 0) => { const f = p => p.map(v => [v[0] * k + x, v[1] * k + y]); return shapes.map(q => ({ pts: f(q.pts), holes: q.holes.map(f) })); };
  const circle = (n, r = .5, x = 0, y = 0) => Array.from({ length: n }, (_, i) => [x + Math.cos(i / n * PI * 2) * r, y + Math.sin(i / n * PI * 2) * r]), shape = (pts, holes = []) => [{ pts, holes: holes.map(h => area(h) > 0 ? [...h].reverse() : h) }], bent = (pts, n = 4) => S.round(pts, true, n);
  const box = (w, h, r, x = 0, y = 0, n = 4) => bent([[x - w / 2, y - h / 2, r], [x + w / 2, y - h / 2, r], [x + w / 2, y + h / 2, r], [x - w / 2, y + h / 2, r]], n);
  const wide = (str, track = 0) => [...str].reduce((x, c) => x + (c === " " ? 240 : K.letras[c] ? K.letras[c][0] : 0) + track * 1000, -track * 1000) / 1000;
  /* A word as shapes: ``em`` its size, centred on x, its feet on y = 0. */
  function word(str, em, o = {}) { const { track = 0, most = 26 } = o; let x = -wide(str, track) / 2; const out = []; for (const c of str) { const g = K.letras[c]; if (g) out.push(...move(outline(g[1], [0, -1000, 1000, 1000], most), em, (x + .5) * em, .5 * em)); x += (c === " " ? .24 : g ? g[0] / 1000 : 0) + track; } return out; }
  Object.assign(E, { outline, nest, move, circle, shape, bent, box, wide, word, area });

  /* ---------- printed faces ---------- */
  /* Two pictures drawn with the same strokes: the colour, and what each point is made of. Each stroke says its ink:
     [colour, height, metal, rough], from 0 to 1. ``units``: the size of the page in the units of the strokes, y down. */
  const prints = {};
  const pill = (x, a, b, w, h, r) => { r = Math.min(r, w / 2, h / 2); x.moveTo(a + r, b); x.arcTo(a + w, b, a + w, b + h, r); x.arcTo(a + w, b + h, a, b + h, r); x.arcTo(a, b + h, a, b, r); x.arcTo(a, b, a + w, b, r); x.closePath(); };
  function print(key, dots, units, paint, depth = .004) {
    if (prints[key]) return prints[key]; const two = [0, 1].map(() => { const c = document.createElement("canvas"); c.width = dots[0]; c.height = dots[1]; return c; }), x = two.map(c => c.getContext("2d")), byte = v => Math.round(clamp(v, 0, 1) * 255), each = (q, f) => [q[0], `rgb(${byte(q[1])},${byte(q[2])},${byte(q[3])})`].forEach((s, i) => { if (s) f(x[i], s); });
    if (window.Path2D) {
      x.forEach(c => c.scale(dots[0] / units[0], dots[1] / units[1]));
      const P = {
        x, fill: (q, path) => each(q, (c, s) => { c.fillStyle = s; c.beginPath(); path(c); c.fill(); }), line: (q, w, path) => each(q, (c, s) => { c.strokeStyle = s; c.lineWidth = w; c.lineCap = c.lineJoin = "round"; c.beginPath(); path(c); c.stroke(); }), rect: (q, a, b, w, h) => each(q, (c, s) => { c.fillStyle = s; c.fillRect(a, b, w, h); }), pill: (q, a, b, w, h, r) => P.fill(q, c => pill(c, a, b, w, h, r)), frame: (q, t, a, b, w, h, r) => P.line(q, t, c => pill(c, a, b, w, h, r)),
        /* a word with its feet at ``b``; ``align``: 0 left, .5 centre, 1 right; it shrinks to be at most ``most`` wide */
        write: (q, str, a, b, em, o = {}) => { const { align = .5, track = 0, most = 0 } = o, w = wide(str, track) * em; if (most && w > most) em *= most / w; each(q, (c, s) => { let at = -wide(str, track) * align; c.fillStyle = s; for (const l of str) { const g = K.letras[l]; if (g) { c.save(); c.translate(a + at * em, b); c.scale(em / 1000, em / 1000); c.fill(new window.Path2D(g[1])); c.restore(); } at += (l === " " ? .24 : g ? g[0] / 1000 : 0) + track; } }); }
      }; paint(P);
    }
    const [map, relief] = two.map(c => { const t = new T.CanvasTexture(c); t.anisotropy = 8; return t; }); return (prints[key] = S.material({ map, relief, depth }));
  }
  /* Where a piece of that page is, for ``S.sheet``: x, y, w, h in its units, from its top left corner. */
  const cell = (units, x, y, w, h) => [x / units[0], 1 - (y + h) / units[1], w / units[0], h / units[1]];
  Object.assign(E, { print, pill, cell });

  /* Small drawings for the printed faces, centred on a, b and ``s`` wide. They stand for what each indicator looks at. */
  const draw = E.draw = {
    rsi: (P, q, a, b, s) => { P.line(q, s * .09, c => { c.moveTo(a - s * .46, b + s * .1); c.bezierCurveTo(a - s * .25, b - s * .5, a - s * .1, b - s * .3, a, b + s * .05); c.bezierCurveTo(a + s * .1, b + s * .45, a + s * .28, b + s * .3, a + s * .46, b - s * .12); }); P.line([q[0], q[1], q[2], q[3]], s * .035, c => { for (const y of [-.34, .34]) { c.moveTo(a - s * .46, b + s * y); c.lineTo(a + s * .46, b + s * y); } }); },
    macd: (P, q, a, b, s) => { [.16, .34, .46, .3, .1, -.14, -.34, -.24].forEach((h, i) => P.rect(q, a - s * .46 + i * s * .118, h > 0 ? b - h * s : b, s * .085, Math.abs(h) * s)); P.line(q, s * .03, c => { c.moveTo(a - s * .48, b); c.lineTo(a + s * .48, b); }); },
    bands: (P, q, a, b, s) => { for (const d of [-1, 1]) P.line(q, s * .055, c => { c.moveTo(a - s * .46, b + d * s * .16); c.bezierCurveTo(a - s * .2, b + d * s * .14, a - s * .1, b + d * s * .44, a + s * .1, b + d * s * .38); c.bezierCurveTo(a + s * .25, b + d * s * .32, a + s * .3, b + d * s * .22, a + s * .46, b + d * s * .24); }); P.line(q, s * .085, c => { c.moveTo(a - s * .44, b + s * .03); c.lineTo(a - s * .22, b - s * .08); c.lineTo(a - s * .02, b + s * .12); c.lineTo(a + s * .2, b - s * .1); c.lineTo(a + s * .44, b + s * .02); }); },
    candles: (P, q, a, b, s, two = q) => { [[-.34, .05, .3], [-.11, -.08, .36], [.12, .04, .26], [.35, -.02, .38]].forEach(([x, y, h], i) => { const k = i % 2 ? two : q; P.rect(k, a + (x - .07) * s, b + (y - h / 2) * s, .14 * s, h * s); P.rect(k, a + (x - .014) * s, b + (y - h / 2 - .12) * s, .028 * s, (h + .24) * s); }); }
  };
  /* The signs of the three endings, as shapes 1 wide: up, down and a pause. */
  E.signs = {
    up: shape(bent([[-.16, -.48, .05], [.16, -.48, .05], [.16, .02, .01], [.42, .02, .06], [0, .5, .06], [-.42, .02, .06], [-.16, .02, .01]], 2)), down: shape(bent([[-.16, .48, .05], [-.16, -.02, .01], [-.42, -.02, .06], [0, -.5, .06], [.42, -.02, .06], [.16, -.02, .01], [.16, .48, .05]], 2)),
    wait: [...shape(box(.24, .84, .08, -.22, 0, 2)), ...shape(box(.24, .84, .08, .22, 0, 2))], check: shape(bent([[-.46, .02, .04], [-.14, -.3, .05], [.48, .32, .04], [.36, .44, .04], [-.14, -.04, .03], [-.34, .14, .04]], 2)),
    cross: shape(bent([0, 1, 2, 3].flatMap(i => { const c = Math.cos(i * PI / 2 + PI / 4), s2 = Math.sin(i * PI / 2 + PI / 4), f = (x, y, r) => [x * c - y * s2, x * s2 + y * c, r]; return [f(.11, -.11, .02), f(.5, -.11, .05), f(.5, .11, .05)]; }), 2)), plus: shape(bent([0, 1, 2, 3].flatMap(i => { const c = Math.cos(i * PI / 2), s2 = Math.sin(i * PI / 2), f = (x, y, r) => [x * c - y * s2, x * s2 + y * c, r]; return [f(.11, -.11, .02), f(.5, -.11, .05), f(.5, .11, .05)]; }), 2))
  };
  /* The mark of the shop, printed as it is: never bent, turned nor with other colours (docs/MARCA.md). */
  const BLOB = "M505.3 248.4C502.4 264.2 498.2 279.0 493.1 293.9C488.0 308.9 481.8 323.8 474.8 337.9C467.9 352.0 460.0 365.7 451.7 378.5C443.3 391.2 434.6 402.9 424.7 414.3C414.9 425.6 404.5 436.4 392.5 446.6C380.6 456.8 367.1 467.2 352.9 475.4C338.6 483.6 322.6 491.1 306.9 495.9C291.3 500.8 275.1 503.6 258.8 504.6C242.6 505.6 226.0 504.8 209.6 501.9C193.1 498.9 175.8 493.7 160.0 486.9C144.3 480.2 128.8 471.1 115.1 461.5C101.4 451.9 89.2 441.0 77.9 429.3C66.6 417.6 56.4 405.0 47.2 391.2C37.9 377.3 29.3 361.9 22.4 346.3C15.6 330.7 9.5 313.9 5.8 297.6C2.1 281.3 0.0 264.8 0.2 248.4C0.4 232.1 2.6 215.5 7.1 199.5C11.6 183.5 19.0 167.0 27.3 152.5C35.6 138.0 46.4 124.3 56.9 112.2C67.5 100.1 78.6 89.7 90.4 80.0C102.2 70.3 114.5 61.8 127.6 53.9C140.8 45.9 155.0 38.5 169.3 32.3C183.7 26.1 198.9 20.7 213.8 16.6C228.7 12.5 243.4 9.5 258.8 7.7C274.2 5.8 289.7 4.8 306.1 5.4C322.4 6.0 340.1 7.6 357.0 11.3C374.0 15.0 391.9 20.3 407.8 27.6C423.6 34.9 439.0 43.9 452.1 55.1C465.2 66.4 477.3 79.8 486.3 95.0C495.2 110.2 501.7 128.7 505.8 146.1C509.9 163.5 510.9 182.4 510.8 199.4C510.7 216.5 508.3 232.7 505.3 248.4Z", LETTER = "M91.9 252.3Q91.9 231.3 98.4 215.6Q104.8 199.8 115.3 189.3Q125.8 178.8 139.5 173.4Q153.1 168 167.5 168Q201.1 168 220.6 188.6Q240.1 209.1 240.1 249Q240.1 252.9 239.8 257.6Q239.5 262.2 239.2 265.8H137.8Q139.3 279.6 150.7 287.7Q162.1 295.8 181.3 295.8Q193.6 295.8 205.4 293.6Q217.3 291.3 224.8 288L230.8 324.3Q227.2 326.1 221.2 327.9Q215.2 329.7 207.8 331Q200.5 332.4 192.1 333.3Q183.7 334.2 175.3 334.2Q154 334.2 138.2 327.9Q122.5 321.6 112.2 310.6Q101.8 299.7 96.9 284.7Q91.9 269.7 91.9 252.3ZM196.9 235.2Q196.6 229.5 194.9 224.1Q193.3 218.7 189.9 214.5Q186.4 210.3 181.2 207.6Q175.9 204.9 168.1 204.9Q160.6 204.9 155.2 207.4Q149.8 210 146.2 214.2Q142.6 218.4 140.7 223.9Q138.7 229.5 137.8 235.2Z";
  E.mark = (P, a, b, s) => P.x.forEach((c, i) => {
    const on = (v, k) => i ? k : v, flat = "rgb(128,0,140)", g = c.createLinearGradient(20, 400, 492, 110); c.save(); c.translate(a - s / 2, b - s / 2); c.scale(s / 512, s / 512); g.addColorStop(0, "#47F9E5"); g.addColorStop(1, "#0950E3"); c.fillStyle = on(g, flat); c.fill(new window.Path2D(BLOB)); c.fillStyle = on("#fff", flat); c.fill(new window.Path2D(LETTER), "evenodd");
    const bar = (x, y, w, h) => { c.beginPath(); pill(c, x, y, w, h, 8); c.fill(); }, path = (d, w) => { c.lineWidth = w; c.lineCap = c.lineJoin = "round"; c.stroke(new window.Path2D(d)); }; bar(300, 236, 44, 72); c.strokeStyle = on("#fff", flat); path("M322 212V236M322 308V330", 14); path("M110 396H344A26 26 0 1 0 318 370", 22); c.fillStyle = c.strokeStyle = on("#DFE43E", flat); bar(370, 164, 44, 104); path("M392 136V164M392 268V292", 14); c.restore();
  });

  /* ---------- pieces that appear in several scenes ---------- */
  const upright = E.upright = { r: [PI / 2, 0, 0] }, plate = E.plate = (pts, z0, z1, bevel = .006, o = {}) => S.plate(shape(pts, o.holes), z0, z1, { bevel, n: 2, ...o });
  /* A round nail looking at +z. */
  E.stud = (r, n = 14) => S.at(S.lathe([[r, 0], [r * .94, r * .35, r * .2], [0, r * .6]], { seg: n, n: 1 }), upright);
  /* A candle of a chart: its body and its wicks. ``h``: its body; ``up``, ``low``: its wicks. The feet of the low wick at 0. */
  E.candle = (g, color, o = {}) => { const { w = .2, h = .5, up = .16, low = .12, mat = "lacquer", d = w } = o, on = E.on(g), m = o.p || [0, 0, 0], r = w * .1; on(S.lathe([[0, 0], [r, 0, r * .5], [r, low + .01]], { seg: 14, n: 2 }), C.STEEL, "steel", { p: m }); on(S.lathe([[r, low + h - .01], [r, low + h + up, r * .7], [0, low + h + up]], { seg: 14, n: 2 }), C.STEEL, "steel", { p: m }); on(S.rbox(w, h, d, w * .17, 3), color, mat, { p: [m[0], m[1] + low + h / 2, m[2]] }); };
  /* A leaf lying on z, its stalk at 0 and its tip at ``l``, a little folded along its nerve. */
  E.leaf = (l, w = .5) => { const n = S.seg(9, 5), P = [], I = [], side = t => Math.pow(Math.sin(PI * Math.pow(t, .8)), .85) * l * w * .5; for (const s of [1, -1]) for (let i = 0; i <= n; i++) { const t = i / n, h = side(t), y = l * t, b = .1 * l * Math.sin(t * 2.6); for (const u of [-1, -.5, 0, .5, 1]) P.push(h * u, y, b + Math.abs(u) * h * .42 + s * .02 * l * (1 - u * u) * Math.sin(PI * clamp(t, .04, .96))); } for (const s of [0, 1]) for (let i = 0; i < n; i++) for (let j = 0; j < 4; j++) { const a = s * (n + 1) * 5 + i * 5 + j, q = [a, a + 1, a + 6, a, a + 6, a + 5]; I.push(...(s ? q.reverse() : q)); } return S.smooth(S.mesh(P, null, I), .3); };

  /* A file of each format, with its extension in big letters: the strategy in Pine, its rules for an AI, and its versions in
     other languages; for the bots, those of their platforms. No logos: only what the file is called. */
  const KINDS = E.KINDS = { pine: [".pine", "#0950e3", "#e9f0fd", "candles"], md: [".md", "#16263a", "#eef2f7", "text"], py: [".py", "#0e7c98", "#e3f4f8", "code"], js: [".js", "#b45f06", "#fff3e0", "code"], mq5: [".mq5", "#4338ca", "#ecebfd", "candles"], cs: [".cs", "#15603c", "#e8f7ef", "code"], sello: ["", "#16263a", "#ffffff", "text"] };
  const FILE = [100, 132], LIST = Object.keys(KINDS);
  const filePrint = () => print("files", [1400, 924], [FILE[0] * 4, FILE[1] * 2], P => LIST.forEach((n, i) => {
    const [ext, dark, soft, kind] = KINDS[n], X = i % 4 * 100, Y = Math.floor(i / 4) * 132, ink = [dark, .62, 0, .4], grey = ["#c3cedb", .54, 0, .6]; P.rect(["#ffffff", .5, 0, .82], X, Y, 100, 132);
    if (kind === "candles") { P.pill([soft, .5, 0, .6], X + 9, Y + 30, 82, 50, 6); draw.candles(P, ["#12a150", .58, 0, .35], X + 50, Y + 55, 62, ["#c0392b", .58, 0, .35]); } else for (let j = 0; j < 5; j++) { const at = kind === "code" ? [0, 8, 16, 8, 0][j] : 0, w = [46, 58, 40, 52, 30][j]; P.pill(j === 0 && kind === "text" ? ink : j % 2 ? grey : [dark, .55, 0, .5], X + 11 + at, Y + 31 + j * 10, w, 4.6, 2.3); if (kind === "code") P.pill(grey, X + 15 + at + w, Y + 31 + j * 10, 12 - j, 4.6, 2.3); }
    if (ext) { P.pill(ink, X + 9, Y + 90, 82, 31, 6); P.write(["#ffffff", .74, 0, .35], ext, X + 50, Y + 112, 25, { most: 72 }); } else { for (let j = 0; j < 3; j++) P.pill(grey, X + 11, Y + 90 + j * 10, [70, 78, 40][j], 4.6, 2.3); }
  }), .006);
  E.file = (g, kind, o = {}) => {
    const { h = .66, t = .035 } = o, w = h / 1.32, f = w * .24, q = E.group(g, o.p, o.r), on = E.on(q), i = LIST.indexOf(kind), cut = [[-w / 2, -h / 2, .03], [w / 2, -h / 2, .03], [w / 2, h / 2 - f, .006], [w / 2 - f, h / 2, .006], [-w / 2, h / 2, .03]], pts = bent(cut, 3);
    on(plate(pts, -t / 2, t / 2, .007, { back: true }), C.PAPER, "card"); const face = S.grow(pts, -.007), x = i % 4 * 100, y = Math.floor(i / 4) * 132; on(S.sheet(face, t / 2 + .0015, true, cell([400, 264], x + 1, y + 1, 98, 130)), C.PAPER, "card", { stamp: filePrint() });
    on(plate(bent([[w / 2 - f, h / 2 - f, .03], [w / 2 - .004, h / 2 - f, .004], [w / 2 - f, h / 2 - .004, .004]], 3), t / 2, t / 2 + .02, .006), S.hex(KINDS[kind][1]), "shell"); return q;
  };

  /* A sealing wax, looking at +z, with a sign pressed into it. */
  E.wax = (g, sign, R = .14, color = 0xa3182a, o = {}) => { const on = E.on(g); on(S.at(S.lathe([[R, 0], [R * 1.02, .016, .012], [R * .96, .042, .014], [R * .8, .046, .01], [R * .74, .03, .008], [0, .03]], { seg: 40, n: 2, mod: (a, x) => x * (x > R * .78 ? 1 + .055 * Math.sin(a * 3 + 1) + .035 * Math.sin(a * 7) : 1) }), upright), color, "wax", o); if (sign) on(S.plate(move(sign, R * .95), .026, .043, { bevel: .005, n: 1 }), color, "wax", o); };

  /* A padlock: the joint ``<name>`` holds its body (centred) and ``<name>Arco`` its shackle, which goes up and turns. */
  E.padlock = (r, name, parent, p, s = 1) => {
    const j = r.add(name, parent, p), b = E.group(j, [0, 0, 0], [0, 0, 0], s), on = E.on(b), bolt = r.add(name + "Arco", j, [-.13 * s, .17 * s, 0]), up = E.group(bolt, [0, 0, 0], [0, 0, 0], s);
    on(S.rbox(.46, .38, .17, .05, 4), C.BLUE, "lacquer"); on(S.rbox(.47, .035, .18, .014, 2), C.STEEL, "steelbrushed", { p: [0, .135, 0] }); on(S.rbox(.47, .035, .18, .014, 2), C.STEEL, "steelbrushed", { p: [0, -.135, 0] });
    on(S.at(S.lathe([[.085, .08], [.085, .096, .006], [.066, .1, .006], [.06, .09]], { seg: 30, n: 2 }), upright), C.STEEL, "steel"); on(S.at(S.lathe([[.062, .088], [0, .088]], { seg: 24 }), upright), C.NAVY, "satin"); on(plate(circle(14, .02, 0, .014), .088, .0905, .001, { n: 1 }), 0x05080f, "matt"); on(plate(bent([[-.01, .01, .002], [-.017, -.034, .004], [.017, -.034, .004], [.01, .01, .002]], 1), .088, .0905, .001, { n: 1 }), 0x05080f, "matt");
    for (const x of [-.13, .13]) on(S.lathe([[.05, .185], [.05, .2, .006], [.036, .2]], { seg: 20, n: 2 }), C.STEEL, "steelbrushed", { p: [x, 0, 0] });
    E.on(up)(S.tube([[0, -.1, 0], [0, .1, 0], [.03, .2, 0], [.13, .255, 0], [.23, .2, 0], [.26, .1, 0], [.26, -.02, 0]], .034, { n: 34, m: 12 }), C.STEEL, "steel"); return j;
  };

  /* A magnifier, its glass on the joint and its handle down to the right. */
  const LENS = []; const lens = E.lens = (k, c = 0xffffff) => LENS[k * 100 | 0] || (LENS[k * 100 | 0] = S.material({ glass: k, color: c }));
  E.magnifier = (g, R = .24, o = {}) => { const q = E.group(g, o.p, o.r), on = E.on(q), a = o.turn === undefined ? -PI / 4 : o.turn, h = E.group(q, [0, 0, 0], [0, 0, a - PI / 2 + PI]); on(S.at(S.lathe([[R, -.03], [R + .018, -.034, .008], [R + .036, -.02, .01], [R + .036, .02, .01], [R + .018, .034, .008], [R, .03, .004], [R - .008, 0], [R, -.03]], { seg: 48, n: 2 }), upright), C.STEEL, "steel"); on(S.at(S.lathe([[R - .004, .002], [R * .6, .012, .05], [0, .016]], { seg: 36, n: 3 }), upright), 0xdff0ff, "glassy", { stamp: lens(.16), shade: false }); const k = E.on(h); k(S.lathe([[.026, -R - .16], [.03, -R - .15, .006], [.03, -R - .03, .006], [.022, -R - .02]], { seg: 18, n: 2 }), C.BRASS, "gold"); k(S.lathe([[0, -R - .52], [.036, -R - .52, .02], [.05, -R - .4, .05], [.038, -R - .17, .01], [.02, -R - .15]], { seg: 22, n: 3 }), C.NAVY, "lacquer"); return q; };

  /* The box of a strategy: cardboard in the blue of the shop, with its mark. The joints ``<name>L R F B`` are its flaps.
     W, H, D: its size; it stands on y = 0. */
  const packPrint = () => print("pack", [1024, 768], [200, 150], P => { P.rect(["#0950e3", .5, 0, .46], 0, 0, 200, 150); P.fill(["#0b47c7", .5, 0, .42], c => { c.moveTo(0, 150); c.lineTo(0, 104); c.bezierCurveTo(60, 84, 120, 142, 200, 96); c.lineTo(200, 150); c.closePath(); }); P.pill(["#ffffff", .56, 0, .5], 56, 26, 88, 88, 24); E.mark(P, 100, 70, 74); for (let i = 0; i < 4; i++) P.pill(["#ffffff", .55, 0, .5], 62 + i * 20.5, 126, 15, 5, 2.5); });
  E.pack = (r, name, parent, p, W = .96, H = .66, D = .66) => {
    const j = r.add(name, parent, p), on = E.on(j), t = .024, half = W / 2, far2 = D / 2, KRAFT = 0xe6d3b3, wall = (w, h) => S.rbox(w, h, t, .009, 1);
    for (const d of [-1, 1]) { on(wall(W, H), C.BLUE, "card", { p: [0, H / 2, d * (far2 - t / 2)] }); on(S.rbox(t, H, D - t * 2, .009, 1), 0x0847c9, "card", { p: [d * (half - t / 2), H / 2, 0] }); }
    on(S.sheet(box(W - .02, H - .02, .008, 0, H / 2, 2), far2 + .0012), C.PAPER, "card", { stamp: packPrint() }); on(S.rbox(W - .03, .02, D - .03, .006, 1), KRAFT, "card", { p: [0, .012, 0] });
    /* inside it is plain cardboard */
    for (const d of [-1, 1]) { on(S.sheet(box(W - t * 2, H - .02, .004, 0, H / 2, 1), 0), KRAFT, "card", { p: [0, 0, d * (far2 - t - .002)], r: [0, d > 0 ? PI : 0, 0] }); on(S.sheet(box(D - t * 2, H - .02, .004, 0, H / 2, 1), 0), KRAFT, "card", { p: [d * (half - t - .002), 0, 0], r: [0, -d * PI / 2, 0] }); }
    /* four flaps, each with its hinge at the rim; closed they lie flat */
    for (const [n, d, w, l, ry] of [["F", 1, W, D / 2, 0], ["B", 1, W, D / 2, PI], ["L", 1, D - .05, W * .3, PI / 2], ["R", 1, D - .05, W * .3, -PI / 2]]) { const hinge = E.group(j, [n === "L" ? half - t / 2 : n === "R" ? -half + t / 2 : 0, H + (n === "F" || n === "B" ? .012 : 0), n === "F" ? far2 - t / 2 : n === "B" ? -far2 + t / 2 : 0], [0, ry, 0]); const f = r.add(name + n, hinge, [0, 0, 0]), q = E.on(f); q(S.rbox(w - .012, t * .8, l - .006, .007, 1), C.BLUE, "card", { p: [0, 0, -l / 2] }); q(S.sheet(box(w - .03, l - .024, .004, 0, 0, 1), 0), KRAFT, "card", { p: [0, -t * .42, -l / 2], r: [PI / 2, 0, 0] }); }
    return j;
  };
  /* Its flaps, from closed (0) to open (1). */
  E.flaps = (a, name, u, v = u) => { a(name + "F", "rx", 3.06 * u); a(name + "B", "rx", 2.35 * u); a(name + "L", "rx", 2.2 * v); a(name + "R", "rx", 2.2 * v); };

  /* An envelope. ``<name>`` its body, centred, ``<name>Solapa`` its flap (0 open and up, as it rests) and, inside, whatever
     the scene hangs from ``<name>``. ``E.shut(a, name, u)`` closes it. */
  E.envelope = (r, name, parent, p, W = .96, H = .62, o = {}) => {
    const j = r.add(name, parent, p), on = E.on(j), color = o.color || C.PAPER, edge = o.edge || 0xe9f0fd, t = .05; on(plate(box(W, H, .03, 0, 0, 3), -t / 2 - .012, -t / 2, .005, { back: true }), color, "card"); on(S.sheet(box(W - .03, H - .03, .02, 0, 0, 2), -t / 2 + .0015), o.inside || C.BLUE, "card"); on(S.rbox(W - .01, .014, t, .005, 1), edge, "card", { p: [0, -H / 2 + .007, 0] }); for (const d of [-1, 1]) on(S.rbox(.014, H - .02, t, .005, 1), edge, "card", { p: [d * (W / 2 - .007), 0, 0] });
    for (const d of [-1, 1]) { const q = [[d * (W / 2 - .004), -H / 2 + .012, .02], [d * (W / 2 - .004), H / 2 - .008, .02], [d * .03, -.02, .05]]; on(plate(bent(d > 0 ? q : [...q].reverse(), 3), t / 2 - .004, t / 2 + .007, .004), edge, "card"); } on(plate(bent([[-W / 2 + .008, -H / 2 + .004, .02], [W / 2 - .008, -H / 2 + .004, .02], [0, .06, .07]], 4), t / 2 + .004, t / 2 + .016, .005), color, "card");
    /* the flap hangs from the sheet at the back: open, it stays behind what comes out */ const f = r.add(name + "Solapa", j, [0, H / 2 - .004, 0]); f.rotation.x = -PI - .16; const q = E.on(f); q(S.tess(plate(bent([[-W / 2 + .006, 0, .02], [0, -H * .62, .08], [W / 2 - .006, 0, .02]], 4), t / 2 + .014, t / 2 + .026, .005, { back: true }), .5), color, "card"); return j;
  };
  E.shut = (a, name, u) => a(name + "Solapa", "rx", (PI + .16) * u);

  /* A round badge with a sign, looking at +z. */
  E.badge = (g, sign, R, color, o = {}) => { const on = E.on(E.group(g, o.p, o.r)); on(S.at(S.lathe([[0, -.03], [R * .94, -.03, .01], [R, -.014, .01], [R, .014, .01], [R * .9, .026, .008], [R * .84, .016, .006], [0, .016]], { seg: 40, n: 2 }), upright), color, "lacquer"); on(S.plate(move(E.signs[sign], R * 1.12), .012, .034, { bevel: .006, n: 1 }), C.PAPER, "shell"); };
  /* The floor of a scene: a thick tray with a steel line. */
  E.tray = (on, w, d, h = .1, o = {}) => { const c = o.color === undefined ? C.NAVY : o.color; on(S.rbox(w, h, d, Math.min(.035, h * .4), 3), c, o.mat || "deck", { p: [0, h / 2, 0] }); on(S.rbox(w + .008, .012, d + .008, .005, 1), C.STEEL, "steel", { p: [0, h * .24, 0] }); };
  K.edge = E;
})();
