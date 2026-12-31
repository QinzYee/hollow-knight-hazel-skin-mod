using System;
using System.Collections.Generic;
using System.IO;
#if ENCOUNTERS && DEATH45
using UnityEngine;
using Scenes = UnityEngine.SceneManagement.SceneManager;
#endif

namespace HazelKnight
{
    internal enum EncounterRole { None, Idle, LookUp, Run, Transform, Split }

    internal static class EncounterRule
    {
        internal static bool Relevant(string scene)
        {
            switch (scene)
            {
                case "Deepnest_30": case "Deepnest_31": case "Deepnest_32":
                case "GG_Nosk": case "GG_Nosk_V": return true;
#if FINAL79
                case "Dream_Final_Boss": case "GG_Radiance": return true;
#endif
                default: return false;
            }
        }

        internal static EncounterRole Role(string scene, string actor, string parent)
        {
            if (!Relevant(scene)) return EncounterRole.None;
            if (scene == "Deepnest_30")
                return actor == "Mimic Spider Fake4" ? EncounterRole.Idle : EncounterRole.None;
            if (scene == "Deepnest_31")
            {
                if (actor == "Mimic Spider Fake1") return EncounterRole.Idle;
                if (actor == "Mimic Spider Fake2") return EncounterRole.LookUp;
                if (actor == "Mimic Spider Fake3") return EncounterRole.Run;
                return EncounterRole.None;
            }
            if (scene == "Dream_Final_Boss" || scene == "GG_Radiance")
                return actor == "Knight Split" && parent == "Death" ? EncounterRole.Split : EncounterRole.None;
            if (actor == "Knight Idle" && parent == "Mimic Spider") return EncounterRole.Idle;
#if MORPH78
            if (actor == "Mimic Spider") return EncounterRole.Transform;
#endif
            return EncounterRole.None;
        }

        internal static int Cell(EncounterRole role, string collection, string sprite)
        {
            if (sprite == null) return -1;
            if (role == EncounterRole.Transform && collection == "Mimic Spider")
            {
                for (int i=0; i<6; i++) if (sprite == names[i]) return i;
                for (int i=16; i<names.Length; i++) if (sprite == names[i]) return i;
            }
            if (role == EncounterRole.Split && collection == "Radiance Cln")
            {
                for (int i=6; i<16; i++) if (sprite == names[i]) return i;
            }
            return -1;
        }

        private static readonly string[] names = MakeNames();
        private static string[] MakeNames()
        {
            var result = new string[63];
            for (int i=0; i<16; i++)
                result[i] = i<6 ? "transform000"+i : "hollow_knight_break_apart_v02000"+(i-6);
            for(int i=6;i<32;i++) result[10+i]="transform"+i.ToString("D4");
            result[42]="turn0000"; result[43]="turn0001";
            for(int i=0;i<19;i++) result[44+i]=i<3?"antic_idle000"+i:i<6?"death000"+(i-3):
                i<9?"jump000"+(i-6):i<15?"run000"+(i-9):"scream000"+(i-15);
            return result;
        }

        internal static string HeroKey(FrameRule rule, EncounterRole role, string collection, string sprite)
        {
            if (collection != "Knight" || sprite == null) return null;
            switch (role)
            {
                case EncounterRole.Idle: return rule.RegisteredSprite("Idle",sprite);
                case EncounterRole.LookUp: return rule.RegisteredSprite("LookUp",sprite);
                case EncounterRole.Run: return rule.RegisteredSprite("Run",sprite) ??
                                               rule.RegisteredSprite("Airborne",sprite);
                default: return null;
            }
        }
    }

#if ENCOUNTERS && DEATH45
    public sealed partial class HazelPlugin
    {
        private int encounterScene = -1;
        private readonly Dictionary<StandIn,EncounterRole> encounters = new Dictionary<StandIn,EncounterRole>();
        private Texture2D encounterPage;
        private readonly Pose[] encounterCells = new Pose[16];

        private Texture2D uniformPage;
        private bool uniformAttempted;

        // Only the deltas are packaged. Never write into the shared game atlas.
        private void LoadUniform(Texture original)
        {
            if(uniformAttempted || original==null || original.width!=2048 || original.height!=4096) return;
            uniformAttempted=true;
            var previous=RenderTexture.active;
            var rt=RenderTexture.GetTemporary(2048,4096,0,RenderTextureFormat.ARGB32);
            Texture2D copy=null;
            try
            {
                Graphics.Blit(original,rt);
                RenderTexture.active=rt;
                copy=new Texture2D(2048,4096,TextureFormat.RGBA32,false);
                copy.ReadPixels(new Rect(0,0,2048,4096),0,0,false);
                var pixels=copy.GetPixels32();
                var file=Path.Combine(Path.GetDirectoryName(Info.Location),"NoskUniform.bin");
                using(var reader=new BinaryReader(File.OpenRead(file)))
                {
                    while(reader.BaseStream.Position<reader.BaseStream.Length)
                    {
                        int pos=reader.ReadInt32();
                        pixels[pos]=new Color32(reader.ReadByte(),reader.ReadByte(),reader.ReadByte(),reader.ReadByte());
                    }
                }
                copy.SetPixels32(pixels);
                copy.Apply(false,true);
                copy.filterMode=original.filterMode;
                copy.wrapMode=original.wrapMode;
                uniformPage=copy;
                copy=null;
            }
            catch(Exception e) { Logger.LogError(e); }
            finally
            {
                if(copy!=null) UnityEngine.Object.Destroy(copy);
                RenderTexture.active=previous;
                RenderTexture.ReleaseTemporary(rt);
            }
        }

        private void ReleaseEncounters()
        {
            foreach (var item in encounters.Keys) item.Release();
            encounters.Clear();
            if(uniformPage!=null) UnityEngine.Object.Destroy(uniformPage);
            uniformPage=null;
            uniformAttempted=false;
            if (encounterPage != null) UnityEngine.Object.Destroy(encounterPage);
            encounterPage = null;
        }

        private void LoadEncounterPage()
        {
            encounterPage = new Texture2D(2,2,TextureFormat.RGBA32,false);
            var file = Path.Combine(Path.GetDirectoryName(Info.Location),"Encounters.png");
            if (!ImageConversion.LoadImage(encounterPage,File.ReadAllBytes(file),true) ||
                encounterPage.width != 800 || encounterPage.height != 864)
                throw new InvalidDataException(file);
            encounterPage.filterMode = FilterMode.Bilinear;
            encounterPage.wrapMode = TextureWrapMode.Clamp;
            for (int i=0; i<16; i++)
                encounterCells[i] = new Pose(new[]{"",(4+i%4*200).ToString(),(4+i/4*216).ToString(),
                    "192","208",i<6 ? "112":"96",i<6 ? "8":"76"});
        }

        private void UpdateEncounters()
        {
            var scene = Scenes.GetActiveScene();
            if (scene.handle != encounterScene)
            {
                ReleaseEncounters();
                if (!scene.isLoaded) return;
                encounterScene = scene.handle;
                if (!EncounterRule.Relevant(scene.name)) return;
                foreach (var root in scene.GetRootGameObjects())
                foreach (var sprite in root.GetComponentsInChildren<tk2dSprite>(true))
                {
                    var parent = sprite.transform.parent;
                    var role = EncounterRule.Role(scene.name,sprite.gameObject.name,parent==null ? "" : parent.name);
                    if (role == EncounterRole.None) continue;
                    var renderer = sprite.GetComponent<MeshRenderer>();
                    if (renderer != null) encounters.Add(new StandIn { sprite=sprite, source=renderer },role);
                }
                Logger.LogInfo(scene.name+" encounter actors: "+encounters.Count);
            }
            foreach (var entry in encounters)
            {
                var item = entry.Key;
                var sprite = item.sprite;
                var r = item.source;
                if (sprite==null || r==null || !r.gameObject.activeInHierarchy || !r.enabled ||
                    r.sharedMaterial==null || (r.forceRenderingOff && !item.hiding) ||
                    sprite.Collection==null || sprite.CurrentSprite==null)
                { item.Restore(); continue; }
                var collection = sprite.Collection.spriteCollectionName;
                var name = sprite.CurrentSprite.name;
                var key = EncounterRule.HeroKey(frameRule,entry.Value,collection,name);
                Pose pose;
                if (key!=null && poses.TryGetValue(key,out pose))
                { item.Display(atlas,key,pose); continue; }
                int index = EncounterRule.Cell(entry.Value,collection,name);
                if (index<0) { item.Restore(); continue; }
                if(index>=16)
                {
                    LoadUniform(r.sharedMaterial.mainTexture);
                    if(uniformPage==null) item.Restore();
                    else item.DisplayOriginalMesh(uniformPage,name);
                    continue;
                }
                if (encounterPage==null) LoadEncounterPage();
                item.Display(encounterPage,name,encounterCells[index]);
            }
        }
    }
#endif
}

