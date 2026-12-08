# EcoSmartAR – Aplikasi Edukasi Pemilahan Sampah Berbasis AR (FT UNTIRTA)

Proyek Tugas Besar Mata Kuliah Sistem Multimedia — **Kelompok - Kelas B**

| NIM | Nama | Peran |
|---|---|---|
| `337230075` | Rendy Ilyasa | 2D Asset & UI/UX |
| `3337230085` | Muhammad Syifa Ghazaly | Programmer (Unity & Vuforia) |
| `3337220118` | Tubagus Muhammad Fikri Arsyad | 3D Asset & Marker |

---

## Struktur Repositori

- **`UnityProject/`** — Proyek Unity **2022.3.62f3 + Vuforia 11.4.4** siap buka & build (`Scene_01_MainMenu`, `Scene_02_ModeBelajar_ScanAR`, `Scene_03_ModeMain_MiniGame`, `Scene_04_Markerless_GroundPlane`, `Scene_05_VideoAR`, seluruh 16 Image Target, Video AR, serta script C# di `Assets/EcoSmartAR/Scripts/`).
- **`Assets_3D_2D/`** — Aset sumber siap pakai (`Models_3D/` berisi 3 tong berlogo UNTIRTA + rangka + 12 item sampah FBX; `Sprites_2D/` berisi logo, background, tombol, popup, kartu Belajar, ikon, dan 15 thumbnail 3D).
- **`Vuforia_Markers/`**
  - `Upload_To_Vuforia/` — 16 file `.jpg` siap di-upload ke *Vuforia Target Manager*.
  - `Printable_Sheets_A4/` — 5 lembar A4 + `Vuforia_Emulator_GroundPlane.pdf` (untuk uji Markerless di PC Play Mode).
  - `Database_UnityPackage/` — Berisi `EcoSmartAR.unitypackage` (16 Image Targets aktif).
- **`Source_Files/`** — File sumber Blender (`.blend`), skrip generator Python, dan foto/logo referensi UNTIRTA.
- **`Laporan/`** — Laporan `.docx` (`Laporan_Tahapan_Tugas_Besar_EcoSmartAR_KelasB.docx`), proposal awal (`Referensi_Proposal_Awal_KelasB.docx`), dan slide acuan tahapan tugas besar (`Referensi_Slide_Tahapan_Tugas_Besar.jpg`).
- **`Docs/`** — Naskah video tutorial Task 3 (`SCRIPT_VIDEO_TUTORIAL_TASK3_KELAS_B.md`), daftar deskripsi + script Unity (`Data_Deskripsi_Sampah_FT_UNTIRTA.md`), panduan setup (`UNITY_AND_VUFORIA_GUIDE.md`), dan gambar mockup/preview.
- **`GDrive_Staging/`** — Folder lokal *(di-ignore Git)* untuk file besar (>100 MB) seperti `com.ptc.vuforia.engine-11.4.4.tgz`, build `.apk`, dan video `.mp4` sebelum diunggah ke Google Drive.

## Mulai Cepat
1. Buka `UnityProject/` menggunakan **Unity Hub (2022.3.62f3)** (untuk anggota tim baru setelah `git pull`, taruh `com.ptc.vuforia.engine-11.4.4.tgz` dari Google Drive ke `UnityProject/Packages/` sebelum membuka proyek).
2. Baca panduan lengkap di [Docs/UNITY_AND_VUFORIA_GUIDE.md](Docs/UNITY_AND_VUFORIA_GUIDE.md).
