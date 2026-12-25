# 建模规范 · 博雅明悦校园模型工程

## 1. 单位与坐标

- 长度单位统一 **米（m）**；文档/展板需要毫米时写成 `1 m = 1000 mm` 或在导出时换算。
- 坐标右手系：X 东、Y 北、**-Y 为南（正面/校门）**、Z 向上；`z = 0` 为场地完成面。
- 体量坐标写「中心点 + 尺寸」，与脚本 `center=(x, y, z)`、`size=(X, Y, Z)` 一致。
- 沙盘 / 比赛作品需要定比例（如 1:500）时，在导出阶段整体缩放，不要在建模规格里改数：
  `python scripts/build_preview.py --stl-mm` 输出毫米；Blender 里对根空物体 `boya_campus` 缩放 `0.002` 即 1:500。

## 2. 图元种类（`mesh_backend.py`）

| kind | size 含义 | 备注 |
|---|---|---|
| `box` | (长X, 宽Y, 高Z) | 支持 `rot_z`（度，绕中心逆时针） |
| `cylinder` | (直径X, 直径Y, 高Z) | 竖直轴，`segments` 控制圆周分段（默认 24） |
| `cone` | (底径X, 底径Y, 高Z) | 底在 z−h/2，尖在 z+h/2；`segments=4` + `rot_z=45` 即正四棱锥 |
| `disc` | (直径X, 直径Y, 0) | 平面圆片，`normal` 取 `+Z/-Z/+X/-X/+Y/-Y` |
| `prism` | (脊长, 跨度, 高) | 双坡屋顶（三棱柱）；屋脊沿局部 X，`rot_z=90` 时沿 Y |

面的绕序由生成函数保证（逆时针 = 外法线）；不要在导出器里改绕序。

## 3. 命名规范

- `Part.name`：`<对象>_<构件>[_<方位/序号>]`，PascalCase + 下划线，英文唯一。
  例：`Teach_Primary_Win_S_F2_3`、`Science_Solar_1`、`Ball_Base_Home`。
- 方位缩写：S 南（-Y）、N 北（+Y）、W 西（-X）、E 东（+X）；楼层 `F1..Fn`（1 起）。
- `Part.group`（= Blender 集合名 `BY_<group>`）：`site / gate / teach / library / arts / science / gym / sport / life / admin / eco`。
- 材质键小写英文（`wall / trim / roof / glass / ...`），显示名写在 `MATERIALS[*]["label"]`。

## 4. 材质

- 每个材质一组 PBR 标量：`rgb`（0~1，线性）、`metallic`、`roughness`、`alpha`。
- 半透明材质（`alpha < 1`，如 `glass`、`water`）：OBJ 里写 `d`，Blender 里设 Alpha + 混合模式，glTF 自动为 BLEND。
- 新增材质只改 `MATERIALS` 一处；两个后端与 SVG/PNG 预览都会同步。
- 不引入版权不明的贴图素材；如需真实照片贴图，使用自制或已授权资源。

## 5. 导出与交付

| 文件 | 来源 | 单位 | 用途 |
|---|---|---|---|
| `models/boya_campus.obj` + `.mtl` | 纯 Python | m | 通用交换（SketchUp / Rhino / 3ds Max 等） |
| `models/boya_campus.stl` | 纯 Python | m（`--stl-mm` 为 mm） | 3D 打印 / 切片 / CAD 布尔 |
| `models/boya_campus.glb` | Blender | m | 网页三维展示（three.js / glTF 查看器） |
| `models/boya_campus.blend` | Blender | m | 继续编辑的工程文件 |
| `renders/preview.png` | 纯 Python 光栅器 | — | 等轴测预览（1400 × 900，2× 超采样） |
| `renders/blender_render.png` | Blender | — | 透视图渲染（1600 × 1000） |

导出前检查：`python scripts/boya_spec.py` 输出图元数、分组、包围盒；确认无 NaN、无负尺寸；
模型的整体尺寸与 `docs/site-plan.md` 一致。

## 6. 协作与版本管理

- **唯一数据源**是 `scripts/boya_spec.py`；不要在导出产物上直接手工改尺寸后不回写参数。
- 二进制文件（`.glb`、`.blend`、`.png`）已在 `.gitattributes` 标为 binary；`.blend1` 备份忽略。
- 若后续模型超过 ~50 MB，再启用 Git LFS（`git lfs track "*.blend" "*.glb"`），仓库目前未使用 LFS。
- 提交信息：`feat:` 新增分区/构件，`fix:` 几何修正，`docs:` 文档，`chore:` 导出物刷新。
- 每次提交前重跑 `python scripts/build_preview.py`，把渲染图和导出物一起提交，保证可复现。
