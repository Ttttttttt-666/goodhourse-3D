/* =============================================================================
 * tools/qa-spatial.js — 全场景空间冲突检测 / 自动修复 / 复检 / 可视化
 *
 * 用法： node tools/qa-spatial.js
 * 产出：
 *   docs/reports/spatial-validation.json   完整语义登记 + 修复前后问题清单
 *   src/spatial-fixes.js                  自动修复坐标覆盖表（回写源码）
 *   docs/spatial/before_*.png             修复前（带彩色问题标记）
 *   docs/spatial/after_*.png              修复后同机位
 *   docs/spatial/markers.json             供 Blender 建立 VALIDATION 集合
 * ========================================================================== */
const fs = require('fs');
const path = require('path');
const puppeteer = require(path.join('C:/temp/pptr', 'node_modules', 'puppeteer-core'));

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'docs', 'spatial');
const REP = path.join(ROOT, 'docs', 'reports');

const SHOTS = [
  ['bed1', [2.06, 1.50, 4.16], [5.12, 0.98, 2.18], 68],
  ['living', [-2.30, 1.50, 3.84], [-5.20, 1.00, 1.60], 62],
  ['bath1', [2.62, 1.45, -1.15], [5.30, 1.05, 0.30], 70],
  ['master', [1.98, 5.12, 2.62], [5.15, 4.55, 1.05], 68],
  ['bed1_art', [2.35, 1.78, 3.92], [5.82, 1.80, 2.42], 60],
  ['kitchen', [2.95, 1.50, -1.78], [4.72, 1.16, -4.30], 68]
];

const EDGE = [
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'
].find(p => fs.existsSync(p));

const COLORS = {
  CollisionMarkers: 0xff3b30,
  FloatingMarkers: 0xff9500,
  OcclusionMarkers: 0xffcc00,
  ClearanceMarkers: 0x0a84ff,
  SupportMarkers: 0xaf52de
};

(async () => {
  if (!EDGE) throw new Error('找不到 Edge');
  fs.mkdirSync(OUT, { recursive: true });
  fs.mkdirSync(REP, { recursive: true });

  // 基线复位：每次检测都从 src/furniture.js 的原始布置开始，
  // 避免上一轮生成的覆盖表把问题"预先修好"，导致修复记录丢失。
  const FIXPATH = path.join(ROOT, 'src', 'spatial-fixes.js');
  const EMPTY_FIXES = [
    '/* 空间冲突自动修复坐标覆盖表（由 tools/qa-spatial.js 生成，勿手工编辑） */',
    'window.HV = window.HV || {};',
    'HV.SPATIAL_FIXES = {};',
    ''
  ].join('\n');
  fs.writeFileSync(FIXPATH, EMPTY_FIXES, 'utf8');

  const url = 'file:///' + path.join(ROOT, 'export.html').replace(/\\/g, '/').replace(/ /g, '%20');
  const browser = await puppeteer.launch({
    executablePath: EDGE, headless: 'new',
    args: ['--enable-unsafe-swiftshader', '--use-gl=angle', '--allow-file-access-from-files', '--window-size=1400,900']
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 800, deviceScaleFactor: 1 });
  const errs = [];
  page.on('pageerror', e => errs.push('E: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('C: ' + m.text().slice(0, 300)); });

  await page.goto(url, { waitUntil: 'load', timeout: 180000 });
  await page.waitForFunction('window.HV && window.HV.house && window.HV.house.furniture && window.HV.Spatial', { timeout: 180000 });

  // 建立离屏渲染环境（export.html 本身不含 renderer）
  await page.addScriptTag({ path: path.join(ROOT, 'lib', 'RoomEnvironment.js') });
  await page.evaluate(() => {
    const T = window.THREE;
    const scene = new T.Scene();
    scene.background = new T.Color(0xdce4ea);
    scene.add(window.HV.house.root);
    const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    r.setSize(1280, 800); r.setPixelRatio(1);
    r.outputEncoding = T.sRGBEncoding;
    r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1.0;
    r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap;
    document.body.innerHTML = ''; document.body.appendChild(r.domElement);
    const hemi = new T.HemisphereLight(0xdfeaf4, 0x6b6459, 0.55); scene.add(hemi);
    const sun = new T.DirectionalLight(0xfff3e0, 2.5);
    sun.position.set(9, 14, 12); sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -14; sun.shadow.camera.right = 14;
    sun.shadow.camera.top = 14; sun.shadow.camera.bottom = -14;
    sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.02;
    scene.add(sun);
    const fill = new T.DirectionalLight(0xcfe0ee, 0.6); fill.position.set(-10, 8, -9); scene.add(fill);
    const pm = new T.PMREMGenerator(r);
    scene.environment = pm.fromScene(new T.RoomEnvironment(), 0.04).texture;
    window.__r = r; window.__s = scene;
    window.__cam = new T.PerspectiveCamera(62, 1280 / 800, 0.05, 200);
    window.__markers = null;
  });

  async function shoot(prefix, p, t, fov) {
    await page.evaluate((p, t, fov) => {
      const c = window.__cam;
      c.fov = fov; c.position.set(p[0], p[1], p[2]); c.lookAt(t[0], t[1], t[2]);
      c.updateProjectionMatrix();
      window.__r.render(window.__s, c);
    }, p, t, fov);
    await new Promise(r => setTimeout(r, 180));
    await page.screenshot({ path: path.join(OUT, prefix + '.png') });
  }

  // ---------- 1) 修复前：仅检测 + 彩色标记 ----------
  const before = await page.evaluate(() => HV.Spatial.run(HV.house, { fix: false }));
  await page.evaluate((issues, COLORS) => {
    const T = window.THREE;
    const g = new T.Group(); g.name = 'VALIDATION_MARKERS';
    issues.forEach(q => {
      const e = q.extent.map(v => Math.max(0.12, Math.min(v, 2.6)));
      const geo = new T.EdgesGeometry(new T.BoxGeometry(e[0], e[1], e[2]));
      const m = new T.LineSegments(geo, new T.LineBasicMaterial({ color: COLORS[q.marker] || 0xffffff, depthTest: false, transparent: true, opacity: 0.95 }));
      m.position.set(q.at[0], q.at[1], q.at[2]);
      m.renderOrder = 999;
      g.add(m);
    });
    window.__s.add(g);
    window.__markers = g;
    return g.children.length;
  }, before.before.issues, COLORS);
  for (const [name, p, t, fov] of SHOTS) await shoot('before_' + name, p, t, fov);

  // ---------- 2) 自动修复 + 复检 ----------
  const result = await page.evaluate(() => HV.Spatial.run(HV.house, { fix: true }));
  // 让修复后的坐标覆盖表在当前页面生效（验证不报错），并移除标记
  await page.evaluate(() => {
    if (window.__markers) window.__s.remove(window.__markers);
    window.__markers = null;
  });
  for (const [name, p, t, fov] of SHOTS) await shoot('after_' + name, p, t, fov);

  // ---------- 3) 落盘 ----------
  const report = {
    generated_at: new Date().toISOString(),
    semantics: result.semantics,
    before: result.before,
    fixes: result.fixes,
    unresolved: result.unresolved,
    overrides: result.overrides,
    after: result.after,
    page_errors: errs
  };
  fs.writeFileSync(path.join(REP, 'spatial-validation.json'), JSON.stringify(report, null, 1), 'utf8');

  // 修复前的问题标记（供 Blender 建立 VALIDATION 集合）
  fs.writeFileSync(path.join(OUT, 'markers.json'), JSON.stringify({
    colors: COLORS, markers: before.before.issues
  }, null, 1), 'utf8');

  // 生成坐标覆盖表（源码可追溯，坐标保留 4 位小数）
  const ov2 = {};
  Object.keys(result.overrides).forEach(function (k) {
    const v = result.overrides[k];
    ov2[k] = v.pos ? { pos: v.pos.map(function (n) { return +n.toFixed(4); }) } : v;
  });
  const fixesSrc = [
    '/* 本文件由 tools/qa-spatial.js 自动生成，请勿手工编辑。',
    ' * 生成时间：' + new Date().toISOString(),
    ' * 共 ' + Object.keys(result.overrides).length + ' 条修复覆盖；原始坐标保留在 src/furniture.js。',
    ' * 详见 docs/SPATIAL-REPORT.md 与 docs/reports/spatial-validation.json。',
    ' */',
    'window.HV = window.HV || {};',
    'HV.SPATIAL_FIXES = ' + JSON.stringify(ov2, null, 2) + ';',
    ''
  ].join('\n');
  fs.writeFileSync(FIXPATH, fixesSrc, 'utf8');

  console.log(JSON.stringify({
    objects: result.semantics.total_objects,
    by_category: result.semantics.by_category,
    unclassified: result.semantics.unclassified.length,
    openings: { windows: result.semantics.openings.windows.length, doors: result.semantics.openings.doors.length },
    obstacles: result.semantics.obstacles,
    before: result.before.counts,
    after: result.after.counts,
    fixes: result.fixes.length,
    unresolved: result.unresolved.length,
    override_ids: Object.keys(result.overrides).slice(0, 20),
    page_errors: errs.slice(0, 6)
  }, null, 1));
  await browser.close();
})().catch(e => { console.error('FAIL', e.stack || e.message); process.exit(1); });
