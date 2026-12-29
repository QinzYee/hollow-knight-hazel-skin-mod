using System;
using System.IO;
using System.Collections.Generic;
using HazelKnight;
class CheckAcquire47
{
 static void Require(bool b,string k){if(!b)throw new Exception(k);}
 static void Main(string[] args)
 {
    var cells=new HashSet<int>();
    foreach(var line in File.ReadAllLines(args[0]+"/Acquisition.tsv"))Require(cells.Add(int.Parse(line.Split('\t')[0])),line);
    var wings=new HashSet<int>();
    foreach(var line in File.ReadAllLines(args[0]+"/WingStrips.tsv")){
        var f=line.Split('\t');int j=int.Parse(f[0]);
        Require(f.Length==12 && j>=1 && j<=9 && cells.Contains(j) && int.Parse(f[1])<int.Parse(f[2]),line);
        wings.Add(j);
    }
    var used=new HashSet<int>();
    int dn=0,dj=0,flash=0,item=0;
    foreach(string line in File.ReadAllLines("docs/v1.0/frames.csv")){
        var f=line.Split(',');
        if(f[0]!="19" && (f[0]!="48" || f[1]=="0"))continue;
        bool wing=f[0]=="19";
        string scene=wing?"Abyss_21":"RestingGrounds_07",actor=wing?"Knight Cutscene":"Knight Dummy";
        int s=AcquireRule.Slot(scene,actor,f[5],f[7],false);
        if(!wing)Require(AcquireRule.Slot("Dream_Nailcollection",actor,f[5],f[7],false)==s,line);
        Require(AcquireRule.Slot(scene,actor,f[5],f[7],true)<0 && AcquireRule.Slot("Abyss_15",actor,f[5],f[7],false)<0 &&
          AcquireRule.Slot(scene,"Knight",f[5],f[7],false)<0 && AcquireRule.Slot(scene,actor,"Knight",f[7],false)<0,line);
        if(f[2]=="DN Item"){Require(s<0,line);item++;continue;}
        int id=int.Parse(f[7].Substring(f[7].Length-4));
        if(wing && (id==4 || id==5)){Require(s<0,line);flash++;continue;}
        Require(s==(wing?id:11+id) && cells.Contains(s),line);used.Add(s);
        if(wing)dj++;else dn++;
    }
    Require(cells.SetEquals(used) && cells.Count==27 && dn==20 && dj==9 && flash==2 && item==3 && wings.Count==7,"coverage");
    Console.WriteLine("Wings 9 + 2 native flashes, Dream Nail 20 + 3 excluded item frames. All 27 cells selected.");
 }
}
