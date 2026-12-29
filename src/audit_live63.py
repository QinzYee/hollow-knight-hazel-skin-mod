from pathlib import Path
import UnityPy,sys,json,csv,collections
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
g=Path(sys.argv[1]);out=Path('docs/v1.0/audit62')
gen=TypeTreeGenerator('6000.0.61f1');gen.load_local_dll_folder(str(g/'Managed'))
old={(int(r['library']),int(r['slot']),int(r['frame'])):r for r in csv.DictReader(open('docs/v1.0/frames.csv',encoding='utf-8-sig'))}
actual=[]; samples=[]; import base64, numpy as np
for i,lib in [(0,20600),(242,48),(337,55),(338,15),(339,22),(345,19),(13,119),(180,84),(304,49),(407,264)]:
 fn='sharedassets%d.assets'%i if i else 'resources.assets'
 e=UnityPy.load(str(g/fn));e.typetree_generator=gen;a=next(a for a in e.assets if a.name==fn)
 cache={}
 for slot,c in enumerate(a.objects[lib].read_typetree()['clips']):
  if i in (13,180,407) and not (c['name'] or '').startswith(('Knight','Bench Hero','Slash1','Slash2')):continue
  for j,f in enumerate(c['frames']):
   cid=f['spriteCollection']['m_PathID'];sid=f['spriteId']
   assert not f['spriteCollection']['m_FileID']
   if cid not in cache:cache[cid]=a.objects[cid].read_typetree()
   s=cache[cid]['spriteDefinitions'][sid]['name']
   if lib in [20600,48,55,15,22,19]:
    r=old.pop((lib,slot,j))
    assert (s,c['name'],sid,cid)==(r['sprite'],r['clip'],int(r['spriteID']),int(r['collectionID'])),(s,r)
   if (i in (13,180,304,407,339) and j==0 and (i!=339 or slot in [0,1,2,3,4,11,21,22,23])) or (i==337 and s.endswith(('019','024','026','030'))) or (i==338 and j in (2,5)):
    cl=cache[cid];d=cl['spriteDefinitions'][sid];tid=cl['textures'][d['materialId']]
    if not tid['m_FileID']:
     tex=a.objects[tid['m_PathID']].read().image.convert('RGBA')
     xy=np.array([[p['x'],p['y']] for p in d['positions']])*64
     uv=np.rint(np.array([[p['x'],1-p['y']] for p in d['uvs']])*tex.size).astype(int)
     x,y=np.rint(xy.min(0)).astype(int);X,Y=np.rint(xy.max(0)).astype(int)
     yy,xx=np.mgrid[Y-1:y-1:-1,x:X];lut=np.linalg.lstsq(np.c_[xy,np.ones(len(xy))],uv,rcond=None)[0]
     u,v=np.floor(np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@lut).astype(int).transpose(2,0,1)
     aa=np.array(tex)[v.clip(0,tex.height-1),u.clip(0,tex.width-1)]
     samples.append([str(i)+' '+c['name'],s,0,0,aa.shape[1],aa.shape[0],base64.b64encode(aa.tobytes()).decode()])
   actual.append([fn,lib,slot,c['name'],j,cid,sid,s])
assert not old;Path("result_show/1.0/audit62/extra.js").write_text("const missing="+json.dumps(samples)+";");print(len(samples))
with open(out/'live.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['asset','library','slot','clip','frame','collectionID','spriteID','sprite']);w.writerows(actual)
print(len(actual))
for i in (119,84,49,264):
 for n in dict.fromkeys(r[3] for r in actual if r[1]==i):
  print(i,n,list(dict.fromkeys(r[7] for r in actual if r[1]==i and r[3]==n))[:3])

