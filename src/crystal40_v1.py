from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,sys,numpy as np
out=Path('result_show/1.0/crystal-40');out.mkdir(exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[140,141,142,143,197])
base=Path('dist/HazelKnight-1.0.0-test39/BepInEx/plugins/HazelKnight')
rows=list(csv.reader((base/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
unique={v[-1]:v for v in raw.values()}
names=list(unique)
page=Image.open(base/'Hazel.png').convert('RGBA')
def extract(row):
    x,y,w,h,u,v=map(int,row[1:])
    p=Image.new('RGBA',(192,180));p.alpha_composite(page.crop((x,y,x+w,y+h)),(96-u,64-v));return p
def orig(j):
    a,x,y,_=unique[names[j]]
    p=Image.new('RGBA',(192,180));p.alpha_composite(Image.fromarray(a),(96+x,64+y));return p
refs={}
for j,s in enumerate(names):
    matches=[r for r in rows if r[0].endswith('|'+s)]
    if matches:
        # Identical source art also appears in hard landings. Use the pickup variant here.
        refs[j]=next((r for r in matches if r[0].startswith('Collect Normal')),matches[0])

import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
# Four drawings unique to the acquisition. Place the tilted horn and curl
# on an offset work canvas so the tips survive the original sprite crop.
poses={
3:(-5,23,-10,.83,.94,[(-25,32,2.7,7),(-11,29,5.5,8)],-5,2,-3,5,77,33,(16,47),(-18,49)),
4:(29,12,26,1.06,.90,[(9,7,3,8),(24,13,6,9)],-9,-10,20,11,63,25,(35,40),(4,33)),
5:(26,16,32,1.02,.88,[(8,10,3,8),(21,17,6,9)],-8,-24,18,12,64,23,(35,43),(4,32)),
11:(21,14,9,.93,.94,[(1,16,3,8),(17,19,6,9)],-10,-15,16,10,63,25,(33,41),(2,43))}
feet={
3:[(-9,60),(-7,77),(-3,86),(1,88),(2,81),(5,81),(9,88),(13,86),(16,76),(15,60)],
4:[(0,46),(-5,59),(-8,66),(-5,71),(0,70),(3,65),(4,73),(7,79),(10,78),(14,73),(22,62),(23,47)],
5:[(1,48),(-5,56),(-7,63),(-4,69),(-1,69),(3,65),(6,72),(10,77),(13,76),(16,69),(23,59),(22,49)],
11:[(-2,48),(-7,61),(-4,69),(0,71),(4,65),(6,71),(10,77),(13,76),(16,69),(22,60),(21,48)]}
def draw(j):
    cx,cy,roll,spread,depth,eyes,yaw,lag,nx,hx,b,turn,grip,hand=poses[j]
    dx=20 if j!=3 else 0
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),[(x-dx,y) for x,y in feet[j]],nail.ink)
    rig.back_grip(ImageDraw.Draw(im),grip[0]-dx,grip[1],roll*.52)
    coat=Image.new('RGBA',rig.SIZE)
    nail.draw_coat(coat,'side',cy+15,0,(nx-dx,hx-dx-16,hx-dx+16,b,0),(hx-dx-16,hx-dx+16),turn_deg=turn)
    im.alpha_composite(coat)
    x,y=hand
    if j in (4,5):
        rig.contour(ImageDraw.Draw(im),[(x-dx,y-3),(12-dx,y-4),(19-dx,35),(16-dx,42),(9-dx,y+5),(x-dx,y+4)],nail.ink)
    ImageDraw.Draw(im).ellipse([rig.point(x-dx-5,y-4.3),rig.point(x-dx+5,y+4.3)],fill=nail.ink)
    nail.draw_head(im,(cx-dx,cy,roll,spread,[(x-dx,y,w,h) for x,y,w,h in eyes],'side'),lag,depth,yaw)
    p=internal(outline(cool(rig.resolve(im))))
    l,t,r,b=p.getbbox();assert l*t and r<144 and b<160,(j,p.getbbox())
    tile=Image.new('RGBA',(192,180));tile.alpha_composite(p,(24+dx,10));return tile
frames={j:extract(row) for j,row in refs.items()}
frames.update({j:draw(j) for j in poses})
# A short rounded hand follows the underside of the jaw during the reach.
for j,x,y in [(1,-11,54),(2,-16,51)]:
    p=Image.new('RGBA',(192*4,180*4))
    ImageDraw.Draw(p).ellipse(((96+x-5)*4,(64+y-4)*4,(96+x+6)*4,(64+y+4)*4),fill='#151526')
    p=p.resize((192,180),1);p.alpha_composite(frames[j]);frames[j]=p
def sheet():
    grid=Image.new('RGB',(1120,880),'#1d2b3e')
    for j in range(19):
        x=j%4*280;y=j//4*176
        for k,im in enumerate((orig(j),frames[j])):
            p=im.crop((38,11,178,169))
            pos=x+140*k,y
            grid.paste('#52677e',(*pos,pos[0]+139,y+158));grid.paste(p,pos,p)
        n,i=next(key for key,val in raw.items() if val[-1]==names[j])
        ImageDraw.Draw(grid).text((x+138,y+166),f'{n}  {i:02}',anchor='mm',fill='white')
    grid.save(out/'sheet.png')
sheet()
# Allocate only unused space. Original addresses, runtime and scene guards stay intact.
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
coords={j:r[1:] for j,r in refs.items()}
for j in sorted([1,2,*poses],key=lambda j:-frames[j].getbbox()[3]+frames[j].getbbox()[1]):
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
for (n,i),(_,_,_,sprite) in raw.items():
    rows.append([f'{n}|{i}|{sprite}',*coords[names.index(sprite)]])
assert len(rows)==len(set(r[0] for r in rows))==974
stage=Path('dist/HazelKnight-1.0.0-test40')
target=stage/'BepInEx/plugins/HazelKnight';target.mkdir(parents=True,exist_ok=True)
for f in base.iterdir():
    if f.name not in ('Hazel.png','Hazel.tsv'):shutil.copy2(f,target/f.name)
atlas.save(target/'Hazel.png')
with (target/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
info=(base.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 39','Test 40')
(stage/'README.txt').write_text('\n'.join(info+['新增水晶之心获取与收手，保留 Test 39 的通用入梦与剧情保护。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==11 and z.testzip() is None
    for name in z.namelist():assert z.read(name)==(stage/name).read_bytes()

page=Image.open(target/'Hazel.png').convert('RGBA')
saved=list(csv.reader((target/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
assert saved[:934]==rows[:934]
for row in saved[934:]:
    j=names.index(row[0].split('|')[-1])
    assert extract(row).convert('RGBa').tobytes()==frames[j].convert('RGBa').tobytes()
    frames[j]=extract(row)
sheet()
movie=out/'crystal.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x630','-r','60','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
count=0
for rate in (1,3):
    for group in ([1,2,3,4],[1,'1 Back']):
        for part in group:
            n='Collect SD '+str(part)
            for i in range(len(clips[n]['frames'])):
                j=names.index(raw[n,i][-1])
                canvas=Image.new('RGB',(1152,630),'#192839');d=ImageDraw.Draw(canvas)
                for k,(im,label) in enumerate([(orig(j),'原版小骑士'),(frames[j],'灰泽满   Test 40')]):
                    x=k*576
                    d.rectangle((x+2,42,x+573,581),fill='#50637d')
                    d.line((x+2,501,x+573,501),fill='#778da6')
                    d.text((x+288,21),label,font=font,anchor='mm',fill='white')
                    q=im.resize((576,540),0);canvas.paste(q,(x,42),q)
                label='原速' if rate==1 else '三倍慢放'
                if part==3:label+='   ·   悬停示意'
                d.text((576,605),f'{n}   /   {i:02}      '+label,font=font,anchor='mm',fill='white')
                dt=round(60/clips[n]['fps'])*rate
                if part==3:dt=30
                if part==group[-1] and i==len(clips[n]['frames'])-1:dt+=21
                proc.stdin.write(canvas.tobytes()*dt);count+=dt
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print(archive,count)

