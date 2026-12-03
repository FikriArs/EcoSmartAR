using UnityEngine;

namespace EcoSmartAR
{
    /// <summary>
    /// Attach to each Vuforia ImageTarget in Scene_02_ModeBelajar_ScanAR.
    /// Automatically subscribes to DefaultObserverEventHandler OnTargetFound / OnTargetLost.
    /// </summary>
    public class EcoSmartMarkerTarget : MonoBehaviour
    {
        public string namaObjek;
        public WasteCategory kategoriTong;
        [TextArea(2, 4)] public string deskripsiEdukasi;

        private DefaultObserverEventHandler _observerHandler;

        private void Awake()
        {
            _observerHandler = GetComponent<DefaultObserverEventHandler>();
        }

        private void OnEnable()
        {
            if (_observerHandler != null)
            {
                _observerHandler.OnTargetFound.AddListener(HandleFound);
                _observerHandler.OnTargetLost.AddListener(HandleLost);
            }
        }

        private void OnDisable()
        {
            if (_observerHandler != null)
            {
                _observerHandler.OnTargetFound.RemoveListener(HandleFound);
                _observerHandler.OnTargetLost.RemoveListener(HandleLost);
            }
        }

        public void HandleFound()
        {
            ScanARUIController.Instance?.OnMarkerFound(this);
        }

        public void HandleLost()
        {
            ScanARUIController.Instance?.OnMarkerLost(this);
        }
    }
}
