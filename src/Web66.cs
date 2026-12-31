using System;
using System.IO;
using System.Collections.Generic;
#if WEB66
using UnityEngine;
using Scenes=UnityEngine.SceneManagement.SceneManager;
#endif
namespace HazelKnight {
 internal static class WebRule {
  internal const string Scene="Deepnest_Spider_Town";
  internal static int Index(string scene,string actor,string collection,string sprite){
   if(scene!=Scene || collection!="Spider Cutscene Cln" || sprite==null)return -1;
   if(actor=="Knight Anim" && sprite=="sit0002")return 0;
   int n;
   if(sprite.Length<5 || !int.TryParse(sprite.Substring(sprite.Length-4),System.Globalization.NumberStyles.None,System.Globalization.CultureInfo.InvariantCulture,out n))return -1;
   string prefix=sprite.Substring(0,sprite.Length-4);
   if(actor=="Webbed Knight" && prefix=="webbed_knight_break" && n<=10 && n!=5)return 15+n-(n>5?1:0);
   if(actor!="Knight Anim")return -1;
   if(prefix=="web_bench_strain_left" && n<5)return 1+n;
   if(prefix=="web_bench_strain_right" && n<5)return 6+n;
   if(prefix=="web_bench_shake" && n<4)return 11+n;
   return -1;
  }
 }
#if WEB66
 public sealed partial class HazelPlugin {
  private int webHandle=-1;
  private readonly List<StandIn> webActors=new List<StandIn>();
  private readonly Pose[] webCells=new Pose[25];
  private Texture2D webPage;
  private void ReleaseWeb(){
   foreach(var actor in webActors)actor.Release();
   webActors.Clear();
   if(webPage!=null)UnityEngine.Object.Destroy(webPage);
   webPage=null;
  }
  private void UpdateWeb(){
   var scene=Scenes.GetActiveScene();
   if(webHandle!=scene.handle){
    ReleaseWeb();
    if(!scene.isLoaded)return;
    webHandle=scene.handle;
    if(scene.name!=WebRule.Scene)return;
    webPage=new Texture2D(2,2,TextureFormat.RGBA32,false);
    if(!ImageConversion.LoadImage(webPage,File.ReadAllBytes(Path.Combine(Path.GetDirectoryName(Info.Location),"Web.png")),true)
     || webPage.width!=1080 || webPage.height!=1376)throw new InvalidDataException("Web.png");
    webPage.wrapMode=TextureWrapMode.Clamp;
    webPage.filterMode=FilterMode.Bilinear;
    for(int i=0;i<25;i++)webCells[i]=new Pose(i==20?new[]{"","4","1004","672","368","336","184"}:
     new[]{"",(4+i%5*216).ToString(),(4+i/5*200).ToString(),"208","192","104","96"});
    foreach(var root in scene.GetRootGameObjects())
     foreach(var spr in root.GetComponentsInChildren<tk2dSprite>(true)){
      if(spr.gameObject.name!="Knight Anim" && spr.gameObject.name!="Webbed Knight")continue;
      var renderer=spr.GetComponent<MeshRenderer>();
      if(renderer!=null)webActors.Add(new StandIn{sprite=spr,source=renderer});
     }
    Logger.LogInfo("Web actors bound: "+webActors.Count);
   }
   foreach(var item in webActors){
    var spr=item.sprite;var r=item.source;
    if(spr==null || r==null || !r.gameObject.activeInHierarchy || !r.enabled || r.sharedMaterial==null ||
     (r.forceRenderingOff && !item.hiding) || spr.Collection==null || spr.CurrentSprite==null){item.Restore();continue;}
    int i=WebRule.Index(scene.name,r.gameObject.name,spr.Collection.spriteCollectionName,spr.CurrentSprite.name);
    if(i<0)item.Restore();else item.Display(webPage,spr.CurrentSprite.name,webCells[i]);
   }
  }
 }
#endif
}
