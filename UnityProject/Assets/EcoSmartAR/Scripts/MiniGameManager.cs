using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace EcoSmartAR
{
    /// <summary>
    /// Controls Scene_03_ModeMain_MiniGame:
    /// Spawns trash items one-by-one over Arena_3Bins, validates drag or tap throws into the 3 UNTIRTA bins,
    /// plays audio/animations, displays facts/explanations, and shows final score + stars.
    /// </summary>
    public class MiniGameManager : MonoBehaviour
    {
        [Header("AR Arena References")]
        [SerializeField] private Camera arCamera;
        [SerializeField] private DefaultObserverEventHandler arenaObserver;
        [SerializeField] private Transform trashSpawnPoint;
        [SerializeField] private WasteBinZone binOrganik;
        [SerializeField] private WasteBinZone binAnorganik;
        [SerializeField] private WasteBinZone binB3;

        [Header("Round Configuration")]
        [SerializeField] private int itemsPerRound = 6;
        [SerializeField] private float trashSpawnScale = 0.42f;
        [SerializeField] private TrashItemDefinition[] itemPool;

        [Header("HUD Elements")]
        [SerializeField] private SceneLoader sceneLoader;
        [SerializeField] private Button btnHome;
        [SerializeField] private Text txtHudScore;
        [SerializeField] private Text txtCurrentItem;
        [SerializeField] private GameObject panelMarkerLost;
        [SerializeField] private GameObject hudScanReticle;
        [SerializeField] private GameObject quickThrowBar;
        [SerializeField] private Button btnThrowOrganik;
        [SerializeField] private Button btnThrowAnorganik;
        [SerializeField] private Button btnThrowB3;

        [Header("Feedback Popups")]
        [SerializeField] private GameObject popupBenar;
        [SerializeField] private Text txtBenarFakta;
        [SerializeField] private GameObject popupSalah;
        [SerializeField] private Text txtSalahPenjelasan;

        [Header("Final Score Modal")]
        [SerializeField] private GameObject popupSkorAkhir;
        [SerializeField] private Text txtSkorAkhirValue;
        [SerializeField] private Image[] starImages;
        [SerializeField] private Sprite spriteStarGold;
        [SerializeField] private Sprite spriteStarEmpty;
        [SerializeField] private Button btnUlangi;
        [SerializeField] private Button btnMenuUtama;

        private readonly List<TrashItemDefinition> _roundQueue = new List<TrashItemDefinition>();
        private int _currentIdx = 0;
        private int _score = 0;
        private int _correctCount = 0;
        private bool _arenaVisible = false;
        private bool _roundStarted = false;
        private bool _isTransitioning = false;
        private GameObject _activeItemObj;
        private DraggableTrashItem _activeDraggable;

        private void OnEnable()
        {
            if (arenaObserver != null)
            {
                arenaObserver.OnTargetFound.AddListener(OnArenaFound);
                arenaObserver.OnTargetLost.AddListener(OnArenaLost);
            }
        }

        private void OnDisable()
        {
            if (arenaObserver != null)
            {
                arenaObserver.OnTargetFound.RemoveListener(OnArenaFound);
                arenaObserver.OnTargetLost.RemoveListener(OnArenaLost);
            }
        }

        private void Start()
        {
            if (btnHome != null) btnHome.onClick.AddListener(() => sceneLoader.LoadMainMenu());
            if (btnUlangi != null) btnUlangi.onClick.AddListener(RestartGame);
            if (btnMenuUtama != null) btnMenuUtama.onClick.AddListener(() => sceneLoader.LoadMainMenu());

            if (btnThrowOrganik != null) btnThrowOrganik.onClick.AddListener(() => SubmitAnswer(binOrganik));
            if (btnThrowAnorganik != null) btnThrowAnorganik.onClick.AddListener(() => SubmitAnswer(binAnorganik));
            if (btnThrowB3 != null) btnThrowB3.onClick.AddListener(() => SubmitAnswer(binB3));

            HideAllPopups();
            SetArenaVisibleUI(false);
        }

        private void OnArenaFound()
        {
            _arenaVisible = true;
            SetArenaVisibleUI(true);
            if (!_roundStarted)
            {
                StartNewRound();
            }
        }

        private void OnArenaLost()
        {
            _arenaVisible = false;
            SetArenaVisibleUI(false);
        }

        private void SetArenaVisibleUI(bool visible)
        {
            if (panelMarkerLost != null) panelMarkerLost.SetActive(!visible);
            if (hudScanReticle != null) hudScanReticle.SetActive(!visible);
            if (quickThrowBar != null) quickThrowBar.SetActive(visible && _roundStarted && (popupSkorAkhir == null || !popupSkorAkhir.activeSelf));
        }

        public void RestartGame()
        {
            AudioFeedbackSynthesizer.Instance?.PlayClick();
            StartNewRound();
        }

        private void StartNewRound()
        {
            StopAllCoroutines();
            ClearActiveItem();
            HideAllPopups();

            _score = 0;
            _correctCount = 0;
            _currentIdx = 0;
            _isTransitioning = false;
            _roundStarted = true;

            _roundQueue.Clear();
            if (itemPool != null && itemPool.Length > 0)
            {
                List<TrashItemDefinition> shuffled = new List<TrashItemDefinition>(itemPool);
                for (int i = shuffled.Count - 1; i > 0; i--)
                {
                    int j = Random.Range(0, i + 1);
                    TrashItemDefinition tmp = shuffled[i];
                    shuffled[i] = shuffled[j];
                    shuffled[j] = tmp;
                }
                int count = Mathf.Min(itemsPerRound, shuffled.Count);
                for (int i = 0; i < count; i++) _roundQueue.Add(shuffled[i]);
            }

            SetArenaVisibleUI(_arenaVisible);
            SpawnCurrentItem();
        }

        private void SpawnCurrentItem()
        {
            ClearActiveItem();
            UpdateHudText();

            if (_currentIdx >= _roundQueue.Count)
            {
                FinishRound();
                return;
            }

            TrashItemDefinition def = _roundQueue[_currentIdx];
            if (txtCurrentItem != null)
            {
                txtCurrentItem.text = "Pilah Item: " + def.displayName;
            }

            if (def.modelPrefab != null && trashSpawnPoint != null)
            {
                _activeItemObj = Instantiate(def.modelPrefab, trashSpawnPoint);
                _activeItemObj.transform.localPosition = Vector3.zero;
                _activeItemObj.transform.localRotation = Quaternion.identity;
                _activeItemObj.transform.localScale = Vector3.one * trashSpawnScale;

                if (_activeItemObj.GetComponentInChildren<Collider>() == null)
                {
                    BoxCollider bc = _activeItemObj.AddComponent<BoxCollider>();
                    bc.size = new Vector3(0.14f, 0.18f, 0.14f);
                    bc.center = new Vector3(0f, 0.08f, 0f);
                }

                _activeDraggable = _activeItemObj.AddComponent<DraggableTrashItem>();
                _activeDraggable.Init(this, arCamera);
            }
        }

        public void SubmitAnswer(WasteBinZone chosenBin)
        {
            if (_isTransitioning || chosenBin == null || _currentIdx >= _roundQueue.Count) return;
            StartCoroutine(ValidateAndAnimateRoutine(chosenBin));
        }

        private IEnumerator ValidateAndAnimateRoutine(WasteBinZone chosenBin)
        {
            _isTransitioning = true;
            if (_activeDraggable != null) _activeDraggable.LockInteraction();

            TrashItemDefinition def = _roundQueue[_currentIdx];
            bool isCorrect = chosenBin.binCategory == def.category;

            if (isCorrect)
            {
                AudioFeedbackSynthesizer.Instance?.PlayCorrect();
                _score += 10;
                _correctCount++;
                UpdateHudText();

                // Arc item cleanly into the chosen bin's mouth
                if (_activeItemObj != null)
                {
                    Vector3 startPos = _activeItemObj.transform.position;
                    Vector3 endPos = chosenBin.dropTarget != null ? chosenBin.dropTarget.position : chosenBin.transform.position;
                    Vector3 startScale = _activeItemObj.transform.localScale;
                    float elapsed = 0f;
                    const float dur = 0.42f;
                    while (elapsed < dur)
                    {
                        elapsed += Time.deltaTime;
                        float t = Mathf.Clamp01(elapsed / dur);
                        Vector3 pos = Vector3.Lerp(startPos, endPos, t);
                        pos.y += Mathf.Sin(t * Mathf.PI) * 0.06f;
                        _activeItemObj.transform.position = pos;
                        _activeItemObj.transform.localScale = Vector3.Lerp(startScale, startScale * 0.25f, t);
                        yield return null;
                    }
                }

                chosenBin.PlayCelebrateBounce();
                ClearActiveItem();

                if (popupBenar != null) popupBenar.SetActive(true);
                if (txtBenarFakta != null) txtBenarFakta.text = def.shortFact;
                yield return new WaitForSeconds(1.85f);
                if (popupBenar != null) popupBenar.SetActive(false);

                _currentIdx++;
                _isTransitioning = false;
                SpawnCurrentItem();
            }
            else
            {
                AudioFeedbackSynthesizer.Instance?.PlayWrong();
                if (popupSalah != null) popupSalah.SetActive(true);
                if (txtSalahPenjelasan != null) txtSalahPenjelasan.text = def.wrongExplanation;

                yield return new WaitForSeconds(2.10f);
                if (popupSalah != null) popupSalah.SetActive(false);

                if (_activeDraggable != null) _activeDraggable.ResetToSpawn();
                _isTransitioning = false;
            }
        }

        private void FinishRound()
        {
            ClearActiveItem();
            if (quickThrowBar != null) quickThrowBar.SetActive(false);
            if (txtCurrentItem != null) txtCurrentItem.text = "Selesai!";

            AudioFeedbackSynthesizer.Instance?.PlayWin();
            if (popupSkorAkhir != null) popupSkorAkhir.SetActive(true);

            int maxScore = Mathf.Max(10, _roundQueue.Count * 10);
            if (txtSkorAkhirValue != null)
            {
                txtSkorAkhirValue.text = $"SKOR AKHIR: {_score} / {maxScore}\nBenar {_correctCount} dari {_roundQueue.Count} item";
            }

            float ratio = (float)_score / maxScore;
            int stars = ratio >= 0.85f ? 3 : (ratio >= 0.5f ? 2 : 1);
            if (starImages != null)
            {
                for (int i = 0; i < starImages.Length; i++)
                {
                    if (starImages[i] != null)
                    {
                        starImages[i].sprite = (i < stars) ? spriteStarGold : spriteStarEmpty;
                    }
                }
            }
        }

        private void UpdateHudText()
        {
            if (txtHudScore != null)
            {
                int dispItem = Mathf.Min(_currentIdx + 1, Mathf.Max(1, _roundQueue.Count));
                txtHudScore.text = $"SKOR: {_score}  |  ITEM {dispItem}/{_roundQueue.Count}";
            }
        }

        private void ClearActiveItem()
        {
            if (_activeItemObj != null)
            {
                Destroy(_activeItemObj);
                _activeItemObj = null;
                _activeDraggable = null;
            }
        }

        private void HideAllPopups()
        {
            if (popupBenar != null) popupBenar.SetActive(false);
            if (popupSalah != null) popupSalah.SetActive(false);
            if (popupSkorAkhir != null) popupSkorAkhir.SetActive(false);
        }
    }
}
