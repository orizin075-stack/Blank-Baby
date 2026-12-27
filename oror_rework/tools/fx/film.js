// film.js <out.png> <who,who,...> : the shots of the films as the game will show them: the camera's ways are read out of fx/client/Cosmos.java, the colours out of movie/Cast.java. A row for each: u .04 .25 .5 .75 .97 and breaking at .3 and .7; with "dome" first: their whole skies
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const P = path.join(__dirname, '../../neoforge1211patch/'), D = P + 'overlay/assets/oror_supreme_bosses/shaders/core/', J = P + 'src/main/java/jp/oror/reborn/', C = fs.readFileSync(J + 'fx/client/Cosmos.java', 'utf8'), K = fs.readFileSync(J + 'movie/Cast.java', 'utf8');
const N = {}; for (const m of C.matchAll(/([A-Z]+) = (\d+)/g)) if (!(m[1] in N)) N[m[1]] = +m[2];
const who = {}; for (const m of C.matchAll(/^        a\(([A-Z]+), (.*)\);/gm)) [...m[2].matchAll(/"(\w+)"/g)].forEach((q, i) => who[q[1]] = { scene: N[m[1]], seed: 1 + 1.7 * i });
const part = (from, to) => { const s = C.slice(C.indexOf(from)); return s.slice(0, s.indexOf(to)); };
const ways = s => { const o = {}; let last; for (const m of s.matchAll(/(case ([A-Z, ]+)|default) -> new double\[\] \{(.*)\};/g)) { if (m[2]) m[2].split(', ').forEach(n => o[N[n]] = m[3]); else o.d = m[3]; } return o; };
const E = ways(part('double[] eye(', '// ----')), eye = (sc, u) => { const k = u * u * (3 - 2 * u), in_ = Math.pow(1 - u, 3), rush = Math.pow(Math.max(0, (u - 0.82) / 0.18), 2.4), s = Math.sin(u * 2.2); return eval('[' + (E[sc] || E.d).replace(/\bin\b/g, 'in_') + ']'); };
const T = ways(part('double[] stand(', '// ----')) , stand = sc => { const s = part('double[] stand(', 'yaw: the way'); const o = ways(s); return eval('[' + (o[sc] || o.d) + ']'); };
const col = n => { const m = K.match(new RegExp('r\\("' + n + '".*?0x(\\w{6}), 0x(\\w{6}), \\d')); return [m[1], m[2]].map(h => { let c = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255), t = Math.max(...c); return t < .5 ? c.map(x => Math.min(1, x * .5 / Math.max(.05, t))) : c; }); };
const V = (a, b, k = 1) => a.map((x, i) => x + b[i] * k), nm = v => { const l = Math.hypot(...v); return v.map(x => x / l); }, X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const es = s => s.replace('#version 150', '#version 300 es\nprecision highp float;\nprecision highp int;'), rd = f => es(fs.readFileSync(D + f, 'utf8'));
let [, , out, list, mode] = process.argv; const names = list.split(','), dome = mode === 'dome', W = dome ? 800 : 400, H = dome ? 400 : 225, cols = dome ? 2 : 7, us = [.04, .25, .5, .75, .97, 'b.3', 'b.7'], jobs = [];
names.forEach((n, r) => {
  const w = who[n], c = col(n);
  if (dome) { const q = stand(w.scene), h = q[0] * Math.PI / 180, up = [0, 1, 0], way = [0, 0, 1], fz = V(way.map(x => x * Math.cos(h)), up, Math.sin(h)), fy = V(up.map(x => x * Math.cos(h)), way, -Math.sin(h)), fx = X(way, up), at = q.slice(1, 4), cz = nm(V(q.slice(4, 7), at, -1)), cx = nm(X(cz, up)), cy = X(cx, cz), im = i => V(V(cx.map(x => x * fx[i]), cy, fy[i]), cz, fz[i]); jobs.push({ x: r % 2, y: r >> 1, w, c, at, ax: [im(0), im(1), im(2)], lens: [-1, 1], age: .6 }); return; }
  us.forEach((u, i) => { const br = typeof u === 'string' ? +u.slice(1) : 0, v = br ? 1 : u, q = eye(w.scene, v), at = q.slice(0, 3), z = nm(V(q.slice(3, 6), at, -1)), x = nm(X(z, [0, 1, 0])), y = X(x, z), a = q[6] * Math.PI / 180; jobs.push({ x: i, y: r, w, c, at, ax: [V(x.map(t => t * Math.cos(a)), y, Math.sin(a)), V(y.map(t => t * Math.cos(a)), x, -Math.sin(a)), z], lens: [Math.tan(q[7] * Math.PI / 360), W / H], age: v, br }); });
});
const rows = Math.max(...jobs.map(j => j.y)) + 1;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: W * cols, height: H * rows } }); p.on('console', m => /ERR|error/i.test(m.text()) && console.log(m.text().slice(0, 1500))); p.on('pageerror', e => console.log('ERR ' + e));
  await p.setContent('<body style="margin:0;background:#000"><canvas id=c width=' + W * cols + ' height=' + H * rows + '></canvas></body>');
  await p.evaluate(([vs, fa, fb, fl, jobs, W, H, rows]) => {
    const g = document.getElementById('c').getContext('webgl2', { preserveDrawingBuffer: true }), mk = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) console.log('ERR ' + g.getShaderInfoLog(o)); return o; };
    const prog = f => { const pr = g.createProgram(); g.attachShader(pr, mk(g.VERTEX_SHADER, vs)); g.attachShader(pr, mk(g.FRAGMENT_SHADER, f)); g.bindAttribLocation(pr, 0, 'Position'); g.bindAttribLocation(pr, 1, 'UV0'); g.linkProgram(pr); if (!g.getProgramParameter(pr, g.LINK_STATUS)) console.log('ERR ' + g.getProgramInfoLog(pr)); return pr; }, A = prog(fa), B = prog(fb), L = prog(fl);
    g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 0, 0, 0, 1, -1, 0, 1, 0, 1, 1, 0, 1, 1, -1, -1, 0, 0, 0, 1, 1, 0, 1, 1, -1, 1, 0, 0, 1]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.vertexAttribPointer(0, 3, g.FLOAT, false, 20, 0); g.enableVertexAttribArray(1); g.vertexAttribPointer(1, 2, g.FLOAT, false, 20, 12);
    const tx = g.createTexture(); g.bindTexture(g.TEXTURE_2D, tx); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, W, H, 0, g.RGBA, g.UNSIGNED_BYTE, null); [[g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]].forEach(([k, v]) => g.texParameteri(g.TEXTURE_2D, k, v)); const fb_ = g.createFramebuffer();
    jobs.forEach(j => {
      const pr = j.w.scene < 10 ? A : B, u = (P, n) => g.getUniformLocation(P, n); g.useProgram(pr); g.bindFramebuffer(g.FRAMEBUFFER, fb_); g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, tx, 0); g.viewport(0, 0, W, H); g.disable(g.BLEND);
      g.uniform1f(u(pr, 'Kind'), j.w.scene % 10); g.uniform1f(u(pr, 'Clock'), 20 + j.age * 3); g.uniform1f(u(pr, 'Age'), j.age); g.uniform1f(u(pr, 'Seed'), j.w.seed); g.uniform4f(u(pr, 'Tint'), ...j.c[0], 1); g.uniform4f(u(pr, 'Other'), ...j.c[1], 0); g.uniform3f(u(pr, 'CamP'), ...j.at); g.uniform3f(u(pr, 'CamX'), ...j.ax[0]); g.uniform3f(u(pr, 'CamY'), ...j.ax[1]); g.uniform3f(u(pr, 'CamZ'), ...j.ax[2]); g.uniform2f(u(pr, 'Lens'), ...j.lens); g.drawArrays(g.TRIANGLES, 0, 6);
      g.bindFramebuffer(g.FRAMEBUFFER, null); g.viewport(j.x * W, (rows - 1 - j.y) * H, W, H); g.enable(g.SCISSOR_TEST); g.scissor(j.x * W, (rows - 1 - j.y) * H, W, H); g.clearColor(.36, .55, .42, 1); g.clear(g.COLOR_BUFFER_BIT); g.disable(g.SCISSOR_TEST); g.useProgram(L); g.enable(g.BLEND); g.blendFunc(g.SRC_ALPHA, g.ONE_MINUS_SRC_ALPHA);
      g.uniform4f(u(L, 'Come'), 1, j.br || 0, j.br ? .55 * Math.max(0, 1 - j.br * 11 / 5) : 0, 1); g.uniform4f(u(L, 'Eye'), .5, .5, W / H, j.w.seed); g.uniform4f(u(L, 'Tint'), ...j.c[0], 1); g.drawArrays(g.TRIANGLES, 0, 6);
    }); g.finish();
  }, [rd('oror_screen.vsh'), rd('oror_cosmos_a.fsh'), rd('oror_cosmos_b.fsh'), rd('oror_lay.fsh'), jobs, W, H, rows]);
  await p.screenshot({ path: out }); await b.close();
})();
