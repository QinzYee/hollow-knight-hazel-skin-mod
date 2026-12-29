"""Test 33. Ordinary magical pickups, both endings, fall and landing."""
from native_v1 import read_clips
from pathlib import Path
import sys,csv
from PIL import Image,ImageDraw
detail=False
refit='--refit' in sys.argv or detail
out=Path('result_show/1.0/magic-34' if refit else 'result_show/1.0/magic-33');out.mkdir(exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[27,28,29,138,62,63])
uni={a[3]:a for a in raw.values()}
for n,c in clips.items():print(n,c['fps'],c['loopStart'],[list(uni).index(a[3]) for k,a in raw.items() if k[0]==n])

import math,numpy as np,shutil,zipfile,subprocess,imageio_ffmpeg
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
from school_knit_v1 import original_trim
from PIL import ImageFilter,ImageFont
rig.school_knit=rig.anchored_uniform=True
rig.pickup_hem=refit
rig.uniform_trim=original_trim(rig.base)
src=Path('dist/HazelKnight-1.0.0-test32/BepInEx/plugins/HazelKnight')
if getattr(rig,'dress36',False):
    detail=refit=rig.pickup_hem=True
    if getattr(rig,'dress37',False):from trim37_v1 import master_trim
    else:from trim36_v1 import master_trim
    rig.uniform_trim=master_trim()
    out=rig.ROOT/'result_show/1.0/uniform-36/magic'
    if getattr(rig,'dress37',False):out=out.parent.with_name('uniform-37')/'magic'
    out.mkdir(parents=True,exist_ok=True)
    src=out.parent/'build/pickup-base/BepInEx/plugins/HazelKnight'
atlas=Image.open(src/'Hazel.png').convert('RGBA')
rows=list(csv.reader((src/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
tiles={k.split('|')[2]:list(map(int,r)) for k,*r in rows if k.startswith('Collect Heart Piece')}
def extract(s):
    if refit:
        from acquisition_pose_v1 import shard
        j=list(tiles).index(s)
        im=red(shard([16,17,18,19,20,21,22,23,24,25,17,16][j]))
        return flash(im,{3:.28,4:.14}[j]) if j in (3,4) else im
    x,y,w,h,u,v=tiles[s]
    im=Image.new('RGBA',(144,160));im.paste(atlas.crop((x,y,x+w,y+h)),(72-u,54-v))
    return im
def flash(im,t):
    glow=Image.new('RGBA',im.size,'#ffe9ff')
    glow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(3)).point(lambda a:round(a*t*.78)))
    x=im.copy()
    x.paste('#fff4ff',(0,0,*im.size),im.getchannel('A').point(lambda a:round(a*t)))
    x.putalpha(im.getchannel('A'))
    return Image.alpha_composite(glow,x)
def finish(im):
    return red(internal(outline(cool(rig.resolve(im)))))
def red(im):
    a=np.array(im)
    r,g,b,alpha=a.astype(np.float32).transpose(2,0,1)
    weight=np.clip((222-g)/48,0,1)*np.clip((r-g-12)/32,0,1)*np.clip((r-68)/76,0,1)*np.clip((b-g+10)/10,0,1)*np.clip((alpha-100)/130,0,1)
    a[:,:,:3]=np.clip(np.rint(a[:,:,:3]+weight[:,:,None]*[12,-13,-11]),0,255)
    return Image.fromarray(a)
def ready(j):
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    shift=[0,-1,1,0,-1,1][j]
    x=3+shift
    rig.contour(d,[(x-10,63),(x+10,63),(x+9,81),(x+6,87),(x,80),(x-4,87),(x-8,80)],nail.ink)
    rig.back_grip(d,17,45,-18)
    nail.draw_coat(im,'back',39,0,(-3,-16,16,77,0),(x-17,x+17),turn_deg=14)
    nail.draw_head(im,(-8,27,-8,1.06,[(-21,38,4.8,7),(-1,37,6,7.6)],'back'),[-6,-3,0,2,0,-3][j],.83,-17)
    return finish(im)
# Skull centre, head pitch, horn depth, visible eyes, shoulder and pelvis,
# toe contacts and hair angle, read in the original pivot space.
keys={
19:(19,0,101,.74,[(30,-14,4,8)],(5,4),(-7,29),[(-14,44),(-1,43)],-18),
20:(20,1,106,.72,[(32,-11,4,8)],(7,7),(-13,24),[(-23,36),(-12,40)],-29),
21:(20,1,106,.72,[(32,-11,4,8)],(7,7),(-13,24),[(-23,36),(-12,40)],-29),
22:(21,5,111,.73,[(33,-6,4,8)],(6,8),(-14,19),[(-28,30),(-19,37)],-40),
23:(23,13,115,.72,[(33,2,4,8)],(7,12),(-15,15),[(-30,27),(-24,34)],-46),
24:(19,23,133,.65,[],(3,15),(-18,7),[(-36,9),(-31,20)],-69),
25:(18,32,144,.65,[],(6,16),(-10,-2),[(-24,-17),(-30,-4)],-92),
27:(19,43,92,.77,[(26,35,6,8),(19,19,3,7)],(1,38),(-20,24),[(-32,4),(-40,13)],-101),
28:(18,42,84,.78,[(19,20,5,8),(16,46,6,8)],(-1,39),(-22,25),[(-33,4),(-41,15)],-107),
29:(10,44,77,.82,[(-4,40,6,8),(7,23,3,7)],(-8,42),(-28,26),[(-37,7),(-45,15)],-112),
30:(11,43,76,.82,[(-4,39,6,8),(8,22,3,7)],(-7,42),(-28,25),[(-37,6),(-45,14)],-115),
31:(11,45,78,.82,[(-4,41,6,8),(8,24,3,7)],(-7,44),(-28,28),[(-37,10),(-45,18)],-109),
32:(15,49,113,.79,[(19,29,5,8),(8,54,6,8)],(-4,45),(-29,44),[(-47,47),(-42,60)],-83),
33:(17,61,81,.76,[(11,68,6,8),(19,81,3,7)],(-4,65),(-32,68),[(-52,56),(-48,70)],-74)}
def tumble(j):
    cx,cy,ang,depth,eyes,(x,y),(hx,hy),feet,hair=keys[j]
    im=Image.new('RGBA',rig.SIZE)
    length=math.hypot(hx-x,hy-y)
    dx,dy=(hx-x)/length,(hy-y)/length
    def p(u,v):return x+u*dy+v*dx,y-u*dx+v*dy
    def coat():
        d=ImageDraw.Draw(im)
        def patch(path,c):rig.contour(d,[p(u,v) for u,v in path],c)
        t=length
        for z,(fx,fy) in enumerate(feet):
            u=(fx-x)*dy-(fy-y)*dx;v=(fx-x)*dx+(fy-y)*dy
            q=-5 if z==0 else 5
            patch([(q-6,t-5),(q+6,t-5),(u+4,v-6),(u,v),(u-4,v-4)],nail.ink)
        if refit:
            # Jacket overlaps the waistband in torso coordinates, including
            # when the whole character lands sideways.
            skirt=[(-14.7,t+3),(-14.4,t+4.8),(-12,t+5.7),(0,t+7),(12,t+5.7),(14.4,t+4.8),(14.7,t+3)] if detail else [(-15,t+5),(0,t+7),(15,t+5)]
            patch([(-12,t-6),*skirt,(12,t-6)],nail.ink)
            for a in (-1,-.5,0,.5):
                b=a+.5
                patch([(a*11.5+.8,t-3),(b*11.5-.8,t-3),(b*14-.8,t+4.4-b*b),(a*14+.8,t+4.4-a*a)],'#8594b6')
            hem=[(-17.5,t-4),(-17.4,t-2),(-16,t-.7),(-14,t),(0,t+1),(14,t),(16,t-.7),(17.4,t-2),(17.5,t-4)] if detail else [(-18,t-2),(-14,t),(0,t+1),(14,t),(18,t-2)]
            patch([(-8,-4),(-13,t*.44),*hem,(13,t*.44),(8,-4)],nail.ink)
            patch([(-6,-1),(-11,t*.48),(-15,t-3),(0,t-1.5),(15,t-3),(11,t*.48),(6,-1)],'#423e4d')
            patch([(-5,0),(-12,t-5),(5,t-6),(6,t*.46),(3,0)],'#514c57')
            if j>=27:rig.bone(im,rig.uniform_trim,(360,1160),(x,y),(.067*dy,-.067*dx),(.063*dx,.063*dy))
            return
        patch([(-14,t-7),(-15,t+4),(0,t+6),(15,t+4),(14,t-7)],nail.ink)
        for u in (-13,-6.5,0,6.5):
            patch([(u,t-2),(u+5,t-2),(u+5,t+3),(u,t+3)],'#8594b6')
        patch([(-8,-4),(-15,t*.55),(-17,t-2),(0,t),(17,t-2),(14,t*.46),(8,-4)],nail.ink)
        patch([(-6,-1),(-12,t*.6),(-14,t-4),(0,t-3),(14,t-4),(12,t*.58),(6,-1)],'#423e4d')
        patch([(-5,0),(-12,t-5),(5,t-6),(6,t*.46),(3,0)],'#514c57')
        if j>=27:rig.bone(im,rig.uniform_trim,(360,1160),(x,y),(.067*dy,-.067*dx),(.063*dx,.063*dy))
    if j>=27:coat()
    # The tie travels around the back of the skull, never between the horns.
    rootx,rooty,lag={
      19:(13,18,21),20:(13,19,30),21:(13,19,36),22:(10,22,45),
      23:(12,30,57),24:(6,37,80),25:(0,37,106),
      27:(12,22,134),28:(12,21,143),29:(7,24,151),30:(8,23,149),
      31:(8,25,145),32:(4,29,109),33:(7,42,84)}[j]
    a=math.radians(lag);c,s=.072*math.cos(a),.072*math.sin(a)
    def lock():rig.bone(im,nail.hair,(642,722),(rootx,rooty),(c,s),(-s,c))
    if j>=27:rootx-=7;rooty-=3
    lock()
    nail.draw_head(im,(cx,cy,ang,1.10,eyes,'roll_far' if j<27 else 'roll_front'),0,depth)

    if j<27:coat()
    return finish(im)
frames=[]
for j,s in enumerate(uni):
    if s in tiles:im=extract(s)
    elif j<6:im=ready(j)
    elif j in (15,16):im=flash(frames[j-3],.44)
    elif j==17:im=frames[8]
    elif j in (18,26):im=flash(extract('collect_magical0017'),.21) if j==18 else extract('collect_magical0017')
    else:
        im=tumble(j)
        if j in (19,20):im=flash(im,.36 if j==19 else .22)
    frames.append(im)
pairs=[]
sheet=Image.new('RGB',(4*304,9*168),'#52647e')
for j,(a,x,y,s) in enumerate(uni.values()):
    pair=Image.new('RGB',(304,168),'#52647e')
    ref=Image.fromarray(a);pair.paste(ref,(76+x,54+y),ref)
    pair.paste(frames[j],(156,0),frames[j])
    ImageDraw.Draw(pair).text((5,151),f'Original   {j:02}                              Hazel   {j:02}',fill='white')
    pairs.append(pair);sheet.paste(pair,(304*(j%4),168*(j//4)))
sheet.save(out/'pairs.png')
sheet.crop((0,0,1216,336)).save(out/'first.png')
sheet.crop((0,672,1216,1512)).save(out/'tumble.png')

# Original timeline plus a slow pass. Hold the loop for one extra cycle.
movie=out/'magic.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','912x504','-r','48','-i','-','-c:v','libx264','-crf','15','-g','24','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
total=0
for slug,ids in [('fall',[0,1,2,4,5]),('return',[0,1,3])]:
    seq=[]
    for i in ids:
        n=list(clips)[i];ks=[k for k in raw if k[0]==n]
        seq.extend(ks)
        if i in (1,4):seq.extend(ks[clips[n]['loopStart']:])
    for rate in (1,3):
        pics=[];dur=[]
        for k in seq:
            n,i=k;j=list(uni).index(raw[k][3])
            p=pairs[j].resize((912,504),Image.Resampling.LANCZOS)
            d=ImageDraw.Draw(p);d.rectangle((0,444,912,504),fill='#182438')
            for x,t in [(170,'原版'),(742,'灰泽满')]:
                d.text((x,475),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22),anchor='mm',fill='white')
            d.text((456,475),f'{n}   {i:02}   '+('原速' if rate==1 else '慢放'),font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18),anchor='mm',fill='#a7e1da')
            dt=4*rate+(24 if k==seq[-1] else 0)
            total+=dt;proc.stdin.write(p.tobytes()*dt)
            pics.append(p.resize((608,336)));dur.append(round(dt*1000/48))
        if rate==3:pics[0].save(out/(slug+'.gif'),save_all=True,append_images=pics[1:],duration=dur,loop=0,disposal=2)
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==total
page=Image.new('RGBA',(4096,4096));page.paste(atlas)
boxes=set(tuple(map(int,r[1:5])) for r in rows)
occupied=Image.new('L',page.size)
def reserve(x,y,w,h):
    ImageDraw.Draw(occupied).rectangle((x-6,y-6,x+w+5,y+h+5),255)
for box in boxes:reserve(*box)
coords={};seen={}
for j in sorted(range(len(frames)),key=lambda i: -frames[i].getbbox()[3]+frames[i].getbbox()[1]):
    im=frames[j]
    if not refit and list(uni)[j] in tiles:
        coords[j]=tiles[list(uni)[j]];continue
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
assert len(rows)==len(set(r[0] for r in rows))==920
assert page.crop((0,0,4096,4096)).size==atlas.size
for r in rows[:881]:
    x,y,w,h=map(int,r[1:5]);box=(x,y,x+w,y+h)
    assert page.crop(box).tobytes()==atlas.crop(box).tobytes()
for j,im in enumerate(frames):
    x,y,w,h,u,v=coords[j];test=Image.new('RGBA',im.size)
    test.paste(page.crop((x,y,x+w,y+h)),(72-u,54-v))
    assert test.convert('RGBa').tobytes()==im.convert('RGBa').tobytes()

if refit:
    for row in rows[:881]:
        n,i,s=row[0].split('|')
        if n=='Collect Heart Piece':row[1:]=coords[6+int(i)]
        if n=='Collect Heart Piece End':row[1:]=coords[[26,7,6][int(i)]]
stage=Path('dist/HazelKnight-1.0.0-test34' if refit else 'dist/HazelKnight-1.0.0-test33')
if detail:stage=stage.with_name('HazelKnight-1.0.0-test36')
if getattr(rig,'dress37',False):stage=stage.with_name('HazelKnight-1.0.0-test37')
dest=stage/'BepInEx/plugins/HazelKnight'
dest.mkdir(parents=True,exist_ok=True)
for f in src.iterdir():
    if f.is_file() and f.name not in ('Hazel.png','Hazel.tsv'):shutil.copy2(f,dest/f.name)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
info=(src.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 32','Test 34' if refit else 'Test 33')
if detail:info[0]=info[0].replace('Test 34','Test 36')
note='调整领口、领带、袖章和绿冻挂件，沿用 Test 35 裙型与剧情保护。仅离线验证。' if detail else '新增魔法物品获取、翻落和落地，保留 Test 32 动作与剧情保护。仅离线验证。'
if getattr(rig,'dress37',False):
    info[0]=info[0].replace('Test 36','Test 37')
    note='左上臂红袖章、右胸绿冻与短翻领，保留原动作及剧情保护。仅离线验证。'
(stage/'README.txt').write_text('\n'.join(info+[note]),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(dest.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:assert len(z.namelist())==9 and z.testzip() is None
print(archive,len(rows),len(seen))



