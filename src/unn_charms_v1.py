from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import sys,csv,math
import numpy as np
from scipy import ndimage as nd
out=Path('result_show/1.0/unn-20')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[177,178,179,180,181,182,183,184,186,187,188,189,190,191,192,194,195,196])
def stock(k):
 a,x,y,_=raw[k];t=Image.new('RGBA',(192,180));t.alpha_composite(Image.fromarray(a),(96+x,54+y));return t
import motion_v1 as rig, nail_v1 as nail
from cool_v1 import cool
dest=Path(sys.argv[2])
old=Image.open(dest/'Hazel.png')
rows=list(csv.reader((dest/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))[:530]
assert len(rows)==530
page=Image.new('RGBA',(old.width,4008))
page.paste(old.crop((0,0,old.width,3504)))
grub=Image.open(rig.ROOT/'art/v0.5.12/grub-body.png').convert('RGBA')
def grub_body(im,x,y,w,h,angle=0,mirror=False):
    part=grub.resize((round(w*rig.S),round(h*rig.S)),Image.Resampling.LANCZOS)
    if mirror: part=part.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    part=part.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    u,v=rig.point(x,y)
    im.alpha_composite(part,(u-part.width//2,v-part.height//2))

def armor(im,style,x,y,d,w,tilt):
    # Plate and cap coordinates are relative to the moving back ridge.
    pen=ImageDraw.Draw(im)
    def pt(u,v):return (x+d*u*w,y+v-tilt*u)
    def shape(pts,col):rig.contour(pen,[pt(u,v) for u,v in pts],col)
    ink='#201d29'
    def spot(u,v,r,c):
        a,b=pt(u,v)
        pen.ellipse([rig.point(a-r,b-r),rig.point(a+r,b+r)],fill=c)
    def cap(u,v,r):
        shape([(u-4,v),(u+3,v),(u+1,v+13),(u-5,v+13)],ink)
        shape([(u-2,v),(u+1,v),(u,v+11),(u-3,v+11)],'#b1aa93')
        for size,col in [(r,ink),(r-2.3,'#454065'),(r-4,'#686080')]:
            shape([(u+a*size,v+b*size) for a,b in [(-1,.18),(-.8,-.55),(-.34,-.89),(.37,-.95),(.9,-.53),(1,.12),(.4,.27),(-.48,.35)]],col)
        spot(u+.38*r,v-.43*r,r*.17,'#d7c393')
        spot(u-.28*r,v-.55*r,r*.11,'#eee0be')
    shell=style!='S'
    if style!='B':
        cap(-2,-21 if shell else -9,15 if shell else 16)
        cap(16,-12 if shell else 1,11)
    if shell:
        shape([(-29,14),(-24,-4),(-14,-15),(1,-17),(13,-12),(21,0),(24,16),(13,21),(-10,23)],ink)
        shape([(-25,13),(-20,-4),(-11,-12),(1,-14),(11,-9),(18,1),(21,14),(10,18),(-9,20)],'#333655')
        for j in range(3):
            a=12+j*4;b=-7+j*10
            shape([(-20,b-2),(-3,b+1),(a-2,b-1),(a,b+3),(2,b+6),(-19,b+4)],'#1d1b30')
            shape([(-18,b-3),(-3,b-1),(a-2,b-3),(a,b),(2,b+2),(-18,b+1)],['#627090','#495777','#404761'][j])
        shape([(-9,-10),(-2,-13),(6,-11),(0,-10)],'#99a8bd')
    if style!='B':
        for a,b,r in [(12,6,7),(-3,12,4)]:
            spot(a,b,r,ink);spot(a,b,r-2,'#585278');spot(a+1,b-1,1.55,'#deca98')

def render(k):
    n,i=k
    a,x,y,s=raw[k]
    style=n.split()[2]
    mask=a[:,:,3]>128
    m,_=nd.label(mask&(a[:,:,0]>160))
    face=m==np.bincount(m.ravel())[1:].argmax()+1
    holes,num=nd.label(nd.binary_fill_holes(face)&~face)
    eyes=sorted((float(u+x),float(v+y)) for v,u in nd.center_of_mass(holes>0,holes,range(1,num+1)))
    assert len(eyes)==2
    (lx,ly),(rx,ry)=eyes
    v,u=np.where(mask)
    floor=int(v.max()+y)
    front='Turn' in n and i<2
    d=-1 if front else 1
    roll=math.degrees(math.atan2(ry-ly,rx-lx))
    cx=(lx+rx)/2+(0 if front else 6)
    cy=(ly+ry)/2-4
    im=Image.new('RGBA',rig.SIZE)
    left=int(u.min()+x) if front else round(cx-10)
    end=round(cx+12) if front else int(u.max()+x)
    if front and i==1:end=max(end,24)
    w=end-left
    h=min(45,max(26,(floor-cy)*.96))
    tilt=[-7,14,2][i] if 'Burst' in n and i<3 else 0
    grub_body(im,(left+end)/2,floor-h/2,w,h,tilt,front)
    box=im.getchannel('A').point(lambda i:255 if i>128 else 0).getbbox()
    aligned=Image.new('RGBA',rig.SIZE)
    aligned.alpha_composite(im,(0,rig.point(0,floor+1)[1]-box[3]))
    im=aligned
    center=(left+end)/2+d*2
    armor(im,style,center,floor-h*.83,d,min(1.16,w/68),tilt*.014)
    if 'Burst' in n and i<2:
        # Bend the back, leaving the head and the two ends of the body free.
        yy,xx=np.indices((im.height,im.width),dtype=np.float32)
        phase=np.clip((xx/rig.S-72-left)/w,0,1)
        rise=(15 if i==0 else 6)*np.sin(np.pi*phase)**2
        src=yy+rise*rig.S
        pixels=np.asarray(im.convert('RGBa'))
        im=Image.fromarray(np.stack([nd.map_coordinates(c,[src,xx],order=1) for c in pixels.transpose(2,0,1)],axis=-1),'RGBa').convert('RGBA')
    nail.draw_head(im,(cx,cy,roll,.98 if front else .84,[(lx,ly,5 if front else 4,8),(rx,ry,6,8)],'back' if front else 'side'),-47 if "Burst" in n and i<2 else -11-roll*.4,.95)
    return cool(rig.resolve(im))

cache={}
pairs={}
sheet=Image.new('RGB',(4*336,13*162),'#52647b')
for k in raw:
    n,i=k
    s=raw[k][3]
    new=s not in cache
    if new:
        j=len(cache)
        im=render(k)
        x,y=4+j%20*152,3508+j//20*168
        page.paste(im,(x,y))
        cache[s]=(x,y,im)
    x,y,im=cache[s]
    rows.append([f'{n}|{i}|{s}',x,y,144,160,72,54])
    pair=Image.new('RGB',(336,162),'#52647b')
    ref=stock(k)
    pair.paste(ref,(-12,0),ref)
    pair.paste(im,(180,0),im)
    ImageDraw.Draw(pair).text((5,147),f'{n} {i:02}                            Hazel',fill='white')
    pairs[k]=pair.resize((672,324))
    if new:sheet.paste(pair,(j%4*336,j//4*162))
    assert min(im.getbbox())>0 and im.getbbox()[2]<144 and im.getbbox()[3]<160,k
sheet.save(out/'pairs.png')
for style in ('B','S','BS'):
    seq=[(n,i) for action in ['Idle','Walk','Walk','Turn','Walk Quick','Turn Quick','Burst'] for n in ['Slug '+action.split()[0]+' '+style+(' Quick' if 'Quick' in action else '')] for i in range(len(clips[n]['frames']))]
    pics=[pairs[k] for k in seq]
    times=np.cumsum([0]+[1000/clips[n]['fps'] for n,i in seq])
    duration=np.diff(np.rint(times/10).astype(int)*10).tolist()
    duration[-1]+=400
    pics[0].save(out/(style+'.gif'),save_all=True,append_images=pics[1:],duration=duration,loop=0,disposal=2)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
print(len(rows))

