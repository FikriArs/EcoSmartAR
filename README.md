# EcoSmartAR – Aplikasi Edukasi Pemilahan Sampah Berbasis AR (FT UNTIRTA)

Proyek Tugas Besar Mata Kuliah Sistem Multimedia — **Kelompok - Kelas B**

| NIM | Nama | Peran |
|---|---|---|
| `337230075` | Rendy Ilyasa | 2D Asset & UI/UX |
| `3337230085` | Muhammad Syifa Ghazaly | Programmer (Unity & Vuforia) |
| `3337220118` | Tubagus Muhammad Fikri Arsyad | 3D Asset & Marker |

---

## Struktur Repositori

- **`Assets_3D_2D/`** — Aset siap pakai untuk Unity (`Models_3D/` berisi 3 tong berlogo UNTIRTA + rangka + 12 item sampah FBX; `Sprites_2D/` berisi logo, background, tombol, popup, kartu Belajar, ikon, dan 15 thumbnail 3D).
- **`Vuforia_Markers/`**
  - `Upload_To_Vuforia/` — 16 file `.jpg` siap di-upload ke *Vuforia Target Manager*.
  - `Printable_Sheets_A4/` — 5 lembar A4 siap cetak untuk pengujian kamera & demo.
  - `Database_UnityPackage/` — Tempat menyimpan `.unitypackage` database hasil unduhan dari Vuforia.
- **`Source_Files/`** — File sumber Blender (`.blend`), skrip generator Python, dan foto/logo referensi UNTIRTA.
- **`Laporan/`** — Laporan `.docx` (`Laporan_Tahapan_Tugas_Besar_EcoSmartAR_KelasB.docx`), proposal awal (`Referensi_Proposal_Awal_KelasB.docx`), dan slide acuan tahapan tugas besar (`Referensi_Slide_Tahapan_Tugas_Besar.jpg`).
- **`Docs/`** — Daftar deskripsi + script Unity (`Data_Deskripsi_Sampah_FT_UNTIRTA.md`), panduan setup (`UNITY_AND_VUFORIA_GUIDE.md`), dan gambar mockup/preview.
- **`GDrive_Staging/`** — Folder lokal *(di-ignore Git)* untuk file besar (>100 MB) seperti Vuforia Engine SDK `.tgz`, build `.apk`, dan video `.mp4` sebelum diunggah ke Google Drive.

## Mulai Cepat
1. Baca panduan lengkap di [Docs/UNITY_AND_VUFORIA_GUIDE.md](Docs/UNITY_AND_VUFORIA_GUIDE.md).
2. Lihat daftar isi 16 marker & script Unity di [Docs/Data_Deskripsi_Sampah_FT_UNTIRTA.md](Docs/Data_Deskripsi_Sampah_FT_UNTIRTA.md).
