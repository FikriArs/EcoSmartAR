"""Render studio preview images of EcoSmartAR bins and 12 trash items in Blender 4.4.

Run headless:
    "C:\\Program Files\\Blender Foundation\\Blender 4.4\\blender.exe" -b -P render_previews.py
"""

from __future__ import annotations

import math
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(r"E:\EcoSmartAR")
BINS_BLEND = ROOT / "Source_Files" / "Blender" / "EcoSmartAR_Bins.blend"
TRASH_BLEND = ROOT / "Source_Files" / "Blender" / "EcoSmartAR_TrashItems.blend"
PREVIEWS_DIR = ROOT / "Docs" / "images"


def setup_studio(engine: str = "BLENDER_EEVEE_NEXT") -> tuple[bpy.types.Object, bpy.types.Object]:
    """Configure neutral bright studio lighting, ground plane, and targeted camera."""
    scene = bpy.context.scene
    scene.render.engine = engine
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    if engine == "BLENDER_EEVEE_NEXT":
        scene.eevee.taa_render_samples = 32
    elif engine == "CYCLES":
        scene.cycles.samples = 32
        scene.cycles.use_denoising = True

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -0.35

    # Clean neutral light studio world
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.72, 0.76, 0.80, 1.0)
    bg.inputs["Strength"].default_value = 0.55

    # Ground studio floor
    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Studio_Floor"
    mat_floor = bpy.data.materials.new("Mat_StudioFloor")
    mat_floor.use_nodes = True
    bsdf = mat_floor.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.62, 0.65, 0.68, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.75
    floor.data.materials.append(mat_floor)

    # 3-point area lighting
    def add_area(name: str, loc: tuple[float, float, float], energy: float, size: float, target: Vector) -> None:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        bpy.context.collection.objects.link(lobj)
        lobj.location = loc
        direction = (target - Vector(loc)).normalized()
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    origin = Vector((0.0, 0.0, 0.35))
    add_area("KeyLight", (1.6, -2.2, 2.3), 105.0, 1.8, origin)
    add_area("FillLight", (-2.0, -1.8, 1.4), 52.0, 2.2, origin)
    add_area("RimLight", (0.2, 2.4, 2.0), 80.0, 2.0, origin)

    # Camera + TrackTo target
    target = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target)
    target.location = (0.0, 0.0, 0.42)

    cam_data = bpy.data.cameras.new("PreviewCamera")
    cam_data.lens = 45.0
    cam = bpy.data.objects.new("PreviewCamera", cam_data)
    bpy.context.collection.objects.link(cam)
    con = cam.constraints.new(type="TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    scene.camera = cam

    return cam, target


def render_bins_previews() -> None:
    """Open EcoSmartAR_Bins.blend and render front + angled previews."""
    bpy.ops.wm.open_mainfile(filepath=str(BINS_BLEND))
    cam, target = setup_studio("BLENDER_EEVEE_NEXT")

    # 1. Front slightly-elevated view
    target.location = (0.0, 0.0, 0.44)
    cam.location = (0.0, -2.35, 0.72)
    cam.data.lens = 48.0
    bpy.context.scene.render.filepath = str(PREVIEWS_DIR / "preview_bins_front.png")
    bpy.ops.render.render(write_still=True)

    # 2. 3/4 perspective view showing dome hoods, T-feet, and hollow mouths
    target.location = (0.0, 0.0, 0.43)
    cam.location = (1.55, -1.85, 1.05)
    cam.data.lens = 45.0
    bpy.context.scene.render.filepath = str(PREVIEWS_DIR / "preview_bins_angle.png")
    bpy.ops.render.render(write_still=True)


def render_trash_preview() -> None:
    """Open EcoSmartAR_TrashItems.blend and render organized 3-row showcase."""
    bpy.ops.wm.open_mainfile(filepath=str(TRASH_BLEND))
    cam, target = setup_studio("BLENDER_EEVEE_NEXT")

    # Add subtle colored plinth strips behind/under the 3 category rows for visual clarity
    row_specs = [
        ("Row_Organik", 0.25, (0.04, 0.22, 0.08, 1.0)),
        ("Row_Anorganik", 0.00, (0.55, 0.35, 0.03, 1.0)),
        ("Row_B3", -0.25, (0.45, 0.05, 0.06, 1.0)),
    ]
    for rname, ry, rgba in row_specs:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.015, ry, -0.004))
        pad = bpy.context.active_object
        pad.name = rname
        pad.scale = (1.02, 0.20, 0.008)
        mat = bpy.data.materials.new(f"Mat_{rname}")
        mat.use_nodes = True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgba
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.72
        pad.data.materials.append(mat)

    target.location = (0.015, -0.01, 0.05)
    cam.location = (0.015, -1.26, 0.86)
    cam.data.lens = 45.0
    bpy.context.scene.render.filepath = str(PREVIEWS_DIR / "preview_trash_items.png")
    bpy.ops.render.render(write_still=True)


def main() -> None:
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    render_bins_previews()
    render_trash_preview()
    print("Rendered all 3 preview images.")


if __name__ == "__main__":
    main()
