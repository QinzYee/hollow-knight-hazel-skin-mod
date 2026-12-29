exec(open('docs/v1.0/audit62/probe.py').read().split("print(len")[0])
print(len(rows))
for k,v in libs.items():
 if k in ['resources.assets#21131','resources.assets#20961','sharedassets13.assets#119','sharedassets180.assets#84','sharedassets407.assets#264'] or (k!='resources.assets#20600' and any('resources.assets#20598' in c[2] for c in v)):print(k,[(n,s,c) for n,s,c in v if 'resources.assets#20598' in c or re.search('knight|hero|climb 1|DN Get|dreamer land',n or '',re.I)][:12],v[:2])
for fn,sc,actors,*_ in rows:
 for i,n,lib,col,s in actors:
  if (col=='resources.assets#20598' or lib=='resources.assets#20600' or col=='sharedassets339.assets#23' or re.search('knight (dummy|lift|idle|cutscene)|cutscene knight|hero (anim|dummy)',n,re.I)) and (not sc.endswith('.assets') or 'Knight' in n):print(sc,i,n,lib,col,s)
print('missing',set(range(501))-set(int(r[0][5:]) for r in rows if r[0].startswith('level')))
