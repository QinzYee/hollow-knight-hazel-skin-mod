using System;
using System.IO;
using HazelKnight;
class CheckEncounters
{
    static void Check(bool ok,string context) { if(!ok) throw new Exception(context); }
    static void Main(string[] args)
    {
        var rule = new FrameRule();
        var lines = File.ReadAllLines(Path.Combine(args[0],"Hazel.tsv"));
        foreach(var line in lines) rule.Register(line.Split('\t')[0]);
        int hits=0;
        foreach(var line in lines)
        {
            var key=line.Split('\t')[0];
            var fields=key.Split('|');
            int actor=fields[0]=="Idle"?1:fields[0]=="LookUp"?2:
                fields[0]=="Run" || fields[0]=="Airborne"?3:0;
            if(actor==0) continue;
            var role=EncounterRule.Role("Deepnest_31","Mimic Spider Fake"+actor,"");
            Check(EncounterRule.HeroKey(rule,role,"Knight",fields[2])==key,key);
            Check(EncounterRule.HeroKey(rule,role,"Hornet Cln",fields[2])==null,key);
            hits++;
        }
        Check(hits==40,"hero clips");
        var fake=EncounterRule.Role("Deepnest_30","Mimic Spider Fake4","");
        Check(fake==EncounterRole.Idle && EncounterRule.HeroKey(rule,fake,"Hornet Cln","idle0000")==null,"Fake4");
        foreach(var scene in new[]{"Deepnest_32","GG_Nosk","GG_Nosk_V"})
        {
            Check(EncounterRule.Role(scene,"Knight Idle","Mimic Spider")==EncounterRole.Idle,scene);
            Check(EncounterRule.Role(scene,"Knight Idle","Other")==EncounterRole.None,scene);
        }
        Check(!EncounterRule.Relevant("GG_Nosk_Hornet"),"winged");
        Check(EncounterRule.Role("Town","Knight Idle","Mimic Spider")==EncounterRole.None,"scene");
        int count=0;
        foreach(string line in File.ReadAllLines(args[1]))
        {
            string[] f=line.Split('\t');
            var role=EncounterRule.Role(f[0],f[1],f[2]);
            int expected=int.Parse(f[5]);
            Check(EncounterRule.Cell(role,f[3],f[4])==expected,line);
            Check(EncounterRule.Cell(role,"Other",f[4])<0,line);
            Check(EncounterRule.Cell(EncounterRule.Role(f[0],"Hollow Shade",f[2]),f[3],f[4])<0,line);
            if(expected>=0) count++;
        }
        Console.WriteLine("40 disguise slots passed, {0} scene/sprite matches, exclusions passed",count);
    }
}
