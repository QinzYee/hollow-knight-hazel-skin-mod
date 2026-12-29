namespace HazelKnight
{
    internal static class BoltRule
    {
        internal static int Resolve(string group,string key,string obj)
        {
            if (group=="Spell Effects" && (obj=="Fireball" || obj=="Fireball(Clone)"))
            {
                switch(key)
                {
                    case "fireball_v020000": return 0;
                    case "fireball_v020001": return 1;
                    case "fireball_v020002": return 2;
                    case "fireball_v020003": return 3;
                }
            }
            if (group=="Spell Effects Neutral" && (obj=="Fireball2 Spiral" || obj=="Fireball2 Spiral(Clone)"))
            {
                switch(key)
                {
                    case "single_fireball0000": return 4;
                    case "single_fireball0001": return 5;
                    case "single_fireball0002": return 6;
                    case "single_fireball0003": return 7;
                    case "single_fireball0004": return 8;
                    case "single_fireball0005": return 9;
                }
            }
            return -1;
        }
    }
}
