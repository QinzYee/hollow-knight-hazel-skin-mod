#if WINGS86 || WINGS87
using System;
using UnityEngine;

namespace HazelKnight {
    internal sealed class JumpWings : IDisposable {
#if WINGS86
        // Lower-left atlas coordinates from Knight clip 99, texture 327.
        static readonly int[,] cells = {
            {1410,1915,1606,2046}, {1020,457,1291,711}, {677,422,945,710},
            {829,2,1026,361}, {1876,443,2045,718}, {1546,1110,1686,1268}
        };
        internal static Color32 Tone(Color32 c) {
            if(c.a==0) return c;
            // Linear Dodge uses near-black as empty space. Convert its
            // brightness to alpha for the isolated player's alpha-blended wings.
            int gray=(c.r*3+c.g*5+c.b*2)/10;
            int rim=Math.Max(0,c.b-Math.Max(c.r,c.g));
            int body=gray*7/10;
            int edge=Math.Min(100,rim*100/45);
            int light=Math.Min(255,Math.Max(gray,c.b)*3);
            int alpha=(c.a*light+127)/255;
            int r=(body*(100-edge)+(62+gray/3)*edge)/100;
            int g=(body*(100-edge)+(190+gray/4)*edge)/100;
            int b=(body*(100-edge)+(135+gray/3)*edge)/100;
            return new Color32((byte)r,(byte)g,(byte)b,(byte)alpha);
        }
        internal static void Recolor(Color32[] pixels,int width,int height) {
            if(width!=2048 || height!=2048) throw new InvalidOperationException("Unexpected double jump atlas");
            for(int i=0;i<6;i++)
                for(int y=cells[i,1];y<cells[i,3];y++)
                    for(int x=cells[i,0];x<cells[i,2];x++) {
                        int j=y*width+x;
                        pixels[j]=Tone(pixels[j]);
                    }
        }

#else
        private readonly WingsVfx legacy = new WingsVfx();
        private GameObject wingObject;
        private bool bound;
#endif
        ParticleSystem feathers;
        ParticleSystem.MinMaxGradient original, mixed;
        bool changed;
#if WINGS86
        MeshRenderer target;
        tk2dSprite sprite;
        Material source, local;
        Texture2D atlas;
        const float whiteShare=.82f;
#else
        const float whiteShare=.70f;
#endif
        internal void Bind(HeroController hero) {
            var node=hero.transform.Find("Effects/Double J Feather");
            if(node!=null) feathers=node.GetComponent<ParticleSystem>();
            if(feathers!=null) {
                original=feathers.main.startColor;
                var gradient=new Gradient();
                gradient.SetKeys(new[]{
                    new GradientColorKey(Color.white,0f),
                    new GradientColorKey(Color.white,whiteShare),
                    new GradientColorKey(new Color(.24f,.79f,.53f),whiteShare+.0001f),
                    new GradientColorKey(new Color(.55f,1f,.76f),1f)
                },new[]{new GradientAlphaKey(1f,0f),new GradientAlphaKey(1f,1f)});
                mixed=new ParticleSystem.MinMaxGradient(gradient);
                mixed.mode=ParticleSystemGradientMode.RandomColor;
            }
#if WINGS86
            var wing=hero.transform.Find("Effects/Double J Wings");
            if(wing==null && hero.dJumpWingsPrefab!=null) wing=hero.dJumpWingsPrefab.transform;
            if(wing==null) return;
            target=wing.GetComponent<MeshRenderer>();
            sprite=wing.GetComponent<tk2dSprite>();
            if(target==null || sprite==null) return;
            source=target.sharedMaterial;
            if(source==null || !(source.mainTexture is Texture2D)) return;
            var shader=Shader.Find("tk2d/BlendVertexColor") ?? Shader.Find("Sprites/Default");
            if(shader==null) throw new InvalidOperationException("No wing blend shader");
            atlas=WingsVfx.RecolorAtlas((Texture2D)source.mainTexture);
            local=new Material(shader){name="Hazel silver wings",mainTexture=atlas,renderQueue=source.renderQueue};
#else
            wingObject=hero.dJumpWingsPrefab;
            if(wingObject==null) {
                var wing=hero.transform.Find("Effects/Double J Wings");
                if(wing!=null) wingObject=wing.gameObject;
            }
#endif
        }
        internal void Tick(bool allow) {
            if(feathers!=null && changed!=allow) {
                var main=feathers.main;
                main.startColor=allow ? mixed : original;
                changed=allow;
            }
#if WINGS87
            if(allow!=bound && wingObject!=null) {
                bound=allow;
                if(allow) {
                    try { legacy.Attach(wingObject); }
                    catch(Exception error) { Debug.LogWarning(error); }
                } else legacy.Detach();
            }
#else
            if(local==null || target==null || sprite==null) return;
            if(allow && target.enabled && target.gameObject.activeInHierarchy &&
                sprite.Collection!=null && sprite.Collection.spriteCollectionName=="Spell Effects 2" &&
                sprite.CurrentSprite!=null && sprite.CurrentSprite.name!=null &&
                sprite.CurrentSprite.name.StartsWith("double_jump_wings",StringComparison.Ordinal)) {
                if(target.sharedMaterial!=local) {
                    source=target.sharedMaterial;
                    target.sharedMaterial=local;
                }
            } else if(target.sharedMaterial==local) target.sharedMaterial=source;
#endif
        }
        public void Dispose() {
            Tick(false);
#if WINGS87
            legacy.Dispose();
            wingObject=null; bound=false; feathers=null; changed=false;
#else
            if(local!=null) UnityEngine.Object.Destroy(local);
            if(atlas!=null) UnityEngine.Object.Destroy(atlas);
            target=null; sprite=null; local=null; source=null; atlas=null; feathers=null; changed=false;
#endif
        }
    }
}
#endif

