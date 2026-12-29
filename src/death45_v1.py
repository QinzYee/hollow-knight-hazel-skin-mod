from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,sys,numpy as np
out=Path('result_show/1.0/death-45');out.mkdir(exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[16,18,19,163,44,45,52,80])
base=Path('dist/HazelKnight-1.0.0-test44/BepInEx/plugins/HazelKnight')
rows=list(csv.reader((base/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
known={k.split('|')[-1]:k for k,*_ in rows}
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
        refs[j]=matches[-1]

from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
import motion_v1 as rig,nail_v1 as nail
import math
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
def done(im):
    p=internal(outline(cool(rig.resolve(im))))
    l,t,r,b=p.getbbox()
    assert l*t and r<144 and b<160,p.getbbox()
    frame=Image.new('RGBA',(192,180));frame.alpha_composite(p,(24,10));return frame
def death(j):
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    if j<5:
        cx=[-16,-17,-18,-19,-20][j];cy=[23,24,25,27,27][j]
        y=[30,31,31,33,34][j]
        gaze=[(cx-17,y+5,4.8,7),(cx+11,y,6.7,8)]
        bottom=[82,81,81,79,74][j]
        nx=cx+5;hx=-8-j;hy=bottom-13
        rig.contour(d,[(hx-13,hy-12),(hx-14,hy+4),(hx-10,bottom-4),(hx-6,bottom-7),(hx-2,bottom-9),(hx+1,bottom),(hx+5,bottom-2),(hx+11,hy+3),(hx+10,hy-12)],nail.ink)
        rig.back_grip(d,nx+19,cy+12,-12)
        coat=Image.new('RGBA',im.size)
        nail.draw_coat(coat,'back',cy+13,0,(nx,hx-16,hx+16,hy,0),(hx-16,hx+16),turn_deg=12+j)
        im.alpha_composite(coat)
        nail.draw_head(im,(cx,cy,-14+j*.65,1.04,gaze,'back'),[-30,-25,-31,-22,-14][j],1.1,-12)
    elif j<12:
        # Separate the dark fragments from the same clothed silhouette the player saw.
        t=j-5
        y=5-(j%2==1)+int(j==5)
        cy=4-(t%2)
        rig.contour(d,[(-17,22),(12,23),(15,51),(20,69),(17,71),(5,59),(-3,58),(-10,67),(-12,71),(-15,68),(-14,50)],nail.ink)
        layer=Image.new('RGBA',im.size)
        nail.draw_coat(layer,'back',cy+13,0,(0,-16,16,56,0),(-17,17),turn_deg=4)
        im.alpha_composite(layer)
        a=np.array(im);Y,X=np.mgrid[:im.height,:im.width]/rig.S
        X-=72;Y-=54
        a[:,:,:3]=np.rint(a[:,:,:3]*max(.05,1-.29*t))
        edge=[78,76,74,72,67,58,31][t]
        a[Y>edge+3*np.sin(X*.42+t)+1.6*np.sin(X*1.1),:]=0
        im=Image.fromarray(a);d=ImageDraw.Draw(im)
        for k in range([0,3,10,19,25,31,35][t]):
            sign=(-1)**k;u=(k*13%23)/22;v=((k*7+k*k*3+t*11)%43)/42
            x=sign*(12+u*(31 if t<5 else 16)) if t<6 else sign*(2+u*16)
            h=38+v*21-u*12 if t<5 else 32+v*(44 if t==6 else 35)
            rad=.65+1.65*((k*13+t)%11)/10
            d.ellipse([rig.point(x-rad,h-rad),rig.point(x+rad,h+rad)],fill=nail.ink)
        # Curl dissolves with the jacket, leaving the detached mask.
        before=nail.hair
        try:
            if t:
                nail.hair=before.copy()
                nail.hair.putalpha(before.getchannel('A').point(lambda v:round(v*max(0,1-t/4))))
            nail.draw_head(im,(-7,cy,5,1.28,[(-23,y-1,6.8,7.4),(4,y+1,7,7.5)],'back'),-40+t*5,.78,-14+t*7)
        finally:nail.hair=before
    else:
        # Separate, centred head pivot. A fracture travels through the left socket.
        nail.draw_head(im,(0,16,0,1.39,[(-12,24,7,7),(15,23,7,7)],'roll_front'),0,1.06)
        if j==13:
            for line in [[(10,-6),(3,3),(-5,7),(-8,17),(-13,26),(-18,34)],[(-6,9),(-14,6),(-17,3)]]:
                d.line([rig.point(*p) for p in line],fill=nail.ink,width=rig.S*2)
    return done(im)
def prone(j):
    # Body rotates onto the floor. Keep the garment's seams local to the torso.
    cx,cy,roll,ex,ey,hx,hy,lean,lag={
      17:(-18,62,-90,-9,61,29,75,-75,11),
      36:(-18,62,-90,-9,61,29,75,-75,10),
      37:(-18,62,-89,-9,61,28,75,-74,9),
      18:(-18,61,-89,-9,60,28,75,-74,7),
      19:(-19,63,-87,-10,64,26,75,-72,5),
      20:(-20,58,-64,-14,60,22,75,-61,-4),
      21:(-18,51,-42,-20,58,14,76,-40,-16),
      22:(-18,47,-30,-25,57,10,77,-18,-21)}[j]
    cx+=14;ex+=14;hx+=14
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    rig.contour(d,[(hx-9,hy-9),(hx+4,hy-6),(hx+13,hy+4),(hx+14,89),(hx+6,89),(hx,85),(hx-4,89),(hx-9,89),(hx-11,hy+4)],nail.ink)
    rig.back_grip(d,hx-6,hy-14,lean*.3)
    coat=Image.new('RGBA',im.size)
    nail.draw_coat(coat,'side',39,0,(0,-16,16,76,0),(-16,16),turn_deg=42)
    # Rigidly rotate the drawn coat about its hem; no compression of the head.
    a=math.radians(lean);c=math.cos(a);s=math.sin(a)
    tx,ty=rig.point(hx,hy)
    ox,oy=rig.point(0,76)
    layer=coat.convert('RGBa').transform(im.size,Image.Transform.AFFINE,(c,s,ox-c*tx-s*ty,-s,c,oy+s*tx-c*ty),Image.Resampling.BICUBIC).convert('RGBA')
    im.alpha_composite(layer)
    gaze=[(ex,ey,5.6,8),(ex-19*math.cos(math.radians(roll)),ey-19*math.sin(math.radians(roll)),3,6.8)]
    nail.draw_head(im,(cx,cy,roll,.84,gaze,'side'),lag-23,1,-4)
    q=Image.new('RGBA',(192,180));q.alpha_composite(done(im),(-14,0));return q
frames={j:extract(r) for j,r in refs.items()}
for j in range(14):frames[j]=death(j)
for j in [17,18,19,20,21,22,36,37]:frames[j]=prone(j)
for j in (23,25,26,27):refs[j]=refs[24];frames[j]=frames[24]
refs[35]=refs[38];frames[35]=frames[38]
assert len(frames)==len(names)
def sheet():
 for part,indices in enumerate([range(17),[17,36,37,*range(18,25),28,29,30,31,32,33,34,35]]):
    img=Image.new('RGB',(1050,1020),'#566a81')
    for k,j in enumerate(indices):
        x=k%3*350;y=k//3*170
        for z,p in enumerate((orig(j),frames[j])):
            q=p.crop((10,10,184,180));img.paste(q,(x+z*175,y),q)
        ImageDraw.Draw(img).text((x+3,y+2),names[j][-4:],fill='white')
    img.save(out/f'sheet{part}.png')
sheet()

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
for j in sorted(set(frames)-set(refs),key=lambda j:-frames[j].getbbox()[3]+frames[j].getbbox()[1]):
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


stage=Path('dist/HazelKnight-1.0.0-test45')
target=stage/'BepInEx/plugins/HazelKnight'
for (n,i),(_,_,_,s) in raw.items():rows.append([f'{n}|{i}|{s}',*coords[names.index(s)]])
assert len(rows)==len(set(r[0] for r in rows))==1131,len(rows)
for f in base.iterdir():
    if f.name not in ('Hazel.png','Hazel.tsv','HazelKnight.dll'):shutil.copy2(f,target/f.name)
atlas.save(target/'Hazel.png')
with (target/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
info=(base.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 44','Test 45')
info[2]='将 BepInEx 文件夹合并到游戏根目录。请完整保留 11 个插件文件，包括新版 DLL、ShadeCloak.png 和入梦资源。'
(stage/'README.txt').write_text('\n'.join(info+['含长椅修复、死亡独立对象、梦境死亡、倒地起身与下冲落地。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==12 and z.testzip() is None
    for name in z.namelist():assert z.read(name)==(stage/name).read_bytes()

page=Image.open(target/'Hazel.png').convert('RGBA')
saved=list(csv.reader((target/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))

assert saved[:1031]==rows[:1031]
db={r[0]:r[1:] for r in saved}

for (n,i),(_,_,_,s) in raw.items():
    assert extract(['',*db[f'{n}|{i}|{s}']]).tobytes()==frames[names.index(s)].tobytes()
print(archive,len(db))

with open('docs/v1.0/coverage-test43.csv',encoding='utf-8-sig') as f: coverage=list(csv.reader(f))
with open('docs/v1.0/coverage-test45.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    for row in coverage:
        if row[0]=='20600' and row[2] in clips:
            assert int(row[5])==len(clips[row[2]]['frames'])
            row[4]=row[5];row[6]=''
        w.writerow(row)
extra,special=read_clips(Path(sys.argv[1]),[23,24,213])
clips.update(extra);raw.update(special)
movie=out/'death-compare.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x532','-r','60','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
count=0
for rate in (1,3):
    for n in ['Death','Death Head Normal','Death Head Cracked','Death Dream','Acid Death','Spike Death Antic','Spike Death','Prostrate','Prostrate Rise','Wake Up Ground','Dash Down Land']:
        fps=clips[n]['fps'];total=len(clips[n]['frames'])
        for i in range(total):
            a,x,y,s=raw[n,i]
            key=f'{n}|{i}|{s}'
            origpic=Image.new('RGBA',(240,212));origpic.alpha_composite(Image.fromarray(a),(120+x,90+y))
            X,Y,W,H,U,V=map(int,db[key])
            pic=Image.new('RGBA',origpic.size);pic.alpha_composite(page.crop((X,Y,X+W,Y+H)),(120-U,90-V))
            canvas=Image.new('RGB',(960,532),'#192839');d=ImageDraw.Draw(canvas)
            for off,p,label in [(0,origpic,'原版小骑士'),(480,pic,'灰泽满   Test 45')]:
                d.rectangle((off+2,48,off+477,471),fill='#50637d')
                q=p.resize((480,424),0);canvas.paste(q,(off,48),q)
                d.text((off+240,24),label,font=font,anchor='mm',fill='white')
            speed='原速' if rate==1 else '三倍慢放'
            d.text((480,500),f'{n}    /    {i:02}      '+speed,font=font,anchor='mm',fill='white')
            dt=round((i+1)*60*rate/fps)-round(i*60*rate/fps)+(30 if i==total-1 else 0)
            proc.stdin.write(canvas.tobytes()*dt);count+=dt
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print(movie,count)

