# Data Multi-Marker, Hint Pemilahan, & Script Unity (FT UNTIRTA)

Dokumen ini disiapkan untuk **Muhammad Syifa Ghazaly (Programmer)** agar seluruh **16 Image Target** bisa langsung dihubungkan dengan panel UI (*Nama, Hint Tong Tujuan, Deskripsi Kampus FT UNTIRTA*), tombol **Rotate 360°**, dan notifikasi **Marker Tidak Terdeteksi** sesuai 4 video tutorial kelas.

---

## 1. Tabel Data 16 Image Target Vuforia

| File Marker (`Upload_To_Vuforia/`) | Width (m) | Model 3D (`Assets_3D_2D/Models_3D/`) | Nama Objek (UI) | Hint Tong Tujuan | Deskripsi Edukasi (Lingkungan FT UNTIRTA) |
|---|---:|---|---|---|---|
| `00_Arena_3Bins.jpg` | `0.18` | `Bins/EcoSmartAR_3Bins_OnStand.fbx` | Arena 3 Tong UNTIRTA | Semua Kategori | Arena utama mini-game pemilahan sampah FT UNTIRTA: Tong Hijau (Organik), Tong Kuning (Anorganik), dan Tong Merah (B3). |
| `01_Bin_Organik.jpg` | `0.12` | `Bins/Bin_Organik.fbx` | Tong Sampah Organik | Hijau (Organik) | Tempat sampah hijau UNTIRTA khusus sisa makanan kantin, kulit buah, dan daun kering yang dapat diolah menjadi kompos. |
| `02_Bin_Anorganik.jpg` | `0.12` | `Bins/Bin_Anorganik.fbx` | Tong Sampah Anorganik | Kuning (Anorganik) | Tempat sampah kuning UNTIRTA untuk botol plastik, kaleng minuman, gelas es kopi, dan kardus yang bisa didaur ulang (3R). |
| `03_Bin_B3.jpg` | `0.12` | `Bins/Bin_B3.fbx` | Tong Sampah B3 | Merah (B3) | Tempat sampah merah UNTIRTA khusus limbah berbahaya & beracun dari ruang kelas atau laboratorium agar tidak mencemari lingkungan. |
| `04_Item_Organik_KulitPisang.jpg` | `0.10` | `TrashItems/Organik/Item_Organik_KulitPisang.fbx` | Kulit Pisang Kantin | **TONG HIJAU (ORGANIK)** | Sisa buah alami dari kantin FT yang mudah membusuk dalam beberapa minggu. Buang ke Tong Hijau untuk dijadikan pupuk kompos. |
| `05_Item_Organik_SisaApel.jpg` | `0.10` | `TrashItems/Organik/Item_Organik_SisaApel.fbx` | Sisa Buah Apel | **TONG HIJAU (ORGANIK)** | Sisa buah termasuk sampah organik basah yang cepat terurai mikroorganisme. Masukkan ke Tong Hijau, jangan campur dengan plastik. |
| `06_Item_Organik_TulangIkan.jpg` | `0.10` | `TrashItems/Organik/Item_Organik_TulangIkan.fbx` | Tulang Ikan Kantin | **TONG HIJAU (ORGANIK)** | Sisa lauk makan siang di kantin kampus bersifat organik namun mudah berbau bila tercampur sampah kering. Buang ke Tong Hijau. |
| `07_Item_Organik_DaunKering.jpg` | `0.10` | `TrashItems/Organik/Item_Organik_DaunKering.fbx` | Daun Kering Taman FT | **TONG HIJAU (ORGANIK)** | Guguran daun di area taman dan selasar FT UNTIRTA sangat ideal sebagai bahan baku kompos. Masukkan ke Tong Hijau. |
| `08_Item_Anorganik_BotolPlastik.jpg` | `0.10` | `TrashItems/Anorganik/Item_Anorganik_BotolPlastik.fbx` | Botol Air Mineral (PET) | **TONG KUNING (ANORGANIK)** | Botol plastik mahasiswa membutuhkan ratusan tahun untuk terurai di tanah. Kosongkan airnya, remas bila perlu, lalu buang ke Tong Kuning. |
| `09_Item_Anorganik_KalengMinuman.jpg` | `0.10` | `TrashItems/Anorganik/Item_Anorganik_KalengMinuman.fbx` | Kaleng Minuman Kantin | **TONG KUNING (ANORGANIK)** | Kaleng aluminium 100% dapat didaur ulang berulang kali dan hemat energi. Buang ke Tong Kuning agar mudah dipilah. |
| `10_Item_Anorganik_KardusBekas.jpg` | `0.10` | `TrashItems/Anorganik/Item_Anorganik_KardusBekas.fbx` | Kardus Kemasan | **TONG KUNING (ANORGANIK)** | Kardus bekas paket atau kotak makanan kering termasuk sampah kertas anorganik yang bernilai daur ulang. Lipat rapi dan buang ke Tong Kuning. |
| `11_Item_Anorganik_GelasPlastik.jpg` | `0.10` | `TrashItems/Anorganik/Item_Anorganik_GelasPlastik.fbx` | Gelas Es Kopi Plastik | **TONG KUNING (ANORGANIK)** | Gelas plastik minuman populer di kalangan mahasiswa. Buang sisa cairan ke saluran air terlebih dahulu, lalu buang gelas & sedotan ke Tong Kuning. |
| `12_Item_B3_Baterai.jpg` | `0.10` | `TrashItems/B3/Item_B3_Baterai.fbx` | Baterai Bekas Lab | **TONG MERAH (B3)** | Baterai bekas mouse/alat praktikum mengandung logam berat beracun yang dapat mencemari air tanah. Wajib dipisahkan ke Tong Merah (B3). |
| `13_Item_B3_LampuBohlam.jpg` | `0.10` | `TrashItems/B3/Item_B3_LampuBohlam.fbx` | Lampu Bohlam Rusak | **TONG MERAH (B3)** | Limbah lampu ruang kelas/lab mengandung pecahan kaca dan zat berbahaya (seperti merkuri pada beberapa jenis lampu). Buang hati-hati ke Tong Merah. |
| `14_Item_B3_KalengAerosol.jpg` | `0.10` | `TrashItems/B3/Item_B3_KalengAerosol.fbx` | Kaleng Semprot Aerosol | **TONG MERAH (B3)** | Kaleng bertekanan (obat nyamuk/cat semprot/pembersih lab) mudah meledak jika terkena panas atau terbakar. Pisahkan ke Tong Merah (B3). |
| `15_Item_B3_BotolObatKimia.jpg` | `0.10` | `TrashItems/B3/Item_B3_BotolObatKimia.fbx` | Botol Cairan Kimia Lab | **TONG MERAH (B3)** | Sisa bahan kimia laboratorium atau botol obat mengandung zat reaktif/beracun. Tidak boleh dibuang ke tempat sampah biasa; masukkan ke Tong Merah (B3). |

---

## 2. Contoh Script C# Siap Pakai untuk Unity

### A. `RotateObjectAR.cs` (Tutorial #2 – Putar Objek 360°)
```csharp
using UnityEngine;

public class RotateObjectAR : MonoBehaviour
{
    [SerializeField] private float rotateSpeed = 45f;
    private bool isRotating = true;

    void Update()
    {
        if (isRotating)
        {
            transform.Rotate(Vector3.up, rotateSpeed * Time.deltaTime, Space.Self);
        }
    }

    // Hubungkan ke tombol Btn_Icon_Rotate
    public void ToggleRotate()
    {
        isRotating = !isRotating;
    }
}
```

### B. `MarkerInfoTarget.cs` + `MarkerUIController.cs` (Tutorial #3 & #4 – Nama, Hint, Deskripsi & Marker Tidak Terdeteksi)
Pasang `MarkerInfoTarget` di setiap `ImageTarget` Vuforia, lalu hubungkan event `OnTargetFound()` / `OnTargetLost()` pada `DefaultObserverEventHandler` ke method `ShowInfo()` dan `HideInfo()`.

```csharp
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public class MarkerUIController : MonoBehaviour
{
    public static MarkerUIController Instance;

    [Header("Panel Info Objek (Tutorial #3)")]
    [SerializeField] private GameObject panelScanInfo;
    [SerializeField] private TMP_Text txtNama;
    [SerializeField] private TMP_Text txtDeskripsi;
    [SerializeField] private Image imgHintBadge;
    [SerializeField] private Sprite badgeHijau, badgeKuning, badgeMerah;

    [Header("Panel Marker Tidak Terdeteksi (Tutorial #4)")]
    [SerializeField] private GameObject panelMarkerLost;

    private int activeTargetCount = 0;

    void Awake() => Instance = this;

    void Start()
    {
        panelScanInfo.SetActive(false);
        panelMarkerLost.SetActive(true);
    }

    public void OnMarkerFound(string nama, string deskripsi, int kategoriIndex)
    {
        activeTargetCount++;
        panelMarkerLost.SetActive(false);
        panelScanInfo.SetActive(true);

        txtNama.text = nama;
        txtDeskripsi.text = deskripsi;

        // 0 = Organik (Hijau), 1 = Anorganik (Kuning), 2 = B3 (Merah)
        if (kategoriIndex == 0) imgHintBadge.sprite = badgeHijau;
        else if (kategoriIndex == 1) imgHintBadge.sprite = badgeKuning;
        else imgHintBadge.sprite = badgeMerah;
    }

    public void OnMarkerLost()
    {
        activeTargetCount = Mathf.Max(0, activeTargetCount - 1);
        if (activeTargetCount == 0)
        {
            panelScanInfo.SetActive(false);
            panelMarkerLost.SetActive(true);
        }
    }
}
```

```csharp
using UnityEngine;

public class MarkerInfoTarget : MonoBehaviour
{
    public string namaObjek;
    [TextArea(2, 4)] public string deskripsiEdukasi;
    [Tooltip("0 = Organik (Hijau), 1 = Anorganik (Kuning), 2 = B3 (Merah)")]
    public int kategoriTong;

    // Panggil dari DefaultObserverEventHandler -> On Target Found ()
    public void HandleFound()
    {
        MarkerUIController.Instance?.OnMarkerFound(namaObjek, deskripsiEdukasi, kategoriTong);
    }

    // Panggil dari DefaultObserverEventHandler -> On Target Lost ()
    public void HandleLost()
    {
        MarkerUIController.Instance?.OnMarkerLost();
    }
}
```
