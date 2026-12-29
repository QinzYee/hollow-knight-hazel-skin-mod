using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using HazelKnight;

// Compile with PoseSelection.cs alone. These are the only Unity calls it uses.
namespace UnityEngine
{
    internal static class Mathf
    {
        public static float Min(float a, float b) { return Math.Min(a,b); }
        public static float Max(float a, float b) { return Math.Max(a,b); }
        public static int Min(int a, int b) { return Math.Min(a,b); }
        public static int Max(int a, int b) { return Math.Max(a,b); }
        public static float Abs(float a) { return Math.Abs(a); }
    }
}

class MotionCheck
{
    static HashSet<string> available;
    static void Check(bool valid, string message)
    {
        if (!valid) throw new InvalidDataException(message);
    }
    static string[] Sequence(string clip, int count, bool air = false, string sprites = "")
    {
        var frames = new string[count];
        var source = sprites.Split(' ');
        for (int i=0; i<count; ++i)
        {
            var motion = PoseSelection.Select(clip,i,count,source.Length == count ? source[i] : "",0,air);
            Check(available.Contains(motion.Name), clip + " missing frame " + i + " " + motion.Name);
            frames[i] = motion.Name;
        }
        Console.WriteLine((air ? "Air " : "") + clip + "\t" + string.Join(" ", frames));
        return frames;
    }
    static void Main(string[] args)
    {
        available = new HashSet<string>(File.ReadLines(args[0]).Select(line => line.Split('\t')[0]));
        foreach (string key in PoseSelection.RequiredPoses) Check(available.Contains(key),key);
        var run = Sequence("Run",13);
        Check(run.Skip(6).Distinct().Count()==7,"Run loop");
        Sequence("Sprint",10);
        Sequence("Run To Idle",6);
        Sequence("Turn",2);
        Sequence("TurnToIdle",11);
        Sequence("Land",3);
        Sequence("HardLand",10);
        Sequence("Super Hard Land",4);
        Sequence("Dash",12);
        Sequence("Dash To Idle",4);
        Sequence("Dash To Idle",4,true);
        var moving = Enumerable.Range(0,4).Select(i=>PoseSelection.DashExit(i,false,true).Name).ToArray();
        Check(moving.All(available.Contains) && moving[1]=="dash_step","moving dash");
        Console.WriteLine("Dash Run\t"+string.Join(" ",moving));
        foreach (bool air in new[]{false,true})
        {
            var hit = Sequence("Slash",15,air);
            var alt = Sequence("SlashAlt",15,air);
            Check(hit[1]!=alt[1] && hit[3]!=alt[3] && hit[5]==(air ? "air_fall" : "idle") && alt[5]==hit[5],"strike");
            string prefix = air ? "mid_" : "";
            Check(hit[2]==prefix+"slash_fold" && alt[1]==prefix+"reverse_hit"
                && alt[2]==prefix+"reverse_end","sweep timing");
            Check(!PoseSelection.IsAttackTail("SlashAlt",2)
                && PoseSelection.IsAttackTail("SlashAlt",3),"running recovery");
            Sequence("UpSlash",15,air);
            Sequence("Recoil",8,air);
        }
        Sequence("Idle Hurt",12);
        var jump = Sequence("Airborne",12);
        Sequence("Double Jump",8);
        var wall = Sequence("Walljump",9);
        Check(wall[3]==jump[3] && wall[8]==jump[5],"wall jump");
        Check(Sequence("Fall",6).SequenceEqual(jump.Skip(6)),"fall");
        Check(Sequence("Map Walk",8).Distinct().Count()==8,"map");
        Sequence("Idle Wind",5);
        Sequence("LookUp",6);
        Sequence("LookDown",6);
        Sequence("LookUpEnd",3);
        Sequence("LookDownEnd",2);
        Sequence("Sit",3);
        Sequence("Sit Lean",3);
        Sequence("Sit Fall Asleep",2);
        Sequence("Sitting Asleep",1);
        Sequence("Sit Map Open",4);
        Check(Sequence("Sit Map Close",5)[4]=="sit","map close");
        Sequence("Wake To Sit",9,false,"wake0001 wake0002 wake0003 wake0004 wake0004 wake0004 wake0004 wake0004 wake0004");
        Check(Sequence("Get Off",5,false,"sit0003 sit0004 land0000 land0001 land0002")[4]=="idle","get off");
    }
}
