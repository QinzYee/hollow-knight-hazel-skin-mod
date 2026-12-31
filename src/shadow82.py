"""Use the approved Test 42 pose and rotate the intact master lock at its tie."""
from pathlib import Path
import sys,csv
from tempfile import TemporaryDirectory
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from native_v1 import read_clips
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
import motion_v1 as rig
game,target,out=map(Path,sys.argv[1:4])
with TemporaryDirectory() as temp:
    previous=rig.NATIVE
    rig.NATIVE=Path(temp)
    import nail_v1 as nail
    rig.NATIVE=previous
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True

def pose(angle):
    im=Image.new('RGBA',rig.SIZE)
    cx,cy,roll,spread,eyes,yaw,lag,depth=-5,33,-9,1.04,[(-21,45,4.5,7),(-3,43,6,8)],-11,angle,1.18
    rig.contour(ImageDraw.Draw(im),[(-13,53),(-14,71),(-10,77),(-7,79),(-6,73),(-1,75),(2,81),(6,80),(13,71),(14,54)],nail.ink)
    nail.draw_coat(im,'back',44,0,(0,-15,17,70,0),(-16,17),turn_deg=10)
    nail.draw_head(im,(cx,cy,roll,spread,eyes,'back'),lag,depth,yaw)
    p=internal(outline(cool(rig.resolve(im))))
    assert p.getbbox()[3]<160
    q=Image.new('RGBA',(448,400));q.alpha_composite(p,(152,146))
    a=np.array(q);a[293:]=0
    yy,xx=np.mgrid[-200:200,-224:224]
    for x,y,w,h in eyes:
        r=((xx-x)/(w*.55))**2+((yy-y)/(h*.58))**2
        mix=np.maximum(np.exp(-r*.46)*.60,np.clip(1.5-r,0,1))[:,:,None]
        a[:,:,:3]=np.rint(a[:,:,:3]*(1-mix)+np.array([255,253,247])*mix)
    a[a[:,:,3]==0]=0
    return Image.fromarray(a)

base=Path('dist/HazelKnight-1.0.0-test81/BepInEx/plugins/HazelKnight')
clips,raw=read_clips(game,[73,79,80,116,120,122,170,171])
names=('Shadow Dash Down','Shadow Dash Down Sharp')
atlas=Image.open(base/'Hazel.png').convert('RGBA')
table=(base/'Hazel.tsv').read_text(encoding='utf-8-sig').splitlines()
def lookup(rows):
    return {r[0]:tuple(map(int,r[1:])) for r in csv.reader(rows,delimiter='\t')}
old=lookup(table)
def key(n,i):return f'{n}|{i}|{raw[n,i][3]}'
def read(page,rows,n,i):
    p=Image.new('RGBA',(448,400))
    if key(n,i) in rows:
        x,y,w,h,u,v=rows[key(n,i)]
        p.paste(page.crop((x,y,x+w,y+h)),(224-u,200-v))
    else:
        pixels,x,y,_=raw[n,i]
        p.paste(Image.fromarray(pixels),(224+x,200+y))
    return p

def equal(a,b):return a.convert('RGBa').tobytes()==b.convert('RGBa').tobytes()
before=read(atlas,old,names[0],6)
assert equal(pose(-48),before),'Test 42 registration mismatch'
poses=[pose(angle) for angle in (-140,-151,-145,-130,-118)]
assert len({p.tobytes() for p in poses})==5
for p in poses:
    assert equal(p.crop((0,0,231,400)),before.crop((0,0,231,400)))
    assert equal(p.crop((0,256,448,400)),before.crop((0,256,448,400)))
    labels,count=ndimage.label(np.asarray(p)[:,:,3]>127,np.ones((3,3)))
    assert sum(sorted(np.bincount(labels.ravel())[1:],reverse=True)[1:])<=4
    l,t,r,b=p.getbbox()
    assert l>152 and t>146 and r<296 and b<306
# Use the free cells in Test 81's appended row, preserving the old rectangles.
keys={}
for j,p in enumerate(poses):
    x,y=2+196*(j+2),atlas.height-194
    assert not atlas.crop((x-2,y-2,x+194,y+194)).getbbox()
    assert all(a+w<=x-2 or a>=x+194 or b+h<=y-2 or b>=y+194 for a,b,w,h,_,_ in old.values())
    atlas.paste(p.crop((128,104,320,296)),(x,y))
    for n in names:
        assert clips[n]['fps']==25 and len(clips[n]['frames'])==11
        assert raw[n,j+6][3]=='shadow_dash_down0006'
        keys[key(n,j+6)]=(x,y,192,192,96,96)
atlas.save(target/'Hazel.png')
lines=[]
for row in table:
    k=row.split('\t')[0]
    lines.append(k+'\t'+'\t'.join(map(str,keys[k])) if k in keys else row)
(target/'Hazel.tsv').write_text('\n'.join(lines)+'\n',encoding='utf8')
new=lookup((target/'Hazel.tsv').read_text().splitlines())
assert {k for k in old if old[k]!=new[k]}==set(keys) and len(keys)==10
page=Image.open(target/'Hazel.png')
previous=Image.open(base/'Hazel.png')
for a,b,w,h,_,_ in set(old.values()):
    region=(a,b,a+w,b+h)
    assert page.crop(region).tobytes()==previous.crop(region).tobytes()
for n in names:
    for i,p in enumerate(poses):assert equal(read(page,new,n,i+6),p)
print('Verified ten new mappings, five connected cells, unchanged prior atlas cells.')

def compare(n,i,label):
    row=Image.new('RGB',(3*180,190),'#506780')
    pixels,x,y,_=raw[n,i]
    orig=Image.new('RGBA',(448,400))
    orig.paste(Image.fromarray(pixels),(224+x,200+y))
    for k,(title,p) in enumerate(zip(('Original','Test 81','Test 82'),(orig,read(previous,old,n,i),read(page,new,n,i)))):
        crop=p.crop((134,132,314,306))
        row.paste(crop,(k*180,16),crop)
        ImageDraw.Draw(row).text((90+k*180,10),f'{title}   {label}',anchor='mm')
    return row
strip=Image.new('RGB',(5*144,2*166),'#506780')
for j in range(5):
    for k,p in enumerate([before,read(page,new,names[0],j+6)]):
        cell=p.crop((152,146,296,306))
        strip.paste(cell,(144*j,166*k+6),cell)
        ImageDraw.Draw(strip).text((144*j+6,166*k+5),f'{81+k} / {6+j:02}')
strip.resize((1440,664),Image.Resampling.NEAREST).save(out/'return.png')
for z,n in enumerate(names):
    frames=[compare(n,i,f'{i:02}') for i in range(11)]
    frames.extend(compare('Dash Down Land',i,f'Land {i}') for i in range(4))
    frames=[p.resize((1080,380),Image.Resampling.NEAREST) for p in frames]
    for speed in (1,4):
        frames[0].save(out/(('sharp' if z else 'normal')+f'-{speed}x.gif'),save_all=True,append_images=frames[1:],
                       duration=[40*speed]*11+[50*speed]*4,loop=0,disposal=2,optimize=False)
    if not z:
        mirror=[p.transpose(Image.Transpose.FLIP_LEFT_RIGHT).crop((0,42,1080,380)) for p in frames]
        mirror[0].save(out/'mirror.gif',save_all=True,append_images=mirror[1:],duration=[160]*11+[200]*4,loop=0,disposal=2,optimize=False)
