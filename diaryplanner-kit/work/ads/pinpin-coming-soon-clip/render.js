// usage: node render.js preview t1 t2 ...   -> prev_<t>.png
//        node render.js frames               -> frames/f_00000.png ... + cover.png
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const dir = __dirname;
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.join(dir, 'clip.html') + '#' + encodeURIComponent(process.env.TL || '{}'));
  const FR = process.env.FR || 'frames', COV = process.env.COV || 'cover.png';
  await pg.evaluate(() => window.ready);
  const fam = await pg.evaluate(() => [...document.fonts].map(f => f.family + ':' + f.status).join(','));
  console.log('fonts', fam);
  const el = await pg.$('#stage');
  const mode = process.argv[2];
  if (mode === 'preview') {
    for (const t of process.argv.slice(3)) {
      if (t === 'cover') await pg.evaluate(() => setT(Math.min(T.end, T.out - 0.01), { cover: true }));
      else await pg.evaluate(x => setT(x), +t);
      await el.screenshot({ path: path.join(dir, `prev_${t}.png`) });
    }
  } else {
    const END = await pg.evaluate(() => T.end);
    const N = Math.round(END * 30);
    fs.mkdirSync(path.join(dir, FR), { recursive: true });
    for (let i = 0; i < N; i++) {
      await pg.evaluate(x => setT(x), i / 30);
      await el.screenshot({ path: path.join(dir, FR, `f_${String(i).padStart(5, '0')}.png`) });
      if (i % 60 === 0) console.log(i, '/', N);
    }
    await pg.evaluate(() => setT(Math.min(T.end, T.out - 0.01), { cover: true }));
    await el.screenshot({ path: path.join(dir, COV) });
  }
  await b.close();
})();
