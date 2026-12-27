// stage.js <dir> <out.png> [t,t,...] [cols] [width]: a film (movie/client/stage/Film.java) as it will be, without the game: the same reading of <dir>/film.json, the sets as blocks.py meshed them, the bodies from their rigs.
const fs = require('fs'), path = require('path'), http = require('http'), { chromium } = require('playwright');
const [, , dir, out, ts = '', colsA = '5', wA = '480'] = process.argv;
const page = `<body style="margin:0;background:#000"><canvas id=c></canvas><script>${fs.readFileSync(path.join(__dirname, 'player.js'), 'utf8')}</script></body>`;
(async () => {
  const srv = http.createServer((q, r) => { const f = q.url.split('?')[0]; if (f === '/') { r.setHeader('content-type', 'text/html'); return r.end(page); } const p = path.join(dir, path.normalize(f)); if (!fs.existsSync(p)) { r.statusCode = 404; return r.end(); } r.end(fs.readFileSync(p)); }).listen(0);
  const film = JSON.parse(fs.readFileSync(path.join(dir, 'film.json'), 'utf8')), T = ts && ts !== 'seen' ? ts.split(',').map(Number) : [...Array(20).keys()].map(i => Math.round(i * film.ticks / 20 + film.ticks / 40)), cols = +colsA, W = +wA, H = Math.round(W * 9 / 16), rows = Math.ceil(T.length / cols);
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await br.newPage({ viewport: { width: W * cols, height: H * rows } });
  p.on('console', m => console.log(m.text().slice(0, 1500))); p.on('pageerror', e => console.log('PAGE ' + e.stack.slice(0, 900)));
  await p.goto(`http://localhost:${srv.address().port}/`);
  if (ts === 'seen') { const names = JSON.parse(fs.readFileSync(path.join(dir, 'trim.json'), 'utf8')), r = await p.evaluate(([n, w, h, s]) => window.seen(n, w, h, s), [names, 720, 405, +colsA]); fs.writeFileSync(out, JSON.stringify(r)); await br.close(); srv.close(); return; } await p.evaluate(([T, W, H, c, r]) => window.run(T, W, H, c, r), [T, W, H, cols, rows]); await p.screenshot({ path: out }); await br.close(); srv.close();
})();
