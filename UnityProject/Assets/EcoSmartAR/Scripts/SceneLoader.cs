using UnityEngine;
using UnityEngine.SceneManagement;

namespace EcoSmartAR
{
    /// <summary>
    /// Centralized scene navigation helpers for EcoSmartAR.
    /// </summary>
    public class SceneLoader : MonoBehaviour
    {
        public const string SceneMainMenu = "Scene_01_MainMenu";
        public const string SceneModeBelajar = "Scene_02_ModeBelajar_ScanAR";
        public const string SceneModeMain = "Scene_03_ModeMain_MiniGame";
        public const string SceneMarkerless = "Scene_04_Markerless_GroundPlane";
        public const string SceneVideoAR = "Scene_05_VideoAR";

        public void LoadMainMenu()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            SceneManager.LoadScene(SceneMainMenu);
        }

        public void LoadModeBelajar()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            SceneManager.LoadScene(SceneModeBelajar);
        }

        public void LoadModeMain()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            SceneManager.LoadScene(SceneModeMain);
        }

        public void LoadMarkerlessAR()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            SceneManager.LoadScene(SceneMarkerless);
        }

        public void LoadVideoAR()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            SceneManager.LoadScene(SceneVideoAR);
        }

        public void QuitApp()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
