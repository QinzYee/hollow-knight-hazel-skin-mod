using System;
using System.IO;
using System.Collections.Generic;
class CheckBirth {
 static void Main(){
  var keys=new Dictionary<string,int>(); int yes=0,no=0;
  foreach(var line in File.ReadAllLines("docs/v1.0/audit62/live.csv")){
   var f=line.Split(',');
   if(f[0]!="sharedassets339.assets" || f[1]!="22")continue;
   int n=int.Parse(f[2]);string s=f[7];
   bool player=n<5 || (n>=21 && n<=23);
   if(player){yes++;if(!keys.ContainsKey(s))keys.Add(s,keys.Count);}else no++;
   foreach(var actor in new[]{"Knight Dummy","Dummy","Dummy Over"}){
    var scene=actor=="Knight Dummy"?"Abyss_15":"Dream_Abyss";
    if(HazelKnight.BirthRule.Index(scene,actor,"Abyss Dream Cln",s)!=(player?keys[s]:-1) ||
     HazelKnight.BirthRule.Index(scene,"King","Abyss Dream Cln",s)>=0 ||
     HazelKnight.BirthRule.Index("Town",actor,"Abyss Dream Cln",s)>=0 ||
     HazelKnight.BirthRule.Index(scene,actor,"Knight",s)>=0)throw new Exception(line);
   }
  }
  Console.WriteLine("Birth: {0} mapped, {1} unique cells, {2} native",yes,keys.Count,no);
  if(yes!=80 || keys.Count!=41 || no!=71)throw new Exception("count");
 }
}
