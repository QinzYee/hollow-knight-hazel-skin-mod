using System;
using System.Collections.Generic;
using System.IO;

using UnityEngine;


namespace HazelKnight
{
    internal sealed class BellCharge : IDisposable
    {
        private static readonly int MainTex = Shader.PropertyToID("_MainTex");
        private static readonly int Tint = Shader.PropertyToID("_Color");
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private readonly Dictionary<Renderer, MaterialPropertyBlock> originalBlocks =
            new Dictionary<Renderer, MaterialPropertyBlock>();
        private readonly List<Renderer> destroyedRenderers = new List<Renderer>();
        private readonly List<Renderer> tintRenderers = new List<Renderer>();
        private readonly List<Renderer> shardRenderers = new List<Renderer>();
        private readonly Dictionary<SpriteRenderer, Color> glowColors = new Dictionary<SpriteRenderer, Color>();
        private Texture2D shards;
        private HeroController boundHero;
        private ParticleSystem pulse;
        private ParticleSystem.MinMaxGradient pulseStart, pulseLifetime;
        internal BellCharge(string directory)
        {
            shards=Load(directory,"BellPetals.png",85,243);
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
                if (renderer != null) {
                    shardRenderers.Add(renderer);
                    var ps=child.GetComponent<ParticleSystem>();
                    if(ps!=null) SaveParticle(ps);
                }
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
#if EDGE53
            return new Color(.63f*strength,.78f*strength,.75f*strength,color.a*.78f);
#else
            return new Color(.77f*strength, strength, .9f*strength, color.a);
#endif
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

        internal void Update(HeroController hero)
        {
            if (!ReferenceEquals(boundHero,hero)) Bind(hero);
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

        }
        readonly Dictionary<ParticleSystem,ParticleSystem.MinMaxGradient[]> particleColors=new Dictionary<ParticleSystem,ParticleSystem.MinMaxGradient[]>();
        void SaveParticle(ParticleSystem ps){
            var main=ps.main;
            var life=ps.colorOverLifetime;
            particleColors[ps]=new[]{main.startColor,life.color};
            main.startColor=White(main.startColor);
            if(life.enabled)life.color=White(life.color);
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

            foreach(var kv in particleColors)if(kv.Key!=null){
                var main=kv.Key.main;
                var age=kv.Key.colorOverLifetime;
                main.startColor=kv.Value[0];
                if(age.enabled)age.color=kv.Value[1];
            }
            particleColors.Clear();
            foreach(var kv in originalBlocks)if(kv.Key!=null)kv.Key.SetPropertyBlock(kv.Value.isEmpty?null:kv.Value);
            originalBlocks.Clear();
            boundHero=null;
        }
        public void Dispose(){ReleaseRig();UnityEngine.Object.Destroy(shards);}
    }
}
