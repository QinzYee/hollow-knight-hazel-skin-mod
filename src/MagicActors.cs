using UnityEngine;
using System.IO;
using UnitySceneManager = UnityEngine.SceneManagement.SceneManager;

namespace HazelKnight
{
    public sealed partial class HazelPlugin
    {
        private Texture2D sitPage;
        private readonly Pose[] sitCells=new Pose[14];
        private void LoadSit()
        {
            sitPage=new Texture2D(2,2,TextureFormat.RGBA32,false);
            if(!ImageConversion.LoadImage(sitPage,File.ReadAllBytes(Path.Combine(Path.GetDirectoryName(Info.Location),"SpecialSit.png")),true)
                || sitPage.width!=1064 || sitPage.height!=336)throw new InvalidDataException("SpecialSit.png");
            sitPage.wrapMode=TextureWrapMode.Clamp;
            sitPage.filterMode=FilterMode.Bilinear;
            for(int i=0;i<14;i++)sitCells[i]=new Pose(new[]{"",(4+i%7*152).ToString(),(4+i/7*168).ToString(),"144","160","72","54"});
        }
        private int magicHandle=-1;
        private StandIn magicActor;
        private void ReleaseMagic()
        {
            if(magicActor!=null)magicActor.Release();
            magicActor=null;
            if(sitPage!=null)UnityEngine.Object.Destroy(sitPage);
            sitPage=null;
        }
        private void UpdateMagic()
        {
            var scene=UnitySceneManager.GetActiveScene();
            if(scene.handle!=magicHandle)
            {
                ReleaseMagic();
                if(!scene.isLoaded)return;
                magicHandle=scene.handle;
                var actor=FrameRule.CutsceneActor(scene.name);
                if(actor==null || PreserveScene(scene.name))return;
                foreach(var root in scene.GetRootGameObjects())
                {
                    foreach(var sprite in root.GetComponentsInChildren<tk2dSprite>(true))
                    {
                        if(sprite.gameObject.name!=actor)continue;
                        var renderer=sprite.GetComponent<MeshRenderer>();
                        if(renderer==null || sprite.GetComponent<tk2dSpriteAnimator>()==null)continue;
                        if(actor=="Knight Sit")LoadSit();
                        magicActor=new StandIn {sprite=sprite,source=renderer};
                        Logger.LogInfo("Cutscene actor ready in "+scene.name);
                        break;
                    }
                    if(magicActor!=null)break;
                }
                if(magicActor==null)Logger.LogWarning("Missing cutscene actor in "+scene.name);
            }
            var item=magicActor;
            if(item==null)return;
            var source=item.source;
            if(item.sprite==null || source==null){ReleaseMagic();return;}
            if(!source.gameObject.activeInHierarchy || !source.enabled || source.sharedMaterial==null ||
                (source.forceRenderingOff && !item.hiding)){item.Restore();return;}
            var col=item.sprite.Collection;
            var def=item.sprite.CurrentSprite;
            if(sitPage!=null){
                int i=FrameRule.SitSlot(scene.name,source.gameObject.name,col==null?null:col.spriteCollectionName,def==null?null:def.name);
                if(i<0)item.Restore();
                else item.Display(sitPage,def.name,sitCells[i]);
                return;
            }
            var key=frameRule.MagicKey(scene.name,source.gameObject.name,col==null?null:col.spriteCollectionName,
                def==null?null:def.name,PreserveScene(scene.name));
            Pose pose;
            if(key==null || !poses.TryGetValue(key,out pose)){item.Restore();return;}
            if(!item.hiding)Logger.LogInfo("Ability replacement in "+scene.name+" at "+key);
            item.Display(atlas,key,pose);
        }
    }
}
