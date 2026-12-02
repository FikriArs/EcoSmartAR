"""Build the EcoSmartAR 3-bin campus waste station (Organik, Anorganik, B3) in Blender 4.4.

Run headless:
    "C:\\Program Files\\Blender Foundation\\Blender 4.4\\blender.exe" -b -P build_bins.py
"""

from __future__ import annotations

import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(r"E:\EcoSmartAR")
TEX_DIR = ROOT / "Assets_3D_2D" / "Models_3D" / "Textures"
OUT_BINS_DIR = ROOT / "Assets_3D_2D" / "Models_3D" / "Bins"
OUT_BLEND = ROOT / "Source_Files" / "Blender" / "EcoSmartAR_Bins.blend"

BIN_SPECS = [
    {
        "name": "Bin_Organik",
        "x": -0.45,
        "hex": (27 / 255, 107 / 255, 47 / 255, 1.0),
        "tex": "Tex_Bin_Organik.png",
    },
    {
        "name": "Bin_Anorganik",
        "x": 0.00,
        "hex": (217 / 255, 155 / 255, 22 / 255, 1.0),
        "tex": "Tex_Bin_Anorganik.png",
    },
    {
        "name": "Bin_B3",
        "x": 0.45,
        "hex": (184 / 255, 29 / 255, 36 / 255, 1.0),
        "tex": "Tex_Bin_B3.png",
    },
]


def clear_scene() -> None:
    """Remove all objects, meshes, materials, and images from the scene."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_smooth_with_angle(obj: bpy.types.Object, angle_deg: float = 38.0) -> None:
    """Apply smooth shading while keeping crisp creases above angle_deg (Blender 4.4 safe)."""
    mesh = obj.data
    for poly in mesh.polygons:
        poly.use_smooth = True
    # Mark sharp edges using bmesh angle test
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.edges.ensure_lookup_table()
    thresh = math.radians(angle_deg)
    for edge in bm.edges:
        if len(edge.link_faces) == 2:
            ang = edge.link_faces[0].normal.angle(edge.link_faces[1].normal, 0.0)
            edge.smooth = ang < thresh
        else:
            edge.smooth = False
    bm.to_mesh(mesh)
    bm.free()
    # Add EdgeSplit modifier only if needed? No, custom split normals via sharp edges work natively in FBX!
    # In Blender 4.4, shade_smooth_by_angle sets sharp edges cleanly:
    mesh.update()


def srgb_to_linear_channel(c: float) -> float:
    """Convert a single 0..1 sRGB color channel to linear RGB for Blender Principled BSDF."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def srgb_to_linear(rgba: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    """Convert an sRGB RGBA tuple to linear RGBA."""
    return (
        srgb_to_linear_channel(rgba[0]),
        srgb_to_linear_channel(rgba[1]),
        srgb_to_linear_channel(rgba[2]),
        rgba[3],
    )


def make_solid_material(name: str, rgba: tuple[float, float, float, float], roughness: float = 0.22, metallic: float = 0.0) -> bpy.types.Material:
    """Create a Principled BSDF solid color material (expecting sRGB input)."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb_to_linear(rgba)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def make_textured_material(name: str, tex_path: Path, roughness: float = 0.22) -> bpy.types.Material:
    """Create a Principled BSDF material driven by an image texture."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness

    tex_node = nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(tex_path), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    tex_node.image = img
    tex_node.extension = "EXTEND"
    tex_node.location = (-320, 260)
    links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def build_bucket_mesh(
    name: str,
    mat_label: bpy.types.Material,
    mat_solid: bpy.types.Material,
    mat_inner: bpy.types.Material,
    mat_bracket: bpy.types.Material,
) -> bpy.types.Object:
    """Build a hollow tapered cylindrical bin bucket with flange rim and side mounting brackets."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    obj.data.materials.append(mat_label)   # slot 0: outer label wall
    obj.data.materials.append(mat_solid)   # slot 1: collar flange & outer bottom
    obj.data.materials.append(mat_inner)   # slot 2: shaded hollow interior
    obj.data.materials.append(mat_bracket) # slot 3: side mounting lugs

    bm = bmesh.new()
    n_seg = 36

    # Profile points (radius, z) from outer bottom -> outer top flange -> inner wall -> inner floor
    # Outer label zone is indices 1..3 (z = 0.145 .. 0.585)
    profile = [
        (0.146, 0.140, 1),  # 0: bottom outer bevel
        (0.152, 0.150, 0),  # 1: wall start (v=0)
        (0.168, 0.365, 0),  # 2: wall mid
        (0.183, 0.582, 0),  # 3: wall top (v=1)
        (0.201, 0.590, 1),  # 4: flange underside
        (0.204, 0.634, 1),  # 5: flange outer lip
        (0.193, 0.640, 1),  # 6: rim top outer
        (0.180, 0.640, 2),  # 7: rim top inner
        (0.171, 0.585, 2),  # 8: inner upper wall
        (0.141, 0.162, 2),  # 9: inner floor corner
    ]

    rings = []
    # Angles start at -pi (back +Y) and go around so front (-Y) is at index n_seg // 2
    # Wait: let's parameterize angle phi where x = r * sin(phi), y = -r * cos(phi)
    # phi = 0 is front (-Y). Let's start at phi = -pi so back (+Y) is the seam!
    for r, z, _ in profile:
        ring = []
        for i in range(n_seg):
            phi = -math.pi + (2.0 * math.pi * i) / n_seg
            x = r * math.sin(phi)
            y = -r * math.cos(phi)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    outer_bot_center = bm.verts.new((0.0, 0.0, 0.140))
    inner_bot_center = bm.verts.new((0.0, 0.0, 0.160))

    # Side quads between consecutive profile rings
    for r_idx in range(len(profile) - 1):
        mat_slot = profile[r_idx][2]
        # Use wall label slot if both rings or lower ring is 0 and upper is <= 3
        if r_idx in (1, 2):
            mat_slot = 0
        elif r_idx in (0, 3, 4, 5):
            mat_slot = 1
        else:
            mat_slot = 2
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            v0 = rings[r_idx][i]
            v1 = rings[r_idx][ni]
            v2 = rings[r_idx + 1][ni]
            v3 = rings[r_idx + 1][i]
            f = bm.faces.new((v0, v1, v2, v3))
            f.material_index = mat_slot

    # Cap outer bottom & inner floor
    for i in range(n_seg):
        ni = (i + 1) % n_seg
        f_out = bm.faces.new((outer_bot_center, rings[0][ni], rings[0][i]))
        f_out.material_index = 1
        f_in = bm.faces.new((inner_bot_center, rings[-1][i], rings[-1][ni]))
        f_in.material_index = 2

    # Add two subtle black side mounting brackets at X = ±0.188, Z = 0.45
    for side in (-1.0, 1.0):
        bx_in = side * 0.174
        bx_out = side * 0.214
        by = 0.024
        bz0, bz1 = 0.425, 0.475
        v_coords = [
            (bx_in, -by, bz0), (bx_in, by, bz0), (bx_in, by, bz1), (bx_in, -by, bz1),
            (bx_out, -by * 0.75, bz0 + 0.008), (bx_out, by * 0.75, bz0 + 0.008),
            (bx_out, by * 0.75, bz1 - 0.008), (bx_out, -by * 0.75, bz1 - 0.008),
        ]
        bv = [bm.verts.new(c) for c in v_coords]
        quads = [
            (0, 1, 2, 3), (4, 7, 6, 5),
            (0, 4, 5, 1), (1, 5, 6, 2),
            (2, 6, 7, 3), (3, 7, 4, 0),
        ]
        for q in quads:
            fb = bm.faces.new([bv[k] for k in q])
            fb.material_index = 3

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Cylindrical UV map for outer label faces (slot 0) and clean default UVs for others
    uv_layer = bm.loops.layers.uv.new("UVMap")
    z_min, z_max = 0.150, 0.582
    for face in bm.faces:
        if face.material_index == 0:
            us = []
            for loop in face.loops:
                co = loop.vert.co
                phi = math.atan2(co.x, -co.y)  # -pi .. pi, 0 at front (-Y)
                u = 0.5 + phi / (2.0 * math.pi)
                us.append(u)
            # Fix seam wrap across the back (+Y)
            span_fix = (max(us) - min(us)) > 0.5
            for loop, u in zip(face.loops, us):
                if span_fix and u < 0.25:
                    u += 1.0
                v = (loop.vert.co.z - z_min) / (z_max - z_min)
                loop[uv_layer].uv = (u, max(0.0, min(1.0, v)))
        else:
            for loop in face.loops:
                loop[uv_layer].uv = (0.02, 0.02)

    bm.to_mesh(mesh)
    bm.free()
    set_smooth_with_angle(obj, 38.0)
    return obj


def build_hood_lid_mesh(
    name: str,
    mat_solid: bpy.types.Material,
    mat_inner: bpy.types.Material,
) -> bpy.types.Object:
    """Build a thick manifold domed hood lid with a front arched throw-in mouth opening."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_solid)  # slot 0
    obj.data.materials.append(mat_inner)  # slot 1

    bm = bmesh.new()
    n_seg = 36
    # Mouth opening spans indices around front (phi = 0 is index 18)
    # With n_seg=36 (10 deg/step), indices 15..21 span -30..+30 deg (7 verts -> 6 segments = 60 deg arc)
    mouth_start = 15
    mouth_end = 21  # faces i in [15..20] are omitted on lower rings

    # Outer dome rings (r, z) starting from z=0.630 (flared lip overlapping bucket collar)
    outer_profile = [
        (0.209, 0.630),  # 0: bottom outer lip
        (0.205, 0.652),  # 1: lower skirt
        (0.197, 0.695),  # 2: mid skirt
        (0.184, 0.742),  # 3: arch top level
        (0.158, 0.788),  # 4: upper shoulder
        (0.118, 0.824),  # 5: upper dome
        (0.064, 0.845),  # 6: dome crown
    ]
    wall = 0.011
    inner_profile = [
        (0.197, 0.630),  # 0: bottom inner lip
        (0.194, 0.652),  # 1
        (0.186, 0.695),  # 2
        (0.173, 0.742),  # 3
        (0.147, 0.786),  # 4
        (0.108, 0.818),  # 5
        (0.056, 0.836),  # 6
    ]

    def make_rings(prof):
        res = []
        for r_idx, (r, z) in enumerate(prof):
            ring = []
            for i in range(n_seg):
                phi = -math.pi + (2.0 * math.pi * i) / n_seg
                # Gentle arch lift at ring 3 over the front opening
                z_mod = z
                if r_idx == 3 and mouth_start <= i <= mouth_end:
                    t = (i - mouth_start) / (mouth_end - mouth_start)  # 0..1
                    arch = math.sin(t * math.pi)
                    z_mod += 0.022 * arch
                ring.append(bm.verts.new((r * math.sin(phi), -r * math.cos(phi), z_mod)))
            res.append(ring)
        return res

    out_rings = make_rings(outer_profile)
    in_rings = make_rings(inner_profile)
    out_apex = bm.verts.new((0.0, 0.0, 0.854))
    in_apex = bm.verts.new((0.0, 0.0, 0.843))

    def is_mouth_face(r_idx: int, i: int) -> bool:
        return r_idx < 3 and (mouth_start <= i < mouth_end)

    # Outer & inner dome quads
    for r_idx in range(len(outer_profile) - 1):
        for i in range(n_seg):
            if is_mouth_face(r_idx, i):
                continue
            ni = (i + 1) % n_seg
            fo = bm.faces.new((
                out_rings[r_idx][i],
                out_rings[r_idx][ni],
                out_rings[r_idx + 1][ni],
                out_rings[r_idx + 1][i],
            ))
            fo.material_index = 0

            fi = bm.faces.new((
                in_rings[r_idx][ni],
                in_rings[r_idx][i],
                in_rings[r_idx + 1][i],
                in_rings[r_idx + 1][ni],
            ))
            fi.material_index = 1

    # Apex fans
    for i in range(n_seg):
        ni = (i + 1) % n_seg
        fo = bm.faces.new((out_rings[-1][i], out_rings[-1][ni], out_apex))
        fo.material_index = 0
        fi = bm.faces.new((in_rings[-1][ni], in_rings[-1][i], in_apex))
        fi.material_index = 1

    # Stitch manifold thickness faces around:
    # 1. Bottom rim (excluding front mouth gap)
    for i in range(n_seg):
        if mouth_start <= i < mouth_end:
            continue
        ni = (i + 1) % n_seg
        fb = bm.faces.new((in_rings[0][i], in_rings[0][ni], out_rings[0][ni], out_rings[0][i]))
        fb.material_index = 0

    # 2. Left & right vertical jambs of mouth (r_idx 0..2 at i=mouth_start and i=mouth_end)
    for r_idx in range(3):
        fl = bm.faces.new((
            out_rings[r_idx][mouth_start],
            out_rings[r_idx + 1][mouth_start],
            in_rings[r_idx + 1][mouth_start],
            in_rings[r_idx][mouth_start],
        ))
        fl.material_index = 0
        fr = bm.faces.new((
            in_rings[r_idx][mouth_end],
            in_rings[r_idx + 1][mouth_end],
            out_rings[r_idx + 1][mouth_end],
            out_rings[r_idx][mouth_end],
        ))
        fr.material_index = 0

    # 3. Top arch lintel of mouth (r_idx=3, i in mouth_start..mouth_end-1)
    for i in range(mouth_start, mouth_end):
        ni = i + 1
        fa = bm.faces.new((
            out_rings[3][i],
            out_rings[3][ni],
            in_rings[3][ni],
            in_rings[3][i],
        ))
        fa.material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        for loop in face.loops:
            loop[uv_layer].uv = (0.5, 0.5)

    bm.to_mesh(mesh)
    bm.free()
    set_smooth_with_angle(obj, 42.0)
    return obj


def add_cylinder_tube(
    bm: bmesh.types.BMesh,
    p1: Vector,
    p2: Vector,
    radius: float,
    segments: int = 16,
    mat_idx: int = 0,
) -> None:
    """Append a capped cylindrical tube segment from p1 to p2 into bmesh."""
    vec = p2 - p1
    length = vec.length
    if length < 1e-6:
        return
    z_axis = vec.normalized()
    up = Vector((0, 0, 1)) if abs(z_axis.z) < 0.99 else Vector((1, 0, 0))
    x_axis = up.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()

    ring1, ring2 = [], []
    for i in range(segments):
        ang = (2.0 * math.pi * i) / segments
        offset = (x_axis * math.cos(ang) + y_axis * math.sin(ang)) * radius
        ring1.append(bm.verts.new(p1 + offset))
        ring2.append(bm.verts.new(p2 + offset))

    for i in range(segments):
        ni = (i + 1) % segments
        f = bm.faces.new((ring1[i], ring1[ni], ring2[ni], ring2[i]))
        f.material_index = mat_idx

    f1 = bm.faces.new(list(reversed(ring1)))
    f1.material_index = mat_idx
    f2 = bm.faces.new(ring2)
    f2.material_index = mat_idx


def build_stand_frame(mat_steel: bpy.types.Material, mat_rubber: bpy.types.Material) -> bpy.types.Object:
    """Build the black tubular steel rack matching the campus bin stand."""
    mesh = bpy.data.meshes.new("Stand_Frame_Mesh")
    obj = bpy.data.objects.new("Stand_Frame", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_steel)   # slot 0
    obj.data.materials.append(mat_rubber)  # slot 1

    bm = bmesh.new()
    r_main = 0.017
    r_foot_cap = 0.022

    # Outer left/right posts (X = ±0.68, Z = 0.024 .. 0.475)
    for x in (-0.68, 0.68):
        add_cylinder_tube(bm, Vector((x, 0.0, 0.022)), Vector((x, 0.0, 0.475)), r_main, 16, 0)
        # Top cap
        add_cylinder_tube(bm, Vector((x, 0.0, 0.470)), Vector((x, 0.0, 0.482)), r_main * 1.12, 16, 1)
        # T-foot bar resting on ground (center at Z=0.022 so radius 0.022 rubber caps touch Z=0.0)
        add_cylinder_tube(bm, Vector((x, -0.23, 0.022)), Vector((x, 0.23, 0.022)), r_main, 16, 0)
        # Front & back rubber foot pads touching Z=0.000
        add_cylinder_tube(bm, Vector((x, -0.245, 0.022)), Vector((x, -0.215, 0.022)), r_foot_cap, 16, 1)
        add_cylinder_tube(bm, Vector((x, 0.215, 0.022)), Vector((x, 0.245, 0.022)), r_foot_cap, 16, 1)

    # Lower horizontal crossbar spanning full rack (Z = 0.105)
    add_cylinder_tube(bm, Vector((-0.68, 0.0, 0.105)), Vector((0.68, 0.0, 0.105)), r_main, 16, 0)

    # Two inner divider posts between the 3 bins (X = ±0.225, Z = 0.105 .. 0.475)
    for x in (-0.225, 0.225):
        add_cylinder_tube(bm, Vector((x, 0.0, 0.105)), Vector((x, 0.0, 0.475)), r_main, 16, 0)
        add_cylinder_tube(bm, Vector((x, 0.0, 0.470)), Vector((x, 0.0, 0.482)), r_main * 1.12, 16, 1)

    # Mid-height side mounting pins connecting posts to each bin's side brackets (Z = 0.45)
    # Bin centers: -0.45, 0.00, +0.45. Posts: -0.68, -0.225, +0.225, +0.68
    pin_spans = [
        (-0.68, -0.64), (-0.26, -0.225),  # Organik left/right
        (-0.225, -0.19), (0.19, 0.225),   # Anorganik left/right
        (0.225, 0.26), (0.64, 0.68),      # B3 left/right
    ]
    for x0, x1 in pin_spans:
        add_cylinder_tube(bm, Vector((x0, 0.0, 0.45)), Vector((x1, 0.0, 0.45)), 0.012, 12, 0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        for loop in face.loops:
            loop[uv_layer].uv = (0.5, 0.5)

    bm.to_mesh(mesh)
    bm.free()
    set_smooth_with_angle(obj, 38.0)
    return obj


def export_fbx(objects: list[bpy.types.Object], filepath: Path) -> None:
    """Export only the given objects to a Unity-ready FBX file."""
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(
        filepath=str(filepath),
        use_selection=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        bake_space_transform=True,
        object_types={"EMPTY", "MESH"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        path_mode="COPY",
        embed_textures=True,
    )


def count_tris(obj: bpy.types.Object) -> int:
    """Return total triangle count for a mesh object."""
    if obj.type != "MESH":
        return 0
    return sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)


def main() -> None:
    clear_scene()
    OUT_BINS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)

    mat_steel = make_solid_material("Mat_Stand_Steel", (0.04, 0.045, 0.05, 1.0), roughness=0.40, metallic=0.65)
    mat_rubber = make_solid_material("Mat_Stand_Rubber", (0.018, 0.018, 0.02, 1.0), roughness=0.78, metallic=0.0)

    root_empty = bpy.data.objects.new("EcoSmartAR_BinsSet", None)
    root_empty.empty_display_type = "PLAIN_AXES"
    bpy.context.collection.objects.link(root_empty)

    stand = build_stand_frame(mat_steel, mat_rubber)
    stand.parent = root_empty

    all_set_objects = [root_empty, stand]
    bins_created = []

    for spec in BIN_SPECS:
        name = spec["name"]
        rgba = spec["hex"]
        inner_rgba = (rgba[0] * 0.45, rgba[1] * 0.45, rgba[2] * 0.45, 1.0)

        mat_label = make_textured_material(f"Mat_{name}_Label", TEX_DIR / spec["tex"], roughness=0.22)
        mat_solid = make_solid_material(f"Mat_{name}_Solid", rgba, roughness=0.20)
        mat_inner = make_solid_material(f"Mat_{name}_Inner", inner_rgba, roughness=0.48)

        bucket = build_bucket_mesh(name, mat_label, mat_solid, mat_inner, mat_steel)
        bucket.location = (spec["x"], 0.0, 0.0)
        bucket.parent = root_empty

        lid = build_hood_lid_mesh(f"{name}_Lid", mat_solid, mat_inner)
        # Pivot at bucket collar height (0, 0, 0.64) or keep local origin at (0,0,0) relative to bucket
        # Shifting lid vertices down by -0.64 so lid object location is (0, 0, 0.64) makes rotation in Unity intuitive!
        for v in lid.data.vertices:
            v.co.z -= 0.64
        lid.location = (0.0, 0.0, 0.64)
        lid.parent = bucket

        all_set_objects.extend([bucket, lid])
        bins_created.append((name, bucket, lid))
        print(f"TRIS {name}: bucket={count_tris(bucket)}, lid={count_tris(lid)}, total={count_tris(bucket)+count_tris(lid)}")

    print(f"TRIS Stand_Frame: {count_tris(stand)}")

    # Pack external images into .blend and save master .blend
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    # 1. Export combined 3-bin stand assembly
    export_fbx(all_set_objects, OUT_BINS_DIR / "EcoSmartAR_3Bins_OnStand.fbx")

    # 2. Export standalone stand
    export_fbx([stand], OUT_BINS_DIR / "Stand_3Bin.fbx")

    # 3. Export each single bin centered at (0,0,0) with bottom resting on Z=0
    for name, bucket, lid in bins_created:
        dup_bucket = bucket.copy()
        dup_bucket.data = bucket.data.copy()
        dup_bucket.name = name + "_Single"
        dup_bucket.parent = None
        dup_bucket.location = (0.0, 0.0, 0.0)
        for v in dup_bucket.data.vertices:
            v.co.z -= 0.14  # shift bottom from 0.14 to Z=0.0
        bpy.context.collection.objects.link(dup_bucket)

        dup_lid = lid.copy()
        dup_lid.data = lid.data.copy()
        dup_lid.name = name + "_Lid_Single"
        dup_lid.parent = dup_bucket
        dup_lid.location = (0.0, 0.0, 0.50)  # 0.64 - 0.14 = 0.50
        bpy.context.collection.objects.link(dup_lid)

        export_fbx([dup_bucket, dup_lid], OUT_BINS_DIR / f"{name}.fbx")

        bpy.data.objects.remove(dup_lid, do_unlink=True)
        bpy.data.objects.remove(dup_bucket, do_unlink=True)

    print("Successfully built .blend and exported all bin FBX files.")


if __name__ == "__main__":
    main()
