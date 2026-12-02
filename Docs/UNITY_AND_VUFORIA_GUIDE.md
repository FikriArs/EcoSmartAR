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

## B. Langkah Import ke Unity (Oleh Syifa – Programmer)

1. **Vuforia Engine SDK:** Ambil file `com.ptc.vuforia.engine-*.tgz` dari **Google Drive tim** (tidak di-commit ke GitHub karena >100 MB), lalu install via *Window → Package Manager → + → Add package from tarball*.
2. **Import Database Marker:** Double-click file `.unitypackage` di `Vuforia_Markers/Database_UnityPackage/`.
3. **Import Aset 3D & 2D:** Drag folder `Assets_3D_2D/` ke `Assets/EcoSmartAR/` di Unity.
   - Pastikan semua gambar di `Sprites_2D/` diset ke **Texture Type: `Sprite (2D and UI)`**.
   - Jika proyek memakai URP, ekstrak material FBX di Inspector lalu konversi ke `URP/Lit`.
4. **Setup Multi Image Target + UI:**
   - Ikuti tabel data dan tempelkan script `RotateObjectAR.cs` serta `MarkerUIController.cs` + `MarkerInfoTarget.cs` dari [Data_Deskripsi_Sampah_FT_UNTIRTA.md](./Data_Deskripsi_Sampah_FT_UNTIRTA.md).

---

## C. Panduan Revisi Aset 2D / 3D & Alur GitHub vs Google Drive

- **Revisi 2D (Rendy):** Ganti file PNG mana pun di `Assets_3D_2D/Sprites_2D/` dengan nama file yang sama, atau edit `Source_Files/Blender/scripts/generate_2d_assets.py`.
- **Revisi 3D (Ars):** Edit `.blend` atau skrip Python di `Source_Files/Blender/`, lalu ekspor ulang FBX ke `Assets_3D_2D/Models_3D/`.
- **Aturan GitHub vs Google Drive:**
  - **GitHub (aman di-commit):** Semua `.fbx`, `.blend`, `.png`/`.jpg`, `.docx`, script C#/Python, dan `.unitypackage` *Database Marker* (~1–2 MB).
  - **Google Drive (`GDrive_Staging/` – otomatis di-ignore Git):** Vuforia Engine SDK (`.tgz` ~140 MB), build `.apk`/`.aab`, dan video demo `.mp4`.
