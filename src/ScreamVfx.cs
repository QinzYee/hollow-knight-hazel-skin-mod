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
        // Ordinary scream uses LinearDodge for the stock white ghosts. A fully
        // painted cel needs alpha blending, including its dark ink outline.
        private Material jelly;
        private Renderer owner, orbs;
        private bool hiddenOrbs, oldOrbVisibility;
        private readonly Renderer[] normal = new Renderer[2];
        private readonly Material[] previous = new Material[2];

        private static Renderer Child(Transform parent, string path)
        {
            var child = parent.Find(path);
            return child == null ? null : child.GetComponent<Renderer>();
        }

        internal void UpdateNormal(Renderer player)
        {
            if (player == null) return;
            if (owner != player)
            {
                UnbindNormal();
                owner = player;
                normal[0] = Child(player.transform, "Spells/Scr Heads");
                normal[1] = Child(player.transform, "Spells/Scr Base");
                orbs = Child(player.transform, "Spells/Scr Orbs");
                if (jelly == null)
                {
                    var shader = Shader.Find("tk2d/BlendVertexColor") ?? Shader.Find("Sprites/Default");
                    if (shader == null) shader = player.sharedMaterial.shader;
                    jelly = new Material(shader) { name = "Hazel mint jelly", mainTexture = atlas };
                }
            }
            bool allow = preserve == null || !preserve(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            for (int i = 0; i < normal.Length; ++i)
            {
                Renderer r = normal[i];
                if (r == null) continue;
                if (!allow || !r.gameObject.activeInHierarchy || !r.enabled)
                {
                    RestoreNormal(i);
                    continue;
                }
                if (r.sharedMaterial != jelly)
                {
                    if (r.sharedMaterial == null) continue;
                    // Scr Heads uses the native spell layer, Scr Base the world
                    // layer. Negative hero-relative orders put both behind props.
                    previous[i] = r.sharedMaterial;
                    r.sharedMaterial = jelly;
                }
            }
            // New sprite frames already carry their own droplets. Keep the
            // white orb emitter running but suppress its renderer only.
            if (orbs != null && allow && !hiddenOrbs)
            {
                oldOrbVisibility = orbs.forceRenderingOff;
                orbs.forceRenderingOff = true;
                hiddenOrbs = true;
            }
            else if (!allow) RestoreOrbs();
        }

#if ORDER88
        // Keep both emitters at their native scene depth. Only the painted
        // white column intersects the player. The caller resets the visual
        // from the native renderer every frame before applying this override.
        internal void OrderHero(Renderer visual)
        {
            Renderer head = normal[0];
            if (head == null || jelly == null || !head.enabled || head.forceRenderingOff ||
                !head.gameObject.activeInHierarchy || head.sharedMaterial != jelly) return;
            int headLayer = head.sortingLayerID;
            int heroLayer = visual.sortingLayerID;
            int heroPriority = SortingLayer.GetLayerValueFromID(heroLayer);
            int headPriority = SortingLayer.GetLayerValueFromID(headLayer);
            if (heroPriority > headPriority ||
                (heroPriority == headPriority && visual.sortingOrder > head.sortingOrder)) return;
            visual.sortingLayerID = headLayer;
            visual.sortingOrder = head.sortingOrder + 1;
        }
#endif

        private void RestoreOrbs()
        {
            if (hiddenOrbs && orbs != null) orbs.forceRenderingOff = oldOrbVisibility;
            hiddenOrbs = false;
        }

        private void RestoreNormal(int i)
        {
            Renderer r = normal[i];
            if (r != null && previous[i] != null)
            {
                if (r.sharedMaterial == jelly) r.sharedMaterial = previous[i];
            }
            previous[i] = null;
        }

        internal void UnbindNormal()
        {
            RestoreOrbs();
            for (int i = 0; i < normal.Length; ++i)
            {
                RestoreNormal(i);
                normal[i] = null;
            }
            owner = orbs = null;
        }

        private readonly Func<string, bool> preserve;
        internal ScreamVfx(string directory, Func<string, bool> preserve = null)
        {
            this.preserve = preserve;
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
            if (active.preserve != null && active.preserve(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name))
            {
                active.RestoreTexture(renderer);
                return;
            }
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
            UnbindNormal();
            if (jelly != null) UnityEngine.Object.Destroy(jelly);
            if (active == this) active = null;
            harmony.UnpatchSelf();
            foreach (var renderer in originalBlocks.Keys) RestoreTexture(renderer);
            originalBlocks.Clear();
            if (atlas != null) UnityEngine.Object.Destroy(atlas);
            if (shriekAtlas != null) UnityEngine.Object.Destroy(shriekAtlas);
        }
    }
}
