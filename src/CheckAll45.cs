using System;
using System.IO;
using System.Collections.Generic;
using HazelKnight;
class CheckAll45 {
 static void Check(bool ok,string why){if(!ok)throw new Exception(why);}
 static void Main(string[] args){
  var rule=new FrameRule();
  var poses=new Dictionary<string,string>();
  foreach(var line in File.ReadAllLines(args[0])){
   var key=line.Split('\t')[0];poses.Add(key,line.Substring(key.Length));rule.Register(key);
  }
  var actors=new Dictionary<string,string>{{"Death","Hero Death"},{"Death Dream","Hero Death"},{"Death Head Normal","Corpse Head"},{"Death Head Cracked","Corpse Head"},{"Spike Death","Knight Spike Death"},{"Acid Death","Knight Acid Death"}};
  var seen=new HashSet<string>();
  var report=new List<string>{"slot\tkey\tcollection\tresolved\tactor"};
  int held=0,death=0,extra=0;
  foreach(var line in File.ReadAllLines(args.Length>2 ? args[2] : "docs/v1.0/frames.csv")){
   var f=line.Split(',');if(f[0]!=(args.Length>2 ? "19580" : "20600"))continue;
   string n=f[2],s=f[7],c=f[5],key=n+"|"+f[3]+"|"+s,actor;
   int i=int.Parse(f[3]);
   string hit=rule.Resolve(poses,c,n,i,0,false,s,false);
   Check(rule.Resolve(poses,c,n,i,0,false,s,true)==null,key);
   if(poses.ContainsKey(key)){
    Check(hit==key,key);seen.Add(key);
    Check(rule.Resolve(poses,c,n,i+1,i+1,true,s,false)==key,"end "+key);
    if(n!="Walljump"){
     var delayed=rule.Resolve(poses,c,n,-1,0,false,s,false);
     // The five recovery frames share one tk2d sprite. Without a valid
     // frame index the last held pose is the only stable fallback.
     if((n=="Shadow Dash Down" || n=="Shadow Dash Down Sharp") && i>=6 && poses[n+"|6|"+s]!=poses[n+"|10|"+s]){
      Check(delayed==n+"|10|shadow_dash_down0006","hold "+key);
      Check(rule.Resolve(poses,c,n,11,11,true,s,false)==delayed,"once "+key);
     }else Check(delayed!=null && poses[delayed]==poses[key],"delay "+key);
     held++;
    }
   }else if(hit!=null){Console.WriteLine("fallback "+key);extra++;}
   if(actors.TryGetValue(n,out actor)){
    foreach(var suffix in new[]{"","(Clone)"}){
     var k=rule.DeathKey(actor+suffix,c,s,false);
     Check(k!=null && poses[k]==poses[key],"actor "+key);
    }
    Check(rule.DeathKey(actor,c,s,true)==null && rule.DeathKey("Other",c,s,false)==null && rule.DeathKey(actor,"Other",s,false)==null,key);
    foreach(var other in actors.Values)if(other!=actor)Check(rule.DeathKey(other,c,s,false)==null,key);
    death++;
   }
   report.Add(f[1]+"\t"+key+"\t"+c+"\t"+hit+"\t"+actor);
  }
  File.WriteAllLines(args[1],report);
  Console.WriteLine("Library {0}, direct {1}/{2}, delayed {3}, separate death {4}, other fallback {5}",report.Count-1,seen.Count,poses.Count,held,death,extra);
  Check(seen.Count==poses.Count && death==42 && extra==0,"coverage");
 }
}
