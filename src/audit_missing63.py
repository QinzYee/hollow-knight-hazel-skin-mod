import json,sys,base64,csv
from pathlib import Path
from native_v1 import read_clips
g=Path(sys.argv[1]);out=Path('result_show/1.0/audit62')
rows=list(csv.DictReader(open('docs/v1.0/frames.csv',encoding='utf-8-sig')))
from collections import Counter
slots=[73,79,100,110,111,116,120,122,148,164,165,170,171,206,208,212]
_,raw=read_clips(g,slots)
hits=set(r.split('\t')[0] for r in open(g.parent/'BepInEx/plugins/HazelKnight/Hazel.tsv',encoding='utf-8-sig'))
data=[]
for (n,i),(a,x,y,s) in raw.items():
 if f'{n}|{i}|{s}' not in hits and s not in [r[1] for r in data]:
  data.append([n,s,int(x),int(y),a.shape[1],a.shape[0],base64.b64encode(a.tobytes()).decode()])
(out/'missing.js').write_text('const missing='+json.dumps(data)+';')
print(len(data),Counter(r[0] for r in data))
