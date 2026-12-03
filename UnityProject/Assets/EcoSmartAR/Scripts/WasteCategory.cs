using System;
using UnityEngine;

namespace EcoSmartAR
{
    /// <summary>
    /// Three waste sorting categories used across FT UNTIRTA campus bins.
    /// </summary>
    public enum WasteCategory
    {
        Organik = 0,
        Anorganik = 1,
        B3 = 2
    }

    [Serializable]
    public class TrashItemDefinition
    {
        public string targetName;
        public string displayName;
        public WasteCategory category;
        [TextArea(2, 4)] public string shortFact;
        [TextArea(2, 4)] public string wrongExplanation;
        public GameObject modelPrefab;
    }

    public static class WasteCategoryHelper
    {
        public static string GetBinLabel(WasteCategory category)
        {
            switch (category)
            {
                case WasteCategory.Organik:
                    return "Tong Hijau (Organik)";
                case WasteCategory.Anorganik:
                    return "Tong Kuning (Anorganik)";
                case WasteCategory.B3:
                    return "Tong Merah (B3)";
                default:
                    return "Tong Sampah";
            }
        }
    }
}
