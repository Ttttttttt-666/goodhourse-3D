# Three.js → Blender 精修工作流：阶段报告

> 执行时间：2026-12-04 21:40–21:50
> 方案：A（Three.js 导出 GLB → Blender 导入）
> 约束遵守情况：`src/house.js` **零改动**；建筑尺寸、构件数量、对象层级全部沿用原工程。

---

## 一、结论摘要

| 阶段 | 状态 | 说明 |
|---|---|---|
| 一、MCP 接入 | ❌ **未接入** | WorkBuddy 会话内无 `mcp__blender__*` 工具；客户端 MCP 投影仍为 9 个固定服务，不含 blender |
| 二、导出准备 | ✅ **完成** | 新增 `export.html` + `src/export.js` + `tools/*`，导出两个 GLB，未改建模逻辑 |
| 三、导入 Blender | ⏸ **阻塞** | 无 MCP 工具，按约束不执行 Blender 侧任何操作 |
| 四、精修准备 | ⏸ **阻塞** | 同上；四向视图/对象清单待 MCP 可用后产出 |

本次**没有**通过直接 Socket 命令调用 Blender，也**没有**伪造任何 MCP 调用。所有 Blender 侧操作（0 项）均为空白。

---

## 二、第一阶段：MCP 接入核查

### 2.1 配置

`C:\Users\13750\.workbuddy\mcp.json`（21:44 复查，未变化）：

```json
{ "mcpServers": { "blender": {
    "command": "C:\\Users\\13750\\.local\\bin\\uvx.EXE",
    "args": ["mcp-for-blender"]
} } }
```

### 2.2 端口

| 项 | 实测 |
|---|---|
| 监听地址 | `127.0.0.1:9876` LISTENING（PID 16456 = blender.exe） |
| 桥接进程 | `mcp-for-blender.exe` PID 42992 / 23056 |
| 连接状态 | 9876 与 59452 之间 ESTABLISHED |

即 addon 与桥接均正常。

### 2.3 WorkBuddy 是否加载

| 检查 | 结果 |
|---|---|
| 工具检索 `mcp__blender__*` | 0 个 |
| 客户端 MCP 投影（21:37 pid 34896） | `ardot / netdrive / agent-mail / genie-baas / space-library / inspiration-community / miora / weixinpay / sheetagent` —— **无 blender** |
| 控制器生命周期日志 | 9 个 controller，无 `custom-mcp:blender` |
| 用户级 MCP 读取 | 重启后 `provider=user items=1`（配置已被读到，但未注册成连接器） |
| `connector-states.json` | `"connectors": {}` |

**判定：Blender 侧正常，WorkBuddy 侧未接入。当前会话无法调用 Blender MCP，第三、四阶段不具备执行条件。**

### 2.4 需要你做的（二选一）

1. 在输入框左下角 `+` → MCP（或「我的 MCP」）里找到 `blender` → 点「连接」，然后**新开一个对话**（本对话工具集在启动时固定）；
2. 若列表里始终没有该项，把同一段配置复制到 `%USERPROFILE%\.codebuddy\mcp.json` 后重启客户端。

---

## 三、第二阶段：Three.js 导出

### 3.1 新增文件（不改动原有建模代码）

| 文件 | 作用 |
|---|---|
| `export.html` | 导出专用页面，只加载 `three / materials / lib.props / house / GLTFExporter / export`，不加载 main、ui、themes |
| `src/export.js` | 调用同一个 `HV.buildHouse(scene)` 入口，统计 + 预处理 + 调 `GLTFExporter.parse()` |
| `lib/GLTFExporter.js` | three r147 官方导出器（UMD，本地化，与项目 r147 同版本） |
| `tools/export-glb.js` | 无头 Edge 跑 `export.html`，把 GLB 落盘 |
| `tools/verify-glb.js` | 用 `GLTFLoader` 把 GLB 读回 three，做尺寸/数量对照 |
| `tools/render-glb.js` | 把 GLB 重新渲染，肉眼校验贴图与几何 |
| `tools/vendor/GLTFLoader.js` | r147 UMD 加载器（仅校验用） |

`index.html`、`src/house.js`、`src/main.js` 等**一行未改**。

### 3.2 三项保真处理（都只在导出页内存中生效）

1. **石材世界坐标 UV 烘焙**
   原工程石材靠 `M.stone.onBeforeCompile` 注入 `vUv = 世界坐标 × 0.56`，glTF 无法携带着色器补丁；若不处理，每块 0–1 UV 会把 12 m 长的墙压成 2 个石块。
   导出时按主法线轴（XZ / ZY / XY）把世界坐标写进 UV，尺度取 `0.56 × 2 = 1.12`（与贴图 repeat 2 叠加后等效），并把贴图 repeat 归 1 → Blender 不开贴图变换即得到同样石缝密度。影响 103 个网格，共用 1 个 `stone` 材质。
2. **材质命名**：原工程材质全部没有 `name`。导出时先按 `HV.mat` 的键名反查（35 个命中，如 `stone / wood / glass / metal / stuccoWarm`），其余按颜色命名 `mat_<hex>_<n>`（137 个），保证 Blender 里可辨认、可批量替换。
3. **对象命名**：原有命名组保留（`F1 / F2 / ROOF / FACADE / STAIR / FURN1 / FURN2 / EXT`），裸露网格补 `材质名_序号`，共补 3949 个节点名，便于 Blender 大纲定位。

另外：`gExt` 里那块 **半径 46 m 的草地圆盘**默认剔除（它会把包围盒撑到 92×92，对精修无意义）。需要时传 `includeSite:false` 连场地一起去掉。

### 3.3 产出

| 文件 | 体积 | 内容 |
|---|---|---|
| `export/house.glb` | 5.3 MB | 建筑 + 场地（铺装、绿篱、树、围栏、入口台阶） |
| `export/house-building.glb` | 3.9 MB | **仅建筑**（去掉 EXT 场地） |

### 3.4 统计（导出端）

| 指标 | house.glb | house-building.glb |
|---|---:|---:|
| 网格 | 1739 | 1467 |
| 三角面 | 60 626 | 34 370 |
| 顶点 | — | — |
| 材质 | 69 | 64 |
| 命名组 | 241 | 186 |
| 灯具（KHR_lights_punctual） | 12 | 12 |

> 注：主程序 HUD 显示的 86k 三角面是 `renderer.info.render.triangles`，含阴影 pass 的重复计数；几何本身的三角面是 61k 量级，与 GLB 一致。

### 3.5 包围盒

| 口径 | min | max | size (X × Y × Z) |
|---|---|---|---|
| 建筑本体（不含场地） | (-7.110, -0.450, -5.125) | (6.525, 8.613, 5.220) | **13.635 × 9.063 × 10.345** |
| 含场地（house.glb） | (-13.000, -0.450, -6.184) | (13.061, 8.613, 17.110) | 26.000 × 9.063 × 23.173 |

坐标口径：原点在建筑平面中心，`y=0` 为一层完成面，室外地坪 `y=-0.45`，屋脊 `y=8.61`。

---

## 四、回读校验（GLB → three 重新加载）

| 校验项 | three 原场景 | 读回 GLB | 差值 |
|---|---:|---:|---:|
| 包围盒 X / Y / Z（house.glb） | 26.000 / 9.063 / 23.173 | 26.000 / 9.063 / 23.173 | **0 / 0 / 0** |
| 包围盒 X / Y / Z（building） | 13.635 / 9.063 / 10.345 | 13.635 / 9.063 / 10.345 | **0 / 0 / 0** |
| 网格数 | 1739 / 1467 | 1739 / 1467 | 0 |
| 材质数 | 69 / 64 | 69 / 64 | 0 |
| 三角面 | 60 626 / 34 370 | 同 | 0 |
| 未命名材质 | — | 0 | — |
| 加载报错 | — | 0 | — |

渲染校验：`docs/glb-export/glb-render.png`（把 GLB 重新读回 three 渲染），石材、瓦垄、木格栅、玻璃、家具贴图均完整。

---

## 五、第三、四阶段：阻塞

未执行任何 Blender 操作。等 MCP 工具在本会话可用后，按下面顺序做（一次做完，不再分批确认）：

1. 新建 `House_Refine` 场景（保留默认场景不动），导入 `export/house.glb`；
2. 用 `execute` 读取全部对象，输出：对象数 / 网格数 / 材质数 / 集合层级 / 整体包围盒；
3. 与本文第 3.5 节数值对照，误差 > 1 mm 即报告；
4. 生成四向正交视图（前/后/左/右）、四个外墙角放大、屋面节点放大、入口放大；
5. 导出对象清单 CSV（名称、所属集合、尺寸、材质）；
6. 保存 `House_Work.blend`，此时**不动几何**。

---

## 六、复现命令

```bash
# 1) 准备依赖（只需一次，装在项目外亦可）
npm i puppeteer-core@22

# 2) 导出（site = 含场地，building = 仅建筑）
node tools/export-glb.js export/house.glb site
node tools/export-glb.js export/house-building.glb building

# 3) 回读校验 / 渲染校验
node tools/verify-glb.js export/house.glb docs/glb-export/export-meta-site.json
node tools/render-glb.js  export/house.glb docs/glb-export/glb-render.png
```

---

## 七、已知限制

1. **石材 UV 是烘焙值**：Blender 里石缝密度与网页一致，但 UV 是硬写进顶点的，若后期想换石材分格，需要在 Blender 里重展（或改 `src/export.js` 的 `STONE_SCALE` 重导）。
2. **贴图为 Canvas 程序化生成**，导出为 PNG 内嵌（9 张图 / 111 个纹理引用），无外部依赖；分辨率上限 2048。
3. **12 个灯具**随模型导出（`KHR_lights_punctual`）。若只要纯几何，导入后删除 `Lights` 集合即可，或告诉我加一个 `includeLights:false` 开关。
4. **同名材质合并**：`M.emissive(...)` 这类调用每处新建材质，导出后是独立材质（如 `mat_111111_1`）。需要在 Blender 里统一时按颜色合并即可。
5. 本项目仍是纯程序化 Three.js，没有可编辑的 `.blend` 源文件；`.blend` 只能在第四阶段用 Blender 生成。
