using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using Vuforia;
using Image = UnityEngine.UI.Image;

namespace EcoSmartAR
{
    /// <summary>
    /// Task 3 - Markerless AR (Vuforia Ground Plane):
    /// Detects a real-world horizontal surface (floor/table), places any of the 16 EcoSmartAR
    /// 3D models on tap without a marker, and displays Nama, Hint Tong, Deskripsi, Rotate, and Scale controls.
    /// </summary>
    public class MarkerlessARController : MonoBehaviour
    {
        [Header("Vuforia Ground Plane")]
        [SerializeField] private PlaneFinderBehaviour planeFinder;
        [SerializeField] private ContentPositioningBehaviour contentPositioning;
        [SerializeField] private Transform contentContainer;

        [Header("Showcase Catalog (16 Models)")]
        [SerializeField] private TrashItemDefinition[] showcaseItems;
        [SerializeField] private float[] baseModelScales;

        [Header("Navigation & Actions")]
        [SerializeField] private SceneLoader sceneLoader;
        [SerializeField] private Button btnBack;
        [SerializeField] private Button btnPrevObj;
        [SerializeField] private Button btnNextObj;
        [SerializeField] private Button btnRotateToggle;
        [SerializeField] private Text txtRotateStatus;
        [SerializeField] private Button btnScaleUp;
        [SerializeField] private Button btnScaleDown;
        [SerializeField] private Button btnReset;

        [Header("HUD Panels")]
        [SerializeField] private GameObject panelSurfacePrompt;
        [SerializeField] private Text txtPrompt;
        [SerializeField] private Button btnPlaceHere;
        [SerializeField] private GameObject panelInfo;
        [SerializeField] private Text txtNamaObjek;
        [SerializeField] private Text txtKategori;
        [SerializeField] private Text txtDeskripsi;
        [SerializeField] private Text txtIndexCounter;
        [SerializeField] private Image imgHintBadge;
        [SerializeField] private Sprite badgeTongHijau;
        [SerializeField] private Sprite badgeTongKuning;
        [SerializeField] private Sprite badgeTongMerah;

        private int _currentIndex = 0;
        private float _scaleMultiplier = 1.0f;
        private bool _hasPlaced = false;
        private bool _surfaceDetected = false;
        private HitTestResult _lastAutoHit;
        private GameObject _activeModelObj;

        private void OnEnable()
        {
            if (planeFinder != null)
            {
                planeFinder.OnInteractiveHitTest.AddListener(OnGroundPlaneHit);
                planeFinder.OnAutomaticHitTest.AddListener(OnAutomaticHit);
            }
        }

        private void OnDisable()
        {
            if (planeFinder != null)
            {
                planeFinder.OnInteractiveHitTest.RemoveListener(OnGroundPlaneHit);
                planeFinder.OnAutomaticHitTest.RemoveListener(OnAutomaticHit);
            }
        }

        private void Start()
        {
            if (btnBack != null) btnBack.onClick.AddListener(() => sceneLoader.LoadMainMenu());
            if (btnPrevObj != null) btnPrevObj.onClick.AddListener(() => StepModel(-1));
            if (btnNextObj != null) btnNextObj.onClick.AddListener(() => StepModel(1));
            if (btnRotateToggle != null) btnRotateToggle.onClick.AddListener(ToggleRotate);
            if (btnScaleUp != null) btnScaleUp.onClick.AddListener(() => AdjustScale(0.2f));
            if (btnScaleDown != null) btnScaleDown.onClick.AddListener(() => AdjustScale(-0.2f));
            if (btnReset != null) btnReset.onClick.AddListener(ResetPlacement);
            if (btnPlaceHere != null) btnPlaceHere.onClick.AddListener(PlaceAtDetectedSurface);

            RefreshRotateLabel();
            RefreshUI();
        }

        private void Update()
        {
            if (!_hasPlaced && planeFinder != null)
            {
                if (Input.GetKeyDown(KeyCode.Space))
                {
                    PlaceAtDetectedSurface();
                }
                else if (Input.GetMouseButtonDown(0))
                {
                    if (!IsPointerOverUI())
                    {
                        planeFinder.PerformHitTest(Input.mousePosition);
                    }
                }
            }
        }

        private static bool IsPointerOverUI()
        {
            if (EventSystem.current == null) return false;
            if (Input.touchCount > 0)
            {
                return EventSystem.current.IsPointerOverGameObject(Input.GetTouch(0).fingerId);
            }
            return EventSystem.current.IsPointerOverGameObject();
        }

        private void OnAutomaticHit(HitTestResult result)
        {
            if (result == null) return;
            _lastAutoHit = result;
            if (!_surfaceDetected)
            {
                _surfaceDetected = true;
                RefreshPromptState();
            }
        }

        public void PlaceAtDetectedSurface()
        {
            if (_lastAutoHit != null)
            {
                OnGroundPlaneHit(_lastAutoHit);
            }
            else if (planeFinder != null)
            {
                planeFinder.PerformHitTest(new Vector2(Screen.width * 0.5f, Screen.height * 0.5f));
            }
        }

        private void OnGroundPlaneHit(HitTestResult result)
        {
            if (result == null) return;

            if (contentPositioning != null)
            {
                contentPositioning.DuplicateStage = false;
                contentPositioning.PositionContentAtPlaneAnchor(result);
            }

            _hasPlaced = true;
            SpawnCurrentModel();
            AudioFeedbackSynthesizer.Instance?.PlayCorrect();
            RefreshUI();
        }

        private void StepModel(int delta)
        {
            if (showcaseItems == null || showcaseItems.Length == 0) return;
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            _currentIndex = (_currentIndex + delta + showcaseItems.Length) % showcaseItems.Length;

            if (_hasPlaced)
            {
                SpawnCurrentModel();
            }
            RefreshUI();
        }

        private void SpawnCurrentModel()
        {
            ClearActiveModel();
            if (showcaseItems == null || showcaseItems.Length == 0 || contentContainer == null) return;

            TrashItemDefinition def = showcaseItems[_currentIndex];
            if (def.modelPrefab == null) return;

            _activeModelObj = Instantiate(def.modelPrefab, contentContainer);
            _activeModelObj.transform.localPosition = Vector3.zero;
            _activeModelObj.transform.localRotation = Quaternion.identity;

            float baseScale = (baseModelScales != null && _currentIndex < baseModelScales.Length)
                ? baseModelScales[_currentIndex]
                : 0.35f;
            _activeModelObj.transform.localScale = Vector3.one * (baseScale * _scaleMultiplier);

            if (_activeModelObj.GetComponent<RotateObjectAR>() == null)
            {
                _activeModelObj.AddComponent<RotateObjectAR>();
            }
        }

        private void AdjustScale(float delta)
        {
            _scaleMultiplier = Mathf.Clamp(_scaleMultiplier + delta, 0.4f, 2.2f);
            AudioFeedbackSynthesizer.Instance?.PlayClick();

            if (_activeModelObj != null && baseModelScales != null && _currentIndex < baseModelScales.Length)
            {
                _activeModelObj.transform.localScale = Vector3.one * (baseModelScales[_currentIndex] * _scaleMultiplier);
            }
        }

        private void ToggleRotate()
        {
            RotateObjectAR.GlobalAutoRotate = !RotateObjectAR.GlobalAutoRotate;
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            RefreshRotateLabel();
        }

        public void ResetPlacement()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            _hasPlaced = false;
            _surfaceDetected = false;
            _lastAutoHit = null;
            _scaleMultiplier = 1.0f;
            ClearActiveModel();
            RefreshUI();
        }

        private void ClearActiveModel()
        {
            if (_activeModelObj != null)
            {
                Destroy(_activeModelObj);
                _activeModelObj = null;
            }
        }

        private void RefreshRotateLabel()
        {
            if (txtRotateStatus != null)
            {
                txtRotateStatus.text = RotateObjectAR.GlobalAutoRotate ? "Putar: ON" : "Putar: OFF";
            }
        }

        private void RefreshPromptState()
        {
            if (txtPrompt != null)
            {
                txtPrompt.text = _surfaceDetected
                    ? "PERMUKAAN TERDETEKSI! Ketuk layar atau tekan tombol LETAKKAN OBJEK."
                    : "MARKERLESS AR: Arahkan kamera ke meja/lantai (atau kertas Ground Plane), lalu ketuk layar.";
                txtPrompt.color = _surfaceDetected ? new Color(0.55f, 1f, 0.62f) : new Color(1f, 0.94f, 0.55f);
            }
            if (btnPlaceHere != null)
            {
                btnPlaceHere.interactable = true;
            }
        }

        private void RefreshUI()
        {
            if (panelSurfacePrompt != null) panelSurfacePrompt.SetActive(!_hasPlaced);
            if (btnPlaceHere != null) btnPlaceHere.gameObject.SetActive(!_hasPlaced);
            if (panelInfo != null) panelInfo.SetActive(_hasPlaced);
            RefreshPromptState();

            if (showcaseItems == null || showcaseItems.Length == 0) return;
            TrashItemDefinition def = showcaseItems[_currentIndex];

            if (txtIndexCounter != null)
            {
                txtIndexCounter.text = $"OBJEK {_currentIndex + 1}/{showcaseItems.Length}: {def.displayName}";
            }

            if (!_hasPlaced) return;

            if (txtNamaObjek != null) txtNamaObjek.text = def.displayName.ToUpperInvariant();
            if (txtKategori != null) txtKategori.text = "Kategori: " + WasteCategoryHelper.GetBinLabel(def.category);
            if (txtDeskripsi != null) txtDeskripsi.text = def.shortFact;

            if (imgHintBadge != null)
            {
                switch (def.category)
                {
                    case WasteCategory.Organik:
                        imgHintBadge.sprite = badgeTongHijau;
                        break;
                    case WasteCategory.Anorganik:
                        imgHintBadge.sprite = badgeTongKuning;
                        break;
                    case WasteCategory.B3:
                        imgHintBadge.sprite = badgeTongMerah;
                        break;
                }
            }
        }
    }
}
