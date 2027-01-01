/* The tree that decides: boxes that ask, wires of yes and no, and a bead that goes down to Buy, Sell or Wait. It is a bead maze:
   the bead is threaded on the wire, the wire lights up behind it (the «current path» of the shop) and the needle of each box
   points at the answer. Also: the small one, the one whose grey branches take colour when it is bought, and its seed. */
(function () {
  "use strict";
  if (!window.m3d || !m3d.edge) return;
  const K = m3d, S = K.estudio, E = K.edge, C = E.C, PI = Math.PI, { ease, hop, fall, pop, settle, unit } = E;
  /* What is written on it, for any language: ``m3d.make("arbol", {words: {...}})``. */
  const WORDS = { yes: "SÍ", no: "NO", buy: "COMPRAR", wait: "ESPERAR", sell: "VENDER", asks: [["RSI", "¿Está bajo?", "rsi"], ["MACD", "¿Sube?", "macd"], ["BANDAS", "¿Dentro?", "bands"]] };
  const BIG = {
    cards: [[0, 1.9, .78, .36], [-.57, 1.2, .74, .36], [.57, 1.2, .74, .36]], cups: [[-.86, "up", C.GREEN], [-.29, "wait", C.TEAL], [.29, "wait", C.TEAL], [.86, "down", C.RED]], R: .215,
    /* from which box, to which side, and where it ends: a box (b) or a cup (c) */
    legs: [[0, -1, "b", 1], [0, 1, "b", 2], [1, -1, "c", 0], [1, 1, "c", 1], [2, -1, "c", 2], [2, 1, "c", 3]], routes: { comprar: [0, 2], esperar: [1, 4], vender: [1, 5] }, tray: [2.3, .66, .2], top: [0, 2.24]
  };
  const SMALL = { cards: [[.04, 1.42, .52, .36], [-.42, .9, .46, .34]], cups: [[-.72, "up", C.GREEN], [-.12, "wait", C.TEAL], [.52, "down", C.RED]], R: .24, legs: [[0, -1, "b", 1], [0, 1, "c", 2], [1, -1, "c", 0], [1, 1, "c", 1]], routes: { comprar: [0, 2], esperar: [0, 3], vender: [1] }, tray: [1.86, .62, .14], top: [.04, 1.76], plain: true };
  const CUP = .34, BEAD = .074;

  /* The way of a leg: out of the box by its side, down, and into the next one by the top. */
  function way(q, [b, d, kind, i]) {
    const [x, y, w, h] = q.cards[b], [x1, y1] = kind === "b" ? [q.cards[i][0], q.cards[i][1] + q.cards[i][3] / 2 + .03] : [q.cups[i][0], q.tray[2] + CUP - .05], x0 = x + d * w * .25, y0 = y - h / 2 + .02, m = (y0 - y1) * .55;
    return t => { const u = 1 - t, f = (p, a, c, e) => u * u * u * p + 3 * u * u * t * a + 3 * u * t * t * c + t * t * t * e; return [f(x0, x0, x1, x1), f(y0, y0 - m, y1 + m, y1), 0]; };
  }
  const points = (f, n = 9) => Array.from({ length: n + 1 }, (_, i) => f(i / n));

  /* The printed faces: three boxes, the tags and the words of the tray. */
  const PAGE = [400, 300];
  const face = W => E.print("arbol" + JSON.stringify(W), [1600, 1200], PAGE, P => {
    W.asks.forEach(([name, ask, sign], i) => { const X = (i % 2) * 200, Y = Math.floor(i / 2) * 97.3; P.rect(["#ffffff", .5, 0, .4], X, Y, 200, 97.3); P.frame(["#0950e3", .62, 0, .35], 3.4, X + 5, Y + 5, 190, 87.3, 15); P.pill(["#e9f0fd", .46, 0, .5], X + 13, Y + 15, 52, 52, 12); E.draw[sign](P, ["#0950e3", .62, 0, .35], X + 39, Y + 41, 40); P.write(["#16263a", .62, 0, .35], name, X + 72, Y + 41, 31, { align: 0, most: 72 }); P.write(["#4b5c72", .58, 0, .4], ask, X + 72, Y + 65, 19, { align: 0, most: 82 }); });
    /* the dial of each box: a half circle with its two sides, where the needle points */
    W.asks.forEach((_, i) => { const X = (i % 2) * 200 + 169, Y = Math.floor(i / 2) * 97.3 + 46; P.line(["#15803d", .58, 0, .35], 5, c => c.arc(X, Y, 15, PI * 1.02, PI * 1.45)); P.line(["#c0392b", .58, 0, .35], 5, c => c.arc(X, Y, 15, PI * 1.55, PI * 1.98)); });
    [[W.yes, "#e8f7ef", "#15803d"], [W.no, "#fdecea", "#c0392b"]].forEach(([s, soft, dark], i) => { const X = 200 + i * 60, Y = 100; P.rect([soft, .5, 0, .4], X, Y, 60, 34); P.write([dark, .64, 0, .35], s, X + 30, Y + 26, 26, { most: 48 }); });
    /* the tray: as wide as 2.2 units */
    P.rect(["#13233d", .5, 0, .28], 0, 200, 400, 30); [[W.buy, "#8fe3b4"], [W.wait, "#a9e3f1"], [W.wait, "#a9e3f1"], [W.sell, "#ffb3a8"]].forEach(([s, c], i) => P.write([c, .66, 0, .35], s, 200 + BIG.cups[i][0] * 181.8, 221, 16.5, { most: 82 }));
  }, .005);
  const on = (r, j) => E.on(j);

  /* A box that asks: its funnel above, its two ways out below and the needle (``aguja<i>``). */
  function card(r, q, i, paper, lock) {
    const [x, y, w, h] = q.cards[i], j = r.add("caja" + i, r.body, [x, y, 0]), p = E.on(j), d = .24, mouth = S.lathe([[.085, .002], [.118, .05, .006], [.105, .05, .012], [.07, .012], [.07, 0]], { seg: 26, n: 2 });
    p(S.rbox(w, h, d, .045, 3), C.PAPER, "shell"); p(mouth, C.STEEL, "steel", { p: [0, h / 2 - .005, 0] }); for (const s of [-1, 1]) p(mouth, C.STEEL, "steel", { p: [s * w * .25, -h / 2 + .006, 0], r: [PI, 0, 0], s: [.62, .7, .62] });
    for (const s of [-1, 1]) for (const t of [-1, 1]) p(E.stud(.0105, 10), C.STEEL, "steel", { p: [s * (w / 2 - .034), t * (h / 2 - .034), d / 2 - .001] });
    if (q.plain) { p(S.plate(E.move(E.word("?", .34, { most: 34 }), 1, -w * .17, -.118), d / 2 - .002, d / 2 + .026, { bevel: .006, n: 1 }), C.BLUE, "lacquer"); for (const [s, c] of [[1, C.GREEN], [-1, C.RED]]) p(S.tube([.16, .4, .7, .95, 1.2, 1.42].map(a => [w * .2 + s * -Math.sin(1.5 - a) * .085, -.04 + Math.cos(1.5 - a) * .085, d / 2]), .014, { n: 10, m: 6 }), c, "lacquer"); } else p(S.sheet(E.box(w - .05, h - .045, .03, 0, 0, 3), d / 2 + .0015, true, E.cell(PAGE, (i % 2) * 200 + 3, Math.floor(i / 2) * 97.3 + 3, 194, 91.3)), C.PAPER, "shell", { stamp: paper });
    const n = r.add("aguja" + i, j, q.plain ? [w * .2, -.045, d / 2 + .012] : [w * .352, .012, d / 2 + .012]), a = E.on(n), l = q.plain ? .075 : .058; a(E.plate(E.bent([[-.012, -.012, .004], [.012, -.012, .004], [.0035, l, .002], [-.0035, l, .002]], 1), -.004, .005, .002, { n: 1 }), C.INK, "satin"); a(E.stud(.0165, 12), C.INK, "satin", { p: [0, 0, .003] });
    if (lock) { p(E.plate(E.box(w + .004, h + .004, .045, 0, 0, 3), -.014, .014, .006), C.GREY, "matt", { p: [0, 0, -d / 2 - .012], r: [0, PI, 0] }); const b = E.group(j, [0, 0, -d / 2 - .02], [0, PI, 0]), e = E.on(b); for (const s of [-1, 1]) for (let k = 0; k < 3; k++) e(S.rbox(.12 - k * .025, .02, .012, .005, 1), C.STONE, "matt", { p: [s * .27, .07 - k * .07, .012] }); }
  }
  /* A cup for each ending, with its sign; ``grow``: a little bigger all round, for the grey cover of what is not bought. */
  const bowl = (R, k = 0) => S.lathe([[0, .0], [R * .8 + k, 0, .03], [R + k, .2, .05], [R + k, CUP - .02 + k, .012], [R + .022 + k, CUP - .01 + k, .008], [R + .018 + k, CUP + .012 + k, .01], [R - .03, CUP + .01 + k, .008], [R * .78, .2, .06], [0, .17]], { seg: 40, n: 2 });
  const sign = (kind, s, R, y) => S.wrap(S.tess(S.plate(E.move(E.signs[kind], s, 0, y), -.004, .016, { bevel: .005, n: 1 }), .06), R, .6);

  function tree(r, q, o = {}) {
    const W = { ...WORDS, ...(o.words || {}) }, paper = q.plain ? null : face(W), lock = !!o.lock, b = E.on(r.body), [tw, td, th] = q.tray; E.tray(b, tw, td, th); if (!q.plain) b(S.sheet(E.box(tw - .1, th - .045, .01, 0, 0, 2), td / 2 + .0015, true, E.cell(PAGE, 0, 200, 400, 30)), C.PAPER, "lacquer", { p: [0, th / 2 + .012, 0], stamp: paper });
    /* the trunk, behind, and its arms, that hold the boxes */
    const z = -.24, top = q.cards[0], wood = (pts, f, n) => b(S.tube(pts, f, { n, m: 13, up: [0, 0, 1] }), C.WOOD, "wood"), low = q.cards.slice(1).sort((m, n) => m[0] - n[0]), tx = top[0]; wood([[tx - .03, th - .03, z], [tx + .035, th + .34, z - .02], [tx - .03, th + .8, z - .01], [tx + .01, top[1] - .3, z], [tx, top[1] + .16, z + .06]], t => .092 - .05 * t + .05 * Math.pow(1 - t, 9), 34); b(S.lathe([[0, 0], [.2, 0, .02], [.17, .035, .02], [.1, .06, .03], [0, .06]], { seg: 26, n: 2, mod: (a, x) => x * (1 + .07 * Math.sin(a * 5)) }), 0x6a4a31, "stone", { p: [tx - .03, th, z + .02], s: [1, 1, .7] });
    for (const [x, y] of low) { const s = Math.sign(x - tx) || 1, k = Math.abs(x - tx); wood([[tx, y - .44, z], [tx + s * k * .3, y - .33, z - .02], [tx + s * k * .72, y - .2, z], [x, y - .02, z + .08]], t => .052 - .018 * t, 20); }
    const twigs = []; for (const s of [-1, 1]) { twigs.push([[tx, top[1] + .02, z], [tx + s * .2, top[1] + .2, z - .02], [tx + s * .36, top[1] + .33, z]]); for (const [x, y, w] of low) if (Math.sign(x - tx) === s) twigs.push([[x - s * .04, y - .06, z + .04], [x + s * w * .42, y + .08, z - .02], [x + s * (w / 2 + .1), y + .24, z]]); } if (q.plain) twigs.push([[tx, 1.0, z], [tx + .25, 1.12, z - .02], [tx + .46, 1.3, z]]); for (const p of twigs) b(S.tube(p, t => .026 - .014 * t, { n: 12, m: 8 }), C.WOOD, "wood");
    /* its leaves, from the aqua of below on the left to the blue of above on the right */
    const H = top[1] + .4, tint = (x, y) => S.hex(new K.T.Color(...S.mix(S.rgb(C.AQUA), S.rgb(C.BLUE), S.clamp(.12 + .5 * y / H + .28 * (x + 1) / 2, .2, 1)))), groups = { hojas: r.add("hojas", r.body, [0, 0, 0]) }; if (lock) { groups.verdes = r.add("verdes", r.body, [.9, 1.3, z]); groups.grises = r.add("grises", r.body, [.9, 1.3, z]); groups.grises.scale.setScalar(.001); }
    twigs.forEach((p, i) => { const e = p[2], s = Math.sign(e[0] - p[0][0]) || 1, far = lock && e[0] > .7; [[1, 0, .24], [.97, .95, .2], [.97, -.95, .2], [.6, 1.25, .17], [.62, -1.2, .17], [.3, 1.1, .13]].forEach(([t, turn, l], n) => { if (q.plain && n > 4) return; const u = t * 2, m = Math.min(1, Math.floor(u)), x = p[m][0] + (p[m + 1][0] - p[m][0]) * (u - m), y = p[m][1] + (p[m + 1][1] - p[m][1]) * (u - m), g = E.leaf(l, .62), at = { r: [-.25 + .5 * (n % 2), .35 * (n % 3 - 1), -s * .62 + turn] }; for (const [name, c] of far ? [["verdes", tint(x, y)], ["grises", n % 2 ? 0xc6ced8 : C.GREY]] : [["hojas", tint(x, y)]]) { const o2 = groups[name].position; E.on(groups[name])(g, c, "leafy", { ...at, p: [x - o2.x, y - o2.y, z + .02 * (n - 2) - o2.z] }); } }); });
    /* the wires and, over them, the light that the bead leaves behind */
    const ways = q.legs.map(l => way(q, l)); q.legs.forEach((l, i) => { const p = points(ways[i]), grey = lock && (i === 1 || i > 3); b(S.tube(p, .019, { n: 26, m: 9, caps: false }), lock ? (grey ? C.GREY : C.BLUE) : C.STEEL, lock ? (grey ? "matt" : "lacquer") : "steel"); if (!lock || grey) E.reveal(r, "luz" + i, r.body, p, .0265, C.BLUE, "lamp", { n: 30, m: 9, full: lock ? 1 : 0, caps: false });
      /* its tag, held by a clip */
      const d = l[1], m = ways[i](.5), yes = d < 0, t = r.add("si" + i, r.body, [m[0] + d * .125, m[1] + .1, .03]), on = E.on(t), c = yes ? C.GREEN : C.RED, dull = grey ? "matt" : "lacquer"; on(S.tube([[0, 0, -.01], [-d * .07, -.055, -.02], [-d * .125, -.1, -.03]], .009, { n: 8, m: 6 }), C.STEEL, "steel"); on(E.plate(E.box(.2, .125, .05, 0, 0, 4), -.014, .016, .006, { back: true }), c, "lacquer"); if (q.plain) on(S.plate(yes ? E.move(E.signs.check, .1) : E.move(E.signs.cross, .085), .014, .024, { bevel: .003, n: 1 }), C.PAPER, "shell"); else on(S.sheet(E.box(.178, .103, .04, 0, 0, 4), .0175, true, E.cell(PAGE, 200 + (yes ? 0 : 60), 100, 60, 34)), C.PAPER, "shell", { stamp: paper });
    });
    q.cards.forEach((_, i) => card(r, q, i, paper, lock && i === 2));
    q.cups.forEach(([x, kind, c], i) => { const j = r.add("copa" + i, r.body, [x, th, 0]), p = E.on(j), R = q.R; p(bowl(R), c, "lacquer"); p(S.ring(R + .012, .009, { n: 40, m: 8 }), C.STEEL, "steel", { p: [0, CUP + .004, 0], r: [PI / 2, 0, 0] }); p(sign(kind, q.plain ? .25 : .215, R + .002, .188), C.PAPER, "shell"); const g = r.add("aro" + i, j, [0, CUP + .004, 0]); g.scale.setScalar(.001); E.on(g)(S.ring(R + .014, .02, { n: 40, m: 8 }), kind === "up" ? 0x5be59a : kind === "down" ? 0xff8f80 : 0x6fdcf2, "light", { r: [PI / 2, 0, 0], shade: false });
      if (lock && i > 1) { const k = r.add("gris" + i, r.body, [x, th, 0]); k.scale.setScalar(.001); const e = E.on(k); e(bowl(R, .012), C.GREY, "matt"); e(sign(kind, .215, R + .014, .188), 0xdbe2ea, "matt"); } });
    /* the bead, with the hole for the wire */
    const n = r.add("bola", r.body, [...q.top, 0]), e = E.on(n); e(S.ball(BEAD, BEAD, BEAD, 34), C.LIME, "lacquer"); for (const s of [-1, 1]) e(S.ring(.027, .0085, { n: 18, m: 7 }), C.STEEL, "steel", { p: [0, s * .0685, 0], r: [PI / 2, 0, 0] });
    return r;
  }

  /* One way down. Each box takes a moment to think: its needle swings and points, and the bead comes out on that side. */
  function ride(q, name) {
    const legs = q.routes[name], ways = legs.map(i => way(q, q.legs[i])), end = q.legs[legs[legs.length - 1]][3], n = legs.length, first = .09, think = n > 1 ? .115 : .17, slide = n > 1 ? .2 : .34, rest = q.top, floor = q.tray[2] + .17 + BEAD;
    return (a, k) => {
      const box0 = q.cards[q.legs[legs[0]][0]]; let p = [rest[0], rest[1] + .05 * hop(k, 0, .05) - (rest[1] - box0[1]) * fall(k, .035, first), 0], lean = 0;
      legs.forEach((i, s) => {
        const from = first + s * (think + slide), go = from + think, [b, d, kind, to] = q.legs[i], [x, y, , h] = q.cards[b], f = ways[s], u = unit(k, go, go + slide), t = .25 * u + .75 * u * u, needle = ease(k, from, from + think * .8);
        a("aguja" + b, "rz", -d * .95 * needle + .5 * settle(k, from, go, 4) * (1 - needle)); a("caja" + b, "y", -.018 * hop(k, from - .02, from + .06)); a("caja" + b, "rz", -d * .025 * hop(k, from + .03, go + .05)); a("luz" + i + "_k", "x", t); a("si" + i, "sx", .28 * hop(k, go - .02, go + .12)); a("si" + i, "sy", .28 * hop(k, go - .02, go + .12));
        if (k >= from) { /* in by the top, through the box, out by its side */ const o = f(0), v = ease(unit(k, from, go), .35, 1), g = s ? ways[s - 1](1) : [x, y], w = unit(k, from, from + .036), X = g[0] + (x - g[0]) * w, Y = g[1] + (y - g[1]) * w; p = [X + (o[0] - X) * v, Y + (o[1] - Y) * v, 0]; lean = 0; } if (k >= go) { p = f(t); const e = f(Math.min(1, t + .03)), c = f(Math.max(0, t - .03)); lean = Math.atan2(e[0] - c[0], c[1] - e[1]); }
      });
      const land = first + n * (think + slide), [cx] = q.cups[end], y0 = q.tray[2] + CUP - .05; if (k >= land) { const u = unit(k, land, land + .04); p = [cx, y0 + (floor - y0) * u * u + .1 * hop(k, land + .04, land + .13) + .03 * hop(k, land + .13, land + .18), .0]; lean = 0; }
      a("bola", "x", p[0] - rest[0]); a("bola", "y", p[1] - rest[1]); a("bola", "rz", lean);
      const c = hop(k, land + .03, land + .12); a("copa" + end, "sy", -.1 * c); a("copa" + end, "sx", .05 * c); a("copa" + end, "sz", .05 * c); const g = pop(k, land + .05, land + .16); for (const x of ["sx", "sy", "sz"]) a("aro" + end, x, 999 * g);
    };
  }
  const rides = (q, dur) => ({ comprar: { dur, hold: true, label: "Hasta Comprar", f: ride(q, "comprar") }, vender: { dur, hold: true, label: "Hasta Vender", f: ride(q, "vender") }, esperar: { dur, hold: true, label: "Hasta Esperar", f: ride(q, "esperar") } });
  const shades = [[64, .8], [22, .85]];

  K.define("arbol", E.model({ kind: "scene", name: "El árbol que decide", floor: [2.9, 1.1], shades, q: .58, build(K, o) { return tree(K.rig(), BIG, o); }, moves: rides(BIG, 3.2) }));
  K.define("arbol-mini", E.model({ kind: "scene", name: "El árbol, en pequeño", floor: [2.3, 1], shades, build(K, o) { return tree(K.rig(), SMALL, o); }, moves: rides(SMALL, 2.6) }));

  /* Bought: the padlock opens and falls, and what was grey takes its colour from the first box to the last cup. */
  const SHUT = [.57, 1.16, .34, 0, 0, 0], OPEN = [1.54, .1, .27, -1.5, 0, .35];
  K.define("comprada", E.model({
    kind: "scene", name: "Comprada: el árbol se abre", floor: [2.9, 1.5], shades, q: .5,
    build(K, o) { const r = tree(K.rig(), BIG, { ...o, lock: true }), l = E.padlock(r, "candado", r.body, OPEN.slice(0, 3), 1); l.rotation.set(...OPEN.slice(3)); r.candadoArco.position.y += .1; r.candadoArco.rotation.y = -.75; return r; },
    moves: {
      abrir: { dur: 3, label: "Se abre", f(a, k) {
        const u = ease(k, .24, .46), bolt = pop(k, .07, .2), at = SHUT.map((v, i) => v + (OPEN[i] - v) * (i === 1 ? fall(k, .24, .46) : u)); at[1] += .12 * hop(k, .2, .36) + .05 * hop(k, .46, .54); at[2] += .1 * hop(k, .2, .46); at[5] += .1 * Math.sin(k * 120) * hop(k, 0, .08); E.go(a, "candado", OPEN, at); a("candadoArco", "y", -.1 * (1 - bolt)); a("candadoArco", "ry", .75 * (1 - ease(k, .14, .26)));
        a("luz1_k", "x", ease(k, .34, .52) - 1); a("caja2", "ry", PI * (1 - ease(k, .5, .66))); a("caja2", "z", .14 * hop(k, .5, .66)); for (const i of [4, 5]) a("luz" + i + "_k", "x", ease(k, .64, .82) - 1); [2, 3].forEach((i, n) => { const g = 1 - ease(k, .8 + n * .03, .92 + n * .03); a("gris" + i, "sx", 999 * (g > .01 ? 1 : 0)); a("gris" + i, "sz", 999 * (g > .01 ? 1 : 0)); a("gris" + i, "sy", 1000 * g - 1); a("copa" + i, "sy", .1 * hop(k, .86 + n * .03, .98)); });
        const v = pop(k, .6, .8); E.size(a, "verdes", Math.max(.001, v)); for (const x of ["sx", "sy", "sz"]) a("grises", x, 999 * (1 - ease(k, .56, .68)));
      } },
      cerrada: { dur: .5, hold: true, label: "Sin comprar", f(a, k) { const u = ease(k, 0, .8); E.go(a, "candado", OPEN, SHUT.map((v, i) => OPEN[i] + (v - OPEN[i]) * u)); a("candadoArco", "y", -.1 * u); a("candadoArco", "ry", .75 * u); for (const i of [1, 4, 5]) a("luz" + i + "_k", "x", -u); a("caja2", "ry", PI * u); for (const i of [2, 3]) for (const x of ["sx", "sy", "sz"]) a("gris" + i, x, 999 * u); E.size(a, "verdes", Math.max(.001, 1 - u)); for (const x of ["sx", "sy", "sz"]) a("grises", x, 999 * u); } }
    }
  }));

  /* The seed: what one sees while the tree of a strategy loads. */
  const BUDS = [[0, 1.16, "ask"], [-.36, .84, "up"], [.36, .84, "wait"]];
  K.define("semilla", E.model({
    kind: "scene", name: "Cargando el árbol: la semilla", floor: [1.5, 1], q: .7,
    build(K) {
      const r = K.rig(), b = E.on(r.body), leaf = (x, y, turn, l, c, i) => { const j = r.add("hoja" + i, r.body, [x, y, 0]); E.on(j)(E.leaf(l, .62), c, "leafy", { r: [-.2, 0, turn] }); };
      b(S.lathe([[0, 0], [.3, 0, .03], [.38, .26, .02], [.415, .27, .015], [.415, .33, .015], [.35, .33, .01], [.34, .28]], { seg: 54, n: 3 }), C.NAVY, "lacquer"); b(S.ring(.376, .008, { n: 54, m: 8 }), C.STEEL, "steel", { p: [0, .255, 0], r: [PI / 2, 0, 0] });
      const earth = r.add("tierra", r.body, [0, .28, 0]); E.on(earth)(S.lathe([[.345, 0], [.3, .03, .04], [.12, .07, .05], [0, .075]], { seg: 40, n: 3, mod: (a, x) => x * (1 + .03 * Math.sin(a * 7) + .02 * Math.sin(a * 13)) }), 0x5d4331, "sand");
      E.reveal(r, "tallo", r.body, [[0, .3, 0], [.03, .5, .01], [-.025, .75, 0], [0, 1.08, 0]], t => .036 - .014 * t, 0x19a65c, "leafy", { n: 34, m: 12 }); E.reveal(r, "ramaL", r.body, [[-.005, .6, 0], [-.14, .66, .01], [-.3, .7, 0], [-.36, .8, 0]], t => .021 - .006 * t, 0x19a65c, "leafy", { n: 20, m: 9 }); E.reveal(r, "ramaR", r.body, [[-.01, .68, 0], [.14, .7, .01], [.3, .72, 0], [.36, .8, 0]], t => .021 - .006 * t, 0x19a65c, "leafy", { n: 20, m: 9 });
      [[.02, .46, -1.1, .27, 0x2fd3c4], [.0, .54, 1.15, .22, 0x2bbfd8], [-.02, .86, -.95, .2, 0x1f93df], [-.02, .93, 1.0, .18, 0x1778e2], [-.2, .68, .5, .15, 0x2fd3c4], [.2, .71, -.5, .15, 0x1f93df]].forEach(([x, y, t, l, c], i) => leaf(x, y, t, l, c, i));
      BUDS.forEach(([x, y, kind], i) => { const j = r.add("caja" + i, r.body, [x, y, 0]), p = E.on(j), s = i ? .25 : .3; p(S.rbox(s, s * .86, .17, .04, 3), kind === "up" ? C.GREEN : kind === "wait" ? C.TEAL : C.PAPER, i ? "lacquer" : "shell"); p(S.plate(i ? E.move(E.signs[kind], .15) : E.move(E.word("?", .25, { most: 30 }), 1, 0, -.085), .083, .101, { bevel: .005, n: 1 }), i ? C.PAPER : C.BLUE, i ? "shell" : "lacquer"); });
      const s = r.add("semilla", r.body, [0, .3, 0]); s.scale.setScalar(.001); E.on(s)(S.warp(S.ball(.07, .1, .055, 26), ([x, y, z]) => [x * (1 - .35 * y / .1), y, z * (1 - .35 * y / .1)], .2), 0xa9713d, "wood"); return r;
    },
    moves: { crecer: { dur: 2.4, label: "Crece", f(a, k) {
      const q = unit(k, .02, .2); for (const x of ["sx", "sy", "sz"]) a("semilla", x, 999 * (k < .24 ? Math.min(1, q * 6) : 1 - ease(k, .24, .3))); a("semilla", "y", .62 * (1 - fall(k, .04, .17)) + .07 * hop(k, .17, .23) - .12 * ease(k, .22, .28)); a("semilla", "rz", 2.4 * (1 - q)); a("tierra", "sy", .7 * hop(k, .2, .36));
      a("tallo_k", "x", ease(k, .26, .62) - 1); a("ramaL_k", "x", ease(k, .5, .72) - 1); a("ramaR_k", "x", ease(k, .55, .76) - 1); [.34, .4, .54, .6, .62, .68].forEach((s, i) => { E.size(a, "hoja" + i, Math.max(.001, pop(k, s, s + .2))); a("hoja" + i, "rz", (i % 2 ? .6 : -.6) * (1 - ease(k, s, s + .24))); }); [.62, .7, .76].forEach((s, i) => { E.size(a, "caja" + i, Math.max(.001, pop(k, s, s + .2))); a("caja" + i, "ry", 2.2 * (1 - ease(k, s, s + .22))); }); a("body", "rz", .02 * settle(k, .6, 1, 4));
    } } }
  }));
})();
