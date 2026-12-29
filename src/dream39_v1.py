from pathlib import Path
import sys,csv,math
import UnityPy,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
out=Path('result_show/1.0/dream-39');out.mkdir(exist_ok=True,parents=True)
game=Path(sys.argv[1])
env=UnityPy.load(str(game/'sharedassets242.assets'))
objs=next(a for a in env.assets if a.name=='sharedassets242.assets').objects
atlas=objs[7].read().image.convert('RGBA')
seq=[r for r in csv.DictReader(open('docs/v1.0/frames.csv',encoding='utf-8-sig')) if r['library']=='48' and r['slot']=='0']
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
gen=TypeTreeGenerator('6000.0.61f1')
gen.load_local_dll_folder(str(game/'Managed'))
env.typetree_generator=gen
clip=objs[48].read_typetree()['clips'][0]
collection=objs[50].read_typetree()
assert clip['name']=='Warp In' and clip['fps']==12 and len(clip['frames'])==len(seq)==26
for frame,r in zip(clip['frames'],seq):
    assert frame['spriteCollection']['m_PathID']==50 and frame['spriteId']==int(r['spriteID'])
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
order=[int(r['sprite'][-4:]) for r in seq]
assert order==list(range(13))+[13]*8+list(range(14,19))
raw={i:original(r) for i,r in zip(order,seq)}

import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
base=Path('dist/HazelKnight-1.0.0-test38/BepInEx/plugins/HazelKnight')
db=list(csv.reader((base/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
x,y,w,h,u,v=map(int,next(row[1:] for row in db if row[0].startswith('Idle|0|')))
idle=Image.new('RGBA',(448,400));idle.paste(Image.open(base/'Hazel.png').crop((x,y,x+w,y+h)),(224-u,200-v))
# Pivot offsets on the falling body, then the folded legs at impact.
poses={
10:(4,-2,-7,1.06,.84,[(-12,7,4,7),(12,6,5,8)],-12,-28,6,9,46,10,(24,25)),
11:(-20,47,-40,.65,1,[(-40,58,2,5),(-26,61,4,8)],19,-37,-10,8,81,55,(10,52)),
12:(-18,43,-26,.71,1.01,[(-37,56,2,6),(-25,55,4.8,8)],12,-18,-9,8,82,48,(12,54)),
14:(-20,47,-40,.65,1,[(-40,58,2,5),(-26,61,4,8)],19,-26,-10,8,81,55,(11,51)),
15:(-7,34,-21,.76,.98,[(-26,44,2.4,6),(-11,41,5,8)],7,-14,-5,8,79,38,(13,52)),
16:(-5,24,-9,.82,1,[(-25,33,2.6,6),(-9,31,5.5,8)],3,-7,-4,6,78,34,(14,49)),
17:(0,20,-4,.85,1,[(-20,27,2.6,6),(-5,26,5.6,8)],0,-2,-2,4,77,31,(16,48))}
feet={
10:[(-5,32),(-5,46),(0,50),(-1,56),(3,59),(6,55),(5,51),(9,51),(12,59),(16,60),(20,53),(19,33)],
11:[(-5,66),(-6,80),(-4,87),(-1,88),(2,82),(8,82),(12,86),(22,88),(24,85),(19,79),(18,68)],
12:[(-4,66),(-5,83),(-4,89),(-1,89),(2,83),(9,82),(13,88),(21,90),(23,87),(19,79),(17,65)],
14:[(-4,65),(-5,84),(-2,88),(2,84),(6,82),(12,83),(14,88),(21,88),(23,85),(19,77),(16,67)],
15:[(-7,62),(-5,77),(-2,88),(2,90),(4,82),(9,82),(16,88),(21,90),(21,85),(16,68)],
16:[(-7,60),(-6,77),(-2,87),(2,89),(3,81),(7,80),(13,88),(18,89),(17,82),(14,64)],
17:[(-8,60),(-6,78),(-2,87),(2,89),(3,81),(6,81),(11,88),(15,89),(15,82),(13,63)]}
def draw(i):
    if i==18:return idle.copy()
    if i==13:return draw(12)
    shift=48 if i<10 else (12 if i==10 else 0)
    if i<10:
        dy=9 if i==9 else 0
        cx,cy,roll,spread,depth=11,-30+dy,11,1.1,.82
        eyes=[(-3,-33+dy,6,8),(22,-28+dy,6,8)]
        yaw=-16;lag=[-27,-37,-47,-53,-40,-31,-53,-40][i-2]
        nx,hx,b,turn,grip=9,8,24+dy+[0,0,-1,0,1,-1,0,1][i-2],-5,(28,-4+dy)
        legs=[(a,b0+dy) for a,b0 in [(-4,7),(-3,21),(1,33),(5,38),(7,36),(7,28),(10,28),(12,36),(15,38),(18,32),(20,10)]]
    else:
        cx,cy,roll,spread,depth,eyes,yaw,lag,nx,hx,b,turn,grip=poses[i];legs=feet[i]
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),[(a,z+shift) for a,z in legs],nail.ink)
    coat=Image.new('RGBA',rig.SIZE)
    nail.draw_coat(coat,'back' if i<=10 else 'side',cy+shift+14,0,(nx,hx-16,hx+16,b+shift,0),(hx-16,hx+16),turn_deg=turn)
    rig.back_grip(ImageDraw.Draw(im),grip[0],grip[1]+shift,-21 if 11<=i<=14 else 0)
    im.alpha_composite(coat)
    nail.draw_head(im,(cx,cy+shift,roll,spread,[(a,z+shift,w,h) for a,z,w,h in eyes],'back' if i<=10 else 'side'),lag,depth,yaw)
    p=internal(outline(cool(rig.resolve(im))))
    l,t,r,b=p.getbbox();assert l>0 and t>0 and r<144 and b<160,(i,p.getbbox())
    q=Image.new('RGBA',(448,400));q.alpha_composite(p,(152,146-shift))
    if i in (2,3,4):
        a=np.asarray(q).astype(float);mix=[1,.58,.21][i-2]
        a[:,:,:3]=a[:,:,:3]*(1-mix)+np.array([255,251,255])*mix
        yy,xx=np.mgrid[:400,:448];u=xx-233;v=yy-177
        radius=np.hypot(u,v);angle=np.arctan2(v,u)
        alpha=nd.gaussian_filter(a[:,:,3],6)*mix*.98
        alpha+=np.exp(-(radius/90)**2)*(90+65*np.cos(angle*5+.8)**12)*mix**2
        glow=Image.new('RGBA',q.size,(255,226,248,0));glow.putalpha(Image.fromarray(np.minimum(255,alpha).astype('uint8')))
        glow.alpha_composite(Image.fromarray(np.rint(a).astype('uint8')));q=glow
    return q
tiles={i:draw(i) for i in range(2,19)}
sheet=Image.new('RGB',(960,800),'#51637a')
for j,i in enumerate([2,3,4,5,6,7,8,9,10,11,12,14,15,16,17,18]):
    for k,im in enumerate([raw[i],tiles[i]]):
        x=j%4*240+k*120;y=j//4*200
        q=im.crop((164,104,284,304));sheet.paste(q,(x,y),q)
        ImageDraw.Draw(sheet).text((j%4*240+3,y+2),f'{i:02}')
sheet.save(out/'sheet.png')

import shutil,zipfile,subprocess,imageio_ffmpeg
stage=Path('dist/HazelKnight-1.0.0-test39')
target=stage/'BepInEx/plugins/HazelKnight'
assert (target/'HazelKnight.dll').exists()
for f in base.iterdir():
    if f.suffix!='.dll':shutil.copy2(f,target/f.name)
scenes=[r['scene'] for r in csv.DictReader(open('docs/v1.0/actors.csv',encoding='utf-8-sig')) if r['actor']=='Knight Dream Arrival' and r['library']=='sharedassets242.assets#48']
assert len(set(scenes))==77 and not set(scenes)&{'Dream_Abyss','Abyss_15','White_Palace_20'}
(target/'ArrivalScenes.txt').write_text('\n'.join(scenes),encoding='utf8')
packed=Image.new('RGBA',(1808,2020))
def pos(i):return ((i-2)%4*452+2,(i-2)//4*404+2)
for i,p in tiles.items():packed.paste(p,pos(i))
packed.save(target/'Arrival.png')
packed=Image.open(target/'Arrival.png')
for i in tiles:
    x,y=pos(i);p=packed.crop((x,y,x+448,y+400))
    assert p.tobytes()==tiles[i].tobytes()
    tiles[i]=p
assert tiles[18].tobytes()==idle.tobytes()
info=(base.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 38','Test 39')
info[2]='将 BepInEx 合并到游戏根目录。完整保留 10 个插件文件，包括新版 DLL、Arrival.png 和 ArrivalScenes.txt。'
(stage/'README.txt').write_text('\n'.join(info+['通用入梦抵达使用独立图集，保留原版前两帧闪光。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==11 and z.testzip() is None
    for name in z.namelist():assert z.read(name)==(stage/name).read_bytes()
movie=out/'arrival.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x660','-r','48','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',str(movie)],stdin=subprocess.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
count=0
for rate in (1,4):
    for j,i in enumerate(order):
        canvas=Image.new('RGB',(1080,660),'#182537');d=ImageDraw.Draw(canvas)
        for k,(p,label) in enumerate([(raw[i],'原版小骑士'),(tiles.get(i,raw[i]),'灰泽满   Test 39')]):
            x=k*540
            d.rectangle((x+2,49,x+537,608),fill='#475e78')
            d.line((x+3,549,x+536,549),fill='#758ca6')
            d.text((x+270,24),label,font=font,anchor='mm',fill='white')
            q=p.crop((90,68,358,348)).resize((536,560),0)
            canvas.paste(q,(x+2,49),q)
        d.text((540,634),f'Warp In   /   {j:02}     '+('原速' if rate==1 else '四倍慢放'),font=font,anchor='mm',fill='white')
        dt=4*rate
        proc.stdin.write(canvas.tobytes()*dt);count+=dt
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print(archive,len(scenes),count)

