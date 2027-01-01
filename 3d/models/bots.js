/* The private bag of bots: a robot for each platform, the safe (empty and open, or shut with its wax), and the padlock and the wax on
   their own. The robots have no eyes nor a face: their head is a screen with what they look at, the market. And no logos: on the
   chest, the extension of the file that one downloads. */
(function () {
  "use strict";
  if (!window.m3d || !m3d.edge) return;
  const K = m3d, S = K.estudio, E = K.edge, C = E.C, PI = Math.PI, sin = Math.sin, cos = Math.cos, { ease, hop, fall, pop, settle, unit } = E, ALL = ["sx", "sy", "sz"];
  const show0 = (a, j, s) => E.size(a, j, Math.max(.001, s)), scene = d => E.model({ kind: "scene", ...d });

  /* ---------- the robots ---------- */
  const TYPE = { mq5: { main: 0x4f46e5, dark: 0x2f2a9c, ext: ".mq5", lamp: 0xa5b4ff }, cs: { main: 0x1a8a57, dark: 0x0d4f31, ext: ".cs", lamp: 0x7ff0b4 }, py: { main: 0x1590b0, dark: 0x0a5266, ext: ".py", lamp: 0x6fe7ff } }, KEYS = Object.keys(TYPE);
  const chest = () => E.print("pecho", [768, 192], [192, 48], P => KEYS.forEach((k, i) => { const X = i * 64, hex = "#" + TYPE[k].dark.toString(16).padStart(6, "0"); P.rect(["#ffffff", .5, 0, .35], X, 0, 64, 48); P.write([hex, .68, 0, .3], TYPE[k].ext, X + 32, 31, 21, { most: 52 }); }), .005);
  const bars4 = [.1, .17, .07, .13, .09];
  /* ``pre``: what its joints are called («a» + "Cabeza"); in a model of its own, the names of the kit (armL, legL…). */
  function robot(r, parent, kind, pre = "", o = {}) {
    const t = TYPE[kind], n = s => pre ? pre + s[0].toUpperCase() + s.slice(1) : s, J = (s, p, at) => r.add(n(s), p, at), shell = [C.PAPER, "shell"], round = kind === "py", tall = kind === "cs";
    const hip = .3, H = tall ? .5 : .42, torso = J("torso", parent, [0, hip, 0]), on = E.on(torso), R = tall ? .2 : .255;
    /* the body: a box, a tube or a ball */
    if (kind === "mq5") { on(S.rbox(.56, H, .36, .085, 4), t.main, "lacquer", { p: [0, H / 2, 0] }); on(S.rbox(.572, .035, .372, .015, 2), t.dark, "satin", { p: [0, .075, 0] }); } else if (tall) { on(S.lathe([[0, 0], [R * .78, 0, .04], [R, .07, .05], [R, H - .06, .07], [R * .7, H, .03], [0, H]], { seg: 46, n: 4 }), t.main, "lacquer"); on(S.ring(R + .002, .013, { n: 46, m: 9 }), t.dark, "satin", { p: [0, .09, 0], r: [PI / 2, 0, 0] }); } else { on(S.ball(.275, .235, .24, 40), t.main, "lacquer", { p: [0, H / 2, 0] }); on(S.ring(.262, .012, { n: 46, m: 9 }), t.dark, "satin", { p: [0, .13, 0], r: [PI / 2, 0, 0], s: [1, .88, 1] }); }
    const z = tall ? R : round ? .236 : .18, plateAt = [0, tall ? .27 : .235, 0], cell = E.cell([192, 48], KEYS.indexOf(kind) * 64 + 1, 1, 62, 46), w = .235, tag = S.tess(S.sheet(E.box(w, w * .74, .03, 0, 0, 3), .012, true, cell), .07), back = S.tess(E.plate(E.box(w + .03, w * .74 + .03, .04, 0, 0, 3), -.004, .01, .005, { n: 1 }), .07), curve = g => { if (!tall) return S.at(g, { p: [0, 0, z] }); /* around the tube, and its picture stays */ const q = g.clone(), P = q.attributes.position, N = q.attributes.normal; for (let i = 0; i < P.count; i++) { const t = P.getX(i) / z, d = z + P.getZ(i), nx = N.getX(i), nz = N.getZ(i); P.setXYZ(i, sin(t) * d, P.getY(i), cos(t) * d); N.setXYZ(i, nx * cos(t) + nz * sin(t), N.getY(i), nz * cos(t) - nx * sin(t)); } return q; };
    on(curve(back), C.STEEL, "steelbrushed", { p: plateAt }); const sheet = curve(tag); on(sheet, C.PAPER, "shell", { p: plateAt, stamp: chest() });
    on(S.lathe([[.06, H - .03], [.06, H + .05], [.05, H + .06]], { seg: 20 }), C.STONE, "steelbrushed"); for (const y of [0, .022, .044]) on(S.ring(.062, .009, { n: 20, m: 7 }), 0x3b4a60, "rubber", { p: [0, H + y, 0], r: [PI / 2, 0, 0] });
    /* the head: a screen with its little bars */
    const h = J("cabeza", torso, [0, H + .055, 0]), q = E.on(h), W = tall ? .4 : round ? .46 : .5, HH = tall ? .34 : .31, D = tall ? .34 : .3; if (round) q(S.lathe([[0, 0], [.2, 0, .05], [.245, .1, .08], [.2, .28, .1], [0, .34]], { seg: 46, n: 5 }), ...shell, { s: [1, 1, .74] }); else q(S.rbox(W, HH, D, tall ? .13 : .075, 5), ...shell, { p: [0, HH / 2, 0] });
    const fz = round ? .165 : D / 2, sw = W * (round ? .74 : .8), sh = HH * .62, sy = round ? .165 : HH * .5; q(S.rbox(sw + .03, sh + .03, .05, .02, 3), t.dark, "satin", { p: [0, sy, fz - .014] }); q(S.rbox(sw, sh, .05, .016, 3), 0x0d1828, "screen", { p: [0, sy, fz - .005] });
    const b = J("barras", h, [0, sy - sh * .36, fz + .0205]), e = E.on(b); bars4.forEach((v, i) => e(S.rbox(.022, v * (sh / .2), .008, .004, 1), t.lamp, "light", { p: [(i - 2) * sw * .155, v * (sh / .2) / 2, 0], shade: false }));
    const top = round ? .33 : HH; if (tall) for (const d of [-1, 1]) { q(S.at(S.lathe([[0, 0], [.07, 0, .015], [.07, .035, .015], [.03, .045], [0, .045]], { seg: 26, n: 2 }), { r: [0, 0, -d * PI / 2], p: [d * (W / 2 - .006), HH * .5, 0] }), t.main, "lacquer"); } if (!tall || o.antenna) { q(S.lathe([[.011, top - .01], [.008, top + .13]], { seg: 10 }), C.STEEL, "steel"); q(S.ball(.034, .034, .034, 20), t.lamp, "lamp", { p: [0, top + .15, 0] }); q(S.lathe([[.035, top - .012], [.03, top + .012, .006], [.011, top + .016]], { seg: 18, n: 1 }), t.main, "lacquer"); } else q(S.lathe([[0, top - .012], [.1, top - .008], [.07, top + .022, .014], [0, top + .028]], { seg: 26, n: 2 }), t.main, "lacquer");
    /* arms and legs: steel joints, a hand like a pincer and a foot */
    const ax = kind === "mq5" ? .315 : tall ? .235 : .28, ay = H - (round ? .15 : .085); for (const [s, d] of [["L", 1], ["R", -1]]) {
      const arm = J("arm" + s, torso, [ax * d, ay, 0]), p = E.on(arm); arm.rotation.z = .22 * d; p(S.ball(.058, .058, .058, 22), t.dark, "satin"); p(S.tube([[0, 0, 0], [.012 * d, -.11, .01], [0, -.2, .03]], .027, { n: 12, m: 10 }), C.STEEL, "steelbrushed"); p(S.lathe([[0, 0], [.05, 0, .015], [.056, .07, .02], [.034, .09, .01], [0, .09]], { seg: 22, n: 2 }), t.main, "lacquer", { p: [0, -.27, .03] }); for (const k of [-1, 1]) p(S.tube([[k * .025, -.26, .03], [k * .05, -.305, .036], [k * .018, -.345, .044]], .016, { n: 8, m: 8 }), C.STEEL, "steelbrushed"); r.anchor(n("hand" + s), arm, [0, -.31, .05]);
      const leg = J("leg" + s, pre ? parent : r.root, [(tall ? .095 : .135) * d, hip + .02, 0]), g = E.on(leg); g(S.lathe([[.04, -.24], [.034, 0]], { seg: 16 }), C.STEEL, "steelbrushed"); for (const y of [-.07, -.12, -.17]) g(S.ring(.04, .009, { n: 18, m: 7 }), 0x3b4a60, "rubber", { p: [0, y, 0], r: [PI / 2, 0, 0] }); g(S.rbox(.17, .095, .25, .04, 3), t.main, "lacquer", { p: [0, -hip + .03, .035] }); g(S.rbox(.176, .02, .256, .009, 1), 0x24324a, "rubber", { p: [0, -hip - .006, .035] });
    }
    return { torso, head: h };
  }
  /* The bars of its screen, as when it makes its sums. */
  const sums = (a, j, k, u, t) => { a(j, "sy", u * .55 * Math.sin(k * 26) * Math.sin(k * 11 + t)); };
  const only = ["wave", "smile", "hop", "walk", "jump", "sleep", "turn"];
  K.define("robot", E.model({
    kind: "pet", name: "Robot, uno por plataforma", stages: KEYS, floor: [1.1, .8], q: .62, only,
    build(K, o) { const r = K.rig(), p = robot(r, r.body, TYPE[o.stage] ? o.stage : "mq5"); r.anchor("head", p.head, [0, .34, 0]); r.anchor("eyes", p.head, [0, .16, .16]); r.anchor("neck", p.torso, [0, .46, 0]); r.anchor("chest", p.torso, [0, .24, .2]); r.anchor("back", p.torso, [0, .24, -.2]); return r; },
    moves: {
      calcula: { dur: 2.2, label: "Hace sus cuentas", f(a, k) { const u = hop(k, 0, 1); sums(a, "barras", k, Math.min(1, u * 1.6), 0); a("cabeza", "ry", .42 * Math.sin(k * PI * 2) * u); a("cabeza", "rz", .07 * Math.sin(k * PI * 4) * u); a("armL", "rx", -1.25 * ease(k, .05, .25) * (1 - ease(k, .8, .98))); a("armR", "rx", -1.25 * ease(k, .1, .3) * (1 - ease(k, .8, .98))); a("armL", "rz", -.3 * hop(k, .05, .98) + .12 * Math.sin(k * 40) * u); a("armR", "rz", .3 * hop(k, .05, .98) + .12 * Math.cos(k * 40) * u); } },
      asiente: { dur: 1.2, label: "Listo", f(a, k) { const u = hop(k, 0, .45) + .7 * hop(k, .45, .85); a("cabeza", "rx", .3 * u); a("cabeza", "y", -.015 * u); a("body", "sy", -.03 * u); a("armR", "rz", -1.9 * hop(k, .08, .95)); } }
    }
  }));
  K.define("robots", scene({
    name: "La cartera: la familia de robots", floor: [2.5, 1.2], q: .52,
    build(K) { const r = K.rig(); E.tray(E.on(r.body), 2.3, .68, .09); ["cs", "mq5", "py"].forEach((k, i) => { const j = r.add("robot" + i, r.body, [(i - 1) * .73, .125, i === 1 ? .05 : -.02]); j.rotation.y = (1 - i) * .2; robot(r, j, k, "abc"[i]); }); return r; },
    moves: { presentarse: { dur: 3, label: "Se presentan", f(a, k) {
      ["a", "b", "c"].forEach((n, i) => { const s = .04 + i * .2, e = s + .4, u = ease(k, s, s + .1) * (1 - ease(k, e - .1, e)); a("robot" + i, "y", .09 * hop(k, s, s + .14)); a("robot" + i, "sy", -.05 * hop(k, s + .13, s + .22)); a(n + "ArmL", "rz", (2.2 + .35 * Math.sin(k * 42)) * u); a(n + "Cabeza", "rz", -.1 * u); a(n + "Cabeza", "ry", .2 * u); sums(a, n + "Barras", k, u, i); });
      for (const n of ["a", "b", "c"]) { const u = hop(k, .82, 1); a(n + "Cabeza", "rx", .16 * u); }
    } } }
  }));

  /* ---------- the safe ---------- */
  const SW = 1.1, SH = 1.08, SD = .78, SY = .09, T2 = .085, AJAR = -1.95, HALFOPEN = -1.55, HINGE = [-SW / 2 + .07, SY + SH / 2, SD / 2];
  function safe(r, o = {}) {
    const b = E.on(r.body), body = 0x22365a, mid = SY + SH / 2; for (const d of [-1, 1]) b(S.rbox(T2, SH, SD, .03, 2), body, "gunmetal", { p: [d * (SW / 2 - T2 / 2), mid, 0] }); for (const d of [-1, 1]) b(S.rbox(SW - .03, T2, SD - .006, .03, 2), body, "gunmetal", { p: [0, mid + d * (SH / 2 - T2 / 2), 0] }); b(S.rbox(SW - .05, SH - .05, T2, .02, 2), body, "gunmetal", { p: [0, mid, -SD / 2 + T2 / 2] });
    b(S.trim(E.box(SW - .17, SH - .17, .05, 0, 0, 4), [[0, -.02], [0, .006, .004], [.022, .006, .004], [.026, -.01]], { n: 1 }), C.STEEL, "steelbrushed", { p: [0, mid, SD / 2 - .002] });
    /* inside: blue velvet, a shelf with its steel edge */
    const iw = SW - T2 * 2, ih = SH - T2 * 2, id = SD - T2, V = 0x1747b5, lay = (w, h, p, rr) => b(S.tess(S.sheet(E.box(w, h, .004, 0, 0, 1), 0), .25), V, "velvet", { p, r: rr }); lay(iw, ih, [0, mid, -SD / 2 + T2 + .002]); for (const d of [-1, 1]) { lay(id, ih, [d * (iw / 2 - .002), mid, T2 / 2], [0, -d * PI / 2, 0]); lay(iw, id, [0, mid + d * (ih / 2 - .002), T2 / 2], [d * PI / 2, 0, 0]); }
    for (const x of [-1, 1]) for (const z of [-1, 1]) b(S.lathe([[0, 0], [.055, 0, .012], [.06, .05, .012], [.05, SY + .02]], { seg: 20, n: 2 }), C.STEEL, "steelbrushed", { p: [x * (SW / 2 - .12), 0, z * (SD / 2 - .12)] }); for (const y of [-.3, .3]) { b(S.lathe([[0, -.085], [.03, -.085, .01], [.03, .085, .01], [0, .085]], { seg: 18, n: 2 }), C.STEEL, "steel", { p: [-SW / 2 + .05, mid + y, SD / 2 + .03] }); }
    /* the door. Its hinge is on the left: shut it lies in front, open it turns towards us */
    const d = r.add("puerta", r.body, HINGE), on = E.on(d), w = SW - .1, h = SH - .1, cx = w / 2 - .02; on(S.rbox(w, h, .1, .035, 3), 0x2a4270, "gunmetal", { p: [cx, 0, .055] }); on(S.trim(E.box(w - .16, h - .16, .05, 0, 0, 4), [[0, 0], [0, .012, .005], [-.022, .012, .005], [-.022, 0]], { n: 1 }), C.BLUE, "lacquer", { p: [cx, 0, .104] }); on(S.rbox(w - .15, h - .15, .05, .03, 2), 0x1d2f50, "gunmetal", { p: [cx, 0, -.018] }); on(S.sheet(E.box(w - .24, h - .24, .03, 0, 0, 3), 0), V, "velvet", { p: [cx, 0, -.0445], r: [0, PI, 0] });
    for (const y of [-.3, 0, .3]) on(S.lathe([[0, 0], [.032, 0, .006], [.032, .07, .008], [0, .07]], { seg: 18, n: 2 }), C.STEEL, "steel", { p: [cx + w / 2 - .09, y, -.018], r: [0, 0, -PI / 2] });
    /* a rivet in each corner, a small plate and two lines pressed in its sides */
    for (const x of [-1, 1]) for (const y of [-1, 1]) on(S.at(S.lathe([[.021, 0], [.019, .008, .005], [0, .012]], { seg: 16, n: 2 }), E.upright), C.STEEL, "steel", { p: [cx + x * (w / 2 - .04), y * (h / 2 - .04), .104] }); on(S.rbox(.2, .05, .012, .005, 1), C.BRASS, "goldbrushed", { p: [cx + .17, .2, .106] }); for (const q of [-1, 1]) on(S.at(E.stud(.006, 10), { p: [cx + .17 + q * .086, .2, .112] }), 0x6b5222, "steel"); for (const d2 of [-1, 1]) for (const y of [-.26, .26]) b(S.rbox(.012, .03, SD - .2, .005, 1), C.STEEL, "steelbrushed", { p: [d2 * (SW / 2 + .001), mid + y, 0] });
    /* the dial, above, and the wheel */
    const dial = E.print("dial", [256, 256], [100, 100], P => { P.rect(["#1b2b45", .5, .5, .35], 0, 0, 100, 100); for (let i = 0; i < 40; i++) { const t = i / 40 * PI * 2, l = i % 5 ? 41 : 36; P.line(["#f4f8ff", .6, 0, .4], i % 5 ? 1.2 : 2.6, c => { c.moveTo(50 + Math.sin(t) * 46, 50 - Math.cos(t) * 46); c.lineTo(50 + Math.sin(t) * l, 50 - Math.cos(t) * l); }); } }), at = [cx - .16, .2, .105]; on(S.at(S.lathe([[.125, 0], [.125, .022, .008], [.108, .026, .004], [.104, .02]], { seg: 44, n: 2 }), E.upright), C.STEEL, "steel", { p: at }); on(S.sheet(E.circle(40, .105), .0215), C.PAPER, "steelbrushed", { p: at, stamp: dial }); on(S.at(S.lathe([[.05, .02], [.046, .06, .008], [.034, .066, .006], [0, .066]], { seg: 28, n: 2, mod: (a, x) => x * (1 + .03 * Math.cos(a * 14)) }), E.upright), C.STEEL, "steelturned", { p: at }); on(S.rbox(.007, .03, .004, .0015, 1), C.RED, "satin", { p: [at[0], at[1] + .088, at[2] + .0225] });
    const wheel = r.add("rueda", d, [cx - .02, -.13, .11]), q = E.on(wheel); q(S.at(S.lathe([[.06, -.005], [.055, .05, .01], [.04, .085, .015], [0, .09]], { seg: 28, n: 2 }), E.upright), C.STEEL, "steel"); q(S.ring(.185, .021, { n: 52, m: 12 }), C.STEEL, "steel", { p: [0, 0, .06] }); for (let i = 0; i < 5; i++) { const t = i * PI * 2 / 5; q(S.tube([[Math.sin(t) * .04, Math.cos(t) * .04, .055], [Math.sin(t) * .225, Math.cos(t) * .225, .06]], .0145, { n: 6, m: 9 }), C.STEEL, "steel"); q(S.ball(.027, .027, .027, 16), C.BLUE, "lacquer", { p: [Math.sin(t) * .238, Math.cos(t) * .238, .06] }); }
    return { door: d, mid, cx, w };
  }
  /* The places that wait, one for each kind of file. */
  const NICHE = [["mq5", TYPE.mq5.main], ["cs", TYPE.cs.main], ["py", TYPE.py.main]];
  K.define("caja-vacia", scene({
    name: "Aún no hay cartera: la caja vacía", floor: [1.9, 1.5], q: .55, shades: [[56, .7], [18, .75]],
    build(K) {
      const r = K.rig(); safe(r); r.puerta.rotation.y = AJAR; const b = E.on(r.body), y = SY + T2 + .002; NICHE.forEach(([, c], i) => { const x = (i - 1) * .28; b(S.lathe([[0, 0], [.115, 0, .008], [.115, .05, .01], [.1, .056, .005], [0, .056]], { seg: 34, n: 2 }), C.STEEL, "steelbrushed", { p: [x, y, .08] }); const l = r.add("sitio" + i, r.body, [x, y + .058, .08]); E.on(l)(S.ring(.09, .009, { n: 34, m: 7 }), S.hex(new K.T.Color(c)), "lamp", { r: [PI / 2, 0, 0], shade: false }); });
      /* two hooks with nothing on them, and the light inside */
      b(S.rbox(.5, .02, .05, .008, 1), 0xf3f8ff, "light", { p: [0, SY + SH - T2 - .014, .16], shade: false }); return r;
    },
    idle() {},
    moves: { esperar: { dur: 2.6, label: "Espera a los bots", f(a, k) { a("puerta", "ry", .16 * settle(k, 0, .9, 3)); a("rueda", "rz", -.5 * hop(k, 0, .5)); NICHE.forEach((_, i) => { const u = hop(k, .16 + i * .2, .5 + i * .2); a("sitio" + i, "y", .1 * u); a("sitio" + i, "sx", .16 * u); a("sitio" + i, "sy", .16 * u); a("sitio" + i, "sz", .6 * u); }); } } }
  }));
  K.define("sello", scene({
    name: "El sello: la caja se cierra", floor: [1.9, 1.5], q: .52,
    build(K) {
      const r = K.rig(), s = safe(r), y = SY + T2; NICHE.forEach(([kind], i) => { const j = r.add("bot" + i, r.body, [(i - 1) * .29, y + .225, .12 + i * .02]); j.rotation.set(-.16, .0, 0); E.file(j, kind, { h: .42, t: .04 }); });
      const at = [s.cx + s.w / 2 + .012, 0, .112], tape = r.add("cinta", s.door, at), on = E.on(tape); for (const [a, l] of [[-.5, .26], [.42, .23]]) on(E.plate(E.bent([[-.035, 0, .003], [-.035, -l, .002], [0, -l + .03, .002], [.035, -l, .002], [.035, 0, .003]], 1), 0, .006, .002, { n: 1 }), 0xa51f3a, "satin", { r: [0, 0, a], p: [0, 0, .002] });
      const w = r.add("lacre", s.door, [at[0], 0, at[2] + .004]); E.wax(w, E.move(E.word("#", 1.1, { most: 40 }), 1, 0, -.38), .155, 0x8c1a30); return r;
    },
    idle() {},
    moves: { sellar: { dur: 3, label: "Se cierra y se sella", f(a, k) {
      const shut = k < .3 ? fall(k, .03, .3) : 1; a("puerta", "ry", HALFOPEN * (1 - shut) - .05 * hop(k, .3, .38)); const bump = settle(k, .3, .46, 4); a("body", "x", .02 * bump); a("rueda", "rz", -PI * 1.2 * (1 - ease(k, .36, .58))); E.size(a, "cinta", Math.max(.001, pop(k, .75, .88)));
      const land = fall(k, .6, .76); show0(a, "lacre", pop(k, .58, .66)); /* it leaves where it was, small, and only then goes up */ const up = ease(k, .15, .45); a("lacre", "y", .78 * up * (1 - land)); a("lacre", "z", .34 * up * (1 - ease(k, .6, .76))); a("lacre", "rz", -.9 * up * (1 - land)); a("lacre", "rx", -.5 * up * (1 - land)); const press = hop(k, .75, .86); a("lacre", "sz", -.45 * press); a("lacre", "sx", .1 * press); a("lacre", "sy", .1 * press); a("body", "sy", -.014 * press); a("body", "x", -.01 * settle(k, .76, .95, 3));
    } } }
  }));

  /* ---------- the padlock and the wax, on their own ---------- */
  K.define("candado", E.model({
    kind: "thing", name: "El candado", floor: [.8, .5], q: .5, build(K) { const r = K.rig(); E.padlock(r, "cuerpo", r.body, [0, .38, 0], 1.6); E.eyes(r, r.body, [0, .5, .17]); return r; },
    moves: { abrir: { dur: 1.2, hold: true, label: "Se abre", f(a, k) { a("cuerpo", "rz", .1 * Math.sin(k * 60) * hop(k, 0, .22)); a("cuerpoArco", "y", .16 * pop(k, .2, .5)); a("cuerpoArco", "ry", -.8 * ease(k, .44, .8)); a("cuerpo", "y", .05 * hop(k, .2, .5)); } }, cerrar: { dur: .9, label: "Se cierra", f(a, k) { const u = 1 - fall(k, .1, .5); a("cuerpoArco", "y", .16 * u); a("cuerpoArco", "ry", -.8 * (1 - ease(k, 0, .3))); a("cuerpo", "y", -.05 * hop(k, .46, .8)); } } }
  }));
  K.define("lacre", E.model({
    kind: "thing", name: "El lacre y su sello", floor: [1.1, .8], q: .5,
    build(K) {
      const r = K.rig(), b = E.on(r.body); b(E.plate(E.box(.96, .62, .03, 0, 0, 3), 0, .02, .005, { back: true }), 0xfbf6ea, "card", { p: [0, .0, 0], r: [-PI / 2, 0, 0] }); for (let i = 0; i < 4; i++) b(new K.T.BoxGeometry(i ? .3 - i * .05 : .22, .002, .022), i ? 0xc3cedb : 0x0950e3, "satin", { p: [-.42 + (i ? .3 - i * .05 : .22) / 2, .021, -.2 + i * .07] });
      const w = r.add("gota", r.body, [.2, .02, .05]); w.rotation.x = -PI / 2; E.wax(w, E.move(E.word("#", 1.1, { most: 30 }), 1, 0, -.38), .17, 0x8c1a30); const s = r.add("cuno", r.body, [-.22, .05, .1]), on = E.on(s); s.rotation.set(0, 0, 0); on(S.lathe([[0, 0], [.115, 0, .008], [.12, .05, .012], [.07, .075, .02], [.045, .1, .01], [0, .1]], { seg: 50, n: 2 }), C.BRASS, "gold"); on(S.lathe([[.04, .095], [.05, .13, .02], [.036, .2, .04], [.075, .36, .07], [.05, .45, .05], [0, .46]], { seg: 50, n: 3 }), 0x7a4524, "darkwood"); E.eyes(r, r.body, [.2, .2, .2], .04); return r;
    },
    idle() {}, moves: { estampar: { dur: 1.8, label: "Estampa", f(a, k) { const u = ease(k, .04, .28) * (1 - ease(k, .68, .96)); a("cuno", "x", .42 * u); a("cuno", "z", -.05 * u); a("cuno", "y", .34 * (hop(k, .04, .44) + hop(k, .6, .96)) * (1 - hop(k, .42, .62)) + .02 * ease(k, .24, .34) * (1 - ease(k, .64, .74))); /* a drop of wax that opens under the stamp */ const press = ease(k, .44, .57); E.size(a, "gota", .3 + .7 * press); a("cuno", "rz", -.25 * hop(k, .04, .34)); } } }
  }));

  /* ---------- nothing matches: a robot looks along an empty shelf ---------- */
  K.define("ninguna", scene({
    name: "Ninguna coincide: el estante vacío", floor: [2.3, 1.2], q: .56,
    build(K) {
      const r = K.rig(), b = E.on(r.body), OAK = 0xd8ab72, W = 1.06, H = 1.34, D = .34, X = .44; for (const d of [-1, 1]) b(S.rbox(.045, H, D, .014, 2), OAK, "wood", { p: [X + d * (W / 2), H / 2 + .05, -.1] }); for (const y of [.1, .52, .94, H + .05]) b(S.rbox(W + (y > 1 ? .1 : 0), .045, D + (y > 1 ? .03 : 0), .014, 2), OAK, "wood", { p: [X, y, -.1] }); b(S.rbox(W, H, .022, .008, 1), 0xd3e0f2, "lamp", { p: [X, H / 2 + .05, -.1 - D / 2 + .012], shade: false }); b(S.rbox(W + .08, .06, D + .05, .02, 2), C.NAVY, "lacquer", { p: [X, .03, -.1] });
      /* the outline of what is not there */
      for (const y of [.1225, .5425, .9625]) for (let i = 0; i < 3; i++) b(S.trim(E.box(.2, .15, .02, 0, 0, 2), [[0, 0], [0, .005, .002], [-.008, .005, .002], [-.008, 0]], { n: 1 }), 0xa9bbd0, "satin", { p: [X + (i - 1) * .31, y, -.08], r: [-PI / 2, 0, 0] });
      const j = r.add("robot", r.body, [-.66, .0, .22]); j.rotation.y = 1.08; j.position.y = .035; robot(r, j, "py", "a"); r.aArmR.rotation.set(-1.25, 0, -.1); const l = r.add("lupa", r.aArmR, [0, -.33, .045]); l.rotation.set(1.25, 0, .1); E.magnifier(l, .17, { turn: -PI / 2, p: [0, .5, 0] }); return r;
    },
    moves: { buscar: { dur: 2.8, label: "Busca y no hay", f(a, k) {
      const u = ease(k, .02, .14) * (1 - ease(k, .62, .74)), q = Math.sin(unit(k, .08, .68) * PI * 2); a("aArmR", "rx", -.34 * q * u); a("lupa", "rx", .34 * q * u); a("aArmR", "rz", .25 * Math.sin(k * 15) * u); a("aCabeza", "rx", -.24 * q * u); a("robot", "x", .1 * u); a("robot", "ry", .22 * Math.sin(k * 8) * u); sums(a, "aBarras", k, u, 0);
      const s = hop(k, .72, 1); a("aArmL", "rz", .95 * s); a("aArmR", "rx", .5 * s); a("aArmR", "rz", -.5 * s); a("aTorso", "sy", .03 * s); a("aCabeza", "rz", .22 * s); a("robot", "ry", -.6 * s); a("aBarras", "sy", -.8 * s);
    } } }
  }));
})();
