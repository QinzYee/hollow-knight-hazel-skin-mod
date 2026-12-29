import json,re,collections
rows=list(map(json.loads,open('docs/v1.0/audit62/scan.jsonl',encoding='utf8')))
libs={k:v for r in rows for k,v in r[3].items()};cols={k:v for r in rows for k,v in r[4].items()}
print(len(rows),len(libs),len(cols))
print('videos',[(r[0],v[1],v[2]) for r in rows for v in r[5]])
print('cols',[(k,v) for k,v in cols.items() if re.search('knight|hero|collect|abyss dream|dream nail|shade|vessel',v,re.I)])
print('libs',[(k,len(v)) for k,v in libs.items() if any('resources.assets#20598' in c[2] or re.search('knight|hero|climb 1|DN Get|dreamer land',c[0] or '',re.I) for c in v)])
print('actors',collections.Counter((n,lib,col) for r in rows for i,n,lib,col,s in r[2] if lib=='resources.assets#20600' or col=='resources.assets#20598').most_common(35))
