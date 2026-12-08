# 渲染设置记录（Cycles / Blender 5.3）

工作文件：`blender/house_rendering.blend`（在原始精修模型基础上另存的渲染工作副本；
全部原始模型、材质、命名保留，仅新增 RENDER_SCENE 渲染装备）。

## 1. 渲染引擎与设备

| 项目 | 设置 |
|---|---|
| 引擎 | Cycles |
| 设备 | GPU（OptiX），NVIDIA GeForce RTX 4050 Laptop GPU 6 GB |
| 备用 | CPU（AMD Ryzen 7 8845H），在 GPU 不可用时使用 |
| 采样 | 最终 128 采样上限 + 自适应采样（阈值 0.02） |
| 降噪 | OpenImageDenoise（RGB + Albedo + Normal，Prefilter=Accurate） |
| 光线反弹 | 总 8；漫反射 4；光泽 4；透射 8；透明 8；体积 0 |
| 焦散 | 反射/折射焦散关闭（避免玻璃噪点） |
| Light Tree | 开启 |
| 分辨率 | 最终 1920 × 1080（100%），PNG RGB 8-bit，压缩 15 |
| 预览 | 1280 × 720，24 采样，自适应阈值 0.06，同款 OIDN |

GPU 验证：`renders/preview/gpu_test.png`（OptiX，320×180/8 采样，5.9 s 成功）；
正式批量日志 `renders/render_log.jsonl` 中每条记录 `device` 均为 `GPU OptiX`。
由于 OptiX 可用且未出现显存不足，未触发 CPU 回退。

## 2. 色彩管理

- View Transform：**AgX**，Look：None，Gamma 1.0，显示设备 sRGB。
- 曝光按环境设置：晴天 +0.45 EV，阴天 +0.35 EV，黄昏 0.0 EV。
- 合成器（`RENDER_COMPOSITOR`）：
  - Glare：Fog Glow，Quality=High，Threshold=1.2，Size=0.6，Strength=0.12（轻微高光柔化）；
  - Bright/Contrast：Brightness 0，Contrast +4（轻度对比修正）。
  - 不做锐化、不做强泛光、不提高饱和度，避免不自然颜色。

## 3. 环境与天光

HDRI 均为 Poly Haven 的 CC0 资源（2K Radiance `.hdr`，存放于 `assets/hdri/`），
通过 World 节点 TexCoord(Generated) → Mapping → Environment Texture → Background 接入，
**真实参与照明与反射**；同时叠加太阳光（SUN_KEY）和天空补光（SUN_FILL）。

| 环境 | HDRI 文件（Poly Haven ID） | 强度 | 曝光 | SUN_KEY 能量/角度/色温 | SUN_FILL |
|---|---|---|---|---|---|
| 晴天 day | kloofendal_43d_clear_puresky_2k.hdr | 1.25 | +0.45 | 4.0 W/m²，1.2°，(1.0, 0.95, 0.88) | 1.1 W/m²，25°，冷色 (0.82, 0.90, 1.0) |
| 阴天 cloudy | kloofendal_overcast_puresky_2k.hdr | 1.5 | +0.35 | 0.8 W/m²，35°，(0.90, 0.95, 1.0) | 0.45 W/m²，45° |
| 黄昏 sunset | kiara_8_sunset_2k.hdr | 1.1 | 0.0 | 2.6 W/m²，1.0°，暖色 (1.0, 0.55, 0.28) | 0.22 W/m²，45°，冷色 (0.55, 0.65, 1.0) |

太阳方向（世界坐标，由方向向量 `to_track_quat("-Z","Y")` 定向）：

- 晴天：东南偏南低角度入射（方位约南偏东，仰角约 35°），保证正立面与西侧墙受光；
- 阴天：较高、较软（35° 光源角）的弱太阳，主光由 HDRI 提供；
- 黄昏：西侧低角度暖光（仰角约 10°），窗前形成低角度长阴影。

## 4. 室内灯光与室外点景灯

室内为天花板面积光，按房间基准功率配置（单位 W）：

| 编号 | 房间 | 基准功率 |
|---|---|---|
| L_living | 客厅 | 220 |
| L_dining | 餐厅 | 180 |
| L_kitchen | 厨房 | 170 |
| L_bed1 | 一层卧室 | 170 |
| L_bed2 | 二层卧室（主卧） | 150 |
| L_bath1 / L_bath2 | 两层卫生间 | 90 |
| L_study | 书房 | 160 |
| L_master | 二层主卧 | 170 |
| L_corr | 走廊 | 80 |
| L_entry | 门厅 | 60 |

灯光配置档：

| 档位 | 面积光倍率 | 色调 | 灯泡自发光 | 室外点景灯 |
|---|---|---|---|---|
| day_ext | 0.18 | (1.0, 0.97, 0.93) | 0 | 关 |
| day_int | 1.00 | (1.0, 0.95, 0.89) | 0.35 | 关 |
| cloudy_ext | 0.30 | (0.95, 0.97, 1.0) | 0.2 | 关 |
| sunset_ext | 1.00 | (1.0, 0.62, 0.35) | 4.0 | 开 |
| sunset_int | 1.00 | (1.0, 0.62, 0.35) | 4.0 | 开 |

室外点景灯（仅黄昏开启）：入口雨篷两侧洗墙灯 EXT_WASH_L/R（22 W）、
步道地灯 EXT_PATH_01–04（7 W）、露台壁灯 EXT_T_SCONCE（18 W）。
黄昏机位中窗户内外亮度关系：室内暖光透过玻璃可见，室外冷蓝环境光形成冷暖对比。

## 5. 材质与玻璃

- 玻璃：Principled BSDF，Transmission=1.0，Thin Wall=True，IOR 1.45，Alpha=1.0，
  保证透明阴影与真实透过率；磨砂淋浴玻璃 Transmission 0.9、Roughness 0.42、
  中性灰白基色（0.86, 0.89, 0.89），消除偏绿。
- 镜面：Metallic=1.0，Roughness=0.02。
- 草地：程序化 Noise（对象坐标）→ ColorRamp 深浅草绿 + 凹凸，替代纯色平面。
- 墙面（米白涂料）、文化石、木格栅、木门、金属框、家具木、布艺沙发、床品、地板、
  瓷砖、树叶均复核 Base Color / Roughness / Normal / Metallic / 透明度，
  并按需补充凹凸与 UV 比例，避免纹理拉伸与方向错误。

## 6. 批量渲染与可复现命令

```bash
# 场景装备（集合、相机、世界、材质、合成器、Cycles、GPU）——幂等
"D:/blender/blender.exe" -b blender/house_rendering.blend -P tools/render/setup_scene.py

# 预览（1280×720 / 24 spp）
"D:/blender/blender.exe" -b blender/house_rendering.blend -P tools/render/render_batch.py -- preview all

# 正式（1920×1080 / 128 spp / OIDN）
"D:/blender/blender.exe" -b blender/house_rendering.blend -P tools/render/render_batch.py -- final all
```

- 机位/环境映射：`tools/render/render_batch.py` 的 `SHOTS` 表。
- 环境/灯光/相机参数：`tools/render/render_lib.py` 的 `ENVS`、`LIGHT_PROFILES`、`CAMERAS`。
- 每次实际渲染（含采样、分辨率、曝光、耗时、字节数、设备）写入
  `renders/render_log.jsonl`。
- `.blend` 内文本块 `RENDER_SETTINGS` 存有同样的关键设置副本。
