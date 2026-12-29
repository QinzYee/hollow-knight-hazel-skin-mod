exec(open('docs/v1.0/audit62/probe.py').read().split("print(len")[0])
for k,v in libs.items():
 if k in ('sharedassets304.assets#49','sharedassets13.assets#119','sharedassets180.assets#84','sharedassets407.assets#264'):print(k,' '.join('%s(%s)'%(c[0],c[1]) for c in v if c[1]))
print([v for k,v in cols.items() if re.search('cutscene|cinema|dream|player|protag|bench|ending|void|slug|hero|wake|godseeker',v,re.I)])
print([r[5] for r in rows if r[5]][0])
