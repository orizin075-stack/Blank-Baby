window.show = (vsh, fsh, scene) => {
  const c = document.getElementById('c'), gl = c.getContext('webgl2', { preserveDrawingBuffer: true, premultipliedAlpha: false, alpha: false });
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.log(gl.getShaderInfoLog(o)); return o; };
  const P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, vsh)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, fsh)); ['Position', 'Color', 'UV0', 'UV1', 'UV2'].forEach((n, i) => gl.bindAttribLocation(P, i, n)); gl.linkProgram(P);
  if (!gl.getProgramParameter(P, gl.LINK_STATUS)) console.log(gl.getProgramInfoLog(P));
  const U = n => gl.getUniformLocation(P, n);
  // the meshes, as Strike.java lays them
  const V = (a, b, k = 1) => a.map((x, i) => x + b[i] * k), X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], N = a => { const l = Math.hypot(...a) || 1; return a.map(x => x / l); };
  const strip = (n, f) => { const q = []; for (let i = 0; i < n; i++) { const [a, b] = f(i / n), [d, e] = f((i + 1) / n); q.push([a, [i / n, 0]], [b, [i / n, 1]], [e, [(i + 1) / n, 1]], [a, [i / n, 0]], [e, [(i + 1) / n, 1]], [d, [(i + 1) / n, 0]]); } return q; };
  const eye = [0, 3.1, 8.2], arc = (o, u, v, r, w, a0, a1, lift = .7) => { let n = N(X(u, v)); if (n[0] * (eye[0] - o[0]) + n[1] * (eye[1] - o[1]) + n[2] * (eye[2] - o[2]) < 0) n = n.map(x => -x); return strip(48, t => { const a = a0 + (a1 - a0) * t, d = V(u.map(x => x * Math.cos(a)), v, Math.sin(a)), k = Math.sin(Math.min(1, t * 1.15) * Math.PI) * .5 + .5, W = w * (.35 + .65 * k); return [V(V(o, d, r - W * Math.sqrt(1 - lift * lift)), n, W * lift), V(o, d, r)]; }); };
  const S = [], add = (m, col, age, kind, seed = 3, power = 1) => S.push({ m, col, age, kind, seed, power });
  let W = 4, H = 2, cam = [0, 3.1, 8.2];
  const cell = (i, f) => { const at = S.length; f(); for (let k = at; k < S.length; k++) S[k].cell = i; };
  const cut = (col, age, tilt = 22, r = 3.1, w = 1.9, seed = 3) => { const at = q => { const t = tilt * Math.PI / 180 + q; return [[0, .12, -1], N([Math.cos(t), Math.sin(t), 0])]; }, [u, v] = at(0), [u2, v2] = at(.11), o = [0, 1.5, 1.2]; add(arc(o, u, v, r, w, -1.75, 1.75), col, age, 0, seed); add(arc(o, u2, v2, r * 1.05, w * .4, -1.6, 1.85), col, Math.min(1, age * 1.1), 0, seed + 9, .7); };
  const face = (o, u, v, s) => { const q = (a, b) => [V(V(o, u, (a * 2 - 1) * s), v, (b * 2 - 1) * s), [a, b]]; return [q(0, 0), q(1, 0), q(1, 1), q(0, 0), q(1, 1), q(0, 1)]; };
  const ring = (o, r, w) => strip(72, t => { const a = t * Math.PI * 2, d = [Math.cos(a), 0, Math.sin(a)]; return [V(o, d, Math.max(0, r - w)), V(V(o, d, r), [0, 1, 0], .06)]; });
  const col = { blue: [.35, .65, 1], red: [1, .22, .2], gold: [1, .75, .25], violet: [.7, .35, 1], green: [.35, 1, .55], white: [.9, .95, 1] };
  if (scene === 'cuts') { [.05, .17, .4, .66].forEach((a, i) => { cell(i, () => cut(col.blue, a, 24)); cell(i + 4, () => cut(col.red, a, 128)); }); }
  if (scene === 'dome') {                                                        // the dome as it rises, stands and flies apart; the tree as it grows, stands and falls
    const H = (s, i) => { const v = Math.sin(s * 12.9898 + i * 78.233) * 43758.5453; return v - Math.floor(v); }, beam = (a, b, w, c0, age, sd, p) => { const d = N(V(b, a, -1)), n = N(X(d, [0, .15, 1])).map(x => x * w / 2), L = Math.hypot(...V(b, a, -1)); add(strip(8, t => { const o = V(a, V(b, a, -1), t); return [V(o, n), V(o, n, -1)]; }).map(([p_, q]) => [p_, [q[0] * L, q[1]]]), c0, age, 2, sd, p); };
    const dome = (age, life, size, c0) => { const t = age / life, q = size * (1 - Math.pow(1 - Math.min(1, age / 6), 3)), end = t < .8 ? 0 : (t - .8) / .2; for (let row = 0; row < 5; row++) { const lat = (row * 19 + 7) * Math.PI / 180, n = Math.max(3, Math.round(11 * Math.cos(lat))); for (let i = 0; i < n; i++) { const late = age - row * 1.1 - H(3, row * 20 + i) * 2.5; if (late < 0) continue; const lon = (i + (row & 1) * .5) * Math.PI * 2 / n, o = [Math.cos(lon) * Math.cos(lat), Math.sin(lat), Math.sin(lon) * Math.cos(lat)], u = [-Math.sin(lon), 0, Math.cos(lon)], w = X(u, o), part = q * (1 + end * (.25 + .5 * H(3, row * 20 + i + 7))); add(face(V([0, .05, 0], o, part), u, w, q * .185 * Math.min(1, late / 3)), c0, end > 0 ? .4 + .6 * end : .2, 4, row * 20 + i, late < 4 ? 1.6 : 1); } } add(ring([0, .05, 0], q * 1.03, Math.min(1.2, q * .35)), c0, Math.min(.95, t * .5 + end * .4), 3); };
    const limb = (from, way, len, dep, age, t, sd, c0) => { const g = Math.max(0, Math.min(1, (age - dep * 3.5) / 5)); if (g <= 0) return; const to = V(from, way, len * g), at = t < .75 ? .3 : .3 + (t - .75) / .25 * .7; beam(from, to, Math.max(.28, 1.5 - dep * .42) * Math.min(1.4, .5 + len * .14), c0, at, sd % 997, dep ? .8 : 1); if (dep === 3) { for (let i = 0; i < 2; i++) { const a = H(sd, i) * 6.28, u = N([Math.cos(a), .4, Math.sin(a)]); add(face(V(V(to, u, .25), [0, 1, 0], t < .75 ? 0 : -(t - .75) * 6), u, N(X(u, way)), .12 + .1 * len), i ? c0 : col.white, t < .75 ? .2 : at, 4, sd % 97 + i, 1.2); } return; } for (let i = 0; i < 3; i++) { const a = (i + H(sd, dep * 7 + i) * .8) * 6.28 / 3; limb(to, N([way[0] + Math.cos(a) * .75, way[1] + .1, way[2] + Math.sin(a) * .75]), len * .58, dep + 1, age, t, sd * 31 % 65521 + i, c0); } };
    [[4, col.gold], [16, col.gold], [16, col.blue], [28, col.gold]].forEach(([a, c0], i) => cell(i, () => dome(a, 30, 3, c0)));
    [[7, col.violet], [30, col.violet], [30, col.gold], [54, col.violet]].forEach(([a, c0], i) => cell(4 + i, () => limb([0, 0, 0], [0, 1, 0], 1.7, 0, a, a / 60, 7 + i, c0)));
  }
  if (scene === 'wings') {                                                       // the wings as they open, stand and fall away; the time taken back
    const wing = (age, life, size, c0) => { const t = age / life, open = 1 - Math.pow(1 - Math.min(1, age / 9), 3), at = t < .72 ? Math.min(.2, age * .03) : .2 + (t - .72) / .28 * .8;
      for (const g of [-1, 1]) for (let i = 0; i < 9; i++) { const an = (.33 - .066 * i) * Math.PI * open + (.42 - .03 * i) * Math.PI * (1 - open), len = Math.min(7.5, size * (2.05 - .17 * i)) * (.35 + .65 * open), way = N([g * Math.cos(an), Math.sin(an), .22]), ed = [-g * Math.sin(an), Math.cos(an), 0];
        add(strip(12, b => { const p = V(V([g * .10 * (8 - i) * open, 1.5 + .05 * (4 - i), 0], way, .3 + len * b), ed, -len * .36 * b * b + len * .1 * b); return [V(p, ed, -.3 - .05 * len), V(p, ed, .22)]; }), i % 3 === 1 ? col.white : c0, at, 0, i * 3 + g, .8); } };
    [[4, col.gold], [20, col.gold], [20, col.violet], [36, col.gold]].forEach(([a, c0], i) => cell(i, () => wing(a, 40, 2.2, c0)));
    const back = (age, c0, r, sd) => { const inn = 1 - Math.pow(age, 1.7); for (let i = 0; i < 5; i++) { const w = sd % 7 + i * 1.257, sl = .25 + .32 * (i % 3), f = [Math.cos(w) * Math.cos(sl), Math.sin(sl), Math.sin(w) * Math.cos(sl)], s = [-Math.sin(w), 0, Math.cos(w)], turn = -5.2 * age - i * .9, q = r * (.25 + inn * (.75 + .16 * i)); add(arc([0, 1.6, 0], f, s, q, q * .5, turn + 1.5, turn - 1.5, .35), c0, Math.max(.12, .9 - age * .8), 0, sd + i); } if (age > .72) add(face([0, 1.6, 0], [1, 0, 0], [0, 1, 0], r * .9), c0, (age - .72) / .28, 5, sd, 1.1); };
    [.1, .4, .65, .85].forEach((a, k) => cell(4 + k, () => back(a, col.violet, 1.9, 5)));
  }
  if (scene === 'circles') {                                                     // the circles of the art, on the ground and upright, as they come, stand and go
    const G = (i, c0, a, sd, s) => cell(i, () => add(face([0, .06, 0], [1, 0, 0], [0, 0, 1], s), c0, a, 7, sd));
    G(0, col.blue, .06, 1, 3.4); G(1, col.gold, .4, 2, 3.4); G(2, col.violet, .5, 3, 3.4); G(3, col.red, .9, 4, 3.4);
    [5, 6, 7, 8].forEach((sd, k) => cell(4 + k, () => { add(face([0, 1.6, 0], N([1, 0, .25 * (k - 1)]), [0, 1, 0], 2.5), [col.gold, col.blue, col.white, col.violet][k], .3 + .1 * k, 7, sd); }));
  }
  if (scene === 'then') {                                                        // the first row as it was (eighteen plates, a star of bars, two flat bands, a ring), the second as it is
    const F = (m, c0, a) => add(m, [...c0, a], 0, 99), T = 24 * Math.PI / 180;
    cell(0, () => { const u = [0, .12, -1], v = N([Math.cos(T), Math.sin(T), 0]), o = [0, 1.5, 1.2], r = 3.1; for (let k = 0; k < 18; k++) { const h = .9, a0 = h - 2.76 * k / 18, a1 = h - 2.76 * (k + 1) / 18, w = .31 * (1 - k / 18), P = (a, q) => V(V(o, u, Math.cos(a) * q), v, Math.sin(a) * q); F([[P(a0, r), [0, 0]], [P(a1, r), [0, 0]], [P(a1, r - w), [0, 0]], [P(a0, r), [0, 0]], [P(a1, r - w), [0, 0]], [P(a0, r - w), [0, 0]]], k < 3 ? [1, 1, 1] : col.blue, .86 * (1 - k / 18)); } });
    const bar = (a, b, w) => { const d = N(V(b, a, -1)), n = N(X(d, [0, 0, 1])).map(x => x * w / 2); return [[V(a, n), [0, 0]], [V(b, n), [0, 0]], [V(b, n, -1), [0, 0]], [V(a, n), [0, 0]], [V(b, n, -1), [0, 0]], [V(a, n, -1), [0, 0]]]; };
    cell(1, () => { for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4 + .4, q = k % 2 ? 1.1 : 1.9; F(bar([0, 1.5, 0], [Math.cos(a) * q, 1.5 + Math.sin(a) * q, 0], .3), k % 2 ? col.gold : [1, 1, 1], .8); } });
    cell(2, () => { F(bar([-4, 1.4, 0], [4, 1.9, 0], .9), col.violet, .5); F(bar([-4, 1.4, 0], [4, 1.9, 0], .28), [1, 1, 1], .85); });
    cell(3, () => { F(ring([0, .05, 0], 3.4, .18), col.gold, .8); F(ring([0, .07, 0], 3.1, .08), [1, .95, .8], .9); });
    cell(4, () => cut(col.blue, .2, 24, 3.1, 2.3)); cell(5, () => { add(face([0, 1.5, 0], [1, 0, 0], [0, 1, 0], 2.7), col.gold, .2, 5, 5, 1.25); for (let i = 0; i < 16; i++) { const a = i * 2.4, q = .7 + (i % 6) * .35, o = [Math.cos(a) * q, 1.5 + Math.sin(a) * q * .8, Math.sin(i * 7.1)]; add(face(o, N([Math.cos(i), Math.sin(i * 1.7), .3]), N([-Math.sin(i), Math.cos(i * 1.3), .6]), .1 + (i % 5) * .05), col.gold, .3, 4, i); } });
    cell(6, () => { const d = N([8, .5, 0]), n = N(X(d, [0, 0, 1])).map(x => x * 1.15); add(strip(24, t => { const o = [-4 + 8 * t, 1.4 + .5 * t, 0]; return [V(o, n), V(o, n, -1)]; }).map(([p, q]) => [p, [q[0] * 8, q[1]]]), col.violet, .35, 2); add(face([4, 1.9, 0], [1, 0, 0], [0, 1, 0], 1.6), col.violet, .25, 5); });
    cell(7, () => add(ring([0, .05, 0], 3.5, 2.1), col.gold, .3, 3));
  }
  if (scene === 'storm') {                                                       // many cuts about one place; the tear; the breaking
    const R = (k => () => { k = (k * 16807) % 2147483647; return k / 2147483647; })(4711);
    [0, 1, 2, 3].forEach(i => cell(i, () => { const c0 = [col.blue, col.violet, col.gold, col.white][i]; for (let q = 0; q < 9; q++) { const a = R() * 6.28, e = (R() - .5) * 1.4, way = N([Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)]), sd = N(X(way, [0, 1, .01])), up = N(X(sd, way)), t = R() * 3.1, v = V(sd.map(x => x * Math.cos(t)), up, Math.sin(t)), o = [(R() - .5) * 2.6, 1.7 + (R() - .5) * 2, (R() - .5) * 2]; add(arc(V(o, way, -1.6), way, v, 2.9, 1.7, -1.8, 1.8, .62), c0, .12 + .5 * R(), 0, q * 7, 1.1); } add(face([0, 1.7, 0], [1, 0, 0], [0, 1, 0], 1.6), c0, .3, 5, 5); }));
    cell(4, () => { add(strip(48, t => { const x = -5.5 + 11 * t, y = 1.2 + t * 1.6; return [[x - .2, y - 1.2, 0], [x + .2, y + 1.2, 0]]; }), col.blue, .35, 6, 4, 1.15); });
    cell(5, () => { for (let i = 0; i < 60; i++) { const a = i * 2.4, r = .6 + (i % 11) * .42, o = [Math.cos(a) * r * 1.3, 1.7 + Math.sin(a) * r * .8, Math.sin(i * 7.1) * 1.6]; add(face(o, N([Math.cos(i), Math.sin(i * 1.7), .3]), N([-Math.sin(i), Math.cos(i * 1.3), .6]), .12 + (i % 6) * .06), col.blue, .3, 4, i); } add(face([0, 1.7, 0], [1, 0, 0], [0, 1, 0], 3.4), col.blue, .16, 5, 8, 1.4); });
    cell(6, () => { cut(col.red, .3, 30, 3.4, 2.1, 5); cut(col.red, .22, 150, 3.4, 2.1, 9); }); cell(7, () => add(strip(24, t => [[-4 + 8 * t, 1.0, -2 + 4 * t], [-4 + 8 * t, 2.6, -2 + 4 * t]]).map(([p, q]) => [p, [q[0] * 9, q[1]]]), col.gold, .4, 2));
  }
  if (scene === 'kinds') {
    cell(0, () => { const o = [0, 1.3, 0]; add(arc(o, [0, 1, 0], [1, 0, 0], 2.2, 1.2, -1.35, 1.35, .1), col.gold, .4, 1); });
    cell(1, () => add(strip(24, t => [[-4 + 8 * t, .9, -2 + 4 * t], [-4 + 8 * t, 2.1, -2 + 4 * t]]).map(([p, q]) => [p, [q[0] * 9, q[1]]]), col.violet, .4, 2));
    cell(2, () => { add(ring([0, 0, 0], 3.6, 2.4), col.gold, .3, 3); add(face([0, 1.2, 0], [1, 0, 0], [0, 1, 0], 2), col.gold, .18, 5); });
    cell(3, () => { for (let i = 0; i < 22; i++) { const a = i * 2.4, r = .5 + (i % 7) * .42, o = [Math.cos(a) * r * 1.4, 1.4 + Math.sin(a) * r * .8, Math.sin(i * 7.1) * .8]; add(face(o, N([Math.cos(i), Math.sin(i * 1.7), .3]), N([-Math.sin(i), Math.cos(i * 1.3), .6]), .16 + (i % 5) * .07), col.blue, .25, 4, i); } });
    cell(4, () => add(face([0, 1.3, 0], [1, 0, 0], [0, 1, 0], 2.6), col.red, .12, 5)); cell(5, () => add(face([0, 1.3, 0], [1, 0, 0], [0, 1, 0], 2.6), col.blue, .4, 5));
    cell(6, () => add(strip(48, t => { const y = -1 + 5 * t, x = (t - .5) * 2.4; return [[x - 1.1, y - .4, 0], [x + 1.1, y + .4, 0]]; }), col.violet, .35, 6)); cell(7, () => { add(strip(48, t => { const y = 3.4 - 4.2 * t, x = (t - .5) * 3.6; return [[x - .9, y - .5, 0], [x + .9, y + .5, 0]]; }), col.blue, .5, 6, 8);  });
  }
  gl.enable(gl.SCISSOR_TEST); const cw = c.width / W, chh = c.height / H, night = scene === 'then';
  for (let i = 0; i < W * H; i++) {
    const x = i % W * cw, y = c.height - (Math.floor(i / W) + 1) * chh; gl.viewport(x, y, cw, chh); gl.scissor(x, y, cw, chh); const day = !night && i < W;
    // a ground and a sky like the game's by day and by night
    const q = (y0, y1, r) => { gl.scissor(x, y + chh * y0, cw, chh * (y1 - y0)); gl.clearColor(...r, 1); gl.clear(gl.COLOR_BUFFER_BIT); };
    for (let k = 0; k < 20; k++) q(.35 + .65 * k / 20, .35 + .65 * (k + 1) / 20, day ? [.72 - .012 * k, .84 - .008 * k, 1] : [.03 + .002 * k, .04, .1]); q(0, .35, day ? [.42, .66, .3] : [.06, .11, .07]); gl.scissor(x, y, cw, chh);
    const asp = cw / chh, f = 1 / Math.tan(.6), n = .1, F = 100, Pr = [f / asp, 0, 0, 0, 0, f, 0, 0, 0, 0, (F + n) / (n - F), -1, 0, 0, 2 * F * n / (n - F), 0], pit = .24, cp = Math.cos(pit), sp = Math.sin(pit), M = [1, 0, 0, 0, 0, cp, sp, 0, 0, -sp, cp, 0, 0, -cam[1] * cp + cam[2] * sp, -cam[2] * cp - cam[1] * sp, 1];
    if (scene === 'then') { if (!window.Q) { const Z = window.Q = gl.createProgram(); gl.attachShader(Z, sh(gl.VERTEX_SHADER, '#version 300 es\nin vec3 Position; in vec4 Color; uniform mat4 M, Pj; out vec4 c; void main(){ gl_Position = Pj * M * vec4(Position, 1.); c = Color; }')); gl.attachShader(Z, sh(gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float; in vec4 c; out vec4 o; void main(){ o = c; }')); gl.bindAttribLocation(Z, 0, 'Position'); gl.bindAttribLocation(Z, 1, 'Color'); gl.linkProgram(Z); } }
    gl.useProgram(P); gl.uniformMatrix4fv(U('ProjMat'), false, Pr); gl.uniformMatrix4fv(U('ModelViewMat'), false, M); gl.uniform1f(U('Clock'), 3.7); gl.enable(gl.BLEND); gl.disable(gl.DEPTH_TEST);
    for (const pass of [0, 1]) {
      gl.uniform1f(U('Pass'), pass); pass ? gl.blendFunc(gl.ONE, gl.ONE) : gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      for (const s of S) if (s.cell === i && s.kind === 99) { if (!pass) continue; const n = s.m.length, buf = (loc, arr, size) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, arr, gl.STREAM_DRAW); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0); }; for (const l of [2, 3, 4]) gl.disableVertexAttribArray(l); gl.useProgram(window.Q); gl.uniformMatrix4fv(gl.getUniformLocation(window.Q, 'Pj'), false, Pr); gl.uniformMatrix4fv(gl.getUniformLocation(window.Q, 'M'), false, M); gl.blendFunc(gl.SRC_ALPHA, gl.ONE); buf(0, new Float32Array(s.m.flatMap(e => e[0])), 3); buf(1, new Float32Array(Array(n).fill(s.col).flat()), 4); gl.drawArrays(gl.TRIANGLES, 0, n); gl.useProgram(P); gl.blendFunc(gl.ONE, gl.ONE); }
      else if (s.cell === i) {
        const n = s.m.length, buf = (loc, arr, size, int) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, arr, gl.STREAM_DRAW); gl.enableVertexAttribArray(loc); int ? gl.vertexAttribIPointer(loc, size, gl.SHORT, 0, 0) : gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0); };
        buf(0, new Float32Array(s.m.flatMap(e => e[0])), 3); buf(1, new Float32Array(Array(n).fill([...s.col, 1]).flat()), 4); buf(2, new Float32Array(s.m.flatMap(e => e[1])), 2);
        buf(3, new Int16Array(Array(n).fill([Math.round(s.age * 1000), s.seed]).flat()), 2, true); buf(4, new Int16Array(Array(n).fill([s.kind, s.power * 100]).flat()), 2, true); gl.drawArrays(gl.TRIANGLES, 0, n);
      }
    }
  }
};
