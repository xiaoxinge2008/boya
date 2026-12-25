# -*- coding: utf-8 -*-
"""
北京博雅明悦学校 · 校园总体规划模型（参数化规格，唯一数据源）

内容依据
--------
结构分区参考「91选校 · 北京博雅明悦全日制学校」介绍页（bjbymxx.html / 简介页）：
  * 小而美的国际化学校：小体量、低层、三学部（小学 / 初中 / 高中）
  * 育人主线：文化传承 · 国际视野 · 审辨思维 · 原始创新
  * 全人教育：回归生命 · 回归生活 · 回归生态
  * 课程：主题国文、世界与中国多元文化、科学与思维、多元艺术、
          跨学科、社会与情感、特色运动（棒球）、生活与实践、游学
  * 生态文明校园：屋顶花园、雨水花园、太阳能屋面
说明：面积/层数/坐标均为建模假设值（非校园实测尺寸），可在下方参数区整体调整。

规则
----
* 单位：米（1 m = 1000 mm）。坐标右手系：X 东，Y 北，-Y 为南（校门一侧），Z 上。
* 图元 kind：
    box       size=(长X, 宽Y, 高Z)
    cylinder  size=(直径X, 直径Y, 高Z)
    cone      size=(底径X, 底径Y, 高Z)，底在 z-h/2，尖在 z+h/2
    disc      size=(直径X, 直径Y, 0)，normal="+Z"/"-Z"/"+X"/"-X"/"+Y"/"-Y"
    prism     双坡屋顶（三棱柱）size=(脊长, 跨度, 高)，屋脊沿局部 X，rot_z=90 时沿 Y
* 每个 Part：name（英文唯一）、mat（材质键）、group（分区，Blender 里对应集合）。
* 修改参数后两个后端自动同步：
    scripts/build_preview.py  -> OBJ / STL / PNG
    scripts/build_blender.py  -> .blend / .glb / 渲染图
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple

# =====================================================================
# 一、可调参数（单位：米）
# =====================================================================
# ---- 用地 ----
SITE_LEN = 160.0           # 东西长 (X)
SITE_DEPTH = 100.0         # 南北深 (Y)
SITE_T = 0.8               # 场地底板厚

# ---- 校门区（南侧） ----
GATE_Y = -45.0             # 校门所在 y
PILLAR_X = 4.2             # 门柱中心距轴线
PILLAR_W, PILLAR_H = 1.1, 4.4
GATE_BEAM_Z = 4.9          # 门楣横梁中心标高
PLAZA_Y = -37.0            # 入口广场中心 y
PLAZA_W, PLAZA_D = 24.0, 14.0
ROAD_W = 6.0               # 主校道宽
ROAD_Y0, ROAD_Y1 = -44.5, -4.5
FLAG_XY = (0.0, -37.0)     # 旗杆位置
FLAG_H = 12.5
GUARD_XY = (-10.0, -43.0)  # 门卫室
GUARD_SIZE = (4.6, 4.0, 3.0)
NAME_WALL_XY = (11.0, -45.0)   # 校名墙
NAME_WALL_SIZE = (7.0, 0.8, 2.4)

# ---- 教学综合楼：三翼（西=小学部，中=初中部，东=高中部） ----
TEACH_XS = (-15.0, 0.0, 15.0)
TEACH_W, TEACH_D = 11.0, 24.0     # 单翼 宽X × 深Y
TEACH_Y = 7.0
TEACH_FLOORS = 3
TEACH_FLOOR_H = 3.9
TEACH_ROOF_H = 2.4
TEACH_ROOF_OVER = 0.8             # 屋檐出挑
LINK_Y = 14.0                     # 二层连廊 y
LINK_W, LINK_D, LINK_H = 4.0, 6.0, 3.9

# ---- 国文馆·图书馆（北端轴线，重檐） ----
LIB_XY = (0.0, 32.0)
LIB_SIZE = (20.0, 14.0)
LIB_FLOORS, LIB_FLOOR_H = 2, 4.5
LIB_LOW_ROOF = (22.4, 16.4, 1.8)       # 下檐 (脊长, 跨度, 高)
LIB_UPPER_SIZE = (13.0, 8.4, 2.2)      # 重檐之间的上层墙体
LIB_TOP_ROOF = (15.0, 10.0, 1.6)       # 上檐

# ---- 艺术中心（西侧） ----
ART_XY = (-44.0, 12.0)
ART_SIZE = (16.0, 14.0)
ART_FLOORS, ART_FLOOR_H = 2, 4.2
ART_ROOF = (18.0, 15.6, 2.6)

# ---- 科学与创新中心（东侧，屋顶太阳能 + 采光顶） ----
SCI_XY = (44.0, 12.0)
SCI_SIZE = (16.0, 16.0)
SCI_FLOORS, SCI_FLOOR_H = 3, 4.2
SCI_PARAPET_H = 0.9

# ---- 体育馆（东南） ----
GYM_XY = (44.0, -12.0)
GYM_SIZE = (18.0, 14.0)
GYM_H = 9.4
GYM_ROOF = (20.0, 15.6, 2.8)

# ---- 生活实践馆（西南，屋顶花园） ----
LIFE_XY = (-44.0, -14.0)
LIFE_SIZE = (16.0, 12.0)
LIFE_FLOORS, LIFE_FLOOR_H = 2, 3.6
LIFE_PARAPET_H = 0.7

# ---- 行政 / 教师发展中心（西南靠前） ----
ADMIN_XY = (-22.0, -30.0)
ADMIN_SIZE = (12.0, 10.0)
ADMIN_FLOORS, ADMIN_FLOOR_H = 2, 3.9
ADMIN_PARAPET_H = 0.8

# ---- 棒球场（东南角，45° 菱形内野） ----
BALL_XY = (42.0, -34.0)
INFIELD_D = 13.0           # 内野正方形边长（旋转 45° 成菱形）
MOUND_D = 3.2
BASE_SIZE = 0.7

# ---- 生态花园 / 雨水花园（西南角） ----
POND_XY = (-44.0, -37.0)
POND_D = 18.0
BRIDGE = (-37.5, -37.0, 2.4, 11.0)     # 木栈桥 (x, y, 宽, 长)

# ---- 绿化 ----
ROAD_TREES_X = 13.5
ROAD_TREES_Y = (-42.0, -34.0, -26.0, -18.0, -10.0)
EXTRA_TREES = [(-30.0, 30.0), (30.0, 30.0), (-63.0, 30.0), (63.0, 30.0),
               (-60.0, -22.0), (60.0, -44.0), (24.0, -24.0), (60.0, 26.0)]
TREE_H = 2.2               # 树干高
TREE_TRUNK_D = 0.5
TREE_CROWN_D = (3.6, 2.6)
TREE_CROWN_H = (4.2, 3.4)

# ---- 通用窗洞参数 ----
WIN_W = 1.5
WIN_H = 2.0
WIN_SILL = 0.95            # 窗台距本层地面

# =====================================================================
# 二、材质表（线性 RGB 0~1；Blender 里转 Principled BSDF）
# =====================================================================
MATERIALS: Dict[str, Dict[str, Any]] = {
    "wall":    {"label": "米白墙面",     "rgb": (0.93, 0.90, 0.84), "metallic": 0.0, "roughness": 0.75, "alpha": 1.0},
    "trim":    {"label": "灰色线脚/混凝土", "rgb": (0.62, 0.60, 0.57), "metallic": 0.0, "roughness": 0.65, "alpha": 1.0},
    "roof":    {"label": "深蓝灰屋面",   "rgb": (0.20, 0.32, 0.48), "metallic": 0.1, "roughness": 0.45, "alpha": 1.0},
    "glass":   {"label": "玻璃",         "rgb": (0.35, 0.55, 0.75), "metallic": 0.0, "roughness": 0.05, "alpha": 0.45},
    "door":    {"label": "门/木色",      "rgb": (0.45, 0.30, 0.20), "metallic": 0.0, "roughness": 0.55, "alpha": 1.0},
    "metal":   {"label": "金属（旗杆）", "rgb": (0.78, 0.79, 0.81), "metallic": 0.9, "roughness": 0.25, "alpha": 1.0},
    "flag":    {"label": "旗面红",       "rgb": (0.82, 0.14, 0.14), "metallic": 0.0, "roughness": 0.70, "alpha": 1.0},
    "ground":  {"label": "草地",         "rgb": (0.52, 0.62, 0.44), "metallic": 0.0, "roughness": 0.90, "alpha": 1.0},
    "paving":  {"label": "铺装/广场",    "rgb": (0.80, 0.79, 0.76), "metallic": 0.0, "roughness": 0.80, "alpha": 1.0},
    "clay":    {"label": "棒球内野红土", "rgb": (0.78, 0.56, 0.42), "metallic": 0.0, "roughness": 0.90, "alpha": 1.0},
    "water":   {"label": "水面",         "rgb": (0.35, 0.62, 0.78), "metallic": 0.0, "roughness": 0.08, "alpha": 0.80},
    "solar":   {"label": "太阳能板",     "rgb": (0.12, 0.18, 0.32), "metallic": 0.4, "roughness": 0.20, "alpha": 1.0},
    "trunk":   {"label": "树干",         "rgb": (0.40, 0.28, 0.18), "metallic": 0.0, "roughness": 0.85, "alpha": 1.0},
    "foliage": {"label": "树冠/屋顶绿化", "rgb": (0.25, 0.50, 0.30), "metallic": 0.0, "roughness": 0.85, "alpha": 1.0},
    "stone":   {"label": "景石",         "rgb": (0.55, 0.55, 0.53), "metallic": 0.0, "roughness": 0.80, "alpha": 1.0},
    "wood":    {"label": "木栈道",       "rgb": (0.58, 0.42, 0.26), "metallic": 0.0, "roughness": 0.70, "alpha": 1.0},
}


@dataclass
class Part:
    """一个建模图元。"""
    name: str
    mat: str
    group: str
    kind: str
    size: tuple
    center: tuple = (0.0, 0.0, 0.0)
    rot_z: float = 0.0
    normal: str = "+Z"
    segments: int = 24
    extra: Dict[str, Any] = field(default_factory=dict)


# =====================================================================
# 三、参数推导
# =====================================================================
TEACH_H = TEACH_FLOORS * TEACH_FLOOR_H        # 11.7
LIB_H = LIB_FLOORS * LIB_FLOOR_H              # 9.0
ART_H = ART_FLOORS * ART_FLOOR_H              # 8.4
SCI_H = SCI_FLOORS * SCI_FLOOR_H              # 12.6
LIFE_H = LIFE_FLOORS * LIFE_FLOOR_H           # 7.2
ADMIN_H = ADMIN_FLOORS * ADMIN_FLOOR_H        # 7.8


def build() -> List[Part]:
    """生成全部图元。"""
    parts: List[Part] = []

    def add(name, mat, group, kind, size, center=(0.0, 0.0, 0.0), **kw):
        parts.append(Part(name, mat, group, kind,
                          tuple(round(v, 4) for v in size),
                          tuple(round(v, 4) for v in center), **kw))

    # ---- 通用：给矩形体量四面开窗 ----
    def add_windows(prefix, group, cx, cy, sx, sy, floors, floor_h, bays_x, bays_y,
                    base_z=0.0, skip_south_door=False, win_w=WIN_W, win_h=WIN_H, sill=WIN_SILL):
        for f in range(floors):
            zc = base_z + f * floor_h + sill + win_h / 2.0
            for face, sgn in (("S", -1.0), ("N", 1.0)):
                for i in range(bays_x):
                    x = cx - sx / 2.0 + sx * (i + 0.5) / bays_x
                    if skip_south_door and f == 0 and face == "S" and i == bays_x // 2:
                        continue
                    add(f"{prefix}_Win_{face}_F{f+1}_{i+1}", "glass", group, "box",
                        (win_w, 0.12, win_h), (x, cy + sgn * (sy / 2.0 + 0.04), zc))
            for face, sgn in (("W", -1.0), ("E", 1.0)):
                for j in range(bays_y):
                    y = cy - sy / 2.0 + sy * (j + 0.5) / bays_y
                    add(f"{prefix}_Win_{face}_F{f+1}_{j+1}", "glass", group, "box",
                        (0.12, win_w, win_h), (cx + sgn * (sx / 2.0 + 0.04), y, zc))

    # ---- 通用：平屋顶女儿墙（四周圈梁） + 屋面板 ----
    def add_flat_roof(prefix, group, cx, cy, sx, sy, z, parapet_h, parapet_t=0.3, mat="trim",
                      roof_mat="roof", roof_t=0.14):
        hx, hy = sx / 2.0, sy / 2.0
        py = hy - parapet_t / 2.0
        px = hx - parapet_t / 2.0
        zc = z + parapet_h / 2.0
        add(f"{prefix}_Parapet_S", mat, group, "box", (sx, parapet_t, parapet_h), (cx, cy - py, zc))
        add(f"{prefix}_Parapet_N", mat, group, "box", (sx, parapet_t, parapet_h), (cx, cy + py, zc))
        add(f"{prefix}_Parapet_W", mat, group, "box", (parapet_t, sy - 2 * parapet_t, parapet_h), (cx - px, cy, zc))
        add(f"{prefix}_Parapet_E", mat, group, "box", (parapet_t, sy - 2 * parapet_t, parapet_h), (cx + px, cy, zc))
        add(f"{prefix}_Roof", roof_mat, group, "box", (sx, sy, roof_t), (cx, cy, z + roof_t / 2.0))

    def add_gable_roof(prefix, group, cx, cy, span, ridge_len, h, z_base, mat="roof",
                       rot_z=0.0, overhang=TEACH_ROOF_OVER):
        """双坡屋顶：默认屋脊沿 Y（rot_z=90）。span=檐口方向总宽，ridge_len=屋脊方向总长。"""
        add(f"{prefix}_Roof", mat, group, "prism", (ridge_len, span, h),
            (cx, cy, z_base + h / 2.0), rot_z=rot_z)

    def add_tree(idx, x, y):
        add(f"Tree_Trunk_{idx}", "trunk", "site", "cylinder", (TREE_TRUNK_D, TREE_TRUNK_D, TREE_H), (x, y, TREE_H / 2.0), segments=14)
        add(f"Tree_Crown_{idx}_a", "foliage", "site", "cone", (TREE_CROWN_D[0], TREE_CROWN_D[0], TREE_CROWN_H[0]),
            (x, y, TREE_H * 0.9 + TREE_CROWN_H[0] / 2.0), segments=18)
        add(f"Tree_Crown_{idx}_b", "foliage", "site", "cone", (TREE_CROWN_D[1], TREE_CROWN_D[1], TREE_CROWN_H[1]),
            (x, y, TREE_H * 0.9 + TREE_CROWN_H[0] * 0.55 + TREE_CROWN_H[1] / 2.0), segments=18)

    # =================================================================
    # 1. 用地与场地
    # =================================================================
    add("Site_Ground", "ground", "site", "box", (SITE_LEN, SITE_DEPTH, SITE_T), (0.0, 0.0, -SITE_T / 2.0))
    # 入口广场（铺装）与主校道
    add("Plaza", "paving", "site", "box", (PLAZA_W, PLAZA_D, 0.16), (0.0, PLAZA_Y, 0.08))
    road_len = ROAD_Y1 - ROAD_Y0
    add("Main_Road", "paving", "site", "box", (ROAD_W, road_len, 0.12),
        (0.0, (ROAD_Y0 + ROAD_Y1) / 2.0, 0.06))
    # 建筑前环形步道（连到各馆）
    add("West_Path", "paving", "site", "box", (18.0, 3.0, 0.10), (-30.0, -0.5, 0.05))
    add("East_Path", "paving", "site", "box", (18.0, 3.0, 0.10), (30.0, -0.5, 0.05))

    # =================================================================
    # 2. 校门区（南）
    # =================================================================
    for sgn, tag in ((-1, "W"), (1, "E")):
        add(f"Gate_Pillar_{tag}", "trim", "gate", "box",
            (PILLAR_W, PILLAR_W, PILLAR_H), (sgn * PILLAR_X, GATE_Y, PILLAR_H / 2.0))
        add(f"Gate_Pillar_Cap_{tag}", "roof", "gate", "box",
            (PILLAR_W + 0.4, PILLAR_W + 0.4, 0.25), (sgn * PILLAR_X, GATE_Y, PILLAR_H + 0.125))
    add("Gate_Beam", "trim", "gate", "box", (2 * PILLAR_X + 1.0, 1.0, 0.70), (0.0, GATE_Y, GATE_BEAM_Z))
    add("Gate_Beam_Top", "roof", "gate", "box", (2 * PILLAR_X + 1.8, 1.5, 0.18), (0.0, GATE_Y, GATE_BEAM_Z + 0.44))
    # 校名墙
    nx, ny = NAME_WALL_XY
    add("Name_Wall", "wall", "gate", "box", NAME_WALL_SIZE, (nx, ny, NAME_WALL_SIZE[2] / 2.0))
    add("Name_Wall_Base", "trim", "gate", "box", (NAME_WALL_SIZE[0] + 0.6, NAME_WALL_SIZE[1] + 0.4, 0.30),
        (nx, ny, 0.15))
    # 门卫室
    gx, gy = GUARD_XY
    gs = GUARD_SIZE
    add("Guard_House", "wall", "gate", "box", gs, (gx, gy, gs[2] / 2.0))
    add("Guard_Roof", "roof", "gate", "box", (gs[0] + 0.8, gs[1] + 0.8, 0.22), (gx, gy, gs[2] + 0.11))
    add("Guard_Window", "glass", "gate", "box", (2.2, 0.12, 1.4), (gx + 0.6, gy + gs[1] / 2.0 + 0.04, 1.7))

    # 旗杆（广场中心）
    fx, fy = FLAG_XY
    add("Flag_Base", "trim", "site", "cylinder", (2.2, 2.2, 0.45), (fx, fy, 0.225), segments=24)
    add("Flag_Pole", "metal", "site", "cylinder", (0.20, 0.20, FLAG_H), (fx, fy, 0.45 + FLAG_H / 2.0), segments=16)
    add("Flag_Cloth", "flag", "site", "box", (2.6, 0.06, 1.7), (fx + 0.10 + 1.3, fy, 0.45 + FLAG_H - 0.25 - 0.85))

    # =================================================================
    # 3. 教学综合楼 · 三翼（西/小学部，中/初中部，东/高中部）
    # =================================================================
    wing_names = ("Primary", "Middle", "High")
    for wx, wn in zip(TEACH_XS, wing_names):
        add(f"Teach_{wn}_Body", "wall", "teach", "box", (TEACH_W, TEACH_D, TEACH_H),
            (wx, TEACH_Y, TEACH_H / 2.0))
        add(f"Teach_{wn}_Plinth", "trim", "teach", "box", (TEACH_W + 0.5, TEACH_D + 0.5, 0.5),
            (wx, TEACH_Y, 0.25))
        for f in range(1, TEACH_FLOORS):
            add(f"Teach_{wn}_Band_F{f}", "trim", "teach", "box", (TEACH_W + 0.4, TEACH_D + 0.4, 0.24),
                (wx, TEACH_Y, f * TEACH_FLOOR_H))
        add_gable_roof(f"Teach_{wn}", "teach", wx, TEACH_Y, TEACH_W + 2 * TEACH_ROOF_OVER,
                       TEACH_D + 2 * TEACH_ROOF_OVER, TEACH_ROOF_H, TEACH_H, rot_z=90.0)
        add_windows(f"Teach_{wn}", "teach", wx, TEACH_Y, TEACH_W, TEACH_D, TEACH_FLOORS, TEACH_FLOOR_H,
                    bays_x=2, bays_y=5)
        # 入口雨棚（每翼南端，首层）
        add(f"Teach_{wn}_Entrance", "glass", "teach", "box", (2.4, 0.14, 2.5),
            (wx, TEACH_Y - TEACH_D / 2.0 - 0.05, 1.25))
        add(f"Teach_{wn}_Canopy", "roof", "teach", "box", (4.2, 1.9, 0.22),
            (wx, TEACH_Y - TEACH_D / 2.0 - 0.9, 3.1))
        for sgn, tag in ((-1, "W"), (1, "E")):
            add(f"Teach_{wn}_CanopyPost_{tag}", "trim", "teach", "cylinder", (0.26, 0.26, 2.99),
                (wx + sgn * 1.8, TEACH_Y - TEACH_D / 2.0 - 1.7, 1.495), segments=14)
    # 二层连廊（三翼之间）
    for sgn, tag in ((-1, "W"), (1, "E")):
        add(f"Link_Bridge_{tag}", "wall", "teach", "box", (LINK_W, LINK_D, LINK_H),
            (sgn * 7.5, LINK_Y, TEACH_FLOOR_H + LINK_H / 2.0))
        add(f"Link_Bridge_{tag}_Glass", "glass", "teach", "box", (LINK_W + 0.1, 1.6, 1.5),
            (sgn * 7.5, LINK_Y - LINK_D / 2.0 + 0.5, TEACH_FLOOR_H + LINK_H / 2.0))

    # =================================================================
    # 4. 国文馆 · 图书馆（文化传承，中轴北端，重檐坡顶）
    # =================================================================
    lx, ly = LIB_XY
    add("Library_Body", "wall", "library", "box", (LIB_SIZE[0], LIB_SIZE[1], LIB_H), (lx, ly, LIB_H / 2.0))
    add("Library_Plinth", "trim", "library", "box", (LIB_SIZE[0] + 0.8, LIB_SIZE[1] + 0.8, 0.6), (lx, ly, 0.3))
    add("Library_Roof_Low", "roof", "library", "prism",
        LIB_LOW_ROOF, (lx, ly, LIB_H + LIB_LOW_ROOF[2] / 2.0))
    add("Library_Upper", "wall", "library", "box", LIB_UPPER_SIZE, (lx, ly, LIB_H + 1.2 + LIB_UPPER_SIZE[2] / 2.0))
    add("Library_Roof_Top", "roof", "library", "prism",
        LIB_TOP_ROOF, (lx, ly, LIB_H + 1.2 + LIB_UPPER_SIZE[2] + LIB_TOP_ROOF[2] / 2.0))
    add("Library_Finial", "metal", "library", "cylinder", (0.16, 0.16, 1.4),
        (lx, ly, LIB_H + 1.2 + LIB_UPPER_SIZE[2] + LIB_TOP_ROOF[2] + 0.7), segments=12)
    add_windows("Library", "library", lx, ly, LIB_SIZE[0], LIB_SIZE[1], LIB_FLOORS, LIB_FLOOR_H,
                bays_x=5, bays_y=4, skip_south_door=True, win_w=1.8, win_h=2.4, sill=1.1)
    add("Library_Entrance", "glass", "library", "box", (3.4, 0.16, 3.0),
        (lx, ly - LIB_SIZE[1] / 2.0 - 0.06, 1.6))
    add("Library_Steps", "trim", "library", "box", (8.0, 2.0, 0.30), (lx, ly - LIB_SIZE[1] / 2.0 - 1.3, 0.15))

    # =================================================================
    # 5. 艺术中心（多元艺术 / 双语音乐，西侧）
    # =================================================================
    ax, ay = ART_XY
    add("Arts_Body", "wall", "arts", "box", (ART_SIZE[0], ART_SIZE[1], ART_H), (ax, ay, ART_H / 2.0))
    add("Arts_Plinth", "trim", "arts", "box", (ART_SIZE[0] + 0.6, ART_SIZE[1] + 0.6, 0.5), (ax, ay, 0.25))
    add("Arts_Roof", "roof", "arts", "prism", ART_ROOF, (ax, ay, ART_H + ART_ROOF[2] / 2.0))
    add_windows("Arts", "arts", ax, ay, ART_SIZE[0], ART_SIZE[1], ART_FLOORS, ART_FLOOR_H,
                bays_x=4, bays_y=4, skip_south_door=True, win_w=1.8, win_h=2.4, sill=1.1)
    add("Arts_Entrance", "glass", "arts", "box", (3.0, 0.16, 3.0), (ax, ay - ART_SIZE[1] / 2.0 - 0.06, 1.6))
    add("Arts_Entrance_Canopy", "roof", "arts", "box", (5.0, 2.2, 0.20), (ax, ay - ART_SIZE[1] / 2.0 - 1.0, 3.3))
    # 屋顶采光顶（音乐厅天窗）
    add("Arts_Skylight", "glass", "arts", "cone", (4.6, 4.6, 1.4), (ax, ay, ART_H + ART_ROOF[2] - 0.2), segments=4, rot_z=45.0)

    # =================================================================
    # 6. 科学与创新中心（原始创新，东侧，屋面太阳能）
    # =================================================================
    sx_, sy_ = SCI_XY
    add("Science_Body", "wall", "science", "box", (SCI_SIZE[0], SCI_SIZE[1], SCI_H), (sx_, sy_, SCI_H / 2.0))
    add("Science_Plinth", "trim", "science", "box", (SCI_SIZE[0] + 0.6, SCI_SIZE[1] + 0.6, 0.5), (sx_, sy_, 0.25))
    add_flat_roof("Science", "science", sx_, sy_, SCI_SIZE[0], SCI_SIZE[1], SCI_H, SCI_PARAPET_H)
    add_windows("Science", "science", sx_, sy_, SCI_SIZE[0], SCI_SIZE[1], SCI_FLOORS, SCI_FLOOR_H,
                bays_x=4, bays_y=4, skip_south_door=True)
    add("Science_Entrance", "glass", "science", "box", (3.0, 0.16, 2.8), (sx_, sy_ - SCI_SIZE[1] / 2.0 - 0.06, 1.5))
    add("Science_Canopy", "roof", "science", "box", (5.0, 2.2, 0.20), (sx_, sy_ - SCI_SIZE[1] / 2.0 - 1.0, 3.2))
    # 屋面：2 排太阳能板 + 玻璃采光顶
    for k, yy in enumerate((sy_ - 4.8, sy_ + 4.8)):
        add(f"Science_Solar_{k+1}", "solar", "science", "box", (12.0, 3.0, 0.14),
            (sx_, yy, SCI_H + 0.55))
    add("Science_Skylight", "glass", "science", "box", (5.2, 5.2, 0.75), (sx_, sy_, SCI_H + 0.45))

    # =================================================================
    # 7. 体育馆（东南）
    # =================================================================
    gx2, gy2 = GYM_XY
    add("Gym_Body", "wall", "gym", "box", (GYM_SIZE[0], GYM_SIZE[1], GYM_H), (gx2, gy2, GYM_H / 2.0))
    add("Gym_Plinth", "trim", "gym", "box", (GYM_SIZE[0] + 0.6, GYM_SIZE[1] + 0.6, 0.5), (gx2, gy2, 0.25))
    add("Gym_Roof", "roof", "gym", "prism", GYM_ROOF, (gx2, gy2, GYM_H + GYM_ROOF[2] / 2.0))
    add("Gym_Entrance", "glass", "gym", "box", (4.2, 0.16, 3.4), (gx2, gy2 - GYM_SIZE[1] / 2.0 - 0.06, 1.7))
    add("Gym_Canopy", "roof", "gym", "box", (6.0, 2.4, 0.22), (gx2, gy2 - GYM_SIZE[1] / 2.0 - 1.1, 3.9))
    for i, xx in enumerate((-5.5, 0.0, 5.5)):
        add(f"Gym_HighWin_{i+1}", "glass", "gym", "box", (3.2, 0.12, 1.8), (gx2 + xx, gy2 - GYM_SIZE[1] / 2.0 - 0.04, 7.2))
    for sgn, tag in ((-1, "W"), (1, "E")):
        add(f"Gym_SideWin_{tag}", "glass", "gym", "box", (0.12, 4.0, 1.8),
            (gx2 + sgn * (GYM_SIZE[0] / 2.0 + 0.04), gy2, 7.2))

    # =================================================================
    # 8. 生活实践馆（西南，屋顶花园）
    # =================================================================
    lx2, ly2 = LIFE_XY
    add("Life_Body", "wall", "life", "box", (LIFE_SIZE[0], LIFE_SIZE[1], LIFE_H), (lx2, ly2, LIFE_H / 2.0))
    add("Life_Plinth", "trim", "life", "box", (LIFE_SIZE[0] + 0.6, LIFE_SIZE[1] + 0.6, 0.5), (lx2, ly2, 0.25))
    add_flat_roof("Life", "life", lx2, ly2, LIFE_SIZE[0], LIFE_SIZE[1], LIFE_H, LIFE_PARAPET_H,
                  roof_mat="foliage", roof_t=0.30)
    add_windows("Life", "life", lx2, ly2, LIFE_SIZE[0], LIFE_SIZE[1], LIFE_FLOORS, LIFE_FLOOR_H,
                bays_x=4, bays_y=3, skip_south_door=True)
    add("Life_Entrance", "glass", "life", "box", (3.0, 0.16, 2.6), (lx2, ly2 - LIFE_SIZE[1] / 2.0 - 0.06, 1.4))
    add("Life_Canopy", "roof", "life", "box", (5.0, 2.0, 0.20), (lx2, ly2 - LIFE_SIZE[1] / 2.0 - 0.9, 3.0))

    # =================================================================
    # 9. 行政 / 教师发展中心（西南靠前）
    # =================================================================
    ex, ey = ADMIN_XY
    add("Admin_Body", "wall", "admin", "box", (ADMIN_SIZE[0], ADMIN_SIZE[1], ADMIN_H), (ex, ey, ADMIN_H / 2.0))
    add("Admin_Plinth", "trim", "admin", "box", (ADMIN_SIZE[0] + 0.6, ADMIN_SIZE[1] + 0.6, 0.5), (ex, ey, 0.25))
    add_flat_roof("Admin", "admin", ex, ey, ADMIN_SIZE[0], ADMIN_SIZE[1], ADMIN_H, ADMIN_PARAPET_H)
    add_windows("Admin", "admin", ex, ey, ADMIN_SIZE[0], ADMIN_SIZE[1], ADMIN_FLOORS, ADMIN_FLOOR_H,
                bays_x=3, bays_y=3, skip_south_door=True)
    add("Admin_Entrance", "glass", "admin", "box", (2.8, 0.16, 2.6), (ex, ey - ADMIN_SIZE[1] / 2.0 - 0.06, 1.4))
    add("Admin_Canopy", "roof", "admin", "box", (4.6, 2.0, 0.20), (ex, ey - ADMIN_SIZE[1] / 2.0 - 0.9, 3.1))

    # =================================================================
    # 10. 棒球场（特色运动课程，东南角，菱形内野）
    # =================================================================
    bx, by = BALL_XY
    add("Ball_Infield", "clay", "sport", "box", (INFIELD_D, INFIELD_D, 0.10), (bx, by, 0.05), rot_z=45.0)
    add("Ball_Mound", "clay", "sport", "cylinder", (MOUND_D, MOUND_D, 0.16), (bx, by, 0.08), segments=24)
    half_diag = INFIELD_D * (2 ** 0.5) / 2.0
    for tag, (px, py) in (("Home", (0.0, -half_diag)), ("First", (half_diag, 0.0)),
                          ("Second", (0.0, half_diag)), ("Third", (-half_diag, 0.0))):
        add(f"Ball_Base_{tag}", "paving", "sport", "box", (BASE_SIZE, BASE_SIZE, 0.12),
            (bx + px, by + py, 0.11), rot_z=45.0)
    add("Ball_Backstop", "trim", "sport", "box", (5.0, 0.3, 2.0), (bx, by - half_diag - 1.8, 1.0))
    # 两条边线：从本垒向左右外野各延伸 30 m（与 +Y 各成 ±45°）
    line_len = 30.0
    lx_home, ly_home = bx, by - half_diag
    off = line_len * 0.7071 / 2.0
    add("Ball_FoulLine_W", "paving", "sport", "box", (0.25, line_len, 0.06),
        (lx_home - off, ly_home + off, 0.09), rot_z=45.0)
    add("Ball_FoulLine_E", "paving", "sport", "box", (0.25, line_len, 0.06),
        (lx_home + off, ly_home + off, 0.09), rot_z=-45.0)

    # =================================================================
    # 11. 生态花园 / 雨水花园（西南角）
    # =================================================================
    px, py = POND_XY
    add("Pond_Rim", "stone", "eco", "cylinder", (POND_D + 1.2, POND_D + 1.2, 0.08), (px, py, -0.03), segments=48)
    add("Pond_Water", "water", "eco", "disc", (POND_D, POND_D, 0.0), (px, py, 0.03), normal="+Z", segments=48)
    bxx, byy, bw, bl = BRIDGE
    add("Pond_Bridge", "wood", "eco", "box", (bw, bl, 0.28), (bxx, byy, 0.34))
    add("Pond_Bridge_Rail_W", "wood", "eco", "box", (0.14, bl, 0.9), (bxx - bw / 2.0 + 0.1, byy, 0.85))
    add("Pond_Bridge_Rail_E", "wood", "eco", "box", (0.14, bl, 0.9), (bxx + bw / 2.0 - 0.1, byy, 0.85))
    for i, (rx, ry, rs) in enumerate(((-52.5, -30.0, 1.6), (-33.0, -44.0, 1.2), (-56.0, -44.0, 1.0))):
        add(f"Pond_Rock_{i+1}", "stone", "eco", "box", (rs * 1.6, rs, rs * 0.9), (rx, ry, rs * 0.45), rot_z=25.0)
    for i, (tx, ty) in enumerate(((-54.0, -33.0), (-34.0, -31.0))):
        add_tree(100 + i, tx, ty)

    # =================================================================
    # 12. 行道树与背景林
    # =================================================================
    idx = 1
    for sgn in (-1, 1):
        for ty in ROAD_TREES_Y:
            add_tree(idx, sgn * ROAD_TREES_X, ty)
            idx += 1
    for tx, ty in EXTRA_TREES:
        add_tree(idx, tx, ty)
        idx += 1

    return parts


def bounding_box(parts: List[Part]) -> Dict[str, Any]:
    """粗算整体包围盒（按图元尺寸/中心估算，圆/锥按直径计）。"""
    xs, ys, zs = [], [], []
    for p in parts:
        sx, sy, sz = p.size
        cx, cy, cz = p.center
        if p.kind == "prism":
            # 旋转后脊/跨方向互换，取较大者做保守估计
            r = max(sx, sy) / 2.0
            xs += [cx - r, cx + r]
            ys += [cy - r, cy + r]
        else:
            xs += [cx - sx / 2.0, cx + sx / 2.0]
            ys += [cy - sy / 2.0, cy + sy / 2.0]
        zs += [cz - sz / 2.0, cz + sz / 2.0]
    return {"x": (min(xs), max(xs)), "y": (min(ys), max(ys)), "z": (min(zs), max(zs)),
            "size": (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))}


if __name__ == "__main__":
    ps = build()
    bb = bounding_box(ps)
    print(f"图元数量: {len(ps)}")
    groups = sorted({p.group for p in ps})
    print("分组: " + ", ".join(f"{g}={sum(1 for p in ps if p.group == g)}" for g in groups))
    print(f"包围盒 (m): X[{bb['x'][0]:.2f}, {bb['x'][1]:.2f}]  Y[{bb['y'][0]:.2f}, {bb['y'][1]:.2f}]  "
          f"Z[{bb['z'][0]:.2f}, {bb['z'][1]:.2f}]")
    print(f"整体尺寸: {bb['size'][0]:.1f} x {bb['size'][1]:.1f} x {bb['size'][2]:.1f} m "
          f"({bb['size'][0]*1000:.0f} x {bb['size'][1]*1000:.0f} x {bb['size'][2]*1000:.0f} mm)")
