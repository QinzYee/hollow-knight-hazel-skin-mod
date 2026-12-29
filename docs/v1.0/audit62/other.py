exec(open('docs/v1.0/audit62/probe.py').read().split("print(len")[0])
for fn,sc,actors,*_ in rows:
 for i,n,lib,col,s in actors:
  if lib=='sharedassets339.assets#22' or 'Knight Dream Arrival'!=n and (lib=='sharedassets242.assets#48' or sc in ('Dream_Abyss','White_Palace_20','Abyss_15') and (lib or col)) and 'sibling' not in n.lower():print(sc,n,lib,col,s)
print('others',collections.Counter(n for r in rows for i,n,lib,col,s in r[2] if col=='resources.assets#20598' or lib=='resources.assets#20600'))
print('other clip candidates',[(k,cols.get(k)) for k in ['sharedassets13.assets#121','sharedassets180.assets#78','sharedassets407.assets#267','resources.assets#23808']])
print('files',[(r[1],v[1],v[3]) for r in rows for v in r[5]])
print('other objects',collections.Counter(n for r in rows for i,n,lib,col,s in r[2] if re.search('(^| )knight($| )|^hero ',n,re.I)).most_common(60))
