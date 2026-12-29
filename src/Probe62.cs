using System;
using System.IO;
using System.Reflection;
using System.Collections.Generic;
class Probe62 {
 static Assembly a;
 static object Call(string t,object obj,string name,params object[] args){
  var m=a.GetType("HazelKnight."+t).GetMethod(name,BindingFlags.Static|BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public);
  if(m.IsGenericMethodDefinition)m=m.MakeGenericMethod(typeof(string));
  return m.Invoke(obj,args);
 }
 static void Main(string[] args){
  string game=args[0],dir=game+"/BepInEx/plugins/HazelKnight";
  AppDomain.CurrentDomain.AssemblyResolve+=(o,e)=>{
   foreach(var p in new[]{game+"/BepInEx/core",game+"/hollow_knight_Data/Managed"}){
    var f=p+"/"+new AssemblyName(e.Name).Name+".dll";if(File.Exists(f))return Assembly.LoadFrom(f);
   }return null;
  };
  a=Assembly.Load(File.ReadAllBytes(dir+"/HazelKnight.dll"));
  var rule=Activator.CreateInstance(a.GetType("HazelKnight.FrameRule"),true);
  var poses=new Dictionary<string,string>();
  foreach(var line in File.ReadAllLines(dir+"/Hazel.tsv")){
   var key=line.Split('\t')[0];poses.Add(key,key);Call("FrameRule",rule,"Register",key);
  }
  var list=new List<string>{"library\tslot\tclip\tframe\tsprite\tresult\talternate"};
  foreach(var line in File.ReadAllLines("docs/v1.0/frames.csv")){
   var f=line.Split(',');if(f[0]=="library")continue;
   int i=int.Parse(f[3]);string n=f[2],s=f[7],c=f[5];object k=null,alt=null;
   if(f[0]=="20600")k=Call("FrameRule",rule,"Resolve",poses,c,n,i,0,false,s,false);
   if(f[0]=="48" && n=="Warp In")k=Call("ArrivalRule",null,"Slot","Knight Dream Arrival",n,c,s,i,false);
   if(f[0]=="48" && n!="Warp In"){
    k=Call("AcquireRule",null,"Slot","RestingGrounds_07","Knight Dummy",c,s,false);
    alt=Call("AcquireRule",null,"Slot","Dream_Nailcollection","Knight Dummy",c,s,false);
   }
   if(f[0]=="19")k=Call("AcquireRule",null,"Slot","Abyss_21","Knight Cutscene",c,s,false);
   if(f[0]=="55"||f[0]=="15")k=Call("ArrivalRule",null,"AbyssSlot",f[0]=="55"?"Abyss_10":"Abyss_12",f[0]=="55"?"Knight Dummy":"Cutscene Knight",n,c,s,i,false);
   list.Add(f[0]+"\t"+f[1]+"\t"+n+"\t"+i+"\t"+s+"\t"+k+"\t"+alt);
  }
  File.WriteAllLines(args[1]+"/runtime.tsv",list);
  foreach(string scene in new[]{"Dream_Abyss","Abyss_15","White_Palace_20","Town"})Console.WriteLine(scene+" blocked="+Call("HazelPlugin",null,"PreserveScene",scene));
 }
}
