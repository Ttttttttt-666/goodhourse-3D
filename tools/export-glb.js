/* ============================================================
   tools/export-glb.js  —  无头浏览器跑 export.html，落地 .glb
   用法： node tools/export-glb.js [输出路径]
   依赖： puppeteer-core（临时安装，不进项目）
   ============================================================ */
const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer-core');

const ROOT = path.resolve(__dirname, '..');
const OUT = process.argv[2] || path.join(ROOT, 'export', 'house.glb');
const MODE = process.argv[3] || 'site';          // site | building（building 不含 EXT 场地）

const EDGE = [
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'
].find(p => fs.existsSync(p));

(async () => {
  if (!EDGE) throw new Error('找不到 Edge');
  const url = 'file:///' + path.join(ROOT, 'export.html').replace(/\\/g, '/').replace(/ /g, '%20');

  const browser = await puppeteer.launch({
    executablePath: EDGE,
    headless: 'new',
    args: ['--enable-unsafe-swiftshader', '--use-gl=angle', '--allow-file-access-from-files']
  });

  const page = await browser.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push('E: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('C: ' + m.text().slice(0, 200)); });

  await page.goto(url, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction('window.HVExport && window.HVExport.ready', { timeout: 120000 });

  const meta = await page.evaluate((mode) => {
    const o = HVExport.prepare({ bakeUV: true, name: true, includeSite: mode !== 'building' });
    return {
      stats: o.stats, bbox: o.bbox, buildingBBox: o.buildingBBox, siteBBox: o.siteBBox,
      baked: o.baked, named: o.named, materials: o.materials, ground: o.ground,
      siteDropped: !!o.siteDropped, semantics: o.semantics
    };
  }, MODE);

  const t0 = Date.now();
  const res = await page.evaluate(async () => await HVExport.exportGLB({ maxTextureSize: 2048 }));
  const ms = Date.now() - t0;

  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, Buffer.from(res.b64, 'base64'));

  const stat = fs.statSync(OUT);

  // 交互语义表（门窗可动节点 / 构件文案 / 灯具参数），随 GLB 一起进项目
  if (meta.semantics) {
    const metaPath = path.join(ROOT, 'models', 'house_meta.json');
    fs.mkdirSync(path.dirname(metaPath), { recursive: true });
    fs.writeFileSync(metaPath, JSON.stringify(meta.semantics, null, 1), 'utf8');
    console.log('meta -> ' + metaPath);
  }

  console.log(JSON.stringify({
    out: path.relative(ROOT, OUT).split(path.sep).join('/'),
    bytes: stat.size,
    exportMs: ms,
    errs,
    three: meta
  }, null, 1));

  await browser.close();
})().catch(e => { console.error('FAIL', e.message); process.exit(1); });
