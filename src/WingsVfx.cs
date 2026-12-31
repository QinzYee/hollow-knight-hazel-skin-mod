using System;
using UnityEngine;

namespace HazelKnight
{
    internal sealed class WingsVfx : IDisposable
    {
        private static readonly int MainTex = Shader.PropertyToID("_MainTex");
        private readonly MaterialPropertyBlock original = new MaterialPropertyBlock();
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private Texture2D sourceAtlas;
        private Texture2D mintAtlas;
        private Renderer renderer;

        internal void Attach(GameObject wings)
        {
            if (wings == null) return;
            var target = wings.GetComponent<MeshRenderer>();
            if (target == null || target.sharedMaterial == null) return;
            var source = target.sharedMaterial.GetTexture(MainTex) as Texture2D;
            if (source == null) return;

            if (mintAtlas == null || sourceAtlas != source)
            {
                var recolored = RecolorAtlas(source);
                if (mintAtlas != null) UnityEngine.Object.Destroy(mintAtlas);
                sourceAtlas = source;
                mintAtlas = recolored;
            }

            // Only the hero's wing renderer uses the copy of the shared effects atlas.
            target.GetPropertyBlock(original);
            target.GetPropertyBlock(properties);
            properties.SetTexture(MainTex, mintAtlas);
            target.SetPropertyBlock(properties);
            renderer = target;
        }

        internal void Detach()
        {
            if (renderer != null)
            {
                renderer.GetPropertyBlock(properties);
                if (properties.GetTexture(MainTex) == mintAtlas)
                    renderer.SetPropertyBlock(original.isEmpty ? null : original);
            }
            renderer = null;
            properties.Clear();
            original.Clear();
        }

        internal static Color32 GreenEdge(Color32 color)
        {
            int blue = color.b - Math.Max(color.r, color.g);
            if (blue <= 2) return color;
            // The fringe should read as light from the white wings. Keep
            // their whites intact and make the green a small offset from grey.
            int light = (color.r + color.g + 2 * color.b) / 4;
            return new Color32((byte)(light - blue * 2 / 15), (byte)(light + blue / 3),
                (byte)(light + blue / 15), color.a);
        }

        internal static Texture2D RecolorAtlas(Texture2D source)
        {
#if HK_LEGACY
            bool srgb = UnityEngine.Experimental.Rendering.GraphicsFormatUtility.IsSRGBFormat(source.graphicsFormat);
#else
            bool srgb = source.isDataSRGB;
#endif
            var copy = new Texture2D(source.width, source.height, TextureFormat.RGBA32, false, !srgb)
            {
                name = "Hazel Monarch Wings",
                filterMode = source.filterMode,
                wrapMode = source.wrapMode
            };
            var previous = RenderTexture.active;
            bool previousSrgb = GL.sRGBWrite;
            RenderTexture buffer = null;
            try
            {
                // The game atlas is GPU-only. Read it once when binding the hero.
                buffer = RenderTexture.GetTemporary(source.width, source.height, 0, RenderTextureFormat.ARGB32,
                    srgb ? RenderTextureReadWrite.sRGB : RenderTextureReadWrite.Linear);
                GL.sRGBWrite = buffer.sRGB;
                Graphics.Blit(source, buffer);
                RenderTexture.active = buffer;
                copy.ReadPixels(new Rect(0, 0, source.width, source.height), 0, 0, false);
                var pixels = copy.GetPixels32();
#if WINGS86
                JumpWings.Recolor(pixels,source.width,source.height);
#else
                for (int i = 0; i < pixels.Length; i++)
                    pixels[i] = GreenEdge(pixels[i]);
#endif
                copy.SetPixels32(pixels);
                copy.Apply(false, true);
                return copy;
            }
            catch
            {
                UnityEngine.Object.Destroy(copy);
                throw;
            }
            finally
            {
                RenderTexture.active = previous;
                GL.sRGBWrite = previousSrgb;
                if (buffer != null) RenderTexture.ReleaseTemporary(buffer);
            }
        }

        public void Dispose()
        {
            Detach();
            if (mintAtlas != null) UnityEngine.Object.Destroy(mintAtlas);
            mintAtlas = null;
            sourceAtlas = null;
        }
    }
}
