"""Rebuild the dressable poses from the 1.0 rig, preserving the Test 30 runtime."""
import csv,sys,os,runpy,shutil
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import motion_v1 as rig
from school_knit_v1 import knit_texture,original_trim
from outline_v1 import outline
from inner_ink_v1 import internal
root=rig.ROOT
game=Path(sys.argv[1]).resolve()
rig.dress37='--dress37' in sys.argv
detail='--dress36' in sys.argv or rig.dress37
refit='--fit35' in sys.argv or detail
out=root/'result_show/1.0'/('uniform-35' if refit else 'collect-31')
if detail:out=out.with_name('uniform-37' if rig.dress37 else 'uniform-36')
work=out/'build'
work.mkdir(parents=True,exist_ok=True)
os.chdir(work)
rig.NATIVE=work/'native'
rig.NATIVE.mkdir(exist_ok=True)
rig.school_knit=rig.anchored_uniform=True
rig.global_fit=refit
rig.uniform_trim=original_trim(rig.base)
if detail:
    if getattr(rig,'dress37',False):from trim37_v1 import master_trim
    else:from trim36_v1 import master_trim
    rig.dress36=True
    rig.uniform_trim=master_trim()
rig.carry_coat=knit_texture(rig.carry_coat,True,'separate')
rig.frames={(r['clip'],int(r['frame'])):rig.render(r) for r in rig.data}
def run(name,dest,prev=None):
    print('stage',name,flush=True)
    dest.mkdir(exist_ok=True,parents=True)
    file=root/'src'/(name+'_v1.py')
    sys.argv=[str(file),str(game),str(dest),str(prev or dest)]
    runpy.run_path(str(file),run_name='__main__')
def read(d):
    rows={k:tuple(map(int,r)) for k,*r in csv.reader((d/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
    return Image.open(d/'Hazel.png').convert('RGBA'),rows
def save(d,a,db):
    a.save(d/'Hazel.png')
    with (d/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows([[k,*r] for k,r in db.items()])
def release(v):return root/f'dist/HazelKnight-1.0.0-test{v}/BepInEx/plugins/HazelKnight'
def red_accents(im):
    # Target pink pigment, excluding warm lantern light and the mint curl.
    a=np.array(im)
    r,g,b,alpha=a.astype(np.float32).transpose(2,0,1)
    weight=np.clip((222-g)/48,0,1)*np.clip((r-g-12)/32,0,1)*np.clip((r-68)/76,0,1)*np.clip((b-g+10)/10,0,1)*np.clip((alpha-100)/130,0,1)
    a[:,:,:3]=np.clip(np.rint(a[:,:,:3]+weight[:,:,None]*[12,-13,-11]),0,255)
    return Image.fromarray(a)
rig.red_accents=red_accents
if '--pickup32' in sys.argv:
    rig.pickup32=True
    os.chdir(root)
    run('collect',work/'uniform')
    sys.exit()
def finish():
    page,db=read(work/'doors')
    if detail:
        import uniform35_v1
        uniform35_v1.publish(root,work,run,read,save,red_accents,detail=True)
        rig.pickup32=True
        os.chdir(root)
        run('collect',work/'uniform')
        run('magic33',work/'uniform')
        return
    if refit:
        from uniform35_v1 import publish
        publish(root,work,run,read,save,red_accents)
        return
    for x,y,w,h,u,v in set(db.values()):
        page.paste(red_accents(page.crop((x,y,x+w,y+h))),(x,y))
    d=work/'uniform'
    d.mkdir(exist_ok=True)
    save(d,page,db)
    os.chdir(root)
    run('collect',d)
if '--finish' in sys.argv:
    finish()
    sys.exit()
core=work/'core'
if '--resume' not in sys.argv:
    for stage in ['pack_preview','swim','lantern','superdash']:run(stage,core)
a,db=read(core)
assert len(db)==474
page,rows=read(release(22))
assert set(db)<=set(rows)
written={}
for key,(x,y,w,h,u,v) in db.items():
    X,Y,W,H,U,V=rows[key]
    assert (w,h,u,v)==(W,H,U,V),key
    tile=internal(outline(a.crop((x,y,x+w,y+h))))
    if (X,Y) in written:assert written[X,Y]==tile.tobytes(),key
    written[X,Y]=tile.tobytes()
    page.paste(tile,(X,Y))
prev=work/'base22'
prev.mkdir(exist_ok=True)
save(prev,page,rows)
for name in ('nail_arts','dream_nail','dream_gate','bench','doors'):
    d=work/name
    run(name,d,prev)
    prev=d
print('ready',prev)

finish()

