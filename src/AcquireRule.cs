namespace HazelKnight
{
    internal static class AcquireRule
    {
        internal static string Actor(string scene)
        {
            if(scene=="Abyss_21")return "Knight Cutscene";
            if(scene=="RestingGrounds_07" || scene=="Dream_Nailcollection")return "Knight Dummy";
            return null;
        }
        internal static int Slot(string scene,string actor,string collection,string sprite,bool protect)
        {
            if(protect || actor==null || actor!=Actor(scene) || sprite==null)return -1;
            bool wing=scene=="Abyss_21";
            if(collection!=(wing?"Knight DJump Cutscene Cln":"Dream Nail Get Cln"))return -1;
            string prefix=wing?"collect_double_jump":"collect_dream_nail";
            if(sprite.Length!=prefix.Length+4 || !sprite.StartsWith(prefix,System.StringComparison.Ordinal))return -1;
            int id;
            if(!int.TryParse(sprite.Substring(prefix.Length),System.Globalization.NumberStyles.None,
                System.Globalization.CultureInfo.InvariantCulture,out id))return -1;
            // Two overexposed frames contain only the original white flash.
            if(wing)return id>10 || id==4 || id==5 ? -1 : id;
            return id<=17 ? 11+id : -1;
        }
    }
}
