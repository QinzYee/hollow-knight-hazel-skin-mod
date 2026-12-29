using System;
using HazelKnight;
class CheckArts53 {
 static void Main(string[] clips){
    int[][] map={
        new[]{-1,-1,-1,-1,-1,-1,46,46,47,47,48,48,49,49,50,51},
        new[]{52,53,54,55,56,57,58},
        new[]{59,60,61,62,63},new[]{64}
    };
    if(clips.Length!=4)throw new Exception("Missing sword clip");
    for(int i=0;i<4;i++){
        string[] names=clips[i].Split(',');
        if(names.Length!=map[i].Length)throw new Exception("Frame count");
        for(int j=0;j<names.Length;j++)if(SlashRule.Resolve(names[j])!=map[i][j])throw new Exception(names[j]);
    }
    foreach(string s in new[]{"charge_slash0001","dash_slash0003","cyclone_slash0004","first_charge_effect0000","nail_charge_effect0001"})
        if(SlashRule.Resolve(s)!=-1)throw new Exception(s);
    Console.WriteLine("29 nail art slots passed, poses and charge effects excluded.");
 }
}
