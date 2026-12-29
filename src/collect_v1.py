"""Common item pickup, mask shard and standing recovery. Offline only."""
import sys,math,csv,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from native_v1 import read_clips
import motion_v1 as rig,nail_v1 as nail,doors_v1 as doors
from cool_v1 import cool
from inner_ink_v1 import internal
from outline_v1 import outline
clips,raw=read_clips(Path(sys.argv[1]),[30,31,32,67,68,198])
uni={v[3]:v for v in raw.values()}
for n,c in clips.items():print(n,c['fps'],c['loopStart'],[list(uni).index(v[3]) for k,v in raw.items() if k[0]==n])
release31=getattr(rig,'anchored_uniform',False)
redraw=getattr(rig,'pickup32',False)
out=rig.ROOT/'result_show/1.0'/('collect-31' if release31 else 'collect-30')
if redraw:out=out.with_name('collect-32')
detail=getattr(rig,'dress36',False)
if detail:out=out.with_name('uniform-37' if getattr(rig,'dress37',False) else 'uniform-36')/'pickup'
out.mkdir(exist_ok=True)

prev=Path(sys.argv[2])
atlas=Image.open(prev/'Hazel.png').convert('RGBA')
rows=list(csv.reader((prev/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
tiles={r[0].split('|')[-1]:list(map(int,r[1:])) for r in rows}
def idle(s):
    x,y,w,h,u,v=tiles[s]
    assert (w,h,u,v)==(144,160,72,54)
    return atlas.crop((x,y,x+w,y+h))
def lower(im,l,r,b,top,split=0):
    m=(l+r)/2
    rig.contour(ImageDraw.Draw(im),[(l-2,top),(r+2,top),(r+4,b-6),(r+1,b-split),(r-2,b-split-2),(m,b-6),(l+2,b-2),(l-1,b),(l-4,b-6)],nail.ink)
def pickup_eyes(im,j):
    # Fit the enclosed eye in local game coordinates. The far eye meets
    # the outline, so follow the face boundary instead of counting holes.
    from scipy import ndimage as nd
    a,x,y,_=list(uni.values())[j]
    labels,_=nd.label((a[:,:,0]>155)&(a[:,:,3]>127))
    face=labels==np.bincount(labels.ravel())[1:].argmax()+1
    yy,xx=np.where(nd.binary_fill_holes(face)&~face)
    z=np.c_[xx+x+.5,yy+y+.5]
    eig,vec=np.linalg.eigh(np.cov(z.T))
    u=vec[:,0]
    if u[0]<0:u=-u
    v=np.array([-u[1],u[0]])
    center=z.mean(axis=0)
    rx,ry=2*np.sqrt(eig)
    white=np.asarray(im)[:,:,0]>180
    distance=0
    for t in np.arange(0,25,.25):
        px,py=rig.point(*(center-u*t))
        if not white[py,px]:break
        distance=t
    assert distance>10,(j,distance)
    far=center-u*(distance-(1.15 if j in (5,6) else 1.55))
    pen=ImageDraw.Draw(im)
    for c,w,h in [(center,rx*.96,ry*.96),(far,rx*.46,ry*.74)]:
        path=[c+u*w*math.cos(t)+v*h*math.sin(t) for t in np.arange(32)*math.pi/16]
        rig.contour(pen,path,nail.ink)
def bow(j):
    # Eye pivot, head roll, shoulder, hip, toe contacts, carried nail angle.
    ex,ey,angle,nx,ny,hx,hy,l,r,b,tilt={
    0:(-4,25.5,0,1,40,4,79,0,8,88,0),
    1:(-5,26.5,-3,0,41,3,79,-1,9,88,-6),
    2:(-9,30.7,-10,-2,44,5,79,0,13,88,-12),
    3:(-11,41,-21,-2,49,10,79,1,23,89,-20),
    4:(-18,54,-34,-7,56,11,79,2,23,88,-32),
    5:(-26,63,-47,-10,60,10,78,-1,23,87,-42),
    6:(-26,61,-43,-10,58,10,78,0,24,87,-36),
    7:(-25,55,-29,-10,55,9,79,0,23,89,-32),
    28:(-10,29,-7,-3,43,4,78,0,10,87,-4),
    29:(-4,26,-3,1,41,4,79,0,9,88,0),
    30:(-2.4,25.7,0,2,40,4,79,0,9,88,0)}[j]
    if j==0:return idle('idle_still_020000')
    im=Image.new('RGBA',rig.SIZE)
    lower(im,l+int(j>=3 and j<8)*3,r-int(j>=3 and j<8)*2,b,hy-5)
    rig.carry(im,(nx,ny),(.073,0),((hx-nx-2)/540,(hy-ny)/540),(nx+19,ny+9,tilt))
    a=math.radians(angle)
    c,s=math.cos(a)*48/636,math.sin(a)*48/636
    if j in (3,4,5,6,7):
        cx,cy,depth,roll,eh={3:(-7,33,.91,-21,8),4:(-15,46,.90,-33,7),
            5:(-19,51,.84,-41,5),6:(-18,50,.88,-39,5),7:(-17,45,.93,-27,7)}[j]
        gaze=[] if release31 else [(ex,ey,(3.4 if j in (5,6) else 5.2),eh)]
        nail.draw_head(im,(cx,cy,roll,.88,gaze,'side'),-3,depth,-6)
        if release31:pickup_eyes(im,j)
    else:rig.bone(im,rig.head,(283,957),(ex,ey),(c,s),(-s,c))
    return internal(outline(cool(rig.resolve(im))))
from acquisition_pose_v1 import shard
def flash(im,t):
    x=im.copy()
    x.paste((251,244,255,255),(0,0,*im.size),im.getchannel('A').point(lambda a:round(a*t)))
    x.putalpha(im.getchannel('A'))
    glow=Image.new('RGBA',im.size,'#ffe9ff')
    glow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(3)).point(lambda a:round(a*t*.78)))
    return Image.alpha_composite(glow,x)
frames=[]
for j,s in enumerate(uni):
    p={8:7,9:7,10:7,11:6,12:3,13:2,14:1,15:0,26:17,27:16}.get(j,j)
    if redraw and 2<=p<=7:
        from pickup32_v1 import draw
        im=draw(p,pickup_eyes,j==11)
    else:im=idle(s) if j>=31 else shard(p) if 16<=p<26 else bow(p)
    if release31 and j<31 and p!=0:im=rig.red_accents(im)
    if j in (8,9,10,19,20):im=flash(im,{8:.5,9:.82,10:.25,19:.28,20:.14}[j])
    print(j,im.getchannel('A').point(lambda p:255 if p>12 else 0).getbbox()) if j<11 else None
    frames.append(im)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',13)
pairs=[]
for j,(arr,x,y,s) in enumerate(uni.values()):
    pair=Image.new('RGB',(304,176),'#50647e')
    ref=Image.fromarray(arr)
    pair.paste(ref,(76+x,54+y),ref);pair.paste(frames[j],(156,0),frames[j])
    for xx,lab in [(76,'原版'),(228,'灰泽满')]:
        ImageDraw.Draw(pair).text((xx,164),f'{lab}  {j:02}',font=font,anchor='mm',fill='white')
    pairs.append(pair)
sheet=Image.new('RGB',(1216,1408))
for i,p in enumerate(pairs[:32]):sheet.paste(p,(304*(i%4),176*(i//4)))
sheet.save(out/'pairs.png')

sheet.crop((0,176,1216,352)).save(out/'low.png')

import subprocess,imageio_ffmpeg,zipfile
movie=out/'collect.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','912x528','-r','48','-i','-','-c:v','libx264','-crf','15','-g','24','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
total=0
for slug,ns in [('normal',list(clips)[:3]),('shard',list(clips)[3:5]),('stand',list(clips)[5:])]:
    seq=[]
    for n in ns:
        keys=[k for k in raw if k[0]==n]
        seq.extend(keys)
        if n=='Collect Heart Piece':seq.extend(keys[6:]*2)
    for rate in (1,3):
        pics=[];times=[0]
        for n,i in seq:
            j=list(uni).index(raw[n,i][3])
            p=pairs[j].resize((912,528),Image.Resampling.LANCZOS)
            d=ImageDraw.Draw(p)
            d.rectangle((0,454,911,527),fill='#182438')
            for x,t in [(228,'原版'),(684,'灰泽满')]:
                d.text((x,479),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22),anchor='mm',fill='white')
            d.text((456,509),f'{n}   {i:02}     '+('原速' if rate==1 else '慢放'),font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17),anchor='mm',fill='#a7e1d4')
            ticks=round(48*rate/clips[n]['fps'])
            if (n,i)==seq[-1]:ticks+=20
            total+=ticks
            proc.stdin.write(p.tobytes()*ticks)
            pics.append(p.resize((608,352)))
            times.append(times[-1]+ticks)
        if rate==3:
            durations=np.diff(np.rint(np.array(times)*100/48).astype(int)*10).tolist()
            pics[0].save(out/(slug+'.gif'),save_all=True,append_images=pics[1:],duration=durations,disposal=2,loop=0)
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==total
print('video',total/48)
# Reuse exact idle tiles, reserve padding around the others.
page=Image.new('RGBA',(4096,4096));page.paste(atlas)
boxes=set(tuple(map(int,r[1:5])) for r in rows)
occupied=Image.new('L',page.size)
def reserve(x,y,w,h):
    ImageDraw.Draw(occupied).rectangle((x-6,y-6,x+w+5,y+h+5),255)
for box in boxes:reserve(*box)
coords={};seen={}
for j in sorted(range(len(frames)),key=lambda i: -frames[i].getbbox()[3]+frames[i].getbbox()[1]):
    im=frames[j]
    if j>=31 or j in (0,15):
        coords[j]=tiles[list(uni)[j] if j>=31 else 'idle_still_020000'];continue
    if im.tobytes() in seen:
        coords[j]=seen[im.tobytes()];continue
    l,t,r,b=im.getbbox()
    assert 0<l<r<144 and 0<t<b<160,(j,im.getbbox())
    w,h=r-l,b-t
    region=np.asarray(occupied)
    slot=None
    for y in range(4,4096-h-3,4):
        line=region[y:y+h].max(axis=0)
        ends=np.where(np.diff(np.r_[False,line==0,False].astype(int)))[0].reshape(-1,2)
        for start,end in ends:
            x=max(4,int(start))
            if min(end,4092)-x>=w:slot=x,y;break
        if slot:break
    assert slot,j
    x,y=slot
    reserve(x,y,w,h)
    assert not page.crop((x,y,x+w,y+h)).getbbox()
    page.paste(im.crop((l,t,r,b)),slot)
    coords[j]=seen[im.tobytes()]=[x,y,w,h,72-l,54-t]
for (n,i),(_,_,_,s) in raw.items():rows.append([f'{n}|{i}|{s}',*coords[list(uni).index(s)]])
assert len(rows)==len(set(r[0] for r in rows))==881
assert page.crop((0,0,4096,4008)).size==atlas.size
for r in rows[:840]:
    x,y,w,h=map(int,r[1:5]);box=(x,y,x+w,y+h)
    assert page.crop(box).tobytes()==atlas.crop(box).tobytes()
for j,im in enumerate(frames):
    x,y,w,h,u,v=coords[j];test=Image.new('RGBA',im.size)
    test.paste(page.crop((x,y,x+w,y+h)),(72-u,54-v))
    assert test.convert('RGBa').tobytes()==im.convert('RGBa').tobytes()
stage=rig.ROOT/'dist'/('HazelKnight-1.0.0-test31' if release31 else 'HazelKnight-1.0.0-test30')
if redraw:stage=stage.with_name('HazelKnight-1.0.0-test32')
if detail:stage=out.parent/'build'/'pickup-base'
dest=stage/'BepInEx/plugins/HazelKnight'
dest.mkdir(parents=True,exist_ok=True)
runtime=rig.ROOT/'dist/HazelKnight-1.0.0-test30/BepInEx/plugins/HazelKnight' if release31 else prev
for f in runtime.iterdir():
    if f.is_file() and f.name not in ('Hazel.png','Hazel.tsv'):shutil.copy2(f,dest/f.name)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
info=(runtime.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 29','Test 30')
if release31:info[0]=info[0].replace('Test 30','Test 31')
note='轻阴影上衣已启用，沿用原衣饰锚点，增强樱桃和肩章的红色，修正普通拾取的双眼。仅做离线验证。' if release31 else '新增普通拾取、面具碎片和站立恢复，沿用 Test 29 衣服与剧情保护。仅做离线验证。'
if redraw:
    info[0]=info[0].replace('Test 31','Test 32')
    note='重做普通拾取的俯身、伸手和起身，其他动作沿用 Test 31。仅离线验证。'
(stage/'README.txt').write_text('\n'.join(info+[note]),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(dest.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:assert len(z.namelist())==9 and z.testzip() is None
print(archive,len(rows),len(seen))



