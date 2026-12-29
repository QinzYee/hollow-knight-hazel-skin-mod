from pathlib import Path
import sys,csv,math
import UnityPy,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
out=Path('result_show/1.0/shade-42');out.mkdir(exist_ok=True,parents=True)
game=Path(sys.argv[1])
env=UnityPy.load(str(game/'sharedassets337.assets'))
objs=next(a for a in env.assets if a.name=='sharedassets337.assets').objects
atlas=objs[12].read().image.convert('RGBA')
seq=[r for r in csv.DictReader(open('docs/v1.0/frames.csv',encoding='utf-8-sig')) if r['library']=='55']
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
gen=TypeTreeGenerator('6000.0.61f1')
gen.load_local_dll_folder(str(game/'Managed'))
env.typetree_generator=gen
lib=objs[55].read_typetree()['clips']
collection=objs[54].read_typetree()
for r in seq:
    clip=lib[int(r['slot'])]
    frame=clip['frames'][int(r['frame'])]
    assert clip['name']==r['clip'] and clip['fps']==12
    assert frame['spriteCollection']['m_PathID']==54 and frame['spriteId']==int(r['spriteID'])
    assert collection['spriteCollectionName']==r['collection']
    assert collection['spriteDefinitions'][frame['spriteId']]['name']==r['sprite']
def original(r):
 def pts(key):return np.array([list(map(float,p.split(','))) for p in r[key].split()])
 xy=np.rint(pts('boundsXY')*64).astype(int)
 uv=np.rint(pts('uvXY')*atlas.size).astype(int);uv[:,1]=atlas.height-uv[:,1]
 x,y=xy.min(0);X,Y=xy.max(0)
 yy,xx=np.mgrid[Y-1:y-1:-1,x:X]
 lut=np.linalg.lstsq(np.c_[xy,np.ones(len(xy))],uv,rcond=None)[0]
 u,v=np.floor(np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@lut).astype(int).transpose(2,0,1)
 p=Image.new('RGBA',(448,400));p.paste(Image.fromarray(np.array(atlas)[v,u]),(224+x,200-Y))
 return p

from native_v1 import read_clips
clips,hero=read_clips(game,[148,120,122,170,171])
def native(v):
 a,x,y,name=v
 p=Image.new('RGBA',(448,400));p.alpha_composite(Image.fromarray(a),(224+x,200+y));return p
raw={int(r['sprite'][-3:]):original(r) for r in seq}
main=[native(v) for (n,i),v in hero.items() if n=='Collect Shadow']

import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
base=Path('dist/HazelKnight-1.0.0-test41/BepInEx/plugins/HazelKnight')
page=Image.open(base/'Hazel.png').convert('RGBA')
rows=list(csv.reader((base/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
arr=Image.open(base/'Arrival.png').convert('RGBA')
def arrival(i):
    x=(i-2)%4*452+2;y=(i-2)//4*404+2
    return arr.crop((x,y,x+448,y+400))
def lower(i):
    im=Image.new('RGBA',rig.SIZE)
    if i==1:
        cx,cy,roll,spread,eyes,yaw,lag,depth=4,23,9,.89,[(-16,25,3,7),(-1,28,6,8)],-4,3,1.01
        rig.contour(ImageDraw.Draw(im),[(-8,62),(-9,80),(-4,89),(0,90),(1,82),(5,82),(9,91),(12,88),(13,64)],nail.ink)
        rig.back_grip(ImageDraw.Draw(im),20,49,-5)
        nail.draw_coat(im,'side',38,0,(3,-14,18,79,0),(-15,17),turn_deg=29)
    elif i==2:
        cx,cy,roll,spread,eyes,yaw,lag,depth=1,37,-7,1.13,[(-14,44,4.6,8),(7,42,6.4,9)],-13,-32,1.06
        rig.contour(ImageDraw.Draw(im),[(-9,66),(-9,91),(12,91),(13,65)],nail.ink)
        nail.draw_coat(im,'back',51,0,(3,-14,18,89,0),(-15,17),turn_deg=12)
    elif i==0:
        cx,cy,roll,spread,eyes,yaw,lag,depth=-5,33,-9,1.04,[(-21,45,4.5,7),(-3,43,6,8)],-11,-48,1.18
        rig.contour(ImageDraw.Draw(im),[(-13,53),(-14,71),(-10,77),(-7,79),(-6,73),(-1,75),(2,81),(6,80),(13,71),(14,54)],nail.ink)
        nail.draw_coat(im,'back',44,0,(0,-15,17,70,0),(-16,17),turn_deg=10)
    else:
        cx,cy,roll,spread,eyes,yaw,lag,depth={
          3:(1,65,0,1.39,[(-12,73,7,7),(15,72,7,7)],-17,-34,1.04),
          4:(3,65,2,1.39,[(-11,72,7,7),(16,73,7,7)],-17,-27,1.04),
          5:(1,65,0,1.39,[(-13,73,7,7),(15,72,7,7)],-17,-13,1.04),
          9:(-2,66,-5,1.39,[(-14,75,7,7),(13,72,7,7)],-15,-17,1.04),
          10:(3,67,4,1.39,[(-11,73,7,7),(16,75,7,7)],-19,-8,1.04)}[min(i,10)]
    if i>=12:
        # Tuck the far lock behind the head instead of cutting the combined silhouette.
        yaw+=min(67,(i-11)*10)
        lag+=min(10,(i-11)*3)
    nail.draw_head(im,(cx,cy,roll,spread,eyes,'side' if i==1 else 'back'),lag,depth,yaw)
    p=internal(outline(cool(rig.resolve(im))))
    assert p.getbbox()[3]<160
    q=Image.new('RGBA',(448,400));q.alpha_composite(p,(152,146))
    a=np.array(q);a[293:]=0
    yy,xx=np.mgrid[-200:200,-224:224]
    if 11<=i<=18:
        # Rising ink follows the original change in level, enveloping the curl as well.
        edge=[82,76,69,64,58,42,32,23][i-11]-.08*xx+2.6*np.sin(xx*.22+i*.72)
        mix=np.clip((yy-edge+1.5)/3,0,1)[:,:,None]
        a[:,:,:3]=np.rint(a[:,:,:3]*(1-mix)+np.array([3,3,8])*mix)
    if i==0:
        for x,y,w,h in eyes:
            r=((xx-x)/(w*.55))**2+((yy-y)/(h*.58))**2
            mix=np.maximum(np.exp(-r*.46)*.60,np.clip(1.5-r,0,1))[:,:,None]
            a[:,:,:3]=np.rint(a[:,:,:3]*(1-mix)+np.array([255,253,247])*mix)
    a[a[:,:,3]==0]=0
    return Image.fromarray(a)
ids=[*range(1,6),*range(9,19),*range(31,38)]
art={i:lower(i) if i<=18 else arrival(i-19) for i in ids}
down=lower(0)
def sheet():
    s=Image.new('RGB',(1024,960),'#546981')
    for j,i in enumerate(ids+[0]):
        x=j%4*256;y=j//4*160
        for k,p in enumerate((raw[i],art[i]) if i else (native(hero['Shadow Dash Down',6]),down)):
            q=p.crop((160,143,288,303));s.paste(q,(x+128*k,y),q)
        ImageDraw.Draw(s).text((x+3,y+2),str(i) if i else 'Dash',fill='white')
    s.save(out/'sheet.png')
sheet()

stage=Path('dist/HazelKnight-1.0.0-test42')
target=stage/'BepInEx/plugins/HazelKnight'
assert (target/'HazelKnight.dll').exists()
# The dummy has a square local canvas with a centred pivot, independent of the hero atlas.
cloak=Image.new('RGBA',(980,980))
for j,i in enumerate(ids):
    tile=art[i].crop((128,104,320,296))
    test=Image.new('RGBA',(448,400));test.paste(tile,(128,104))
    assert test.convert('RGBa').tobytes()==art[i].convert('RGBa').tobytes(),(i,art[i].getbbox())
    cloak.paste(tile,(j%5*196+2,j//5*196+2))
cloak.save(target/'ShadeCloak.png')
cloak=Image.open(target/'ShadeCloak.png')
for j,i in enumerate(ids):
    x=j%5*196+2;y=j//5*196+2
    assert cloak.crop((x,y,x+192,y+192)).tobytes()==art[i].crop((128,104,320,296)).tobytes()
frames={0:down.crop((128,136,320,316))}
# Only the return from the downward shade dash requires an extra hero pose.
import shutil,zipfile,subprocess,imageio_ffmpeg
from PIL import ImageFont
old=page
atlas=Image.new('RGBA',old.size)
for row in rows:
    x,y,w,h=map(int,row[1:5])
    atlas.paste(old.crop((x,y,x+w,y+h)),(x,y))
used=Image.new('L',atlas.size)
def reserve(x,y,w,h):
    ImageDraw.Draw(used).rectangle((x-6,y-6,x+w+5,y+h+5),255)
for row in rows:reserve(*map(int,row[1:5]))
coords={}
for j in sorted(frames,key=lambda j:-frames[j].getbbox()[3]+frames[j].getbbox()[1]):
    p=frames[j];l,t,r,b=p.getbbox();assert l*t and r<192 and b<180
    w,h=r-l,b-t
    region=np.asarray(used)
    for y in range(4,4093-h,4):
        line=region[y:y+h].max(axis=0)
        spans=np.where(np.diff(np.r_[False,line==0,False].astype(int)))[0].reshape(-1,2)
        slot=next((max(4,int(u)) for u,v in spans if min(v,4092)-max(4,int(u))>=w),None)
        if slot is not None:break
    assert slot is not None,j
    x=slot;reserve(x,y,w,h)
    assert not atlas.crop((x,y,x+w,y+h)).getbbox()
    atlas.paste(p.crop((l,t,r,b)),(x,y))
    coords[j]=[x,y,w,h,96-l,64-t]
    q=Image.new('RGBA',p.size);q.paste(atlas.crop((x,y,x+w,y+h)),(l,t))
    assert q.convert('RGBa').tobytes()==p.convert('RGBa').tobytes()
    frames[j]=q
for row in rows:
    x,y,w,h=map(int,row[1:5]);box=x,y,x+w,y+h
    assert atlas.crop(box).tobytes()==old.crop(box).tobytes()

lookup={r[0]:r[1:] for r in rows}
for (n,i),(_,_,_,s) in hero.items():
    if n=='Collect Shadow' and i>=6:
        row=lookup[f'Collect Normal 1|{i-1}|{s}']
    elif n in ('Shadow Dash Down','Shadow Dash Down Sharp') and i>=6:
        assert s=='shadow_dash_down0006'
        row=coords[0]
    else:
        assert n.startswith('Shadow Dash') or (n=='Collect Shadow' and i<6)
        continue
    rows.append([f'{n}|{i}|{s}',*row])
assert len(rows)==len(set(r[0] for r in rows))==1030
for f in base.iterdir():
    if f.name not in ('Hazel.png','Hazel.tsv','HazelKnight.dll'):shutil.copy2(f,target/f.name)
atlas.save(target/'Hazel.png')
with (target/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
info=(base.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 41','Test 42')
info[2]='将 BepInEx 文件夹合并到游戏根目录。请完整保留 11 个插件文件，包括新版 DLL、ShadeCloak.png 和入梦资源。'
(stage/'README.txt').write_text('\n'.join(info+['暗影披风获取及向下暗冲收势。全黑形态沿用原版。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==12 and z.testzip() is None
    for name in z.namelist():assert z.read(name)==(stage/name).read_bytes()

page=Image.open(target/'Hazel.png').convert('RGBA')
saved=list(csv.reader((target/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))

assert saved[:1017]==rows[:1017]
db={r[0]:r[1:] for r in saved}
def player(n,i):
    r=hero[n,i];key=f'{n}|{i}|{r[-1]}'
    if key not in db:return native(r)
    x,y,w,h,u,v=map(int,db[key])
    p=Image.new('RGBA',(448,400));p.paste(page.crop((x,y,x+w,y+h)),(224-u,200-v))
    return p
for n in clips:
    for i in range(len(clips[n]['frames'])):
        isNative=n in ('Shadow Dash','Shadow Dash Sharp') or i<6
        assert (player(n,i).tobytes()==native(hero[n,i]).tobytes())==isNative
sheet()
movie=out/'cloak.mp4'

proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x630','-r','60','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
count=0

# Sequences follow the sprite library. Shake repetitions illustrate the transition.
with (out/'selection.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['library','clip','frame','sprite','source'])
    for r in seq:w.writerow([55,r['clip'],r['frame'],r['sprite'],'Hazel' if int(r['sprite'][-3:]) in art else 'native'])
    for (n,i),r in hero.items():w.writerow([20600,n,i,r[-1],'Hazel' if f'{n}|{i}|{r[-1]}' in db else 'native'])
def show(n,i,original,custom,fps,rate,last):
    global count
    canvas=Image.new('RGB',(1152,630),'#192839');d=ImageDraw.Draw(canvas)
    for k,(im,label) in enumerate([(original,'原版小骑士'),(custom,'灰泽满   Test 42')]):
        x=k*576
        d.rectangle((x+2,42,x+573,581),fill='#50637d')
        d.text((x+288,21),label,font=font,anchor='mm',fill='white')
        q=im.crop((80,68,368,338)).resize((576,540),0)
        canvas.paste(q,(x,42),q)
    label='原速' if rate==1 else '三倍慢放'
    d.text((576,605),f'{n}   /   {i:02}      '+label,font=font,anchor='mm',fill='white')
    dt=round((i+1)*60*rate/fps)-round(i*60*rate/fps)+(24 if last else 0)
    proc.stdin.write(canvas.tobytes()*dt);count+=dt
for rate in (1,3):
    for n in ['Fall','Shake','Shaking','Emerge','Emerge 2','Rise']:
        track=[int(r['sprite'][-3:]) for r in seq if r['clip']==n]
        for i,id in enumerate(track):show(n,i,raw[id],art.get(id,raw[id]),12,rate,n=='Rise' and i==len(track)-1)
    for n in ['Collect Shadow','Shadow Dash Down','Shadow Dash Down Sharp']:
        for i in range(len(clips[n]['frames'])):
            show(n,i,native(hero[n,i]),player(n,i),clips[n]['fps'],rate,i+1==len(clips[n]['frames']))
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print(archive,count)

