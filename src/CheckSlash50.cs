using System;
using System.Collections.Generic;
using HazelKnight;
class CheckSlash50
{
    static void Main(string[] clips)
    {
        if(clips.Length!=12)throw new Exception("Missing clips");
        var seen=new HashSet<int>();
        int count=0;
        for(int i=0;i<clips.Length;i++){
            string[] keys=clips[i].Split(',');
            if(keys.Length!=(i%3==2?7:6))throw new Exception("Length");
            for(int j=0;j<keys.Length;j++){
                int actual=SlashRule.Resolve(keys[j]);
                int expected=j<2?-1:10+i/3*7+i%3*2+(j-2)/2;
                if(actual!=expected)throw new Exception(keys[j]);
                if(actual>=0)seen.Add(actual);
                count++;
            }
        }
        if(count!=76 || seen.Count!=28 || SlashRule.Resolve("Knight_idle0000")!=-1)throw new Exception("Scope");
        Console.WriteLine("12 clips, 76 slots, 28 unique visible sprites and 24 blank slots passed.");
    }
}
