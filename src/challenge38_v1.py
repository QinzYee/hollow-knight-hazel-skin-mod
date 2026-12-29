from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw
import sys,csv
out=Path('result_show/1.0/challenge-38');out.mkdir(exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[137,139])
dest=Path('dist/HazelKnight-1.0.0-test37/BepInEx/plugins/HazelKnight')
rows=list(csv.reader((dest/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
byname={k.split('|')[-1]:k for k,*_ in rows}

import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
import numpy as np,math
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
S=rig.S
# Face centre, roll, spread, horn depth, root yaw, curl lag, neck, hip, skirt, torso.
poses={
0:(-3,19,-4,.65,1,132,1,-4,-3,76,218),
1:(-9,20,-9,1.26,.97,100,7,-7,-3,75,188),
5:(-3,20,4,1.26,.89,91,-7,-4,-3,77,179),
6:(-2,25,8,1.08,.59,72,-13,-6,-8,79,152),
7:(-4,25,-4,1.16,.67,80,13,-8,-12,72,161),
8:(-13,21,-5,1.26,.99,95,17,-11,-10,74,173),
9:(-13,21,-5,1.26,.99,95,8,-11,-10,75,175),
10:(-13,21,-5,1.26,.99,95,1,-11,-10,75,176),
11:(-13,21,-5,1.26,.99,95,-3,-11,-10,75,177),
12:(-2,25,8,1.08,.59,72,-6,-6,-8,79,152),
13:(-3,19,-4,.65,1,132,6,-4,-3,76,218)}
# Feet share a curved inner arch. The forward foot braces as the nail clears the back.
feet={
0:[(-14,61),(-14,76),(-10,84),(-6,85),(-6,78),(-2,78),(2,86),(6,87),(10,81),(9,60)],
1:[(-15,61),(-12,77),(-10,84),(-6,85),(-6,77),(-2,77),(0,85),(4,85),(9,75),(10,60)],
5:[(-15,61),(-12,78),(-9,86),(-6,87),(-5,78),(-1,78),(1,87),(5,85),(9,75),(10,58)],
6:[(-21,61),(-20,74),(-15,81),(-11,81),(-12,76),(-5,75),(0,81),(-1,86),(3,87),(8,79),(5,60)],
7:[(-26,56),(-31,72),(-33,85),(-30,88),(-22,80),(-13,76),(-5,77),(4,86),(8,87),(6,77),(1,56)],
8:[(-23,57),(-26,76),(-28,86),(-25,88),(-18,80),(-11,74),(-5,76),(3,86),(7,88),(6,79),(1,56)]}
# Root and tip follow the source blade on its own plane.
blade={0:(-22,47,9,82),1:(-19,46,17,75),5:(-22,46,14,71),6:(-23,39,-11,68),7:(-35,40,-54,-10),8:(-34,63,-81,69),9:(-34,57,-78,66),10:(-34,57,-78,66),11:(-34,57,-78,66),12:(-23,39,-11,68),13:(-21,47,-7,84)}
def render(j):
    cx,cy,roll,spread,depth,yaw,lag,nx,hx,b,turn=poses[j]
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),feet[{12:6,13:0}.get(j,min(j,8))],nail.ink)
    nail.draw_coat(im,'rear',cy+15,0,(nx,hx-16,hx+16,b,0),(hx-16,hx+16),turn_deg=turn)
    head=Image.new('RGBA',rig.SIZE)
    eye=[(18,24,2.6,7)] if j in (0,13) else []
    nail.draw_head(head,(cx,cy,roll,spread,eye,'rear'),lag,depth,yaw)
    frame=Image.new('RGBA',(192*S,160*S))
    def add(layer):frame.alpha_composite(layer,(24*S,0))
    def weapon():
        x,y,X,Y=blade[j];L=math.hypot(X-x,Y-y);c=(X-x)/L;s=(Y-y)/L
        def pt(u,v):return round((96+x+u*c-v*s)*S),round((54+y+u*s+v*c)*S)
        d=ImageDraw.Draw(frame)
        if j in (7,8):
            # One exposure of the blade crossing the pivot, behind the solid edge.
            trail=Image.new('RGBA',frame.size)
            for step in range(25,0,-1):
                theta=math.atan2(s,c)+(.88 if j==7 else .57)*step/25
                u,v=math.cos(theta),math.sin(theta)
                def smear(h,r):return (round((96+x+h*u-r*v)*S),round((54+y+h*v+r*u)*S))
                ImageDraw.Draw(trail).polygon([smear(0,-5),smear(L,-1),smear(L,2),smear(0,6)],fill=(188,178,202,round(212*(1-step/26))))
            frame.alpha_composite(trail)
        for inset,col in [(0,nail.ink),(1.85,'#b6aabd')]:
            d.polygon([pt(-10+inset,-3.6+inset),pt(-10+inset,3.6-inset),pt(inset,3.6-inset),pt(inset,7-inset),pt(.36*L,5-inset),pt(L-5*inset,0),pt(.36*L,-5+inset),pt(inset,-7+inset),pt(inset,-3.6+inset)],fill=col)
        if 7<=j<=11:
            d.ellipse([(round((96+x-7*c+e*4.6)*S),round((54+y-7*s+e*4.6)*S)) for e in [-1,1]],fill=nail.ink)
    if 7<=j<=11:weapon()
    add(im);add(head)
    if j<7 or j>11:weapon()
    return internal(outline(cool(frame.convert('RGBa').resize((192,160),1).convert('RGBA'))))
frames={j:render(j) for j in poses}
def source(j):
    a,x,y,k=list(raw.values())[j];p=Image.new('RGBA',(192,160));p.alpha_composite(Image.fromarray(a),(96+x,54+y));return p
def pair(j):
    p=Image.new('RGB',(296,168),'#556881')
    for i,im in enumerate([source(j),frames[j]]):
        tile=im.crop((6,0,154,160));p.paste(tile,(i*148,0),tile)
    ImageDraw.Draw(p).text((4,4),str(j) if j<12 else 'End '+str(j-12))
    return p
sheet=Image.new('RGB',(888,672),'#253241')
for i,j in enumerate(poses):sheet.paste(pair(j),(296*(i%3),168*(i//3)))
sheet.save(out/'sheet.png')

# Allocate only unused space. Original addresses, runtime and scene guards stay intact.
import shutil,zipfile,subprocess,imageio_ffmpeg
from PIL import ImageFont
atlas=Image.open(dest/'Hazel.png').convert('RGBA')
old=atlas
atlas=Image.new('RGBA',old.size)
for row in rows:
    x,y,w,h=map(int,row[1:5])
    atlas.paste(old.crop((x,y,x+w,y+h)),(x,y))
used=Image.new('L',atlas.size)
def reserve(x,y,w,h):
    ImageDraw.Draw(used).rectangle((x-6,y-6,x+w+5,y+h+5),255)
for row in rows:reserve(*map(int,row[1:5]))
coords={}
for j in sorted(poses,key=lambda j:-frames[j].getbbox()[3]+frames[j].getbbox()[1]):
    p=frames[j];l,t,r,b=p.getbbox();assert l*t and r<192 and b<160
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
    coords[j]=[x,y,w,h,96-l,54-t]
    q=Image.new('RGBA',p.size);q.paste(atlas.crop((x,y,x+w,y+h)),(l,t))
    assert q.convert('RGBa').tobytes()==p.convert('RGBa').tobytes()
    frames[j]=q
for row in rows:
    x,y,w,h=map(int,row[1:5]);box=x,y,x+w,y+h
    assert atlas.crop(box).tobytes()==old.crop(box).tobytes()
def cel(j):return 1 if 1<=j<=4 else j
for j,((n,i),(_,_,_,sprite)) in enumerate(raw.items()):
    assert clips[n]['fps']==12
    rows.append([f'{n}|{i}|{sprite}',*coords[cel(j)]])
assert len(rows)==len(set(r[0] for r in rows))==934
stage=Path('dist/HazelKnight-1.0.0-test38')
target=stage/'BepInEx/plugins/HazelKnight';target.mkdir(parents=True,exist_ok=True)
for f in dest.iterdir():
    if f.name not in ('Hazel.png','Hazel.tsv'):shutil.copy2(f,target/f.name)
atlas.save(target/'Hazel.png')
with (target/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
info=(dest.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 37','Test 38')
(stage/'README.txt').write_text('\n'.join(info+['新增挑战起手与收势，沿用 Test 37 服装与剧情保护。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==9 and z.testzip() is None
    for name in z.namelist():assert z.read(name)==(stage/name).read_bytes()
movie=out/'challenge.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x560','-r','48','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',str(movie)],stdin=subprocess.PIPE)
count=0
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
for rate in (1,1,4):
    for j,(n,i) in enumerate(raw):
        canvas=Image.new('RGB',(1152,560),'#1a273a')
        d=ImageDraw.Draw(canvas)
        for h,(im,label) in enumerate([(source(j),'原版小骑士'),(frames[cel(j)],'灰泽满  ·  Test 38')]):
            x=576*h
            d.rectangle((x+2,40,x+573,519),fill='#546a83')
            d.line((x+2,466,x+573,466),fill='#788fa6')
            d.text((x+288,20),label,font=font,anchor='mm',fill='white')
            q=im.resize((576,480),0);canvas.paste(q,(x,40),q)
        d.text((576,539),f'{n}  {i:02}    '+('原速' if rate==1 else '四倍慢放'),font=font,anchor='mm',fill='white')
        dt=4*rate+(24 if j in (11,13) else 0)
        proc.stdin.write(canvas.tobytes()*dt);count+=dt
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print(archive,count)

