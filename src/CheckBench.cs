using System;
using System.IO;
using System.Collections.Generic;
using HazelKnight;
class CheckBench {
    static void Require(bool v,string msg) {if(!v)throw new Exception(msg);}
    static void Main(string[] args) {
        var poses=new Dictionary<string,string>();
        var rule=new FrameRule();
        foreach(string line in File.ReadAllLines(args[0])) {
            string key=line.Split('\t')[0];
            poses.Add(key,line.Substring(key.Length));rule.Register(key);
        }
        var bench=new HashSet<string>(new[]{"Sit","Sit Lean","Sit Idle","Get Off","Sit Fall Asleep","Sitting Asleep","Wake","Respawn Wake","Wake To Sit","Sit Map Open","Sit Map Close","Map Update"});
        var lengths=new Dictionary<string,int>();
        var once=new HashSet<string>();
        foreach(string line in File.ReadAllLines("docs/v1.0/clips.csv")){
            string[] f=line.Split(',');
            if(f[1]!="20600" || !bench.Contains(f[3]))continue;
            lengths.Add(f[3],int.Parse(f[7]));
            if(f[5]=="2")once.Add(f[3]);
        }
        int checks=0,holds=0;
        var log=new List<string>();
        foreach(string line in File.ReadAllLines("docs/v1.0/frames.csv")){
            string[] f=line.Split(',');
            if(f[0]!="20600" || !bench.Contains(f[2]))continue;
            string n=f[2],sprite=f[7],key=n+"|"+f[3]+"|"+sprite;
            int frame=int.Parse(f[3]),count=lengths[n];
            Require(rule.Resolve(poses,"Knight",n,frame,count,once.Contains(n),sprite,false)==key,key);
            Require(rule.Resolve(poses,"Knight",n,frame,count,once.Contains(n),sprite,true)==null,"protected");
            checks++;
            if(sprite.StartsWith("sit")||sprite.StartsWith("wake")){
                string held=rule.Resolve(poses,"Knight",null,-1,0,false,sprite,false);
                Require(held!=null && poses[key]==poses[held],"stopped "+key);
                Require(rule.Resolve(poses,"Knight",null,-1,0,false,sprite,true)==null,"protected stopped");
                Require(rule.Resolve(poses,"Other",null,-1,0,false,sprite,false)==null,"collection");
            }
            if(frame+1==count && once.Contains(n)){
                string old=n+"|"+count+"|"+sprite;
                string fixedKey=rule.Resolve(poses,"Knight",n,count,count,true,sprite,false);
                Require(!poses.ContainsKey(old) && fixedKey==key,old);
                log.Add(old+"\t"+fixedKey);holds++;
            }
        }
        Require(rule.Resolve(poses,"Knight","Sit",3,3,true,"idle_still_020000",false)==null,"stale");
        Require(rule.Resolve(poses,"Knight","Sit",3,3,true,"wake_up_ground0009",false)==null,"unrelated");
        Require(FrameRule.Displayed(3,3,false)==3 && FrameRule.Displayed(3,3,true)==2,"wrap");
        Require(lengths.Count==12 && holds==10 && checks==77,"coverage "+checks);
        File.WriteAllLines(args[1],log);
        Console.WriteLine("Bench: {0} valid mappings, {1} held ends, null clips and protected scenes OK",checks,holds);
    }
}
