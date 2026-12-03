using UnityEngine;

namespace EcoSmartAR
{
    /// <summary>
    /// Allows touching/dragging the active 3D trash item toward one of the 3 UNTIRTA bins.
    /// </summary>
    public class DraggableTrashItem : MonoBehaviour
    {
        private MiniGameManager _manager;
        private Camera _arCam;
        private Vector3 _startLocalPos;
        private bool _isDragging;
        private bool _isLocked;
        private float _dragDistance;
        private WasteBinZone _hoveredBin;

        public void Init(MiniGameManager manager, Camera arCam)
        {
            _manager = manager;
            _arCam = arCam != null ? arCam : Camera.main;
            _startLocalPos = transform.localPosition;
            _isLocked = false;
        }

        public void LockInteraction()
        {
            _isLocked = true;
            _isDragging = false;
            ClearHover();
        }

        public void ResetToSpawn()
        {
            _isLocked = false;
            _isDragging = false;
            transform.localPosition = _startLocalPos;
            ClearHover();
        }

        private void Update()
        {
            if (_isLocked || _manager == null) return;

            if (!_isDragging)
            {
                transform.Rotate(Vector3.up, 35f * Time.deltaTime, Space.Self);
            }

            if (Input.GetMouseButtonDown(0))
            {
                TryBeginDrag(Input.mousePosition);
            }
            else if (Input.GetMouseButton(0) && _isDragging)
            {
                ContinueDrag(Input.mousePosition);
            }
            else if (Input.GetMouseButtonUp(0) && _isDragging)
            {
                EndDrag();
            }
        }

        private void TryBeginDrag(Vector2 screenPos)
        {
            if (_arCam == null) return;
            Ray ray = _arCam.ScreenPointToRay(screenPos);
            if (Physics.Raycast(ray, out RaycastHit hit, 10f))
            {
                if (hit.transform == transform || hit.transform.IsChildOf(transform))
                {
                    _isDragging = true;
                    _dragDistance = Vector3.Distance(_arCam.transform.position, transform.position);
                }
            }
        }

        private void ContinueDrag(Vector2 screenPos)
        {
            if (_arCam == null) return;
            Ray ray = _arCam.ScreenPointToRay(screenPos);
            transform.position = ray.GetPoint(_dragDistance);
            UpdateHoveredBin(screenPos);
        }

        private void UpdateHoveredBin(Vector2 screenPos)
        {
            WasteBinZone best = FindBinAtPointer(screenPos);
            if (best != _hoveredBin)
            {
                ClearHover();
                _hoveredBin = best;
                if (_hoveredBin != null) _hoveredBin.SetHighlight(true);
            }
        }

        private WasteBinZone FindBinAtPointer(Vector2 screenPos)
        {
            if (_arCam != null)
            {
                Ray ray = _arCam.ScreenPointToRay(screenPos);
                RaycastHit[] hits = Physics.RaycastAll(ray, 10f);
                foreach (RaycastHit h in hits)
                {
                    WasteBinZone zone = h.collider.GetComponentInParent<WasteBinZone>();
                    if (zone != null) return zone;
                }
            }

            // Fallback: nearest bin within 0.045 world units (4.5 cm in AR space)
            WasteBinZone[] allZones = FindObjectsOfType<WasteBinZone>();
            WasteBinZone closest = null;
            float minDist = 0.055f;
            foreach (WasteBinZone z in allZones)
            {
                Vector3 targetPos = z.dropTarget != null ? z.dropTarget.position : z.transform.position;
                float d = Vector3.Distance(transform.position, targetPos);
                if (d < minDist)
                {
                    minDist = d;
                    closest = z;
                }
            }
            return closest;
        }

        private void EndDrag()
        {
            _isDragging = false;
            WasteBinZone chosen = _hoveredBin != null ? _hoveredBin : FindBinAtPointer(Input.mousePosition);
            ClearHover();

            if (chosen != null)
            {
                _manager.SubmitAnswer(chosen);
            }
            else
            {
                transform.localPosition = _startLocalPos;
            }
        }

        private void ClearHover()
        {
            if (_hoveredBin != null)
            {
                _hoveredBin.SetHighlight(false);
                _hoveredBin = null;
            }
        }
    }
}
