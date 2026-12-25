#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
纯 Python 后端：不需要 Blender，直接生成  OBJ/MTL + STL + PNG 预览。

用法（在仓库根目录）:
    python scripts/build_preview.py
    python scripts/build_preview.py --stl-mm          # STL 以毫米输出 (×1000)
    python scripts/build_preview.py --no-stl --no-obj # 只出 PNG

输出:
    models/boya_campus.obj / .mtl     单位 米
    models/boya_campus.stl            默认 米；--stl-mm 时 毫米
    renders/preview.png               等轴测平面着色预览（z-buffer）
"""
from __future__ import annotations

import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import boya_spec as spec              # noqa: E402
from mesh_backend import build_all    # noqa: E402
from exporters import write_obj, write_stl   # noqa: E402
from raster import render_png         # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="博雅楼 纯 Python 导出器")
    ap.add_argument("--outdir", default=os.path.join(ROOT, "models"))
    ap.add_argument("--renders", default=os.path.join(ROOT, "renders"))
    ap.add_argument("--name", default="boya_campus")
    ap.add_argument("--no-obj", action="store_true")
    ap.add_argument("--no-stl", action="store_true")
    ap.add_argument("--no-png", action="store_true")
    ap.add_argument("--stl-mm", action="store_true", help="STL 顶点乘 1000，按毫米输出")
    ap.add_argument("--width", type=int, default=1400)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--ss", type=int, default=2, help="超采样倍数（1 更快，2 更细腻）")
    args = ap.parse_args()

    t0 = time.time()
    os.makedirs(args.outdir, exist_ok=True)
    os.makedirs(args.renders, exist_ok=True)

    parts = spec.build()
    meshes = build_all(parts)
    bb = spec.bounding_box(parts)
    print(f"[spec] 图元 {len(parts)} 个，分组: " +
          ", ".join(f"{g}={sum(1 for p in parts if p.group == g)}" for g in sorted({p.group for p in parts})))
    print(f"[spec] 包围盒 {bb['size'][0]:.1f} x {bb['size'][1]:.1f} x {bb['size'][2]:.1f} m "
          f"| 最高点 z={bb['z'][1]:.2f} m")

    if not args.no_obj:
        p = os.path.join(args.outdir, args.name + ".obj")
        st = write_obj(p, meshes)
        print(f"[obj] {p}  顶点 {st['v']} / 面 {st['f']} / 三角 {st['tris']}")

    if not args.no_stl:
        p = os.path.join(args.outdir, args.name + ".stl")
        n = write_stl(p, meshes, scale=1000.0 if args.stl_mm else 1.0)
        print(f"[stl] {p}  三角 {n}  单位 {'mm' if args.stl_mm else 'm'}")

    if not args.no_png:
        p = os.path.join(args.renders, "preview.png")
        st = render_png(p, meshes, width=args.width, height=args.height, ss=args.ss)
        print(f"[png] {p}  {st['width']}x{st['height']} (ss={st['ss']})  三角 {st['triangles']}")

    print(f"[done] {time.time() - t0:.2f} s")


if __name__ == "__main__":
    main()
