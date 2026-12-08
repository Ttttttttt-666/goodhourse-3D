# 住宅建筑 Blender 精修与交付报告

> 执行：2026-12-04 21:48–22:15 · Blender 5.3.0 · MCP `mcp-for-blender`
> 场景：`House_Refine`（默认 `Scene` 保留未动）· 根节点 `House`
> 原始资产：`blender/house_original.blend`、`models/house_original.glb`（均未覆盖）

---

## 结论速览

| 阶段 | 状态 | 关键结果 |
|---|---|---|
| A 材质体系 | ✅ 已完成并验证 | 71 → **43** 个材质，34 个自动名 **全部消除**，LED 30→4，玻璃 4 类统一 |
| B 几何精修 | ✅ 已完成并验证 | 1076 个对象加**非破坏性**倒角，包围盒 **0 变化** |
| C 建筑表现 | ✅ 已完成 | 8 相机 + 日/夜两套灯光，**8 张**成品图 |
| D 拆模出图 | ⚠️ 已完成，有表达限制 | 1F/2F 剖切平面、屋顶平面、A-A 剖面、对象/材质清单；**内隔墙以细线表达、无尺寸标注** |
| E 质量验收 | ✅ 已完成 | 真非流形 0 / 线框 0 / 退化面 0；尺寸与标高全部未变 |
| Three.js 集成 | ✅ 已完成并验证 | `house_optimized.glb` 读回 1739 网格 / 41 材质 / 尺寸一致 / 0 报错 |

---

## 阶段 A：材质体系

### A1 清理与合并

| 项目 | 处理前 | 处理后 |
|---|---:|---:|
| 材质总数 | 71 | **43**（含渲染垫板 1） |
| 自动命名（`mat_xxxxxx_n`） | 34 | **0** |
| 发光材质 | 30 | **4** |
| 红色安全设备材质 | 4 | 1 |

发光材质按色相归并（不再是一处灯带一个材质）：

| 名称 | 合并前 | 用途 |
|---|---:|---|
| `MAT_LED_WARM` | 9 | 灯带、筒灯、檐下洗墙 |
| `MAT_LED_COOL` | 1 | 冷白工作照明 |
| `MAT_LED_CYAN` | 2 | 摄像头 / 状态指示 |
| `MAT_SCREEN_DARK` | 1 | 熄屏、黑色面板 |

> 说明：目标原为 5–8 个。实际收到 4 个，因为 `mat_111111_*` 的 13 组发光色按色相只有 4 类可用区分；再拆会产生"同色不同名"的假分类，故按色相收口。

### A2 玻璃

| 材质 | Base | Alpha | Rough | IOR | 用途 |
|---|---|---:|---:|---:|---|
| `MAT_GLASS_CLEAR` | 0.80/0.90/0.94 | 0.10 | 0.02 | 1.45 | 外窗 |
| `MAT_GLASS_RAIL` | 0.78/0.88/0.90 | 0.12 | 0.03 | 1.45 | 阳台栏板 |
| `MAT_GLASS_TINT` | 0.42/0.56/0.60 | 0.34 | 0.04 | 1.50 | 有色隔断 |
| `MAT_GLASS_FROST` | 0.90/0.94/0.93 | 0.58 | 0.55 | 1.45 | 磨砂 |

**没有用 Transmission**，而是走 Alpha Blend。原因与验证：

- glTF 的 Transmission 会导出成 `KHR_materials_transmission`，three.js 需要 `MeshPhysicalMaterial` 并有额外透射 pass，1739 个网格的资产里代价高、且 EEVEE 下依赖屏幕空间折射容易发白；
- Alpha 在 EEVEE、glTF、three.js 三端语义一致。已用 three.js 实测读回：`MAT_GLASS_CLEAR opacity=0.10`、`RAIL=0.12`、`FROST=0.58`、`TINT=0.34`，与 Blender 完全一致，渲染中可透视室内（见 `docs/renders/three_check.png`）。

### A3 石材 / 木材 / 金属

| 材质 | Roughness | Specular |
|---|---:|---:|
| `MAT_STONE_DARK` | 0.88 | 0.35 |
| `MAT_WALL_IVORY` / `MAT_WALL_WARM` | 0.86 / 0.84 | 0.35 |
| `MAT_WOOD_NATURAL` | 0.55 | 0.45 |
| `MAT_WOOD_FLOOR` | 0.42 | 0.50 |
| `MAT_WOOD_PLAIN` / `MAT_WOOD_DARK` | 0.52 / 0.58 | 0.45 |
| `MAT_METAL_DARK` / `LIGHT` | 0.34 / 0.30 | — |
| `MAT_ROOF_TILE` | 0.62 | 0.40 |

石材沿用导出时烘焙的世界坐标 UV，砌缝跨面连续（转角处不出现压缩条纹），在 Blender 渲染中已复核。

> **未加 Bump / 法线贴图**：glTF 只认带切线的 Normal Map，Bump 节点无法导出，加了会造成 Blender 与 three.js 不一致。按要求"以三端一致性优先"处理。

### A4 材质库

`materials/material_library.blend` — 42 个材质（fake user 已开），命名规范：

```
MAT_WALL_IVORY / MAT_WALL_WARM / MAT_WALL_INTERIOR
MAT_STONE_DARK / MAT_CONCRETE / MAT_SLAB / MAT_PAVE
MAT_WOOD_NATURAL / MAT_WOOD_DARK / MAT_WOOD_PLAIN / MAT_WOOD_FLOOR
MAT_GLASS_CLEAR / _RAIL / _TINT / _FROST
MAT_METAL_DARK / _LIGHT / _GREY / _SCREEN
MAT_ROOF_TILE / MAT_ROOF_DECK / MAT_PV_PANEL / MAT_PV_FRAME
MAT_TILE_FLOOR / MAT_TILE_BATH / MAT_CERAMIC / MAT_WHITE
MAT_FABRIC_01..03 / MAT_LEATHER / MAT_RUG
MAT_PLANT_A..C / MAT_TRUNK
MAT_LED_WARM / _COOL / _CYAN / MAT_SCREEN_DARK / MAT_ACCENT_RED
```

---

## 阶段 B：几何精修

| 类别 | 对象数 | 倒角宽度 | 段数 |
|---|---:|---:|---:|
| 墙体 / 石材 / 混凝土 | 366 | 6.0 mm | 2 |
| 金属框 / 型材 | 499 | 3.5 mm | 2 |
| 木材 / 屋面板 | 211 | 3.0 mm | 1 |
| **合计** | **1076** | — | — |

- 全部为 **Bevel Modifier**（非破坏性），`limit_method=ANGLE 30°`、`use_clamp_overlap`、`miter_outer=ARC`；
- 未对玻璃、植物、软装做倒角（无硬边收益，且有自交风险）；
- **导出时才 apply**，`.blend` 里仍可逐对象调参；
- 三角面：60 626 → **69 592**（+14.8%，来自倒角细分）；
- **包围盒 26.000 × 23.173 × 9.063 完全不变**，Z 范围 −0.450 ~ 8.613 不变。

未做的（按"不改变原始设计"约束主动放弃）：窗框截面替换、窗台加建、瓦型替换、栏杆立柱加密——这些都会改变现有构件形态或位置，属于设计变更而非精修。

---

## 阶段 C：建筑表现

### C1 灯光（集合 `LIGHTING`）

| 子集合 | 数量 | 内容 |
|---|---:|---|
| `LIGHT_DAY` | 3 | KEY / FILL / RIM 三盏太阳灯 |
| `LIGHT_NIGHT` | 4 | 檐下、入口、露台、庭院的暖光面光 |
| `LIGHT_INTERIOR` | 13 | 原 GLB 导入的室内点光（全部 `use_shadow=True`，避免穿墙漏光） |

日景世界用 Sky Texture（Multiple Scattering，太阳高度 0.85 rad）；夜景世界 `WORLD_NIGHT` 深蓝。切换靠集合 `hide_render` 与世界替换，**没有删除任何原始灯**。

> 过程中修掉一个真实问题：早期四视图留下的 `RIG_SUN`（13.3 W）没归入日景组，导致第一版"夜景"被它照成白天。归组后夜景才正确。

### C2 相机

`CAM_FRONT / CAM_BACK / CAM_LEFT / CAM_RIGHT / CAM_CORNER / CAM_AERIAL / CAM_NIGHT / CAM_ENTRANCE`，均为透视机位，立面四机统一 `lens=45`、距 28 m、目标高度 4.15 m，保证四图可横向对比且不裁切（建筑最大高 9.06 m，视野覆盖 14.9 m）。

### C3 成品图（`docs/renders/`）

| 文件 | 内容 | 渲染 |
|---|---|---|
| `01_front_day.png` | 正立面日景 | EEVEE / 1500×1000 / AgX |
| `02_back_day.png` | 背立面日景 | 同上 |
| `03_left_day.png` | 左侧（西）立面 | 同上 |
| `04_right_day.png` | 右侧（东）立面 | 同上 |
| `05_corner_45.png` | 45° 整体效果 | 同上 |
| `06_roof_aerial.png` | 屋顶鸟瞰 | 同上 |
| `07_entrance.png` | 入口局部 | 同上 |
| `08_night.png` | 夜景 | 同上（替换世界 + 夜间灯组） |

### C4 环境

`LANDSCAPE` 集合：40×40 m 草地垫板（`MAT_GROUND_GRASS`）；原有铺装、绿篱、树木仍在 `EXT` 内未动。立面出图时临时隐藏植被（313 个）避免遮挡主体，其余图保留。

---

## 阶段 D：拆模与出图（`docs/floorplans/`）

| 文件 | 方式 |
|---|---|
| `01_plan_1F.png` | 水平剖切 z=+1.35，`bisect_plane(clear_outer)` + `holes_fill` 封口，正交俯视 |
| `02_plan_2F.png` | 水平剖切 z=+4.95，同上 |
| `03_plan_roof.png` | 屋顶层俯视（不剖） |
| `04_section_AA.png` | 垂直剖切 y=−1.10（穿入口、楼梯、起居），正交正视 |

- 剖切在**内存副本**上做（`TMP_CUT` 集合），原始 `House` 未被修改，出图后即时删除；
- 剖切高度 1.35 / 4.95 为住宅常规值（完成面以上 1.35 m），**不是图纸指定值**，如需按图调整请给标高；
- 平面图配色：墙体深灰 poché（视口色 0.16）、楼地面浅色、玻璃半透明。

**限制（如实标注）**：
1. 内隔墙厚 0.12 m，在 1800 px 图幅上仅约 11 px，**呈细线而非粗黑 poché**；
2. **无尺寸标注**：项目无图纸标注数据，未编造，标高与轴网尺寸见本报告与 `object-list.csv`；
3. 平面为"结构 + 家具"表达，未做房间名、门扇开启弧线等制图符号。

---

## 阶段 E：质量验收

### 几何

| 检查项 | 结果 |
|---|---|
| 真非流形边（>2 面共边） | **0** |
| 线框边（无面） | **0** |
| 退化面（面积 <1e-9） | **0** |
| 边界边 | 54 462（墙体/玻璃为开口薄壳，属正常） |
| 对象数 | 1993（1739 网格 + 242 空物体 + 12 灯） |
| 包围盒 | 26.000 × 23.173 × 9.063（与导入前一致） |
| Z 范围 | −0.450 ~ 8.613（一层完成面 0，二层 3.6） |
| 重复对象 | 0（临时剖切对象已删除，`House` 网格数回到 1739） |

### 材质

| 检查项 | 结果 |
|---|---|
| 丢失材质 | 0（1739 个网格全部有材质槽） |
| 未命名材质 | 0 |
| 玻璃透明度 | 4 类，均在 three.js 读回一致 |
| 纹理 | 9 张贴图全部内嵌 |

### 渲染

日景/夜景/局部均已完成；玻璃可透视，阴影方向一致（日景单太阳 + 双补光），夜景无穿墙漏光（室内灯已开 shadow）。

---

## Three.js 集成回归

`models/house_optimized.glb` → `tools/regress-three.js`（无头 Edge + GLTFLoader）：

| 项 | 原始 `house.glb` | 优化后 `house_optimized.glb` |
|---|---:|---:|
| 网格 | 1739 | **1739** |
| 材质 | 69 | **41** |
| 三角面 | 60 626 | 69 592（倒角 +14.8%） |
| 包围盒 X/Y/Z | 26.000 / 9.063 / 23.173 | **26.000 / 9.063 / 23.173** |
| 加载耗时 | — | 76 ms |
| 报错 | 0 | **0** |
| 玻璃 alpha | 0.22 / 0.22 | 0.10 / 0.12（更透，符合预期） |

渲染对照：`docs/renders/three_check.png`（优化后）与 `preview.png`（原工程）建筑轮廓、材质分区、屋面构造一致；倒角在边缘产生细高光，无 Z-Fighting。

> 说明：`src/house.js` 等 Three.js 源码**未改动**。GLB 作为独立资产交付，原程序化建模链路保持可运行。

---

## 文件清单

```
blender/
  house_original.blend     原始导入快照（未动）
  house_work.blend         首次整理（材质清理前）
  house_working.blend      材质 + 倒角中间版
  house_optimized.blend    最终工程（含灯光/相机/集合体系）
models/
  house_original.glb       原始 GLB（5.3 MB）
  house_optimized.glb      优化 GLB（5.5 MB）
materials/
  material_library.blend   42 个可复用材质
docs/
  renders/                 8 张成品图 + three_check.png
  floorplans/              1F/2F/屋顶/剖面
  reports/                 本报告、materials.json、object-list.csv、three-regress.json
  blender/                 导入阶段四向图（历史）
```

---

## 未完成 / 待确认

| 项 | 原因 | 建议 |
|---|---|---|
| 平面图尺寸标注 | 项目无标注数据 | 提供轴网/开间尺寸后可加 |
| 内隔墙 poché 加粗 | 0.12 m 墙在 A3 图幅下过细 | 可改用 1:50 局部平面，或加 2D 加粗线 |
| 窗台、窗框截面细化 | 会改变现有构件形态 | 需确认是否允许"增加细节构件" |
| 屋面瓦型替换 | 会改动屋顶轮廓观感 | 需确认瓦型规格 |
| Cycles 终渲 | EEVEE 已满足当前交付 | 需要 4K 出图时可切 Cycles + 降噪 |
| 玻璃 Transmission 物理版 | 与 three.js 兼容性冲突 | 若只做 Blender 出图，可另存一版 |

---

## 复现

```bash
# 重新导出（Blender 内）
bpy.ops.export_scene.gltf(filepath='models/house_optimized.glb', export_format='GLB',
                          use_selection=True, export_apply=True, export_yup=True)

# Three.js 回归
node tools/regress-three.js
```
