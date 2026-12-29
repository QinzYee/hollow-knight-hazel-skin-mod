using System;
using System.Collections.Generic;
using System.IO;
using HarmonyLib;
using UnityEngine;

namespace HazelKnight
{
    internal sealed class QuakeVfx : IDisposable
    {
        private static readonly int MainTex = Shader.PropertyToID("_MainTex");
        private static QuakeVfx active;
        private readonly Harmony harmony = new Harmony("hazel.knight.skin.quake");
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private readonly Dictionary<Renderer, MaterialPropertyBlock> originals =
            new Dictionary<Renderer, MaterialPropertyBlock>();
        private readonly List<Renderer> destroyed = new List<Renderer>();
        private Texture2D mintAtlas, neutralAtlas, shadowAtlas;

        private readonly Func<string, bool> preserve;
        internal QuakeVfx(string directory, Func<string, bool> preserve = null)
        {
            try
            {
                this.preserve = preserve;
                mintAtlas = Load(directory, "GreenJellyQuake.png");
                neutralAtlas = Load(directory, "GreenJellyQuakeNeutral.png");
                shadowAtlas = Load(directory, "GreenJellyQuakeShadow.png");
                harmony.Patch(AccessTools.DeclaredMethod(typeof(tk2dSprite), "UpdateMaterial"),
                    postfix: new HarmonyMethod(AccessTools.DeclaredMethod(typeof(QuakeVfx), "AfterMaterial")));
                active = this;
            }
            catch
            {
                Dispose();
                throw;
            }
        }

        private static Texture2D Load(string directory, string filename)
        {
            var contents = File.ReadAllBytes(Path.Combine(directory, filename));
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = filename };
            if (!ImageConversion.LoadImage(texture, contents, true) || texture.width != 2048 || texture.height != 2048)
            {
                UnityEngine.Object.Destroy(texture);
                throw new InvalidDataException("Invalid " + filename);
            }
            texture.wrapMode = TextureWrapMode.Clamp;
            texture.filterMode = FilterMode.Bilinear;
            return texture;
        }

        private static void AfterMaterial(tk2dSprite __instance)
        {
            if (active == null) return;
            var target = __instance.gameObject;
            string objectName = target.name;
            if (objectName.EndsWith("(Clone)", StringComparison.Ordinal))
                objectName = objectName.Substring(0, objectName.Length - 7);
            string prefix;
            bool neutral = false;
            var atlas = active.mintAtlas;
            // The player pillars temporarily detach when they strike a surface.
            // Their object names, sprite collections and prefixes differ from Shade effects.
            switch (objectName)
            {
                case "Q Charge":
                    prefix = "quake_charge";
                    if (PlayerData.instance != null && PlayerData.instance.quakeLevel > 1)
                        atlas = active.shadowAtlas;
                    break;
                case "Q Trail": prefix = "quake_dash_lines"; break;
                case "Q Slam": prefix = "quake_blast"; break;
                case "Q Slam 2": prefix = "quake_blast"; atlas = active.shadowAtlas; break;
                case "Q Trail 2": neutral = true; prefix = "quake_lvl2_dash_effect"; break;
                case "Q Slam Lines": neutral = true; prefix = "quake_lvl_02_blast_01"; break;
                case "Q Mega": neutral = true; prefix = "quake_lvl2_blast_02"; break;
                case "Q1 Pillar": neutral = true; prefix = "quake_impact_02"; break;
                case "Q Pillar": neutral = true; prefix = "quake_lvl2_short_blast"; break;
                case "Impact 1": case "Impact 2":
                    if (active.preserve != null) return; // 1.0 leaves Sharp Shadow alone.
                    var parent = target.transform.parent;
                    if (parent == null || (parent.name != "Sharp Shadow Impact" &&
                        parent.name != "Sharp Shadow Impact(Clone)")) return;
                    neutral = true;
                    prefix = "shade_impact_effect";
                    break;
                default: return;
            }

            var renderer = __instance.GetComponent<Renderer>();
            if (renderer == null) return;
            if (active.preserve != null && active.preserve(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name))
            {
                active.RestoreTexture(renderer);
                return;
            }
            var collection = __instance.Collection;
            var definition = __instance.CurrentSprite;
            var name = definition == null ? null : definition.name;
            if (collection != null && name != null &&
                collection.spriteCollectionName == (neutral ? "Spell Effects Neutral" : "Spell Effects") &&
                name.StartsWith(prefix, StringComparison.Ordinal))
                active.SetTexture(renderer, neutral ? active.neutralAtlas : atlas);
            else
                active.RestoreTexture(renderer);
        }

        private void SetTexture(Renderer renderer, Texture2D atlas)
        {
            renderer.GetPropertyBlock(properties);
            if (properties.GetTexture(MainTex) == atlas) return;
            if (!originals.ContainsKey(renderer))
            {
                if (originals.Count > 24)
                {
                    foreach (var old in originals.Keys)
                        if (old == null) destroyed.Add(old);
                    foreach (var old in destroyed) originals.Remove(old);
                    destroyed.Clear();
                }
                var original = new MaterialPropertyBlock();
                renderer.GetPropertyBlock(original);
                originals.Add(renderer, original);
            }
            properties.SetTexture(MainTex, atlas);
            renderer.SetPropertyBlock(properties);
        }

        private void RestoreTexture(Renderer renderer)
        {
            MaterialPropertyBlock original;
            if (renderer == null || !originals.TryGetValue(renderer, out original)) return;
            renderer.GetPropertyBlock(properties);
            var current = properties.GetTexture(MainTex);
            if (current == mintAtlas || current == neutralAtlas || current == shadowAtlas)
                renderer.SetPropertyBlock(original.isEmpty ? null : original);
        }

        public void Dispose()
        {
            if (active == this) active = null;
            harmony.UnpatchSelf();
            foreach (var renderer in originals.Keys) RestoreTexture(renderer);
            originals.Clear();
            if (mintAtlas != null) UnityEngine.Object.Destroy(mintAtlas);
            if (neutralAtlas != null) UnityEngine.Object.Destroy(neutralAtlas);
            if (shadowAtlas != null) UnityEngine.Object.Destroy(shadowAtlas);
        }
    }
}
