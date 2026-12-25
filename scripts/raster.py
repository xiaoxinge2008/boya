# -*- coding: utf-8 -*-
"""
极简软件光栅器：等轴测正交投影 + 平面着色 + z-buffer，输出 PNG。
只用标准库（zlib + struct 手写 PNG）。用于在没有 Blender 时快速目视检查模型。
"""
from __future__ import annotations

import math
import struct
import zlib
from array import array

import boya_spec as spec
from mesh_backend import face_normal, triangulate

# 相机方向（从场景指向相机）：东南上方，可同时看到南立面（入口）与东山墙
VIEW = (1.0, -1.0, 1.0)
LIGHT = (-0.35, -0.55, 0.76)


def project(x, y, z):
    """等轴测投影：返回 (屏幕u, 屏幕v, 深度)；深度越大越靠近相机。"""
    u = (x + y) * 0.8660254
    v = 0.5 * x - 0.5 * y - z
    d = x - y + z
    return u, v, d


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _write_png(path, width, height, rgb_rows):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + bytes(row) for row in rgb_rows)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def render_png(path, meshes, width=1400, height=900, ss=2, pad=24, bg=(244, 245, 247)):
    """渲染 meshes -> PNG。返回统计 dict。"""
    light = _unit(LIGHT)
    view = _unit(VIEW)

    # ---- 1. 收集三角形：投影 + 背面剔除 + 平面着色 ----
    tris = []          # (u0,v0,d0, u1,v1,d1, u2,v2,d2, r, g, b, alpha)
    for part, verts, faces in meshes:
        m = spec.MATERIALS[part.mat]
        r0, g0, b0 = m["rgb"]
        alpha = float(m["alpha"])
        for f in faces:
            n = face_normal(verts[f[0]], verts[f[1]], verts[f[2]])
            if n[0] * view[0] + n[1] * view[1] + n[2] * view[2] <= 0.0005:
                continue
            lam = max(0.0, n[0] * light[0] + n[1] * light[1] + n[2] * light[2])
            k = 0.42 + 0.58 * lam
            col = (min(255, int(r0 * k * 255 + 0.5)), min(255, int(g0 * k * 255 + 0.5)), min(255, int(b0 * k * 255 + 0.5)))
            for a, b, c in triangulate([f]):
                p0, p1, p2 = verts[a], verts[b], verts[c]
                u0, v0, d0 = project(*p0)
                u1, v1, d1 = project(*p1)
                u2, v2, d2 = project(*p2)
                tris.append((u0, v0, d0, u1, v1, d1, u2, v2, d2, col[0], col[1], col[2], alpha))
    if not tris:
        raise RuntimeError("没有可渲染的面")

    # ---- 2. 适配画布（按全部三角形顶点，含被剔除的也够用） ----
    us = [t[0] for t in tris] + [t[3] for t in tris] + [t[6] for t in tris]
    vs = [t[1] for t in tris] + [t[4] for t in tris] + [t[7] for t in tris]
    umin, umax, vmin, vmax = min(us), max(us), min(vs), max(vs)
    W, H = width * ss, height * ss
    p = pad * ss
    s = min((W - 2 * p) / (umax - umin), (H - 2 * p) / (vmax - vmin))
    ox = p + ((W - 2 * p) - (umax - umin) * s) / 2.0 - umin * s
    oy = p + ((H - 2 * p) - (vmax - vmin) * s) / 2.0 - vmin * s

    n = W * H
    R = bytearray([bg[0]]) * n
    G = bytearray([bg[1]]) * n
    B = bytearray([bg[2]]) * n
    Z = array("f", [-1e30]) * n

    # ---- 3. 光栅化 ----
    ntri = 0
    for t in tris:
        u0, v0, d0, u1, v1, d1, u2, v2, d2, cr, cg, cb, alpha = t
        x0, y0 = ox + u0 * s, oy + v0 * s
        x1, y1 = ox + u1 * s, oy + v1 * s
        x2, y2 = ox + u2 * s, oy + v2 * s
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if area < 0:                      # 统一为逆时针（屏幕 y 向下，area>0 即同向）
            x1, y1, d1, x2, y2, d2 = x2, y2, d2, x1, y1, d1
            area = -area
        if area < 1e-9:
            continue
        xmin = max(0, int(math.floor(min(x0, x1, x2))))
        xmax = min(W - 1, int(math.ceil(max(x0, x1, x2))))
        ymin = max(0, int(math.floor(min(y0, y1, y2))))
        ymax = min(H - 1, int(math.ceil(max(y0, y1, y2))))
        if xmin > xmax or ymin > ymax:
            continue
        # 边函数 w = a*x + b*y + c，分别对应顶点 0/1/2 的对边
        #  w0 = (x2-x1)*(y-y1) - (y2-y1)*(x-x1)
        a0, b0 = -(y2 - y1), (x2 - x1)
        a1, b1 = -(y0 - y2), (x0 - x2)
        a2, b2 = -(y1 - y0), (x1 - x0)
        c0 = (y2 - y1) * x1 - (x2 - x1) * y1
        c1 = (y0 - y2) * x2 - (x0 - x2) * y2
        c2 = (y1 - y0) * x0 - (x1 - x0) * y0
        row0 = a0 * xmin + b0 * ymin + c0
        row1 = a1 * xmin + b1 * ymin + c1
        row2 = a2 * xmin + b2 * ymin + c2
        inv = 1.0 / area
        opaque = alpha >= 0.999
        ntri += 1
        for py in range(ymin, ymax + 1):
            w0, w1, w2 = row0, row1, row2
            base = py * W
            for px in range(xmin, xmax + 1):
                if w0 >= -1e-6 and w1 >= -1e-6 and w2 >= -1e-6:
                    d = (w0 * d0 + w1 * d1 + w2 * d2) * inv
                    i = base + px
                    if d > Z[i]:
                        Z[i] = d
                        if opaque:
                            R[i] = cr
                            G[i] = cg
                            B[i] = cb
                        else:
                            R[i] = int(cr * alpha + R[i] * (1.0 - alpha))
                            G[i] = int(cg * alpha + G[i] * (1.0 - alpha))
                            B[i] = int(cb * alpha + B[i] * (1.0 - alpha))
                w0 += a0
                w1 += a1
                w2 += a2
            row0 += b0
            row1 += b1
            row2 += b2

    # ---- 4. 超采样下采样 + 写 PNG ----
    rows = []
    if ss == 1:
        for y in range(height):
            start = y * W * 1
            row = bytearray(W * 3)
            row[0::3] = R[start:start + width]
            row[1::3] = G[start:start + width]
            row[2::3] = B[start:start + width]
            rows.append(row)
    else:
        inv_n = 1.0 / (ss * ss)
        for y in range(height):
            row = bytearray(width * 3)
            for x in range(width):
                r = g = b = 0
                for dy in range(ss):
                    idx = (y * ss + dy) * W + x * ss
                    for dx in range(ss):
                        j = idx + dx
                        r += R[j]
                        g += G[j]
                        b += B[j]
                row[x * 3] = int(r * inv_n + 0.5)
                row[x * 3 + 1] = int(g * inv_n + 0.5)
                row[x * 3 + 2] = int(b * inv_n + 0.5)
            rows.append(row)
    _write_png(path, width, height, rows)
    return {"triangles": ntri, "width": width, "height": height, "ss": ss}
