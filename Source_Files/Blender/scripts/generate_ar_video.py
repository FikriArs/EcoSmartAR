"""Generate an 18-second animated 720p educational MP4 for EcoSmartAR Video AR.

Outputs:
    E:/EcoSmartAR/UnityProject/Assets/EcoSmartAR/Videos/EcoSmartAR_Edukasi_FT_UNTIRTA.mp4
    E:/EcoSmartAR/Docs/images/preview_video_ar_frames.png

Run:
    python E:/EcoSmartAR/Source_Files/Blender/scripts/generate_ar_video.py
"""

from __future__ import annotations

import math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"E:\EcoSmartAR")
SPRITES_DIR = ROOT / "Assets_3D_2D" / "Sprites_2D"
THUMBS_DIR = SPRITES_DIR / "Thumbnails_3D"
DOCS_IMG_DIR = ROOT / "Docs" / "images"
OUT_VIDEO = ROOT / "UnityProject" / "Assets" / "EcoSmartAR" / "Videos" / "EcoSmartAR_Edukasi_FT_UNTIRTA.mp4"
OUT_PREVIEW = DOCS_IMG_DIR / "preview_video_ar_frames.png"

FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_NARROW_BOLD = r"C:\Windows\Fonts\ARIALNB.TTF"

W, H = 1280, 720
FPS = 24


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


def make_gradient_bg(top_rgb: tuple[int, int, int], bot_rgb: tuple[int, int, int]) -> Image.Image:
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for c in range(3):
        col = np.linspace(top_rgb[c], bot_rgb[c], H, dtype=np.float32)[:, None]
        arr[:, :, c] = np.clip(col, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def make_slide_1() -> Image.Image:
    """Intro slide: EcoSmartAR + UNTIRTA branding."""
    img = make_gradient_bg((20, 78, 42), (14, 46, 28))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((56, 48, W - 56, H - 48), radius=36, fill=(246, 250, 246), outline=(228, 168, 24), width=8)
    paste_rgba_fit(img, SPRITES_DIR / "Branding" / "Logo_UNTIRTA.png", 170, 160, 145, 145)
    paste_rgba_fit(img, SPRITES_DIR / "Branding" / "Logo_EcoSmartAR.png", W // 2 + 30, 275, 760, 275)
    draw_centered_text(d, W // 2, 475, "EDUKASI PEMILAHAN SAMPAH KAMPUS FT UNTIRTA", load_font(FONT_NARROW_BOLD, 42), (22, 86, 40))
    draw_centered_text(d, W // 2, 540, "Organik  •  Anorganik  •  Bahan Berbahaya & Beracun (B3)", load_font(FONT_BOLD, 30), (54, 68, 58))
    d.rounded_rectangle((360, 585, W - 360, 642), radius=20, fill=(27, 112, 49))
    draw_centered_text(d, W // 2, 613, "Kelompok - Kelas B  •  Sistem Multimedia", load_font(FONT_BOLD, 25), (255, 255, 255))
    return img


def make_slide_2() -> Image.Image:
    """3 UNTIRTA Bins overview slide."""
    img = make_gradient_bg((234, 242, 236), (212, 224, 216))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 108), fill=(24, 82, 42))
    draw_centered_text(d, W // 2, 54, "KENALI 3 WARNA TONG SAMPAH FT UNTIRTA", load_font(FONT_NARROW_BOLD, 44), (255, 255, 255))

    paste_rgba_fit(img, DOCS_IMG_DIR / "preview_bins_front.png", W // 2, 345, 740, 420)

    badges = [
        (230, (27, 112, 49), "HIJAU: ORGANIK", "Sisa Makanan & Daun"),
        (640, (217, 150, 18), "KUNING: ANORGANIK", "Plastik, Kaleng & Kardus"),
        (1050, (190, 28, 34), "MERAH: SAMPAH B3", "Baterai, Lampu & Kimia"),
    ]
    for bx, col, t1, t2 in badges:
        d.rounded_rectangle((bx - 185, 560, bx + 185, 682), radius=22, fill=col, outline=(255, 255, 255), width=4)
        draw_centered_text(d, bx, 600, t1, load_font(FONT_NARROW_BOLD, 30), (255, 255, 255))
        draw_centered_text(d, bx, 646, t2, load_font(FONT_REG, 22), (248, 248, 240))
    return img


def make_category_slide(
    title: str,
    subtitle: str,
    tip: str,
    col: tuple[int, int, int],
    soft: tuple[int, int, int],
    bin_thumb: str,
    items: list[tuple[str, str]],
) -> Image.Image:
    img = make_gradient_bg((244, 248, 245), soft)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 118), fill=col)
    draw_centered_text(d, W // 2, 46, title, load_font(FONT_NARROW_BOLD, 48), (255, 255, 255))
    draw_centered_text(d, W // 2, 92, subtitle, load_font(FONT_BOLD, 24), (245, 248, 240))

    # Left bin showcase card
    d.rounded_rectangle((56, 152, 410, 588), radius=28, fill=(255, 255, 255), outline=col, width=6)
    paste_rgba_fit(img, THUMBS_DIR / bin_thumb, 233, 355, 300, 350)
    draw_centered_text(d, 233, 550, "Tong Tujuan", load_font(FONT_NARROW_BOLD, 28), col)

    # Right 4 trash items grid
    xs = [630, 1015]
    ys = [255, 485]
    for idx, (lbl, tfile) in enumerate(items):
        cx = xs[idx % 2]
        cy = ys[idx // 2]
        d.rounded_rectangle((cx - 175, cy - 95, cx + 175, cy + 95), radius=22, fill=(255, 255, 255), outline=(205, 214, 208), width=3)
        paste_rgba_fit(img, THUMBS_DIR / tfile, cx, cy - 18, 155, 125)
        draw_centered_text(d, cx, cy + 68, lbl, load_font(FONT_BOLD, 24), (34, 42, 36))

    d.rounded_rectangle((56, 615, W - 56, 686), radius=20, fill=col)
    draw_centered_text(d, W // 2, 650, tip, load_font(FONT_NARROW_BOLD, 30), (255, 255, 255))
    return img


def main() -> None:
    OUT_VIDEO.parent.mkdir(parents=True, exist_ok=True)
    DOCS_IMG_DIR.mkdir(parents=True, exist_ok=True)

    s1 = make_slide_1()
    s2 = make_slide_2()
    s3 = make_category_slide(
        "1. SAMPAH ORGANIK -> TONG HIJAU",
        "Mudah Terurai Secara Alami",
        "Diolah menjadi pupuk kompos untuk taman kampus FT UNTIRTA!",
        (27, 112, 49),
        (226, 244, 229),
        "Thumb_Bin_Organik.png",
        [
            ("Kulit Pisang", "Thumb_Item_Organik_KulitPisang.png"),
            ("Sisa Apel", "Thumb_Item_Organik_SisaApel.png"),
            ("Tulang Ikan", "Thumb_Item_Organik_TulangIkan.png"),
            ("Daun Kering", "Thumb_Item_Organik_DaunKering.png"),
        ],
    )
    s4 = make_category_slide(
        "2. SAMPAH ANORGANIK -> TONG KUNING",
        "Sulit Terurai, Dapat Didaur Ulang (3R)",
        "Kosongkan sisa cairan minuman sebelum masuk ke Tong Kuning!",
        (212, 146, 16),
        (252, 244, 218),
        "Thumb_Bin_Anorganik.png",
        [
            ("Botol Plastik", "Thumb_Item_Anorganik_BotolPlastik.png"),
            ("Kaleng Minuman", "Thumb_Item_Anorganik_KalengMinuman.png"),
            ("Kardus Kemasan", "Thumb_Item_Anorganik_KardusBekas.png"),
            ("Gelas Es Kopi", "Thumb_Item_Anorganik_GelasPlastik.png"),
        ],
    )
    s5 = make_category_slide(
        "3. SAMPAH B3 -> TONG MERAH",
        "Bahan Berbahaya & Beracun",
        "Pisahkan baterai, lampu & limbah lab agar tidak mencemari lingkungan!",
        (190, 28, 34),
        (252, 232, 234),
        "Thumb_Bin_B3.png",
        [
            ("Baterai Lab", "Thumb_Item_B3_Baterai.png"),
            ("Lampu Bohlam", "Thumb_Item_B3_LampuBohlam.png"),
            ("Kaleng Aerosol", "Thumb_Item_B3_KalengAerosol.png"),
            ("Botol Kimia", "Thumb_Item_B3_BotolObatKimia.png"),
        ],
    )

    slides = [
        (s1, 3.5),
        (s2, 4.0),
        (s3, 3.5),
        (s4, 3.5),
        (s5, 3.5),
    ]

    # Save 2x2 contact preview sheet of key frames
    ov = Image.new("RGB", (1320, 760), (234, 238, 242))
    od = ImageDraw.Draw(ov)
    for i, sim in enumerate([s1, s2, s3, s5]):
        r, c = i // 2, i % 2
        px, py = 20 + c * 650, 20 + r * 365
        ov.paste(sim.resize((630, 354), Image.Resampling.LANCZOS), (px, py))
    ov.save(OUT_PREVIEW, format="PNG")

    # Convert to BGR numpy arrays and encode smooth crossfade MP4
    arrays = [cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR) for im, _ in slides]
    durations = [d for _, d in slides]

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(OUT_VIDEO), fourcc, FPS, (W, H))
    if not writer.isOpened():
        raise RuntimeError("Failed to open OpenCV VideoWriter for mp4v")

    trans_frames = 10  # ~0.4s smooth crossfade between slides
    for idx, (arr, dur) in enumerate(zip(arrays, durations)):
        total_f = int(round(dur * FPS))
        hold_f = total_f - (trans_frames if idx < len(arrays) - 1 else 0)
        for _ in range(hold_f):
            writer.write(arr)
        if idx < len(arrays) - 1:
            next_arr = arrays[idx + 1]
            for tf in range(trans_frames):
                alpha = (tf + 1) / (trans_frames + 1)
                blended = cv2.addWeighted(arr, 1.0 - alpha, next_arr, alpha, 0.0)
                writer.write(blended)

    writer.release()
    size_kb = OUT_VIDEO.stat().st_size / 1024.0
    print(f"Generated {OUT_VIDEO} ({size_kb:.1f} KB, {sum(durations):.1f}s @ {FPS}fps)")


if __name__ == "__main__":
    main()
