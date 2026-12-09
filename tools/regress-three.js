/* tools/regress-three.js — 把 house_optimized.glb 读回 three.js 做回归
   输出：docs/reports/three-regress.json + docs/renders/three_check.png */
const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer-core');

const ROOT = path.resolve(__dirname, '..');
const GLB = process.argv[2] || path.join(ROOT, 'models', 'house_optimized.glb');
const EDGE = ['C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
              'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe'].find(p => fs.existsSync(p));

(async () => {
  const b64 = fs.readFileSync(GLB).toString('base64');
  const browser = await puppeteer.launch({
    executablePath: EDGE, headless: 'new',
    args: ['--enable-unsafe-swiftshader', '--use-gl=angle', '--allow-file-access-from-files']
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 820 });
  const errs = [];
  page.on('pageerror', e => errs.push('E:' + e.message));
  page.on('console', m => { if (m.type() === 'error') errs.push('C:' + m.text().slice(0, 160)); });

  await page.goto('about:blank');
  await page.addScriptTag({ path: path.join(ROOT, 'lib', 'three.min.js') });
  await page.addScriptTag({ path: path.join(ROOT, 'lib', 'RoomEnvironment.js') });
  await page.addScriptTag({ path: path.join(ROOT, 'tools', 'vendor', 'GLTFLoader.js') });

  const res = await page.evaluate(async (b64) => {
    const bin = atob(b64), buf = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);

    const t0 = performance.now();
    const gltf = await new Promise((ok, no) => new THREE.GLTFLoader().parse(buf.buffer, '', ok, no));
    const loadMs = performance.now() - t0;

    const scene = gltf.scene;
    scene.updateMatrixWorld(true);

    let meshes = 0, tris = 0, trans = 0;
    const mats = new Map();
    scene.traverse(o => {
      if (!o.isMesh) return;
      meshes++;
      const g = o.geometry;
      tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
      const list = Array.isArray(o.material) ? o.material : [o.material];
      list.forEach(m => {
        if (!m) return;
        mats.set(m.uuid, { name: m.name, transparent: !!m.transparent, opacity: m.opacity, rough: m.roughness, metal: m.metalness });
        if (m.transparent && m.opacity < 1) trans++;
      });
    });

    const b = new THREE.Box3().setFromObject(scene);
    const size = [b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z];

    // 渲染
    const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setSize(1280, 820); renderer.setPixelRatio(1);
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.0;
    document.body.appendChild(renderer.domElement);

    const sc = new THREE.Scene();
    sc.background = new THREE.Color(0xdde5ee);
    sc.add(new THREE.HemisphereLight(0xf3f7ff, 0x9b9287, 1.05));
    const sun = new THREE.DirectionalLight(0xfff4e6, 2.0);
    sun.position.set(14, 20, 16);
    sc.add(sun);
    const pm = new THREE.PMREMGenerator(renderer);
    sc.environment = pm.fromScene(new THREE.RoomEnvironment(), 0.04).texture;
    sc.add(scene);

    const cam = new THREE.PerspectiveCamera(37, 1280 / 820, 0.1, 400);
    cam.position.set(19.4, 12.2, 22.6);
    cam.lookAt(1.6, 3.0, 0.1);
    renderer.render(sc, cam);

    return {
      loadMs: Math.round(loadMs),
      meshes, triangles: Math.round(tris),
      materials: mats.size,
      transparentMaterials: trans,
      glass: [...mats.values()].filter(m => /GLASS/.test(m.name)),
      bbox: { min: b.min.toArray().map(v => +v.toFixed(3)), max: b.max.toArray().map(v => +v.toFixed(3)), size: size.map(v => +v.toFixed(3)) },
      groups: (() => { const g = []; scene.traverse(o => { if (o.isObject3D && o.children.length && o.name && !o.isMesh) g.push(o.name); }); return g.slice(0, 14); })()
    };
  }, b64);

  fs.mkdirSync(path.join(ROOT, 'docs', 'reports'), { recursive: true });
  fs.writeFileSync(path.join(ROOT, 'docs', 'reports', 'three-regress.json'), JSON.stringify({ glb: path.relative(ROOT, GLB).split(path.sep).join('/'), errs, res }, null, 1));
  fs.mkdirSync(path.join(ROOT, 'docs', 'renders'), { recursive: true });
  await page.screenshot({ path: path.join(ROOT, 'docs', 'renders', 'three_check.png') });
  console.log(JSON.stringify({ errs, res: { ...res, glass: res.glass.length } }, null, 1));
  await browser.close();
})().catch(e => { console.error('FAIL', e.message); process.exit(1); });
