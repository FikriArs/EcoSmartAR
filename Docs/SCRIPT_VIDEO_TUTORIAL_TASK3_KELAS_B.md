# Panduan & Naskah Video Tutorial Task 3 (`Kelompok - Kelas B`)

**Topik:** Implementasi **Markerless AR (Vuforia Ground Plane)** & **Video AR** untuk Proyek Tugas Besar **EcoSmartAR FT-UNTIRTA**  
**Batas Pengumpulan:** Rabu, 9 Desember 2026 pukul 23:59 WIB (Google Classroom — setiap anggota kelompok wajib mengumpulkan tautan YouTube yang sama).

---

## 1. Pembagian Tugas Rekaman Video Tutorial (Kelompok - Kelas B)

| Bagian Video | Durasi Saran | Penanggung Jawab | Apa yang Direkam & Dijelaskan |
|---|---:|---|---|
| **1. Intro & Konsep** | ~1 menit | **Rendy Ilyasa** | Perkenalan kelompok & NIM (`Kelompok - Kelas B`), pengingat konsep EcoSmartAR di lingkungan FT UNTIRTA (3 tong: Organik, Anorganik, B3 + 12 item sampah). |
| **2. Tutorial Markerless AR (Ground Plane)** | ~3–4 menit | **Tubagus Muhammad Fikri Arsyad (Ars)** | Tunjukkan konfigurasi di Unity `Scene_04_Markerless_GroundPlane`: `ARCamera`, `Ground Plane Stage` (`AnchorBehaviour`), `Plane Finder` (`PlaneFinderBehaviour` + `ContentPositioningBehaviour` + `DefaultPlaneIndicator`), cara memasukkan 16 model 3D UNTIRTA & script `MarkerlessARController.cs` (menampilkan Nama, Hint Tong, Deskripsi, Putar 360°, Scale +/-). |
| **3. Tutorial Video AR** | ~2–3 menit | **Muhammad Syifa Ghazaly** | Tunjukkan konfigurasi di Unity `Scene_05_VideoAR`: `ImageTarget_VideoAR_Arena` (`Arena_3Bins`), membuat `ARVideoQuad` dengan material `Unlit/Texture`, memasang komponen `VideoPlayer` (`EcoSmartAR_Edukasi_FT_UNTIRTA.mp4`, Render Mode = *Material Override*), `AudioSource`, serta script `ARVideoPlaybackController.cs` (`OnTargetFound` auto-play & `OnTargetLost` pause + muncul *Marker Tidak Terdeteksi*). |
| **4. Demonstrasi Aplikasi** | ~2–3 menit | **Semua / Gabungan HP atau Webcam** | 1) Buka `Scene_01_MainMenu` → klik **MARKERLESS AR** → deteksi permukaan datar (meja/lantai atau `Vuforia_Emulator_GroundPlane.pdf` di Play Mode) → ketuk layar untuk menempatkan 3 Tong UNTIRTA & item sampah → tekan **Lanjut >** untuk ganti objek dan tunjukkan UI **Nama + Hint + Deskripsi** + **Putar** + **Scale**.<br>2) Kembali ke Menu → klik **VIDEO AR** → arahkan kamera ke marker `00_Arena_3Bins.jpg` → video edukasi FT UNTIRTA otomatis terputar di atas marker; saat marker dijauhkan, video jeda & muncul *"Marker Tidak Terdeteksi"*. |

---

## 2. Catatan Penting Saat Rekaman (Agar Nilai Maksimal)

1. **Jangan hanya hasil akhir!** Pastikan layar **Unity Inspector**, **Hierarchy**, dan **Script C#** direkam jelas saat menjelaskan tahap pembuatannya.
2. **Untuk Testing Markerless AR:**
   - **Di HP Android (paling bagus untuk demo permukaan nyata):** Syifa/tim build APK dari Unity (*File → Build Settings → Android → Switch Platform → Build*), lalu rekam layar HP saat mengarahkan kamera ke meja/lantai dan mengetuk layar untuk meletakkan tong 3D UNTIRTA.
   - **Di PC Unity Play Mode (cadangan jika belum build APK):** Print atau buka `Vuforia_Markers/Printable_Sheets_A4/Vuforia_Emulator_GroundPlane.pdf` di layar kedua/tablet sebagai simulasi lantai untuk `Plane Finder`.
3. **Jika ingin mengganti isi Video AR (`Scene_05_VideoAR`):**
   - Cukup timpa file `UnityProject/Assets/EcoSmartAR/Videos/EcoSmartAR_Edukasi_FT_UNTIRTA.mp4` dengan video `.mp4` milik kelompok (tetap pakai nama file yang sama), Unity otomatis meng-update tanpa perlu ubah scene!

---

## 3. Template Judul & Deskripsi YouTube (Siap Copy-Paste)

**Judul Video:**
> Tutorial Implementasi Markerless AR (Ground Plane) & Video AR Unity Vuforia – EcoSmartAR FT UNTIRTA | Kelompok Kelas B

**Pengaturan Privasi:** `Unlisted` atau `Public` *(jangan `Private` agar dosen bisa menonton)*.

**Deskripsi Video YouTube:**
```text
Video Tutorial Tugas 3 – Implementasi Markerless Augmented Reality (Ground Plane) dan Video AR menggunakan Unity 2022.3 & Vuforia Engine 11.4 untuk proyek Tugas Besar EcoSmartAR (Aplikasi Edukasi Pemilahan Sampah di Lingkungan FT UNTIRTA).

Kelompok - Kelas B (Sistem Multimedia, Teknik Informatika FT UNTIRTA):
- 337230075 – Rendy Ilyasa (Ketua / 2D Asset)
- 3337230085 – Muhammad Syifa Ghazaly (Programmer)
- 3337220118 – Tubagus Muhammad Fikri Arsyad (3D Asset)

Materi yang dibahas dalam video:
00:00 Intro Kelompok & Konsep EcoSmartAR FT UNTIRTA
01:00 Konfigurasi Markerless AR (Vuforia Ground Plane Stage & Plane Finder)
04:00 Implementasi Aset 3D, Rotate, Scale & UI Nama/Deskripsi (MarkerlessARController)
06:00 Implementasi Video AR pada Image Target (VideoPlayer & ARVideoPlaybackController)
08:00 Demonstrasi Aplikasi (Deteksi Permukaan, Penempatan 3D & Video AR)
```
