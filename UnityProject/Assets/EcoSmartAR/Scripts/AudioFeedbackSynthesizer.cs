using UnityEngine;

namespace EcoSmartAR
{
    /// <summary>
    /// Procedurally generates clean UI & feedback sound effects (no external audio files required).
    /// </summary>
    [RequireComponent(typeof(AudioSource))]
    public class AudioFeedbackSynthesizer : MonoBehaviour
    {
        public static AudioFeedbackSynthesizer Instance { get; private set; }

        private const string MutePrefKey = "EcoSmartAR_Muted";
        private AudioSource _source;
        private AudioClip _clickClip;
        private AudioClip _correctClip;
        private AudioClip _wrongClip;
        private AudioClip _winClip;

        public bool IsMuted { get; private set; }

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }

            Instance = this;
            DontDestroyOnLoad(gameObject);

            _source = GetComponent<AudioSource>();
            _source.playOnAwake = false;
            IsMuted = PlayerPrefs.GetInt(MutePrefKey, 0) == 1;
            _source.mute = IsMuted;

            BuildClips();
        }

        private void BuildClips()
        {
            _clickClip = CreateToneClip("Click", new[] { 660f }, 0.06f, 0.25f);
            _correctClip = CreateToneClip("Correct", new[] { 523.25f, 659.25f, 783.99f }, 0.11f, 0.30f);
            _wrongClip = CreateToneClip("Wrong", new[] { 240f, 185f }, 0.16f, 0.30f);
            _winClip = CreateToneClip("Win", new[] { 523.25f, 659.25f, 783.99f, 1046.50f }, 0.13f, 0.32f);
        }

        private static AudioClip CreateToneClip(string name, float[] freqs, float noteDuration, float volume)
        {
            const int sampleRate = 22050;
            int samplesPerNote = Mathf.Max(1, Mathf.RoundToInt(sampleRate * noteDuration));
            int totalSamples = samplesPerNote * freqs.Length;
            float[] data = new float[totalSamples];

            for (int n = 0; n < freqs.Length; n++)
            {
                float f = freqs[n];
                int offset = n * samplesPerNote;
                for (int i = 0; i < samplesPerNote; i++)
                {
                    float t = (float)i / sampleRate;
                    float env = Mathf.Sin(Mathf.PI * ((float)i / samplesPerNote));
                    data[offset + i] = Mathf.Sin(2f * Mathf.PI * f * t) * env * volume;
                }
            }

            AudioClip clip = AudioClip.Create(name, totalSamples, 1, sampleRate, false);
            clip.SetData(data, 0);
            return clip;
        }

        public void PlayClick() => Play(_clickClip);
        public void PlayCorrect() => Play(_correctClip);
        public void PlayWrong() => Play(_wrongClip);
        public void PlayWin() => Play(_winClip);

        private void Play(AudioClip clip)
        {
            if (IsMuted || clip == null || _source == null) return;
            _source.PlayOneShot(clip);
        }

        public bool ToggleMute()
        {
            IsMuted = !IsMuted;
            if (_source != null) _source.mute = IsMuted;
            PlayerPrefs.SetInt(MutePrefKey, IsMuted ? 1 : 0);
            PlayerPrefs.Save();
            if (!IsMuted) PlayClick();
            return IsMuted;
        }
    }
}
