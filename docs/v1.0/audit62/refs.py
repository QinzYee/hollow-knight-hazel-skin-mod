exec(open('docs/v1.0/audit62/probe.py').read().split("print(len")[0])
from pathlib import Path
g=Path('F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data')
for r in rows:
 if not r[0].startswith('level'):continue
 raw=(g/r[0]).read_bytes()
 hit=[s for s in ['DN Get 1','DN Get 2','DN Get 3','DN End','DN Item','Dreamer Lift','Dreamer Land','Look At King','Dash Down','Knight Sit','Knight Form','Knight Split','Bench HeroSit','Knight Collapse','Climb 1','Web Struggle','Web Cut'] if s.encode() in raw]
 if hit:print(r[1],hit)
print('dream',set(r[1] for r in rows if any(a[1]=='Knight Dream Arrival' for a in r[2]))^set((g.parent/'BepInEx/plugins/HazelKnight/ArrivalScenes.txt').read_text(encoding='utf-8-sig').splitlines()))
print('library uses',[(r[1],n,col,s) for r in rows for i,n,lib,col,s in r[2] if lib=='sharedassets304.assets#49'])
