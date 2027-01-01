/* The three steps of the welcome: pick a market on the shelves, look at it closely, and take the file to a chart. And the candles and
   the screen on their own. The candles go up and down and end where they began: no chart here says that one wins. */
(function () {
  "use strict";
  if (!window.m3d || !m3d.edge) return;
  const K = m3d, S = K.estudio, E = K.edge, C = E.C, PI = Math.PI, { ease, hop, fall, pop, settle, unit } = E, ALL = ["sx", "sy", "sz"];
  const show = (a, j, s) => { for (const x of ALL) a(j, x, 1000 * Math.max(s, .001) - 1); }, scene = d => E.model({ kind: "scene", ...d }), UP = C.GREEN, DOWN = C.RED;

  /* ---------- one candle: it forms from its opening price, up if it is green and down if it is red ---------- */
  const one = (id, name, color, up) => ({ id, d: E.model({
    kind: "thing", name, floor: [.6, .5], q: .9,
    build(K) { const r = K.rig(), b = E.on(r.body), w = .3, low = .2, h = .58; b(S.lathe([[0, .0], [.02, 0, .008], [.02, low + .02]], { seg: 16, n: 2 }), C.STEEL, "steel"); const m = r.add("mecha", r.body, [0, low + h - .02, 0]); E.on(m)(S.lathe([[.02, 0], [.02, .24, .01], [0, .24]], { seg: 16, n: 2 }), C.STEEL, "steel"); const c = r.add("cuerpo", r.body, [0, up ? low : low + h, 0]); E.on(c)(S.rbox(w, h, w, .05, 4), color, "lacquer", { p: [0, up ? h / 2 : -h / 2, 0] }); E.on(c)(S.trim(E.box(w + .004, w + .004, .05, 0, 0, 3), [[0, -.007], [.005, 0, .004], [0, .007]], { n: 1 }), C.STEEL, "steel", { p: [0, up ? .07 : -h + .07, 0], r: [PI / 2, 0, 0] }); E.eyes(r, r.body, [0, .6, .16]); return r; },
    moves: { formarse: { dur: 1.4, label: "Se forma", f(a, k) { const u = .06 + .94 * ease(k, .08, .6) + .06 * settle(k, .55, 1, 3); a("cuerpo", "sy", u - 1); a("mecha", "y", -.5 * (1 - ease(k, .3, .75))); a("body", "ry", PI * (1 - ease(k, 0, .8))); } } }
  }) });
  K.define("vela-verde", one("vela-verde", "Vela verde", UP, true).d);
  K.define("vela-roja", one("vela-roja", "Vela roja", DOWN, false).d);

  /* The row: seven candles that live, each with its opening where the last one closed. [low of the body, its height, wicks, green] */
  const ROW = [[.3, .24, .1, .12, 1], [.36, .18, .12, .08, 0], [.36, .34, .1, .1, 1], [.46, .24, .14, .08, 0], [.3, .16, .07, .14, 0], [.3, .3, .12, .1, 1], [.4, .2, .09, .1, 0]];
  const row = (r, step, w, y = 0, base = 0) => ROW.forEach(([at, h, up, low, green], i) => { const j = r.add("vela" + i, r.body, [(i - 3) * step, y + base, 0]); E.candle(j, green ? UP : DOWN, { w, h, up, low, p: [0, at - low, 0] }); E.on(j)(S.lathe([[.0065, -base - .01], [.0065, at - low + .01]], { seg: 9 }), C.STONE, "steel", { shade: false }); });
  const MID = ROW.map(([at, h]) => at + h / 2);
  K.define("velas-fila", scene({
    name: "Velas en fila", floor: [1.9, .9], q: .6,
    build(K) { const r = K.rig(); E.tray(E.on(r.body), 1.7, .44, .1); row(r, .225, .15, .1, -.06); return r; },
    moves: { aparecer: { dur: 2, label: "Se van formando", f(a, k) { ROW.forEach((v, i) => { const s = .02 + i * .11, u = pop(k, s, s + .24); a("vela" + i, "sy", Math.max(.001, u) - 1); a("vela" + i, "sx", -.4 * (1 - ease(k, s, s + .1))); a("vela" + i, "sz", -.4 * (1 - ease(k, s, s + .1))); }); } } }
  }));

  /* ---------- step 2: read the curve. The magnifier goes along the candles, and the one behind it looks bigger ---------- */
  const SPOT = 4;
  K.define("paso-velas", scene({
    name: "Bienvenida 2: mira de cerca", shot: [.2, .13], floor: [2.2, 1.1], q: .66,
    build(K) {
      const r = K.rig(), b = E.on(r.body); E.tray(b, 1.96, .56, .1); row(r, .25, .165, .1); const z = -.14, pts = MID.map((y, i) => [(i - 3) * .25, .1 + y * .7 + .2, z]); pts.unshift([-.9, .56, z]); pts.push([.9, .58, z]); b(S.tube(pts, .016, { n: 54, m: 9 }), C.BLUE, "lacquer"); for (const d of [-1, 1]) { const p = pts.map(([x, y], i) => [x, y + d * (.24 + .05 * Math.sin(i * 1.1)), z - .02]); b(S.tube(p, .0085, { n: 44, m: 7 }), 0x8fb4ff, "satin"); b(S.lathe([[.014, 0], [.014, 1]], { seg: 10 }), C.STEEL, "steel", { p: [d * .9, .1, z - .01], s: [1, d > 0 ? .78 : .7, 1] }); }
      const l = r.add("lupa", r.body, [(SPOT - 3) * .25, .1 + MID[SPOT], .34]); E.magnifier(l, .25, { turn: -PI / 3.4 }); return r;
    },
    moves: { mirar: { dur: 2.8, label: "La lupa recorre las velas", f(a, k) {
      const at = k < .62 ? 6.6 * ease(k, .04, .62) - .3 : 6.3 + (SPOT - 6.3) * ease(k, .64, .94), i = Math.max(0, Math.min(6, at)), n = Math.min(5, Math.floor(i)), y = MID[n] + (MID[n + 1] - MID[n]) * (i - n); a("lupa", "x", (at - SPOT) * .25); a("lupa", "y", y - MID[SPOT] + .5 * (1 - ease(k, 0, .1))); a("lupa", "z", .2 * (1 - ease(k, 0, .1))); a("lupa", "rz", .12 * Math.sin(k * 9) * (1 - ease(k, .7, 1)));
      ROW.forEach((_, q) => { const near = Math.max(0, 1 - Math.abs(at - q) / .95), g = .3 * near * near * (3 - 2 * near) * ease(k, .04, .12) * (1 - ease(k, .96, 1)); a("vela" + q, "sx", g); a("vela" + q, "sz", g); a("vela" + q, "sy", g * .8); a("vela" + q, "z", g * .2); });
    } } }
  }));

  /* ---------- step 1: the shelves of the markets. Shares above, crypto below ---------- */
  const SHELF = { stocks: "ACCIONES", crypto: "CRIPTO" }, PICK = 2;
  const shelfPage = [400, 250], shelf = W => E.print("mercados" + JSON.stringify(W), [1600, 1000], shelfPage, P => {
    const dark = ["#0950e3", "#0e7c98", "#16263a", "#4338ca", "#0b6f88", "#0950e3", "#4338ca", "#16263a"];
    for (let i = 0; i < 8; i++) {
      const X = (i % 4) * 75, Y = Math.floor(i / 4) * 100, ink = ["#ffffff", .66, 0, .35]; P.rect([dark[i], .5, 0, .34], X, Y, 75, 100); P.pill(["#ffffff", .58, 0, .45], X + 9, Y + 80, 57, 9, 4.5); P.pill([dark[i], .62, 0, .4], X + 13, Y + 83, 30 - (i % 3) * 5, 3, 1.5);
      if (i < 4) { /* a stock exchange: its roof, its columns and its steps */ P.fill(ink, c => { c.moveTo(X + 14, Y + 35); c.lineTo(X + 37.5, Y + 20); c.lineTo(X + 61, Y + 35); c.closePath(); }); for (let q = 0; q < 4; q++) P.rect(ink, X + 18 + q * 11.4, Y + 39, 5, 20); P.rect(ink, X + 15, Y + 61, 45, 4); P.rect(ink, X + 12, Y + 67, 51, 4); } else /* blocks in a chain */ for (const [x, y] of [[24, 30], [50, 30], [37, 53]]) { P.line(ink, 2.6, c => { const s = 11; c.moveTo(X + x, Y + y - s); c.lineTo(X + x + s * .9, Y + y - s * .5); c.lineTo(X + x + s * .9, Y + y + s * .5); c.lineTo(X + x, Y + y + s); c.lineTo(X + x - s * .9, Y + y + s * .5); c.lineTo(X + x - s * .9, Y + y - s * .5); c.closePath(); c.moveTo(X + x - s * .9, Y + y - s * .5); c.lineTo(X + x, Y + y); c.lineTo(X + x + s * .9, Y + y - s * .5); c.moveTo(X + x, Y + y); c.lineTo(X + x, Y + y + s); }); }
    }
    [W.stocks, W.crypto].forEach((s, i) => { P.rect(["#0f2a5c", .5, 0, .35], 0, 205 + i * 22, 300, 20); P.write(["#ffffff", .64, 0, .35], s, 150, 220 + i * 22, 14.5, { track: .12, most: 260 }); });
  });
  K.define("paso-mercados", scene({
    name: "Bienvenida 1: elige un mercado", floor: [2.2, 1.2], q: .62,
    build(K, o) {
      const r = K.rig(), b = E.on(r.body), W = 1.66, H = 1.42, D = .42, T2 = .05, paper = shelf({ ...SHELF, ...(o.words || {}) }), OAK = 0xd8ab72; for (const d of [-1, 1]) b(S.rbox(T2, H, D, .016, 2), OAK, "wood", { p: [d * (W / 2 - T2 / 2), H / 2 + .05, 0] }); for (const y of [.1, .76, H + .03]) b(S.rbox(W + (y > 1 ? .07 : -.02), T2, D + (y > 1 ? .05 : 0), .016, 2), OAK, "wood", { p: [0, y, 0], r: [0, 0, 0] }); b(S.rbox(W - .04, H - .02, .025, .008, 1), 0xd3e0f2, "lamp", { p: [0, H / 2 + .05, -D / 2 + .02], shade: false }); b(S.rbox(W + .1, .07, D + .07, .02, 2), C.NAVY, "lacquer", { p: [0, .035, 0] });
      [.76, .1].forEach((y, i) => { b(S.rbox(1.1, .105, .02, .008, 1), 0x0f2a5c, "lacquer", { p: [0, y - .018 + i * .012, D / 2 + .012 + i * .034] }); b(S.sheet(E.box(1.08, .087, .01, 0, 0, 2), .0235, true, E.cell(shelfPage, 4, 206 + i * 22, 292, 18)), C.PAPER, "shell", { p: [0, y - .018 + i * .012, D / 2 + i * .034], stamp: paper }); });
      for (let i = 0; i < 8; i++) { const x = ((i % 4) - 1.5) * .375, y = i < 4 ? .785 : .125, j = i === PICK ? r.add("elegida", r.body, [x - .02, y + .1, .48]) : r.add("caja" + i, r.body, [x, y, .03]), on = E.on(j), w = .3, h = .42, d = .2, side = [0x0847c9, 0x0b677f, 0x101c2e, 0x372fa8, 0x095a6f, 0x0847c9, 0x372fa8, 0x101c2e][i]; on(S.rbox(w, h, d, .012, 1), side, "card", { p: [0, h / 2, 0] }); on(S.sheet(E.box(w - .008, h - .008, .01, 0, 0, 2), d / 2 + .001, true, E.cell(shelfPage, (i % 4) * 75 + .7, Math.floor(i / 4) * 100 + .7, 73.6, 98.6)), C.PAPER, "satin", { p: [0, h / 2, 0], stamp: paper }); if (i === PICK) { j.rotation.y = .3; j.scale.setScalar(1.16); } }
      const g = r.add("hueco", r.body, [(PICK - 1.5) * .375, .79, .03]); E.on(g)(S.rbox(.3, .008, .22, .003, 1), C.AQUA, "light", { shade: false }); return r;
    },
    moves: { elegir: { dur: 1.9, label: "Eliges una", f(a, k) {
      for (const i of [0, 1, 3, 4, 5, 6, 7]) a("caja" + i, "y", .035 * hop(k, .02 + i * .035, .16 + i * .035)); const u = ease(k, .34, .62), v = ease(k, .5, .86); a("elegida", "z", -.45 * (1 - u)); a("elegida", "x", .02 * (1 - u)); a("elegida", "y", -.1 * (1 - v) + .04 * hop(k, .6, .9)); E.size(a, "elegida", 1 - .138 * (1 - v)); a("elegida", "ry", -.3 * (1 - v) + PI * 2 * ease(k, .48, .92)); E.size(a, "hueco", Math.max(.001, pop(k, .5, .7)));
    } } }
  }));

  /* ---------- step 3: the file goes into a chart. The screen has no brand ---------- */
  const SCR = [1.44, .84], BARS = [[-.1, .1, 1], [-.04, .12, 0], [-.12, .16, 1], [.02, .15, 1], [.05, .1, 0], [-.07, .15, 0], [-.14, .1, 1], [-.05, .14, 1], [.0, .09, 0]], BX = i => -.5 + i * .125;
  const chart = () => E.print("grafico", [1152, 672], SCR.map(v => v * 100), P => {
    P.rect(["#0f1b2e", .5, 0, .2], 0, 0, 144, 84); for (let i = 1; i < 10; i++) P.rect(["#1d2f4c", .5, 0, .25], i * 13, 9, .35, 66); for (let i = 1; i < 6; i++) P.rect(["#1d2f4c", .5, 0, .25], 4, 9 + i * 11, 126, .35); P.rect(["#16263a", .5, 0, .25], 0, 0, 144, 8); for (let i = 0; i < 3; i++) P.pill(["#2c4368", .5, 0, .3], 5 + i * 13, 2.6, 10, 2.8, 1.4); for (let i = 0; i < 5; i++) P.pill(["#3b5480", .5, 0, .3], 133, 18 + i * 11, 7, 2, 1); for (let i = 0; i < 9; i++) P.pill(["#3b5480", .5, 0, .3], 7 + i * 13, 78, 6, 2, 1);
  }, .002);
  /* The screen on its foot: ``y`` is the centre of the glass. */
  const screen = (r, b, y) => { const [w, h] = SCR; b(S.rbox(w + .09, h + .09, .07, .03, 3), 0x1b2a42, "gunmetal", { p: [0, y, -.036] }); b(S.trim(E.box(w + .012, h + .012, .02, 0, 0, 3), [[0, -.004], [0, .008, .003], [.012, .008, .003], [.016, -.002]], { n: 1 }), 0x31456a, "steel", { p: [0, y, 0] }); b(S.sheet(E.box(w, h, .016, 0, 0, 3), .001), C.PAPER, "screen", { p: [0, y, 0], stamp: chart() }); b(S.rbox(.5, .36, .045, .02, 2), 0x24385a, "gunmetal", { p: [0, y - .04, -.085] }); b(S.rbox(.15, y - .1, .05, .02, 2), C.STEEL, "steelbrushed", { p: [0, (y - .1) / 2 + .03, -.1], r: [-.05, 0, 0] }); b(S.lathe([[0, 0], [.33, 0, .012], [.33, .022, .012], [.1, .04, .02], [0, .04]], { seg: 46, n: 2 }), C.STEEL, "steelbrushed", { p: [0, 0, -.08], s: [1, 1, .72] }); b(E.stud(.011, 12), 0x3ee08f, "light", { p: [w / 2 - .04, y - h / 2 - .024, .0] }); };
  const bars = (r, y) => BARS.forEach(([at, h, green], i) => { const j = r.add("barra" + i, r.body, [BX(i), y + at, .004]), on = E.on(j), c = green ? 0x22c27a : 0xea5b4b; on(S.rbox(.062, h, .034, .012, 1), c, "lamp", { p: [0, 0, .012] }); on(new K.T.BoxGeometry(.011, h + .09, .012), c, "lamp", { p: [0, 0, .006] }); });
  const curve = (r, y, o = {}) => E.reveal(r, "linea", r.body, BARS.map(([at], i) => [BX(i), y + at * .75 + .13, .03]), .0095, 0x62b8ff, "light", { n: o.n || 46, m: o.m || 8, shade: false });
  K.define("pantalla", E.model({
    kind: "thing", name: "Pantalla de gráfico, sin marca", floor: [1.2, .7], q: .34,
    build(K) { const r = K.rig(), b = E.on(r.body); screen(r, b, .62); BARS.forEach(([at, h, green], i) => { const c = green ? 0x22c27a : 0xea5b4b; b(S.rbox(.062, h, .034, .012, 1), c, "lamp", { p: [BX(i), .62 + at, .016] }); b(new K.T.BoxGeometry(.011, h + .09, .012), c, "lamp", { p: [BX(i), .62 + at, .01] }); }); curve(r, .62, { n: 60, m: 9 }); E.eyes(r, r.body, [0, .7, .05]); return r; },
    idle() {}, moves: { encender: { dur: 1.6, label: "Dibuja su línea", f(a, k) { a("linea_k", "x", ease(k, .05, .9) - 1); a("body", "ry", .12 * Math.sin(k * PI * 2)); } } }
  }));
  const DOCK = [-.57, 1.17, .05, 0, 0, 0, .27], FAR = [-.95, .5, .62, .0, .5, -.16, 1];
  K.define("paso-pantalla", scene({
    name: "Bienvenida 3: cárgala en un gráfico", shot: [.3, .12], floor: [2.1, 1.2], q: .6,
    build(K) {
      const r = K.rig(), b = E.on(r.body), y = .84; screen(r, b, y); bars(r, y); curve(r, y); const f = r.add("archivo", r.body, DOCK.slice(0, 3)); f.scale.setScalar(DOCK[6]); E.file(f, "pine", { h: .74, t: .05 });
      const g = r.add("marco", r.body, [0, y, .006]); g.scale.setScalar(.001); E.on(g)(S.trim(E.box(SCR[0] - .01, SCR[1] - .01, .016, 0, 0, 3), [[0, 0], [0, .012, .004], [-.02, .012, .004], [-.02, 0]], { n: 1 }), C.AQUA, "light", { shade: false });
      /* the two marks that the script puts on the chart */
      for (const [n, i, s, c] of [["entra", 2, "up", 0x22c27a], ["sale", 5, "down", 0xea5b4b]]) { const [at, h] = BARS[i], j = r.add(n, r.body, [BX(i), y + at + (s === "up" ? -h / 2 - .115 : h / 2 + .115), .02]); E.on(j)(S.plate(E.move(E.signs[s], .1), 0, .03, { bevel: .006, n: 1 }), c, "lamp"); } return r;
    },
    moves: { cargar: { dur: 2.8, label: "El archivo entra", f(a, k) {
      const u = ease(k, .06, .34), v = ease(k, .3, .46), mid = [0, .84, .5, 0, 0, 0, .8], at = FAR.map((q, i) => { const m = q + (mid[i] - q) * u; return m + (DOCK[i] - m) * v; }); E.go(a, "archivo", DOCK, at); E.size(a, "archivo", at[6] / DOCK[6]); a("archivo", "y", .16 * hop(k, .04, .34)); show(a, "marco", k > .4 && k < .74 ? 1 : 0); E.size(a, "marco", 1 + .0);
      BARS.forEach((_, i) => { const s = .42 + i * .032, q = pop(k, s, s + .14); a("barra" + i, "sy", Math.max(.001, q) - 1); a("barra" + i, "sx", Math.max(.001, ease(k, s, s + .06)) - 1); }); a("linea_k", "x", ease(k, .62, .86) - 1); E.size(a, "entra", Math.max(.001, pop(k, .78, .9))); E.size(a, "sale", Math.max(.001, pop(k, .84, .96)));
    } } }
  }));

  /* ---------- a file of each format, on its own ---------- */
  K.define("archivo", E.model({
    kind: "thing", name: "Un archivo por formato", stages: ["pine", "md", "py", "js", "mq5", "cs"], floor: [.8, .4], q: .9,
    build(K, o) { const r = K.rig(), j = r.add("hoja", r.body, [0, .52, 0]); E.file(j, E.KINDS[o.stage] ? o.stage : "pine", { h: 1, t: .05 }); E.eyes(r, j, [0, .1, .04]); return r; },
    moves: { entregar: { dur: 1.2, label: "Te lo da", f(a, k) { a("hoja", "z", .3 * hop(k, .05, .95)); a("hoja", "rx", -.3 * hop(k, .1, .9)); a("hoja", "y", .1 * hop(k, .05, .95)); a("hoja", "sx", .08 * hop(k, .2, .8)); a("hoja", "sy", .08 * hop(k, .2, .8)); } } }
  }));
})();
