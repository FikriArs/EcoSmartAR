using UnityEngine;

namespace EcoSmartAR
{
    /// <summary>
    /// Tutorial #2: Rotates 3D AR models smoothly and supports interactive horizontal drag spin.
    /// </summary>
    public class RotateObjectAR : MonoBehaviour
    {
        public static bool GlobalAutoRotate = true;

        [SerializeField] private float rotateSpeed = 42f;
        [SerializeField] private float dragSensitivity = 0.45f;

        private float _lastPointerX;
        private bool _dragging;

        private void Update()
        {
            if (GlobalAutoRotate && !_dragging)
            {
                transform.Rotate(Vector3.up, rotateSpeed * Time.deltaTime, Space.Self);
            }

            HandleTouchOrMouseDrag();
        }

        private void HandleTouchOrMouseDrag()
        {
            if (Input.touchCount == 1)
            {
                Touch t = Input.GetTouch(0);
                if (t.phase == TouchPhase.Began)
                {
                    _dragging = true;
                    _lastPointerX = t.position.x;
                }
                else if (t.phase == TouchPhase.Moved && _dragging)
                {
                    float dx = t.position.x - _lastPointerX;
                    transform.Rotate(Vector3.up, -dx * dragSensitivity, Space.Self);
                    _lastPointerX = t.position.x;
                }
                else if (t.phase == TouchPhase.Ended || t.phase == TouchPhase.Canceled)
                {
                    _dragging = false;
                }
                return;
            }

            if (Input.GetMouseButtonDown(0))
            {
                _dragging = true;
                _lastPointerX = Input.mousePosition.x;
            }
            else if (Input.GetMouseButton(0) && _dragging)
            {
                float dx = Input.mousePosition.x - _lastPointerX;
                transform.Rotate(Vector3.up, -dx * dragSensitivity, Space.Self);
                _lastPointerX = Input.mousePosition.x;
            }
            else if (Input.GetMouseButtonUp(0))
            {
                _dragging = false;
            }
        }
    }
}
