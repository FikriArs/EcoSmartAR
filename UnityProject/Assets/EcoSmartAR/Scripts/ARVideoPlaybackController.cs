using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Video;
using Image = UnityEngine.UI.Image;

namespace EcoSmartAR
{
    /// <summary>
    /// Task 3 - Video AR on Image Target:
    /// Auto-plays the EcoSmartAR educational video on a Quad over Arena_3Bins when detected,
    /// pauses when marker is lost, and provides Play/Pause, Restart, and Mute controls.
    /// </summary>
    public class ARVideoPlaybackController : MonoBehaviour
    {
        [Header("Vuforia Marker & Video")]
        [SerializeField] private DefaultObserverEventHandler markerObserver;
        [SerializeField] private VideoPlayer videoPlayer;
        [SerializeField] private AudioSource videoAudio;

        [Header("HUD Elements")]
        [SerializeField] private SceneLoader sceneLoader;
        [SerializeField] private Button btnBack;
        [SerializeField] private GameObject panelMarkerLost;
        [SerializeField] private GameObject hudScanReticle;
        [SerializeField] private GameObject panelVideoControls;
        [SerializeField] private Text txtVideoTitle;
        [SerializeField] private Button btnPlayPause;
        [SerializeField] private Text txtPlayPauseLabel;
        [SerializeField] private Button btnRestart;
        [SerializeField] private Button btnMute;
        [SerializeField] private Image imgMuteIcon;
        [SerializeField] private Sprite spriteSoundOn;
        [SerializeField] private Sprite spriteSoundOff;

        private bool _userPaused = false;
        private bool _isMuted = false;

        private void OnEnable()
        {
            if (markerObserver != null)
            {
                markerObserver.OnTargetFound.AddListener(OnMarkerFound);
                markerObserver.OnTargetLost.AddListener(OnMarkerLost);
            }
        }

        private void OnDisable()
        {
            if (markerObserver != null)
            {
                markerObserver.OnTargetFound.RemoveListener(OnMarkerFound);
                markerObserver.OnTargetLost.RemoveListener(OnMarkerLost);
            }
        }

        private void Start()
        {
            if (btnBack != null) btnBack.onClick.AddListener(() => sceneLoader.LoadMainMenu());
            if (btnPlayPause != null) btnPlayPause.onClick.AddListener(TogglePlayPause);
            if (btnRestart != null) btnRestart.onClick.AddListener(RestartVideo);
            if (btnMute != null) btnMute.onClick.AddListener(ToggleMute);

            _isMuted = AudioFeedbackSynthesizer.Instance != null && AudioFeedbackSynthesizer.Instance.IsMuted;
            ApplyMute();

            if (videoPlayer != null)
            {
                videoPlayer.Stop();
            }

            ShowMarkerLostUI(true);
            RefreshPlayPauseText();
        }

        private void OnMarkerFound()
        {
            ShowMarkerLostUI(false);
            if (videoPlayer != null && !_userPaused)
            {
                videoPlayer.Play();
            }
            RefreshPlayPauseText();
        }

        private void OnMarkerLost()
        {
            ShowMarkerLostUI(true);
            if (videoPlayer != null && videoPlayer.isPlaying)
            {
                videoPlayer.Pause();
            }
            RefreshPlayPauseText();
        }

        private void TogglePlayPause()
        {
            if (videoPlayer == null) return;
            AudioFeedbackSynthesizer.Instance?.PlayClick();

            if (videoPlayer.isPlaying)
            {
                _userPaused = true;
                videoPlayer.Pause();
            }
            else
            {
                _userPaused = false;
                videoPlayer.Play();
            }
            RefreshPlayPauseText();
        }

        private void RestartVideo()
        {
            if (videoPlayer == null) return;
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            _userPaused = false;
            videoPlayer.time = 0.0;
            videoPlayer.Play();
            RefreshPlayPauseText();
        }

        private void ToggleMute()
        {
            _isMuted = !_isMuted;
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            ApplyMute();
        }

        private void ApplyMute()
        {
            if (videoAudio != null) videoAudio.mute = _isMuted;
            if (imgMuteIcon != null) imgMuteIcon.sprite = _isMuted ? spriteSoundOff : spriteSoundOn;
        }

        private void ShowMarkerLostUI(bool lost)
        {
            if (panelMarkerLost != null) panelMarkerLost.SetActive(lost);
            if (hudScanReticle != null) hudScanReticle.SetActive(lost);
            if (panelVideoControls != null) panelVideoControls.SetActive(!lost);
            if (!lost && txtVideoTitle != null)
            {
                txtVideoTitle.text = "VIDEO EDUKASI: PEMILAHAN SAMPAH FT UNTIRTA";
            }
        }

        private void RefreshPlayPauseText()
        {
            if (txtPlayPauseLabel == null || videoPlayer == null) return;
            txtPlayPauseLabel.text = videoPlayer.isPlaying ? "JEDA" : "PUTAR";
        }
    }
}
