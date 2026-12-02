"""Generate 16 unique Vuforia markers, 5 printable A4 sheets, 2D UI sprites, and 4 app mockups.

Outputs into:
    E:/EcoSmartAR/Vuforia_Markers/Upload_To_Vuforia/
    E:/EcoSmartAR/Vuforia_Markers/Printable_Sheets_A4/
    E:/EcoSmartAR/Assets_3D_2D/Sprites_2D/
    E:/EcoSmartAR/Docs/images/

Run:
    python E:/EcoSmartAR/Source_Files/Blender/scripts/generate_2d_assets.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"E:\EcoSmartAR")
UI_DIR = ROOT / "Assets_3D_2D" / "Sprites_2D"
THUMBS_DIR = UI_DIR / "Thumbnails_3D"
UPLOAD_DIR = ROOT / "Vuforia_Markers" / "Upload_To_Vuforia"
A4_DIR = ROOT / "Vuforia_Markers" / "Printable_Sheets_A4"
DOCS_IMG_DIR = ROOT / "Docs" / "images"
UNTIRTA_LOGO = ROOT / "Source_Files" / "Reference" / "logo_untirta.png"

FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_NARROW_BOLD = r"C:\Windows\Fonts\ARIALNB.TTF"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size=size)
    except OSError:
        return ImageFont.truetype(FONT_BOLD, size=size)


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, ...],
) -> None:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, font=font, fill=fill)


def paste_rgba_fit(canvas: Image.Image, path: Path, cx: int, cy: int, max_w: int, max_h: int) -> None:
    if not path.exists():
        return
    im = Image.open(path).convert("RGBA")
    scale = min(max_w / im.width, max_h / im.height)
    nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
    im_r = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(im_r, (cx - nw // 2, cy - nh // 2), mask=im_r)


def draw_star_polygon(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    points: int,
    rot_rad: float,
    fill: tuple[int, int, int],
    outline: tuple[int, int, int] | None = None,
    width: int = 2,
) -> None:
    pts = []
    for i in range(points * 2):
        r = r_outer if i % 2 == 0 else r_inner
        a = rot_rad + (math.pi * i) / points
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill, outline=outline, width=width)


# ---------------------------------------------------------------------------
# 1. 16 UNIQUE VUFORIA MARKERS + 5 PRINTABLE A4 SHEETS
# ---------------------------------------------------------------------------

TRASH_CARDS = [
    (4, "04_Item_Organik_KulitPisang.jpg", "KULIT PISANG", "Thumb_Item_Organik_KulitPisang.png"),
    (5, "05_Item_Organik_SisaApel.jpg", "SISA BUAH APEL", "Thumb_Item_Organik_SisaApel.png"),
    (6, "06_Item_Organik_TulangIkan.jpg", "TULANG IKAN KANTIN", "Thumb_Item_Organik_TulangIkan.png"),
    (7, "07_Item_Organik_DaunKering.jpg", "DAUN KERING TAMAN FT", "Thumb_Item_Organik_DaunKering.png"),
    (8, "08_Item_Anorganik_BotolPlastik.jpg", "BOTOL AIR MINERAL", "Thumb_Item_Anorganik_BotolPlastik.png"),
    (9, "09_Item_Anorganik_KalengMinuman.jpg", "KALENG MINUMAN", "Thumb_Item_Anorganik_KalengMinuman.png"),
    (10, "10_Item_Anorganik_KardusBekas.jpg", "KARDUS KEMASAN", "Thumb_Item_Anorganik_KardusBekas.png"),
    (11, "11_Item_Anorganik_GelasPlastik.jpg", "GELAS ES KOPI PLASTIK", "Thumb_Item_Anorganik_GelasPlastik.png"),
    (12, "12_Item_B3_Baterai.jpg", "BATERAI BEKAS LAB", "Thumb_Item_B3_Baterai.png"),
    (13, "13_Item_B3_LampuBohlam.jpg", "LAMPU BOHLAM RUSAK", "Thumb_Item_B3_LampuBohlam.png"),
    (14, "14_Item_B3_KalengAerosol.jpg", "KALENG SEMPROT AEROSOL", "Thumb_Item_B3_KalengAerosol.png"),
    (15, "15_Item_B3_BotolObatKimia.jpg", "BOTOL CAIRAN KIMIA LAB", "Thumb_Item_B3_BotolObatKimia.png"),
]

BIN_CARDS = [
    (1, "01_Bin_Organik.jpg", "TONG ORGANIK", "Sisa Makanan & Daun", (27, 112, 49), "Thumb_Bin_Organik.png"),
    (2, "02_Bin_Anorganik.jpg", "TONG ANORGANIK", "Plastik, Kaleng & Kertas", (217, 155, 22), "Thumb_Bin_Anorganik.png"),
    (3, "03_Bin_B3.jpg", "TONG SAMPAH B3", "Bahan Berbahaya & Beracun", (190, 28, 34), "Thumb_Bin_B3.png"),
]


def draw_mosaic_ring(
    draw: ImageDraw.ImageDraw,
    W: int,
    H: int,
    cell: int,
    ring_cells: int,
    seed: int,
    palette: list[tuple[int, int, int]],
) -> tuple[int, int, int, int]:
    """Draw a high-contrast deterministic asymmetric geometric mosaic border and return inner box."""
    rng = random.Random(seed)
    cols = (W - 44) // cell
    rows = (H - 44) // cell
    x_off = (W - cols * cell) // 2
    y_off = (H - rows * cell) // 2

    draw.rectangle((10, 10, W - 10, H - 10), outline=(18, 24, 22), width=12)

    for r in range(rows):
        for c in range(cols):
            if ring_cells <= r < rows - ring_cells and ring_cells <= c < cols - ring_cells:
                continue
            x0, y0 = x_off + c * cell, y_off + r * cell
            x1, y1 = x0 + cell, y0 + cell
            c1 = rng.choice(palette)
            c2 = rng.choice([p for p in palette if p != c1])
            split = rng.randint(0, 3)
            if split in (0, 2):
                draw.polygon([(x0, y0), (x1, y0), (x0, y1)], fill=c1)
                draw.polygon([(x1, y0), (x1, y1), (x0, y1)], fill=c2)
            else:
                draw.polygon([(x0, y0), (x1, y0), (x1, y1)], fill=c1)
                draw.polygon([(x0, y0), (x1, y1), (x0, y1)], fill=c2)
            if rng.random() < 0.55:
                mx, my = (x0 + x1) // 2, (y0 + y1) // 2
                sz = cell // 5
                draw.polygon(
                    [(mx, my - sz), (mx + sz, my), (mx, my + sz), (mx - sz, my)],
                    fill=(252, 253, 248) if rng.random() < 0.6 else (18, 24, 22),
                    outline=(18, 24, 22),
                )

    ix0 = x_off + ring_cells * cell + 10
    iy0 = y_off + ring_cells * cell + 10
    ix1 = W - x_off - ring_cells * cell - 10
    iy1 = H - y_off - ring_cells * cell - 10
    return ix0, iy0, ix1, iy1


def draw_unique_constellation(
    draw: ImageDraw.ImageDraw,
    sx0: int,
    sy0: int,
    sx1: int,
    sy1: int,
    card_idx: int,
    accent_rgb: tuple[int, int, int],
) -> None:
    """Fill inner stage with unique sharp star/polygon features per card_idx."""
    rng = random.Random(card_idx * 9157 + 29)
    n_pts = 3 + (card_idx % 6)
    step = 115 + (card_idx % 3) * 14
    for gx in range(sx0 + 70, sx1 - 40, step):
        for gy in range(sy0 + 85, sy1 - 65, step):
            rot = rng.uniform(0.0, math.pi)
            r_out = rng.randint(28, 42)
            r_in = int(r_out * rng.uniform(0.38, 0.62))
            draw_star_polygon(draw, gx, gy, r_out, r_in, n_pts, rot, fill=(32, 52, 46), outline=accent_rgb, width=3)
            draw_star_polygon(draw, gx, gy, 11, 5, max(3, n_pts - 1), -rot, fill=(246, 248, 242))


def make_arena_marker() -> Image.Image:
    """00_Arena_3Bins.jpg (1600x1131 RGB, Width=0.18)."""
    W, H = 1600, 1131
    img = Image.new("RGB", (W, H), (245, 247, 242))
    draw = ImageDraw.Draw(img)

    pal = [(27, 112, 49), (225, 162, 22), (190, 28, 34), (22, 30, 38), (248, 250, 244), (26, 128, 172)]
    sx0, sy0, sx1, sy1 = draw_mosaic_ring(draw, W, H, cell=56, ring_cells=2, seed=1001, palette=pal)
    draw.rectangle((sx0 - 6, sy0 - 6, sx1 + 6, sy1 + 6), fill=(250, 252, 248), outline=(18, 26, 22), width=6)
    draw.rectangle((sx0, sy0, sx1, sy1), fill=(22, 44, 34))

    draw_unique_constellation(draw, sx0, sy0, sx1, sy1, card_idx=0, accent_rgb=(232, 194, 72))

    draw.rounded_rectangle((sx0 + 135, sy0 + 22, sx1 - 135, sy0 + 120), radius=20, fill=(250, 252, 248), outline=(225, 162, 22), width=6)
    draw_centered_text(draw, W // 2, sy0 + 71, "ECOSMART AR  •  FT UNTIRTA", load_font(FONT_NARROW_BOLD, 56), (22, 86, 40))

    for (fx, fy, bg, sym) in [
        (sx0 + 82, sy0 + 82, (27, 112, 49), "leaf"),
        (sx1 - 82, sy0 + 82, (220, 156, 20), "tri"),
        (sx0 + 82, sy1 - 82, (190, 28, 34), "bolt"),
        (sx1 - 82, sy1 - 82, (250, 252, 248), "untirta"),
    ]:
        draw.rounded_rectangle((fx - 58, fy - 58, fx + 58, fy + 58), radius=18, fill=bg, outline=(255, 255, 255), width=5)
        if sym == "leaf":
            draw.polygon([(fx, fy - 36), (fx + 28, fy - 4), (fx + 14, fy + 34), (fx - 14, fy + 34), (fx - 28, fy - 4)], fill=(255, 255, 255))
        elif sym == "tri":
            draw.polygon([(fx, fy - 34), (fx + 34, fy + 28), (fx - 34, fy + 28)], fill=(255, 255, 255))
        elif sym == "bolt":
            draw.polygon([(fx + 8, fy - 34), (fx - 22, fy + 4), (fx + 4, fy + 4), (fx - 10, fy + 36), (fx + 24, fy - 6), (fx - 2, fy - 6)], fill=(250, 212, 52))
        else:
            paste_rgba_fit(img, UNTIRTA_LOGO, fx, fy, 96, 96)

    cx, cy = W // 2, H // 2 + 10
    draw.rounded_rectangle((cx - 340, cy - 110, cx + 340, cy + 110), radius=28, fill=(248, 250, 245), outline=(225, 162, 22), width=6)
    draw_centered_text(draw, cx, cy - 64, "ARENA MINI-GAME PEMILAHAN SAMPAH", load_font(FONT_NARROW_BOLD, 32), (24, 44, 32))
    for dx, col, lbl in [(-195, (27, 112, 49), "ORGANIK"), (0, (217, 155, 22), "ANORGANIK"), (195, (190, 28, 34), "B3")]:
        bx, by = cx + dx, cy + 26
        draw.rounded_rectangle((bx - 82, by - 46, bx + 82, by + 46), radius=16, fill=col, outline=(22, 28, 24), width=4)
        draw_centered_text(draw, bx, by, lbl, load_font(FONT_NARROW_BOLD, 27), (255, 255, 255))

    draw.rounded_rectangle((sx0 + 170, sy1 - 76, sx1 - 170, sy1 - 18), radius=14, fill=(250, 252, 248), outline=(22, 86, 40), width=4)
    draw_centered_text(draw, W // 2, sy1 - 47, "MARKER UTAMA (00)  •  WIDTH VUFORIA: 0.18", load_font(FONT_BOLD, 24), (22, 42, 30))
    return img


def make_square_marker(
    card_idx: int,
    title: str,
    subtitle: str,
    accent_rgb: tuple[int, int, int],
    thumb_file: str,
    badge_text: str,
) -> Image.Image:
    """Create a unique 1200x1200 RGB Vuforia marker card."""
    S = 1200
    img = Image.new("RGB", (S, S), (245, 247, 242))
    draw = ImageDraw.Draw(img)

    pal = [
        accent_rgb,
        (24, 32, 40),
        (246, 248, 242),
        (27, 112, 49),
        (220, 156, 20),
        (190, 28, 34),
        (28, 128, 170),
    ]
    sx0, sy0, sx1, sy1 = draw_mosaic_ring(draw, S, S, cell=52, ring_cells=2, seed=card_idx * 7919 + 137, palette=pal)
    draw.rectangle((sx0 - 6, sy0 - 6, sx1 + 6, sy1 + 6), fill=(250, 252, 248), outline=(18, 26, 22), width=6)
    draw.rectangle((sx0, sy0, sx1, sy1), fill=(26, 36, 42))

    draw_unique_constellation(draw, sx0, sy0, sx1, sy1, card_idx=card_idx, accent_rgb=accent_rgb)

    tlx, tly = sx0 + 68, sy0 + 68
    draw.rounded_rectangle((tlx - 46, tly - 46, tlx + 46, tly + 46), radius=14, fill=accent_rgb, outline=(255, 255, 255), width=4)
    draw_centered_text(draw, tlx, tly, f"#{card_idx:02d}", load_font(FONT_NARROW_BOLD, 38), (255, 255, 255))

    brx, bry = sx1 - 68, sy1 - 68
    draw.rounded_rectangle((brx - 46, bry - 46, brx + 46, bry + 46), radius=14, fill=(250, 252, 248), outline=accent_rgb, width=4)
    paste_rgba_fit(img, UNTIRTA_LOGO, brx, bry, 76, 76)

    draw.rounded_rectangle((sx0 + 130, sy0 + 22, sx1 - 34, sy0 + 114), radius=18, fill=(250, 252, 248), outline=accent_rgb, width=5)
    f_tit = load_font(FONT_NARROW_BOLD, 40 if len(title) <= 18 else 33)
    draw_centered_text(draw, (sx0 + 130 + sx1 - 34) // 2, sy0 + 68, title, f_tit, (22, 34, 28))

    cx, cy = S // 2, S // 2 + 8
    draw.rounded_rectangle((cx - 245, cy - 235, cx + 245, cy + 225), radius=34, fill=(250, 252, 248), outline=accent_rgb, width=7)
    paste_rgba_fit(img, THUMBS_DIR / thumb_file, cx, cy - 32, 340, 310)
    draw_centered_text(draw, cx, cy + 165, subtitle, load_font(FONT_BOLD, 30), (34, 44, 38))

    draw.rounded_rectangle((sx0 + 34, sy1 - 92, sx1 - 130, sy1 - 24), radius=16, fill=(250, 252, 248), outline=accent_rgb, width=4)
    draw_centered_text(draw, (sx0 + 34 + sx1 - 130) // 2, sy1 - 58, badge_text, load_font(FONT_NARROW_BOLD, 28), (26, 36, 32))

    return img


def build_all_16_markers_and_sheets() -> None:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    A4_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_IMG_DIR.mkdir(parents=True, exist_ok=True)

    generated: list[tuple[int, str, Path, Image.Image]] = []

    arena = make_arena_marker()
    p0 = UPLOAD_DIR / "00_Arena_3Bins.jpg"
    arena.save(p0, format="JPEG", quality=90, optimize=True)
    generated.append((0, "00 Arena (Width 0.18)", p0, arena))

    for idx, fname, title, sub, col, thumb in BIN_CARDS:
        im = make_square_marker(idx, title, sub, col, thumb, "MARKER TONG UNTIRTA  •  WIDTH: 0.12")
        p = UPLOAD_DIR / fname
        im.save(p, format="JPEG", quality=90, optimize=True)
        generated.append((idx, f"{idx:02d} {title}", p, im))

    neutral_accents = [
        (32, 132, 148),
        (68, 118, 168),
        (96, 108, 158),
        (46, 138, 122),
    ]
    for idx, fname, title, thumb in TRASH_CARDS:
        acc = neutral_accents[(idx - 4) % len(neutral_accents)]
        im = make_square_marker(idx, title, "Scan untuk Info & Hint Tong", acc, thumb, "KARTU SAMPAH AR  •  ECOSMART FT-UNTIRTA")
        p = UPLOAD_DIR / fname
        im.save(p, format="JPEG", quality=90, optimize=True)
        generated.append((idx, f"{idx:02d} {title}", p, im))

    A4_W, A4_H = 1654, 2339
    f_a4_h = load_font(FONT_NARROW_BOLD, 46)
    f_a4_s = load_font(FONT_REG, 24)
    f_lbl = load_font(FONT_BOLD, 24)

    a4_1 = Image.new("RGB", (A4_W, A4_H), (255, 255, 255))
    d1 = ImageDraw.Draw(a4_1)
    draw_centered_text(d1, A4_W // 2, 140, "LEMBAR CETAK 1 - MARKER ARENA UTAMA (00)", f_a4_h, (22, 86, 40))
    draw_centered_text(d1, A4_W // 2, 195, "Cetak A4 tanpa scaling (100%) pada kertas matte. Lebar Vuforia: 0.18 m", f_a4_s, (70, 75, 78))
    cw, ch = 1417, 1002
    cx0, cy0 = (A4_W - cw) // 2, 310
    a4_1.paste(arena.resize((cw, ch), Image.Resampling.LANCZOS), (cx0, cy0))
    d1.rectangle((cx0 - 8, cy0 - 8, cx0 + cw + 8, cy0 + ch + 8), outline=(140, 140, 140), width=2)
    notes = [
        "Petunjuk Pemakaian (EcoSmartAR FT UNTIRTA - Kelompok Kelas B):",
        "1. Letakkan kartu arena ini di meja dengan pencahayaan terang.",
        "2. Scan untuk memunculkan 3 Tempat Sampah UNTIRTA sekaligus (Organik, Anorganik, B3).",
        "3. Gunakan lembar cetak 2-5 untuk kartu tong satuan dan 12 kartu item sampah.",
    ]
    for i, line in enumerate(notes):
        d1.text((cx0, cy0 + ch + 90 + i * 48), line, font=(f_lbl if i == 0 else f_a4_s), fill=(35, 42, 38))
    a4_1.save(A4_DIR / "A4_Sheet_1_Main_Arena.png", format="PNG", dpi=(200, 200))

    groups = [
        ("A4_Sheet_2_Markers_01_to_04.png", "LEMBAR CETAK 2 - MARKER TONG & SAMPAH (01 - 04)", generated[1:5]),
        ("A4_Sheet_3_Markers_05_to_08.png", "LEMBAR CETAK 3 - KARTU SAMPAH (05 - 08)", generated[5:9]),
        ("A4_Sheet_4_Markers_09_to_12.png", "LEMBAR CETAK 4 - KARTU SAMPAH (09 - 12)", generated[9:13]),
        ("A4_Sheet_5_Markers_13_to_15.png", "LEMBAR CETAK 5 - KARTU SAMPAH B3 (13 - 15)", generated[13:16]),
    ]
    sq_size = 690
    slots = [(95, 290), (869, 290), (95, 1180), (869, 1180)]
    for out_name, sheet_title, items_slice in groups:
        sh = Image.new("RGB", (A4_W, A4_H), (255, 255, 255))
        sd = ImageDraw.Draw(sh)
        draw_centered_text(sd, A4_W // 2, 130, sheet_title, f_a4_h, (22, 86, 40))
        draw_centered_text(sd, A4_W // 2, 185, "Gunting mengikuti garis kotak luar. Ukuran Tong = 0.12 m | Kartu Sampah = 0.10 m", f_a4_s, (70, 75, 78))
        for (sx, sy), (midx, mlabel, _, mim) in zip(slots, items_slice):
            sh.paste(mim.resize((sq_size, sq_size), Image.Resampling.LANCZOS), (sx, sy))
            sd.rectangle((sx - 6, sy - 6, sx + sq_size + 6, sy + sq_size + 6), outline=(145, 145, 145), width=2)
            draw_centered_text(sd, sx + sq_size // 2, sy + sq_size + 36, mlabel, f_lbl, (35, 42, 38))
        sh.save(A4_DIR / out_name, format="PNG", dpi=(200, 200))

    GW, GH = 1600, 1280
    grid = Image.new("RGB", (GW, GH), (240, 244, 242))
    gd = ImageDraw.Draw(grid)
    gd.rectangle((0, 0, GW, 74), fill=(24, 72, 42))
    draw_centered_text(gd, GW // 2, 37, "16 MULTI-IMAGE TARGET VUFORIA - ECOSMART AR (FT UNTIRTA)", load_font(FONT_NARROW_BOLD, 34), (255, 255, 255))

    cell_w, cell_h = 376, 275
    for i, (midx, mlabel, _, mim) in enumerate(generated):
        r, c = i // 4, i % 4
        bx = 28 + c * 392
        by = 92 + r * 294
        gd.rounded_rectangle((bx, by, bx + cell_w, by + cell_h), radius=14, fill=(255, 255, 255), outline=(198, 208, 202), width=2)
        thumb = mim.copy()
        thumb.thumbnail((cell_w - 24, cell_h - 46), Image.Resampling.LANCZOS)
        grid.paste(thumb, (bx + (cell_w - thumb.width) // 2, by + 10))
        draw_centered_text(gd, bx + cell_w // 2, by + cell_h - 19, mlabel, load_font(FONT_BOLD, 18), (30, 42, 34))

    grid.save(DOCS_IMG_DIR / "markers_grid_overview.png", format="PNG")


# ---------------------------------------------------------------------------
# 2. NEW FT UNTIRTA 2D UI SPRITES (TUTORIALS #2, #3, #4)
# ---------------------------------------------------------------------------

def build_new_ui_sprites() -> None:
    btn_dir = UI_DIR / "Buttons"
    p_dir = UI_DIR / "Panels"
    btn_dir.mkdir(parents=True, exist_ok=True)
    p_dir.mkdir(parents=True, exist_ok=True)

    # 1. Btn_Icon_Rotate.png (140x140 RGBA - Tutorial #2)
    s = 140
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 12, s - 6, s - 4), radius=28, fill=(16, 84, 144, 255))
    d.rounded_rectangle((6, 4, s - 6, s - 14), radius=28, fill=(26, 128, 206, 255), outline=(255, 255, 255, 235), width=4)
    cx, cy = s // 2, (s - 10) // 2
    d.arc((cx - 32, cy - 32, cx + 32, cy + 32), start=35, end=315, fill=(255, 255, 255, 255), width=9)
    ax, ay = cx + 24, cy - 22
    d.polygon([(ax + 10, ay + 12), (ax + 12, ay - 12), (ax - 12, ay - 2)], fill=(255, 255, 255, 255))
    im.save(btn_dir / "Btn_Icon_Rotate.png", format="PNG")

    # 2. Panel_MarkerLost.png (920x300 RGBA - Tutorial #4)
    mw, mh = 920, 300
    ml = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    md = ImageDraw.Draw(ml)
    md.rounded_rectangle((10, 10, mw - 10, mh - 10), radius=34, fill=(18, 28, 24, 224), outline=(242, 182, 34, 255), width=7)
    tx, ty = 115, mh // 2
    md.polygon([(tx, ty - 56), (tx - 62, ty + 48), (tx + 62, ty + 48)], fill=(242, 182, 34, 255), outline=(255, 255, 255, 255), width=5)
    draw_centered_text(md, tx, ty + 14, "!", load_font(FONT_BOLD, 62), (24, 24, 24, 255))
    md.text((208, 72), "MARKER TIDAK TERDETEKSI", font=load_font(FONT_NARROW_BOLD, 48), fill=(255, 255, 255, 255))
    md.text((208, 144), "Arahkan kamera HP ke Kartu Marker EcoSmartAR", font=load_font(FONT_REG, 30), fill=(224, 234, 228, 255))
    md.text((208, 192), "Pastikan pencahayaan cukup & tidak terpotong.", font=load_font(FONT_REG, 26), fill=(186, 202, 192, 255))
    ml.save(p_dir / "Panel_MarkerLost.png", format="PNG")

    # 3. Panel_ScanInfo_Template.png (1100x360 RGBA - Tutorial #3)
    iw, ih = 1100, 360
    pi = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    pid = ImageDraw.Draw(pi)
    pid.rounded_rectangle((12, 16, iw - 12, ih - 8), radius=36, fill=(0, 0, 0, 75))
    pid.rounded_rectangle((12, 8, iw - 12, ih - 16), radius=36, fill=(250, 252, 249, 246), outline=(27, 112, 49, 255), width=7)
    pid.rounded_rectangle((12, 8, iw - 12, 92), radius=36, fill=(27, 112, 49, 255))
    pid.rectangle((12, 56, iw - 12, 92), fill=(27, 112, 49, 255))
    pi.save(p_dir / "Panel_ScanInfo_Template.png", format="PNG")

    # 4. Hint Badges (Tong Hijau / Kuning / Merah)
    for fname, txt, rgb in [
        ("Badge_Hint_TongHijau.png", "BUANG KE TONG HIJAU (ORGANIK)", (27, 112, 49)),
        ("Badge_Hint_TongKuning.png", "BUANG KE TONG KUNING (ANORGANIK)", (212, 146, 16)),
        ("Badge_Hint_TongMerah.png", "BUANG KE TONG MERAH (B3)", (190, 28, 34)),
    ]:
        bw, bh = 620, 92
        b = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((6, 6, bw - 6, bh - 6), radius=26, fill=(*rgb, 255), outline=(255, 255, 255, 245), width=5)
        draw_centered_text(bd, bw // 2, bh // 2, txt, load_font(FONT_NARROW_BOLD, 30), (255, 255, 255, 255))
        b.save(p_dir / fname, format="PNG")


# ---------------------------------------------------------------------------
# 3. 4 APP UI/UX MOCKUP SCREENS FOR REPORT (1280x720)
# ---------------------------------------------------------------------------

def draw_phone_frame_header(d: ImageDraw.ImageDraw, W: int, label: str) -> None:
    d.rectangle((0, 0, W, 38), fill=(18, 24, 22, 190))
    d.text((22, 8), label, font=load_font(FONT_BOLD, 18), fill=(235, 242, 238, 255))
    d.text((W - 140, 8), "FT UNTIRTA", font=load_font(FONT_BOLD, 18), fill=(242, 206, 72, 255))


def build_mockups() -> None:
    W, H = 1280, 720
    mockups: list[tuple[str, str, Image.Image]] = []

    # Mockup 1: Main Menu
    m1 = Image.open(UI_DIR / "Backgrounds" / "BG_MainMenu_Landscape.png").convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    d1 = ImageDraw.Draw(m1)
    draw_phone_frame_header(d1, W, "LAYAR 1: MENU UTAMA ECOSMART AR")
    paste_rgba_fit(m1, UI_DIR / "Branding" / "Logo_EcoSmartAR.png", W // 2, 190, 620, 220)
    paste_rgba_fit(m1, UI_DIR / "Branding" / "Logo_UNTIRTA.png", 92, 118, 108, 108)
    paste_rgba_fit(m1, UI_DIR / "Buttons" / "Btn_Icon_Info.png", W - 75, 110, 76, 76)
    paste_rgba_fit(m1, UI_DIR / "Buttons" / "Btn_Icon_SoundOn.png", W - 165, 110, 76, 76)
    paste_rgba_fit(m1, UI_DIR / "Buttons" / "Btn_Belajar.png", W // 2 - 205, 420, 340, 96)
    paste_rgba_fit(m1, UI_DIR / "Buttons" / "Btn_Main.png", W // 2 + 205, 420, 340, 96)
    paste_rgba_fit(m1, UI_DIR / "Buttons" / "Btn_Keluar.png", W // 2, 545, 280, 82)
    draw_centered_text(d1, W // 2, 668, "Kelompok - Kelas B  |  Proyek AR Edukasi Pemilahan Sampah FT UNTIRTA", load_font(FONT_BOLD, 22), (255, 255, 255, 255))
    m1.convert("RGB").save(DOCS_IMG_DIR / "mockup_01_main_menu.png", format="PNG")
    mockups.append(("1. Menu Utama", "mockup_01_main_menu.png", m1.convert("RGB")))

    # Mockup 2: Mode Scan & Kenali (Scan Gelas Plastik -> 3D Cup + Rotate + Hint + Info)
    m2 = Image.new("RGBA", (W, H), (54, 62, 58, 255))
    d2 = ImageDraw.Draw(m2)
    d2.rectangle((0, 0, W, 240), fill=(74, 82, 78, 255))
    d2.polygon([(120, 420), (1160, 420), (1280, 720), (0, 720)], fill=(122, 110, 98, 255))
    card_img = Image.open(UPLOAD_DIR / "11_Item_Anorganik_GelasPlastik.jpg").convert("RGBA").resize((330, 330), Image.Resampling.LANCZOS)
    m2.paste(card_img, (475, 130), mask=card_img)
    paste_rgba_fit(m2, THUMBS_DIR / "Thumb_Item_Anorganik_GelasPlastik.png", 640, 225, 225, 225)
    draw_phone_frame_header(d2, W, "LAYAR 2: MODE SCAN & KENALI (MULTI-MARKER + HINT)")
    paste_rgba_fit(m2, UI_DIR / "Buttons" / "Btn_Icon_Back.png", 64, 96, 72, 72)
    paste_rgba_fit(m2, UI_DIR / "Buttons" / "Btn_Icon_Rotate.png", W - 74, 210, 86, 86)
    draw_centered_text(d2, W - 74, 268, "Putar 360", load_font(FONT_BOLD, 16), (255, 255, 255, 255))
    paste_rgba_fit(m2, UI_DIR / "Panels" / "Panel_ScanInfo_Template.png", W // 2, 595, 920, 235)
    draw_centered_text(d2, W // 2, 504, "GELAS ES KOPI PLASTIK (CUP PET)", load_font(FONT_NARROW_BOLD, 30), (255, 255, 255, 255))
    paste_rgba_fit(m2, UI_DIR / "Panels" / "Badge_Hint_TongKuning.png", W // 2, 566, 460, 52)
    draw_centered_text(d2, W // 2, 618, "Kategori: Sampah Anorganik (Sulit Terurai Alami)", load_font(FONT_BOLD, 20), (32, 44, 36, 255))
    draw_centered_text(d2, W // 2, 650, "Saran FT UNTIRTA: Buang sisa minuman dulu, lalu masukkan ke Tong Kuning.", load_font(FONT_REG, 17), (54, 66, 58, 255))
    m2.convert("RGB").save(DOCS_IMG_DIR / "mockup_02_scan_trash_hint.png", format="PNG")
    mockups.append(("2. Scan Sampah + Hint & Rotate", "mockup_02_scan_trash_hint.png", m2.convert("RGB")))

    # Mockup 3: Marker Tidak Terdeteksi
    m3 = Image.new("RGBA", (W, H), (44, 52, 48, 255))
    d3 = ImageDraw.Draw(m3)
    draw_phone_frame_header(d3, W, "LAYAR 3: KAMERA MENCARI MARKER (TUTORIAL #4)")
    paste_rgba_fit(m3, UI_DIR / "Buttons" / "Btn_Icon_Back.png", 64, 96, 72, 72)
    paste_rgba_fit(m3, UI_DIR / "Panels" / "HUD_ScanReticle.png", W // 2, H // 2 - 20, 440, 440)
    paste_rgba_fit(m3, UI_DIR / "Panels" / "Panel_MarkerLost.png", W // 2, H // 2 + 120, 720, 235)
    m3.convert("RGB").save(DOCS_IMG_DIR / "mockup_03_marker_lost.png", format="PNG")
    mockups.append(("3. Marker Tidak Terdeteksi", "mockup_03_marker_lost.png", m3.convert("RGB")))

    # Mockup 4: Mini-Game Arena + Popup Benar (true transparent floating bins over Arena marker!)
    m4 = Image.new("RGBA", (W, H), (58, 66, 62, 255))
    d4 = ImageDraw.Draw(m4)
    d4.polygon([(80, 330), (1200, 330), (1280, 720), (0, 720)], fill=(128, 116, 104, 255))
    arena_card = Image.open(UPLOAD_DIR / "00_Arena_3Bins.jpg").convert("RGBA").resize((660, 466), Image.Resampling.LANCZOS)
    m4.paste(arena_card, (310, 210), mask=arena_card)
    # Draw dark steel stand rails + paste 3 transparent bin thumbnails floating cleanly over marker
    d4.line([(395, 445), (845, 445)], fill=(22, 24, 26, 255), width=10)
    d4.line([(415, 445), (415, 480)], fill=(22, 24, 26, 255), width=8)
    d4.line([(825, 445), (825, 480)], fill=(22, 24, 26, 255), width=8)
    for bx, tb in [(475, "Thumb_Bin_Organik.png"), (620, "Thumb_Bin_Anorganik.png"), (765, "Thumb_Bin_B3.png")]:
        paste_rgba_fit(m4, THUMBS_DIR / tb, bx, 355, 195, 225)
    # Floating trash item being sorted
    paste_rgba_fit(m4, THUMBS_DIR / "Thumb_Item_Anorganik_BotolPlastik.png", 345, 245, 120, 120)
    draw_phone_frame_header(d4, W, "LAYAR 4: MODE MAIN MINI-GAME & VALIDASI JAWABAN")
    paste_rgba_fit(m4, UI_DIR / "Buttons" / "Btn_Icon_Home.png", 64, 96, 72, 72)
    paste_rgba_fit(m4, UI_DIR / "Panels" / "HUD_ScorePill.png", W - 180, 96, 300, 72)
    draw_centered_text(d4, W - 180, 96, "SKOR: 80  |  ITEM 4/6", load_font(FONT_NARROW_BOLD, 24), (255, 255, 255, 255))
    paste_rgba_fit(m4, UI_DIR / "Panels" / "Popup_Benar_Fakta.png", W - 260, 520, 440, 260)
    draw_centered_text(d4, W - 260, 520, "Botol PET dapat didaur", load_font(FONT_BOLD, 22), (32, 44, 36, 255))
    draw_centered_text(d4, W - 260, 552, "ulang jadi serat kain!", load_font(FONT_BOLD, 22), (32, 44, 36, 255))
    m4.convert("RGB").save(DOCS_IMG_DIR / "mockup_04_minigame_arena.png", format="PNG")
    mockups.append(("4. Mini-Game Arena", "mockup_04_minigame_arena.png", m4.convert("RGB")))

    OW, OH = 1600, 980
    ov = Image.new("RGB", (OW, OH), (236, 240, 244))
    od = ImageDraw.Draw(ov)
    od.rectangle((0, 0, OW, 72), fill=(24, 72, 42))
    draw_centered_text(od, OW // 2, 36, "RANCANGAN MOCKUP UI/UX - ECOSMART AR (KELOMPOK - KELAS B)", load_font(FONT_NARROW_BOLD, 34), (255, 255, 255))
    for i, (mlbl, _, mim) in enumerate(mockups):
        r, c = i // 2, i % 2
        px, py = 32 + c * 784, 92 + r * 438
        od.rounded_rectangle((px, py, px + 752, py + 418), radius=16, fill=(255, 255, 255), outline=(196, 206, 200), width=2)
        im_r = mim.resize((720, 365), Image.Resampling.LANCZOS)
        ov.paste(im_r, (px + 16, py + 12))
        draw_centered_text(od, px + 376, py + 396, mlbl, load_font(FONT_BOLD, 22), (30, 42, 34))
    ov.save(DOCS_IMG_DIR / "mockup_grid_overview.png", format="PNG")


def main() -> None:
    build_all_16_markers_and_sheets()
    build_new_ui_sprites()
    build_mockups()
    print("Generated 16 Vuforia markers, 5 printable A4 sheets, new UI sprites, and 4 mockups.")


if __name__ == "__main__":
    main()
