using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EcoSmartAR
{
    /// <summary>
    /// Controls Scene_02_ModeBelajar_ScanAR (Tutorials #2, #3, #4):
    /// - Shows Nama + Hint Tong Tujuan + Deskripsi FT UNTIRTA when any marker is scanned.
    /// - Shows Panel_MarkerLost + Reticle when no marker is visible.
    /// - Toggles 360-degree auto-rotation and opens Belajar reference cards.
    /// </summary>
    public class ScanARUIController : MonoBehaviour
    {
        public static ScanARUIController Instance { get; private set; }

        [Header("Navigation & Actions")]
        [SerializeField] private SceneLoader sceneLoader;
        [SerializeField] private Button btnBack;
        [SerializeField] private Button btnRotateToggle;
        [SerializeField] private Text txtRotateStatus;

        [Header("Scan Info Panel (Tutorial #3)")]
        [SerializeField] private GameObject panelScanInfo;
        [SerializeField] private Text txtNamaObjek;
        [SerializeField] private Text txtKategori;
        [SerializeField] private Text txtDeskripsi;
        [SerializeField] private Image imgHintBadge;
        [SerializeField] private Sprite badgeTongHijau;
        [SerializeField] private Sprite badgeTongKuning;
        [SerializeField] private Sprite badgeTongMerah;

        [Header("Marker Lost Overlay (Tutorial #4)")]
        [SerializeField] private GameObject panelMarkerLost;
        [SerializeField] private GameObject hudScanReticle;

        [Header("Belajar Cards Drawer")]
        [SerializeField] private Button btnInfo;
        [SerializeField] private GameObject infoModalPanel;
        [SerializeField] private Image imgBelajarCard;
        [SerializeField] private Sprite[] belajarCardSprites;
        [SerializeField] private Button btnPrevCard;
        [SerializeField] private Button btnNextCard;
        [SerializeField] private Button btnCloseInfo;

        private readonly List<EcoSmartMarkerTarget> _activeTargets = new List<EcoSmartMarkerTarget>();
        private int _cardIndex = 0;

        private void Awake()
        {
            Instance = this;
        }

        private void Start()
        {
            if (btnBack != null) btnBack.onClick.AddListener(() => sceneLoader.LoadMainMenu());
            if (btnRotateToggle != null) btnRotateToggle.onClick.AddListener(ToggleRotate);
            if (btnInfo != null) btnInfo.onClick.AddListener(OpenInfoModal);
            if (btnCloseInfo != null) btnCloseInfo.onClick.AddListener(CloseInfoModal);
            if (btnPrevCard != null) btnPrevCard.onClick.AddListener(() => StepCard(-1));
            if (btnNextCard != null) btnNextCard.onClick.AddListener(() => StepCard(1));

            if (infoModalPanel != null) infoModalPanel.SetActive(false);
            RefreshRotateLabel();
            RefreshUI();
        }

        public void OnMarkerFound(EcoSmartMarkerTarget target)
        {
            if (target == null) return;
            if (!_activeTargets.Contains(target))
            {
                _activeTargets.Add(target);
            }
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            RefreshUI();
        }

        public void OnMarkerLost(EcoSmartMarkerTarget target)
        {
            if (target == null) return;
            _activeTargets.Remove(target);
            RefreshUI();
        }

        private void RefreshUI()
        {
            bool hasTarget = _activeTargets.Count > 0;
            if (panelScanInfo != null) panelScanInfo.SetActive(hasTarget);
            if (panelMarkerLost != null) panelMarkerLost.SetActive(!hasTarget);
            if (hudScanReticle != null) hudScanReticle.SetActive(!hasTarget);

            if (!hasTarget) return;

            EcoSmartMarkerTarget current = _activeTargets[_activeTargets.Count - 1];
            if (txtNamaObjek != null) txtNamaObjek.text = current.namaObjek.ToUpperInvariant();
            if (txtKategori != null) txtKategori.text = "Kategori: " + WasteCategoryHelper.GetBinLabel(current.kategoriTong);
            if (txtDeskripsi != null) txtDeskripsi.text = current.deskripsiEdukasi;

            if (imgHintBadge != null)
            {
                switch (current.kategoriTong)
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

        private void ToggleRotate()
        {
            RotateObjectAR.GlobalAutoRotate = !RotateObjectAR.GlobalAutoRotate;
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            RefreshRotateLabel();
        }

        private void RefreshRotateLabel()
        {
            if (txtRotateStatus != null)
            {
                txtRotateStatus.text = RotateObjectAR.GlobalAutoRotate ? "Putar: ON" : "Putar: OFF";
            }
        }

        private void OpenInfoModal()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            _cardIndex = 0;
            UpdateBelajarCard();
            if (infoModalPanel != null) infoModalPanel.SetActive(true);
        }

        private void CloseInfoModal()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            if (infoModalPanel != null) infoModalPanel.SetActive(false);
        }

        private void StepCard(int delta)
        {
            if (belajarCardSprites == null || belajarCardSprites.Length == 0) return;
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            _cardIndex = (_cardIndex + delta + belajarCardSprites.Length) % belajarCardSprites.Length;
            UpdateBelajarCard();
        }

        private void UpdateBelajarCard()
        {
            if (imgBelajarCard == null || belajarCardSprites == null || belajarCardSprites.Length == 0) return;
            imgBelajarCard.sprite = belajarCardSprites[_cardIndex];
        }
    }
}
