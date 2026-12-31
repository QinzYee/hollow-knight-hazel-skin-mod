namespace HazelKnight
{
    internal static class ArrivalRule
    {
        // Cells 0-21 belong to Shade Cloak. The last three hold the visible
        // masks of the Shriek acquisition. Leave every void-only cel native.
        internal static int AbyssSlot(string scene,string actor,string clip,string collection,string sprite,int frame,bool protect)
        {
            if (scene!="Abyss_12") return CloakSlot(scene,actor,clip,collection,sprite,frame,protect);
            if (protect || actor!="Cutscene Knight" || collection!="Collect Scream 2 Cln") return -1;
            if (clip=="Orb" && frame==0 && sprite=="collect_scream_level_020000") return 22;
            if (clip=="Orb" && frame==1 && sprite=="collect_scream_level_020001") return 23;
            if (clip=="Return" && frame==8 && sprite=="collect_scream_level_020017") return 24;
            return -1;
        }
        internal static int CloakSlot(string scene,string actor,string clip,string collection,string sprite,int frame,bool protect)
        {
            if (protect || scene!="Abyss_10" || actor!="Knight Dummy" ||
                collection!="Shadow Dash Collect Cln" || frame<0) return -1;
#if SHADE81
            if(clip=="Emerge 2" && frame==3 && sprite=="collect_shadow_dash025")return 25;
            if(clip=="Emerge 2" && frame==8 && sprite=="collect_shadow_dash030")return 26;
#endif
            int id;
            switch(clip)
            {
                case "Fall": if(frame>4)return -1; id=1+frame; break;
                case "Shake": case "Shaking": if(frame>2)return -1; id=frame==2 ? 5 : 9+frame; break;
                case "Emerge": if(frame>7)return -1; id=11+frame; break;
                case "Emerge 2": if(frame<9 || frame>10)return -1; id=22+frame; break;
                case "Rise": if(frame>4)return -1; id=33+frame; break;
                default: return -1;
            }
            if(sprite!="collect_shadow_dash"+id.ToString("D3",System.Globalization.CultureInfo.InvariantCulture))return -1;
            return id<=5 ? id-1 : id<=18 ? id-4 : id-16;
        }
        internal static int Slot(string actor,string clip,string collection,string sprite,int frame,bool protect)
        {
            if (protect || actor!="Knight Dream Arrival" || clip!="Warp In" ||
                collection!="Knight Dream Cutscene Cln" || frame<2 || frame>25) return -1;
            int id=frame<13 ? frame : (frame<=20 ? 13 : frame-7);
            if (sprite!="dream_teleport"+id.ToString("D4",System.Globalization.CultureInfo.InvariantCulture)) return -1;
            return id-2;
        }
    }
}
