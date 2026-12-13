using System;
using System.Collections.Generic;
using System.IO;
using HarmonyLib;
using UnityEngine;
using UnityEngine.Rendering;

namespace HazelKnight
{
    internal sealed class SuperDashVfx : IDisposable
    {
        private const string PatchId = "hazel.knight.skin.superdash";
        private const int TrailFrames = 8;
        private static readonly int MainTex = Shader.PropertyToID("_MainTex");
        private static readonly int Tint = Shader.PropertyToID("_Color");
        private static SuperDashVfx active;

        private readonly Harmony harmony = new Harmony(PatchId);
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private readonly Dictionary<Renderer, MaterialPropertyBlock> originalBlocks =
            new Dictionary<Renderer, MaterialPropertyBlock>();
        private readonly List<Renderer> destroyedRenderers = new List<Renderer>();
        private readonly List<Renderer> tintRenderers = new List<Renderer>();
        private readonly List<Renderer> shardRenderers = new List<Renderer>();
        private readonly Dictionary<SpriteRenderer, Color> glowColors = new Dictionary<SpriteRenderer, Color>();
        private readonly Vector2[] trailUv = new Vector2[4];
        private Texture2D atlas, shards, trailTexture;
        private HeroController boundHero;
        private ParticleSystem pulse;
        private ParticleSystem.MinMaxGradient pulseStart, pulseLifetime;
        private MeshRenderer trailRenderer;
        private Mesh trailMesh;
        private Material trailMaterial;
        private float trailTime;
        private int trailFrame = -1;

        internal SuperDashVfx(string directory)
        {
            try
            {
                atlas = Load(directory, "HazelKnightEffects.png", 4096, 4096);
                shards = Load(directory, "GreenJellySuperDashShards.png", 85, 243);
                trailTexture = Load(directory, "GreenJellySuperDashTrail.png", 2048, 84);
                harmony.Patch(AccessTools.DeclaredMethod(typeof(tk2dSprite), "UpdateMaterial"),
                    postfix: new HarmonyMethod(AccessTools.DeclaredMethod(typeof(SuperDashVfx), "AfterMaterial")));
                active = this;
            }
            catch
            {
                Dispose();
                throw;
            }
        }

        private static Texture2D Load(string directory, string fileName, int width, int height)
        {
            var bytes = File.ReadAllBytes(Path.Combine(directory, fileName));
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            if (!ImageConversion.LoadImage(texture, bytes, true) || texture.width != width || texture.height != height)
            {
                UnityEngine.Object.Destroy(texture);
                throw new InvalidDataException("Invalid " + fileName + ".");
            }
            texture.name = fileName;
            texture.wrapMode = TextureWrapMode.Clamp;
            texture.filterMode = FilterMode.Bilinear;
            return texture;
        }

        private static void AfterMaterial(tk2dSprite __instance)
        {
            if (active == null) return;
            var collection = __instance.Collection;
            if (collection == null || collection.spriteCollectionName != "Knight") return;
            var definition = __instance.CurrentSprite;
            if (definition == null || string.IsNullOrEmpty(definition.name)) return;
            string name = __instance.gameObject.name;
            const string cloneSuffix = "(Clone)";
            if (name.EndsWith(cloneSuffix, StringComparison.Ordinal))
                name = name.Substring(0, name.Length - cloneSuffix.Length);
            string prefix;
            // The burst and trail can be temporarily unparented by the game.
            switch (name)
            {
                case "SD Charge": case "SD Charge Wall": prefix = "charge_v01"; break;
                case "SD Bling": prefix = "bling"; break;
                case "SD Burst": prefix = "dash_burst"; break;
                case "SD Break": prefix = "superdash_break_effect"; break;
                case "SD Crystal": prefix = "superdash_crystal"; break;
                case "SD Trail": prefix = "superdash_effect"; break;
                // Both cloak directions reuse the same Knight atlas wake,
                // with the downward prefab rotating it on the native pivot.
                case "Shadow Burst": case "Shadow Burst Down": prefix = "shadow_dash_trail"; break;
                case "Hero Death": case "Knight Spike Death": case "Knight Acid Death":
                case "Corpse Head": case "Knight":
                    var deathRenderer = __instance.GetComponent<Renderer>();
                    if (deathRenderer == null) return;
                    if (IsDeathFrame(definition.name)) active.SetTexture(deathRenderer, active.atlas);
                    else active.RestoreTexture(deathRenderer);
                    return;
                default: return;
            }
            bool supported = definition.name.StartsWith(prefix, StringComparison.Ordinal) ||
                (name == "SD Trail" && definition.name == "bling0008");
            var renderer = __instance.GetComponent<Renderer>();
            if (renderer == null) return;
            if (supported)
                active.SetTexture(renderer, active.atlas);
            else
                active.RestoreTexture(renderer);
        }

        internal static bool IsDeathFrame(string name)
        {
            return !string.IsNullOrEmpty(name) &&
                (name.StartsWith("death_anim", StringComparison.Ordinal) ||
                 name.StartsWith("spike_death", StringComparison.Ordinal) ||
                 name.StartsWith("acid_death", StringComparison.Ordinal) ||
                 name == "head_clean_option" || name == "head_cracked_option" ||
                 name == "v020014" || name == "v020015" || name == "v020016");
        }

        private void Remember(Renderer renderer)
        {
            if (originalBlocks.ContainsKey(renderer)) return;
            if (originalBlocks.Count > 48)
            {
                foreach (var old in originalBlocks.Keys)
                    if (old == null) destroyedRenderers.Add(old);
                foreach (var old in destroyedRenderers) originalBlocks.Remove(old);
                destroyedRenderers.Clear();
            }
            var original = new MaterialPropertyBlock();
            renderer.GetPropertyBlock(original);
            originalBlocks.Add(renderer, original);
        }

        private void SetTexture(Renderer renderer, Texture2D texture)
        {
            renderer.GetPropertyBlock(properties);
            if (properties.GetTexture(MainTex) == texture) return;
            Remember(renderer);
            properties.SetTexture(MainTex, texture);
            renderer.SetPropertyBlock(properties);
        }

        private void RestoreTexture(Renderer renderer)
        {
            MaterialPropertyBlock original;
            if (!originalBlocks.TryGetValue(renderer, out original)) return;
            renderer.GetPropertyBlock(properties);
            if (properties.GetTexture(MainTex) != atlas) return;
            renderer.SetPropertyBlock(original.isEmpty ? null : original);
        }

        private void Bind(HeroController hero)
        {
            ReleaseRig();
            boundHero = hero;
            if (hero == null) return;
            var effects = hero.transform.Find("Effects");
            if (effects == null) return;
            foreach (var name in new[] { "SD Charge", "SD Charge Wall", "SD Energy",
                "SD Sharp Flash", "SD Burst Glow", "SD Charge Glow" })
            {
                var child = effects.Find(name);
                if (child == null) continue;
                var renderer = child.GetComponent<Renderer>();
                if (renderer == null) continue;
                tintRenderers.Add(renderer);
                var sprite = renderer as SpriteRenderer;
                if (sprite != null)
                {
                    var color = sprite.color;
                    glowColors.Add(sprite, color);
                    sprite.color = White(color);
                }
            }
            foreach (var name in new[] { "SD Crystal Burst W", "SD Crystal Burst GL", "SD Crystal Burst GR" })
            {
                var child = effects.Find(name);
                if (child == null) continue;
                var renderer = child.GetComponent<ParticleSystemRenderer>();
                if (renderer != null) shardRenderers.Add(renderer);
            }
            var smoke = effects.Find("SD Pulse Pt");
            if (smoke == null) return;
            pulse = smoke.GetComponent<ParticleSystem>();
            if (pulse == null) return;
            var main = pulse.main;
            var age = pulse.colorOverLifetime;
            pulseStart = main.startColor;
            pulseLifetime = age.color;
            main.startColor = White(pulseStart);
            if (age.enabled) age.color = White(pulseLifetime);
        }

        private static Color White(Color color)
        {
            var strength = Mathf.Max(color.r, Mathf.Max(color.g, color.b));
            return new Color(strength, strength, strength, color.a);
        }

        private static Gradient White(Gradient original)
        {
            if (original == null) return null;
            var colors = original.colorKeys;
            for (int i = 0; i < colors.Length; i++) colors[i].color = White(colors[i].color);
            var gradient = new Gradient();
            gradient.mode = original.mode;
            gradient.SetKeys(colors, original.alphaKeys);
            return gradient;
        }

        private static ParticleSystem.MinMaxGradient White(ParticleSystem.MinMaxGradient colors)
        {
            switch (colors.mode)
            {
                case ParticleSystemGradientMode.Color: colors.color = White(colors.color); break;
                case ParticleSystemGradientMode.TwoColors:
                    colors.colorMin = White(colors.colorMin);
                    colors.colorMax = White(colors.colorMax);
                    break;
                case ParticleSystemGradientMode.Gradient: case ParticleSystemGradientMode.RandomColor:
                    colors.gradient = White(colors.gradient);
                    break;
                case ParticleSystemGradientMode.TwoGradients:
                    colors.gradientMin = White(colors.gradientMin);
                    colors.gradientMax = White(colors.gradientMax);
                    break;
            }
            return colors;
        }

        internal void Update(HeroController hero, MeshRenderer source, tk2dSpriteAnimator animator)
        {
            if (boundHero != hero) Bind(hero);
            foreach (var renderer in tintRenderers)
            {
                if (renderer == null || !renderer.gameObject.activeInHierarchy) continue;
                var material = renderer.sharedMaterial;
                if (material == null || !material.HasProperty(Tint)) continue;
                Remember(renderer);
                renderer.GetPropertyBlock(properties);
                Color color = White(material.GetColor(Tint));
                if (renderer.name == "SD Sharp Flash")
                    color *= new Color(.59f, 1, .72f, 1);
                properties.SetColor(Tint, color);
                renderer.SetPropertyBlock(properties);
            }
            foreach (var renderer in shardRenderers)
                if (renderer != null && renderer.gameObject.activeInHierarchy) SetTexture(renderer, shards);
            UpdateTrail(source, animator);
        }

        private void UpdateTrail(MeshRenderer source, tk2dSpriteAnimator animator)
        {
            var clip = animator == null ? null : animator.CurrentClip;
            bool flying = source != null && source.enabled && source.gameObject.activeInHierarchy &&
                clip != null && clip.name == "SD Dash";
            if (!flying)
            {
                if (trailRenderer != null) trailRenderer.enabled = false;
                trailTime = 0;
                return;
            }
            if (trailRenderer == null) CreateTrail(source);
            if (trailRenderer == null) return;
            trailRenderer.enabled = true;
            trailRenderer.sortingLayerID = source.sortingLayerID;
            trailRenderer.sortingOrder = source.sortingOrder - 1;
            trailTime = (trailTime + Time.deltaTime) % 0.48f;
            int frame = Mathf.Min((int)(trailTime * TrailFrames / 0.48f), TrailFrames - 1);
            if (trailFrame == frame) return;
            trailFrame = frame;
            float left = (frame * 256 + 0.5f) / trailTexture.width;
            float right = ((frame + 1) * 256 - 0.5f) / trailTexture.width;
            trailUv[0] = new Vector2(left, 0);
            trailUv[1] = new Vector2(right, 0);
            trailUv[2] = new Vector2(left, 1);
            trailUv[3] = new Vector2(right, 1);
            trailMesh.uv = trailUv;
        }

        private void CreateTrail(MeshRenderer source)
        {
            var shader = Shader.Find("Sprites/Default");
            if (shader == null && source.sharedMaterial != null) shader = source.sharedMaterial.shader;
            if (shader == null) return;
            var node = new GameObject("Hazel Super Dash flecks");
            node.transform.SetParent(source.transform, false);
            node.layer = source.gameObject.layer;
            trailMaterial = new Material(shader) { name = "Hazel Super Dash trail material", mainTexture = trailTexture };
            trailMesh = new Mesh { name = "Hazel Super Dash trail" };
            trailMesh.vertices = new[] { new Vector3(0.67f, -1.12f), new Vector3(4.52f, -1.12f),
                new Vector3(0.67f, 0.15f), new Vector3(4.52f, 0.15f) };
            trailMesh.triangles = new[] { 0, 3, 1, 2, 3, 0 };
            trailMesh.colors32 = new Color32[] { Color.white, Color.white, Color.white, Color.white };
            node.AddComponent<MeshFilter>().sharedMesh = trailMesh;
            trailRenderer = node.AddComponent<MeshRenderer>();
            trailRenderer.sharedMaterial = trailMaterial;
            trailRenderer.shadowCastingMode = ShadowCastingMode.Off;
            trailRenderer.receiveShadows = false;
            trailFrame = -1;
        }

        private void ReleaseRig()
        {
            foreach (var item in glowColors)
                if (item.Key != null) item.Key.color = item.Value;
            glowColors.Clear();
            tintRenderers.Clear();
            shardRenderers.Clear();
            if (pulse != null)
            {
                var main = pulse.main;
                var age = pulse.colorOverLifetime;
                main.startColor = pulseStart;
                age.color = pulseLifetime;
            }
            pulse = null;
            if (trailRenderer != null) UnityEngine.Object.Destroy(trailRenderer.gameObject);
            if (trailMesh != null) UnityEngine.Object.Destroy(trailMesh);
            if (trailMaterial != null) UnityEngine.Object.Destroy(trailMaterial);
            trailRenderer = null;
            trailMesh = null;
            trailMaterial = null;
            trailTime = 0;
            boundHero = null;
        }

        public void Dispose()
        {
            if (active == this) active = null;
            harmony.UnpatchSelf();
            ReleaseRig();
            foreach (var item in originalBlocks)
                if (item.Key != null) item.Key.SetPropertyBlock(item.Value.isEmpty ? null : item.Value);
            originalBlocks.Clear();
            if (atlas != null) UnityEngine.Object.Destroy(atlas);
            if (shards != null) UnityEngine.Object.Destroy(shards);
            if (trailTexture != null) UnityEngine.Object.Destroy(trailTexture);
        }
    }
}
