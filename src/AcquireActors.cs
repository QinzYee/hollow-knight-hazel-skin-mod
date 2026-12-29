using System;
using System.IO;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnitySceneManager=UnityEngine.SceneManagement.SceneManager;
namespace HazelKnight
{
    public sealed partial class HazelPlugin
    {
        private int acquireHandle=-1;
        private StandIn acquire;
        private Texture2D acquirePage;
        private readonly Dictionary<int,Pose> acquireCells=new Dictionary<int,Pose>();
        private readonly Dictionary<int,Mesh> wings=new Dictionary<int,Mesh>();
        private MeshRenderer feathers;
        private MeshFilter featherFilter;
        private readonly MaterialPropertyBlock wingBlock=new MaterialPropertyBlock();
        private Color32[] wingColors;
        private Color wingColor;
        private void LoadWings(string path)
        {
            // UV strips refer to the live game atlas. No copy of the wing artwork.
            var groups=new Dictionary<int,List<string[]>>();
            foreach(var line in File.ReadAllLines(path))
            {
                var f=line.Split('\t');
                int k=int.Parse(f[0]);
                if(!groups.ContainsKey(k))groups.Add(k,new List<string[]>());
                groups[k].Add(f);
            }
            foreach(var group in groups)
            {
                int n=group.Value.Count;
                var points=new Vector3[n*4];
                var uv=new Vector2[n*4];
                var tris=new int[n*6];
                int[] indices={0,3,1,1,3,2};
                for(int i=0;i<n;i++)
                {
                    var f=group.Value[i];
                    float l=int.Parse(f[1])/64f,r=int.Parse(f[2])/64f,t=-int.Parse(f[3])/64f;
                    for(int j=0;j<4;j++)
                    {
                        points[4*i+j]=new Vector3(j==0||j==3?l:r,j<2?t-1f/64:t,0);
                        uv[4*i+j]=new Vector2(float.Parse(f[4+j*2],CultureInfo.InvariantCulture),
                            float.Parse(f[5+j*2],CultureInfo.InvariantCulture));
                    }
                    for(int j=0;j<6;j++)tris[6*i+j]=4*i+indices[j];
                }
                var mesh=new Mesh {name="Hazel wing cutout"};
                wings.Add(group.Key,mesh);
                mesh.vertices=points;mesh.uv=uv;mesh.triangles=tris;mesh.RecalculateBounds();
            }
            var child=new GameObject("Hazel original wings");
            child.transform.SetParent(acquire.source.transform,false);
            featherFilter=child.AddComponent<MeshFilter>();
            feathers=child.AddComponent<MeshRenderer>();
            feathers.enabled=false;
            feathers.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            feathers.receiveShadows=false;
        }
        private void BindAcquire(UnityEngine.SceneManagement.Scene scene)
        {
            var name=AcquireRule.Actor(scene.name);
            if(name==null || PreserveScene(scene.name))return;
            foreach(var root in scene.GetRootGameObjects())
            {
                foreach(var sprite in root.GetComponentsInChildren<tk2dSprite>(true))
                {
                    if(sprite.gameObject.name!=name || sprite.GetComponent<tk2dSpriteAnimator>()==null)continue;
                    var source=sprite.GetComponent<MeshRenderer>();
                    if(source==null)continue;
                    acquire=new StandIn{sprite=sprite,source=source};
                    string dir=Path.GetDirectoryName(Info.Location);
                    acquirePage=new Texture2D(2,2,TextureFormat.RGBA32,false);
                    if(!ImageConversion.LoadImage(acquirePage,File.ReadAllBytes(Path.Combine(dir,"Acquisition.png")),true))
                        throw new InvalidDataException("Acquisition atlas");
                    acquirePage.wrapMode=TextureWrapMode.Clamp;
                    acquirePage.filterMode=FilterMode.Bilinear;
                    foreach(var line in File.ReadAllLines(Path.Combine(dir,"Acquisition.tsv")))
                    {
                        var f=line.Split('\t');
                        var p=new Pose(f);
                        if(p.X<0 || p.Y<0 || p.Width<=0 || p.Height<=0 || p.X+p.Width>acquirePage.width ||
                            p.Y+p.Height>acquirePage.height)throw new InvalidDataException("Acquisition cell");
                        acquireCells.Add(int.Parse(f[0]),p);
                    }
                    if(scene.name=="Abyss_21")LoadWings(Path.Combine(dir,"WingStrips.tsv"));
                    Logger.LogInfo("Acquisition actor ready in "+scene.name);
                    return;
                }
            }
            Logger.LogWarning("Missing acquisition actor in "+scene.name);
        }
        private void UpdateAcquire()
        {
            var scene=UnitySceneManager.GetActiveScene();
            if(scene.handle!=acquireHandle)
            {
                ReleaseAcquire();
                if(!scene.isLoaded)return;
                acquireHandle=scene.handle;
                BindAcquire(scene);
            }
            if(acquire==null)return;
            var src=acquire.source;
            var spr=acquire.sprite;
            if(src==null || spr==null){ReleaseAcquire();return;}
            int slot=-1;
            if(src.enabled && src.gameObject.activeInHierarchy && src.sharedMaterial!=null &&
               (!src.forceRenderingOff || acquire.hiding) && spr.Collection!=null && spr.CurrentSprite!=null)
                slot=AcquireRule.Slot(scene.name,src.gameObject.name,spr.Collection.spriteCollectionName,
                    spr.CurrentSprite.name,PreserveScene(scene.name));
            Pose p;
            if(!acquireCells.TryGetValue(slot,out p))
            {
                if(feathers!=null)feathers.enabled=false;
                acquire.Restore();return;
            }
            Mesh mesh;
            if(wings.TryGetValue(slot,out mesh))
            {
                if(featherFilter.sharedMesh!=mesh || wingColor!=spr.color)
                {
                    featherFilter.sharedMesh=mesh;
                    if(wingColors==null || wingColors.Length!=mesh.vertexCount)wingColors=new Color32[mesh.vertexCount];
                    wingColor=spr.color;
                    for(int i=0;i<wingColors.Length;i++)wingColors[i]=wingColor;
                    mesh.colors32=wingColors;
                }
                feathers.gameObject.layer=src.gameObject.layer;
                feathers.sortingLayerID=src.sortingLayerID;
                feathers.sortingOrder=src.sortingOrder-1;
                feathers.sharedMaterial=src.sharedMaterial;
                src.GetPropertyBlock(wingBlock);
                feathers.SetPropertyBlock(wingBlock);
                feathers.enabled=true;
            }
            else if(feathers!=null)feathers.enabled=false;
            if(!acquire.hiding)Logger.LogInfo("Acquisition visible in "+scene.name+" at "+spr.CurrentSprite.name);
            acquire.Display(acquirePage,spr.CurrentSprite.name,p);
        }
        private void ReleaseAcquire()
        {
            if(acquire!=null)acquire.Release();
            acquire=null;
            if(feathers!=null){feathers.enabled=false;Destroy(feathers.gameObject);}
            feathers=null;featherFilter=null;wingColors=null;
            foreach(var mesh in wings.Values)Destroy(mesh);
            wings.Clear();acquireCells.Clear();
            if(acquirePage!=null)Destroy(acquirePage);
            acquirePage=null;
        }
    }
}
