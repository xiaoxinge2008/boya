# 北京博雅明悦学校 · 校园网站与 3D 模型工程（boya）

本仓库包含两部分：

1. **学校官方网站（静态站点）**——内容底稿取自 91选校平台「北京博雅明悦全日制学校」公开页面：
   首页 `index.html`、学校简介 `about.html`、课程中心 `courses.html`（初中部 / 高中部招生简章、课程标准与收费）、
   师资团队 `teachers.html`（5 位教师）、学校相册 `gallery.html`（11 张，含灯箱）、招生问答 `qa.html`；
   校区地址信息作为固定信息块展示在每个频道页面最底部（`#campus-address`）。站点支持语言下拉切换：中文 / English / Español / Português / 日本語 / 한국어 / العربية / हिन्दी / Монгол / עברית。纯 HTML/CSS/JS，无构建步骤；可直接用 GitHub Pages 发布（main 分支根目录）。
   页面与内容来源对照见 [`docs/website-content-map.md`](docs/website-content-map.md)。

2. **3D 校园模型工程**——用一份参数化规格（`scripts/boya_spec.py`）驱动两个后端：

- **纯 Python 后端**（零依赖）：`OBJ + MTL`、`STL`、`PNG 等轴测预览`
- **Blender 后端**：`.blend` 工程、`.glb`（glTF 2.0）、渲染图

![校园等轴测预览](renders/preview.png)

> 预览由 `scripts/raster.py` 的软件光栅器（z-buffer）直接渲染，不需要 Blender。

---

## 1. 内容依据

结构分区参考「91选校 · 北京博雅明悦全日制学校」介绍页面：

- 主页 <https://www.91xuanxiao.cn/edu/bjbymxx.html>
- 简介 <https://www.91xuanxiao.cn/edu/bjbymxx-jianjie.html>
- 校区地址 <https://www.91xuanxiao.cn/edu/bjbymxx-addr.html>

页面要点 → 建模落位：

| 页面要点 | 模型中的落位 |
|---|---|
| 小而美的国际化学校；小学 / 初中 / 高中三学部 | `teach` 教学综合楼三翼（西=小学部，中=初中部，东=高中部），3 层低层体量 |
| 文化传承；主题国文课程、中国文化经典 | `library` 国文馆·图书馆：中轴北端、重檐坡顶（下檐 + 上层 + 上檐 + 脊饰） |
| 国际视野；跨国交流、网络课程 | 校园主轴：校门 → 入口广场 → 主校道 → 三翼教学楼 → 图书馆，广场兼作交流/集散空间 |
| 审辨思维 | `teach` 二层连廊（三翼之间的研讨/交流节点，玻璃通廊） |
| 原始创新；科学与思维课程 | `science` 科学与创新中心：3 层平屋面 + 2 排太阳能板 + 玻璃采光顶 |
| 多元艺术课程、双语音乐、艺术留学作品集 | `arts` 艺术中心：2 层坡屋顶 + 音乐厅采光顶 |
| 特色运动课程——棒球 | `sport` 棒球场（45° 菱形内野 13 m、投手丘、4 垒位、本垒挡网、边线 30 m）+ `gym` 体育馆 |
| 生活与实践课程；回归生活 | `life` 生活实践馆：2 层 + 屋顶花园 |
| 精英师资团队、教师自我进化 | `admin` 行政 / 教师发展中心 |
| 生态文明校园；回归生态 | `eco` 雨水花园（水面 φ18 m + 木栈桥 + 景石）、屋顶花园、太阳能屋面、场地绿化 |

**说明**：以上分区、面积、层数、坐标均为**建模假设**（便于教学演示与方案推敲），不是校园实测数据；页面内容仅用于确定结构组成。涉及学校对外信息请以学校官方发布为准。

---

## 2. 目录结构

```
boya/
├─ README.md                   本文件
├─ .gitignore / .gitattributes
├─ docs/
│  ├─ site-plan.md             总平面说明：分区坐标与尺寸表
│  └─ modeling-conventions.md  建模规范：单位、命名、材质、导出、协作
├─ scripts/
│  ├─ boya_spec.py             ★ 参数化规格（唯一数据源，改这里）
│  ├─ mesh_backend.py          图元 → 网格（box / cylinder / cone / disc / prism）
│  ├─ exporters.py             OBJ(+MTL) / STL 导出
│  ├─ raster.py                软件光栅器（PNG 预览，z-buffer + 2× 超采样）
│  ├─ build_preview.py         纯 Python 入口：导出 OBJ/STL/PNG
│  └─ build_blender.py         Blender 入口：生成 .blend / .glb / 渲染图
├─ models/
│  ├─ boya_campus.obj / .mtl   网格 + 材质库（单位：米）
│  ├─ boya_campus.stl          ASCII STL（默认米，可用 --stl-mm 输出毫米）
│  └─ (由 Blender 生成) boya_campus.blend / boya_campus.glb
└─ renders/
   └─ preview.png              等轴测预览图
```

---

## 3. 快速开始

### 3.1 纯 Python 后端（无需安装任何依赖）

```bash
# 在仓库根目录
python scripts/build_preview.py                # 生成 OBJ/MTL + STL + PNG 预览（约 5~15 s）
python scripts/build_preview.py --stl-mm       # STL 以毫米输出（×1000），适合切片/CAD 软件
python scripts/build_preview.py --no-obj --no-stl   # 只重出预览图
python scripts/build_preview.py --ss 1 --width 1000 --height 640  # 更快的小图
```

环境要求：Python ≥ 3.9（只用标准库）。

检查规格本身（图元数量 / 分组 / 包围盒）：

```bash
python scripts/boya_spec.py
```

### 3.2 Blender 后端（本机已装 Blender 时）

```bash
blender --background --python scripts/build_blender.py
blender --background --python scripts/build_blender.py -- --no-render
blender --background --python scripts/build_blender.py -- --outdir "D:/boya/models" --name boya_campus
```

生成 `models/boya_campus.glb`、`models/boya_campus.blend` 与 `renders/blender_render.png`。
脚本按 Blender 3.6 LTS ~ 4.x 的通用 API 编写（Principled BSDF 通用输入名；渲染引擎依次尝试
`BLENDER_EEVEE_NEXT` → `BLENDER_EEVEE` → `CYCLES`）。如果某台机器上 EEVEE 在无界面模式下不可用，
会自动回退；也可直接打开 `.blend` 在图形界面里渲染。

---

## 4. 校园分区总览（按网站内容）

| group | 分区 | 体量 / 尺寸（m） | 建模要点 |
|---|---|---|---|
| `site` | 场地与轴线 | 用地 160 × 100；广场 24 × 14；主校道宽 6；旗杆高 12.5 | 南校门起的中轴序列：校门 → 广场（升旗）→ 校道 → 教学楼 → 图书馆 |
| `gate` | 校门区 | 门柱 1.1 × 1.1 × 4.4；校名墙 7.0 × 0.8 × 2.4；门卫室 4.6 × 4.0 × 3.0 | 门楣横梁 + 门柱压顶 |
| `teach` | 教学综合楼（三翼） | 单翼 11 × 24，3 层 × 层高 3.9 = 11.7，双坡屋顶 2.4；连廊 4 × 6 | 西=小学部、中=初中部、东=高中部；每翼南端入口雨棚；二层玻璃连廊 |
| `library` | 国文馆·图书馆 | 20 × 14，2 层 × 4.5，重檐（下檐 22.4 × 16.4 × 1.8 + 上层 + 上檐 + 脊饰） | 中轴北端收头，重檐坡顶呼应文化传承 |
| `arts` | 艺术中心 | 16 × 14，2 层 × 4.2，坡屋顶 2.6 + 采光顶 | 音乐厅天窗（四棱锥玻璃） |
| `science` | 科学与创新中心 | 16 × 16，3 层 × 4.2 = 12.6 | 平屋面女儿墙 + 2 排太阳能板 + 玻璃采光顶 |
| `gym` | 体育馆 | 18 × 14，高 9.4 + 双坡屋顶 2.8 | 南侧大入口、3 樘高窗、两侧高窗 |
| `sport` | 棒球场 | 内野菱形边长 13（旋转 45°）、投手丘 φ3.2、垒位 0.7、边线 30 | 特色运动课程 |
| `life` | 生活实践馆 | 16 × 12，2 层 × 3.6 | 屋顶花园（女儿墙 + 绿化屋面板） |
| `admin` | 行政 / 教师发展中心 | 12 × 10，2 层 × 3.9 | 平屋面 |
| `eco` | 生态花园 / 雨水花园 | 水面 φ18、木栈桥 2.4 × 11、景石、树 | 生态文明校园 |

细分参数与坐标见 [`docs/site-plan.md`](docs/site-plan.md)。

---

## 5. 如何修改模型

1. 打开 `scripts/boya_spec.py`，只改顶部「可调参数」区（如 `TEACH_FLOORS`、`TEACH_FLOOR_H`、`LIB_SIZE`、`BALL_XY` 等）。
2. 重新运行 `python scripts/build_preview.py`，看 `renders/preview.png` 复核。
3. 如需新增分区，在 `build()` 里按同样风格追加 `add("Name", "材质键", "group", "box", size, center)` 即可，两个后端都会自动包含。
4. 新增材质：在 `MATERIALS` 里加一项 `{"label", "rgb", "metallic", "roughness", "alpha"}`。

---

## 6. 已知限制与后续可做

- 说明：Blender 脚本按 3.6 LTS ~ 4.x 通用 API 编写，但**本机未安装 Blender，尚未实机跑过**；首次运行若报错，把报错发我即可修。
- 当前为体块级（LOD 1）模型：没有楼梯、栏杆、内部房间拆分、门窗洞口的布尔开洞（窗为贴面玻璃板）。
- 暂无 UV 与贴图，材质为纯色 PBR 参数；无 LOD/减面版本。
- 可扩展方向：生成网页展示用 glTF 压缩版、加碰撞体、按学部导出单独子模型、加入 `--scale` 参数做成沙盘比例模型（如 1:500）。
- 所有文件均为自制几何体，不含第三方版权素材；如后续引入字体/贴图注意授权。

---

## 7. 许可与署名

校内教学与展示用途。模型与脚本由「北京博雅明悦学校官方网站 · 3D 建模助手」生成，可自由修改复用。
