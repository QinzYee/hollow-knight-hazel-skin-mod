using System;
using System.Collections.Generic;
using System.IO;
using HarmonyLib;
using UnityEngine;

namespace HazelKnight
{
    internal sealed class AcquisitionSkin : IDisposable
    {
        private static readonly int MainTex = Shader.PropertyToID("_MainTex");
        private static AcquisitionSkin active;
        private readonly Harmony harmony = new Harmony("hazel.knight.skin.acquisition");
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private readonly Dictionary<Renderer, MaterialPropertyBlock> originals =
            new Dictionary<Renderer, MaterialPropertyBlock>();
        private Texture2D shriek, cloak, arrival, dreamNail;

        internal AcquisitionSkin(string directory)
        {
            try
            {
                shriek = Load(directory, "HazelGetShriek.png", 512);
                cloak = Load(directory, "HazelGetCloak.png", 1024);
                arrival = Load(directory, "HazelDreamArrival.png", 1024);
                dreamNail = Load(directory, "HazelGetDreamNail.png", 1024);
                harmony.Patch(AccessTools.DeclaredMethod(typeof(tk2dSprite), "UpdateMaterial"),
                    postfix: new HarmonyMethod(AccessTools.DeclaredMethod(typeof(AcquisitionSkin), "AfterMaterial")));
                active = this;
            }
            catch
            {
                Dispose();
                throw;
            }
        }

        private static Texture2D Load(string directory, string filename, int size)
        {
            var bytes = File.ReadAllBytes(Path.Combine(directory, filename));
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = filename };
            if (!ImageConversion.LoadImage(texture, bytes, true) || texture.width != size || texture.height != size)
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
            // These scene actors temporarily stand in for the player.
            // Their private collections stay distinct even if the FSM reparents them.
            string actor = __instance.gameObject.name;
            if (actor != "Cutscene Knight" && actor != "Knight Dummy" && actor != "Knight Dream Arrival") return;
            var collection = __instance.Collection;
            var definition = __instance.CurrentSprite;
            var renderer = __instance.GetComponent<Renderer>();
            if (renderer == null || collection == null || definition == null ||
                string.IsNullOrEmpty(definition.name)) return;

            Texture2D texture = null;
            if (actor == "Cutscene Knight" && collection.spriteCollectionName == "Collect Scream 2 Cln" &&
                definition.name.StartsWith("collect_scream_level_02", StringComparison.Ordinal))
                texture = active.shriek;
            if (actor == "Knight Dummy" && collection.spriteCollectionName == "Shadow Dash Collect Cln" &&
                definition.name.StartsWith("collect_shadow_dash", StringComparison.Ordinal))
                texture = active.cloak;
            // DN Item shares this collection, but its three object sprites stay native.
            if (actor == "Knight Dummy" && collection.spriteCollectionName == "Dream Nail Get Cln" &&
                definition.name.StartsWith("collect_dream_nail", StringComparison.Ordinal))
                texture = active.dreamNail;
            // The first two arrival drawings contain only the native flash.
            if (actor == "Knight Dream Arrival" && collection.spriteCollectionName == "Knight Dream Cutscene Cln" &&
                definition.name.StartsWith("dream_teleport", StringComparison.Ordinal) &&
                definition.name != "dream_teleport0000" && definition.name != "dream_teleport0001")
                texture = active.arrival;
            if (texture != null)
                active.SetTexture(renderer, texture);
            else
                active.RestoreTexture(renderer);
        }

        private void SetTexture(Renderer renderer, Texture2D texture)
        {
            renderer.GetPropertyBlock(properties);
            if (properties.GetTexture(MainTex) == texture) return;
            if (!originals.ContainsKey(renderer))
            {
                var original = new MaterialPropertyBlock();
                renderer.GetPropertyBlock(original);
                originals.Add(renderer, original);
            }
            properties.SetTexture(MainTex, texture);
            renderer.SetPropertyBlock(properties);
        }

        private void RestoreTexture(Renderer renderer)
        {
            MaterialPropertyBlock original;
            if (renderer == null || !originals.TryGetValue(renderer, out original)) return;
            renderer.GetPropertyBlock(properties);
            var texture = properties.GetTexture(MainTex);
            if (texture == shriek || texture == cloak || texture == arrival || texture == dreamNail)
                renderer.SetPropertyBlock(original.isEmpty ? null : original);
        }

        public void Dispose()
        {
            if (active == this) active = null;
            harmony.UnpatchSelf();
            foreach (var renderer in originals.Keys) RestoreTexture(renderer);
            originals.Clear();
            if (shriek != null) UnityEngine.Object.Destroy(shriek);
            if (cloak != null) UnityEngine.Object.Destroy(cloak);
            if (dreamNail != null) UnityEngine.Object.Destroy(dreamNail);
            if (arrival != null) UnityEngine.Object.Destroy(arrival);
        }
    }
}
