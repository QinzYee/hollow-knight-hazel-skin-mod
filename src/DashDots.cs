#if DOTS85
using System;
using UnityEngine;

namespace HazelKnight {
    internal sealed class DashDots : IDisposable {
        ParticleSystem system;
        ParticleSystemRenderer renderer;
        ParticleSystem.MinMaxGradient original, palette;
        Material source, local;
        Texture2D mask;
        bool applied;

        // The native 28x28 dot is pure black, so a tint alone cannot color it.
        // Keep the native alpha in memory and let particle vertex colors supply RGB.
        static Texture2D AlphaMask(Texture texture) {
            var saved = RenderTexture.active;
            var temp = RenderTexture.GetTemporary(texture.width,texture.height,0,RenderTextureFormat.ARGB32);
            Texture2D copy=null;
            try {
                Graphics.Blit(texture,temp);
                RenderTexture.active=temp;
                copy=new Texture2D(texture.width,texture.height,TextureFormat.RGBA32,texture.mipmapCount>1);
                copy.ReadPixels(new Rect(0,0,texture.width,texture.height),0,0,false);
                var pixels=copy.GetPixels32();
                for(int i=0;i<pixels.Length;i++) pixels[i]=new Color32(255,255,255,pixels[i].a);
                copy.SetPixels32(pixels);
                copy.wrapMode=texture.wrapMode;
                copy.filterMode=texture.filterMode;
                copy.Apply(true,true);
                return copy;
            } catch {
                if(copy!=null) UnityEngine.Object.Destroy(copy);
                throw;
            } finally {
                RenderTexture.active=saved;
                RenderTexture.ReleaseTemporary(temp);
            }
        }

        internal void Bind(Transform hero) {
            var node=hero.Find("Effects/Shadow Dash Blobs");
            if(node==null) return;
            system=node.GetComponent<ParticleSystem>();
            renderer=node.GetComponent<ParticleSystemRenderer>();
            if(system==null || renderer==null) return;
            source=renderer.sharedMaterial;
            if(source==null || source.mainTexture==null) return;
            mask=AlphaMask(source.mainTexture);
            local=new Material(source){name="Hazel dash dots",mainTexture=mask};
            original=system.main.startColor;
            var g=new Gradient();
            // RandomColor samples once per emission. A narrow boundary keeps
            // the original black solid, with a muted jade-to-mint green range.
            g.SetKeys(new[]{
                new GradientColorKey(Color.black,0f),
                new GradientColorKey(Color.black,.82f),
                new GradientColorKey(new Color(.20f,.59f,.43f),.8201f),
                new GradientColorKey(new Color(.54f,.94f,.75f),1f)
            },new[]{new GradientAlphaKey(1f,0f),new GradientAlphaKey(1f,1f)});
            palette=new ParticleSystem.MinMaxGradient(g);
            palette.mode=ParticleSystemGradientMode.RandomColor;
        }
        internal void Tick(bool allow) {
            if(local==null || renderer==null || system==null || allow==applied) return;
            if(allow && system.particleCount!=0) return;
            var main=system.main;
            if(allow) {
                if(renderer.sharedMaterial!=source) return;
                main.startColor=palette;
                renderer.sharedMaterial=local;
            } else {
                if(renderer.sharedMaterial==local) renderer.sharedMaterial=source;
                main.startColor=original;
            }
            applied=allow;
        }
        public void Dispose() {
            Tick(false);
            if(local!=null) UnityEngine.Object.Destroy(local);
            if(mask!=null) UnityEngine.Object.Destroy(mask);
            local=null; mask=null; renderer=null; system=null; source=null; applied=false;
        }
    }
}
#endif
