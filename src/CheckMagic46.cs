using System;
using System.IO;
using System.Collections.Generic;
using HazelKnight;
class CheckMagic46 {
 static void Check(bool ok,string why){if(!ok)throw new Exception(why);}
 static void Main(string[] args){
    var rule=new FrameRule();
    var poses=new Dictionary<string,string>();
    foreach(string line in File.ReadAllLines(args[0])){
        string k=line.Split('\t')[0];poses.Add(k,line.Substring(k.Length));rule.Register(k);
    }
    int count=0;
    const string actor="Knight Cutscene Animator";
    var lines=new List<string>();
    foreach(string line in File.ReadAllLines("docs/v1.0/frames.csv")){
        var f=line.Split(',');
        if(f[0]!="20600" || !f[2].StartsWith("Collect Magical "))continue;
        string sprite=f[7],expected=f[2]+"|"+f[3]+"|"+sprite;
        foreach(string scene in new[]{"Crossroads_ShamanTemple","Room_Fungus_Shaman","Ruins1_24","Ruins1_24_boss"}){
            string selected=rule.MagicKey(scene,actor,f[5],sprite,false);
            Check(selected!=null && poses[selected]==poses[expected],scene+expected);
            Check(rule.MagicKey(scene,actor,f[5],sprite,true)==null,expected);
            Check(rule.MagicKey(scene,"Knight Idle",f[5],sprite,false)==null,expected);
            Check(rule.MagicKey(scene,actor,"Other",sprite,false)==null,expected);
            Check(rule.MagicKey(scene,actor,f[5],"idle_still_020000",false)==null,expected);
            if(scene=="Crossroads_ShamanTemple")lines.Add(expected+"\t"+selected);
        }
        Check(rule.MagicKey("Abyss_15",actor,f[5],sprite,false)==null,expected);
        count++;
    }
    int lift=0;
    foreach(var k in poses.Keys){
        var parts=k.Split('|');
        if(parts[0]!="Dreamer Land" && parts[0]!="Dreamer Lift" && parts[0]!="Look At King")continue;
        string s=parts[2];
        Check(rule.Resolve(poses,"Knight",null,-1,0,false,s,false)==k,k);
        foreach(string scene in new[]{"Fungus1_04_boss","RestingGrounds_04","GG_Hornet_1"}){
            string a=FrameRule.CutsceneActor(scene);
            Check(a=="Knight Lift" && rule.MagicKey(scene,a,"Knight",s,false)==(parts[0]=="Look At King"?null:k),k);
            Check(rule.MagicKey(scene,a,"Other",s,false)==null && rule.MagicKey(scene,"Knight","Knight",s,false)==null && rule.MagicKey("Town",a,"Knight",s,false)==null,k);
            if(parts[0]!="Look At King")lift++;
        }
    }
    int seated=0;
    foreach(var line in File.ReadAllLines("docs/v1.0/audit62/live.csv")){
        var f=line.Split(',');
        if(f[0]!="sharedassets13.assets" || f[1]!="119" || (f[2]!="21" && f[2]!="22"))continue;
        foreach(var scene in new[]{"Room_nailmaster","Crossroads_50","Ruins_Bathhouse"}){
            var a=FrameRule.CutsceneActor(scene);
            Check(FrameRule.SitSlot(scene,a,"Quirrel",f[7])==seated,line);
            Check(FrameRule.SitSlot(scene,"Quirrel","Quirrel",f[7])<0 && FrameRule.SitSlot("Town",a,"Quirrel",f[7])<0 &&
              FrameRule.SitSlot(scene,a,"Knight",f[7])<0 && FrameRule.SitSlot(scene,a,"Quirrel","knight_sit014")<0 &&
              FrameRule.SitSlot(scene,a,"Quirrel","quirrel_idle000")<0,line);
        }
        seated++;
    }
    Check(seated==14,"sit");
    Console.WriteLine("Special sit: 14 frames x 3 scenes, negative cases passed.");
    Check(lift==30,"lift coverage");
    Check(count==39,"magic count");
    File.WriteAllLines(args[1],lines);
    Console.WriteLine("Magic: 39 positions, four scene guards, equivalent shared sprites OK.");
 }
}
