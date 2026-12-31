using System.Collections.Generic;
using HarmonyLib;
using UnityEngine;
using UnityEngine.Rendering;
using UnitySceneManager = UnityEngine.SceneManagement.SceneManager;

namespace HazelKnight
{
    public sealed partial class HazelPlugin
    {
        private static HazelPlugin watcher;
        private Harmony deathHook;
        private readonly List<StandIn> deaths = new List<StandIn>();

        private void WatchDeaths()
        {
            deathHook = new Harmony("hazel.knight.skin.death");
            deathHook.Patch(AccessTools.DeclaredMethod(typeof(tk2dSpriteAnimator),"OnEnable"),
                postfix:new HarmonyMethod(AccessTools.DeclaredMethod(typeof(HazelPlugin),"DeathEnabled")));
            watcher=this;
        }

        private static void DeathEnabled(tk2dSpriteAnimator __instance)
        {
            var owner=watcher;
            if(owner==null || __instance==null || FrameRule.Actor(__instance.gameObject.name)==null)return;
            var sprite=__instance.GetComponent<tk2dSprite>();
            var renderer=__instance.GetComponent<MeshRenderer>();
            if(sprite==null || renderer==null)return;
            foreach(var item in owner.deaths)if(item.sprite==sprite)return;
            owner.deaths.Add(new StandIn {sprite=sprite,source=renderer});
        }

        private void UpdateDeaths()
        {
            if(deaths.Count==0)return;
            bool protect=false;
            for(int i=deaths.Count-1;i>=0;i--)
            {
                var item=deaths[i];
                if(item.sprite==null || item.source==null)
                {
                    item.Release();
                    deaths.RemoveAt(i);
                    continue;
                }
                var source=item.source;
                if(protect || !source.gameObject.activeInHierarchy || !source.enabled ||
                    source.sharedMaterial==null || (source.forceRenderingOff && !item.hiding))
                { item.Restore();continue; }
                var def=item.sprite.CurrentSprite;
                var col=item.sprite.Collection;
                string key=frameRule.DeathKey(source.gameObject.name,col==null ? null : col.spriteCollectionName,
                    def==null ? null : def.name,protect);
                Pose pose;
                if(key==null || !poses.TryGetValue(key,out pose)){item.Restore();continue;}
                item.Display(atlas,key,pose);
            }
        }
        private void StopDeaths()
        {
            if(watcher==this)watcher=null;
            foreach(var item in deaths)item.Release();
            deaths.Clear();
            if(deathHook!=null)deathHook.UnpatchSelf();
            deathHook=null;
        }

        // A pooled death prefab can play after the hero renderer is disabled.
        // Its own transform supplies rotation, scale, parent fade and sorting.
        private sealed class StandIn
        {
            internal tk2dSprite sprite;
            internal MeshRenderer source;
            internal bool hiding;
            private MeshRenderer visual;
            private Mesh quad;
            private string last;
            private readonly MaterialPropertyBlock block=new MaterialPropertyBlock();
            private readonly Color32[] colors=new Color32[4];
#if ENCOUNTERS
            internal void DisplayOriginalMesh(Texture2D texture,string key)
            {
                var filter=source.GetComponent<MeshFilter>();
                if(filter==null || filter.sharedMesh==null) { Restore(); return; }
                Display(texture,key,default(Pose),true);
                visual.GetComponent<MeshFilter>().sharedMesh=filter.sharedMesh;
            }
#endif
            internal void Display(Texture2D texture,string key,Pose p,bool originalMesh=false)
            {
                if(visual==null)
                {
                    var child=new GameObject("Hazel death visual");
                    child.transform.SetParent(source.transform,false);
                    quad=new Mesh {name="Hazel death pose"};
                    child.AddComponent<MeshFilter>().sharedMesh=quad;
                    visual=child.AddComponent<MeshRenderer>();
                    visual.enabled=false;
                    visual.shadowCastingMode=ShadowCastingMode.Off;
                    visual.receiveShadows=false;
                    last=null;
                }
                if(originalMesh) last=null;
                else if(last!=key)
                {
                    visual.GetComponent<MeshFilter>().sharedMesh=quad;
                    float l=-p.AnchorX/64f,r=(p.Width-p.AnchorX)/64f;
                    float t=p.AnchorY/64f,b=(p.AnchorY-p.Height)/64f;
                    quad.vertices=new[]{new Vector3(l,b,0),new Vector3(r,b,0),new Vector3(r,t,0),new Vector3(l,t,0)};
                    float u=p.X/(float)texture.width,U=(p.X+p.Width)/(float)texture.width;
                    float v=1-(p.Y+p.Height)/(float)texture.height,V=1-p.Y/(float)texture.height;
                    quad.uv=new[]{new Vector2(u,v),new Vector2(U,v),new Vector2(U,V),new Vector2(u,V)};
                    if(last==null)quad.triangles=new[]{0,3,1,1,3,2};
                    quad.RecalculateBounds();
                    last=key;
                }
                visual.gameObject.layer=source.gameObject.layer;
                visual.sharedMaterial=source.sharedMaterial;
                visual.sortingLayerID=source.sortingLayerID;
                visual.sortingOrder=source.sortingOrder;
                source.GetPropertyBlock(block);
                block.SetTexture("_MainTex",texture);
                visual.SetPropertyBlock(block);
                for(int i=0;i<4;i++)colors[i]=sprite.color;
                if(!originalMesh)quad.colors32=colors;
                visual.enabled=true;
                source.forceRenderingOff=true;
                hiding=true;
            }
            internal void Restore()
            {
                if(visual!=null)visual.enabled=false;
                if(hiding && source!=null)source.forceRenderingOff=false;
                hiding=false;
            }
            internal void Release()
            {
                Restore();
                if(visual!=null)UnityEngine.Object.Destroy(visual.gameObject);
                if(quad!=null)UnityEngine.Object.Destroy(quad);
            }
        }
    }
}
