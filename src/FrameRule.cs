using System;
using System.Collections.Generic;

namespace HazelKnight
{
    internal sealed class FrameRule
    {
        // tk2d Once retains the last sprite while CurrentFrame reports Length.
        internal static int Displayed(int frame, int count, bool once)
        {
            return once && count > 0 && frame == count ? count - 1 : frame;
        }

        private readonly Dictionary<string,string> seated = new Dictionary<string,string>();
        private readonly Dictionary<string,string> heldCombat = new Dictionary<string,string>();
        private readonly Dictionary<string,string> enteringCombat = new Dictionary<string,string>();
        private readonly Dictionary<string,string> bySprite = new Dictionary<string,string>();
        internal string RegisteredSprite(string clip, string sprite)
        {
            string key;
            return bySprite.TryGetValue(clip+"|"+sprite, out key) ? key : null;
        }
        private readonly Dictionary<string,string> death = new Dictionary<string,string>();
        private readonly Dictionary<string,string> magic = new Dictionary<string,string>();
        private readonly Dictionary<string,string> lift = new Dictionary<string,string>();
        private readonly Dictionary<string,string> story = new Dictionary<string,string>();
        internal static string CutsceneActor(string scene)
        {
            if(scene=="Room_nailmaster" || scene=="Crossroads_50" || scene=="Ruins_Bathhouse")return "Knight Sit";
            if(scene=="Fungus1_04_boss" || scene=="RestingGrounds_04" || scene=="GG_Hornet_1")return "Knight Lift";
            return MagicScene(scene) ? "Knight Cutscene Animator" : null;
        }
        internal static int SitSlot(string scene,string actor,string collection,string sprite)
        {
            if(actor!="Knight Sit" || actor!=CutsceneActor(scene) || collection!="Quirrel" ||
               sprite==null || sprite.Length!=13 || !sprite.StartsWith("knight_sit",StringComparison.Ordinal))return -1;
            int n;
            return int.TryParse(sprite.Substring(10),System.Globalization.NumberStyles.None,
                System.Globalization.CultureInfo.InvariantCulture,out n) && n>=0 && n<14 ? n : -1;
        }
        internal static bool MagicScene(string scene)
        {
            return scene=="Crossroads_ShamanTemple" || scene=="Room_Fungus_Shaman" ||
                   scene=="Ruins1_24" || scene=="Ruins1_24_boss";
        }
        internal string MagicKey(string scene,string actor,string collection,string sprite,bool protect)
        {
            string key;
            if(actor=="Knight Lift" && actor==CutsceneActor(scene))
                return !protect && collection=="Knight" && sprite!=null && lift.TryGetValue(sprite,out key) ? key : null;
            // The cutscene FSM can stop its animator while keeping a visible cel.
            return !protect && MagicScene(scene) && actor=="Knight Cutscene Animator" &&
                collection=="Knight" && sprite!=null && magic.TryGetValue(sprite,out key) ? key : null;
        }
        internal static bool Supports(string collection,string clip)
        {
            return collection=="Knight" || (clip!=null &&
                ((collection=="Knight Slug Cln" && clip.StartsWith("Slug ",StringComparison.Ordinal)) ||
                 (collection=="Knight Dream Gate Cln" && (clip=="Sprint" || clip.StartsWith("DG ",StringComparison.Ordinal)))));
        }
        internal static string Actor(string name)
        {
            if (name==null) return null;
            if(name.EndsWith("(Clone)",StringComparison.Ordinal)) name=name.Substring(0,name.Length-7);
            switch(name) {
                case "Hero Death": case "Knight Spike Death": case "Knight Acid Death": case "Corpse Head": return name;
                default: return null;
            }
        }
        internal string DeathKey(string actor,string collection,string sprite,bool protect)
        {
            string key;
            if(protect || collection!="Knight" || sprite==null || !death.TryGetValue(sprite,out key))return null;
            switch(Actor(actor)) {
                case "Hero Death": return key.StartsWith("Death|") || key.StartsWith("Death Dream|") ? key : null;
                case "Corpse Head": return key.StartsWith("Death Head ") ? key : null;
                case "Knight Spike Death": return key.StartsWith("Spike Death|") ? key : null;
                case "Knight Acid Death": return key.StartsWith("Acid Death|") ? key : null;
                default: return null;
            }
        }
        internal void Register(string key)
        {
            string sprite = key.Substring(key.LastIndexOf('|')+1);
            string clip = key.Substring(0,key.IndexOf('|'));
            // Walljump uses different drawings for repeated jump sprites.
            if (clip!="Walljump") bySprite[clip+"|"+sprite]=key;
            switch(clip) {
                case "Dreamer Lift": case "Dreamer Land":
                    lift[sprite]=key; story[sprite]=key; break;
                case "Look At King": story[sprite]=key; break;
                case "Roar Lock": case "Idle Wind":
                    heldCombat[sprite]=key; break;
                case "Idle": case "Run": case "Land": case "Walk": case "Turn":
                case "Slash": case "SlashAlt": case "Recoil": case "Fall": case "Airborne":
                    enteringCombat[sprite]=key; break;
                case "Collect Magical 1": case "Collect Magical 2": case "Collect Magical 3":
                case "Collect Magical 3b": case "Collect Magical Fall": case "Collect Magical Land":
                    magic[sprite]=key;break;
                case "Death": case "Death Dream": case "Death Head Normal": case "Death Head Cracked":
                case "Spike Death": case "Acid Death": death[sprite]=key;break;
            }
            if (sprite.StartsWith("sit",StringComparison.Ordinal) ||
                (sprite.Length == 8 && sprite.StartsWith("wake",StringComparison.Ordinal)))
                seated[sprite] = key;
        }

        internal string Resolve<T>(Dictionary<string,T> poses, string collection, string clip,
            int frame, int count, bool once, string sprite, bool protect)
        {
            if (protect || string.IsNullOrEmpty(sprite) || !Supports(collection,clip)) return null;
            string key;
            if (clip != null)
            {
                string exact = clip+"|"+Displayed(frame,count,once)+"|"+sprite;
                if (poses.ContainsKey(exact)) return exact;
                // During a frame event the renderer can still hold another
                // cell of this same clip. Never borrow from a story or FX clip.
                if (bySprite.TryGetValue(clip+"|"+sprite,out key)) return key;
            }
            // The visible cel and CurrentClip may switch on different ticks.
            if (collection=="Knight") {
                if (clip==null && story.TryGetValue(sprite,out key)) return key;
                if (heldCombat.TryGetValue(sprite,out key)) return key;
                if ((clip=="Roar Lock" || clip=="Idle Wind") &&
                    enteringCombat.TryGetValue(sprite,out key)) return key;
            }
            // A bench FSM may hold the sprite after playback stops. Never
            // carry the previous pose over to a different visible sprite.
            return collection=="Knight" && seated.TryGetValue(sprite,out key) ? key : null;
        }
    }
}
