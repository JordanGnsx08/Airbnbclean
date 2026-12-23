// node render.js <outDir> [frames: all | a-b | a,b,c | sheet:N] [workers]   (VERTICAL=1 for the 9:16 cut)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => {
  const out = process.argv[2], spec = process.argv[3] || 'all', nW = +(process.argv[4] || 4); fs.mkdirSync(out, { recursive: true });
  let fr = []; if (spec === 'all') for (let i = 0; i < 720; i++)fr.push(i); else if (spec.includes('-')) { const [a, b] = spec.split('-').map(Number); for (let i = a; i <= b; i++)fr.push(i); } else fr = spec.split(',').map(Number);
  const br = await chromium.launch(); const size = Math.ceil(fr.length / nW), t0 = Date.now(); let bad = 0;
  await Promise.all(Array.from({ length: nW }, async (_, w) => { const pg = await br.newPage(); pg.on('pageerror', e => console.log('PAGEERR', e.message)); await pg.goto('file://' + path.join(__dirname, 'page.html') + (process.env.VERTICAL ? '?vertical' : '')); for (const f of fr.slice(w * size, (w + 1) * size)) { try { const d = await pg.evaluate(async f => { render(f); return document.getElementById('c').toDataURL('image/png').slice(22); }, f); fs.writeFileSync(path.join(out, String(f).padStart(4, '0') + '.png'), Buffer.from(d, 'base64')); } catch (e) { bad++; console.log('frame', f, e.message.split('\n').slice(0, 3).join(' | ')); } } }));
  await br.close(); console.log(fr.length - bad, 'frames', ((Date.now() - t0) / 1000).toFixed(1) + 's'); process.exit(bad ? 1 : 0);
})();
