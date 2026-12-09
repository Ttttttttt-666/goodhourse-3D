/* tools/embed-assets.js — 把 GLB 与语义表内嵌成可直接双击加载的 JS
 *
 * 目的：file:// 下浏览器禁止 XHR 读本地 .glb，导致 index.html 双击打不开模型。
 * 这里把二进制转 base64 写进一个普通 <script>，页面用 loader.parse() 解析，
 * 不产生第二次网络请求，也就不受同源限制。
 *
 * 用法：node tools/embed-assets.js
 * 产出：models/house_inline.js  （window.HV_GLB_B64 / window.HV_META）
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const GLB = path.join(ROOT, 'models', 'house_optimized.glb');
const META = path.join(ROOT, 'models', 'house_meta.json');
const OUT = path.join(ROOT, 'models', 'house_inline.js');

if (!fs.existsSync(GLB)) {
  console.error('缺少 ' + GLB + '，请先跑 tools/export-glb.js');
  process.exit(1);
}

const buf = fs.readFileSync(GLB);
const b64 = buf.toString('base64');
const meta = fs.existsSync(META) ? fs.readFileSync(META, 'utf8').trim() : 'null';

const head = '/* 由 tools/embed-assets.js 生成，请勿手改。\n' +
  '   源文件：models/house_optimized.glb (' + (buf.length / 1048576).toFixed(2) + ' MB) ' +
  '+ models/house_meta.json\n' +
  '   作用：让 index.html 在 file:// 下双击即可加载模型，无需本地服务器。 */\n';

const js = head +
  'window.HV_GLB_B64 = "' + b64 + '";\n' +
  'window.HV_META = ' + meta + ';\n';

fs.writeFileSync(OUT, js, 'utf8');
console.log(JSON.stringify({
  out: path.relative(ROOT, OUT).split(path.sep).join('/'),
  glbMB: +(buf.length / 1048576).toFixed(2),
  jsMB: +(fs.statSync(OUT).size / 1048576).toFixed(2),
  metaBytes: meta.length
}, null, 1));
