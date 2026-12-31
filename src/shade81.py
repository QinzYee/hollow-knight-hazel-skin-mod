from pathlib import Path
import sys,csv,math
import UnityPy,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
target,out=map(Path,sys.argv[2:4])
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
clips,hero=read_clips(game,[148])
def native(v):
 a,x,y,name=v
 p=Image.new('RGBA',(448,400));p.alpha_composite(Image.fromarray(a),(224+x,200+y));return p
raw={int(r['sprite'][-3:]):original(r) for r in seq}
main=[native(v) for (n,i),v in hero.items() if n=='Collect Shadow']
base=Path('dist/HazelKnight-1.0.0-test80/BepInEx/plugins/HazelKnight')
page=Image.open(base/'ShadeCloak.png')
body=Image.open(base/'Hazel.png')
def dummy(i):
 p=Image.new('RGBA',(448,400));x=i%5*196+2;y=i//5*196+2;p.alpha_composite(page.crop((x,y,x+192,y+192)),(128,104));return p
def hero_pose(k):
 x,y,w,h,u,v=map(int,next(r for r in (base/'Hazel.tsv').read_text().splitlines() if r.startswith(k+'|')).split('\t')[1:])
 p=Image.new('RGBA',(448,400));p.alpha_composite(body.crop((x,y,x+w,y+h)),(224-u,200-v));return p
def transfer(source,next_pose,actor):
    # Use the matching acquisition torso. Keep eye bloom, head and horns intact.
    y,x=np.indices((400,448))
    boundary=np.interp(y,[226,231,237,245,253,262,270,275,279,283],[228,229,231,232,230,226,220,214,207,199])
    top=np.array(source)
    top[:,:,3]=np.rint(top[:,:,3]*np.where(y<226,1,np.clip(boundary-x+.5,0,1)))
    top[y>=283]=0
    garment=np.array(next_pose)
    garment[(y<(260 if actor else 253))|(x<211)]=0
    garment[:,:,:3]=np.rint(garment[:,:,:3]*.39).astype(np.uint8)
    layer=Image.new('RGBA',source.size)
    layer.alpha_composite(Image.fromarray(garment),(-2,0 if actor else 3))
    layer.alpha_composite(Image.fromarray(top))
    assert layer.crop((0,0,202,279)).convert('RGBa').tobytes()==source.crop((0,0,202,279)).convert('RGBa').tobytes()
    return layer

next_a=dummy(15)
next_b=hero_pose('Collect Shadow|6')
pairs=[(raw[25],raw[30],next_a),(main[0],main[5],next_b)]
sheet=Image.new('RGB',(5*144,2*144),'#647890')
new=[]
for j,(a,b,c) in enumerate(pairs):
    frames=[transfer(p,c,j==0) for p in (a,b)]
    new.append(frames)
    for k,p in enumerate((a,frames[0],b,frames[1],c)):
        box=p.crop((150,164,294,308))
        sheet.paste(box,(k*144,j*144),box)
        ImageDraw.Draw(sheet).text((k*144+72,j*144+8),['025   Test 80','025   Test 81','030   Test 80','030   Test 81','Next'][k],anchor='mm')
sheet.resize((1440,576),Image.Resampling.NEAREST).save(out/'compare.png')
# Append cells without moving any original atlas rectangles.
def append(old,h):
    im=Image.new('RGBA',(old.width,old.height+h))
    im.paste(old,(0,0))
    return im
a=append(page,196)
b=append(body,196)
rows=(base/'Hazel.tsv').read_text(encoding='utf-8-sig').splitlines()
for j,(idx,sid) in enumerate([(0,25),(5,30)]):
    for dest,old,picture in ((a,page,new[0][j]),(b,body,new[1][j])):
        x,y=2+j*196,old.height+2
        l,t,r,d=picture.getbbox()
        assert 128<l<r<320 and 104<t<d<296
        dest.paste(picture.crop((128,104,320,296)),(x,y))
    rows.append(f'Collect Shadow|{idx}|collect_shadow_dash{sid:03}\t{x}\t{y}\t192\t192\t96\t96')
for name,im,old in [('Hazel',b,body),('ShadeCloak',a,page)]:
    path=target/(name+'.png')
    im.save(path)
    check=Image.open(path)
    assert check.crop((0,0,*old.size)).tobytes()==old.tobytes()
    for j in range(2):
        x=2+j*196;y=old.height+2
        assert check.crop((x,y,x+192,y+192)).tobytes()==new[int(name=='Hazel')][j].crop((128,104,320,296)).tobytes()
(target/'Hazel.tsv').write_text('\n'.join(rows)+'\n',encoding='utf8')
for name,values,updates in [('dummy',[raw[i] for i in range(25,31)]+[dummy(15),dummy(16),dummy(17)],new[0]),
                            ('hero',main[:6]+[hero_pose('Collect Shadow|'+str(i)) for i in range(6,9)],new[1])]:
    frames=[]
    for j,p in enumerate(values):
        after=updates[0] if j==0 else updates[1] if j==5 else p
        frame=Image.new('RGB',(576,240),'#647890')
        for k,pic in enumerate((p,after)):
            q=pic.crop((80,88,368,328))
            frame.paste(q,(288*k,0),q)
            ImageDraw.Draw(frame).text((144+288*k,13),f'Test {80+k}   /   {name}   {j+1:02}',anchor='mm')
        frames.append(frame.resize((1152,480),Image.Resampling.NEAREST))
    frames[0].save(out/(name+'.gif'),save_all=True,append_images=frames[1:],loop=0,duration=[330,340,330]*3,disposal=2,optimize=False)
