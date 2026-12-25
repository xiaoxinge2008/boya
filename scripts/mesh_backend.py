# -*- coding: utf-8 -*-
"""
纯 Python 网格生成后端（仅用标准库，无需 Blender / numpy）。

把 boya_spec.Part 图元转成 (verts, faces)：
  verts: [(x, y, z), ...]
  faces: [(i0, i1, ...), ...]  逆时针为外法线方向
"""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

import boya_spec as spec

Verts = List[Tuple[float, float, float]]
Faces = List[Tuple[int, ...]]


def _rot_z(x: float, y: float, deg: float) -> Tuple[float, float]:
    if not deg:
        return x, y
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def box(size, center=(0.0, 0.0, 0.0), rot_z=0.0, **_):
    hx, hy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    verts = []
    for dz in (-hz, hz):
        for dx, dy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
            rx, ry = _rot_z(dx, dy, rot_z)
            verts.append((center[0] + rx, center[1] + ry, center[2] + dz))
    faces = [(0, 3, 2, 1), (4, 5, 6, 7),
             (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return verts, faces


def cylinder(size, center=(0.0, 0.0, 0.0), rot_z=0.0, segments=24, **_):
    r = size[0] / 2.0
    hz = size[2] / 2.0
    n = max(3, int(segments))
    verts = []
    for dz in (-hz, hz):
        for i in range(n):
            a = 2.0 * math.pi * i / n
            dx, dy = _rot_z(r * math.cos(a), r * math.sin(a), rot_z)
            verts.append((center[0] + dx, center[1] + dy, center[2] + dz))
    faces: Faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))          # 侧面
    faces.append(tuple(range(n - 1, -1, -1)))        # 底面（朝下）
    faces.append(tuple(range(n, 2 * n)))             # 顶面（朝上）
    return verts, faces


def cone(size, center=(0.0, 0.0, 0.0), rot_z=0.0, segments=24, **_):
    r = size[0] / 2.0
    hz = size[2] / 2.0
    n = max(3, int(segments))
    verts = []
    for i in range(n):
        a = 2.0 * math.pi * i / n
        dx, dy = _rot_z(r * math.cos(a), r * math.sin(a), rot_z)
        verts.append((center[0] + dx, center[1] + dy, center[2] - hz))
    apex = n
    verts.append((center[0], center[1], center[2] + hz))
    faces: Faces = [(i, (i + 1) % n, apex) for i in range(n)]
    faces.append(tuple(range(n - 1, -1, -1)))        # 底面
    return verts, faces


def prism(size, center=(0.0, 0.0, 0.0), rot_z=0.0, **_):
    """双坡屋顶（三棱柱）：屋脊沿局部 X，底面 z=-h/2，屋脊 z=+h/2。
    rot_z=90 时屋脊转为沿 Y 方向。"""
    lx, wy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    local = [(-lx, -wy, -hz), (-lx, wy, -hz), (-lx, 0.0, hz),
             (lx, -wy, -hz), (lx, wy, -hz), (lx, 0.0, hz)]
    verts = []
    for dx, dy, dz in local:
        rx, ry = _rot_z(dx, dy, rot_z)
        verts.append((center[0] + rx, center[1] + ry, center[2] + dz))
    faces = [(0, 3, 5, 2), (1, 2, 5, 4), (0, 2, 1), (3, 4, 5), (0, 1, 4, 3)]
    return verts, faces


_BASIS = {                       # (a, b) 满足 a × b = n
    "+Z": ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    "-Z": ((1.0, 0.0, 0.0), (0.0, -1.0, 0.0)),
    "+Y": ((1.0, 0.0, 0.0), (0.0, 0.0, -1.0)),
    "-Y": ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0)),
    "+X": ((0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
    "-X": ((0.0, 0.0, 1.0), (0.0, 1.0, 0.0)),
}


def disc(size, center=(0.0, 0.0, 0.0), normal="+Z", segments=32, **_):
    r = size[0] / 2.0
    n = max(3, int(segments))
    a, b = _BASIS[normal]
    verts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        c, s = r * math.cos(t), r * math.sin(t)
        verts.append((center[0] + c * a[0] + s * b[0],
                      center[1] + c * a[1] + s * b[1],
                      center[2] + c * a[2] + s * b[2]))
    return verts, [tuple(range(n))]


_KINDS = {"box": box, "cylinder": cylinder, "cone": cone, "disc": disc, "prism": prism}


def part_mesh(part) -> Tuple[Verts, Faces]:
    fn = _KINDS.get(part.kind)
    if fn is None:
        raise ValueError(f"未知图元类型: {part.kind} ({part.name})")
    return fn(size=part.size, center=part.center, rot_z=part.rot_z,
              normal=part.normal, segments=part.segments)


def build_all(parts=None):
    """返回 [(part, verts, faces), ...]"""
    parts = spec.build() if parts is None else parts
    return [(p, *part_mesh(p)) for p in parts]


def triangulate(faces: Faces) -> List[Tuple[int, int, int]]:
    tris = []
    for f in faces:
        for i in range(1, len(f) - 1):
            tris.append((f[0], f[i], f[i + 1]))
    return tris


def face_normal(v0, v1, v2):
    ax, ay, az = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
    bx, by, bz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
    nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
    L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return nx / L, ny / L, nz / L
