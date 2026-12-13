using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using HarmonyLib;
using UnityEngine;

namespace HazelKnight
{
    internal sealed class FireballVfx : IDisposable
    {
        private const string PatchId = "hazel.knight.skin.fireball";
        private static readonly int MainTex = Shader.PropertyToID("_MainTex");
        private static readonly Color HitTint = new Color32(194, 226, 214, 255);
        private static readonly Color ShadeHitTint = new Color32(153, 218, 187, 255);
        private static FireballVfx active;

        private enum HitStyle { None, Soul, Shade }

        [ThreadStatic]
        private static HitStyle fireballHit;

        private readonly Harmony harmony = new Harmony(PatchId);
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private readonly Dictionary<Renderer, MaterialPropertyBlock> originals =
            new Dictionary<Renderer, MaterialPropertyBlock>();
        private readonly Dictionary<SpriteRenderer, Color> hitColors = new Dictionary<SpriteRenderer, Color>();
        private readonly List<Renderer> destroyed = new List<Renderer>();
        private readonly Texture2D atlas, shadeAtlas;

        internal FireballVfx(string directory)
        {
            try
            {
                atlas = Load(directory, "GreenJellyFireball.png");
                shadeAtlas = Load(directory, "HazelShadeSoul.png");

                harmony.Patch(AccessTools.DeclaredMethod(typeof(tk2dSprite), "UpdateMaterial"),
                    postfix: Hook("AfterSpriteMaterial"));
                harmony.Patch(AccessTools.DeclaredMethod(typeof(HealthManager), "TakeDamage", new[] { typeof(HitInstance) }),
                    prefix: Hook("BeforeDamage"), finalizer: Hook("AfterDamage"));
                harmony.Patch(AccessTools.DeclaredMethod(typeof(AutoRecycleSelf), "OnEnable"),
                    postfix: Hook("AfterEffectEnabled"));
                harmony.Patch(AccessTools.DeclaredMethod(typeof(AutoRecycleSelf), "OnDisable"),
                    postfix: Hook("AfterEffectDisabled"));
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
            var png = File.ReadAllBytes(Path.Combine(directory, filename));
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = filename };
            if (!ImageConversion.LoadImage(texture, png, true) || texture.width != 2048 || texture.height != 2048)
            {
                UnityEngine.Object.Destroy(texture);
                throw new InvalidDataException("Invalid " + filename);
            }
            texture.wrapMode = TextureWrapMode.Clamp;
            texture.filterMode = FilterMode.Bilinear;
            return texture;
        }

        private static HarmonyMethod Hook(string name)
        {
            return new HarmonyMethod(typeof(FireballVfx).GetMethod(name, BindingFlags.NonPublic | BindingFlags.Static));
        }

        private static bool Named(GameObject gameObject, string name)
        {
            return gameObject != null && (gameObject.name == name || gameObject.name == name + "(Clone)");
        }

        private static void AfterSpriteMaterial(tk2dSprite __instance)
        {
            if (active == null) return;
            var collection = __instance.Collection;
            if (collection == null) return;

            var target = __instance.gameObject;
            var parent = target.transform.parent;
            var definition = __instance.CurrentSprite;
            var name = definition == null ? "" : definition.name ?? "";
            if (collection.spriteCollectionName == "Spell Effects")
            {
                bool body = Named(target, "Fireball") && name.StartsWith("fireball_v02", StringComparison.Ordinal);
                bool flash = Named(target, "Fireball Blast") && name.StartsWith("blast_effect_v02", StringComparison.Ordinal);
                bool wall = Named(target, "Wall Impact") && parent != null &&
                    (Named(parent.gameObject, "Fireball") || Named(parent.gameObject, "Fireball2 Spiral")) &&
                    name.StartsWith("fireball_wall_impact_effect", StringComparison.Ordinal);
                if (body || flash || wall) active.ApplyTexture(__instance.GetComponent<Renderer>(), active.atlas);
            }
            else if (collection.spriteCollectionName == "Spell Effects Neutral")
            {
                bool body = Named(target, "Fireball2 Spiral") && name.StartsWith("single_fireball", StringComparison.Ordinal);
                bool flash = Named(target, "Fireball2 Blast") && name.StartsWith("fireball_lvl_02_blast_effect", StringComparison.Ordinal);
                if (body || flash) active.ApplyTexture(__instance.GetComponent<Renderer>(), active.shadeAtlas);
            }
        }

        private void ApplyTexture(Renderer renderer, Texture2D texture)
        {
            if (renderer == null) return;
            bool isNew = !originals.ContainsKey(renderer);
            if (isNew && originals.Count > 32)
            {
                foreach (var old in originals.Keys)
                    if (old == null) destroyed.Add(old);
                foreach (var old in destroyed) originals.Remove(old);
                destroyed.Clear();
            }

            renderer.GetPropertyBlock(properties);
            if (properties.GetTexture(MainTex) == texture) return;
            if (isNew)
            {
                var original = new MaterialPropertyBlock();
                renderer.GetPropertyBlock(original);
                originals.Add(renderer, original);
            }
            properties.SetTexture(MainTex, texture);
            renderer.SetPropertyBlock(properties);
        }

        // The hit prefab is shared by spells. Keep the tint tied to the
        // native player projectile that dealt this hit.
        private static void BeforeDamage(HitInstance __0, out HitStyle __state)
        {
            __state = fireballHit;
            fireballHit = HitStyle.None;
            if (__0.AttackType != AttackTypes.Spell) return;
            var source = __0.Source;
            bool soul = Named(source, "Fireball");
            bool shade = Named(source, "Fireball2 Spiral");
            if ((soul || shade) && source.GetComponent<tk2dSprite>() != null)
                fireballHit = shade ? HitStyle.Shade : HitStyle.Soul;
        }

        private static void AfterDamage(HitStyle __state)
        {
            fireballHit = __state;
        }

        private static void AfterEffectEnabled(AutoRecycleSelf __instance)
        {
            if (active == null || fireballHit == HitStyle.None || !Named(__instance.gameObject, "Fireball Hit")) return;
            var renderer = __instance.GetComponentInChildren<SpriteRenderer>(true);
            if (renderer == null || active.hitColors.ContainsKey(renderer)) return;
            var color = renderer.color;
            active.hitColors.Add(renderer, color);
            renderer.color = color * (fireballHit == HitStyle.Shade ? ShadeHitTint : HitTint);
        }

        private static void AfterEffectDisabled(AutoRecycleSelf __instance)
        {
            if (active == null || !Named(__instance.gameObject, "Fireball Hit")) return;
            var renderer = __instance.GetComponentInChildren<SpriteRenderer>(true);
            Color original;
            if (renderer == null || !active.hitColors.TryGetValue(renderer, out original)) return;
            RestoreHitColor(renderer, original);
            active.hitColors.Remove(renderer);
        }

        private static void RestoreHitColor(SpriteRenderer renderer, Color original)
        {
            var color = renderer.color;
            renderer.color = new Color(original.r, original.g, original.b, color.a);
        }

        public void Dispose()
        {
            if (active == this) active = null;
            harmony.UnpatchSelf();
            foreach (var item in originals)
            {
                if (item.Key == null) continue;
                item.Key.GetPropertyBlock(properties);
                var bound = properties.GetTexture(MainTex);
                if (bound == atlas || bound == shadeAtlas)
                    item.Key.SetPropertyBlock(item.Value.isEmpty ? null : item.Value);
            }
            foreach (var item in hitColors)
                if (item.Key != null) RestoreHitColor(item.Key, item.Value);
            if (atlas != null) UnityEngine.Object.Destroy(atlas);
            if (shadeAtlas != null) UnityEngine.Object.Destroy(shadeAtlas);
        }
    }
}
