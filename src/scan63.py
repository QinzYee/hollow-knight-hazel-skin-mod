from pathlib import Path
import UnityPy,struct,gc,json,re,sys
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
g=Path(sys.argv[1]);out=Path('docs/v1.0/audit62')
def read(fn):
 e=UnityPy.load(str(g/fn));return next(a for a in e.assets if a.name==fn)
scenes=[Path(s).stem for s in next(o for o in read('globalgamemanagers').objects.values() if o.type.name=='BuildSettings').read().scenes]
scripts={o.read().m_Name:o.path_id for o in read('globalgamemanagers.assets').objects.values() if o.type.name=='MonoScript'}
gen=TypeTreeGenerator('6000.0.61f1');gen.load_local_dll_folder(str(g/'Managed'))
def scan(fn):
 a=read(fn);a.environment.typetree_generator=gen
 scene=scenes[int(fn[5:])] if fn.startswith('level') else fn
 files=[fn]+[Path(x.path).name for x in a.externals]
 def ptr(raw,offset):
  i,n=struct.unpack_from('<iq',raw,offset)
  return files[i]+'#'+str(n) if n else ''
 items={};libraries={};vid=[];assets=[];collections={}
 for id,o in a.objects.items():
  kind=o.type.name
  if kind=='MonoBehaviour':
   raw=o.get_raw_data()
   if len(raw)<32:continue
   i,sid=struct.unpack_from('<iq',raw,16)
   if files[i]!='globalgamemanagers.assets':continue
   go=struct.unpack_from('<q',raw,4)[0]
   if sid in (scripts['tk2dSpriteAnimator'],scripts['tk2dSprite'],scripts['tk2dClippedSprite']):
    z=items.setdefault(go,['','',-1])
    if sid==scripts['tk2dSpriteAnimator']:z[0]=ptr(raw,44)
    else:z[1:]=[ptr(raw,32),struct.unpack_from('<i',raw,72)[0]]
   if sid==scripts['tk2dSpriteAnimation']:
    lib=o.read_typetree()['clips']
    libraries[fn+'#'+str(id)]=[[c['name'],len(c['frames']),list(set(files[f['spriteCollection']['m_FileID']]+'#'+str(f['spriteCollection']['m_PathID']) for f in c['frames']))] for c in lib]
   if sid==scripts['tk2dSpriteCollectionData']:
    collections[fn+'#'+str(id)]=a.objects[go].read().m_Name if go in a.objects else ''
  elif kind=='VideoClip':
   d=o.read_typetree();vid.append([id,d['m_Name'],d.get('m_FrameCount'),d.get('m_ExternalResources',{}).get('m_Source','')])
  elif kind in ('Sprite','Texture2D','AnimationClip'):
   raw=o.get_raw_data()[:260];n=struct.unpack_from('<I',raw)[0];name=raw[4:4+n].decode(errors='replace')
   if re.search('knight|hero|protag|player|vessel|hollow|dream.nail|shade|abyss.dream',name,re.I):assets.append([id,kind,name])
 actors=[[id,a.objects[id].read().m_Name,*row] for id,row in items.items() if id in a.objects]
 return [fn,scene,actors,libraries,collections,vid,assets]
with (out/'scan.jsonl').open('w',encoding='utf8') as f:
 for i,fn in enumerate(['resources.assets','globalgamemanagers.assets']+['sharedassets%d.assets'%i for i in range(len(scenes))]+['level%d'%i for i in range(len(scenes))]):
  if not (g/fn).is_file():continue
  f.write(json.dumps(scan(fn),ensure_ascii=False)+'\n');f.flush()
  if i%30==0:gc.collect();print(i,fn,flush=True)
