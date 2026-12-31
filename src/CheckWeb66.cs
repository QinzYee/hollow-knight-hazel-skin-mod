using System;
using System.IO;
using HazelKnight;
class CheckWeb {
 static void Main(){
  int count=0,unique=0;
  var cells=new System.Collections.Generic.Dictionary<string,int>();
  foreach(var line in File.ReadAllLines("docs/v1.0/audit62/live.csv")){
   var f=line.Split(',');
   if(f[0]!="sharedassets304.assets" || f[1]!="49")continue;
   string s=f[7],a=int.Parse(f[2])<6?"Knight Anim":"Webbed Knight",c="Spider Cutscene Cln";
   if(!cells.ContainsKey(s))cells.Add(s,unique++);
   if(WebRule.Index(WebRule.Scene,a,c,s)!=cells[s] || WebRule.Index("Town",a,c,s)>=0 ||
    WebRule.Index(WebRule.Scene,a,"Knight",s)>=0 || WebRule.Index(WebRule.Scene,a=="Knight Anim"?"Webbed Knight":"Knight Anim",c,s)>=0)
     throw new Exception(s);
   count++;
  }
  if(count!=34 || unique!=25)throw new Exception("Web count");
  Console.WriteLine("Web: 34 positions, 25 cells, both actors and negative cases OK");
 }
}
