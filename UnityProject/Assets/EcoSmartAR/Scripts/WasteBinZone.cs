using System.Collections;
using UnityEngine;

namespace EcoSmartAR
{
    /// <summary>
    /// Attached to each of the 3 UNTIRTA 3D bins in Scene_03_ModeMain_MiniGame.
    /// Provides trigger detection, drop point at the bin mouth, and lid bounce animation.
    /// </summary>
    public class WasteBinZone : MonoBehaviour
    {
        public WasteCategory binCategory;
        public Transform dropTarget;
        public Transform lidTransform;

        private Vector3 _baseScale;
        private Coroutine _bounceRoutine;

        private void Awake()
        {
            _baseScale = transform.localScale;
        }

        public void SetHighlight(bool highlighted)
        {
            transform.localScale = highlighted ? _baseScale * 1.07f : _baseScale;
        }

        public void PlayCelebrateBounce()
        {
            if (_bounceRoutine != null) StopCoroutine(_bounceRoutine);
            _bounceRoutine = StartCoroutine(BounceRoutine());
        }

        private IEnumerator BounceRoutine()
        {
            Quaternion origLidRot = lidTransform != null ? lidTransform.localRotation : Quaternion.identity;
            float elapsed = 0f;
            const float dur = 0.42f;
            while (elapsed < dur)
            {
                elapsed += Time.deltaTime;
                float t = Mathf.Clamp01(elapsed / dur);
                float pulse = Mathf.Sin(t * Mathf.PI);
                transform.localScale = _baseScale * (1f + 0.10f * pulse);
                if (lidTransform != null)
                {
                    lidTransform.localRotation = origLidRot * Quaternion.Euler(-18f * pulse, 0f, 0f);
                }
                yield return null;
            }
            transform.localScale = _baseScale;
            if (lidTransform != null) lidTransform.localRotation = origLidRot;
        }
    }
}
