// preview.js: the weapons' light (overlay/.../shaders/core/oror_strike.fsh) shown without the game: the same program in a browser, the same meshes as fx/client/Strike.java makes.
// node preview.js <out.png> <scene> [cols] ; scenes are lists of shapes at several ages, on a bright and a dark ground
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const D = path.join(__dirname, '../../neoforge1211patch/overlay/assets/oror_supreme_bosses/shaders/core/');
const es = s => s.replace('#version 150', '#version 300 es\nprecision highp float;\nprecision highp int;').replace(/uniform mat4 (ModelViewMat|ProjMat)/g, 'uniform mat4 $1');
const vsh = es(fs.readFileSync(D + 'oror_strike.vsh', 'utf8')), fsh = es(fs.readFileSync(D + 'oror_strike.fsh', 'utf8'));
const out = process.argv[2], scene = process.argv[3] || 'cuts';
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1600, height: 1000 } }); p.on('console', m => console.log(m.text())); p.on('pageerror', e => console.log('ERR ' + e));
  await p.setContent('<body style="margin:0"><canvas id=c width=1600 height=1000></canvas></body>');
  await p.evaluate(fs.readFileSync(path.join(__dirname, 'scenes.js'), 'utf8'));
  await p.evaluate(([v, f, s]) => window.show(v, f, s), [vsh, fsh, scene]);
  await p.screenshot({ path: out }); await b.close();
})();
