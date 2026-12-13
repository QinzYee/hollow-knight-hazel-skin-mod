using System;
using System.Collections.Generic;
using System.IO;
using HarmonyLib;
using UnityEngine;

namespace HazelKnight
{
    internal sealed class ScreamVfx : IDisposable
    {
        private const string PatchId = "hazel.knight.skin.scream";
        private static readonly int MainTex = Shader.PropertyToID("_MainTex");
        private static ScreamVfx active;
        private readonly Harmony harmony = new Harmony(PatchId);
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private readonly Dictionary<Renderer, MaterialPropertyBlock> originalBlocks =
            new Dictionary<Renderer, MaterialPropertyBlock>();
        private readonly Texture2D atlas, shriekAtlas;

        internal ScreamVfx(string directory)
        {
            try
            {
                atlas = Load(directory, "GreenJellyScream.png");
                shriekAtlas = Load(directory, "HazelShriek.png");
                harmony.Patch(AccessTools.DeclaredMethod(typeof(tk2dSprite), "UpdateMaterial"),
                    postfix: new HarmonyMethod(AccessTools.DeclaredMethod(typeof(ScreamVfx), "AfterMaterial")));
                active = this;
            }
            catch
            {
                Dispose();
                throw;
            }
        }

        private static Texture2D Load(string directory, string fileName)
        {
            byte[] contents = File.ReadAllBytes(Path.Combine(directory, fileName));
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = fileName };
            if (!ImageConversion.LoadImage(texture, contents, true) || texture.width != 2048 || texture.height != 2048)
            {
                UnityEngine.Object.Destroy(texture);
                throw new InvalidDataException("Invalid " + fileName);
            }
            texture.wrapMode = TextureWrapMode.Clamp;
            texture.filterMode = FilterMode.Bilinear;
            return texture;
        }

        private static void AfterMaterial(tk2dSprite __instance)
        {
            if (active == null) return;
            // Player effects have their own named renderers. Hollow Shade's
            // scream uses a different renderer and sprite collection.
            string name = __instance.gameObject.name;
            string prefix;
            bool upgraded = false;
            switch (name)
            {
                case "Scr Heads": case "Scr Heads(Clone)": prefix = "scream_effect"; break;
                case "Scr Base": case "Scr Base(Clone)": prefix = "power_blast"; break;
                case "Scr Heads 2": case "Scr Heads 2(Clone)": prefix = "scream_blast_level_02"; upgraded = true; break;
                case "Scr Base 2": case "Scr Base 2(Clone)": prefix = "scream_ground_blast_lvl_02"; upgraded = true; break;
                default: return;
            }
            var renderer = __instance.GetComponent<Renderer>();
            if (renderer == null) return;
            var definition = __instance.CurrentSprite;
            if (__instance.Collection != null &&
                __instance.Collection.spriteCollectionName == (upgraded ? "Spell Effects Neutral" : "Spell Effects 2") &&
                definition != null && definition.name != null &&
                definition.name.StartsWith(prefix, StringComparison.Ordinal))
                active.SetTexture(renderer, upgraded ? active.shriekAtlas : active.atlas);
            else
                active.RestoreTexture(renderer);
        }

        private void SetTexture(Renderer renderer, Texture2D texture)
        {
            renderer.GetPropertyBlock(properties);
            if (properties.GetTexture(MainTex) == texture) return;
            if (!originalBlocks.ContainsKey(renderer))
            {
                var original = new MaterialPropertyBlock();
                renderer.GetPropertyBlock(original);
                originalBlocks.Add(renderer, original);
            }
            properties.SetTexture(MainTex, texture);
            renderer.SetPropertyBlock(properties);
        }

        private void RestoreTexture(Renderer renderer)
        {
            MaterialPropertyBlock original;
            if (renderer == null || !originalBlocks.TryGetValue(renderer, out original)) return;
            renderer.GetPropertyBlock(properties);
            var texture = properties.GetTexture(MainTex);
            if (texture == atlas || texture == shriekAtlas)
                renderer.SetPropertyBlock(original.isEmpty ? null : original);
        }

        public void Dispose()
        {
            if (active == this) active = null;
            harmony.UnpatchSelf();
            foreach (var renderer in originalBlocks.Keys) RestoreTexture(renderer);
            originalBlocks.Clear();
            if (atlas != null) UnityEngine.Object.Destroy(atlas);
            if (shriekAtlas != null) UnityEngine.Object.Destroy(shriekAtlas);
        }
    }
}
