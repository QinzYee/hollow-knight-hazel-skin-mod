from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import sys,csv,math
import numpy as np
from scipy import ndimage as nd
out=Path('result_show/1.0/unn-19')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[173,151,176,156,172,174,155,175])
def stock(k):
 a,x,y,_=raw[k];t=Image.new('RGBA',(192,180));t.alpha_composite(Image.fromarray(a),(96+x,54+y));return t
import motion_v1 as rig, nail_v1 as nail
from cool_v1 import cool
dest=Path(sys.argv[2])
old=Image.open(dest/'Hazel.png')
rows=list(csv.reader((dest/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))[:474]
assert len(rows)==474
page=Image.new('RGBA',(old.width,3504))
page.paste(old.crop((0,0,old.width,3000)))
grub=Image.open(rig.ROOT/'art/v0.5.12/grub-body.png').convert('RGBA')
def grub_body(im,x,y,w,h,angle=0,mirror=False):
    part=grub.resize((round(w*rig.S),round(h*rig.S)),Image.Resampling.LANCZOS)
    if mirror: part=part.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    part=part.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    u,v=rig.point(x,y)
    im.alpha_composite(part,(u-part.width//2,v-part.height//2))

def render(k):
    a,x,y,s=raw[k]
    if s=='knight_slug_transform0000':
        r=next(r for r in rows if r[0].startswith('Idle|0|'))
        l,t,w,h=map(int,r[1:5])
        return page.crop((l,t,l+w,t+h))
    mask=a[:,:,3]>128
    m,_=nd.label(mask&(a[:,:,0]>160))
    face=m==np.bincount(m.ravel())[1:].argmax()+1
    holes,num=nd.label(nd.binary_fill_holes(face)&~face)
    eyes=sorted((float(u+x),float(v+y)) for v,u in nd.center_of_mass(holes>0,holes,range(1,num+1)))
    if len(eyes)==1:
        ex,ey=eyes[0]
        eyes=[(ex-18,ey-4),eyes[0]]
    (lx,ly),(rx,ry)=eyes
    v,u=np.where(mask)
    floor=int(v.max()+y)
    right=int(u.max()+x)
    t=int(s[-4:])
    turn='turn' in s and t<2
    roll=math.degrees(math.atan2(ry-ly,rx-lx))
    cx=(lx+rx)/2+(0 if turn else 6)
    cy=(ly+ry)/2-4
    im=Image.new('RGBA',rig.SIZE)
    if s=='knight_slug_transform_back0002':
        rig.contour(ImageDraw.Draw(im),[(-9,64),(8,64),(6,82),(0,77),(-6,82)],nail.ink)
        rig.carry(im,(cx,40),(.07,0),(.003,.061),(cx+19,53,0))
    else:
        backwards=turn
        left=int(u.min()+x) if backwards else round(cx-9)
        end=round(cx+12) if backwards else right
        w=end-left
        h=min(46,max(24,(floor-cy)*.94))
        tilt=0
        if 'burst' in s and t==1:tilt=14
        if 'transform' in s and t<3:
            w=max(35,w)
            h=min(42,floor-cy)
            tilt= -15 if t==1 else 4
        grub_body(im,(left+end)/2,floor-h/2,w,h,tilt,backwards)
        box=im.getchannel('A').point(lambda i:255 if i>128 else 0).getbbox()
        aligned=Image.new('RGBA',rig.SIZE)
        aligned.alpha_composite(im,(0,rig.point(0,floor+1)[1]-box[3]))
        im=aligned
    nail.draw_head(im,(cx,cy,roll,.98 if turn else .84,[(lx,ly,5 if turn else 4,8),(rx,ry,6,8)],'back' if turn else 'side'),-18-roll*.45,.95)
    return cool(rig.resolve(im))
cache={}
pairs={}
sheet=Image.new('RGB',(4*336,11*162),'#52647b')
for j,k in enumerate(raw):
    n,i=k
    s=raw[k][3]
    if s not in cache: cache[s]=render(k)
    im=cache[s]
    x,y=4+j%20*152,3004+j//20*168
    page.paste(im,(x,y))
    rows.append([f'{n}|{i}|{s}',x,y,144,160,72,54])
    pair=Image.new('RGB',(336,162),'#52647b')
    ref=stock(k)
    pair.paste(ref,(-12,0),ref)
    pair.paste(im,(180,0),im)
    ImageDraw.Draw(pair).text((5,147),f'{n} {i:02}                            Hazel',fill='white')
    pairs[k]=pair.resize((672,324))
    if j<41:sheet.paste(pair,(j%4*336,j//4*162))
    assert min(im.getbbox())>0 and im.getbbox()[2]<144 and im.getbbox()[3]<160,k
sheet.save(out/'pairs.png')
seq=[(n,i) for z in [0,1,2,2,3,6,6,7,4,5] for n in [list(clips)[z]] for i in range(len(clips[n]['frames']))]
pics=[pairs[k] for k in seq]
times=np.cumsum([0]+[1000/clips[n]['fps'] for n,i in seq])
duration=np.diff(np.rint(times/10).astype(int)*10).tolist()
duration[-1]+=400
pics[0].save(out/'unn.gif',save_all=True,append_images=pics[1:],duration=duration,loop=0,disposal=2)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
print(len(rows))

