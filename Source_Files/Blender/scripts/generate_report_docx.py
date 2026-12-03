"""Generate the formatted academic .docx report for EcoSmartAR (Kelompok - Kelas B).

Covers all 4 stages of Tahapan Tugas Besar Augmented Reality:
    01. Identifikasi Masalah (FT UNTIRTA)
    02. Ide & Topik Proyek
    03. Rancangan Mockup (UI/UX & Alur Interaksi)
    04. Kebutuhan 3D & Marker (3 Tong UNTIRTA, 12 Sampah, 16 Vuforia Markers)

Run:
    python E:/EcoSmartAR/Source_Files/Blender/scripts/generate_report_docx.py
"""

from __future__ import annotations

from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

ROOT = Path(r"E:\EcoSmartAR")
DOCS_DIR = ROOT / "Docs"
IMG_DIR = DOCS_DIR / "images"
REF_DIR = ROOT / "Source_Files" / "Reference"
OUT_DOCX = ROOT / "Laporan" / "Laporan_Tahapan_Tugas_Besar_EcoSmartAR_KelasB.docx"

GREEN_DARK = RGBColor(24, 92, 42)
SLATE_DARK = RGBColor(38, 46, 42)
GRAY_MUTED = RGBColor(95, 105, 98)


def set_cell_bg(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Header row
    hdr_cells = table.rows[0].cells
    for idx, text in enumerate(headers):
        c = hdr_cells[idx]
        set_cell_bg(c, "1B6B2F")
        set_cell_margins(c, top=100, bottom=100, left=110, right=110)
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(255, 255, 255)
        if col_widths:
            c.width = Inches(col_widths[idx])

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F3F7F4" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            c = row_cells[c_idx]
            set_cell_bg(c, bg)
            set_cell_margins(c, top=75, bottom=75, left=110, right=110)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.name = "Calibri"
            run.font.size = Pt(9.5)
            run.font.color.rgb = SLATE_DARK
            if col_widths:
                c.width = Inches(col_widths[c_idx])


def add_section_heading(doc: Document, num: str, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(f"{num}. {title}")
    r1.bold = True
    r1.font.name = "Calibri"
    r1.font.size = Pt(14)
    r1.font.color.rgb = GREEN_DARK

    # Bottom accent border under heading
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="3" w:color="1B6B2F"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def add_subheading(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)
    r.font.color.rgb = SLATE_DARK


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.18
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = SLATE_DARK


def add_bullet(doc: Document, lead: str, body: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    rl = p.add_run(lead)
    rl.bold = True
    rl.font.name = "Calibri"
    rl.font.size = Pt(10.5)
    rl.font.color.rgb = SLATE_DARK
    rb = p.add_run(body)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10.5)
    rb.font.color.rgb = SLATE_DARK


def add_figure(doc: Document, img_path: Path, width_in: float, caption: str) -> None:
    if not img_path.exists():
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    rc = p_cap.add_run(caption)
    rc.italic = True
    rc.font.name = "Calibri"
    rc.font.size = Pt(9.5)
    rc.font.color.rgb = GRAY_MUTED


def build_report() -> None:
    doc = Document()

    # A4 page margins
    for sec in doc.sections:
        sec.page_width = Inches(8.27)
        sec.page_height = Inches(11.69)
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.90)
        sec.right_margin = Inches(0.90)

        # Footer with group info
        ft = sec.footer.paragraphs[0]
        ft.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rft = ft.add_run("EcoSmartAR FT-UNTIRTA  |  Kelompok - Kelas B  |  Sistem Multimedia")
        rft.font.name = "Calibri"
        rft.font.size = Pt(8.5)
        rft.font.color.rgb = GRAY_MUTED

    # -----------------------------------------------------------------------
    # COVER / HEADER BLOCK
    # -----------------------------------------------------------------------
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_after = Pt(6)
    if (REF_DIR / "logo_untirta.png").exists():
        p_logo.add_run().add_picture(str(REF_DIR / "logo_untirta.png"), width=Inches(1.05))

    p_kicker = doc.add_paragraph()
    p_kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_kicker.paragraph_format.space_after = Pt(2)
    rk = p_kicker.add_run("LAPORAN TAHAPAN TUGAS BESAR • AUGMENTED REALITY")
    rk.bold = True
    rk.font.name = "Calibri"
    rk.font.size = Pt(11)
    rk.font.color.rgb = GREEN_DARK

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(4)
    rt = p_title.add_run("EcoSmartAR: Aplikasi Edukasi Pemilahan Sampah\ndi Lingkungan Kampus FT UNTIRTA Berbasis Augmented Reality")
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(17)
    rt.font.color.rgb = SLATE_DARK

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(12)
    rs = p_sub.add_run("Mata Kuliah Sistem Multimedia  •  Kelompok - Kelas B\nJurusan Teknik Informatika, Fakultas Teknik Universitas Sultan Ageng Tirtayasa")
    rs.font.name = "Calibri"
    rs.font.size = Pt(10.5)
    rs.font.color.rgb = GRAY_MUTED

    add_styled_table(
        doc,
        ["Peran / Status", "NIM", "Nama Mahasiswa", "Tanggung Jawab Utama"],
        [
            ["Ketua Kelompok – 2D Asset", "337230075", "Rendy Ilyasa", "Desain UI/UX, Ikon, Kartu Belajar, Background & Asset 2D"],
            ["Anggota – Programmer", "3337230085", "Muhammad Syifa Ghazaly", "Implementasi Unity, Vuforia Multi-Image Target, Script Interaksi"],
            ["Anggota – 3D Asset", "3337220118", "Tubagus Muhammad Fikri Arsyad", "Pemodelan 3D Tong UNTIRTA & 12 Item Sampah, Tekstur & Desain Marker"],
        ],
        col_widths=[1.75, 1.05, 1.95, 1.72],
    )

    # -----------------------------------------------------------------------
    # 01. IDENTIFIKASI MASALAH
    # -----------------------------------------------------------------------
    add_section_heading(doc, "01", "IDENTIFIKASI MASALAH")
    add_body(
        doc,
        "Berdasarkan hasil observasi langsung di lingkungan selasar, kantin, dan area gedung Fakultas Teknik "
        "Universitas Sultan Ageng Tirtayasa (FT UNTIRTA), fasilitas tempat sampah terpilah sebenarnya sudah "
        "disediakan dalam tiga kategori utama: Tong Hijau (Sampah Organik), Tong Kuning (Sampah Non-Organik/Anorganik), "
        "dan Tong Merah (Sampah B3). Namun pada praktiknya, masih sering dijumpai sampah yang tercampur—"
        "misalnya gelas plastik es kopi dan botol mineral dibuang ke tong organik, atau baterai bekas dan limbah "
        "praktikum kecil dibuang ke tempat sampah biasa.",
    )
    add_body(
        doc,
        "Selain itu, di beberapa titik koridor FT UNTIRTA terdapat dua jenis tempat sampah berbeda yang diletakkan "
        "berdampingan (kotak pilah kertas/plastik dan tiga tong silinder Organik/Non-Organik/B3), sedangkan media "
        "edukasi yang tersedia hanya berupa stiker statis pada badan tong. Hal ini membuat sivitas akademika maupun "
        "pelajar/pengunjung kurang terbantu saat harus mengambil keputusan cepat mengenai tempat pembuangan yang tepat.",
    )
    add_figure(
        doc,
        REF_DIR / "reference_bins_untirta.jpg",
        2.35,
        "Gambar 1. Kondisi nyata fasilitas tempat sampah 3 kategori (Organik, Non-Organik, B3) di selasar lingkungan kampus UNTIRTA.",
    )

    # -----------------------------------------------------------------------
    # 02. IDE & TOPIK PROYEK
    # -----------------------------------------------------------------------
    add_section_heading(doc, "02", "IDE & TOPIK PROYEK")
    add_body(
        doc,
        "Untuk menjawab permasalahan tersebut, Kelompok - Kelas B merancang EcoSmartAR FT-UNTIRTA, sebuah aplikasi "
        "edukasi pemilahan sampah interaktif berbasis Augmented Reality (Marker-Based AR dengan Unity dan Vuforia). "
        "Aplikasi ini menggabungkan dua mode pengalaman belajar agar sesuai untuk mahasiswa, siswa SD–SMP yang "
        "berkunjung, guru, dan masyarakat umum:",
    )
    add_bullet(
        doc,
        "Mode Belajar (Multi-Marker Scan & Kenali): ",
        "Pengguna dapat memindai kartu marker fisik jenis sampah maupun marker tong secara acak. Saat marker "
        "terdeteksi, objek 3D muncul dengan fitur putar 360° (Rotate), disertai panel UI di layar yang menampilkan "
        "Nama Sampah, Hint/Petunjuk Tong Tujuan (Tong Hijau / Kuning / Merah UNTIRTA), serta deskripsi singkat "
        "konteks kampus FT UNTIRTA. Jika kamera tidak mendeteksi marker, muncul notifikasi 'Marker Tidak Terdeteksi'.",
    )
    add_bullet(
        doc,
        "Mode Main (Mini-Game Pemilahan Sampah): ",
        "Ketika kamera diarahkan ke Kartu Marker Arena Utama (00), tiga tempat sampah 3D khas UNTIRTA (Organik, "
        "Anorganik, dan B3) berdiri di atas rangka besi hitam muncul sekaligus di atas marker. Item sampah 3D "
        "muncul satu per satu, dan pengguna menyentuh/menyeret item tersebut ke tong yang tepat untuk mendapatkan "
        "skor, animasi, efek suara, dan fakta edukasi singkat.",
    )

    # -----------------------------------------------------------------------
    # 03. RANCANGAN MOCKUP
    # -----------------------------------------------------------------------
    add_section_heading(doc, "03", "RANCANGAN MOCKUP (UI/UX & ALUR INTERAKSI)")
    add_body(
        doc,
        "Antarmuka EcoSmartAR dirancang dengan gaya visual cerah, ramah pengguna, dan mudah dibaca pada layar "
        "ponsel Android. Alur interaksi pengguna dibagi menjadi empat kondisi layar utama sebagai berikut:",
    )
    add_styled_table(
        doc,
        ["Layar", "Nama Tampilan", "Fungsi & Elemen Antarmuka Utama"],
        [
            ["Layar 1", "Menu Utama", "Menampilkan Logo EcoSmartAR, Logo UNTIRTA, tombol suara & info, serta pilihan mode Belajar, Main, dan Keluar."],
            ["Layar 2", "Mode Scan & Kenali (Hint)", "Menampilkan objek 3D di atas kartu marker yang dipindai, tombol Putar 360°, badge Hint Tong Tujuan, dan panel Nama + Deskripsi."],
            ["Layar 3", "Marker Tidak Terdeteksi", "Menampilkan reticle kamera dan panel peringatan kuning saat tidak ada marker yang tertangkap kamera."],
            ["Layar 4", "Mode Main Mini-Game", "Menampilkan 3 Tong 3D UNTIRTA di atas Arena Marker, HUD Skor/Jumlah Item, serta popup validasi Benar (+Fakta) / Salah."],
        ],
        col_widths=[0.85, 1.85, 3.77],
    )
    add_figure(
        doc,
        IMG_DIR / "mockup_grid_overview.png",
        6.35,
        "Gambar 2. Empat rancangan mockup antarmuka EcoSmartAR FT-UNTIRTA (Menu Utama, Scan + Hint & Rotate, Marker Hilang, dan Mini-Game).",
    )

    # -----------------------------------------------------------------------
    # 04. KEBUTUHAN ASET 3D & RANCANGAN MARKER
    # -----------------------------------------------------------------------
    add_section_heading(doc, "04", "KEBUTUHAN ASET 3D & RANCANGAN MARKER FISIK")
    add_subheading(doc, "4.1 Aset 3D Tempat Sampah Kampus UNTIRTA & 12 Item Sampah")
    add_body(
        doc,
        "Seluruh aset 3D dibuat menggunakan Blender 4.4 dengan gaya low-poly stylized agar ringan dijalankan pada "
        "perangkat mobile AR (total 6.240 triangles untuk keseluruhan set 3 tong + rangka besi, dan 120–896 triangles "
        "per item sampah). Model 3 tong mereplikasi langsung bentuk tong silinder bertutup kubah dengan lubang masuk "
        "melengkung, rangka pipa besi hitam berkaki T, serta tekstur berlogo resmi Universitas Sultan Ageng Tirtayasa.",
    )
    add_figure(
        doc,
        IMG_DIR / "preview_bins_front.png",
        4.60,
        "Gambar 3. Hasil pemodelan 3D 3 tempat sampah berlogo UNTIRTA di atas rangka besi hitam (Organik, Anorganik, B3).",
    )
    add_figure(
        doc,
        IMG_DIR / "preview_trash_items.png",
        5.15,
        "Gambar 4. Dua belas model 3D item sampah kampus: Baris atas Organik (4), Tengah Anorganik (4), Bawah B3 (4).",
    )

    add_styled_table(
        doc,
        ["No", "Nama File FBX", "Kategori", "Tris", "Konteks Sampah FT UNTIRTA"],
        [
            ["1", "EcoSmartAR_3Bins_OnStand.fbx", "Arena 3 Tong", "6,240", "Gabungan Tong Hijau, Kuning, Merah + Rangka Besi"],
            ["2", "Bin_Organik.fbx", "Tong Hijau", "1,692", "Tong Organik berlogo UNTIRTA (satuan)"],
            ["3", "Bin_Anorganik.fbx", "Tong Kuning", "1,692", "Tong Anorganik berlogo UNTIRTA (satuan)"],
            ["4", "Bin_B3.fbx", "Tong Merah", "1,692", "Tong B3 Berbahaya berlogo UNTIRTA (satuan)"],
            ["5", "Item_Organik_KulitPisang.fbx", "Organik", "344", "Sisa buah dari area kantin mahasiswa"],
            ["6", "Item_Organik_SisaApel.fbx", "Organik", "684", "Sisa buah apel yang cepat terurai alami"],
            ["7", "Item_Organik_TulangIkan.fbx", "Organik", "284", "Sisa lauk makan siang kantin kampus"],
            ["8", "Item_Organik_DaunKering.fbx", "Organik", "200", "Guguran daun kering taman & selasar FT"],
            ["9", "Item_Anorganik_BotolPlastik.fbx", "Anorganik", "672", "Botol air mineral mahasiswa (plastik PET)"],
            ["10", "Item_Anorganik_KalengMinuman.fbx", "Anorganik", "460", "Kaleng minuman aluminium siap daur ulang"],
            ["11", "Item_Anorganik_KardusBekas.fbx", "Anorganik", "120", "Kardus kemasan makanan/paket mahasiswa"],
            ["12", "Item_Anorganik_GelasPlastik.fbx", "Anorganik", "640", "Gelas plastik es kopi & sedotan mahasiswa"],
            ["13", "Item_B3_Baterai.fbx", "B3", "448", "Baterai bekas mouse / alat praktikum lab"],
            ["14", "Item_B3_LampuBohlam.fbx", "B3", "896", "Limbah bohlam rusak ruang kelas / lab"],
            ["15", "Item_B3_KalengAerosol.fbx", "B3", "516", "Kaleng semprot bertekanan mudah meledak"],
            ["16", "Item_B3_BotolObatKimia.fbx", "B3", "560", "Botol cairan kimia / obat dari laboratorium"],
        ],
        col_widths=[0.42, 2.15, 0.95, 0.58, 2.37],
    )

    add_subheading(doc, "4.2 Rancangan 16 Multi-Image Target (Marker Fisik Vuforia)")
    add_body(
        doc,
        "Untuk memenuhi kebutuhan Multi Image Target, dirancang 16 kartu marker fisik unik (1 Marker Arena Utama "
        "berukuran 0,18 m, 3 Marker Tong berukuran 0,12 m, dan 12 Kartu Sampah berukuran 0,10 m). Setiap marker "
        "menggunakan bingkai mosaik segitiga berpola acak deterministik dan konstelasi bintang asimetris yang berbeda "
        "antar-kartu, sehingga memiliki ratusan sudut fitur tajam (rating target tinggi di Vuforia) dan tidak saling "
        "tertukar saat dipindai kamera secara bersamaan maupun bergantian.",
    )
    add_figure(
        doc,
        IMG_DIR / "markers_grid_overview.png",
        6.10,
        "Gambar 5. Rancangan lengkap 16 Kartu Marker Vuforia EcoSmartAR FT-UNTIRTA (00 Arena, 01–03 Tong, 04–15 Sampah).",
    )

    doc.save(OUT_DOCX)
    print(f"Saved report successfully to {OUT_DOCX}")


if __name__ == "__main__":
    build_report()
