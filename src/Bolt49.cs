using System;
using System.Collections.Generic;
using System.IO;
using HarmonyLib;
using UnityEngine;
using Object = UnityEngine.Object;

namespace HazelKnight
{
    internal sealed class Bolt49 : IDisposable
    {
        sealed class View
        {
            public tk2dSprite Source;
            public MeshRenderer Original;
            public SpriteRenderer Visual;
            public bool Hidden;
#if EDGE53
            public tk2dSpriteAnimator Animator;
#endif
            public void Hide()
            {
                if (Visual != null) Visual.enabled = false;
                if (Hidden && Original != null) Original.forceRenderingOff = false;
                Hidden = false;
            }
        }
        static Bolt49 active;
        readonly Harmony hooks = new Harmony("hazel.knight.skin.cherrybolt");
        readonly Dictionary<tk2dSprite,View> views = new Dictionary<tk2dSprite,View>();
        readonly List<tk2dSprite> dead = new List<tk2dSprite>();
#if SLASH50
#if BELL52
#if EDGE53
        readonly Sprite[] frames = new Sprite[93];
        readonly Texture2D arts = new Texture2D(2,2,TextureFormat.RGBA32,false);
#else
        readonly Sprite[] frames = new Sprite[46];
#endif
        readonly Texture2D bells = new Texture2D(2,2,TextureFormat.RGBA32,false);
        BellCharge charge;
#else
        readonly Sprite[] frames = new Sprite[38];
#endif
        readonly Texture2D slash = new Texture2D(2,2,TextureFormat.RGBA32,false);
#else
        readonly Sprite[] frames = new Sprite[10];
#endif
        readonly Texture2D atlas = new Texture2D(2,2,TextureFormat.RGBA32,false);

        internal Bolt49(string directory)
        {
            try
            {
                if (!ImageConversion.LoadImage(atlas,File.ReadAllBytes(Path.Combine(directory,"CherryBolt.png")),true)
                    || atlas.width != 1800 || atlas.height != 400) throw new InvalidDataException("CherryBolt.png");
                atlas.wrapMode = TextureWrapMode.Clamp;
                atlas.filterMode = FilterMode.Bilinear;
                for (int i=0;i<10;i++)
                    frames[i]=Sprite.Create(atlas,new Rect(i%5*360,200-i/5*200,360,200),
                        new Vector2(.5f,.44f),64f,0,SpriteMeshType.FullRect,Vector4.zero,false);
#if SLASH50
#if INK57
                if(!ImageConversion.LoadImage(arts,File.ReadAllBytes(Path.Combine(directory,"NailArts.png")),true)
                    || arts.width!=3360 || arts.height!=3680)throw new InvalidDataException("NailArts.png");
                if(!ImageConversion.LoadImage(slash,File.ReadAllBytes(Path.Combine(directory,"MintSlash.png")),true)
                    || slash.width!=4032 || slash.height!=2048)throw new InvalidDataException("MintSlash.png");
                arts.wrapMode=slash.wrapMode=TextureWrapMode.Clamp;
                arts.filterMode=slash.filterMode=FilterMode.Bilinear;
                for(int i=0;i<19;i++){
                    int j=i<6?i:i<13?i-6:i-13;
                    int w=i<6?1024:i<13?1408:1120,h=i<6?640:i<13?320:240;
                    int cols=i<13?2:3,top=i<6?0:i<13?1920:3200;
                    frames[46+i]=Sprite.Create(arts,new Rect(j%cols*w,3680-top-(j/cols+1)*h,w,h),
                        new Vector2(.5f,.5f),128f,0,SpriteMeshType.FullRect,Vector4.zero,false);
                }
                for(int i=0;i<28;i++)
                    frames[10+i]=Sprite.Create(slash,new Rect(i%7*576,1536-i/7*512,576,512),
                        new Vector2(184f/288f,.5f),128f,0,SpriteMeshType.FullRect,Vector4.zero,false);
#else
                int slashRows=4;
#if EDGE53
                slashRows=8;
                if(!ImageConversion.LoadImage(arts,File.ReadAllBytes(Path.Combine(directory,"NailArts.png")),true)
                    || arts.width!=1408 || arts.height!=3360)throw new InvalidDataException("NailArts.png");
                arts.wrapMode=TextureWrapMode.Clamp;
                for(int i=0;i<19;i++)
                    frames[46+i]=Sprite.Create(arts,new Rect(i%2*704,3024-i/2*336,704,336),
                        new Vector2(.5f,.5f),64f,0,SpriteMeshType.FullRect,Vector4.zero,false);
#endif
                if (!ImageConversion.LoadImage(slash,File.ReadAllBytes(Path.Combine(directory,"MintSlash.png")),true)
                    || slash.width!=2016 || slash.height!=256*slashRows) throw new InvalidDataException("MintSlash.png");
                slash.wrapMode=TextureWrapMode.Clamp;
                slash.filterMode=FilterMode.Bilinear;
                for(int i=0;i<7*slashRows;i++)
                    frames[i<28?10+i:65+i-28]=Sprite.Create(slash,new Rect(i%7*288,slash.height-256-i/7*256,288,256),
                        new Vector2(184f/288f,.5f),64f,0,SpriteMeshType.FullRect,Vector4.zero,false);
#endif
#endif
#if BELL52
                if(!ImageConversion.LoadImage(bells,File.ReadAllBytes(Path.Combine(directory,"MintBell.png")),true)
                    || bells.width!=768 || bells.height!=384)throw new InvalidDataException("MintBell.png");
                bells.wrapMode=TextureWrapMode.Clamp;
                for(int i=0;i<8;i++)
                    frames[38+i]=Sprite.Create(bells,new Rect(i%4*192,192-i/4*192,192,192),
                        new Vector2(.5f,13f/96f),128f,0,SpriteMeshType.FullRect,Vector4.zero,false);
                charge=new BellCharge(directory);
#endif
                hooks.Patch(AccessTools.DeclaredMethod(typeof(tk2dSprite),"UpdateMaterial"),
                    postfix:new HarmonyMethod(AccessTools.DeclaredMethod(typeof(Bolt49),"Track")));
                active=this;
            }
            catch { Dispose(); throw; }
        }

        static int Index(tk2dSprite s)
        {
            if (s.Collection==null) return -1;
            string group=s.Collection.spriteCollectionName;
#if SLASH50
            if(group=="Knight" && s.CurrentSprite!=null)
            {
#if BELL52
                string key=s.CurrentSprite.name;
                if(key!=null && key.Length=="superdash_crystal0000".Length &&
                   key.StartsWith("superdash_crystal000",StringComparison.Ordinal)){
                    int n=key[key.Length-1]-'0';
                    if(n>=0 && n<8)return 38+n;
                }
#endif
                return SlashRule.Resolve(s.CurrentSprite.name);
            }
#endif
            if (group!="Spell Effects" && group!="Spell Effects Neutral") return -1;
            return s.CurrentSprite==null ? -1 : BoltRule.Resolve(group,s.CurrentSprite.name,s.gameObject.name);
        }

        static void Track(tk2dSprite __instance)
        {
            if (active==null || active.views.ContainsKey(__instance) || Index(__instance)<0) return;
            active.Register(__instance);
        }

        void Register(tk2dSprite sprite)
        {
            var original=sprite.GetComponent<MeshRenderer>();
            if (original==null) return;
            var view=new View{Source=sprite,Original=original};
#if EDGE53
            view.Animator=sprite.GetComponent<tk2dSpriteAnimator>();
#endif
            views.Add(sprite,view);
        }

#if SLASH50
        // The first two frames are empty. A later sprite ID change can reuse the same material.
        internal void WatchAttacks(HeroController hero)
        {
            foreach(var s in hero.GetComponentsInChildren<tk2dSprite>(true))
                if(s.gameObject!=hero.gameObject && !views.ContainsKey(s) &&
                   s.Collection!=null && s.Collection.spriteCollectionName=="Knight") Register(s);
        }
#endif

        internal void Tick(bool preserve)
        {
#if BELL52
            charge.Update(preserve?null:HeroController.UnsafeInstance);
#endif
            foreach (var pair in views)
            {
                View v=pair.Value;
                var s=v.Source;
                var src=v.Original;
                if (s==null || src==null)
                {
                    v.Hide();
                    if (v.Visual!=null) Object.Destroy(v.Visual.gameObject);
                    dead.Add(pair.Key);
                    continue;
                }
                int index=preserve || !src.enabled || !src.gameObject.activeInHierarchy ||
                    (src.forceRenderingOff && !v.Hidden) ? -1 : Index(s);
                if (index<0) { v.Hide(); continue; }
#if EDGE53 && !INK57
                // Only the repeated frames of the native swing get a second drawing.
                if(index>=10 && index<38 && v.Animator!=null){
                    int slot=v.Animator.CurrentFrame;
                    var clip=v.Animator.CurrentClip;
                    if((slot==3 || slot==5) && clip!=null && clip.frames!=null &&
                        slot<clip.frames.Length && clip.frames[slot].spriteId==s.spriteId &&
                        clip.frames[slot-1].spriteId==s.spriteId)index+=55;
                }
#endif
                if (v.Visual==null)
                {
                    var go=new GameObject(index<10?"Hazel cherry bolt":index>=38 && index<46?"Hazel mint bell":"Hazel nail arc");
                    go.transform.SetParent(src.transform,false);
                    v.Visual=go.AddComponent<SpriteRenderer>();
                }
                var dst=v.Visual;
                dst.sprite=frames[index];
                dst.gameObject.layer=src.gameObject.layer;
                dst.sortingLayerID=src.sortingLayerID;
                dst.sortingOrder=src.sortingOrder;
                dst.transform.localScale=s.scale;
                dst.color=new Color(1,1,1,s.color.a);
                dst.enabled=true;
                src.forceRenderingOff=true;
                v.Hidden=true;
            }
            foreach (var key in dead) views.Remove(key);
            dead.Clear();
        }

        public void Dispose()
        {
            active=null;
            hooks.UnpatchSelf();
            foreach(var v in views.Values)
            {
                v.Hide();
                if(v.Visual!=null) Object.Destroy(v.Visual.gameObject);
            }
            views.Clear();
            foreach(var frame in frames) if(frame!=null) Object.Destroy(frame);
            Object.Destroy(atlas);
#if EDGE53
            Object.Destroy(arts);
#endif
#if BELL52
            if(charge!=null)charge.Dispose();
            Object.Destroy(bells);
#endif
#if SLASH50
            Object.Destroy(slash);
#endif
        }
    }
}
