exec(open('docs/v1.0/audit62/probe.py').read().split("print(len")[0])
for fn,sc,actors,*_ in rows:
 for i,n,lib,col,s in actors:
  if n in ['Knight Anim','Knight Ball','Knight Split','Knight Sit','Webbed Knight','Knight Idle','Knight Lift','Dummy','Knight Dummy'] or 'Mimic Spider Fake' in n:print(sc,i,n,lib,cols.get(col),s)
print([r[1] for r in rows if r[0].startswith('level') and any(x in r[1] for x in ('Cinematic','End','Abyss_15','Dream_Abyss','White_Palace_20'))])
print([(r[1],n) for r in rows for i,k,n in r[6] if k!='Texture2D' and re.search('^knight|^hero|dream.nail|^player|webbed.knight',n,re.I)][:45])
