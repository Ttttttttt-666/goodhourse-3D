# 渲染相机清单（16 台）

文件：`blender/house_rendering.blend` → 集合 `RENDER_SCENE/RENDER_CAMERAS`
相机参数：全画幅 36 mm 传感器，sRGB，clip 0.08–3000 m。

两点透视说明：室外机位 `level=True`，相机保持完全水平（仅偏航，不做俯仰），
保证建筑竖线垂直；室内机位按目标点做常规瞄准（自然俯仰）。目标点仅用于确定朝向，
水平室外机位的 target 高度不参与取景高度计算。

| 相机名 | 位置 (x, y, z) m | 瞄准点 (x, y, z) m | 焦距 | 是否水平 | 用途 |
|---|---|---|---|---|---|
| EXT_FRONT | (0.0, -28.0, 4.0) | (0.0, 0.0, 4.0) | 45 mm | 是 | 正面立面（主入口立面） |
| EXT_LEFT45 | (-19.0, -19.0, 4.2) | (0.0, 0.0, 4.2) | 38 mm | 是 | 左前 45° 三分之四视角 |
| EXT_RIGHT45 | (19.0, -19.0, 4.2) | (0.0, 0.0, 4.2) | 38 mm | 是 | 右前 45° 三分之四视角 |
| EXT_BACK | (0.0, 28.0, 3.9) | (0.0, 0.0, 3.9) | 55 mm | 是 | 背立面 |
| EXT_SIDE | (30.0, 1.0, 3.6) | (0.0, 1.0, 3.6) | 45 mm | 是 | 东侧立面 |
| EXT_ENTRY | (3.0, -12.4, 2.05) | (0.6, -4.55, 1.95) | 35 mm | 是 | 主入口近景（人眼高度） |
| EXT_COURTYARD | (0.5, -22.0, 1.9) | (-0.4, -4.0, 2.2) | 24 mm | 是 | 庭院/前院环境（人眼高度） |
| EXT_AERIAL | (13.0, -17.0, 17.5) | (0.5, 0.5, 2.0) | 40 mm | 否 | 鸟瞰（屋顶光伏与体量关系） |
| INT_LIVING | (-5.3, 1.2, 1.62) | (-2.8, -3.6, 1.1) | 20 mm | 否 | 一层客厅（朝电视墙/落地窗） |
| INT_DINING | (-2.05, 0.95, 1.55) | (-4.9, 2.9, 1.05) | 22 mm | 否 | 一层餐厅（餐桌+北向窗） |
| INT_KITCHEN | (2.85, 2.05, 1.55) | (5.4, 4.1, 0.95) | 17 mm | 否 | 一层厨房（橱柜+灶台+冰箱） |
| INT_BED1 | (3.45, -1.30, 1.55) | (5.15, -3.85, 1.02) | 18 mm | 否 | 一层卧室（床+落地窗） |
| INT_BATH1 | (2.75, 1.30, 1.60) | (5.0, -0.30, 1.0) | 15 mm | 否 | 一层卫生间（淋浴+洗手台） |
| INT_STUDY | (-5.35, 0.15, 5.15) | (-3.35, 3.55, 4.45) | 18 mm | 否 | 二层书房（书桌+书架） |
| INT_MASTER | (2.75, -0.85, 5.15) | (5.4, -2.0, 4.4) | 17 mm | 否 | 二层主卧（床+阳台落地窗） |
| INT_TERRACE | (5.55, -3.05, 5.35) | (2.1, -3.95, 4.5) | 18 mm | 否 | 二层阳台/露台（家具+栏板玻璃） |

## 机位与成图对应

| 编号 | 相机 | 环境 | 输出文件 |
|---|---|---|---|
| E01 | EXT_FRONT | 晴天 | exterior/01_front_daylight.png |
| E02 | EXT_LEFT45 | 晴天 | exterior/02_left45_daylight.png |
| E03 | EXT_RIGHT45 | 晴天 | exterior/03_right45_daylight.png |
| E04 | EXT_BACK | 晴天 | exterior/04_back_daylight.png |
| E05 | EXT_SIDE | 晴天 | exterior/05_side_daylight.png |
| E06 | EXT_ENTRY | 晴天 | exterior/06_entry_daylight.png |
| E07 | EXT_AERIAL | 晴天 | exterior/07_aerial_daylight.png |
| L01 | EXT_COURTYARD | 晴天 | landscape/01_courtyard_daylight.png |
| I09 | INT_LIVING | 晴天 | interior/09_living_daylight.png |
| I10 | INT_DINING | 晴天 | interior/10_dining_daylight.png |
| I11 | INT_KITCHEN | 晴天 | interior/11_kitchen_daylight.png |
| I12 | INT_BED1 | 晴天 | interior/12_bedroom_daylight.png |
| I13 | INT_BATH1 | 晴天 | interior/13_bathroom_daylight.png |
| I14 | INT_STUDY | 晴天 | interior/14_study_daylight.png |
| I15 | INT_MASTER | 晴天 | interior/15_master_daylight.png |
| I16 | INT_TERRACE | 晴天 | interior/16_terrace_daylight.png |
| C01 | EXT_FRONT | 阴天 | exterior/08_front_cloudy.png |
| C02 | EXT_LEFT45 | 阴天 | exterior/09_left45_cloudy.png |
| S01 | EXT_FRONT | 黄昏 | exterior/10_front_sunset.png |
| S02 | EXT_LEFT45 | 黄昏 | exterior/11_left45_sunset.png |
| S03 | INT_LIVING | 黄昏 | interior/17_living_sunset.png |
| S04 | EXT_COURTYARD | 黄昏 | landscape/02_courtyard_sunset.png |

## 构图复核（预览阶段实测）

- 所有室外水平机位的建筑竖线在画面中保持垂直，无仰拍倾斜。
- EXT_FRONT / LEFT45 / RIGHT45 / BACK / SIDE 均完整收入建筑（含檐口与地面基础）；
  焦距 35–55 mm，避免超广角透视夸张。
- EXT_ENTRY 为 35 mm、站立高度 2.05 m，门廊雨篷、双开门、双侧玻璃与踏步完整入画。
- EXT_COURTYARD 为 24 mm、站立高度 1.9 m，展示前院草坪、步道灯与前立面整体关系；
  经射线/包围盒核对，视线避开了 y≈-13 与 x≈±10 处乔木树冠。
- 室内机位均位于房间内部、避开家具实体，最近墙面距离 > 0.5 m，无穿墙。
