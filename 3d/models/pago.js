/* What happens around a purchase: the pack that opens, the payment that is being confirmed, the calm wait, the free strategy on its
   way to the mail box, the pack of five and the favourites. Nothing celebrates money: what moves is what one has got, the files. */
(function () {
  "use strict";
  if (!window.m3d || !m3d.edge) return;
  const K = m3d, S = K.estudio, E = K.edge, C = E.C, PI = Math.PI, { ease, hop, fall, pop, settle, unit } = E, ALL = ["sx", "sy", "sz"];
  const show = (a, j, s) => { for (const x of ALL) a(j, x, 1000 * Math.max(s, .001) - 1); }, scene = d => E.model({ kind: "scene", ...d });

  /* ---------- the pack: what one has bought comes out of its box ---------- */
  const FAN = ["pine", "md", "py", "js"].map((kind, i) => { const q = i - 1.5, t = -q * .3; return { kind, rest: [Math.sin(-t) * .78, .24 + Math.cos(t) * .78 + (i % 2) * .015, .15 - i * .085, 0, 0, t], in: [0, .36, .15 - i * .085, 0, 0, 0] }; });
  const strip = (a, k) => { const u = ease(k, .12, .3); show(a, "cinta", k < .3 ? 1 - ease(k, .22, .3) : 0); a("cinta", "y", .42 * u); a("cinta", "rx", -1.3 * u); a("cinta", "rz", .5 * u); };
  K.define("pack", scene({
    name: "Pago hecho: se abre el pack", floor: [1.9, 1.3], q: .7,
    build(K) {
      const r = K.rig(); E.pack(r, "caja", r.body, [0, 0, 0]); for (const [n, v] of [["F", 3.06], ["B", 2.35], ["L", 2.2], ["R", 2.2]]) r["caja" + n].rotation.x = v;
      FAN.forEach((f, i) => { const j = r.add("hoja" + i, r.body, f.rest.slice(0, 3)); j.rotation.z = f.rest[5]; E.file(j, f.kind, { h: .74 }); });
      const t = r.add("cinta", r.body, [0, .69, 0]); t.scale.setScalar(.001); const on = E.on(t); on(S.rbox(.98, .007, .13, .003, 1), C.AQUA, "satin"); for (const d of [-1, 1]) on(S.rbox(.007, .16, .13, .003, 1), C.AQUA, "satin", { p: [d * .487, -.078, 0] });
      const v = r.add("visto", r.body, [.45, .4, .36]); E.badge(v, "check", .15, C.GREEN); return r;
    },
    moves: {
      abrir: { dur: 2.8, label: "Se abre", f(a, k, t) {
        a("body", "rz", .022 * Math.sin(t * 38) * hop(k, .01, .13)); a("body", "sy", -.05 * hop(k, .13, .24) + .04 * hop(k, .24, .36)); strip(a, k); const open = ease(k, .2, .38) + .07 * settle(k, .36, .6, 3); E.flaps(a, "caja", open - 1, ease(k, .25, .43) + .07 * settle(k, .41, .64, 3) - 1);
        FAN.forEach((f, i) => { const s = .34 + i * .055, up = ease(k, s, s + .22), wide = ease(k, .62, .82) + .08 * settle(k, .8, 1, 2), at = f.in.map((v, n) => n === 1 ? v + (f.rest[1] + .1 * (1 - wide) - v) * up + .05 * hop(k, s + .12, s + .3) : v + (f.rest[n] - v) * wide); E.go(a, "hoja" + i, f.rest, at); a("hoja" + i, "ry", .5 * hop(k, s, .74) * (i % 2 ? 1 : -1)); });
        E.size(a, "visto", Math.max(.001, pop(k, .8, .96))); a("visto", "rz", 1.2 * (1 - ease(k, .8, .95)));
      } },
      cerrado: { dur: .5, hold: true, label: "Cerrado", f(a, k) { const u = ease(k, 0, .7); E.flaps(a, "caja", -u); FAN.forEach((f, i) => E.go(a, "hoja" + i, f.rest, f.rest.map((v, n) => v + (f.in[n] - v) * u))); show(a, "cinta", ease(k, .6, .9)); E.size(a, "visto", Math.max(.001, 1 - u)); } },
      hojear: { dur: 1.8, label: "Enseña los archivos", f(a, k) { FAN.forEach((_, i) => { const u = hop(k, i * .15, i * .15 + .45); a("hoja" + i, "y", .13 * u); a("hoja" + i, "z", .05 * u); a("hoja" + i, "sx", .05 * u); a("hoja" + i, "sy", .05 * u); }); } }
    }
  }));

  /* ---------- confirming the payment: the receipt goes into its envelope, and it is sealed ---------- */
  const PAPERIN = .015, PAPERUP = .62, HALF = .36;
  const ringOn = (r, y, R) => { const j = r.add("giro", r.body, [0, y, 0]), on = E.on(j); for (let i = 0; i < 9; i++) { const t = -i * .2, s = .026 * (1 - i * .085); on(S.ball(s, s * .62, s, 12), i < 3 ? C.AQUA : i < 6 ? 0x2fa8ee : C.BLUE, "light", { p: [Math.sin(t) * R, 0, Math.cos(t) * R], shade: false }); } };
  const plinth = (b, R, h) => { b(S.lathe([[0, 0], [R, 0, .02], [R, h * .8, .02], [R * .94, h, .015], [R * .9, h, .006], [R * .88, h - .014, .004], [R * .76, h - .014, .004], [R * .74, h, .006], [0, h]], { seg: 64, n: 2 }), C.NAVY, "lacquer"); b(S.ring(R + .002, .008, { n: 64, m: 8 }), C.STEEL, "steel", { p: [0, h * .36, 0], r: [PI / 2, 0, 0] }); };
  K.define("confirmando", scene({
    name: "Confirmando tu pago", floor: [1.7, 1.5], q: .72,
    build(K) {
      const r = K.rig(), b = E.on(r.body); plinth(b, .62, .11); ringOn(r, .115, .508); const s = E.envelope(r, "sobre", r.body, [0, .64, 0], 1, .64);
      const p = r.add("recibo", s, [0, HALF, 0]), on = E.on(p), paper = E.print("recibo", [512, 512], [100, 72], P => { P.rect(["#ffffff", .5, 0, .8], 0, 0, 100, 72); P.pill(["#0950e3", .6, 0, .4], 8, 8, 34, 7, 3.5); for (let i = 0; i < 4; i++) { P.pill(["#c3cedb", .55, 0, .6], 8, 24 + i * 9, 44 - (i % 3) * 7, 4, 2); P.pill(["#8d9cae", .55, 0, .6], 76 - (i % 2) * 4, 24 + i * 9, 16 + (i % 2) * 4, 4, 2); } P.line(["#8d9cae", .55, 0, .6], .8, c => { c.moveTo(8, 60); c.lineTo(92, 60); }); }); on(E.plate(E.box(.84, .56, .02, 0, 0, 3), -.006, .006, .003, { back: true }), C.PAPER, "card"); on(S.sheet(E.box(.82, .54, .015, 0, 0, 2), .0075), C.PAPER, "card", { stamp: paper });
      const w = r.add("lacre", s, [0, -.015, .056]); w.scale.setScalar(.001); E.wax(w, E.signs.check, .125, 0x1745b8); const v = r.add("visto", s, [.44, .26, .07]); v.scale.setScalar(.001); E.badge(v, "check", .13, C.GREEN); s.rotation.x = -.08; return r;
    },
    /* at rest it breathes; the wait itself is the movement ``espera``, that repeats without a jump */
    idle(a, t) { a("sobre", "y", .012 * Math.sin(t * 2)); }, tick(r, t) { E.tick(r); r.giro.rotation.y = t * PI * 2 / 3.6; },
    moves: {
      espera: { dur: 3.6, loop: true, label: "Esperando", f(a, k) {
        /* while it shows its back the seal goes, and the flap opens little by little: it shows over the top */
        const drop = ease(k, .02, .2), shut = ease(k, .2, .36) - ease(k, .782, .9), rise = ease(k, .88, 1); a("recibo", "y", PAPERUP + (PAPERIN - PAPERUP) * (drop - rise) - HALF); E.shut(a, "sobre", shut); show(a, "lacre", pop(k, .38, .48) - ease(k, .765, .79)); a("sobre", "y", -.03 * hop(k, .38, .46) + .05 * hop(k, .66, .98)); a("sobre", "ry", PI * 2 * ease(k, .64, .97));
      } },
      confirmado: { dur: 1.8, hold: true, label: "Confirmado", f(a, k) { a("recibo", "y", (PAPERIN - HALF) * ease(k, .04, .3)); E.shut(a, "sobre", ease(k, .28, .52)); show(a, "lacre", pop(k, .54, .7)); a("lacre", "z", .3 * (1 - ease(k, .5, .62))); a("sobre", "y", -.04 * hop(k, .58, .72)); show(a, "visto", pop(k, .76, .96)); } }
    }
  }));

  /* ---------- the pending payment: a calm hourglass ---------- */
  const NECK = .5, CONE = .335;
  K.define("reloj", scene({
    name: "Pago pendiente: reloj de arena", floor: [1.1, 1], q: .8,
    build(K) {
      const r = K.rig(), j = r.add("vaso", r.body, [0, NECK, 0]), on = E.on(j), SAND = 0xe9c48a; for (const d of [-1, 1]) { const at = { r: d > 0 ? [PI, 0, 0] : [0, 0, 0], p: [0, d * NECK, 0] }; on(S.lathe([[0, 0], [.35, 0, .02], [.36, .03, .015], [.335, .055, .015], [.3, .062, .01], [.285, .085, .012], [0, .085]], { seg: 52, n: 3 }), C.NAVY, "lacquer", at); on(S.ring(.349, .0075, { n: 52, m: 8 }), C.BRASS, "gold", { p: [0, d * (NECK - .042), 0], r: [PI / 2, 0, 0] }); }
      for (let i = 0; i < 3; i++) { const t = i * PI * 2 / 3 + PI, x = Math.sin(t) * .295, z = Math.cos(t) * .295; on(S.lathe([[.018, -.43], [.03, -.405, .01], [.016, -.37, .01], [.0135, -.1, .02], [.022, 0, .02], [.0135, .1, .02], [.016, .37, .01], [.03, .405, .01], [.018, .43]], { seg: 16, n: 2 }), C.BRASS, "gold", { p: [x, 0, z] }); }
      const half = [[.022, 0], [.026, .03], [.07, .085], [.19, .2], [.235, .29], [.225, .37], [.19, .415]]; on(S.lathe([...half.slice(1).map(([x, y]) => [x, -y, .03]).reverse(), [.022, 0, .01], ...half.slice(1).map(([x, y]) => [x, y, .03])], { seg: 48, n: 3 }), 0xe4f1ff, "glassy", { stamp: E.lens(.2), shade: false });
      const cone = S.lathe([[0, 0], [.02, .02], [.17, .175, .03], [.205, .245, .02], [.19, .25, .01], [.06, .235], [0, .225]], { seg: 36, n: 2 }), up = r.add("arriba", j, [0, .018, 0]); E.on(up)(cone.clone(), SAND, "sand"); const other = r.add("otra", j, [0, -.018, 0]); other.scale.setScalar(.001); E.on(other)(cone, SAND, "sand", { r: [PI, 0, 0] }); const low = r.add("abajo", j, [0, -NECK + .086, 0]); E.on(low)(S.lathe([[0, 0], [.205, 0, .01], [.21, .05, .04], [.1, .15, .06], [0, .205]], { seg: 36, n: 3 }), SAND, "sand");
      const f = r.add("hilo", j, [0, .02, 0]); E.on(f)(S.lathe([[0, -.43], [.0085, -.43], [.0065, -.1], [.008, 0], [0, 0]], { seg: 10, raw: true }), SAND, "sand", { shade: false }); return r;
    },
    idle() {},
    moves: { esperar: { dur: 5, loop: true, label: "La arena cae", f(a, k) {
      /* the sand that has fallen slides to the neck while the glass turns over: the end is the beginning, upside down */
      const run = unit(k, 0, .8), back = ease(k, .85, .97); E.size(a, "arriba", Math.max(.001, k < .8 ? Math.cbrt(1 - run) : 0)); E.size(a, "abajo", Math.max(.001, Math.cbrt(Math.max(.0005, run)) * (1 - back))); show(a, "otra", back); for (const x of ["sx", "sz"]) a("hilo", x, run > 0 && run < 1 ? 0 : -.999); a("vaso", "rz", PI * ease(k, .81, .98)); a("vaso", "y", .16 * hop(k, .81, .98));
    } } }
  }));

  /* ---------- «Arma tu pack»: five places that fill up, and a clear lid ---------- */
  const TILES = ["rsi", "macd", "bands", "candles", "wave"], PITCH = .33, SLOT = i => (i - 2) * PITCH, UPY = .365;
  const tiles = () => E.print("tiles", [1280, 448], [500, 175], P => TILES.forEach((n, i) => { const X = i * 100, dark = ["#0950e3", "#0e7c98", "#16263a", "#4338ca", "#0b6f88"][i], ink = [dark, .64, 0, .35]; P.rect(["#ffffff", .5, 0, .4], X, 0, 100, 175); P.rect([dark, .56, 0, .32], X, 0, 100, 34); P.pill(["#ffffff", .62, 0, .35], X + 10, 13, 56 - (i % 3) * 8, 9, 4.5); P.pill([["#e9f0fd", "#e3f4f8", "#eef2f7"][i % 3], .46, 0, .5], X + 10, 44, 80, 78, 12); if (n === "wave") P.line(ink, 7, c => { c.moveTo(X + 20, 94); for (let q = 1; q <= 24; q++) c.lineTo(X + 20 + q * 2.5, 83 + 13 * Math.cos(q * .62)); }); else E.draw[n](P, ink, X + 50, 83, 60, n === "candles" ? ["#8d9cae", .6, 0, .35] : ink); P.pill(ink, X + 10, 133, 56, 9, 4.5); P.pill(["#c3cedb", .55, 0, .6], X + 10, 151, 38, 8, 4); }));
  /* Strategy ``i`` falls into its place between ``s`` and ``e``, and its lamp lights up. ``r.n``: how many are in at rest. */
  const OPEN = -1.95, drop = (a, r, i, k, s, e) => { const m = s + (e - s) * .55, set = i < r.n ? (j, v) => E.size(a, j, Math.max(.001, v)) : (j, v) => show(a, j, v); set("ficha" + i, pop(k, s, s + (e - s) * .3)); a("ficha" + i, "y", .62 * (1 - fall(k, s, m)) + .05 * hop(k, m, e)); a("ficha" + i, "rz", (i % 2 ? .35 : -.35) * (1 - fall(k, s, m))); set("luz" + i, pop(k, m, e)); };
  K.define("armar", scene({
    name: "Arma tu pack: cinco huecos", stages: ["completo", "0", "1", "2", "3", "4"], floor: [2.3, 1.2], q: .68,
    build(K, o) {
      const r = K.rig(), b = E.on(r.body), W = PITCH * 5 + .13, D = .5, H = .38, n = r.n = /^[0-4]$/.test(o.stage) ? +o.stage : 5; b(S.rbox(W, .05, D, .02, 2), C.BLUE, "lacquer", { p: [0, .025, 0] }); for (const d of [-1, 1]) { b(S.rbox(W, d > 0 ? H * .72 : H + .12, .035, .014, 2), C.BLUE, "lacquer", { p: [0, d > 0 ? H * .36 : (H + .12) / 2, d * (D / 2 - .0175)] }); b(S.rbox(.04, H + .12, D, .016, 2), C.BLUE, "lacquer", { p: [d * (W / 2 - .02), (H + .12) / 2, 0] }); } for (let i = 0; i < 4; i++) b(S.rbox(.016, H * .8, D - .05, .006, 1), 0x0a47c8, "satin", { p: [SLOT(i) + PITCH / 2, H * .42, 0] }); b(S.sheet(E.box(W - .06, D - .06, .01, 0, 0, 1), 0), 0x08337f, "velvet", { p: [0, .052, 0], r: [-PI / 2, 0, 0] });
      b(S.rbox(W + .006, .014, .04, .005, 1), C.STEEL, "steel", { p: [0, H * .72, D / 2 - .0175] });
      for (let i = 0; i < 5; i++) { b(S.at(S.lathe([[.04, 0], [.04, .01, .004], [.03, .012, .003], [.028, .004], [0, .004]], { seg: 24, n: 2 }), E.upright), C.STEEL, "steel", { p: [SLOT(i), H * .36, D / 2 - .001] }); const l = r.add("luz" + i, r.body, [SLOT(i), H * .36, D / 2 + .004]); E.on(l)(S.ball(.027, .027, .012, 16), 0x3ee08f, "light", { shade: false }); if (i >= n) l.scale.setScalar(.001); const q = r.add("ficha" + i, r.body, [SLOT(i), UPY, 0]), on = E.on(q), w = .28, h = .58; if (i >= n) q.scale.setScalar(.001); on(S.rbox(w, h, .085, .024, 2), C.PAPER, "shell"); on(S.sheet(E.box(w - .03, h - .07, .016, 0, 0, 2), .0435, true, E.cell([500, 175], i * 100 + 1, 1, 98, 173)), C.PAPER, "shell", { p: [0, .012, 0], stamp: tiles() }); }
      /* the lid: clear, with its steel frame; its hinge is behind */
      const t = r.add("tapa", r.body, [0, H + .12, -D / 2 + .01]), on = E.on(t); if (n < 5) t.rotation.x = OPEN; for (const d of [-1, 1]) on(S.rbox(.022, .022, D, .008, 1), C.STEEL, "steel", { p: [d * (W / 2 - .011), .27, D / 2 - .01] }); on(S.rbox(W, .28, .014, .005, 1), 0xe4f1ff, "glassy", { p: [0, .14, D - .02], stamp: E.lens(.14), shade: false }); on(S.rbox(W, .012, D, .005, 1), 0xe4f1ff, "glassy", { p: [0, .272, D / 2 - .01], stamp: E.lens(.14), shade: false }); for (const d of [0, 1]) on(S.rbox(W, .022, .022, .008, 1), C.STEEL, "steel", { p: [0, .27, d * (D - .02)] }); for (const d of [-1, 1]) on(S.rbox(.02, .28, .02, .008, 1), C.STEEL, "steel", { p: [d * (W / 2 - .011), .14, D - .02] }); on(S.rbox(.16, .05, .03, .012, 2), C.BRASS, "gold", { p: [0, .01, D - .006] }); for (const d of [-1, 1]) on(S.lathe([[0, -.06], [.016, -.06, .004], [.016, .06, .004], [0, .06]], { seg: 14, n: 1 }), C.STEEL, "steel", { p: [d * .55, 0, -.002], r: [0, 0, PI / 2] }); return r;
    },
    moves: {
      llenar: { dur: 3, hold: true, label: "Se llena y se cierra", f(a, k, t, r) { const from = r.n < 5 ? r.n : 0; for (let i = from; i < 5; i++) drop(a, r, i, k, .04 + (i - from) * .12, .23 + (i - from) * .12); a("tapa", "rx", OPEN * (1 - .16 * (1 - ease(k, 0, .1)) * (r.n < 5 ? 0 : 1)) * (1 - ease(k, .74, .9)) + .1 * hop(k, .9, .98) - (r.n < 5 ? OPEN : 0)); a("body", "sy", -.04 * hop(k, .88, .97)); } },
      poner: { dur: 1.2, hold: true, label: "Entra una más", f(a, k, t, r) { drop(a, r, Math.min(4, r.n), k, 0, .66); if (r.n > 3) a("tapa", "rx", OPEN * (1 - ease(k, .66, .96)) - (r.n < 5 ? OPEN : 0)); } }
    }
  }));

  /* ---------- the free strategy: its envelope flies into the mail box, and the flag goes up ---------- */
  const SENT = [-.5, .86, 0, 0, 0, .06], FROM = [-1.02, .3, .16, 0, .5, .75];
  K.define("gratis", scene({
    name: "Gratis enviada: mira tu correo", floor: [2.1, 1], q: .72,
    build(K) {
      const r = K.rig(), b = E.on(r.body), y = .68, W = .42, L = .78, arch = (w, h) => E.bent([[-w / 2, 0, .02], [w / 2, 0, .02], [w / 2, h, w * .48], [-w / 2, h, w * .48]], 9), turn = { r: [0, -PI / 2, 0] };
      b(S.lathe([[0, 0], [.2, 0, .02], [.2, .035, .015], [.07, .06, .03], [.045, .1]], { seg: 36, n: 2 }), C.NAVY, "lacquer", { p: [.14, 0, 0] }); b(S.lathe([[.04, .05], [.04, y - .02]], { seg: 20 }), C.STEEL, "steelbrushed", { p: [.14, 0, 0] }); b(S.rbox(.3, .035, .3, .012, 2), C.NAVY, "lacquer", { p: [.14, y - .012, 0] });
      const box = E.group(r.body, [.14, y, 0]), on = E.on(box), line = S.along(arch(W, W * 1.12), .03); on(S.trim(line, [[-.018, -L / 2], [0, -L / 2, .006], [0, L / 2, .006], [-.018, L / 2, .004], [-.018, -L / 2]], { n: 2 }), C.BLUE, "lacquer", turn); on(E.plate(arch(W - .01, W * 1.12 - .01), -L / 2 + .002, -L / 2 + .022, .006, { back: true }), C.BLUE, "lacquer", turn); on(S.sheet(S.along(arch(W - .04, W * 1.12 - .04), .05), -L / 2 + .03), 0x062a77, "matt", turn); for (const x of [-.3, .3]) on(S.trim(S.along(arch(W, W * 1.12), .03), [[-.002, -.014], [.007, -.014, .004], [.007, .014, .004], [-.002, .014]], { n: 2 }), C.STEEL, "steel", { p: [x, 0, 0], r: turn.r });
      on(S.sheet(E.box(.3, .2, .03, 0, 0, 3), .001), C.PAPER, "shell", { p: [-.0, .22, W / 2 + .001], stamp: E.print("buzon", [480, 320], [96, 64], P => { P.rect(["#ffffff", .55, 0, .45], 0, 0, 96, 64); E.mark(P, 48, 32, 52); }) });
      const d = r.add("puerta", r.body, [.14 - L / 2, y, 0]); E.on(d)(E.plate(arch(W, W * 1.12), -.012, .012, .006, { back: true }), C.BLUE, "lacquer", { r: [0, -PI / 2, 0], p: [-.012, 0, 0] }); E.on(d)(S.lathe([[0, 0], [.016, 0, .004], [.02, .03, .01], [0, .036]], { seg: 16, n: 2 }), C.STEEL, "steel", { p: [-.022, W * .92, 0], r: [0, 0, PI / 2] }); d.rotation.z = 1.75;
      const f = r.add("bandera", r.body, [.36, y + .2, W / 2 + .02]), q = E.on(f); q(E.stud(.03, 20), C.STEEL, "steel", { p: [0, 0, .006] }); q(S.rbox(.026, .34, .014, .006, 1), C.RED, "lacquer", { p: [0, .16, 0] }); q(E.plate(E.box(.16, .1, .012, .065, .29, 2), -.007, .007, .004, { back: true }), C.RED, "lacquer");
      const e = r.add("sobre", r.body, SENT.slice(0, 3)); e.rotation.set(...SENT.slice(3)); const p = E.on(e), w = .5, h = .32; p(E.plate(E.box(w, h, .02, 0, 0, 3), -.016, .016, .005, { back: true }), C.PAPER, "card"); p(E.plate(E.bent([[-w / 2 + .004, h / 2 - .004, .01], [0, -.03, .04], [w / 2 - .004, h / 2 - .004, .01]], 3), .014, .025, .005), 0xe9f0fd, "card"); p(S.tube([[-w / 2 + .01, -h / 2 + .012, .0165], [-.06, .005, .0165]], .0025, { n: 5, m: 5 }), C.MIST, "card"); p(S.tube([[w / 2 - .01, -h / 2 + .012, .0165], [.06, .005, .0165]], .0025, { n: 5, m: 5 }), C.MIST, "card"); const s = E.group(e, [0, -.0, .022]); E.wax(s, null, .045, 0x1745b8); E.on(s)(S.plate(E.move(E.signs.check, .05), .012, .019, { bevel: .002, n: 1 }), C.PAPER, "shell");
      const t = r.add("estela", r.body, [0, 0, 0]); t.scale.setScalar(.001); const g = E.on(t); for (const [y2, l, z] of [[.1, .24, 0], [0, .34, .02], [-.1, .2, -.02]]) g(S.tube([[-.3, y2, z], [-.3 - l, y2, z]], u => .012 * (1 - .8 * u), { n: 8, m: 7 }), C.AQUA, "light", { shade: false }); return r;
    },
    moves: { volar: { dur: 2.2, label: "Sale volando", f(a, k) {
      const u = ease(k, .08, .58), x = FROM[0] + (SENT[0] - FROM[0]) * u - .28 * hop(k, .08, .5), y = FROM[1] + (SENT[1] - FROM[1]) * ease(k, .05, .46) + .24 * hop(k, .1, .6), at = [x, y, FROM[2] * (1 - u), 0, FROM[4] * (1 - u), FROM[5] * (1 - ease(k, .2, .56)) + SENT[5] * u - .18 * hop(k, .38, .6)]; E.go(a, "sobre", SENT, at); E.size(a, "sobre", Math.max(.001, pop(k, 0, .1))); a("sobre", "y", .025 * settle(k, .58, .8, 4));
      const s = hop(k, .1, .52); show(a, "estela", s > .05 ? s : 0); a("estela", "x", at[0]); a("estela", "y", at[1]); a("estela", "rz", at[5] * .8); a("puerta", "rz", -1.75 * (1 - ease(k, .02, .2)) + .12 * settle(k, .2, .42, 3)); a("body", "rz", -.03 * settle(k, .56, .86, 3)); a("bandera", "rz", -PI / 2 * (1 - pop(k, .68, .9)));
    } } }
  }));

  /* ---------- favourites: a heart that is off, beats when one comes near and stays lit when it is chosen ---------- */
  const HEART = "M50 88C20 66 6 50 6 31C6 16 17 7 29 7C38 7 46 12 50 20C54 12 62 7 71 7C83 7 94 16 94 31C94 50 80 66 50 88Z";
  K.define("favoritas", E.model({
    kind: "thing", name: "Sin favoritas: el corazón", floor: [.9, .6], q: .8,
    build(K) {
      const r = K.rig(), g = r.add("gris", r.body, [0, .1, 0]), h = r.add("rojo", r.body, [0, .5, 0]), cushion = K.puff(HEART, .17, { mid: 50, ground: 88, n: Math.round(84 * S.q), rings: Math.round(9 * S.q), c: [50, 44] }); E.on(g)(cushion, [0xdfe6ee, 0xc3cedb, 0xa9b6c6], "shell"); E.on(h)(cushion.clone(), [0xf2687a, 0xdb2c48, 0xb01636], "lacquer", { p: [0, -.412, 0], s: 1.03 }); h.scale.setScalar(.001); E.eyes(r, r.body, [0, .5, .2]); return r;
    },
    idle(a, t) { a("body", "y", .012 * Math.sin(t * 1.6)); },
    moves: {
      latir: { dur: 1.4, label: "Late", f(a, k) { const b = hop(k, .02, .2) + .7 * hop(k, .24, .42) + .9 * hop(k, .54, .7) + .6 * hop(k, .74, .9); E.size(a, "body", 1 + .1 * b); show(a, "rojo", .62 * (.55 * ease(k, 0, .08) * (1 - ease(k, .88, 1)) + .4 * b)); } },
      encender: { dur: 1, hold: true, label: "La guardas", f(a, k) { show(a, "rojo", pop(k, .08, .5)); E.size(a, "body", 1 - .1 * hop(k, 0, .16) + .16 * hop(k, .16, .5) + .06 * settle(k, .5, 1, 3)); a("body", "ry", PI * 2 * ease(k, .1, .6)); } }
    }
  }));

  /* ---------- an envelope on its own ---------- */
  K.define("sobre", E.model({
    kind: "thing", name: "El sobre", floor: [1.2, .5], q: .6,
    build(K) { const r = K.rig(), s = E.envelope(r, "sobre", r.body, [0, .34, 0], 1, .64); s.rotation.x = -.07; r.sobreSolapa.rotation.x = 0; const w = r.add("lacre", s, [0, -.015, .056]); E.wax(w, E.signs.check, .12, 0x1745b8); E.eyes(r, s, [0, .2, .06]); return r; },
    moves: { sellar: { dur: 1.5, label: "Se sella", f(a, k) { E.shut(a, "sobre", ease(k, .05, .42) - 1); E.size(a, "lacre", Math.max(.001, pop(k, .5, .7))); a("lacre", "z", .3 * (1 - ease(k, .46, .6))); a("sobre", "y", -.03 * hop(k, .58, .74)); } } }
  }));
})();
