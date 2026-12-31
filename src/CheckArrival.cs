using System;
using System.IO;
namespace HazelKnight {
    internal static class CheckArrival {
        static void Require(bool test) { if(!test) throw new Exception("Arrival rule failed"); }
        static void Main() {
            string[] frames=File.ReadAllLines("docs/v1.0/frames.csv");
            int seen=0,painted=0;
            const string actor="Knight Dream Arrival",clip="Warp In",collection="Knight Dream Cutscene Cln";
            foreach(string line in frames) {
                if (!line.StartsWith("48,0,Warp In,")) continue;
                string[] fields=line.Split(',');
                int frame=int.Parse(fields[3]);string sprite=fields[7];
                Require(frame==seen++);
                int result=ArrivalRule.Slot(actor,clip,fields[5],sprite,frame,false);
                int id=int.Parse(sprite.Substring(sprite.Length-4));
                Require(result==(id<2 ? -1 : id-2));
                if(result>=0)painted++;
                Require(ArrivalRule.Slot(actor,clip,collection,sprite,frame,true)<0);
                Require(ArrivalRule.Slot("Knight Dummy",clip,collection,sprite,frame,false)<0);
                Require(ArrivalRule.Slot(actor,"DN Get 1",collection,sprite,frame,false)<0);
                Require(ArrivalRule.Slot(actor,clip,"Knight",sprite,frame,false)<0);
                Require(ArrivalRule.Slot(actor,clip,collection,"other",frame,false)<0);
                Require(ArrivalRule.Slot(actor,null,null,null,-1,false)<0);
            }
            Require(seen==26 && painted==24);
            int cloakFrames=0,kept=0;
            foreach(string line in frames) {
                if(!line.StartsWith("55,"))continue;
                string[] f=line.Split(',');
                int id=int.Parse(f[7].Substring(f[7].Length-3)), pos=int.Parse(f[3]);
                int slot=ArrivalRule.CloakSlot("Abyss_10","Knight Dummy",f[2],f[5],f[7],pos,false);
#if SHADE81
                if(id==25 || id==30){
                    Require(slot==(id==25?25:26));cloakFrames++;
                    Require(ArrivalRule.CloakSlot("Abyss_10","Knight Dummy",f[2],f[5],f[7],pos+1,false)<0);
                } else
#endif
                if(id>=19 && id<=30){ Require(slot<0);kept++; }
                else { Require(slot==(id<=5 ? id-1 : id<=18 ? id-4 : id-16));cloakFrames++; }
                Require(ArrivalRule.CloakSlot("Dream_Abyss","Knight Dummy",f[2],f[5],f[7],pos,false)<0);
                Require(ArrivalRule.CloakSlot("Abyss_10","Knight Dummy",f[2],f[5],f[7],pos,true)<0);
                Require(ArrivalRule.CloakSlot("Abyss_10","Knight Dummy","Other",f[5],f[7],pos,false)<0);
                Require(ArrivalRule.CloakSlot("Abyss_10","Knight Dummy",f[2],f[5],"other",pos,false)<0);
            }
#if SHADE81
            Require(cloakFrames==28 && kept==10);
#else
            Require(cloakFrames==26 && kept==12);
#endif
            int shriek=0, native=0;
            foreach(string line in frames) {
                if(!line.StartsWith("15,"))continue;
                string[] f=line.Split(',');
                int id=int.Parse(f[7].Substring(f[7].Length-4)), pos=int.Parse(f[3]);
                int slot=ArrivalRule.AbyssSlot("Abyss_12","Cutscene Knight",f[2],f[5],f[7],pos,false);
                if(id==0 || id==1 || id==17){ Require(slot==(id==17 ? 24 : id+22));shriek++; }
                else { Require(slot<0);native++; }
                Require(ArrivalRule.AbyssSlot("Dream_Abyss","Cutscene Knight",f[2],f[5],f[7],pos,false)<0);
                Require(ArrivalRule.AbyssSlot("Abyss_12","Cutscene Knight",f[2],f[5],f[7],pos,true)<0);
                Require(ArrivalRule.AbyssSlot("Abyss_12","Knight Dummy",f[2],f[5],f[7],pos,false)<0);
                Require(ArrivalRule.AbyssSlot("Abyss_12","Cutscene Knight",f[2],f[5],f[7],pos+1,false)<0);
            }
            Require(shriek==3 && native==23);
            Console.WriteLine("Shriek: 3 custom, 23 native, scene/actor/frame guards OK.");
            Console.WriteLine("Cloak: {0} custom, {1} native, other scenes and protected actors excluded.",cloakFrames,kept);
            Console.WriteLine("Arrival: 26 frame indices, 24 character slots, two flashes. Blocked, interrupted and unrelated clips rejected.");
        }
    }
}
