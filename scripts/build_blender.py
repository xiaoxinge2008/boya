# -*- coding: utf-8 -*-
"""
Blender 后端：读取同一份 boya_spec 参数化规格，在 Blender 里生成可编辑场景。

运行（在仓库根目录）:
    blender --background --python scripts/build_blender.py
    blender --background --python scripts/build_blender.py -- --no-render
    blender --background --python scripts/build_blender.py -- --outdir "D:/boya/models" --name boya_campus

输出:
    models/boya_campus.blend       可继续编辑的工程文件
    models/boya_campus.glb         glTF 二进制（适合网页 / 三维展示）
    renders/blender_render.png     总平面视角渲染图（--no-render 可跳过）

兼容性：Blender 3.6 LTS ~ 4.x（材质节点用 Principled BSDF 通用输入名；
渲染引擎优先 EEVEE，失败时自动回退 CYCLES CPU）。
"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import boya_spec as spec              # noqa: E402
from mesh_backend import build_all    # noqa: E402


# ------------------------------------------------------------------ 参数
def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    opts = {"outdir": os.path.join(ROOT, "models"),
            "renders": os.path.join(ROOT, "renders"),
            "name": "boya_campus",
            "render": True,
            "res_x": 1600, "res_y": 1000}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--no-render":
            opts["render"] = False
        elif a == "--outdir":
            i += 1
            opts["outdir"] = argv[i]
        elif a == "--renders":
            i += 1
            opts["renders"] = argv[i]
        elif a == "--name":
            i += 1
            opts["name"] = argv[i]
        i += 1
    return opts


# ------------------------------------------------------------------ 材质
def make_material(key, m):
    mat = bpy.data.materials.new(name=f"BY_{key}")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:                       # 极旧版本兜底
        for n in nt.nodes:
            if n.type == "BSDF_PRINCIPLED":
                bsdf = n
                break
    r, g, b = m["rgb"]
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = m["roughness"]
    bsdf.inputs["Metallic"].default_value = m["metallic"]
    if m["alpha"] < 1.0:
        bsdf.inputs["Alpha"].default_value = m["alpha"]
        # 3.x: blend_method / shadow_method；4.2+: surface_render_method
        for attr, val in (("blend_method", "BLEND"), ("shadow_method", "NONE"),
                          ("surface_render_method", "DITHERED")):
            try:
                setattr(mat, attr, val)
            except Exception:
                pass
    mat.diffuse_color = (r, g, b, m["alpha"])   # 实体视图颜色
    return mat


# ------------------------------------------------------------------ 场景
def build_scene(opts):
    # 清空默认场景
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0     # 1 Blender 单位 = 1 m

    parts = spec.build()
    meshes = build_all(parts)

    mats = {k: make_material(k, v) for k, v in spec.MATERIALS.items()}

    colls = {}
    for g in sorted({p.group for p in parts}):
        c = bpy.data.collections.new(f"BY_{g}")
        scene.collection.children.link(c)
        colls[g] = c

    root = bpy.data.objects.new("boya_campus", None)
    root.empty_display_size = 2.0
    scene.collection.objects.link(root)

    for part, verts, faces in meshes:
        mesh = bpy.data.meshes.new(part.name)
        mesh.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
        mesh.validate()
        mesh.update()
        mesh.materials.append(mats[part.mat])
        obj = bpy.data.objects.new(part.name, mesh)
        colls[part.group].objects.link(obj)
        obj.parent = root
        # 圆柱/圆锥侧面平滑（底面/顶面保持平）
        if part.kind in ("cylinder", "cone"):
            for poly in mesh.polygons:
                poly.use_smooth = len(poly.vertices) == 4 or part.kind == "cone" and len(poly.vertices) == 3
            try:
                mesh.set_sharp_from_angle(angle=math.radians(40))
            except Exception:
                pass

    # ---------- 相机 ----------
    cam_data = bpy.data.cameras.new("Camera_BYCampus")
    cam_data.lens = 50
    cam_data.clip_end = 2000.0
    cam = bpy.data.objects.new("Camera_BYCampus", cam_data)
    scene.collection.objects.link(cam)
    cam.location = Vector((105.0, -120.0, 78.0))
    target = Vector((0.0, 0.0, 3.5))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam

    # ---------- 灯光 ----------
    sun_data = bpy.data.lights.new("Sun_BYCampus", type="SUN")
    sun_data.energy = 3.2
    sun_data.angle = math.radians(3.0)
    sun = bpy.data.objects.new("Sun_BYCampus", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(52.0), 0.0, math.radians(35.0))

    # 天光（世界背景）
    world = bpy.data.worlds.new("World_BYCampus")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.80, 0.86, 0.93, 1.0)
        bg.inputs[1].default_value = 1.0
    scene.world = world

    scene.render.resolution_x = opts["res_x"]
    scene.render.resolution_y = opts["res_y"]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    return scene, parts, meshes


def set_engine(scene, engine):
    scene.render.engine = engine
    if engine == "CYCLES":
        scene.cycles.samples = 32
        scene.cycles.device = "CPU"
    else:
        try:
            scene.eevee.taa_render_samples = 32
        except Exception:
            pass


def main():
    opts = parse_args()
    os.makedirs(opts["outdir"], exist_ok=True)
    os.makedirs(opts["renders"], exist_ok=True)

    scene, parts, meshes = build_scene(opts)
    print(f"[blender] 图元 {len(parts)} 个，分组 {len({p.group for p in parts})} 个")

    # ---- glTF (.glb) ----
    glb_path = os.path.join(opts["outdir"], opts["name"] + ".glb")
    try:
        bpy.ops.export_scene.gltf(filepath=glb_path, export_format="GLB")
        print(f"[blender] glb -> {glb_path}")
    except Exception as e:                      # 导出器不可用时不影响其余流程
        print(f"[blender] glb 导出失败: {e}")

    # ---- .blend ----
    blend_path = os.path.join(opts["outdir"], opts["name"] + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[blender] blend -> {blend_path}")

    # ---- 渲染 ----
    if opts["render"]:
        png_path = os.path.join(opts["renders"], "blender_render.png")
        scene.render.filepath = png_path
        engines = ["BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"]
        for eng in engines:
            try:
                set_engine(scene, eng)
                bpy.ops.render.render(write_still=True)
                print(f"[blender] render ({eng}) -> {png_path}")
                break
            except Exception as e:
                print(f"[blender] 引擎 {eng} 渲染失败: {e}")
        else:
            print("[blender] 所有渲染引擎均失败，请在有图形界面的 Blender 里打开 .blend 手动渲染")


if __name__ == "__main__":
    main()
