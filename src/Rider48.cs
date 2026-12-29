using System;
using System.IO;
using UnityEngine;
using UnityEngine.Video;
using SceneManager48=UnityEngine.SceneManagement.SceneManager;
namespace HazelKnight
{
    public sealed partial class HazelPlugin
    {
        private int riderHandle=-1;
        private MeshRenderer cinema,blanker,passenger;
        private VideoPlayer rideVideo;
        private Mesh riderMesh;
        private Material riderMaterial;
        private Texture2D riderPage;
        private int[][] rideFrames;
        private long shown=-1;
        private Bounds lastPlane;
        private bool riderFailed;
        private void TickRider()
        {
            try {
                var scene=SceneManager48.GetActiveScene();
                if(scene.handle!=riderHandle){
                    ReleaseRider();
                    if(!scene.isLoaded)return;
                    riderHandle=scene.handle;riderFailed=false;
                }
                if(riderFailed || scene.name!="Cinematic_Stag_travel")return;
                if(cinema==null){
                    foreach(var root in scene.GetRootGameObjects())
                    foreach(var r in root.GetComponentsInChildren<MeshRenderer>(true)){
                        if(r.gameObject.name=="Cinematic")cinema=r;
                        if(r.gameObject.name=="Blanker")blanker=r;
                    }
                    if(cinema==null)return;
                }
                if(rideVideo==null)rideVideo=cinema.GetComponent<VideoPlayer>();
                if(rideVideo==null || rideVideo.clip==null || rideVideo.clip.name!="StagTunnelRun"){
                    if(passenger!=null)passenger.enabled=false;
                    return;
                }
                if(passenger==null)BindRider();
                PresentRide();
            } catch(Exception ex){riderFailed=true;ReleaseRider();Logger.LogError(ex);}
        }
        private void BindRider()
        {
            string dir=Path.GetDirectoryName(Info.Location);
            riderPage=new Texture2D(2,2,TextureFormat.RGBA32,false);
            if(!ImageConversion.LoadImage(riderPage,File.ReadAllBytes(Path.Combine(dir,"Rider.png")),true)
                || riderPage.width!=1344 || riderPage.height!=1120)throw new InvalidDataException("Rider atlas");
            riderPage.wrapMode=TextureWrapMode.Clamp;riderPage.filterMode=FilterMode.Bilinear;
            rideFrames=new int[116][];
            foreach(string line in File.ReadAllLines(Path.Combine(dir,"Rider.tsv"))){
                var a=Array.ConvertAll(line.Split('\t'),s=>int.Parse(s,System.Globalization.CultureInfo.InvariantCulture));
                if(a.Length!=5 || a[0]<0 || a[0]>=116 || rideFrames[a[0]]!=null || a[1]<0 || a[2]<0 ||
                   a[1]+104>1920 || a[2]+104>1080 || a[3]<0 || a[4]<0 || a[3]+104>1344 || a[4]+104>1120)
                   throw new InvalidDataException("Rider cell");
                rideFrames[a[0]]=a;
            }
            var shader=Shader.Find("Sprites/Default");
            if(shader==null)shader=Shader.Find("UI/Default");
            if(shader==null)throw new InvalidOperationException("No transparent passenger shader");
            riderMaterial=new Material(shader){mainTexture=riderPage,renderQueue=3999};
            var child=new GameObject("Hazel stag passenger");
            child.transform.SetParent(cinema.transform,false);
            child.layer=cinema.gameObject.layer;
            riderMesh=new Mesh{name="Hazel passenger only"};
            child.AddComponent<MeshFilter>().sharedMesh=riderMesh;
            passenger=child.AddComponent<MeshRenderer>();passenger.enabled=false;
            passenger.sharedMaterial=riderMaterial;
            passenger.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            passenger.receiveShadows=false;
            passenger.sortingLayerID=cinema.sortingLayerID;
            passenger.sortingOrder=cinema.sortingOrder+2;
            Camera.onPreCull+=RideCull;
            Logger.LogInfo("StagTunnelRun passenger bound to video frame.");
        }
        private void RideCull(Camera cam)
        {
            if(passenger==null || (cam.cullingMask & (1<<passenger.gameObject.layer))==0)return;
            try { PresentRide(); }
            catch(Exception ex){riderFailed=true;ReleaseRider();Logger.LogError(ex);}
        }
        private void PresentRide()
        {
            long frame=rideVideo==null ? -1 : rideVideo.frame;
            if(cinema==null || !cinema.enabled || !cinema.gameObject.activeInHierarchy ||
                frame<0 || frame>=rideFrames.Length || rideFrames[frame]==null ||
                rideVideo.clip==null || rideVideo.clip.name!="StagTunnelRun"){
                passenger.enabled=false;return;
            }
            float fade=0;
            if(blanker!=null && blanker.enabled && blanker.gameObject.activeInHierarchy && blanker.sharedMaterial!=null)
                fade=Mathf.Clamp01(blanker.sharedMaterial.color.a);
            if(fade>=.999f){passenger.enabled=false;return;}
            // Original fade plane is behind this overlay. Match its black tint.
            riderMaterial.color=new Color(1-fade,1-fade,1-fade,1);
            Bounds rect=cinema.bounds;
            if(rect.size.x<=0 || rect.size.y<=0){passenger.enabled=false;return;}
            if(frame!=shown || !rect.Equals(lastPlane)){
                var a=rideFrames[frame];
                float x=rect.min.x+a[1]*rect.size.x/1920f,y=rect.max.y-a[2]*rect.size.y/1080f;
                float r=x+104*rect.size.x/1920f,b=y-104*rect.size.y/1080f,z=rect.center.z-.003f;
                var t=cinema.transform;
                riderMesh.vertices=new[]{t.InverseTransformPoint(new Vector3(x,b,z)),t.InverseTransformPoint(new Vector3(r,b,z)),
                    t.InverseTransformPoint(new Vector3(r,y,z)),t.InverseTransformPoint(new Vector3(x,y,z))};
                float u=a[3]/1344f,v=1-(a[4]+104)/1120f,U=(a[3]+104)/1344f,V=1-a[4]/1120f;
                riderMesh.uv=new[]{new Vector2(u,v),new Vector2(U,v),new Vector2(U,V),new Vector2(u,V)};
                if(shown<0){
                    riderMesh.triangles=new[]{0,3,1,1,3,2};
                    riderMesh.colors=new[]{Color.white,Color.white,Color.white,Color.white};
                    Logger.LogInfo("Stag passenger visible at frame "+frame);
                }
                riderMesh.RecalculateBounds();shown=frame;lastPlane=rect;
            }
            passenger.enabled=true;
        }
        private void ReleaseRider()
        {
            Camera.onPreCull-=RideCull;
            if(passenger!=null){passenger.enabled=false;Destroy(passenger.gameObject);}
            if(riderMesh!=null)Destroy(riderMesh);
            if(riderPage!=null)Destroy(riderPage);
            if(riderMaterial!=null)Destroy(riderMaterial);
            passenger=null;riderMesh=null;riderPage=null;riderMaterial=null;
            cinema=null;blanker=null;rideVideo=null;rideFrames=null;shown=-1;
        }
    }
}
