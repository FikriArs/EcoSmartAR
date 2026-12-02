"""Build 12 cohesive low-poly 3D trash items for EcoSmartAR (Organik, Anorganik, B3).

Run headless:
    "C:\\Program Files\\Blender Foundation\\Blender 4.4\\blender.exe" -b -P build_trash_items.py
"""

from __future__ import annotations

import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

ROOT = Path(r"E:\EcoSmartAR")
TEX_DIR = ROOT / "Assets_3D_2D" / "Models_3D" / "Textures"
OUT_TRASH_DIR = ROOT / "Assets_3D_2D" / "Models_3D" / "TrashItems"
OUT_BLEND = ROOT / "Source_Files" / "Blender" / "EcoSmartAR_TrashItems.blend"


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def set_smooth_with_angle(obj: bpy.types.Object, angle_deg: float = 40.0) -> None:
    """Apply smooth shading with sharp creases above angle_deg."""
    mesh = obj.data
    for poly in mesh.polygons:
        poly.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(mesh)
    thresh = math.radians(angle_deg)
    for edge in bm.edges:
        if len(edge.link_faces) == 2:
            ang = edge.link_faces[0].normal.angle(edge.link_faces[1].normal, 0.0)
            edge.smooth = ang < thresh
        else:
            edge.smooth = False
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def srgb_to_linear_channel(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def make_mat(name: str, rgba: tuple[float, float, float, float], roughness: float = 0.38, metallic: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    lin = (
        srgb_to_linear_channel(rgba[0]),
        srgb_to_linear_channel(rgba[1]),
        srgb_to_linear_channel(rgba[2]),
        rgba[3],
    )
    bsdf.inputs["Base Color"].default_value = lin
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat


def make_tex_mat(name: str, tex_file: str, roughness: float = 0.30, metallic: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    tex = nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(TEX_DIR / tex_file), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    tex.image = img
    tex.extension = "EXTEND"
    tex.location = (-320, 260)
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def finalize_mesh(bm: bmesh.types.BMesh, name: str, materials: list[bpy.types.Material], angle_deg: float = 42.0) -> bpy.types.Object:
    """Recalculate normals, ensure UV layer, shift bottom to Z=0 and center XY, create object."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if not bm.loops.layers.uv:
        uv_layer = bm.loops.layers.uv.new("UVMap")
        for face in bm.faces:
            for loop in face.loops:
                loop[uv_layer].uv = (0.5, 0.5)

    # Normalize origin to XY center and bottom Z = 0
    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    min_z = min(zs)
    for v in bm.verts:
        v.co.x -= cx
        v.co.y -= cy
        v.co.z -= min_z

    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in materials:
        obj.data.materials.append(m)

    bm.to_mesh(mesh)
    bm.free()
    set_smooth_with_angle(obj, angle_deg)
    return obj


def add_revolved_profile(
    bm: bmesh.types.BMesh,
    profile: list[tuple[float, float, int]],
    n_seg: int = 28,
    cyl_uv_z_range: tuple[float, float] | None = None,
    cyl_uv_mat_idx: int = 0,
    cap_bottom: bool = True,
    cap_top: bool = True,
) -> None:
    """Create a revolved mesh from (radius, z, mat_idx) points with clean front-centered cylindrical UVs."""
    uv_layer = bm.loops.layers.uv.verify()
    rings = []
    for r, z, _ in profile:
        ring = []
        for i in range(n_seg):
            phi = -math.pi + (2.0 * math.pi * i) / n_seg
            ring.append(bm.verts.new((r * math.sin(phi), -r * math.cos(phi), z)))
        rings.append(ring)

    for r_idx in range(len(profile) - 1):
        mat_idx = profile[r_idx][2]
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            f = bm.faces.new((rings[r_idx][i], rings[r_idx][ni], rings[r_idx + 1][ni], rings[r_idx + 1][i]))
            f.material_index = mat_idx

            if cyl_uv_z_range and mat_idx == cyl_uv_mat_idx:
                z0, z1 = cyl_uv_z_range
                us = []
                for loop in f.loops:
                    co = loop.vert.co
                    phi = math.atan2(co.x, -co.y)
                    us.append(0.5 + phi / (2.0 * math.pi))
                span_fix = (max(us) - min(us)) > 0.5
                for loop, u in zip(f.loops, us):
                    if span_fix and u < 0.25:
                        u += 1.0
                    v = (loop.vert.co.z - z0) / max(1e-5, (z1 - z0))
                    loop[uv_layer].uv = (u, max(0.0, min(1.0, v)))
            else:
                for loop in f.loops:
                    loop[uv_layer].uv = (0.5, 0.5)

    if cap_bottom and profile[0][0] > 1e-4:
        c_bot = bm.verts.new((0.0, 0.0, profile[0][1]))
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            f = bm.faces.new((c_bot, rings[0][ni], rings[0][i]))
            f.material_index = profile[0][2]
            for loop in f.loops:
                loop[uv_layer].uv = (0.5, 0.5)

    if cap_top and profile[-1][0] > 1e-4:
        c_top = bm.verts.new((0.0, 0.0, profile[-1][1]))
        for i in range(n_seg):
            ni = (i + 1) % n_seg
            f = bm.faces.new((c_top, rings[-1][i], rings[-1][ni]))
            f.material_index = profile[-1][2]
            for loop in f.loops:
                loop[uv_layer].uv = (0.5, 0.5)


def add_box(bm: bmesh.types.BMesh, center: Vector, size: Vector, mat_idx: int = 0, rot: Euler | None = None) -> list[bmesh.types.BMFace]:
    """Append a box mesh to bmesh."""
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    mat_scale = Matrix.Diagonal((size.x, size.y, size.z, 1.0))
    mat_rot = rot.to_matrix().to_4x4() if rot else Matrix.Identity(4)
    mat_trans = Matrix.Translation(center)
    bmesh.ops.transform(bm, matrix=mat_trans @ mat_rot @ mat_scale, verts=verts)
    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        f.material_index = mat_idx
    return faces


# ---------------------------------------------------------------------------
# 1. ORGANIK ITEMS
# ---------------------------------------------------------------------------

def build_kulit_pisang() -> bpy.types.Object:
    """4 arched outward-curling yellow banana peel petals with brown stem and tips."""
    m_yellow = make_mat("Mat_Banana_Yellow", (0.94, 0.74, 0.04, 1.0), roughness=0.45)
    m_cream = make_mat("Mat_Banana_Inner", (0.98, 0.91, 0.68, 1.0), roughness=0.58)
    m_brown = make_mat("Mat_Banana_Brown", (0.24, 0.14, 0.06, 1.0), roughness=0.68)

    bm = bmesh.new()
    # Central top stem nub (z = 0.095 .. 0.138)
    add_revolved_profile(
        bm,
        [
            (0.014, 0.095, 2),
            (0.011, 0.118, 2),
            (0.008, 0.140, 2),
        ],
        n_seg=12,
    )

    # 4 arched petals radiating out at angles (with slight asymmetry)
    petal_angles = [0.1, 1.65, 3.25, 4.78]
    n_steps = 9
    for idx, ang in enumerate(petal_angles):
        ca, sa = math.cos(ang), math.sin(ang)
        perp = Vector((-sa, ca, 0.0))
        rad_dir = Vector((ca, sa, 0.0))

        outer_left, outer_right = [], []
        inner_left, inner_right = [], []
        for s in range(n_steps):
            t = s / (n_steps - 1)  # 0 at stem -> 1 at tip on floor
            # Arch outward & curl up slightly at the tip
            reach = 0.012 + 0.088 * (t ** 0.85) + (0.008 if idx % 2 == 0 else 0.0) * t
            z_base = 0.105 * (1.0 - t) ** 1.25 + 0.014 * math.sin(t * math.pi)
            if t > 0.78:
                z_base += 0.018 * ((t - 0.78) / 0.22) ** 1.4
            half_w = 0.015 * math.sin(0.25 + t * 2.15) + 0.003
            thick = 0.0055 * (1.0 - 0.45 * t)

            center = rad_dir * reach + Vector((0.0, 0.0, z_base))
            # Tangent approx for thickness normal
            up_n = Vector((0.0, 0.0, 1.0)) if t > 0.4 else (rad_dir * 0.4 + Vector((0, 0, 0.9))).normalized()

            outer_left.append(bm.verts.new(center - perp * half_w + up_n * thick))
            outer_right.append(bm.verts.new(center + perp * half_w + up_n * thick))
            inner_left.append(bm.verts.new(center - perp * half_w))
            inner_right.append(bm.verts.new(center + perp * half_w))

        for s in range(n_steps - 1):
            tip_mat = 2 if s >= n_steps - 2 else 0
            f_out = bm.faces.new((outer_left[s], outer_right[s], outer_right[s + 1], outer_left[s + 1]))
            f_out.material_index = tip_mat
            f_in = bm.faces.new((inner_right[s], inner_left[s], inner_left[s + 1], inner_right[s + 1]))
            f_in.material_index = 2 if s >= n_steps - 2 else 1
            f_l = bm.faces.new((inner_left[s], outer_left[s], outer_left[s + 1], inner_left[s + 1]))
            f_l.material_index = tip_mat
            f_r = bm.faces.new((outer_right[s], inner_right[s], inner_right[s + 1], outer_right[s + 1]))
            f_r.material_index = tip_mat

        # Cap start & tip
        bm.faces.new((inner_left[0], inner_right[0], outer_right[0], outer_left[0])).material_index = 0
        bm.faces.new((outer_left[-1], outer_right[-1], inner_right[-1], inner_left[-1])).material_index = 2

    return finalize_mesh(bm, "Item_Organik_KulitPisang", [m_yellow, m_cream, m_brown])


def build_sisa_apel() -> bpy.types.Object:
    """Bitten apple core with glossy red top/bottom, cream core, seeds, stem, and green leaf."""
    m_red = make_mat("Mat_Apple_Red", (0.78, 0.08, 0.09, 1.0), roughness=0.22)
    m_core = make_mat("Mat_Apple_Core", (0.95, 0.87, 0.68, 1.0), roughness=0.58)
    m_stem = make_mat("Mat_Apple_Stem", (0.28, 0.16, 0.07, 1.0), roughness=0.65)
    m_leaf = make_mat("Mat_Apple_Leaf", (0.18, 0.60, 0.12, 1.0), roughness=0.40)

    bm = bmesh.new()
    profile = [
        (0.018, 0.000, 0),
        (0.044, 0.012, 0),
        (0.052, 0.028, 0),
        (0.042, 0.040, 1),
        (0.018, 0.052, 1),
        (0.014, 0.072, 1),
        (0.018, 0.092, 1),
        (0.044, 0.104, 0),
        (0.054, 0.118, 0),
        (0.042, 0.134, 0),
        (0.014, 0.130, 0),
        (0.005, 0.125, 2),
    ]
    add_revolved_profile(bm, profile, n_seg=24, cap_bottom=True, cap_top=True)

    # Stem sticking out of top dimple
    add_revolved_profile(
        bm,
        [
            (0.0045, 0.124, 2),
            (0.0050, 0.148, 2),
            (0.0040, 0.166, 2),
        ],
        n_seg=10,
    )

    # Small angled green leaf on stem
    leaf_pts = [
        Vector((0.004, 0.0, 0.146)),
        Vector((0.024, 0.014, 0.156)),
        Vector((0.048, 0.008, 0.162)),
        Vector((0.024, -0.012, 0.153)),
    ]
    top_v = [bm.verts.new(p + Vector((0, 0, 0.003))) for p in leaf_pts]
    bot_v = [bm.verts.new(p) for p in leaf_pts]
    bm.faces.new(top_v).material_index = 3
    bm.faces.new(list(reversed(bot_v))).material_index = 3
    for i in range(4):
        ni = (i + 1) % 4
        bm.faces.new((bot_v[i], bot_v[ni], top_v[ni], top_v[i])).material_index = 3

    # Tiny dark seeds embedded on core sides
    for ang in (0.3, 2.4, 4.5):
        pos = Vector((0.015 * math.cos(ang), 0.015 * math.sin(ang), 0.072))
        add_box(bm, pos, Vector((0.005, 0.004, 0.008)), mat_idx=2, rot=Euler((0.0, 0.0, ang)))

    return finalize_mesh(bm, "Item_Organik_SisaApel", [m_red, m_core, m_stem, m_leaf])


def build_tulang_ikan() -> bpy.types.Object:
    """Stylized cartoon off-white fish skeleton with head, curved spine, 5 ribs, and V-tail."""
    m_bone = make_mat("Mat_Fish_Bone", (0.92, 0.89, 0.80, 1.0), roughness=0.45)
    m_eye = make_mat("Mat_Fish_Eye", (0.12, 0.12, 0.13, 1.0), roughness=0.35)

    bm = bmesh.new()
    # Spine along X from -0.09 to +0.09, slightly raised (Z=0.018) with slight bow
    for i in range(10):
        x0 = -0.075 + i * 0.016
        y0 = 0.008 * math.sin((i / 9.0) * math.pi)
        add_box(bm, Vector((x0 + 0.008, y0, 0.018)), Vector((0.018, 0.010, 0.010)), mat_idx=0)

    # Triangular head at X = -0.095
    head_verts_top = [
        bm.verts.new((-0.132, 0.000, 0.024)),
        bm.verts.new((-0.078, 0.032, 0.026)),
        bm.verts.new((-0.078, -0.032, 0.026)),
    ]
    head_verts_bot = [
        bm.verts.new((-0.132, 0.000, 0.002)),
        bm.verts.new((-0.078, 0.032, 0.002)),
        bm.verts.new((-0.078, -0.032, 0.002)),
    ]
    bm.faces.new(head_verts_top).material_index = 0
    bm.faces.new(list(reversed(head_verts_bot))).material_index = 0
    for i in range(3):
        ni = (i + 1) % 3
        bm.faces.new((head_verts_bot[i], head_verts_bot[ni], head_verts_top[ni], head_verts_top[i])).material_index = 0

    # Eye dot on top of head
    add_box(bm, Vector((-0.098, 0.010, 0.026)), Vector((0.009, 0.009, 0.004)), mat_idx=1)

    # 5 pairs of ribs branching out along spine
    rib_lens = [0.034, 0.042, 0.040, 0.032, 0.022]
    for r_idx, rlen in enumerate(rib_lens):
        rx = -0.052 + r_idx * 0.026
        ry_base = 0.008 * math.sin(((r_idx + 1) / 6.0) * math.pi)
        for side in (-1.0, 1.0):
            ang = side * 0.35
            center = Vector((rx + 0.006, ry_base + side * (rlen * 0.52), 0.014))
            add_box(bm, center, Vector((0.007, rlen, 0.008)), mat_idx=0, rot=Euler((0.0, 0.0, -ang)))

    # V-shaped tail fin at X = +0.095
    for side in (-1.0, 1.0):
        center = Vector((0.106, side * 0.022, 0.016))
        add_box(bm, center, Vector((0.042, 0.012, 0.009)), mat_idx=0, rot=Euler((0.0, 0.0, side * 0.58)))

    return finalize_mesh(bm, "Item_Organik_TulangIkan", [m_bone, m_eye], angle_deg=30.0)


def build_daun_kering() -> bpy.types.Object:
    """Slightly curled fallen dry leaf with petiole stem and raised veins."""
    m_leaf = make_mat("Mat_Leaf_Dry", (0.58, 0.45, 0.12, 1.0), roughness=0.62)
    m_vein = make_mat("Mat_Leaf_Vein", (0.34, 0.24, 0.08, 1.0), roughness=0.68)

    bm = bmesh.new()
    # Leaf blade made of 8 lengthwise stations with left/mid/right verts + thickness
    n_len = 9
    top_l, top_m, top_r = [], [], []
    bot_l, bot_m, bot_r = [], [], []
    for i in range(n_len):
        t = i / (n_len - 1)  # 0 base -> 1 tip
        x = -0.075 + 0.165 * t
        half_w = 0.052 * math.sin(math.pi * (t ** 0.72))
        curl_z = 0.012 * ((t - 0.45) ** 2) + 0.005
        edge_cup = 0.011 * math.sin(math.pi * t)
        thick = 0.0035

        pm = Vector((x, 0.0, curl_z))
        pl = Vector((x, half_w, curl_z + edge_cup))
        pr = Vector((x, -half_w, curl_z + edge_cup))

        top_m.append(bm.verts.new(pm + Vector((0, 0, thick))))
        top_l.append(bm.verts.new(pl + Vector((0, 0, thick))))
        top_r.append(bm.verts.new(pr + Vector((0, 0, thick))))
        bot_m.append(bm.verts.new(pm))
        bot_l.append(bm.verts.new(pl))
        bot_r.append(bm.verts.new(pr))

    for i in range(n_len - 1):
        bm.faces.new((top_m[i], top_l[i], top_l[i + 1], top_m[i + 1])).material_index = 0
        bm.faces.new((top_r[i], top_m[i], top_m[i + 1], top_r[i + 1])).material_index = 0
        bm.faces.new((bot_l[i], bot_m[i], bot_m[i + 1], bot_l[i + 1])).material_index = 0
        bm.faces.new((bot_m[i], bot_r[i], bot_r[i + 1], bot_m[i + 1])).material_index = 0
        bm.faces.new((bot_l[i], top_l[i], top_l[i + 1], bot_l[i + 1])).material_index = 0
        bm.faces.new((top_r[i], bot_r[i], bot_r[i + 1], top_r[i + 1])).material_index = 0

    bm.faces.new((bot_l[0], bot_m[0], top_m[0], top_l[0])).material_index = 0
    bm.faces.new((bot_m[0], bot_r[0], top_r[0], top_m[0])).material_index = 0
    bm.faces.new((top_l[-1], top_m[-1], bot_m[-1], bot_l[-1])).material_index = 0
    bm.faces.new((top_m[-1], top_r[-1], bot_r[-1], bot_m[-1])).material_index = 0

    # Petiole stem + central midrib
    add_box(bm, Vector((-0.095, 0.0, 0.011)), Vector((0.044, 0.006, 0.005)), mat_idx=1, rot=Euler((0.0, -0.12, 0.0)))
    add_box(bm, Vector((0.005, 0.0, 0.010)), Vector((0.145, 0.005, 0.005)), mat_idx=1)
    # 3 pairs of subtle angled veins
    for vx, vlen in ((-0.030, 0.036), (0.005, 0.042), (0.038, 0.028)):
        for side in (-1.0, 1.0):
            add_box(
                bm,
                Vector((vx + 0.008, side * vlen * 0.45, 0.014)),
                Vector((0.004, vlen, 0.003)),
                mat_idx=1,
                rot=Euler((side * 0.18, 0.0, -side * 0.55)),
            )

    return finalize_mesh(bm, "Item_Organik_DaunKering", [m_leaf, m_vein], angle_deg=35.0)


# ---------------------------------------------------------------------------
# 2. ANORGANIK ITEMS
# ---------------------------------------------------------------------------

def build_botol_plastik() -> bpy.types.Object:
    """PET water bottle with contoured waist ribs, blue cap, and mineral water label."""
    m_label = make_tex_mat("Mat_Bottle_Label", "Tex_Item_BotolPlastik.png", roughness=0.16)
    m_plastic = make_mat("Mat_Bottle_Plastic", (0.76, 0.92, 0.97, 1.0), roughness=0.14)
    m_cap = make_mat("Mat_Bottle_Cap", (0.07, 0.36, 0.80, 1.0), roughness=0.28)

    bm = bmesh.new()
    profile = [
        (0.031, 0.000, 1),
        (0.035, 0.008, 1),
        (0.035, 0.040, 0),  # label bottom
        (0.032, 0.068, 0),  # slight waist pinch
        (0.035, 0.095, 0),  # label top
        (0.035, 0.125, 1),
        (0.028, 0.148, 1),
        (0.016, 0.172, 1),
        (0.015, 0.182, 1),
        (0.017, 0.184, 2),  # blue cap
        (0.017, 0.205, 2),
        (0.015, 0.208, 2),
    ]
    add_revolved_profile(bm, profile, n_seg=28, cyl_uv_z_range=(0.040, 0.125), cyl_uv_mat_idx=0)
    return finalize_mesh(bm, "Item_Anorganik_BotolPlastik", [m_label, m_plastic, m_cap])


def build_kaleng_minuman() -> bpy.types.Object:
    """Aluminum soda can with silver rims, recessed top, pull-tab, and printed wrap."""
    m_wrap = make_tex_mat("Mat_Can_Wrap", "Tex_Item_KalengMinuman.png", roughness=0.22, metallic=0.55)
    m_alu = make_mat("Mat_Can_Aluminum", (0.78, 0.80, 0.83, 1.0), roughness=0.20, metallic=0.88)

    bm = bmesh.new()
    profile = [
        (0.028, 0.000, 1),
        (0.033, 0.005, 1),
        (0.036, 0.014, 0),
        (0.036, 0.118, 0),
        (0.032, 0.130, 1),
        (0.033, 0.135, 1),
        (0.030, 0.136, 1),
        (0.028, 0.130, 1),  # recessed top lid
    ]
    add_revolved_profile(bm, profile, n_seg=28, cyl_uv_z_range=(0.010, 0.124), cyl_uv_mat_idx=0)

    # Pull-tab ring on top lid
    add_box(bm, Vector((0.0, -0.008, 0.132)), Vector((0.010, 0.018, 0.003)), mat_idx=1)

    return finalize_mesh(bm, "Item_Anorganik_KalengMinuman", [m_wrap, m_alu])


def build_kardus_bekas() -> bpy.types.Object:
    """Open cardboard shipping box with 4 angled top flaps and kraft texture."""
    m_card = make_tex_mat("Mat_Box_Cardboard", "Tex_Item_Kardus.png", roughness=0.78)
    m_inner = make_mat("Mat_Box_Inner", (0.45, 0.31, 0.18, 1.0), roughness=0.85)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    w, d, h = 0.155, 0.120, 0.105
    t = 0.005  # wall thickness

    # Main box walls (4 panels with thickness) + floor
    # Bottom floor slab
    add_box(bm, Vector((0, 0, t * 0.5)), Vector((w, d, t)), mat_idx=0)
    # Front (-Y), Back (+Y), Left (-X), Right (+X)
    front_faces = add_box(bm, Vector((0, -d * 0.5 + t * 0.5, h * 0.5)), Vector((w, t, h)), mat_idx=0)
    add_box(bm, Vector((0, d * 0.5 - t * 0.5, h * 0.5)), Vector((w, t, h)), mat_idx=0)
    add_box(bm, Vector((-w * 0.5 + t * 0.5, 0, h * 0.5)), Vector((t, d - 2 * t, h)), mat_idx=0)
    add_box(bm, Vector((w * 0.5 - t * 0.5, 0, h * 0.5)), Vector((t, d - 2 * t, h)), mat_idx=0)

    # Inner dark base layer
    add_box(bm, Vector((0, 0, t + 0.001)), Vector((w - 2 * t, d - 2 * t, 0.002)), mat_idx=1)

    # 4 top flaps hinged at top edges
    flap_configs = [
        # (hinge_pos, size, rot_euler)
        (Vector((0, -d * 0.5 + t * 0.5, h)), Vector((w - 0.004, 0.052, t)), Euler((-0.42, 0.0, 0.0)), Vector((0, -0.026, 0))),   # front angled open-up
        (Vector((0, d * 0.5 - t * 0.5, h)), Vector((w - 0.004, 0.052, t)), Euler((-0.55, 0.0, 0.0)), Vector((0, 0.026, 0))),    # back outward
        (Vector((-w * 0.5 + t * 0.5, 0, h)), Vector((0.052, d - 0.004, t)), Euler((0.0, -0.55, 0.0)), Vector((-0.026, 0, 0))), # left outward
        (Vector((w * 0.5 - t * 0.5, 0, h)), Vector((0.052, d - 0.004, t)), Euler((0.0, 0.72, 0.0)), Vector((0.026, 0, 0))),    # right outward
    ]
    for hinge, fsize, rot, offset in flap_configs:
        rotated_off = rot.to_matrix() @ offset
        add_box(bm, hinge + rotated_off, fsize, mat_idx=0, rot=rot)

    # Planar front-friendly UVs: show KARDUS shipping print cleanly on front/back outer walls, plain kraft elsewhere
    for face in bm.faces:
        n = face.normal
        is_front_back_outer = (n.y < -0.6 and face.calc_center_median().y < -d * 0.4) or (n.y > 0.6 and face.calc_center_median().y > d * 0.4)
        for loop in face.loops:
            co = loop.vert.co
            if is_front_back_outer:
                u = (co.x / w) + 0.5
                v = co.z / (h + 0.005)
                if n.y > 0.6:
                    u = 1.0 - u
            else:
                # Plain corrugated cardboard region (left edge of texture, away from center print)
                u = 0.05 + 0.08 * ((co.x + co.y) / w + 0.5)
                v = 0.25 + 0.5 * (co.z / h)
            loop[uv_layer].uv = (max(0.0, min(1.0, u)), max(0.0, min(1.0, v)))

    return finalize_mesh(bm, "Item_Anorganik_KardusBekas", [m_card, m_inner], angle_deg=35.0)


def build_gelas_plastik() -> bpy.types.Object:
    """Takeaway iced plastic cup with green sleeve, dome lid, and angled bent straw."""
    m_cup = make_mat("Mat_Cup_Plastic", (0.86, 0.95, 0.98, 1.0), roughness=0.14)
    m_sleeve = make_mat("Mat_Cup_Sleeve", (0.12, 0.62, 0.36, 1.0), roughness=0.45)
    m_lid = make_mat("Mat_Cup_Lid", (0.94, 0.97, 0.99, 1.0), roughness=0.16)
    m_straw = make_mat("Mat_Cup_Straw", (0.95, 0.32, 0.16, 1.0), roughness=0.28)

    bm = bmesh.new()
    profile = [
        (0.026, 0.000, 0),
        (0.029, 0.028, 0),
        (0.030, 0.030, 1),  # sleeve start
        (0.036, 0.082, 1),  # sleeve end
        (0.037, 0.084, 0),
        (0.041, 0.118, 0),
        (0.044, 0.122, 2),  # dome lid rim
        (0.043, 0.126, 2),
        (0.037, 0.140, 2),
        (0.024, 0.152, 2),
        (0.008, 0.156, 2),
    ]
    add_revolved_profile(bm, profile, n_seg=28)

    # Angled straw sticking out of dome lid top
    add_box(bm, Vector((0.004, 0.0, 0.166)), Vector((0.006, 0.006, 0.048)), mat_idx=3, rot=Euler((0.0, 0.12, 0.0)))
    # Bent upper tip of straw
    add_box(bm, Vector((0.017, 0.0, 0.194)), Vector((0.006, 0.006, 0.028)), mat_idx=3, rot=Euler((0.0, 0.72, 0.0)))

    return finalize_mesh(bm, "Item_Anorganik_GelasPlastik", [m_cup, m_sleeve, m_lid, m_straw])


# ---------------------------------------------------------------------------
# 3. B3 ITEMS
# ---------------------------------------------------------------------------

def build_baterai() -> bpy.types.Object:
    """Cylindrical AA battery with raised silver + terminal, metallic rim, and B3 wrap."""
    m_wrap = make_tex_mat("Mat_Battery_Wrap", "Tex_Item_Baterai.png", roughness=0.24, metallic=0.35)
    m_metal = make_mat("Mat_Battery_Metal", (0.80, 0.82, 0.85, 1.0), roughness=0.18, metallic=0.92)

    bm = bmesh.new()
    profile = [
        (0.024, 0.000, 1),  # flat negative base
        (0.028, 0.004, 1),
        (0.028, 0.010, 0),  # label start
        (0.028, 0.112, 0),  # label end
        (0.027, 0.118, 1),  # top metal shoulder
        (0.012, 0.120, 1),
        (0.011, 0.129, 1),  # raised + button
        (0.009, 0.131, 1),
    ]
    add_revolved_profile(bm, profile, n_seg=28, cyl_uv_z_range=(0.008, 0.114), cyl_uv_mat_idx=0)
    return finalize_mesh(bm, "Item_B3_Baterai", [m_wrap, m_metal])


def build_lampu_bohlam() -> bpy.types.Object:
    """Classic light bulb with frosted warm-white glass globe, collar, and metallic screw base."""
    m_glass = make_mat("Mat_Bulb_Glass", (0.98, 0.96, 0.82, 1.0), roughness=0.16)
    m_collar = make_mat("Mat_Bulb_Collar", (0.90, 0.90, 0.92, 1.0), roughness=0.42)
    m_screw = make_mat("Mat_Bulb_Screw", (0.76, 0.77, 0.80, 1.0), roughness=0.22, metallic=0.88)
    m_tip = make_mat("Mat_Bulb_Contact", (0.10, 0.10, 0.11, 1.0), roughness=0.45)

    bm = bmesh.new()
    profile = [
        (0.008, 0.000, 3),  # bottom black contact tip
        (0.014, 0.007, 3),
        (0.020, 0.014, 2),  # ribbed Edison screw base
        (0.022, 0.020, 2),
        (0.019, 0.025, 2),
        (0.022, 0.030, 2),
        (0.019, 0.035, 2),
        (0.022, 0.040, 2),
        (0.023, 0.048, 1),  # white collar
        (0.026, 0.060, 1),
        (0.030, 0.072, 0),  # glass neck
        (0.044, 0.092, 0),
        (0.054, 0.116, 0),  # wide pear globe
        (0.052, 0.140, 0),
        (0.040, 0.160, 0),
        (0.020, 0.172, 0),
    ]
    add_revolved_profile(bm, profile, n_seg=28)
    return finalize_mesh(bm, "Item_B3_LampuBohlam", [m_glass, m_collar, m_screw, m_tip])


def build_kaleng_aerosol() -> bpy.types.Object:
    """Pressurized spray can with metallic rims, domed shoulder, nozzle cap, and SPRAY B3 wrap."""
    m_wrap = make_tex_mat("Mat_Aerosol_Wrap", "Tex_Item_KalengAerosol.png", roughness=0.24, metallic=0.35)
    m_metal = make_mat("Mat_Aerosol_Metal", (0.78, 0.80, 0.84, 1.0), roughness=0.20, metallic=0.90)
    m_cap = make_mat("Mat_Aerosol_Cap", (0.94, 0.94, 0.95, 1.0), roughness=0.32)
    m_dot = make_mat("Mat_Aerosol_Nozzle", (0.85, 0.12, 0.12, 1.0), roughness=0.30)

    bm = bmesh.new()
    profile = [
        (0.032, 0.000, 1),
        (0.035, 0.006, 0),  # printed body starts at z=0.006
        (0.035, 0.148, 1),  # printed body ends, metal shoulder dome starts
        (0.034, 0.154, 1),
        (0.028, 0.168, 1),
        (0.018, 0.176, 1),
        (0.016, 0.180, 2),  # white nozzle button
        (0.016, 0.202, 2),
        (0.014, 0.204, 2),
    ]
    add_revolved_profile(bm, profile, n_seg=28, cyl_uv_z_range=(0.006, 0.148), cyl_uv_mat_idx=0)
    # Red spray nozzle dot facing front (-Y)
    add_box(bm, Vector((0.0, -0.016, 0.192)), Vector((0.007, 0.004, 0.007)), mat_idx=3)

    return finalize_mesh(bm, "Item_B3_KalengAerosol", [m_wrap, m_metal, m_cap, m_dot])


def build_botol_obat_kimia() -> bpy.types.Object:
    """Amber chemical/medicine bottle with OBAT / B3 label and white safety screw cap."""
    m_wrap = make_tex_mat("Mat_Chem_Wrap", "Tex_Item_BotolKimia.png", roughness=0.20)
    m_amber = make_mat("Mat_Chem_Amber", (0.42, 0.20, 0.06, 1.0), roughness=0.16)
    m_cap = make_mat("Mat_Chem_Cap", (0.94, 0.94, 0.95, 1.0), roughness=0.32)

    bm = bmesh.new()
    profile = [
        (0.036, 0.000, 1),
        (0.041, 0.008, 1),
        (0.041, 0.014, 0),
        (0.041, 0.102, 0),  # label body
        (0.038, 0.114, 1),  # rounded shoulder
        (0.022, 0.126, 1),
        (0.020, 0.132, 1),
        (0.024, 0.134, 2),  # safety cap
        (0.024, 0.158, 2),
        (0.022, 0.160, 2),
    ]
    add_revolved_profile(bm, profile, n_seg=28, cyl_uv_z_range=(0.012, 0.104), cyl_uv_mat_idx=0)
    return finalize_mesh(bm, "Item_B3_BotolObatKimia", [m_wrap, m_amber, m_cap])


# ---------------------------------------------------------------------------
# EXPORT & SCENE LAYOUT
# ---------------------------------------------------------------------------

def export_single_fbx(obj: bpy.types.Object, filepath: Path) -> None:
    """Temporarily move object to origin, export FBX, then restore showcase position."""
    orig_loc = obj.location.copy()
    obj.location = (0.0, 0.0, 0.0)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    filepath.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=str(filepath),
        use_selection=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        bake_space_transform=True,
        object_types={"MESH"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        path_mode="COPY",
        embed_textures=True,
    )
    obj.location = orig_loc


def count_tris(obj: bpy.types.Object) -> int:
    return sum(max(1, len(p.vertices) - 2) for p in obj.data.polygons)


def main() -> None:
    clear_scene()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)

    items = [
        ("Organik", build_kulit_pisang, (-0.36, 0.25, 0.0)),
        ("Organik", build_sisa_apel, (-0.12, 0.25, 0.0)),
        ("Organik", build_tulang_ikan, (0.14, 0.25, 0.0)),
        ("Organik", build_daun_kering, (0.39, 0.25, 0.0)),

        ("Anorganik", build_botol_plastik, (-0.36, 0.00, 0.0)),
        ("Anorganik", build_kaleng_minuman, (-0.12, 0.00, 0.0)),
        ("Anorganik", build_kardus_bekas, (0.14, 0.00, 0.0)),
        ("Anorganik", build_gelas_plastik, (0.39, 0.00, 0.0)),

        ("B3", build_baterai, (-0.36, -0.25, 0.0)),
        ("B3", build_lampu_bohlam, (-0.12, -0.25, 0.0)),
        ("B3", build_kaleng_aerosol, (0.14, -0.25, 0.0)),
        ("B3", build_botol_obat_kimia, (0.39, -0.25, 0.0)),
    ]

    for category, builder, loc in items:
        obj = builder()
        obj.location = loc
        tris = count_tris(obj)
        fbx_path = OUT_TRASH_DIR / category / f"{obj.name}.fbx"
        export_single_fbx(obj, fbx_path)
        print(f"TRIS {obj.name} ({category}): {tris} -> {fbx_path.name}")

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print("Successfully built .blend and exported all 12 trash item FBX files.")


if __name__ == "__main__":
    main()
