from pathlib import Path
import sys,csv,math
import UnityPy,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
out=Path('result_show/1.0/shriek-43');out.mkdir(exist_ok=True,parents=True)
game=Path(sys.argv[1])
env=UnityPy.load(str(game/'sharedassets338.assets'))
objs=next(a for a in env.assets if a.name=='sharedassets338.assets').objects
atlas=objs[5].read().image.convert('RGBA')
seq=[r for r in csv.DictReader(open('docs/v1.0/frames.csv',encoding='utf-8-sig')) if r['library']=='15']
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
gen=TypeTreeGenerator('6000.0.61f1')
gen.load_local_dll_folder(str(game/'Managed'))
env.typetree_generator=gen
lib=objs[15].read_typetree()['clips']
collection=objs[14].read_typetree()
for r in seq:
    clip=lib[int(r['slot'])]
    frame=clip['frames'][int(r['frame'])]
    assert clip['name']==r['clip'] and clip['fps']==12
    assert frame['spriteCollection']['m_PathID']==14 and frame['spriteId']==int(r['spriteID'])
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
clips,hero=read_clips(game,[73,116])
def native(v):
 a,x,y,name=v
 p=Image.new('RGBA',(448,400));p.alpha_composite(Image.fromarray(a),(224+x,200+y));return p
raw={int(r['sprite'][-4:]):original(r) for r in seq}
main=[native(v) for (n,i),v in hero.items() ]

import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
base=Path('dist/HazelKnight-1.0.0-test42/BepInEx/plugins/HazelKnight')
page=Image.open(base/'Hazel.png').convert('RGBA')
rows=list(csv.reader((base/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
# Independent actor ids 0, 1, 17 and hero recovery 18. The two returns
# have different jaw angles, gaze, foot positions and mask brightness.
poses={
0:(-11,27,-4,1.02,.89,[(-22,38,5,7),(-1,37,6,7)],-13,-9,-6,0,78,14,(10,48)),
1:(-11,32,-18,1.03,.90,[(-22,46,4.3,7),(2,41,6,7)],-10,-24,-5,5,73,18,None),
17:(-3,20,1,1.17,.83,[(-18,33,5.2,8),(7,31,6.3,8)],-17,-47,-1,-1,68,6,None),
18:(-3,21,-9,1.05,1.18,[(-21,28,4.6,7),(0,20,6.2,8)],-6,-49,-2,3,68,25,(17,41))}
feet={
0:[(-11,58),(-10,75),(-6,85),(-2,88),(-1,81),(2,80),(5,88),(9,86),(11,76),(12,57)],
1:[(-6,58),(-10,72),(-14,81),(-6,78),(0,74),(-1,82),(4,83),(11,76),(14,81),(18,80),(20,68),(16,58)],
17:[(-14,53),(-13,68),(-16,74),(-12,80),(-8,80),(-8,74),(-3,73),(0,80),(5,82),(9,75),(11,55)],
18:[(-11,52),(-13,64),(-17,71),(-12,77),(-8,77),(-7,71),(-2,72),(1,81),(5,82),(11,73),(14,53)]}
def render(i):
    cx,cy,roll,spread,depth,eyes,yaw,lag,nx,hx,b,turn,grip=poses[i]
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),feet[i],nail.ink)
    if grip:rig.back_grip(ImageDraw.Draw(im),*grip,-10)
    coat=Image.new('RGBA',rig.SIZE)
    nail.draw_coat(coat,'back',cy+14,0,(nx,hx-16,hx+16,b,0),(hx-16,hx+16),turn_deg=turn)
    im.alpha_composite(coat)
    head=Image.new('RGBA',rig.SIZE)
    nail.draw_head(head,(cx,cy,roll,spread,eyes,'back' if i!=18 else 'side'),lag,depth,yaw)
    im.alpha_composite(head)
    p=internal(outline(cool(rig.resolve(im))))
    l,t,r,b=p.getbbox();assert l*t and r<144 and b<160,(i,p.getbbox())
    if i:
        a=np.asarray(p).astype(float);rgb=a[:,:,:3]
        head_mask=np.asarray(rig.resolve(head))[:,:,3].astype(float)/255
        yy,xx=np.mgrid[-54:106,-72:72]
        shade={1:.44,17:.49,18:.36}[i]
        tone=np.array([4,4,11]) if i==1 else np.array([8,9,22])
        amount=(.02 if i==1 else .34)+(shade-(.02 if i==1 else .34))*head_mask
        rgb[:]=tone+(rgb-tone)*amount[:,:,None]+head_mask[:,:,None]*np.array([0,2,9])
        if i in (17,18):
            for x,y,w,h in eyes:
                dist=((xx-x)/w)**2+((yy-y)/h)**2
                glow=np.exp(-dist*(.31 if i==17 else 1.1))*(.62 if i==17 else .29)
                core=np.clip((.89 if i==17 else .50)-dist,0,1)*3
                opacity=np.minimum(1,np.maximum(glow,core))[:,:,None]
                rgb[:]=rgb*(1-opacity)+np.array([255,251,255])*opacity
        a[a[:,:,3]==0]=0
        p=Image.fromarray(np.rint(a).astype('uint8'))
    q=Image.new('RGBA',(448,400));q.alpha_composite(p,(152,146));return q
art={i:render(i) for i in poses}
def sheet():
    grid=Image.new('RGB',(1056,704),'#19293c')
    for j,i in enumerate([0,1,17,18]):
        x=j%2*528;y=j//2*352
        d=ImageDraw.Draw(grid)
        d.text((x+264,y+20),['Orb 00','Orb 01','Return 08','Scream 2 Get 10'][j],anchor='mm',fill='white',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18))
        for k,p in enumerate([main[10] if i==18 else raw[i],art[i]]):
            q=p.crop((168,151,300,305)).resize((264,308),0)
            dx=x+k*264;grid.paste('#52657d',(dx+1,y+40,dx+263,y+348));grid.paste(q,(dx,y+40),q)
    grid.save(out/'sheet.png')
sheet()

stage=Path('dist/HazelKnight-1.0.0-test43')
target=stage/'BepInEx/plugins/HazelKnight'
assert (target/'HazelKnight.dll').exists()
# Fill only the three unused cells at the end of the existing actor texture.
actors=Image.open(base/'ShadeCloak.png').convert('RGBA')
assert actors.size==(980,980)
for j,i in enumerate([0,1,17],22):
    x,y=j%5*196+2,j//5*196+2
    assert not actors.crop((x-2,y-2,x+194,y+194)).getbbox()
    actors.paste(art[i].crop((128,104,320,296)),(x,y))
actors.save(target/'ShadeCloak.png')
actors=Image.open(target/'ShadeCloak.png').convert('RGBA')
for j,i in enumerate([0,1,17],22):
    x,y=j%5*196+2,j//5*196+2
    p=Image.new('RGBA',(448,400));p.paste(actors.crop((x,y,x+192,y+192)),(128,104))
    assert p.convert('RGBa').tobytes()==art[i].convert('RGBa').tobytes()
    art[i]=p
frames={0:art[18].crop((128,136,320,316))}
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


assert len(rows)==1030
sprite=hero['Scream 2 Get',10][-1]
assert sprite=='scream_cast_lvl_020008'
rows.append(['Scream 2 Get|10|'+sprite,*coords[0]])
for f in base.iterdir():
    if f.name not in ('Hazel.png','Hazel.tsv','HazelKnight.dll','ShadeCloak.png'):shutil.copy2(f,target/f.name)
atlas.save(target/'Hazel.png')
with (target/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
info=(base.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 42','Test 43')
info[2]='将 BepInEx 文件夹合并到游戏根目录。请完整保留 11 个插件文件，包括新版 DLL、ShadeCloak.png 和入梦资源。'
(stage/'README.txt').write_text('\n'.join(info+['深渊尖啸获取，更新主角收势及独立演员。全黑形态沿用原版。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==12 and z.testzip() is None
    for name in z.namelist():assert z.read(name)==(stage/name).read_bytes()

page=Image.open(target/'Hazel.png').convert('RGBA')
saved=list(csv.reader((target/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))

assert saved[:1030]==rows[:1030]
db={r[0]:r[1:] for r in saved}
def player(n,i):
    r=hero[n,i];key=f'{n}|{i}|{r[-1]}'
    if key not in db:return native(r)
    x,y,w,h,u,v=map(int,db[key])
    p=Image.new('RGBA',(448,400));p.paste(page.crop((x,y,x+w,y+h)),(224-u,200-v))
    return p

assert len(db)==1031
for n,i in hero:
    actual=player(n,i)
    if (n,i)==('Scream 2 Get',10):
        assert actual.convert('RGBa').tobytes()==art[18].convert('RGBa').tobytes()
        art[18]=actual
    else:assert actual.tobytes()==native(hero[n,i]).tobytes()
sheet()
movie=out/'shriek.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x630','-r','60','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
count=0


with (out/'selection.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['library','clip','frame','sprite','source'])
    for r in seq:w.writerow([15,r['clip'],r['frame'],r['sprite'],'Hazel' if int(r['sprite'][-4:]) in art else 'native'])
    for (n,i),r in hero.items():w.writerow([20600,n,i,r[-1],'Hazel' if f'{n}|{i}|{r[-1]}' in db else 'native'])
def show(n,i,original,custom,fps,rate,last):
    global count
    canvas=Image.new('RGB',(1152,630),'#192839');d=ImageDraw.Draw(canvas)
    for k,(im,label) in enumerate([(original,'原版小骑士'),(custom,'灰泽满   Test 43')]):
        x=k*576
        d.rectangle((x+2,42,x+573,581),fill='#50637d')
        d.text((x+288,21),label,font=font,anchor='mm',fill='white')
        q=im.crop((56,48,392,363)).resize((576,540),0)
        canvas.paste(q,(x,42),q)
    label='原速' if rate==1 else '三倍慢放'
    d.text((576,605),f'{n}   /   {i:02}      '+label,font=font,anchor='mm',fill='white')
    dt=round((i+1)*60*rate/fps)-round(i*60*rate/fps)+(24 if last else 0)
    proc.stdin.write(canvas.tobytes()*dt);count+=dt

for rate in (1,3):
    n='Scream 2 Get'
    for i in range(11):show(n,i,main[i],player(n,i),clips[n]['fps'],rate,i==10)
    for n in ('Orb','Absorb','Return'):
        track=[int(r['sprite'][-4:]) for r in seq if r['clip']==n]
        clip=next(c for c in lib if c['name']==n)
        order=list(range(len(track)))
        if clip['wrapMode']==1:order+=order[clip['loopStart']:]
        for pos,i in enumerate(order):
            id=track[i];show(n,i,raw[id],art.get(id,raw[id]),clip['fps'],rate,pos==len(order)-1)
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print(archive,count)

