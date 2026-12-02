"""Render 256x256 transparent RGBA UI thumbnails for all 3 bins and 12 trash items.

Run headless:
    "C:\\Program Files\\Blender Foundation\\Blender 4.4\\blender.exe" -b -P render_thumbnails.py
"""

from __future__ import annotations

import math
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(r"E:\EcoSmartAR")
BINS_BLEND = ROOT / "Source_Files" / "Blender" / "EcoSmartAR_Bins.blend"
TRASH_BLEND = ROOT / "Source_Files" / "Blender" / "EcoSmartAR_TrashItems.blend"
OUT_DIR = ROOT / "Assets_3D_2D" / "Sprites_2D" / "Thumbnails_3D"


def setup_thumb_scene() -> tuple[bpy.types.Object, bpy.types.Object]:
    """Configure transparent RGBA studio rendering for square 256x256 icons."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 256
    scene.render.resolution_y = 256
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.eevee.taa_render_samples = 24

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.25

    world = bpy.data.worlds.new("ThumbWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.8, 0.82, 0.85, 1.0)
    bg.inputs["Strength"].default_value = 0.60

    def add_area(name: str, loc: tuple[float, float, float], energy: float, size: float) -> bpy.types.Object:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        bpy.context.collection.objects.link(lobj)
        lobj.location = loc
        direction = (Vector((0, 0, 0)) - Vector(loc)).normalized()
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lobj

    add_area("KeyLight", (1.4, -2.0, 2.0), 95.0, 1.8)
    add_area("FillLight", (-1.8, -1.6, 1.2), 50.0, 2.0)
    add_area("RimLight", (0.2, 2.0, 1.8), 70.0, 1.8)

    target = bpy.data.objects.new("ThumbTarget", None)
    bpy.context.collection.objects.link(target)

    cam_data = bpy.data.cameras.new("ThumbCam")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("ThumbCam", cam_data)
    bpy.context.collection.objects.link(cam)
    con = cam.constraints.new(type="TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    scene.camera = cam

    return cam, target


def frame_objects(cam: bpy.types.Object, target: bpy.types.Object, objs: list[bpy.types.Object], view_dir: Vector) -> None:
    """Compute world-space bounding sphere/box of objs and position camera neatly."""
    bpy.context.view_layer.update()
    pts = []
    for o in objs:
        if o.type != "MESH":
            continue
        for corner in o.bound_box:
            pts.append(o.matrix_world @ Vector(corner))

    min_v = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    max_v = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center = 0.5 * (min_v + max_v)
    extents = max_v - min_v
    radius = 0.5 * extents.length

    target.location = center
    dist = (radius / math.tan(math.radians(17.5))) * 1.12
    cam.location = center + view_dir.normalized() * dist


def render_bin_thumbs() -> None:
    bpy.ops.wm.open_mainfile(filepath=str(BINS_BLEND))
    cam, target = setup_thumb_scene()

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    for bin_name in ("Bin_Organik", "Bin_Anorganik", "Bin_B3"):
        for o in mesh_objs:
            o.hide_render = True
        pair = [o for o in mesh_objs if o.name in (bin_name, f"{bin_name}_Lid")]
        for o in pair:
            o.hide_render = False

        frame_objects(cam, target, pair, Vector((0.42, -1.0, 0.36)))
        bpy.context.scene.render.filepath = str(OUT_DIR / f"Thumb_{bin_name}.png")
        bpy.ops.render.render(write_still=True)


def render_trash_thumbs() -> None:
    bpy.ops.wm.open_mainfile(filepath=str(TRASH_BLEND))
    cam, target = setup_thumb_scene()

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    for item in mesh_objs:
        for o in mesh_objs:
            o.hide_render = True
        item.hide_render = False

        # Slightly higher angle for flat items (fish bone, dry leaf, cardboard box)
        if any(k in item.name for k in ("TulangIkan", "DaunKering", "KardusBekas")):
            vdir = Vector((0.35, -1.0, 0.85))
        else:
            vdir = Vector((0.36, -1.0, 0.42))

        frame_objects(cam, target, [item], vdir)
        bpy.context.scene.render.filepath = str(OUT_DIR / f"Thumb_{item.name}.png")
        bpy.ops.render.render(write_still=True)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_bin_thumbs()
    render_trash_thumbs()
    print(f"Rendered 15 transparent thumbnails in {OUT_DIR}")


if __name__ == "__main__":
    main()
