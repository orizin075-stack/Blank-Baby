// cosmos.js: the skies of the great arts shown without the game. node cosmos.js <out.png> <a|b> "<kind>|<age>|<cam x,y,z>|<look x,y,z>|<tint hex>|<other hex>|<fov deg>|<seed>|<clock>" ...
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const D = path.join(__dirname, '../../neoforge1211patch/overlay/assets/oror_supreme_bosses/shaders/');
const es = s => s.replace('#version 150', '#version 300 es\nprecision highp float;\nprecision highp int;');
const [, , out, which, ...shots] = process.argv, W = 800, H = 450, cols = 2;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), rows = Math.ceil(shots.length / cols), p = await b.newPage({ viewport: { width: W * cols, height: H * rows } });
  p.on('console', m => /ERR|error/i.test(m.text()) && console.log(m.text().slice(0, 1500)));
  await p.setContent('<body style="margin:0;background:#000"><canvas id=c width=' + W * cols + ' height=' + H * rows + '></canvas></body>');
  await p.evaluate(([v, f, shots, W, H, cols, rows]) => {
    const g = document.getElementById('c').getContext('webgl2', { preserveDrawingBuffer: true }), mk = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) console.log('ERR ' + g.getShaderInfoLog(o)); return o; };
    const pr = g.createProgram(); g.attachShader(pr, mk(g.VERTEX_SHADER, v)); g.attachShader(pr, mk(g.FRAGMENT_SHADER, f)); g.linkProgram(pr); if (!g.getProgramParameter(pr, g.LINK_STATUS)) console.log('ERR ' + g.getProgramInfoLog(pr)); g.useProgram(pr);
    const buf = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, buf); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 0, 0, 0, 1, -1, 0, 1, 0, 1, 1, 0, 1, 1, -1, -1, 0, 0, 0, 1, 1, 0, 1, 1, -1, 1, 0, 0, 1]), g.STATIC_DRAW);
    const a = g.getAttribLocation(pr, 'Position'), u = g.getAttribLocation(pr, 'UV0'); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 3, g.FLOAT, false, 20, 0); if (u >= 0) { g.enableVertexAttribArray(u); g.vertexAttribPointer(u, 2, g.FLOAT, false, 20, 12); }
    const U = n => g.getUniformLocation(pr, n), hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255), N = v => { const l = Math.hypot(...v); return v.map(x => x / l); }, X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    shots.forEach((s, i) => {
      const [k, age, cam, look, t, o, fov, seed, clock] = s.split('|'), P = cam.split(',').map(Number), L = look.split(',').map(Number), z = N(L.map((x, j) => x - P[j])), x = N(X(z, [0, 1, 0]).map(q => q)), y = X(x, z);
      g.viewport((i % cols) * W, (rows - 1 - Math.floor(i / cols)) * H, W, H);
      g.uniform1f(U('Kind'), +k); g.uniform1f(U('Age'), +age); g.uniform1f(U('Clock'), +(clock || 20)); g.uniform1f(U('Seed'), +(seed || 1)); g.uniform4f(U('Tint'), ...hex(t), 1); g.uniform4f(U('Other'), ...hex(o), 0);
      g.uniform3f(U('CamP'), ...P); g.uniform3f(U('CamX'), ...x); g.uniform3f(U('CamY'), ...y); g.uniform3f(U('CamZ'), ...z); g.uniform2f(U('Lens'), Math.tan((+fov || 60) * Math.PI / 360), W / H); g.drawArrays(g.TRIANGLES, 0, 6);
    }); g.finish();
  }, [es(fs.readFileSync(D + 'core/oror_screen.vsh', 'utf8')), es(fs.readFileSync(D + 'core/oror_cosmos_' + which + '.fsh', 'utf8')), shots, W, H, cols, rows]);
  await p.screenshot({ path: out }); await b.close();
})();
