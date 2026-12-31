using System;
using System.IO;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.Rendering;

namespace HazelKnight
{
    internal sealed class DreamArrival : IDisposable
    {
        private readonly Texture2D atlas;
        private readonly System.Collections.Generic.HashSet<string> scenes;
        private readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        private readonly Vector2[] uv = new Vector2[4];
        private readonly Color32[] tint = new Color32[4];
        private tk2dSprite sprite;
        private tk2dSpriteAnimator animator;
        private MeshRenderer original, visual;
        private Mesh mesh;
        private int handle = -1, previous = -1;
        private bool hidden;
        private readonly bool cloak;
        private readonly int columns, width, height;
        internal DreamArrival(string directory, bool cloak = false)
        {
            this.cloak = cloak;
            columns = cloak ? 5 : 4;
            width = cloak ? 192 : 448;
            height = cloak ? 192 : 400;
            scenes = new System.Collections.Generic.HashSet<string>(cloak ? new[]{"Abyss_10"} :
                File.ReadAllLines(Path.Combine(directory,"ArrivalScenes.txt")));
#if SHRIEK43
            if (cloak) scenes.Add("Abyss_12");
#endif
            var bytes = File.ReadAllBytes(Path.Combine(directory,cloak ? "ShadeCloak.png" : "Arrival.png"));
            atlas = new Texture2D(2,2,TextureFormat.RGBA32,false);
            int rows=5;
#if SHADE81
            if(cloak) rows=6;
#endif
            if (!ImageConversion.LoadImage(atlas,bytes,true) || atlas.width != columns*(width+4) || atlas.height != rows*(height+4))
            {
                UnityEngine.Object.Destroy(atlas);
                throw new InvalidDataException("Bad arrival atlas");
            }
            atlas.wrapMode = TextureWrapMode.Clamp;
            atlas.filterMode = FilterMode.Bilinear;
        }
        private void FindActor(Scene scene)
        {
            Release();
            handle = scene.handle;
            if (!scenes.Contains(scene.name) || HazelPlugin.PreserveScene(scene.name)) return;
            foreach (var root in scene.GetRootGameObjects())
            foreach (var candidate in root.GetComponentsInChildren<tk2dSprite>(true))
            {
                string actor = !cloak ? "Knight Dream Arrival" : scene.name=="Abyss_12" ? "Cutscene Knight" : "Knight Dummy";
                if (candidate.gameObject.name != actor) continue;
                animator = candidate.GetComponent<tk2dSpriteAnimator>();
                original = candidate.GetComponent<MeshRenderer>();
                if (animator == null || original == null) continue;
                sprite = candidate;
                return;
            }
        }
        private void Create()
        {
            var obj = new GameObject(cloak ? "Hazel shade cloak" : "Hazel dream arrival");
            obj.transform.SetParent(original.transform,false);
            mesh = new Mesh { name = "Arrival on original pivot" };
            float w=width/128f, h=height/128f;
            mesh.vertices = new [] {new Vector3(-w,-h,0),new Vector3(w,-h,0),
                new Vector3(-w,h,0),new Vector3(w,h,0)};
            mesh.triangles = new [] {0,3,1,2,3,0};
            obj.AddComponent<MeshFilter>().sharedMesh = mesh;
            visual = obj.AddComponent<MeshRenderer>();
            visual.enabled = false;
            visual.shadowCastingMode = ShadowCastingMode.Off;
            visual.receiveShadows = false;
        }
        internal void Tick()
        {
            Scene scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            if (handle != scene.handle) FindActor(scene);
            if (sprite == null || original == null || animator == null || !original.enabled ||
                !original.gameObject.activeInHierarchy || original.sharedMaterial == null ||
                (original.forceRenderingOff && !hidden) || original.gameObject.scene.handle != handle)
            { Restore(); return; }
            var clip = animator.CurrentClip;
            var frame = sprite.CurrentSprite;
            var collection = sprite.Collection;
            if (clip == null || clip.frames == null || clip.frames.Length == 0) { Restore(); return; }
            int index = FrameRule.Displayed(animator.CurrentFrame,clip.frames.Length,
                clip.wrapMode == tk2dSpriteAnimationClip.WrapMode.Once);
            int slot = cloak ? ArrivalRule.AbyssSlot(scene.name,sprite.gameObject.name,clip == null ? null : clip.name,
                collection == null ? null : collection.spriteCollectionName,frame == null ? null : frame.name,
                index,HazelPlugin.PreserveScene(scene.name)) :
                ArrivalRule.Slot(sprite.gameObject.name,clip == null ? null : clip.name,
                collection == null ? null : collection.spriteCollectionName,frame == null ? null : frame.name,
                index,HazelPlugin.PreserveScene(scene.name));
            if (slot < 0) { Restore(); return; }
            if (visual == null) Create();
            if (previous != slot)
            {
                float l = (slot%columns*(width+4)+2)/(float)atlas.width;
                float t = 1-(slot/columns*(height+4)+2)/(float)atlas.height;
                float r = l+width/(float)atlas.width, b = t-height/(float)atlas.height;
                uv[0]=new Vector2(l,b); uv[1]=new Vector2(r,b);
                // The vertex rows are BL, BR, TL, TR (unlike the death quad).
                uv[2]=new Vector2(l,t); uv[3]=new Vector2(r,t);
                mesh.uv=uv;
                previous=slot;
            }
            visual.gameObject.layer=original.gameObject.layer;
            visual.sortingLayerID=original.sortingLayerID;
            visual.sortingOrder=original.sortingOrder;
            visual.sharedMaterial=original.sharedMaterial;
            original.GetPropertyBlock(block);
            block.SetTexture("_MainTex",atlas);
            visual.SetPropertyBlock(block);
            for(int i=0;i<4;i++) tint[i]=sprite.color;
            mesh.colors32=tint;
            visual.enabled=true;
            original.forceRenderingOff=true;
            hidden=true;
        }
        private void Restore()
        {
            if (visual != null) visual.enabled=false;
            if (hidden && original != null) original.forceRenderingOff=false;
            hidden=false;
        }
        private void Release()
        {
            Restore();
            if (visual != null) UnityEngine.Object.Destroy(visual.gameObject);
            if (mesh != null) UnityEngine.Object.Destroy(mesh);
            mesh=null; visual=null; sprite=null; original=null; animator=null; previous=-1;
        }
        public void Dispose() { Release(); UnityEngine.Object.Destroy(atlas); }
    }
}

