using System;
using System.IO;
using System.Collections.Generic;
using HazelKnight;
class CheckRoar62 {
 static void Main(string[] args){
  var r=new FrameRule();var p=new Dictionary<string,string>();int n=0;
  foreach(string line in File.ReadAllLines(args[0])){
   var key=line.Split('\t')[0];p.Add(key,key);r.Register(key);
  }
  foreach(var key in p.Keys){
   var f=key.Split('|');if(f[0]!="Roar Lock" && f[0]!="Idle Wind")continue;
   foreach(string clip in new[]{f[0],null,"Idle","Run","Recoil"}){
    if(r.Resolve(p,"Knight",clip,-1,0,false,f[2],false)!=key ||
       r.Resolve(p,"Knight",clip,-1,0,false,f[2],true)!=null ||
       r.Resolve(p,"Other",clip,-1,0,false,f[2],false)!=null)throw new Exception(key);
   }
   if(r.Resolve(p,"Knight",f[0],0,6,false,"idle_still_020000",false)==null ||
      r.Resolve(p,"Knight",f[0],0,6,false,"unknown",false)!=null)throw new Exception("handoff");
   n++;
  }
  if(n!=11)throw new Exception("missing poses");
  Console.WriteLine("11 held poses, mismatched clip, handoff and protected scene checks passed");
 }
}
