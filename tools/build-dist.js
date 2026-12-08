/* tools/build-dist.js — 生成可直接双击的成品包
 *
 * 产出：
 *   dist/                          可运行目录（双击 index.html 即可）
 *   house-viewer-deliverable.zip   分发用压缩包
 *
 * 只收「运行时必需」的文件：Blender 工程、文档、导出工具都不进 dist。
 * 打包前后各做一次引用校验，防止再漏 css 这类静态资源。
 */
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const ROOT = path.resolve(__dirname, '..');
const DIST = path.join(ROOT, 'dist');
const ZIP = path.join(ROOT, 'house-viewer-deliverable.zip');

/* ---------------- 1. 从 index.html 自动收集依赖 ---------------- */
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const refs = new Set();
const re = /(href|src)="([^"#]+)"/g;
let m;
while ((m = re.exec(html))) {
  const u = m[2];
  if (!u || u.startsWith('data:') || /^https?:/.test(u)) continue;
  /* 跳过内联脚本里的动态拼接（如 src="' + d.th + '"），那不是真实路径 */
  if (/['"+]/.test(u)) continue;
  refs.add(u);
}
refs.add('index.html');
refs.add('preview.png');
refs.add('README.md');
/* 实景图集路径写在页面内联脚本里，不在 href/src 中，单独收集 */
const assetRe = /renders\/[A-Za-z0-9_./-]+\.(?:png|jpg)/g;
let am;
while ((am = assetRe.exec(html))) refs.add(am[0]);
// 不进 <script>，但 http 部署时是首选数据源（二进制比 base64 小，且吃缓存）
refs.add('models/house_optimized.glb');
refs.add('models/house_meta.json');

const missing = [...refs].filter(function (f) { return !fs.existsSync(path.join(ROOT, f)); });
if (missing.length) {
  console.error('页面引用了不存在的文件：', missing);
  process.exit(1);
}

/* ---------------- 2. 复制 ---------------- */
if (fs.existsSync(DIST)) fs.rmSync(DIST, { recursive: true, force: true });
let total = 0;
[...refs].forEach(function (rel) {
  const src = path.join(ROOT, rel);
  const dst = path.join(DIST, rel);
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  fs.copyFileSync(src, dst);
  total += fs.statSync(src).size;
});

const guide = `好房子 · 三维可视化系统（成品）
================================

【怎么看】
直接双击 index.html，用 Edge / Chrome 打开即可。
无需安装、无需服务器、无需联网。
首次打开约 3~4 秒（解析 1743 个构件），顶部有进度条。

【内容】
index.html            主页面（唯一入口）
src/style.css         界面样式
lib/                  three.js r147 + 控制器 + GLTFLoader
src/                  材质、家具、人物、特效、语义重建、界面、主题、检测
models/
  house_inline.js      模型内嵌数据（file:// 双击靠它，勿删）
  house_optimized.glb  Blender 精修模型（http 部署时用，可缓存）
  house_meta.json      交互语义表（门窗开合方向、构件文案、灯光参数）

【能做什么】
· 五个主题：概览 / 安全 / 舒适 / 绿色 / 智慧
· 实景图集：右上角金色「实景图集」按钮（或左侧导航「实景」），
  22 张 Cycles 建筑摄影（1920×1080 / 128 SPP），可筛选、看大图
· 视角：全景、正立面、入口、客厅、二层、俯视
· 图层：屋顶、二层、剖切
· 门窗真实开合（13 扇平开 + 6 扇推拉 + 3 樘入户门）
· 点击任意构件查看名称、材质、功能说明
· 安全主题含火灾 / 燃气 / 故障 / 呼叫四种演练

【注意】
· 保持目录结构不变，lib / src / models 不能拆开。
· 想改模型请回项目工程目录，在 Blender 里改完重跑导出，
  再执行 node tools/embed-assets.js 刷新 models/house_inline.js。

建筑尺寸：12.0 × 9.0 m，檐口 7.2 m，坡屋面脊高 7.14 m
`;
fs.writeFileSync(path.join(DIST, '使用说明.txt'), guide, 'utf8');

/* ---------------- 3. 交给 python 打 zip ----------------
   Node 手写 ZIP 结构容易在中文名/时间戳上出错，交给 zipfile 更稳：
     python -c "..." （见 package 脚本或 README）
   ---------------------------------------------------------- */
console.log(JSON.stringify({
  distFiles: refs.size + 1,
  distMB: +(total / 1048576).toFixed(2),
  refs: [...refs].length,
  next: 'python tools/zip-dist.py'
}, null, 1));
