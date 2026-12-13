using System;
using System.IO;
using UnityEngine;

namespace HazelKnight
{
    internal sealed class UnnFocusBubble : IDisposable
    {
        private const float Duration = 1.24f;
        private readonly Texture2D texture;
        private readonly Sprite sprite;
        private SpriteRenderer renderer;
        private bool shown;
        private float age;
        private string lastBurstClip;
        private int lastBurstFrame;

        internal UnnFocusBubble(string directory)
        {
            texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            try
            {
                var path = Path.Combine(directory, "HazelUnnBubble.png");
                if (!ImageConversion.LoadImage(texture, File.ReadAllBytes(path), true))
                    throw new InvalidDataException("Could not load HazelUnnBubble.png.");

                texture.wrapMode = TextureWrapMode.Clamp;
                texture.filterMode = FilterMode.Bilinear;
                sprite = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height),
                    new Vector2(.22f, .06f), 124f, 0, SpriteMeshType.FullRect, Vector4.zero, false);
            }
            catch
            {
                UnityEngine.Object.Destroy(texture);
                throw;
            }
        }

        internal void Update(MeshRenderer source, string clip, int frame, float opacity)
        {
            // Slug Down's last frames lead into the native focus loop.
            if (!clip.StartsWith("Slug ", StringComparison.Ordinal) ||
                clip == "Slug Up" || (clip == "Slug Down" && frame < 3))
            {
                Reset();
                return;
            }

            // Only the first three frames are the heal pulse. The animation
            // can loop its idle tail or restart for the next heal while held.
            bool burst = clip.StartsWith("Slug Burst", StringComparison.Ordinal);
            bool newPulse = burst && frame < 3 &&
                (clip != lastBurstClip || frame < lastBurstFrame);
            lastBurstClip = burst ? clip : null;
            lastBurstFrame = frame;
            if (!shown || newPulse)
            {
                shown = true;
                age = 0f;
            }
            age += Time.deltaTime;
            if (age >= Duration)
            {
                if (renderer != null) renderer.enabled = false;
                return;
            }

            if (renderer == null)
            {
                var node = new GameObject("Hazel Unn focus bubble");
                node.transform.SetParent(source.transform, false);
                renderer = node.AddComponent<SpriteRenderer>();
                renderer.sprite = sprite;
            }

            // Counter the mirrored knight transform so the text remains legible.
            bool mirrored = source.transform.TransformVector(Vector3.right).x < 0f;
            float pop = Mathf.SmoothStep(.77f, 1f, Mathf.Clamp01(age / .13f));
            float alpha = Mathf.Clamp01(age / .065f) * Mathf.Clamp01((Duration - age) / .24f);
            renderer.flipX = mirrored;
            renderer.transform.localPosition = new Vector3(mirrored ? -.13f : .13f,
                .02f + .09f * age / Duration, -.01f);
            renderer.transform.localScale = new Vector3(pop, pop, 1f);
            renderer.sortingLayerID = source.sortingLayerID;
            renderer.sortingOrder = Mathf.Min(source.sortingOrder + 1, 32767);
            renderer.gameObject.layer = source.gameObject.layer;
            renderer.color = new Color(1f, 1f, 1f, opacity * alpha);
            renderer.enabled = true;
        }

        internal void Reset()
        {
            shown = false;
            age = 0f;
            lastBurstClip = null;
            lastBurstFrame = 0;
            if (renderer != null) renderer.enabled = false;
        }

        internal void Detach()
        {
            Reset();
            if (renderer != null) UnityEngine.Object.Destroy(renderer.gameObject);
            renderer = null;
        }

        public void Dispose()
        {
            Detach();
            if (sprite != null) UnityEngine.Object.Destroy(sprite);
            if (texture != null) UnityEngine.Object.Destroy(texture);
        }
    }
}
