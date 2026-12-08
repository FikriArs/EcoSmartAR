using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using UnityEngine.Video;
using Vuforia;
using Image = UnityEngine.UI.Image;

namespace EcoSmartAR.Editor
{
    /// <summary>
    /// Automates asset import configuration and builds all 5 EcoSmartAR Unity scenes:
    /// 1. Scene_01_MainMenu
    /// 2. Scene_02_ModeBelajar_ScanAR (16 Vuforia Multi-Image Targets + Rotate + Info UI)
    /// 3. Scene_03_ModeMain_MiniGame (Arena_3Bins + 3 UNTIRTA Bin Zones + 12 Trash Items)
    /// 4. Scene_04_Markerless_GroundPlane (Vuforia Ground Plane + 16 3D Models + Info UI)
    /// 5. Scene_05_VideoAR (Video Playback on Arena_3Bins Image Target)
    /// </summary>
    public static class EcoSmartARProjectBuilder
    {
        private const string ModelsRoot = "Assets/EcoSmartAR/Models_3D";
        private const string SpritesRoot = "Assets/EcoSmartAR/Sprites_2D";
        private const string ScenesRoot = "Assets/EcoSmartAR/Scenes";
        private const string VideosRoot = "Assets/EcoSmartAR/Videos";
        private const string MaterialsRoot = "Assets/EcoSmartAR/Materials";
        private const string DatasetPath = "Vuforia/EcoSmartAR.xml";

        private struct MarkerSpec
        {
            public string TargetName;
            public float Width;
            public float Height;
            public string ModelRelPath;
            public float ModelScale;
            public string DisplayName;
            public WasteCategory Category;
            public string Description;
            public string WrongHint;
        }

        private static readonly MarkerSpec[] AllMarkers = new[]
        {
            new MarkerSpec
            {
                TargetName = "Arena_3Bins",
                Width = 0.18f,
                Height = 0.127237f,
                ModelRelPath = "Bins/EcoSmartAR_3Bins_OnStand.fbx",
                ModelScale = 0.125f,
                DisplayName = "Arena 3 Tong Sampah UNTIRTA",
                Category = WasteCategory.Organik,
                Description = "Tiga tempat sampah FT UNTIRTA: Tong Hijau (Organik), Tong Kuning (Anorganik), dan Tong Merah (B3 Berbahaya).",
                WrongHint = ""
            },
            new MarkerSpec
            {
                TargetName = "Bin_Organik",
                Width = 0.12f,
                Height = 0.12f,
                ModelRelPath = "Bins/Bin_Organik.fbx",
                ModelScale = 0.12f,
                DisplayName = "Tong Sampah Organik (Hijau)",
                Category = WasteCategory.Organik,
                Description = "Tempat sampah hijau UNTIRTA untuk sisa makanan kantin, kulit buah, tulang ikan, dan daun kering yang dapat dijadikan kompos.",
                WrongHint = ""
            },
            new MarkerSpec
            {
                TargetName = "bin_anorganik",
                Width = 0.12f,
                Height = 0.12f,
                ModelRelPath = "Bins/Bin_Anorganik.fbx",
                ModelScale = 0.12f,
                DisplayName = "Tong Sampah Anorganik (Kuning)",
                Category = WasteCategory.Anorganik,
                Description = "Tempat sampah kuning UNTIRTA khusus botol plastik, kaleng minuman, gelas es kopi, dan kardus kemasan untuk didaur ulang (3R).",
                WrongHint = ""
            },
            new MarkerSpec
            {
                TargetName = "bin_b3",
                Width = 0.12f,
                Height = 0.12f,
                ModelRelPath = "Bins/Bin_B3.fbx",
                ModelScale = 0.12f,
                DisplayName = "Tong Sampah B3 (Merah)",
                Category = WasteCategory.B3,
                Description = "Tempat sampah merah UNTIRTA khusus limbah berbahaya & beracun (baterai, bohlam, aerosol, botol kimia lab) agar tidak mencemari lingkungan.",
                WrongHint = ""
            },
            // 12 Campus Trash Flashcards
            new MarkerSpec
            {
                TargetName = "organik_kulitpisang",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/Organik/Item_Organik_KulitPisang.fbx",
                ModelScale = 0.42f,
                DisplayName = "Kulit Pisang Kantin",
                Category = WasteCategory.Organik,
                Description = "Sisa buah dari kantin FT UNTIRTA ini mudah membusuk alami dan dapat diolah menjadi pupuk kompos.",
                WrongHint = "Kurang tepat! Kulit pisang berasal dari sisa buah alami (Organik) -> buang ke Tong HIJAU."
            },
            new MarkerSpec
            {
                TargetName = "organik_sisaapel",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/Organik/Item_Organik_SisaApel.fbx",
                ModelScale = 0.42f,
                DisplayName = "Sisa Buah Apel",
                Category = WasteCategory.Organik,
                Description = "Sisa buah termasuk sampah organik basah yang cepat diuraikan mikroorganisme di tanah.",
                WrongHint = "Kurang tepat! Sisa buah apel adalah sampah Organik -> buang ke Tong HIJAU."
            },
            new MarkerSpec
            {
                TargetName = "organik_tulangikan",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/Organik/Item_Organik_TulangIkan.fbx",
                ModelScale = 0.40f,
                DisplayName = "Tulang Ikan Kantin",
                Category = WasteCategory.Organik,
                Description = "Sisa lauk makan siang kantin bersifat organik, tetapi cepat berbau jika tercampur sampah kering. Buang ke Tong Hijau!",
                WrongHint = "Kurang tepat! Tulang ikan adalah sisa makanan (Organik) -> masukkan ke Tong HIJAU."
            },
            new MarkerSpec
            {
                TargetName = "organik_daunkering",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/Organik/Item_Organik_DaunKering.fbx",
                ModelScale = 0.42f,
                DisplayName = "Daun Kering Taman FT",
                Category = WasteCategory.Organik,
                Description = "Guguran daun dari area taman dan selasar FT UNTIRTA sangat baik sebagai bahan baku kompos.",
                WrongHint = "Kurang tepat! Daun kering berasal dari tumbuhan (Organik) -> masukkan ke Tong HIJAU."
            },
            new MarkerSpec
            {
                TargetName = "anorganik_botolplastik",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/Anorganik/Item_Anorganik_BotolPlastik.fbx",
                ModelScale = 0.36f,
                DisplayName = "Botol Air Mineral (PET)",
                Category = WasteCategory.Anorganik,
                Description = "Botol plastik butuh ratusan tahun untuk terurai. Kosongkan airnya dan masukkan ke Tong Kuning agar bisa didaur ulang jadi serat kain!",
                WrongHint = "Kurang tepat! Botol plastik terbuat dari PET (Anorganik) -> masukkan ke Tong KUNING."
            },
            new MarkerSpec
            {
                TargetName = "anorganik_kalengminuman",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/Anorganik/Item_Anorganik_KalengMinuman.fbx",
                ModelScale = 0.42f,
                DisplayName = "Kaleng Minuman Kantin",
                Category = WasteCategory.Anorganik,
                Description = "Kaleng aluminium 100% dapat didaur ulang berulang kali dengan hemat energi. Buang ke Tong Kuning!",
                WrongHint = "Kurang tepat! Kaleng aluminium termasuk sampah Anorganik -> masukkan ke Tong KUNING."
            },
            new MarkerSpec
            {
                TargetName = "anorganik_kardusbekas",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/Anorganik/Item_Anorganik_KardusBekas.fbx",
                ModelScale = 0.38f,
                DisplayName = "Kardus Kemasan",
                Category = WasteCategory.Anorganik,
                Description = "Kardus bekas paket atau kotak makanan kering bernilai daur ulang. Lipat rapi lalu buang ke Tong Kuning.",
                WrongHint = "Kurang tepat! Kardus kemasan termasuk kertas/karton daur ulang (Anorganik) -> Tong KUNING."
            },
            new MarkerSpec
            {
                TargetName = "anorganik_gelasplastik",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/Anorganik/Item_Anorganik_GelasPlastik.fbx",
                ModelScale = 0.38f,
                DisplayName = "Gelas Es Kopi Plastik",
                Category = WasteCategory.Anorganik,
                Description = "Buang sisa cairan es kopi ke saluran air dulu, lalu masukkan gelas plastik & sedotan ke Tong Kuning UNTIRTA.",
                WrongHint = "Kurang tepat! Gelas es kopi adalah plastik sekali pakai (Anorganik) -> buang ke Tong KUNING."
            },
            new MarkerSpec
            {
                TargetName = "b3_baterai",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/B3/Item_B3_Baterai.fbx",
                ModelScale = 0.42f,
                DisplayName = "Baterai Bekas Lab",
                Category = WasteCategory.B3,
                Description = "Baterai bekas alat praktikum mengandung logam berat beracun yang dapat mencemari air tanah. Wajib dipisahkan ke Tong Merah (B3)!",
                WrongHint = "Hati-hati! Baterai mengandung logam berat beracun (Sampah B3) -> wajib ke Tong MERAH."
            },
            new MarkerSpec
            {
                TargetName = "b3_lampubohlam",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/B3/Item_B3_LampuBohlam.fbx",
                ModelScale = 0.38f,
                DisplayName = "Lampu Bohlam Rusak",
                Category = WasteCategory.B3,
                Description = "Limbah lampu ruang kelas/lab mengandung pecahan kaca dan zat berbahaya (seperti merkuri). Pisahkan ke Tong Merah (B3)!",
                WrongHint = "Hati-hati! Bohlam rusak mengandung kaca & zat berbahaya (B3) -> buang ke Tong MERAH."
            },
            new MarkerSpec
            {
                TargetName = "b3_kalengaerosol",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/B3/Item_B3_KalengAerosol.fbx",
                ModelScale = 0.35f,
                DisplayName = "Kaleng Semprot Aerosol",
                Category = WasteCategory.B3,
                Description = "Kaleng bertekanan (semprotan nyamuk/cat/pembersih lab) mudah meledak jika terkena panas. Pisahkan ke Tong Merah (B3)!",
                WrongHint = "Hati-hati! Kaleng aerosol bertekanan & mudah meledak (Sampah B3) -> buang ke Tong MERAH."
            },
            new MarkerSpec
            {
                TargetName = "b3_botolobatkimia",
                Width = 0.10f,
                Height = 0.10f,
                ModelRelPath = "TrashItems/B3/Item_B3_BotolObatKimia.fbx",
                ModelScale = 0.38f,
                DisplayName = "Botol Cairan Kimia Lab",
                Category = WasteCategory.B3,
                Description = "Botol sisa bahan kimia laboratorium atau obat mengandung zat reaktif/beracun. Wajib masuk Tong Merah (B3)!",
                WrongHint = "Hati-hati! Botol cairan kimia/obat termasuk limbah beracun (B3) -> wajib ke Tong MERAH."
            }
        };

        [MenuItem("EcoSmartAR/Build All Scenes")]
        public static void BuildAll()
        {
            Debug.Log("[EcoSmartAR] Starting automated Unity project build...");
            ConfigureSpritesAndModels();
            ConfigureProjectSettings();

            string s1 = BuildMainMenuScene();
            string s2 = BuildModeBelajarScanScene();
            string s3 = BuildModeMainMiniGameScene();
            string s4 = BuildMarkerlessGroundPlaneScene();
            string s5 = BuildVideoARScene();

            EditorBuildSettings.scenes = new[]
            {
                new EditorBuildSettingsScene(s1, true),
                new EditorBuildSettingsScene(s2, true),
                new EditorBuildSettingsScene(s3, true),
                new EditorBuildSettingsScene(s4, true),
                new EditorBuildSettingsScene(s5, true)
            };

            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log("[EcoSmartAR] Successfully built all 5 scenes and BuildSettings!");
        }

        // -------------------------------------------------------------------
        // 1. ASSET IMPORTERS & PLAYER SETTINGS
        // -------------------------------------------------------------------

        private static void ConfigureSpritesAndModels()
        {
            string[] texGuids = AssetDatabase.FindAssets("t:Texture2D", new[] { SpritesRoot });
            foreach (string guid in texGuids)
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                TextureImporter ti = AssetImporter.GetAtPath(path) as TextureImporter;
                if (ti != null && ti.textureType != TextureImporterType.Sprite)
                {
                    ti.textureType = TextureImporterType.Sprite;
                    ti.spriteImportMode = SpriteImportMode.Single;
                    ti.alphaIsTransparency = true;
                    ti.SaveAndReimport();
                }
            }

            string texFolder = $"{ModelsRoot}/Textures";
            string[] modelGuids = AssetDatabase.FindAssets("t:Model", new[] { ModelsRoot });
            foreach (string guid in modelGuids)
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                ModelImporter mi = AssetImporter.GetAtPath(path) as ModelImporter;
                if (mi != null)
                {
                    mi.globalScale = 1.0f;
                    mi.useFileScale = true;
                    mi.materialLocation = ModelImporterMaterialLocation.InPrefab;
                    mi.ExtractTextures(texFolder);
                    mi.SaveAndReimport();
                }
            }
        }

        private static void ConfigureProjectSettings()
        {
            PlayerSettings.companyName = "Kelompok Kelas B - FT UNTIRTA";
            PlayerSettings.productName = "EcoSmartAR";
            PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation;
            PlayerSettings.allowedAutorotateToLandscapeLeft = true;
            PlayerSettings.allowedAutorotateToLandscapeRight = true;
            PlayerSettings.allowedAutorotateToPortrait = false;
            PlayerSettings.allowedAutorotateToPortraitUpsideDown = false;
            PlayerSettings.Android.minSdkVersion = AndroidSdkVersions.AndroidApiLevel24;
        }

        // -------------------------------------------------------------------
        // 2. SCENE 1: MAIN MENU
        // -------------------------------------------------------------------

        private static string BuildMainMenuScene()
        {
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            GameObject camObj = new GameObject("Main Camera");
            Camera cam = camObj.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.54f, 0.82f, 0.96f, 1f);
            camObj.tag = "MainCamera";
            camObj.AddComponent<AudioListener>();

            CreateEventSystem();

            GameObject audioObj = new GameObject("AudioFeedbackSynthesizer");
            audioObj.AddComponent<AudioFeedbackSynthesizer>();

            GameObject ctrlObj = new GameObject("MainMenuController");
            SceneLoader loader = ctrlObj.AddComponent<SceneLoader>();
            MainMenuController ctrl = ctrlObj.AddComponent<MainMenuController>();

            Canvas canvas = CreateScreenCanvas("MainMenuCanvas");
            RectTransform root = canvas.GetComponent<RectTransform>();

            // Background
            Image bgImg = CreateImage("Background", root, LoadSprite("Backgrounds/BG_MainMenu_Landscape.png"));
            StretchFull(bgImg.rectTransform);
            bgImg.preserveAspect = false;

            // Logos
            Image untirta = CreateImage("Logo_UNTIRTA", root, LoadSprite("Branding/Logo_UNTIRTA.png"));
            SetAnchoredRect(untirta.rectTransform, new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(105f, -105f), new Vector2(140f, 140f));

            Image ecoLogo = CreateImage("Logo_EcoSmartAR", root, LoadSprite("Branding/Logo_EcoSmartAR.png"));
            SetAnchoredRect(ecoLogo.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -240f), new Vector2(840f, 310f));

            // Top-right sound & info icon buttons
            Button btnSound = CreateSpriteButton("Btn_Sound", root, LoadSprite("Buttons/Btn_Icon_SoundOn.png"),
                new Vector2(1f, 1f), new Vector2(1f, 1f), new Vector2(-200f, -95f), new Vector2(110f, 110f));
            Button btnInfo = CreateSpriteButton("Btn_Info", root, LoadSprite("Buttons/Btn_Icon_Info.png"),
                new Vector2(1f, 1f), new Vector2(1f, 1f), new Vector2(-75f, -95f), new Vector2(110f, 110f));

            // Center 2x2 Mode Buttons + Keluar
            Button btnBelajar = CreateSpriteButton("Btn_Belajar", root, LoadSprite("Buttons/Btn_Belajar.png"),
                new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(-235f, -35f), new Vector2(390f, 108f));
            Button btnMain = CreateSpriteButton("Btn_Main", root, LoadSprite("Buttons/Btn_Main.png"),
                new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(235f, -35f), new Vector2(390f, 108f));
            Button btnMarkerless = CreateLabeledBlankButton("Btn_Markerless", root, LoadSprite("Buttons/Btn_Blank_Yellow.png"),
                "MARKERLESS AR", new Vector2(-235f, -160f), new Vector2(390f, 108f));
            Button btnVideoAR = CreateLabeledBlankButton("Btn_VideoAR", root, LoadSprite("Buttons/Btn_Blank_Blue.png"),
                "VIDEO AR", new Vector2(235f, -160f), new Vector2(390f, 108f));
            Button btnKeluar = CreateSpriteButton("Btn_Keluar", root, LoadSprite("Buttons/Btn_Keluar.png"),
                new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, -295f), new Vector2(320f, 92f));

            // Footer credit text
            Text footer = CreateText("Txt_Footer", root, "Kelompok - Kelas B  |  Edukasi Pemilahan Sampah FT UNTIRTA", 26, TextAnchor.MiddleCenter, Color.white);
            SetAnchoredRect(footer.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 44f), new Vector2(1200f, 50f));

            // Info / Belajar Modal Overlay
            CreateBelajarModal(root, out GameObject infoModal, out Image imgCard, out Button btnPrev, out Button btnNext, out Button btnClose);

            SerializedObject so = new SerializedObject(ctrl);
            so.FindProperty("sceneLoader").objectReferenceValue = loader;
            so.FindProperty("btnBelajar").objectReferenceValue = btnBelajar;
            so.FindProperty("btnMain").objectReferenceValue = btnMain;
            so.FindProperty("btnMarkerless").objectReferenceValue = btnMarkerless;
            so.FindProperty("btnVideoAR").objectReferenceValue = btnVideoAR;
            so.FindProperty("btnKeluar").objectReferenceValue = btnKeluar;
            so.FindProperty("btnSound").objectReferenceValue = btnSound;
            so.FindProperty("imgSoundIcon").objectReferenceValue = btnSound.GetComponent<Image>();
            so.FindProperty("spriteSoundOn").objectReferenceValue = LoadSprite("Buttons/Btn_Icon_SoundOn.png");
            so.FindProperty("spriteSoundOff").objectReferenceValue = LoadSprite("Buttons/Btn_Icon_SoundOff.png");
            so.FindProperty("btnInfo").objectReferenceValue = btnInfo;
            so.FindProperty("infoModalPanel").objectReferenceValue = infoModal;
            so.FindProperty("imgBelajarCard").objectReferenceValue = imgCard;
            so.FindProperty("btnPrevCard").objectReferenceValue = btnPrev;
            so.FindProperty("btnNextCard").objectReferenceValue = btnNext;
            so.FindProperty("btnCloseInfo").objectReferenceValue = btnClose;
            AssignBelajarSprites(so.FindProperty("belajarCardSprites"));
            so.ApplyModifiedPropertiesWithoutUndo();

            string path = $"{ScenesRoot}/Scene_01_MainMenu.unity";
            EditorSceneManager.SaveScene(scene, path);
            return path;
        }

        // -------------------------------------------------------------------
        // 3. SCENE 2: MODE BELAJAR (16 MULTI-IMAGE TARGETS + ROTATE + HINT UI)
        // -------------------------------------------------------------------

        private static string BuildModeBelajarScanScene()
        {
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            CreateDirectionalLight();
            CreateEventSystem();
            CreateARCamera();

            GameObject audioObj = new GameObject("AudioFeedbackSynthesizer");
            audioObj.AddComponent<AudioFeedbackSynthesizer>();

            GameObject ctrlObj = new GameObject("ScanARUIController");
            SceneLoader loader = ctrlObj.AddComponent<SceneLoader>();
            ScanARUIController ctrl = ctrlObj.AddComponent<ScanARUIController>();

            // Build all 16 Vuforia ImageTargets cleanly arranged on a 4x4 grid in Scene View
            for (int i = 0; i < AllMarkers.Length; i++)
            {
                MarkerSpec spec = AllMarkers[i];
                int row = i / 4;
                int col = i % 4;
                Vector3 pos = new Vector3(col * 0.25f, 0f, -row * 0.25f);

                GameObject targetObj = CreateVuforiaImageTarget(
                    $"ImageTarget_{spec.TargetName}",
                    spec.TargetName,
                    spec.Width,
                    spec.Height,
                    pos,
                    out DefaultObserverEventHandler observer
                );

                EcoSmartMarkerTarget markerInfo = targetObj.AddComponent<EcoSmartMarkerTarget>();
                markerInfo.namaObjek = spec.DisplayName;
                markerInfo.kategoriTong = spec.Category;
                markerInfo.deskripsiEdukasi = spec.Description;

                GameObject modelPrefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{ModelsRoot}/{spec.ModelRelPath}");
                if (modelPrefab != null)
                {
                    GameObject modelInst = (GameObject)PrefabUtility.InstantiatePrefab(modelPrefab);
                    modelInst.transform.SetParent(targetObj.transform, false);
                    modelInst.transform.localPosition = new Vector3(0f, 0.005f, 0f);
                    modelInst.transform.localRotation = Quaternion.identity;
                    modelInst.transform.localScale = Vector3.one * spec.ModelScale;
                    modelInst.AddComponent<RotateObjectAR>();
                }
                else
                {
                    Debug.LogWarning($"[EcoSmartAR] Missing FBX prefab at {ModelsRoot}/{spec.ModelRelPath}");
                }
            }

            // Build Scan HUD Canvas
            Canvas canvas = CreateScreenCanvas("ScanAR_HUD_Canvas");
            RectTransform root = canvas.GetComponent<RectTransform>();

            Button btnBack = CreateSpriteButton("Btn_Back", root, LoadSprite("Buttons/Btn_Icon_Back.png"),
                new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(80f, -80f), new Vector2(100f, 100f));

            Button btnInfo = CreateSpriteButton("Btn_Info", root, LoadSprite("Buttons/Btn_Icon_Info.png"),
                new Vector2(1f, 1f), new Vector2(1f, 1f), new Vector2(-80f, -80f), new Vector2(100f, 100f));

            Button btnRotate = CreateSpriteButton("Btn_Rotate", root, LoadSprite("Buttons/Btn_Icon_Rotate.png"),
                new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-85f, 70f), new Vector2(110f, 110f));
            Text txtRotate = CreateText("Txt_RotateStatus", btnRotate.GetComponent<RectTransform>(), "Putar: ON", 22, TextAnchor.MiddleCenter, Color.white);
            SetAnchoredRect(txtRotate.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, -24f), new Vector2(160f, 36f));

            // Marker Lost Reticle + Panel (Tutorial #4)
            Image reticle = CreateImage("HUD_ScanReticle", root, LoadSprite("Panels/HUD_ScanReticle.png"));
            SetAnchoredRect(reticle.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 55f), new Vector2(460f, 460f));

            Image markerLost = CreateImage("Panel_MarkerLost", root, LoadSprite("Panels/Panel_MarkerLost.png"));
            SetAnchoredRect(markerLost.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 155f), new Vector2(780f, 254f));

            // Scan Info Panel + Hint Badge (Tutorial #3)
            Image panelInfo = CreateImage("Panel_ScanInfo", root, LoadSprite("Panels/Panel_ScanInfo_Template.png"));
            SetAnchoredRect(panelInfo.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 175f), new Vector2(1020f, 330f));
            RectTransform infoRt = panelInfo.rectTransform;

            Text txtNama = CreateText("Txt_NamaObjek", infoRt, "NAMA OBJEK", 34, TextAnchor.MiddleCenter, Color.white);
            txtNama.fontStyle = FontStyle.Bold;
            SetAnchoredRect(txtNama.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -46f), new Vector2(920f, 64f));

            Image hintBadge = CreateImage("Img_HintBadge", infoRt, LoadSprite("Panels/Badge_Hint_TongKuning.png"));
            SetAnchoredRect(hintBadge.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -124f), new Vector2(540f, 76f));

            Text txtKategori = CreateText("Txt_Kategori", infoRt, "Kategori: Tong Kuning (Anorganik)", 24, TextAnchor.MiddleCenter, new Color(0.13f, 0.22f, 0.16f));
            txtKategori.fontStyle = FontStyle.Bold;
            SetAnchoredRect(txtKategori.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, -20f), new Vector2(920f, 44f));

            Text txtDesc = CreateText("Txt_Deskripsi", infoRt, "Deskripsi objek sampah FT UNTIRTA.", 23, TextAnchor.UpperCenter, new Color(0.20f, 0.26f, 0.22f));
            SetAnchoredRect(txtDesc.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 62f), new Vector2(920f, 92f));

            CreateBelajarModal(root, out GameObject infoModal, out Image imgCard, out Button btnPrev, out Button btnNext, out Button btnClose);

            SerializedObject so = new SerializedObject(ctrl);
            so.FindProperty("sceneLoader").objectReferenceValue = loader;
            so.FindProperty("btnBack").objectReferenceValue = btnBack;
            so.FindProperty("btnRotateToggle").objectReferenceValue = btnRotate;
            so.FindProperty("txtRotateStatus").objectReferenceValue = txtRotate;
            so.FindProperty("panelScanInfo").objectReferenceValue = panelInfo.gameObject;
            so.FindProperty("txtNamaObjek").objectReferenceValue = txtNama;
            so.FindProperty("txtKategori").objectReferenceValue = txtKategori;
            so.FindProperty("txtDeskripsi").objectReferenceValue = txtDesc;
            so.FindProperty("imgHintBadge").objectReferenceValue = hintBadge;
            so.FindProperty("badgeTongHijau").objectReferenceValue = LoadSprite("Panels/Badge_Hint_TongHijau.png");
            so.FindProperty("badgeTongKuning").objectReferenceValue = LoadSprite("Panels/Badge_Hint_TongKuning.png");
            so.FindProperty("badgeTongMerah").objectReferenceValue = LoadSprite("Panels/Badge_Hint_TongMerah.png");
            so.FindProperty("panelMarkerLost").objectReferenceValue = markerLost.gameObject;
            so.FindProperty("hudScanReticle").objectReferenceValue = reticle.gameObject;
            so.FindProperty("btnInfo").objectReferenceValue = btnInfo;
            so.FindProperty("infoModalPanel").objectReferenceValue = infoModal;
            so.FindProperty("imgBelajarCard").objectReferenceValue = imgCard;
            so.FindProperty("btnPrevCard").objectReferenceValue = btnPrev;
            so.FindProperty("btnNextCard").objectReferenceValue = btnNext;
            so.FindProperty("btnCloseInfo").objectReferenceValue = btnClose;
            AssignBelajarSprites(so.FindProperty("belajarCardSprites"));
            so.ApplyModifiedPropertiesWithoutUndo();

            string path = $"{ScenesRoot}/Scene_02_ModeBelajar_ScanAR.unity";
            EditorSceneManager.SaveScene(scene, path);
            return path;
        }

        // -------------------------------------------------------------------
        // 4. SCENE 3: MODE MAIN (MINI-GAME ON ARENA_3BINS)
        // -------------------------------------------------------------------

        private static string BuildModeMainMiniGameScene()
        {
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            CreateDirectionalLight();
            CreateEventSystem();
            Camera arCam = CreateARCamera();

            GameObject audioObj = new GameObject("AudioFeedbackSynthesizer");
            audioObj.AddComponent<AudioFeedbackSynthesizer>();

            GameObject mgrObj = new GameObject("MiniGameManager");
            SceneLoader loader = mgrObj.AddComponent<SceneLoader>();
            MiniGameManager mgr = mgrObj.AddComponent<MiniGameManager>();

            // Main Arena ImageTarget
            MarkerSpec arenaSpec = AllMarkers[0];
            GameObject arenaTarget = CreateVuforiaImageTarget(
                "ImageTarget_Arena_3Bins",
                arenaSpec.TargetName,
                arenaSpec.Width,
                arenaSpec.Height,
                Vector3.zero,
                out DefaultObserverEventHandler arenaObserver
            );

            GameObject binsPrefab = AssetDatabase.LoadAssetAtPath<GameObject>($"{ModelsRoot}/{arenaSpec.ModelRelPath}");
            WasteBinZone zoneOrganik = null, zoneAnorganik = null, zoneB3 = null;
            if (binsPrefab != null)
            {
                GameObject binsInst = (GameObject)PrefabUtility.InstantiatePrefab(binsPrefab);
                binsInst.transform.SetParent(arenaTarget.transform, false);
                binsInst.transform.localPosition = new Vector3(0f, 0f, 0.025f);
                binsInst.transform.localRotation = Quaternion.identity;
                binsInst.transform.localScale = Vector3.one * arenaSpec.ModelScale;

                zoneOrganik = SetupBinZone(binsInst.transform, "Bin_Organik", WasteCategory.Organik);
                zoneAnorganik = SetupBinZone(binsInst.transform, "Bin_Anorganik", WasteCategory.Anorganik);
                zoneB3 = SetupBinZone(binsInst.transform, "Bin_B3", WasteCategory.B3);
            }

            // Spawn Point in front of the 3 bins on the marker
            GameObject spawnPoint = new GameObject("TrashSpawnPoint");
            spawnPoint.transform.SetParent(arenaTarget.transform, false);
            spawnPoint.transform.localPosition = new Vector3(0f, 0.015f, -0.045f);

            // Build Mini-Game HUD Canvas
            Canvas canvas = CreateScreenCanvas("MiniGame_HUD_Canvas");
            RectTransform root = canvas.GetComponent<RectTransform>();

            Button btnHome = CreateSpriteButton("Btn_Home", root, LoadSprite("Buttons/Btn_Icon_Home.png"),
                new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(80f, -80f), new Vector2(100f, 100f));

            Image scorePill = CreateImage("HUD_ScorePill", root, LoadSprite("Panels/HUD_ScorePill.png"));
            scorePill.preserveAspect = false;
            SetAnchoredRect(scorePill.rectTransform, new Vector2(1f, 1f), new Vector2(1f, 1f), new Vector2(-240f, -80f), new Vector2(400f, 92f));
            Text txtScore = CreateText("Txt_Score", scorePill.rectTransform, "SKOR: 0  |  ITEM 1/6", 28, TextAnchor.MiddleCenter, Color.white);
            txtScore.fontStyle = FontStyle.Bold;
            StretchFull(txtScore.rectTransform);

            // Current Item prompt banner at top-center
            Image itemPill = CreateImage("HUD_ItemPill", root, LoadSprite("Panels/HUD_ScorePill.png"));
            itemPill.preserveAspect = false;
            SetAnchoredRect(itemPill.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -80f), new Vector2(540f, 88f));
            Text txtCurrItem = CreateText("Txt_CurrentItem", itemPill.rectTransform, "Arahkan kamera ke Marker Arena", 26, TextAnchor.MiddleCenter, new Color(1f, 0.94f, 0.55f));
            txtCurrItem.fontStyle = FontStyle.Bold;
            StretchFull(txtCurrItem.rectTransform);

            // Quick-throw bin buttons along bottom (supports both 3D drag AND 1-tap throw)
            GameObject throwBar = new GameObject("QuickThrowBar", typeof(RectTransform));
            RectTransform throwRt = throwBar.GetComponent<RectTransform>();
            throwRt.SetParent(root, false);
            SetAnchoredRect(throwRt, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 68f), new Vector2(1140f, 100f));

            Button btnOrganik = CreateLabeledBlankButton("Btn_ThrowOrganik", throwRt, LoadSprite("Buttons/Btn_Blank_Green.png"),
                "TONG ORGANIK", new Vector2(-365f, 0f), new Vector2(335f, 88f));
            Button btnAnorganik = CreateLabeledBlankButton("Btn_ThrowAnorganik", throwRt, LoadSprite("Buttons/Btn_Blank_Yellow.png"),
                "TONG ANORGANIK", new Vector2(0f, 0f), new Vector2(355f, 88f));
            Button btnB3 = CreateLabeledBlankButton("Btn_ThrowB3", throwRt, LoadSprite("Buttons/Btn_Blank_Red.png"),
                "TONG B3", new Vector2(365f, 0f), new Vector2(335f, 88f));

            // Marker Lost Reticle + Panel
            Image reticle = CreateImage("HUD_ScanReticle", root, LoadSprite("Panels/HUD_ScanReticle.png"));
            SetAnchoredRect(reticle.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 40f), new Vector2(460f, 460f));
            Image markerLost = CreateImage("Panel_MarkerLost", root, LoadSprite("Panels/Panel_MarkerLost.png"));
            SetAnchoredRect(markerLost.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 155f), new Vector2(780f, 254f));

            // Popup Benar
            Image popBenar = CreateImage("Popup_Benar", root, LoadSprite("Panels/Popup_Benar_Fakta.png"));
            SetAnchoredRect(popBenar.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 0f), new Vector2(780f, 455f));
            Text txtBenar = CreateText("Txt_BenarFakta", popBenar.rectTransform, "Fakta singkat!", 30, TextAnchor.MiddleCenter, new Color(0.14f, 0.20f, 0.16f));
            SetAnchoredRect(txtBenar.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, -48f), new Vector2(660f, 240f));

            // Popup Salah
            Image popSalah = CreateImage("Popup_Salah", root, LoadSprite("Panels/Popup_Salah_Penjelasan.png"));
            SetAnchoredRect(popSalah.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 0f), new Vector2(780f, 455f));
            Text txtSalah = CreateText("Txt_SalahPenjelasan", popSalah.rectTransform, "Penjelasan pemilahan.", 30, TextAnchor.MiddleCenter, new Color(0.14f, 0.20f, 0.16f));
            SetAnchoredRect(txtSalah.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, -48f), new Vector2(660f, 240f));

            // Popup Skor Akhir
            Image popSkor = CreateImage("Popup_SkorAkhir", root, LoadSprite("Panels/Popup_SkorAkhir.png"));
            SetAnchoredRect(popSkor.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 0f), new Vector2(840f, 640f));
            RectTransform skRt = popSkor.rectTransform;

            Image star1 = CreateImage("Star_1", skRt, LoadSprite("Icons/Icon_Star_Gold.png"));
            Image star2 = CreateImage("Star_2", skRt, LoadSprite("Icons/Icon_Star_Gold.png"));
            Image star3 = CreateImage("Star_3", skRt, LoadSprite("Icons/Icon_Star_Gold.png"));
            SetAnchoredRect(star1.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(-130f, 75f), new Vector2(105f, 105f));
            SetAnchoredRect(star2.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 92f), new Vector2(120f, 120f));
            SetAnchoredRect(star3.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(130f, 75f), new Vector2(105f, 105f));

            Text txtSkorVal = CreateText("Txt_SkorAkhirValue", skRt, "SKOR AKHIR: 60 / 60", 36, TextAnchor.MiddleCenter, new Color(0.12f, 0.22f, 0.34f));
            txtSkorVal.fontStyle = FontStyle.Bold;
            SetAnchoredRect(txtSkorVal.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, -48f), new Vector2(680f, 130f));

            Button btnUlangi = CreateSpriteButton("Btn_Ulangi", skRt, LoadSprite("Buttons/Btn_Ulangi.png"),
                new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(-180f, 78f), new Vector2(310f, 86f));
            Button btnMenuUtama = CreateSpriteButton("Btn_MenuUtama", skRt, LoadSprite("Buttons/Btn_MenuUtama.png"),
                new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(180f, 78f), new Vector2(310f, 86f));

            // Wire MiniGameManager serialized properties
            SerializedObject so = new SerializedObject(mgr);
            so.FindProperty("arCamera").objectReferenceValue = arCam;
            so.FindProperty("arenaObserver").objectReferenceValue = arenaObserver;
            so.FindProperty("trashSpawnPoint").objectReferenceValue = spawnPoint.transform;
            so.FindProperty("binOrganik").objectReferenceValue = zoneOrganik;
            so.FindProperty("binAnorganik").objectReferenceValue = zoneAnorganik;
            so.FindProperty("binB3").objectReferenceValue = zoneB3;
            so.FindProperty("sceneLoader").objectReferenceValue = loader;
            so.FindProperty("btnHome").objectReferenceValue = btnHome;
            so.FindProperty("txtHudScore").objectReferenceValue = txtScore;
            so.FindProperty("txtCurrentItem").objectReferenceValue = txtCurrItem;
            so.FindProperty("panelMarkerLost").objectReferenceValue = markerLost.gameObject;
            so.FindProperty("hudScanReticle").objectReferenceValue = reticle.gameObject;
            so.FindProperty("quickThrowBar").objectReferenceValue = throwBar;
            so.FindProperty("btnThrowOrganik").objectReferenceValue = btnOrganik;
            so.FindProperty("btnThrowAnorganik").objectReferenceValue = btnAnorganik;
            so.FindProperty("btnThrowB3").objectReferenceValue = btnB3;
            so.FindProperty("popupBenar").objectReferenceValue = popBenar.gameObject;
            so.FindProperty("txtBenarFakta").objectReferenceValue = txtBenar;
            so.FindProperty("popupSalah").objectReferenceValue = popSalah.gameObject;
            so.FindProperty("txtSalahPenjelasan").objectReferenceValue = txtSalah;
            so.FindProperty("popupSkorAkhir").objectReferenceValue = popSkor.gameObject;
            so.FindProperty("txtSkorAkhirValue").objectReferenceValue = txtSkorVal;
            so.FindProperty("spriteStarGold").objectReferenceValue = LoadSprite("Icons/Icon_Star_Gold.png");
            so.FindProperty("spriteStarEmpty").objectReferenceValue = LoadSprite("Icons/Icon_Star_Empty.png");
            so.FindProperty("btnUlangi").objectReferenceValue = btnUlangi;
            so.FindProperty("btnMenuUtama").objectReferenceValue = btnMenuUtama;

            SerializedProperty starsProp = so.FindProperty("starImages");
            starsProp.arraySize = 3;
            starsProp.GetArrayElementAtIndex(0).objectReferenceValue = star1;
            starsProp.GetArrayElementAtIndex(1).objectReferenceValue = star2;
            starsProp.GetArrayElementAtIndex(2).objectReferenceValue = star3;

            // Populate all 12 trash item definitions (AllMarkers[4..15])
            SerializedProperty poolProp = so.FindProperty("itemPool");
            int trashCount = AllMarkers.Length - 4;
            poolProp.arraySize = trashCount;
            for (int t = 0; t < trashCount; t++)
            {
                MarkerSpec m = AllMarkers[t + 4];
                SerializedProperty elem = poolProp.GetArrayElementAtIndex(t);
                elem.FindPropertyRelative("targetName").stringValue = m.TargetName;
                elem.FindPropertyRelative("displayName").stringValue = m.DisplayName;
                elem.FindPropertyRelative("category").enumValueIndex = (int)m.Category;
                elem.FindPropertyRelative("shortFact").stringValue = m.Description;
                elem.FindPropertyRelative("wrongExplanation").stringValue = m.WrongHint;
                elem.FindPropertyRelative("modelPrefab").objectReferenceValue = AssetDatabase.LoadAssetAtPath<GameObject>($"{ModelsRoot}/{m.ModelRelPath}");
            }
            so.ApplyModifiedPropertiesWithoutUndo();

            string path = $"{ScenesRoot}/Scene_03_ModeMain_MiniGame.unity";
            EditorSceneManager.SaveScene(scene, path);
            return path;
        }

        // -------------------------------------------------------------------
        // 5. SCENE 4: MARKERLESS AR (VUFORIA GROUND PLANE)
        // -------------------------------------------------------------------

        private static string BuildMarkerlessGroundPlaneScene()
        {
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            CreateDirectionalLight();
            CreateEventSystem();
            CreateARCamera();

            GameObject audioObj = new GameObject("AudioFeedbackSynthesizer");
            audioObj.AddComponent<AudioFeedbackSynthesizer>();

            // Ground Plane Stage
            GameObject stageObj = new GameObject("Ground Plane Stage");
            AnchorBehaviour anchorStage = stageObj.AddComponent<AnchorBehaviour>();
            SerializedObject stageSo = new SerializedObject(anchorStage);
            SetProp(stageSo, "mInitializedInEditor", true);
            SetProp(stageSo, "mSelectedStageType", 0);
            stageSo.ApplyModifiedPropertiesWithoutUndo();
            stageObj.AddComponent<DefaultObserverEventHandler>();

            GameObject contentContainer = new GameObject("ContentContainer");
            contentContainer.transform.SetParent(stageObj.transform, false);
            contentContainer.transform.localPosition = Vector3.zero;

            // Plane Finder + Content Positioning
            GameObject pfObj = new GameObject("Plane Finder");
            PlaneFinderBehaviour pf = pfObj.AddComponent<PlaneFinderBehaviour>();
            ContentPositioningBehaviour cp = pfObj.AddComponent<ContentPositioningBehaviour>();
            cp.AnchorStage = anchorStage;
            cp.DuplicateStage = false;

            GameObject indicatorPrefab = AssetDatabase.LoadAssetAtPath<GameObject>(
                "Packages/com.ptc.vuforia.engine/Vuforia/Prefabs/DefaultPlaneIndicator.prefab"
            );
            if (indicatorPrefab != null)
            {
                SerializedObject pfSo = new SerializedObject(pf);
                SerializedProperty pInd = pfSo.FindProperty("PlaneIndicator") ?? pfSo.FindProperty("mPlaneIndicator");
                if (pInd != null)
                {
                    pInd.objectReferenceValue = indicatorPrefab;
                    pfSo.ApplyModifiedPropertiesWithoutUndo();
                }
            }

            // Controller
            GameObject ctrlObj = new GameObject("MarkerlessARController");
            SceneLoader loader = ctrlObj.AddComponent<SceneLoader>();
            MarkerlessARController ctrl = ctrlObj.AddComponent<MarkerlessARController>();

            // HUD Canvas
            Canvas canvas = CreateScreenCanvas("Markerless_HUD_Canvas");
            RectTransform root = canvas.GetComponent<RectTransform>();

            Button btnBack = CreateSpriteButton("Btn_Back", root, LoadSprite("Buttons/Btn_Icon_Back.png"),
                new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(80f, -80f), new Vector2(100f, 100f));

            // Top counter pill
            Image topPill = CreateImage("HUD_ObjectCounterPill", root, LoadSprite("Panels/HUD_ScorePill.png"));
            topPill.preserveAspect = false;
            SetAnchoredRect(topPill.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -80f), new Vector2(680f, 88f));
            Text txtCounter = CreateText("Txt_IndexCounter", topPill.rectTransform, "OBJEK 1/16: Arena 3 Tong Sampah UNTIRTA", 24, TextAnchor.MiddleCenter, Color.white);
            txtCounter.fontStyle = FontStyle.Bold;
            SetAnchoredRect(txtCounter.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(620f, 64f));

            // Right side Rotate, Scale +, Scale -, Reset buttons
            Button btnRotate = CreateSpriteButton("Btn_Rotate", root, LoadSprite("Buttons/Btn_Icon_Rotate.png"),
                new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-85f, 145f), new Vector2(104f, 104f));
            Text txtRotate = CreateText("Txt_RotateStatus", btnRotate.GetComponent<RectTransform>(), "Putar: ON", 20, TextAnchor.MiddleCenter, Color.white);
            SetAnchoredRect(txtRotate.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, -22f), new Vector2(160f, 34f));

            Button btnScaleUp = CreateLabeledBlankButton("Btn_ScaleUp", root, LoadSprite("Buttons/Btn_Blank_Green.png"),
                "+ BESAR", new Vector2(0f, 0f), new Vector2(160f, 64f));
            SetAnchoredRect(btnScaleUp.GetComponent<RectTransform>(), new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-95f, 20f), new Vector2(150f, 64f));

            Button btnScaleDown = CreateLabeledBlankButton("Btn_ScaleDown", root, LoadSprite("Buttons/Btn_Blank_Blue.png"),
                "- KECIL", new Vector2(0f, 0f), new Vector2(160f, 64f));
            SetAnchoredRect(btnScaleDown.GetComponent<RectTransform>(), new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-95f, -55f), new Vector2(150f, 64f));

            Button btnReset = CreateLabeledBlankButton("Btn_Reset", root, LoadSprite("Buttons/Btn_Blank_Red.png"),
                "RESET", new Vector2(0f, 0f), new Vector2(160f, 64f));
            SetAnchoredRect(btnReset.GetComponent<RectTransform>(), new Vector2(1f, 0.5f), new Vector2(1f, 0.5f), new Vector2(-95f, -130f), new Vector2(150f, 64f));

            // Left/Right model switchers at top-right / bottom corners
            Button btnPrevObj = CreateLabeledBlankButton("Btn_PrevObj", root, LoadSprite("Buttons/Btn_Blank_Blue.png"),
                "< SEBELUM", new Vector2(0f, 0f), new Vector2(210f, 76f));
            SetAnchoredRect(btnPrevObj.GetComponent<RectTransform>(), new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(125f, 0f), new Vector2(205f, 76f));

            Button btnNextObj = CreateLabeledBlankButton("Btn_NextObj", root, LoadSprite("Buttons/Btn_Blank_Green.png"),
                "LANJUT >", new Vector2(0f, 0f), new Vector2(210f, 76f));
            SetAnchoredRect(btnNextObj.GetComponent<RectTransform>(), new Vector2(0f, 0.5f), new Vector2(0f, 0.5f), new Vector2(125f, -92f), new Vector2(205f, 76f));

            // Surface Scan Prompt + Place Button (before placement)
            Image promptImg = CreateImage("Panel_SurfacePrompt", root, LoadSprite("Panels/HUD_ScorePill.png"));
            promptImg.preserveAspect = false;
            SetAnchoredRect(promptImg.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 165f), new Vector2(980f, 108f));
            Text txtPrompt = CreateText("Txt_Prompt", promptImg.rectTransform,
                "MARKERLESS AR: Arahkan kamera ke meja/lantai (atau kertas Ground Plane), lalu ketuk layar.",
                23, TextAnchor.MiddleCenter, new Color(1f, 0.94f, 0.55f));
            txtPrompt.fontStyle = FontStyle.Bold;
            SetAnchoredRect(txtPrompt.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(900f, 86f));

            Button btnPlaceHere = CreateLabeledBlankButton("Btn_PlaceHere", root, LoadSprite("Buttons/Btn_Blank_Green.png"),
                "LETAKKAN OBJEK", new Vector2(0f, 0f), new Vector2(360f, 82f));
            SetAnchoredRect(btnPlaceHere.GetComponent<RectTransform>(), new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 64f), new Vector2(360f, 82f));

            // Info Panel (after placement: Nama + Hint + Deskripsi)
            Image panelInfo = CreateImage("Panel_Info", root, LoadSprite("Panels/Panel_ScanInfo_Template.png"));
            SetAnchoredRect(panelInfo.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 165f), new Vector2(980f, 310f));
            RectTransform infoRt = panelInfo.rectTransform;

            Text txtNama = CreateText("Txt_NamaObjek", infoRt, "NAMA OBJEK", 32, TextAnchor.MiddleCenter, Color.white);
            txtNama.fontStyle = FontStyle.Bold;
            SetAnchoredRect(txtNama.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -44f), new Vector2(880f, 60f));

            Image hintBadge = CreateImage("Img_HintBadge", infoRt, LoadSprite("Panels/Badge_Hint_TongHijau.png"));
            SetAnchoredRect(hintBadge.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -118f), new Vector2(510f, 70f));

            Text txtKategori = CreateText("Txt_Kategori", infoRt, "Kategori: Tong Hijau (Organik)", 23, TextAnchor.MiddleCenter, new Color(0.13f, 0.22f, 0.16f));
            txtKategori.fontStyle = FontStyle.Bold;
            SetAnchoredRect(txtKategori.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, -18f), new Vector2(880f, 40f));

            Text txtDesc = CreateText("Txt_Deskripsi", infoRt, "Deskripsi objek.", 22, TextAnchor.UpperCenter, new Color(0.20f, 0.26f, 0.22f));
            SetAnchoredRect(txtDesc.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 58f), new Vector2(880f, 86f));

            // Wire MarkerlessARController
            SerializedObject so = new SerializedObject(ctrl);
            so.FindProperty("planeFinder").objectReferenceValue = pf;
            so.FindProperty("contentPositioning").objectReferenceValue = cp;
            so.FindProperty("contentContainer").objectReferenceValue = contentContainer.transform;
            so.FindProperty("sceneLoader").objectReferenceValue = loader;
            so.FindProperty("btnBack").objectReferenceValue = btnBack;
            so.FindProperty("btnPrevObj").objectReferenceValue = btnPrevObj;
            so.FindProperty("btnNextObj").objectReferenceValue = btnNextObj;
            so.FindProperty("btnRotateToggle").objectReferenceValue = btnRotate;
            so.FindProperty("txtRotateStatus").objectReferenceValue = txtRotate;
            so.FindProperty("btnScaleUp").objectReferenceValue = btnScaleUp;
            so.FindProperty("btnScaleDown").objectReferenceValue = btnScaleDown;
            so.FindProperty("btnReset").objectReferenceValue = btnReset;
            so.FindProperty("panelSurfacePrompt").objectReferenceValue = promptImg.gameObject;
            so.FindProperty("txtPrompt").objectReferenceValue = txtPrompt;
            so.FindProperty("btnPlaceHere").objectReferenceValue = btnPlaceHere;
            so.FindProperty("panelInfo").objectReferenceValue = panelInfo.gameObject;
            so.FindProperty("txtNamaObjek").objectReferenceValue = txtNama;
            so.FindProperty("txtKategori").objectReferenceValue = txtKategori;
            so.FindProperty("txtDeskripsi").objectReferenceValue = txtDesc;
            so.FindProperty("txtIndexCounter").objectReferenceValue = txtCounter;
            so.FindProperty("imgHintBadge").objectReferenceValue = hintBadge;
            so.FindProperty("badgeTongHijau").objectReferenceValue = LoadSprite("Panels/Badge_Hint_TongHijau.png");
            so.FindProperty("badgeTongKuning").objectReferenceValue = LoadSprite("Panels/Badge_Hint_TongKuning.png");
            so.FindProperty("badgeTongMerah").objectReferenceValue = LoadSprite("Panels/Badge_Hint_TongMerah.png");

            SerializedProperty itemsProp = so.FindProperty("showcaseItems");
            SerializedProperty scalesProp = so.FindProperty("baseModelScales");
            itemsProp.arraySize = AllMarkers.Length;
            scalesProp.arraySize = AllMarkers.Length;
            for (int i = 0; i < AllMarkers.Length; i++)
            {
                MarkerSpec m = AllMarkers[i];
                SerializedProperty elem = itemsProp.GetArrayElementAtIndex(i);
                elem.FindPropertyRelative("targetName").stringValue = m.TargetName;
                elem.FindPropertyRelative("displayName").stringValue = m.DisplayName;
                elem.FindPropertyRelative("category").enumValueIndex = (int)m.Category;
                elem.FindPropertyRelative("shortFact").stringValue = m.Description;
                elem.FindPropertyRelative("wrongExplanation").stringValue = m.WrongHint;
                elem.FindPropertyRelative("modelPrefab").objectReferenceValue = AssetDatabase.LoadAssetAtPath<GameObject>($"{ModelsRoot}/{m.ModelRelPath}");

                float gpScale = (i == 0) ? 0.11f : (i <= 3 ? 0.12f : 0.36f);
                scalesProp.GetArrayElementAtIndex(i).floatValue = gpScale;
            }
            so.ApplyModifiedPropertiesWithoutUndo();

            string path = $"{ScenesRoot}/Scene_04_Markerless_GroundPlane.unity";
            EditorSceneManager.SaveScene(scene, path);
            return path;
        }

        // -------------------------------------------------------------------
        // 6. SCENE 5: VIDEO AR (VIDEO PLAYBACK ON ARENA_3BINS MARKER)
        // -------------------------------------------------------------------

        private static string BuildVideoARScene()
        {
            Scene scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            CreateDirectionalLight();
            CreateEventSystem();
            CreateARCamera();

            GameObject audioObj = new GameObject("AudioFeedbackSynthesizer");
            audioObj.AddComponent<AudioFeedbackSynthesizer>();

            // Ensure Materials folder exists
            if (!AssetDatabase.IsValidFolder(MaterialsRoot))
            {
                AssetDatabase.CreateFolder("Assets/EcoSmartAR", "Materials");
            }

            Material frameMat = new Material(Shader.Find("Unlit/Color"));
            frameMat.color = new Color(0.08f, 0.12f, 0.09f, 1f);
            AssetDatabase.CreateAsset(frameMat, $"{MaterialsRoot}/Mat_ARVideoFrame.mat");

            Material screenMat = new Material(Shader.Find("Unlit/Texture"));
            AssetDatabase.CreateAsset(screenMat, $"{MaterialsRoot}/Mat_ARVideoScreen.mat");

            MarkerSpec arenaSpec = AllMarkers[0];
            GameObject targetObj = CreateVuforiaImageTarget(
                "ImageTarget_VideoAR_Arena",
                arenaSpec.TargetName,
                arenaSpec.Width,
                arenaSpec.Height,
                Vector3.zero,
                out DefaultObserverEventHandler observer
            );

            // Thin frame backdrop quad
            GameObject frameQuad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            frameQuad.name = "VideoScreenFrame";
            UnityEngine.Object.DestroyImmediate(frameQuad.GetComponent<Collider>());
            frameQuad.transform.SetParent(targetObj.transform, false);
            frameQuad.transform.localPosition = new Vector3(0f, 0.002f, 0f);
            frameQuad.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
            frameQuad.transform.localScale = new Vector3(0.188f, 0.110f, 1f);
            frameQuad.GetComponent<MeshRenderer>().sharedMaterial = frameMat;

            // 16:9 AR Video Playback Quad
            GameObject videoQuad = GameObject.CreatePrimitive(PrimitiveType.Quad);
            videoQuad.name = "ARVideoQuad";
            UnityEngine.Object.DestroyImmediate(videoQuad.GetComponent<Collider>());
            videoQuad.transform.SetParent(targetObj.transform, false);
            videoQuad.transform.localPosition = new Vector3(0f, 0.004f, 0f);
            videoQuad.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
            videoQuad.transform.localScale = new Vector3(0.180f, 0.10125f, 1f);
            MeshRenderer vidRend = videoQuad.GetComponent<MeshRenderer>();
            vidRend.sharedMaterial = screenMat;

            AudioSource vidAudio = videoQuad.AddComponent<AudioSource>();
            vidAudio.playOnAwake = false;

            VideoPlayer vp = videoQuad.AddComponent<VideoPlayer>();
            VideoClip clip = AssetDatabase.LoadAssetAtPath<VideoClip>($"{VideosRoot}/EcoSmartAR_Edukasi_FT_UNTIRTA.mp4");
            if (clip != null)
            {
                Debug.Log($"[EcoSmartAR] Imported VideoClip: {clip.name}, length={clip.length:F1}s, size={clip.width}x{clip.height}");
            }
            else
            {
                Debug.LogWarning($"[EcoSmartAR] Could not load VideoClip at {VideosRoot}/EcoSmartAR_Edukasi_FT_UNTIRTA.mp4");
            }
            vp.clip = clip;
            vp.playOnAwake = false;
            vp.isLooping = true;
            vp.renderMode = VideoRenderMode.MaterialOverride;
            vp.targetMaterialRenderer = vidRend;
            vp.targetMaterialProperty = "_MainTex";
            vp.audioOutputMode = VideoAudioOutputMode.AudioSource;
            vp.SetTargetAudioSource(0, vidAudio);

            // Controller & HUD
            GameObject ctrlObj = new GameObject("ARVideoPlaybackController");
            SceneLoader loader = ctrlObj.AddComponent<SceneLoader>();
            ARVideoPlaybackController ctrl = ctrlObj.AddComponent<ARVideoPlaybackController>();

            Canvas canvas = CreateScreenCanvas("VideoAR_HUD_Canvas");
            RectTransform root = canvas.GetComponent<RectTransform>();

            Button btnBack = CreateSpriteButton("Btn_Back", root, LoadSprite("Buttons/Btn_Icon_Back.png"),
                new Vector2(0f, 1f), new Vector2(0f, 1f), new Vector2(80f, -80f), new Vector2(100f, 100f));

            Image reticle = CreateImage("HUD_ScanReticle", root, LoadSprite("Panels/HUD_ScanReticle.png"));
            SetAnchoredRect(reticle.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 40f), new Vector2(460f, 460f));
            Image markerLost = CreateImage("Panel_MarkerLost", root, LoadSprite("Panels/Panel_MarkerLost.png"));
            SetAnchoredRect(markerLost.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 155f), new Vector2(780f, 254f));

            // Bottom video control bar when marker detected
            Image controlsPanel = CreateImage("Panel_VideoControls", root, LoadSprite("Panels/HUD_ScorePill.png"));
            controlsPanel.preserveAspect = false;
            SetAnchoredRect(controlsPanel.rectTransform, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0f, 95f), new Vector2(1060f, 145f));
            RectTransform ctrlRt = controlsPanel.rectTransform;

            Text txtTitle = CreateText("Txt_VideoTitle", ctrlRt, "VIDEO EDUKASI: PEMILAHAN SAMPAH FT UNTIRTA", 24, TextAnchor.MiddleCenter, Color.white);
            txtTitle.fontStyle = FontStyle.Bold;
            SetAnchoredRect(txtTitle.rectTransform, new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -28f), new Vector2(980f, 40f));

            Button btnPlayPause = CreateLabeledBlankButton("Btn_PlayPause", ctrlRt, LoadSprite("Buttons/Btn_Blank_Green.png"),
                "JEDA", new Vector2(-210f, -20f), new Vector2(240f, 68f));
            Text txtPlayPause = btnPlayPause.GetComponentInChildren<Text>();

            Button btnRestart = CreateLabeledBlankButton("Btn_Restart", ctrlRt, LoadSprite("Buttons/Btn_Blank_Yellow.png"),
                "ULANGI", new Vector2(70f, -20f), new Vector2(240f, 68f));

            Button btnMute = CreateSpriteButton("Btn_Mute", ctrlRt, LoadSprite("Buttons/Btn_Icon_SoundOn.png"),
                new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(275f, -20f), new Vector2(76f, 76f));

            SerializedObject so = new SerializedObject(ctrl);
            so.FindProperty("markerObserver").objectReferenceValue = observer;
            so.FindProperty("videoPlayer").objectReferenceValue = vp;
            so.FindProperty("videoAudio").objectReferenceValue = vidAudio;
            so.FindProperty("sceneLoader").objectReferenceValue = loader;
            so.FindProperty("btnBack").objectReferenceValue = btnBack;
            so.FindProperty("panelMarkerLost").objectReferenceValue = markerLost.gameObject;
            so.FindProperty("hudScanReticle").objectReferenceValue = reticle.gameObject;
            so.FindProperty("panelVideoControls").objectReferenceValue = controlsPanel.gameObject;
            so.FindProperty("txtVideoTitle").objectReferenceValue = txtTitle;
            so.FindProperty("btnPlayPause").objectReferenceValue = btnPlayPause;
            so.FindProperty("txtPlayPauseLabel").objectReferenceValue = txtPlayPause;
            so.FindProperty("btnRestart").objectReferenceValue = btnRestart;
            so.FindProperty("btnMute").objectReferenceValue = btnMute;
            so.FindProperty("imgMuteIcon").objectReferenceValue = btnMute.GetComponent<Image>();
            so.FindProperty("spriteSoundOn").objectReferenceValue = LoadSprite("Buttons/Btn_Icon_SoundOn.png");
            so.FindProperty("spriteSoundOff").objectReferenceValue = LoadSprite("Buttons/Btn_Icon_SoundOff.png");
            so.ApplyModifiedPropertiesWithoutUndo();

            string path = $"{ScenesRoot}/Scene_05_VideoAR.unity";
            EditorSceneManager.SaveScene(scene, path);
            return path;
        }

        // -------------------------------------------------------------------
        // 5. SHARED HELPERS
        // -------------------------------------------------------------------

        private static WasteBinZone SetupBinZone(Transform root, string binChildName, WasteCategory cat)
        {
            Transform binTf = root.Find(binChildName);
            if (binTf == null)
            {
                Debug.LogWarning($"[EcoSmartAR] Could not find child {binChildName} in EcoSmartAR_3Bins_OnStand.fbx");
                return null;
            }

            BoxCollider col = binTf.gameObject.AddComponent<BoxCollider>();
            col.isTrigger = true;
            col.center = new Vector3(0f, 0.50f, 0f);
            col.size = new Vector3(0.42f, 0.72f, 0.42f);

            GameObject dropPt = new GameObject("DropMouthPoint");
            dropPt.transform.SetParent(binTf, false);
            dropPt.transform.localPosition = new Vector3(0f, 0.68f, -0.10f);

            WasteBinZone zone = binTf.gameObject.AddComponent<WasteBinZone>();
            zone.binCategory = cat;
            zone.dropTarget = dropPt.transform;
            zone.lidTransform = binTf.Find(binChildName + "_Lid");
            return zone;
        }

        private static GameObject CreateVuforiaImageTarget(
            string objName,
            string trackableName,
            float width,
            float height,
            Vector3 position,
            out DefaultObserverEventHandler observer
        )
        {
            GameObject go = new GameObject(objName);
            go.transform.position = position;

            observer = go.AddComponent<DefaultObserverEventHandler>();
            ImageTargetBehaviour itb = go.AddComponent<ImageTargetBehaviour>();

            SerializedObject so = new SerializedObject(itb);
            SetProp(so, "PreviewVisible", true);
            SetProp(so, "mTrackableName", trackableName);
            SetProp(so, "mInitializedInEditor", true);
            SetProp(so, "mDataSetPath", DatasetPath);
            SetProp(so, "mAspectRatio", width > 0f ? (height / width) : 1f);
            SetProp(so, "mImageTargetType", 0);
            SetProp(so, "mWidth", width);
            SetProp(so, "mHeight", height);
            so.ApplyModifiedPropertiesWithoutUndo();

            return go;
        }

        private static void SetProp(SerializedObject so, string propName, object value)
        {
            SerializedProperty p = so.FindProperty(propName);
            if (p == null) return;
            switch (value)
            {
                case bool b: p.boolValue = b; break;
                case int i: p.intValue = i; break;
                case float f: p.floatValue = f; break;
                case string s: p.stringValue = s; break;
            }
        }

        private static Camera CreateARCamera()
        {
            GameObject camObj = new GameObject("ARCamera");
            camObj.tag = "MainCamera";
            camObj.transform.position = new Vector3(0f, 0.45f, -0.45f);
            camObj.transform.rotation = Quaternion.Euler(40f, 0f, 0f);

            Camera cam = camObj.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Color.black;
            cam.nearClipPlane = 0.01f;
            cam.farClipPlane = 50f;

            camObj.AddComponent<AudioListener>();
            camObj.AddComponent<VuforiaBehaviour>();
            camObj.AddComponent<DefaultInitializationErrorHandler>();
            return cam;
        }

        private static void CreateDirectionalLight()
        {
            GameObject lightObj = new GameObject("Directional Light");
            Light l = lightObj.AddComponent<Light>();
            l.type = LightType.Directional;
            l.intensity = 1.1f;
            l.color = new Color(1f, 0.98f, 0.94f);
            lightObj.transform.rotation = Quaternion.Euler(50f, -30f, 0f);
        }

        private static void CreateEventSystem()
        {
            GameObject es = new GameObject("EventSystem");
            es.AddComponent<EventSystem>();
            es.AddComponent<StandaloneInputModule>();
        }

        private static Canvas CreateScreenCanvas(string name)
        {
            GameObject go = new GameObject(name);
            Canvas c = go.AddComponent<Canvas>();
            c.renderMode = RenderMode.ScreenSpaceOverlay;
            c.sortingOrder = 10;

            CanvasScaler cs = go.AddComponent<CanvasScaler>();
            cs.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            cs.referenceResolution = new Vector2(1920f, 1080f);
            cs.matchWidthOrHeight = 0.5f;

            go.AddComponent<GraphicRaycaster>();
            return c;
        }

        private static Sprite LoadSprite(string relPath)
        {
            string full = $"{SpritesRoot}/{relPath}";
            Sprite sp = AssetDatabase.LoadAssetAtPath<Sprite>(full);
            if (sp == null) Debug.LogWarning($"[EcoSmartAR] Sprite not found: {full}");
            return sp;
        }

        private static Font GetUiFont()
        {
            Font f = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            if (f == null) f = Font.CreateDynamicFontFromOSFont("Arial", 24);
            return f;
        }

        private static Image CreateImage(string name, RectTransform parent, Sprite sprite)
        {
            GameObject go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            Image img = go.AddComponent<Image>();
            img.sprite = sprite;
            img.preserveAspect = true;
            return img;
        }

        private static Text CreateText(string name, RectTransform parent, string content, int fontSize, TextAnchor align, Color col)
        {
            GameObject go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            Text txt = go.AddComponent<Text>();
            txt.font = GetUiFont();
            txt.text = content;
            txt.fontSize = fontSize;
            txt.alignment = align;
            txt.color = col;
            txt.horizontalOverflow = HorizontalWrapMode.Wrap;
            txt.verticalOverflow = VerticalWrapMode.Overflow;
            return txt;
        }

        private static Button CreateSpriteButton(string name, RectTransform parent, Sprite sprite, Vector2 anchorMin, Vector2 anchorMax, Vector2 anchoredPos, Vector2 size)
        {
            Image img = CreateImage(name, parent, sprite);
            SetAnchoredRect(img.rectTransform, anchorMin, anchorMax, anchoredPos, size);
            Button btn = img.gameObject.AddComponent<Button>();
            btn.targetGraphic = img;
            return btn;
        }

        private static Button CreateLabeledBlankButton(string name, RectTransform parent, Sprite sprite, string label, Vector2 pos, Vector2 size)
        {
            Button btn = CreateSpriteButton(name, parent, sprite, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), pos, size);
            Text t = CreateText("Label", btn.GetComponent<RectTransform>(), label, 28, TextAnchor.MiddleCenter, Color.white);
            t.fontStyle = FontStyle.Bold;
            SetAnchoredRect(t.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 4f), size - new Vector2(20f, 14f));
            return btn;
        }

        private static void CreateBelajarModal(
            RectTransform root,
            out GameObject modalObj,
            out Image cardImg,
            out Button btnPrev,
            out Button btnNext,
            out Button btnClose)
        {
            GameObject bg = new GameObject("InfoModalPanel", typeof(RectTransform));
            bg.transform.SetParent(root, false);
            Image bgImg = bg.AddComponent<Image>();
            bgImg.color = new Color(0.05f, 0.08f, 0.06f, 0.85f);
            StretchFull(bgImg.rectTransform);

            cardImg = CreateImage("Img_BelajarCard", bgImg.rectTransform, LoadSprite("Belajar_Cards/Card_Belajar_Organik.png"));
            SetAnchoredRect(cardImg.rectTransform, new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(0f, 15f), new Vector2(675f, 900f));

            btnPrev = CreateSpriteButton("Btn_PrevCard", bgImg.rectTransform, LoadSprite("Buttons/Btn_Icon_Back.png"),
                new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(-430f, 0f), new Vector2(110f, 110f));
            btnNext = CreateSpriteButton("Btn_NextCard", bgImg.rectTransform, LoadSprite("Buttons/Btn_Icon_Back.png"),
                new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(430f, 0f), new Vector2(110f, 110f));
            btnNext.GetComponent<RectTransform>().localScale = new Vector3(-1f, 1f, 1f);

            btnClose = CreateSpriteButton("Btn_CloseInfo", bgImg.rectTransform, LoadSprite("Icons/Icon_Cross_Salah.png"),
                new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), new Vector2(365f, 445f), new Vector2(88f, 88f));

            bg.SetActive(false);
            modalObj = bg;
        }

        private static void AssignBelajarSprites(SerializedProperty arrProp)
        {
            arrProp.arraySize = 3;
            arrProp.GetArrayElementAtIndex(0).objectReferenceValue = LoadSprite("Belajar_Cards/Card_Belajar_Organik.png");
            arrProp.GetArrayElementAtIndex(1).objectReferenceValue = LoadSprite("Belajar_Cards/Card_Belajar_Anorganik.png");
            arrProp.GetArrayElementAtIndex(2).objectReferenceValue = LoadSprite("Belajar_Cards/Card_Belajar_B3.png");
        }

        private static void StretchFull(RectTransform rt)
        {
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = Vector2.zero;
            rt.offsetMax = Vector2.zero;
        }

        private static void SetAnchoredRect(RectTransform rt, Vector2 anchorMin, Vector2 anchorMax, Vector2 anchoredPos, Vector2 size)
        {
            rt.anchorMin = anchorMin;
            rt.anchorMax = anchorMax;
            rt.anchoredPosition = anchoredPos;
            rt.sizeDelta = size;
        }
    }
}
