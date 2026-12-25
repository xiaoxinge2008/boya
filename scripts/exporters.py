# -*- coding: utf-8 -*-
"""
导出器：OBJ(+MTL) / STL(ASCII)。全部只用标准库。
（PNG 预览见 raster.py）
"""
from __future__ import annotations

import os

import boya_spec as spec
from mesh_backend import face_normal, triangulate


# ---------------------------------------------------------------- OBJ / MTL
def write_mtl(path: str):
    lines = ["# 博雅楼材质库  (由 exporters.py 生成)", ""]
    for key, m in spec.MATERIALS.items():
        r, g, b = m["rgb"]
        lines += [
            f"newmtl {key}",
            f"# {m['label']}",
            f"Kd {r:.4f} {g:.4f} {b:.4f}",
            f"Ks {'0.5 0.5 0.5' if m['metallic'] > 0.5 else '0.05 0.05 0.05'}",
            f"Ns {max(1.0, (1.0 - m['roughness']) * 400.0):.1f}",
            f"d {m['alpha']:.3f}",
            "",
        ]
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))


def write_obj(path: str, meshes):
    """meshes: [(part, verts, faces), ...]  -> 同目录写同名 .mtl"""
    mtl_name = os.path.splitext(os.path.basename(path))[0] + ".mtl"
    mtl_path = os.path.join(os.path.dirname(path) or ".", mtl_name)
    write_mtl(mtl_path)

    out = ["# 博雅明悦学校 · 博雅楼  (由 scripts/build_preview.py 生成)",
           "# 单位: 米  (1 unit = 1 m)", f"mtllib {mtl_name}", ""]
    base = 1
    stats = {"v": 0, "f": 0, "tris": 0}
    for part, verts, faces in meshes:
        out.append(f"o {part.name}")
        out.append(f"usemtl {part.mat}")
        for x, y, z in verts:
            out.append(f"v {x:.4f} {y:.4f} {z:.4f}")
        for f in faces:
            out.append("f " + " ".join(str(base + i) for i in f))
        stats["v"] += len(verts)
        stats["f"] += len(faces)
        stats["tris"] += sum(len(f) - 2 for f in faces)
        base += len(verts)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    return stats


# ---------------------------------------------------------------- STL
def write_stl(path: str, meshes, scale: float = 1.0):
    """ASCII STL。scale=1 -> 米；scale=1000 -> 毫米（切片/CAD 软件常用）。"""
    out = [f"solid boya_campus  ; unit={'mm' if scale == 1000 else 'm'}"]
    tris = 0
    for part, verts, faces in meshes:
        for tri in triangulate(faces):
            v0, v1, v2 = (verts[i] for i in tri)
            n = face_normal(v0, v1, v2)
            out.append(f"  facet normal {n[0]:.5f} {n[1]:.5f} {n[2]:.5f}")
            out.append("    outer loop")
            for v in (v0, v1, v2):
                out.append(f"      vertex {v[0]*scale:.4f} {v[1]*scale:.4f} {v[2]*scale:.4f}")
            out.append("    endloop")
            out.append("  endfacet")
            tris += 1
    out.append("endsolid boya_campus")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    return tris
