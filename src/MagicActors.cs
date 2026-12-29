using UnityEngine;
using UnitySceneManager = UnityEngine.SceneManagement.SceneManager;

namespace HazelKnight
{
    public sealed partial class HazelPlugin
    {
        private int magicHandle=-1;
        private StandIn magicActor;
        private void ReleaseMagic()
        {
            if(magicActor!=null)magicActor.Release();
            magicActor=null;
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
                        magicActor=new StandIn {sprite=sprite,source=renderer};
                        Logger.LogInfo("Ability actor ready in "+scene.name);
                        break;
                    }
                    if(magicActor!=null)break;
                }
                if(magicActor==null)Logger.LogWarning("Missing ability actor in "+scene.name);
            }
            var item=magicActor;
            if(item==null)return;
            var source=item.source;
            if(item.sprite==null || source==null){ReleaseMagic();return;}
            if(!source.gameObject.activeInHierarchy || !source.enabled || source.sharedMaterial==null ||
                (source.forceRenderingOff && !item.hiding)){item.Restore();return;}
            var col=item.sprite.Collection;
            var def=item.sprite.CurrentSprite;
            var key=frameRule.MagicKey(scene.name,source.gameObject.name,col==null?null:col.spriteCollectionName,
                def==null?null:def.name,PreserveScene(scene.name));
            Pose pose;
            if(key==null || !poses.TryGetValue(key,out pose)){item.Restore();return;}
            if(!item.hiding)Logger.LogInfo("Ability replacement in "+scene.name+" at "+key);
            item.Display(atlas,key,pose);
        }
    }
}
