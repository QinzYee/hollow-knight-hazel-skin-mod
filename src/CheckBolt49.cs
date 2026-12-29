using System;
using HazelKnight;
class CheckBolt49
{
    static void Main(string[] rows)
    {
        if(rows.Length!=10)throw new Exception("Missing frames");
        for(int i=0;i<rows.Length;i++){
            var f=rows[i].Split('|');
            string o=i<4?"Fireball":"Fireball2 Spiral";
            if(BoltRule.Resolve(f[0],f[1],o)!=i || BoltRule.Resolve(f[0],f[1],o+"(Clone)")!=i ||
               BoltRule.Resolve(f[0],f[1],"Fireball Blast")!=-1 || BoltRule.Resolve("Knight",f[1],o)!=-1 ||
               BoltRule.Resolve(f[0],f[1]+"0",o)!=-1)throw new Exception(rows[i]);
        }
        Console.WriteLine("10 flight slots, 20 positive and 30 exclusion checks passed.");
    }
}
