using System;
using System.IO;
using System.Collections.Generic;
#if BIRTH68
using UnityEngine;
using Scenes=UnityEngine.SceneManagement.SceneManager;
#endif
namespace HazelKnight {
 internal static class BirthRule {
  internal static bool Allowed(string scene,string actor){
   return (scene=="Abyss_15" && actor=="Knight Dummy") ||
    (scene=="Dream_Abyss" && (actor=="Dummy" || actor=="Dummy Over"));
  }
  internal static int Index(string scene,string actor,string collection,string sprite){
   if(!Allowed(scene,actor) || collection!="Abyss Dream Cln" || sprite==null || sprite.Length<5)return -1;
   int n;
   if(!int.TryParse(sprite.Substring(sprite.Length-4),System.Globalization.NumberStyles.None,System.Globalization.CultureInfo.InvariantCulture,out n))return -1;
   switch(sprite.Substring(0,sprite.Length-4)){
    case "knight_collapse":return n<=10?n:-1;
    case "grave_climb_out_cutscene":return n<=20 && n!=4?11+n-(n>4?1:0):-1;
    case "Knight_hang_on":return n<=9?31+(n<4?new[]{2,3,1,0}[n]:n):-1;
   }
   return -1;
  }
 }
#if BIRTH68
 public sealed partial class HazelPlugin {
  private int birthHandle=-1;
  private readonly List<StandIn> birthActors=new List<StandIn>();
  private readonly Pose[] birthCells=new Pose[41];
  private Texture2D birthPage;
  private void ReleaseBirth(){
   foreach(var actor in birthActors)actor.Release();
   birthActors.Clear();
   if(birthPage!=null)UnityEngine.Object.Destroy(birthPage);
   birthPage=null;
  }
  private void UpdateBirth(){
   var scene=Scenes.GetActiveScene();
   if(birthHandle!=scene.handle){
    ReleaseBirth();
    if(!scene.isLoaded)return;
    birthHandle=scene.handle;
    if(scene.name!="Abyss_15" && scene.name!="Dream_Abyss")return;
    birthPage=new Texture2D(2,2,TextureFormat.RGBA32,false);
    if(!ImageConversion.LoadImage(birthPage,File.ReadAllBytes(Path.Combine(Path.GetDirectoryName(Info.Location),"Birth.png")),true)
     || birthPage.width!=1856 || birthPage.height!=1296)throw new InvalidDataException("Birth.png");
    birthPage.wrapMode=TextureWrapMode.Clamp;
    birthPage.filterMode=FilterMode.Bilinear;
    for(int i=0;i<41;i++)birthCells[i]=new Pose(new[]{"",(4+i%8*232).ToString(),(4+i/8*216).ToString(),"224","208","112","96"});
    foreach(var root in scene.GetRootGameObjects())
     foreach(var spr in root.GetComponentsInChildren<tk2dSprite>(true)){
      if(!BirthRule.Allowed(scene.name,spr.gameObject.name))continue;
      var renderer=spr.GetComponent<MeshRenderer>();
      if(renderer!=null)birthActors.Add(new StandIn{sprite=spr,source=renderer});
     }
    Logger.LogInfo("Birth actors bound: "+birthActors.Count);
   }
   foreach(var item in birthActors){
    var spr=item.sprite;var r=item.source;
    if(spr==null || r==null || !r.gameObject.activeInHierarchy || !r.enabled || r.sharedMaterial==null ||
     (r.forceRenderingOff && !item.hiding) || spr.Collection==null || spr.CurrentSprite==null){item.Restore();continue;}
    int i=BirthRule.Index(scene.name,r.gameObject.name,spr.Collection.spriteCollectionName,spr.CurrentSprite.name);
    if(i<0)item.Restore();else item.Display(birthPage,spr.CurrentSprite.name,birthCells[i]);
   }
  }
 }
#endif
}
