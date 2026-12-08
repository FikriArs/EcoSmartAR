using UnityEngine;
using UnityEngine.UI;

namespace EcoSmartAR
{
    /// <summary>
    /// Controls Scene_01_MainMenu: Mode selection, mute toggle, and Belajar Info Cards modal.
    /// </summary>
    public class MainMenuController : MonoBehaviour
    {
        [Header("Navigation")]
        [SerializeField] private SceneLoader sceneLoader;
        [SerializeField] private Button btnBelajar;
        [SerializeField] private Button btnMain;
        [SerializeField] private Button btnMarkerless;
        [SerializeField] private Button btnVideoAR;
        [SerializeField] private Button btnKeluar;

        [Header("Audio Toggle")]
        [SerializeField] private Button btnSound;
        [SerializeField] private Image imgSoundIcon;
        [SerializeField] private Sprite spriteSoundOn;
        [SerializeField] private Sprite spriteSoundOff;

        [Header("Info / Materi Modal")]
        [SerializeField] private Button btnInfo;
        [SerializeField] private GameObject infoModalPanel;
        [SerializeField] private Image imgBelajarCard;
        [SerializeField] private Sprite[] belajarCardSprites;
        [SerializeField] private Button btnPrevCard;
        [SerializeField] private Button btnNextCard;
        [SerializeField] private Button btnCloseInfo;

        private int _cardIndex = 0;

        private void Start()
        {
            if (btnBelajar != null) btnBelajar.onClick.AddListener(() => sceneLoader.LoadModeBelajar());
            if (btnMain != null) btnMain.onClick.AddListener(() => sceneLoader.LoadModeMain());
            if (btnMarkerless != null) btnMarkerless.onClick.AddListener(() => sceneLoader.LoadMarkerlessAR());
            if (btnVideoAR != null) btnVideoAR.onClick.AddListener(() => sceneLoader.LoadVideoAR());
            if (btnKeluar != null) btnKeluar.onClick.AddListener(() => sceneLoader.QuitApp());

            if (btnSound != null) btnSound.onClick.AddListener(OnToggleSound);
            if (btnInfo != null) btnInfo.onClick.AddListener(OpenInfoModal);
            if (btnCloseInfo != null) btnCloseInfo.onClick.AddListener(CloseInfoModal);
            if (btnPrevCard != null) btnPrevCard.onClick.AddListener(() => StepCard(-1));
            if (btnNextCard != null) btnNextCard.onClick.AddListener(() => StepCard(1));

            if (infoModalPanel != null) infoModalPanel.SetActive(false);
            RefreshSoundIcon();
        }

        private void OnToggleSound()
        {
            if (AudioFeedbackSynthesizer.Instance != null)
            {
                AudioFeedbackSynthesizer.Instance.ToggleMute();
                RefreshSoundIcon();
            }
        }

        private void RefreshSoundIcon()
        {
            if (imgSoundIcon == null) return;
            bool muted = AudioFeedbackSynthesizer.Instance != null && AudioFeedbackSynthesizer.Instance.IsMuted;
            imgSoundIcon.sprite = muted ? spriteSoundOff : spriteSoundOn;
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
