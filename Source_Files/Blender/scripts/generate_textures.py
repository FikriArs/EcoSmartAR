"""Generate crisp PNG textures for EcoSmartAR 3D bins and trash items.

Outputs opaque PNG albedo textures into:
    C:/Users/tbfik/.gemini/antigravity/scratch/EcoSmartAR/UnityReady/Textures/
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(r"E:\EcoSmartAR\Assets_3D_2D\Models_3D\Textures")
UNTIRTA_LOGO = Path(r"E:\EcoSmartAR\Source_Files\Reference\logo_untirta.png")
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_NARROW_BOLD = r"C:\Windows\Fonts\ARIALNB.TTF"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a TrueType font at the given pixel size."""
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
    fill: tuple[int, int, int],
) -> None:
    """Draw text centered horizontally and vertically at (cx, cy)."""
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), text, font=font, fill=fill)


def draw_campus_emblem(draw: ImageDraw.ImageDraw, cx: int, cy: int, radius: int) -> None:
    """Draw a crisp gold-and-green circular crest inspired by the campus bin emblem."""
    # Outer gold ring
    draw.ellipse(
        (cx - radius, cy - radius, cx + radius, cy + radius),
        fill=(242, 198, 48),
        outline=(255, 240, 170),
        width=3,
    )
    # Inner dark green disc
    r_in = int(radius * 0.78)
    draw.ellipse(
        (cx - r_in, cy - r_in, cx + r_in, cy + r_in),
        fill=(20, 88, 42),
        outline=(255, 220, 90),
        width=2,
    )
    # Stylized gold leaf / flame + star motif inside
    pts = [
        (cx, cy - int(r_in * 0.62)),
        (cx + int(r_in * 0.28), cy - int(r_in * 0.12)),
        (cx + int(r_in * 0.20), cy + int(r_in * 0.48)),
        (cx, cy + int(r_in * 0.30)),
        (cx - int(r_in * 0.20), cy + int(r_in * 0.48)),
        (cx - int(r_in * 0.28), cy - int(r_in * 0.12)),
    ]
    draw.polygon(pts, fill=(248, 212, 74))
    # Small white center accent dot
    dot_r = max(3, int(radius * 0.11))
    draw.ellipse((cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r), fill=(255, 255, 255))


def draw_pitch_in_pictogram(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    box_w: int,
    box_h: int,
    bg_color: tuple[int, int, int],
) -> None:
    """Draw the classic white rounded-border 'throw trash in bin' pictogram."""
    x0, y0 = cx - box_w // 2, cy - box_h // 2
    x1, y1 = cx + box_w // 2, cy + box_h // 2
    draw.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=bg_color, outline=(255, 255, 255), width=6)

    w_col = (255, 255, 255)
    # Person head
    head_r = int(box_w * 0.085)
    hx = cx + int(box_w * 0.12)
    hy = y0 + int(box_h * 0.22)
    draw.ellipse((hx - head_r, hy - head_r, hx + head_r, hy + head_r), fill=w_col)

    # Person torso
    torso_w = int(box_w * 0.13)
    draw.line(
        [(hx, hy + head_r + 2), (hx + int(box_w * 0.02), y0 + int(box_h * 0.56))],
        fill=w_col,
        width=torso_w,
    )
    # Legs
    hip_x = hx + int(box_w * 0.02)
    hip_y = y0 + int(box_h * 0.55)
    leg_w = max(6, int(box_w * 0.075))
    draw.line([(hip_x - 3, hip_y), (hx - int(box_w * 0.06), y1 - int(box_h * 0.10))], fill=w_col, width=leg_w)
    draw.line([(hip_x + 3, hip_y), (hx + int(box_w * 0.11), y1 - int(box_h * 0.10))], fill=w_col, width=leg_w)

    # Arm reaching left toward small trash bin
    sh_y = hy + head_r + int(box_h * 0.06)
    hand_x = cx - int(box_w * 0.15)
    hand_y = sh_y + int(box_h * 0.08)
    draw.line([(hx - 3, sh_y), (hand_x, hand_y)], fill=w_col, width=max(5, int(box_w * 0.06)))

    # Small falling trash dot
    tr_r = max(4, int(box_w * 0.04))
    tx = cx - int(box_w * 0.22)
    ty = hand_y + int(box_h * 0.09)
    draw.ellipse((tx - tr_r, ty - tr_r, tx + tr_r, ty + tr_r), fill=w_col)

    # Small open waste basket on the left
    bx0 = x0 + int(box_w * 0.13)
    bx1 = cx - int(box_w * 0.09)
    by_top = y0 + int(box_h * 0.56)
    by_bot = y1 - int(box_h * 0.10)
    inset = int((bx1 - bx0) * 0.14)
    draw.polygon(
        [(bx0, by_top), (bx1, by_top), (bx1 - inset, by_bot), (bx0 + inset, by_bot)],
        fill=w_col,
    )


def generate_bin_texture(
    filename: str,
    bg_rgb: tuple[int, int, int],
    line1: str,
    line2: str,
    subtitle: str | None,
) -> None:
    """Create a 1024x1024 cylindrical wrap texture pre-compensated for 2.42:1 cylinder aspect."""
    w, h = 2480, 1024
    img = Image.new("RGB", (w, h), bg_rgb)
    draw = ImageDraw.Draw(img)

    cx = w // 2  # u = 0.5 -> front -Y face
    darker = tuple(max(0, int(c * 0.84)) for c in bg_rgb)
    draw.rectangle((0, 0, w, 95), fill=darker)
    draw.rectangle((0, h - 75, w, h), fill=darker)

    # Official UNTIRTA crest at top (square pixels in 2480x1024 -> true proportions on cylinder)
    if UNTIRTA_LOGO.exists():
        logo = Image.open(UNTIRTA_LOGO).convert("RGBA")
        target_h = 195
        target_w = int(round(logo.width * (target_h / logo.height)))
        logo_resized = logo.resize((target_w, target_h), Image.Resampling.LANCZOS)
        img.paste(logo_resized, (cx - target_w // 2, 215 - target_h // 2), mask=logo_resized)
    else:
        draw_campus_emblem(draw, cx, 215, 76)

    # Header subtitle ("UNIVERSITAS / SULTAN AGENG TIRTAYASA")
    f_univ1 = load_font(FONT_NARROW_BOLD, 27)
    f_univ2 = load_font(FONT_NARROW_BOLD, 29)
    draw_centered_text(draw, cx, 336, "UNIVERSITAS", f_univ1, (255, 255, 255))
    draw_centered_text(draw, cx, 368, "SULTAN AGENG TIRTAYASA", f_univ2, (255, 255, 255))

    # Thin divider rule
    draw.rectangle((cx - 175, 394, cx + 175, 399), fill=(255, 255, 255))

    # Category labels
    f_l1 = load_font(FONT_NARROW_BOLD, 46)
    f_l2 = load_font(FONT_NARROW_BOLD, 60)
    f_sub = load_font(FONT_BOLD, 26)

    draw_centered_text(draw, cx, 442, line1, f_l1, (255, 255, 255))
    draw_centered_text(draw, cx, 504, line2, f_l2, (255, 255, 255))
    if subtitle:
        draw_centered_text(draw, cx, 554, subtitle, f_sub, (245, 245, 235))

    # Bottom white pictogram box
    draw_pitch_in_pictogram(draw, cx, 735, 210, 215, bg_rgb)

    out_img = img.resize((1024, 1024), Image.Resampling.LANCZOS)
    out_img.save(OUT_DIR / filename, format="PNG")


def generate_botol_plastik_texture() -> None:
    """Light aqua bottle wrap with royal-blue/white mineral water band."""
    w, h = 1400, 512
    img = Image.new("RGB", (w, h), (186, 228, 244))
    draw = ImageDraw.Draw(img)

    # Label band across middle
    draw.rectangle((0, 150, w, 365), fill=(22, 108, 198))
    draw.rectangle((0, 150, w, 168), fill=(245, 250, 255))
    draw.rectangle((0, 347, w, 365), fill=(245, 250, 255))
    draw.rectangle((0, 300, w, 347), fill=(15, 78, 155))

    f_main = load_font(FONT_NARROW_BOLD, 64)
    f_sub = load_font(FONT_BOLD, 34)
    draw_centered_text(draw, w // 2, 225, "AQUA", f_main, (255, 255, 255))
    draw_centered_text(draw, w // 2, 278, "MINERAL", f_sub, (210, 238, 255))

    img.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_DIR / "Tex_Item_BotolPlastik.png", format="PNG")


def generate_kaleng_minuman_texture() -> None:
    """Classic red/white/silver soda can wrap."""
    w, h = 1024, 512
    img = Image.new("RGB", (w, h), (204, 24, 34))
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, w, 46), fill=(205, 210, 216))
    draw.rectangle((0, h - 46, w, h), fill=(205, 210, 216))
    draw.polygon([(0, 355), (w, 175), (w, 235), (0, 415)], fill=(250, 250, 250))

    f_main = load_font(FONT_NARROW_BOLD, 68)
    f_sub = load_font(FONT_BOLD, 30)
    draw_centered_text(draw, w // 2, 188, "COLA", f_main, (255, 255, 255))
    draw_centered_text(draw, w // 2, 352, "SODA", f_sub, (255, 235, 235))

    img.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_DIR / "Tex_Item_KalengMinuman.png", format="PNG")


def generate_kardus_texture() -> None:
    """Corrugated kraft cardboard texture with tape stripe and recycle/fragile marks."""
    s = 512
    img = Image.new("RGB", (s, s), (184, 134, 85))
    draw = ImageDraw.Draw(img)

    for y in range(0, s, 12):
        draw.line([(0, y), (s, y)], fill=(172, 124, 77), width=2)

    draw.rectangle((0, 20, s, 82), fill=(214, 175, 118))

    cx, cy = s // 2, 290
    draw.rectangle((cx - 85, cy - 62, cx + 85, cy + 62), outline=(45, 32, 20), width=5)
    f_lbl = load_font(FONT_NARROW_BOLD, 30)
    draw_centered_text(draw, cx, cy - 20, "KARDUS", f_lbl, (45, 32, 20))
    for ax in (cx - 28, cx + 28):
        draw.line([(ax, cy + 42), (ax, cy + 12)], fill=(45, 32, 20), width=5)
        draw.polygon([(ax, cy + 4), (ax - 10, cy + 18), (ax + 10, cy + 18)], fill=(45, 32, 20))

    img.save(OUT_DIR / "Tex_Item_Kardus.png", format="PNG")


def generate_baterai_texture() -> None:
    """Copper-top & black AA battery wrap with +, -, lightning, and B3 badge."""
    w, h = 850, 512
    img = Image.new("RGB", (w, h), (28, 30, 34))
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, w, 165), fill=(214, 118, 28))
    draw.rectangle((0, 160, w, 174), fill=(235, 180, 90))

    f_sign = load_font(FONT_BOLD, 64)
    f_b3 = load_font(FONT_NARROW_BOLD, 42)
    cx = w // 2
    draw_centered_text(draw, cx, 78, "+", f_sign, (25, 20, 15))

    bolt = [
        (cx + 16, 205),
        (cx - 28, 278),
        (cx + 6, 278),
        (cx - 18, 345),
        (cx + 34, 266),
        (cx - 2, 266),
    ]
    draw.polygon(bolt, fill=(248, 208, 48))

    draw.rounded_rectangle((cx - 62, 362, cx + 62, 414), radius=12, fill=(195, 28, 32))
    draw_centered_text(draw, cx, 388, "B3", f_b3, (255, 255, 255))
    draw_centered_text(draw, cx, 460, "-", f_sign, (220, 224, 230))

    img.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_DIR / "Tex_Item_Baterai.png", format="PNG")


def generate_kaleng_aerosol_texture() -> None:
    """Brushed white/silver aerosol spray body with red/yellow hazard band and SPRAY B3."""
    w, h = 800, 512
    img = Image.new("RGB", (w, h), (234, 238, 242))
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 92, w, 138), fill=(212, 32, 36))
    draw.rectangle((0, 138, w, 164), fill=(242, 198, 28))
    draw.rectangle((0, 392, w, 434), fill=(212, 32, 36))

    cx = w // 2
    tri = [(cx, 196), (cx - 64, 290), (cx + 64, 290)]
    draw.polygon(tri, fill=(245, 200, 28), outline=(28, 28, 28), width=6)
    f_bang = load_font(FONT_BOLD, 56)
    draw_centered_text(draw, cx, 254, "!", f_bang, (25, 25, 25))

    f_lbl = load_font(FONT_NARROW_BOLD, 46)
    draw_centered_text(draw, cx, 342, "SPRAY B3", f_lbl, (185, 24, 28))

    img.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_DIR / "Tex_Item_KalengAerosol.png", format="PNG")


def generate_botol_kimia_texture() -> None:
    """Dark amber chemical/medicine bottle with white/red OBAT / B3 warning label."""
    w, h = 1400, 512
    img = Image.new("RGB", (w, h), (108, 54, 16))
    draw = ImageDraw.Draw(img)

    cx = w // 2
    draw.rounded_rectangle((cx - 175, 118, cx + 175, 396), radius=18, fill=(248, 248, 248), outline=(205, 30, 34), width=10)
    draw.rectangle((cx - 165, 128, cx + 165, 192), fill=(205, 30, 34))

    f_hdr = load_font(FONT_NARROW_BOLD, 44)
    f_main = load_font(FONT_NARROW_BOLD, 58)
    draw_centered_text(draw, cx, 160, "BAHAYA", f_hdr, (255, 255, 255))
    draw_centered_text(draw, cx, 248, "OBAT / B3", f_main, (30, 30, 34))

    draw.rectangle((cx - 14, 304, cx + 14, 368), fill=(205, 30, 34))
    draw.rectangle((cx - 42, 326, cx + 42, 346), fill=(205, 30, 34))

    img.resize((512, 512), Image.Resampling.LANCZOS).save(OUT_DIR / "Tex_Item_BotolKimia.png", format="PNG")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 3 Campus Bin Textures (1024x1024)
    generate_bin_texture(
        "Tex_Bin_Organik.png",
        bg_rgb=(27, 107, 47),  # #1B6B2F
        line1="SAMPAH",
        line2="ORGANIK",
        subtitle=None,
    )
    generate_bin_texture(
        "Tex_Bin_Anorganik.png",
        bg_rgb=(217, 155, 22),  # #D99B16
        line1="SAMPAH",
        line2="ANORGANIK",
        subtitle="(NON ORGANIK)",
    )
    generate_bin_texture(
        "Tex_Bin_B3.png",
        bg_rgb=(184, 29, 36),  # #B81D24
        line1="SAMPAH B3",
        line2="BERBAHAYA",
        subtitle=None,
    )

    # 6 Item Label Textures (512x512)
    generate_botol_plastik_texture()
    generate_kaleng_minuman_texture()
    generate_kardus_texture()
    generate_baterai_texture()
    generate_kaleng_aerosol_texture()
    generate_botol_kimia_texture()

    print(f"Generated 9 textures in {OUT_DIR}")


if __name__ == "__main__":
    main()
