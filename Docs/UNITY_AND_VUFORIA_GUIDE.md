# Panduan Setup Vuforia & Unity – EcoSmartAR (`Kelompok - Kelas B`)

---

## A. Langkah Upload Marker ke Vuforia (Oleh Ars – ~3 Menit)

1. Buka [Vuforia Developer Portal](https://developer.vuforia.com/) dan login.
2. Masuk ke **Develop → Target Manager → Add Database**:
   - **Name:** `EcoSmartAR_FT_UNTIRTA`
   - **Type:** `Device`
3. Buka database tersebut, lalu klik **Add Target → Single Image** untuk ke-16 gambar di folder `Vuforia_Markers/Upload_To_Vuforia/`:
   - `00_Arena_3Bins.jpg` → **Width:** `0.18`
   - `01_Bin_Organik.jpg` s/d `03_Bin_B3.jpg` → **Width:** `0.12`
   - `04_Item_...jpg` s/d `15_Item_...jpg` → **Width:** `0.10`
4. Setelah seluruh 16 target berstatus **Active** (target 4–5 bintang), centang semua → klik **Download Database (All)** → pilih **Unity Editor**.
5. Simpan file `.unitypackage` hasil unduhan ke folder:
   `Vuforia_Markers/Database_UnityPackage/` lalu commit & push ke GitHub.

---

## B. Membuka & Menjalankan `UnityProject/` (Untuk Ars & Syifa)

Proyek Unity lengkap sudah dibangun di **`UnityProject/`** (Unity **2022.3.62f3**, Vuforia **11.4.4**, 3 Scene, seluruh 16 Image Target, serta UI & script C#).

1. **Di PC Ars (Sudah Siap Langsung Play):**
   - Buka **Unity Hub** → **Add → Add project from disk** → pilih **`E:\EcoSmartAR\UnityProject`**.
   - Buka **`Scene_01_MainMenu`** (atau langsung **`Scene_02_ModeBelajar_ScanAR`** / **`Scene_03_ModeMain_MiniGame`**) dan tekan **Play** untuk uji coba menggunakan webcam + lembar marker cetak.
2. **Di PC Syifa (Setelah `git pull` dari GitHub):**
   - Karena `com.ptc.vuforia.engine-11.4.4.tgz` (~138 MB) di-ignore Git, unduh file tersebut dari **Google Drive tim** (disiapkan di `GDrive_Staging/`) dan taruh ke dalam **`UnityProject/Packages/com.ptc.vuforia.engine-11.4.4.tgz`** sebelum membuka proyek di Unity Hub (`2022.3.62f3`).
   - Karena `VuforiaConfiguration.asset` berisi License Key pribadi dan ikut di-ignore Git, di Unity pilih menu **Window → Vuforia Configuration** lalu tempel **Vuforia App License Key** milik tim/pribadi.
   - Database 16 marker (`Assets/StreamingAssets/Vuforia/EcoSmartAR.xml` & `.dat`) serta seluruh scene sudah ikut ter-commit di GitHub, jadi Syifa bisa langsung **Play** atau **Build Android APK** (*File → Build Settings → Android → Switch Platform → Build*).
   - Jika ingin me-regenerate ulang 3 scene otomatis dari script Editor, klik menu **EcoSmartAR → Build All Scenes**.

---

## C. Panduan Revisi Aset 2D / 3D & Alur GitHub vs Google Drive

- **Revisi 2D (Rendy):** Ganti file PNG mana pun di `Assets_3D_2D/Sprites_2D/` dengan nama file yang sama, atau edit `Source_Files/Blender/scripts/generate_2d_assets.py`.
- **Revisi 3D (Ars):** Edit `.blend` atau skrip Python di `Source_Files/Blender/`, lalu ekspor ulang FBX ke `Assets_3D_2D/Models_3D/`.
- **Aturan GitHub vs Google Drive:**
  - **GitHub (aman di-commit):** Semua `.fbx`, `.blend`, `.png`/`.jpg`, `.docx`, script C#/Python, dan `.unitypackage` *Database Marker* (~1–2 MB).
  - **Google Drive (`GDrive_Staging/` – otomatis di-ignore Git):** Vuforia Engine SDK (`.tgz` ~140 MB), build `.apk`/`.aab`, dan video demo `.mp4`.
