from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import sys,csv,math
import numpy as np
from scipy import ndimage as nd
out=Path('result_show/1.0/bench-27')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[38,39,193,42,57,43,41,56,76,75,77,185])
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
S=rig.S
dest=Path(sys.argv[2])
prev=Path(sys.argv[3])
from map_paper_v1 import paper
W,H,U,V=144,160,72,64
unique={v[3]:v for v in raw.values()}
names=list(unique)
assert len(names)==24
def sample(data):
    a,x,y,s=data
    solid=a[:,:,3]>128
    m,_=nd.label(solid&(a[:,:,0]>165))
    face=m==np.bincount(m.ravel())[1:].argmax()+1
    holes,num=nd.label(nd.binary_fill_holes(face)&~face)
    eyes=sorted((float(u+x),float(v+y)) for v,u in nd.center_of_mass(holes>0,holes,range(1,num+1)))
    v,u=np.where(face)
    return eyes,int(v.min()+y),int(v.max()+y),int(np.where(solid)[0].max()+y)
# Pelvis and back remain seated through the writing loop. Pitch and bangs
# follow the mask rather than the ground contact.
lean=[4,0,0,5,4,10,0,5,-14,-16,-8,-4,-6,2,0,0,0,2,1,1,3,2,0,1]
hips=[8,4,4,6,4,7,5,5,0,1,1,4,4,4,4,4]+[4]*8
lag=[-12,-17,-6,-11,-18,-4,-12,-17,-39,-46,-12,2,5,-18,-12,-6,-4,-2,1,3,5,3,1,0]
def render(j):
    eyes,top,bottom,foot=sample(unique[names[j]])
    side=8<=j<=10
    reading=j>=16
    sitting=j in (2,5,6) or j>=11
    roll=lean[j]
    cx=[10,4,4,6,4,11,5,6,-14,-13,-3,1,-4,4,4,4]+[5]*8
    cx=cx[j]
    # Shift the high bench frames down ten texels inside the tile, with an
    # equal pivot offset in the atlas, so horn tips never meet the crop.
    cy=bottom-22+10
    foot+=10
    hx=hips[j]
    hy=foot-(14 if sitting else 10)
    nx=round(cx*.65+hx*.35)
    ny=cy+15
    frame=Image.new('RGBA',rig.SIZE)
    layer=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(layer)
    if sitting:
        leg=[(-11,-21),(11,-21),(9,-9),(5,0),(2,-1),(0,-9),(-2,-2),(-5,0),(-9,-7)]
    elif j in (1,4,8):
        leg=[(-12,-19),(10,-19),(9,-6),(12,-1),(6,-2),(0,-7),(-4,-2),(-9,0),(-10,-7)]
    elif j in (7,9):
        leg=[(-11,-15),(11,-14),(14,-4),(12,0),(4,-4),(0,-6),(-8,0),(-10,-4)]
    else:
        leg=[(-10,-17),(10,-17),(8,-6),(4,0),(1,-3),(0,-8),(-4,0),(-7,-3)]
    rig.contour(d,[(hx+u,foot+v) for u,v in leg],nail.ink)
    width=23 if sitting else 17
    bank=6 if j in (8,9) else (-3 if j==5 else 0)
    mid=(nx+hx)/2
    nail.draw_coat(layer,'side' if side else 'back',ny,roll*.009,(nx,mid-16,mid+16,hy,bank),(hx-width,hx+width))
    rig.back_grip(ImageDraw.Draw(frame),nx+17,ny+12,-2)
    if sitting:
        # The seated pleats spread across the lap, with a shallow central dip.
        # Raise the ends where the skirt rests on the bench.
        y,x=np.indices((layer.height,layer.width),dtype=np.float32)
        axis=(x/rig.S-72-hx)/width
        lift=3.2*np.minimum(1,axis**2)*np.clip((y/rig.S-54-ny)/max(hy-ny,1),0,1)
        u=rig.S*(72+hx)+(x-rig.S*(72+hx))*(1+.19*np.clip((hy+54-y/rig.S)/16,0,1))
        data=np.array(layer.convert('RGBa'))
        layer=Image.fromarray(np.stack([nd.map_coordinates(c,[y+rig.S*lift,u],order=1) for c in data.transpose(2,0,1)],axis=-1),'RGBa').convert('RGBA')
    frame.alpha_composite(layer)
    eye_h=4.6 if j==12 else (5.5 if reading else 7.1)
    gaze=[(x,y+10,6.5 if not side else 5.6,eye_h) for x,y in eyes]
    if j==10:gaze.insert(0,(cx-21,eyes[0][1]+13,2.8,7))
    depth=np.clip((cy-10-top-18)/35,.55,1.1)
    yaw=[-15,-14,-13,-15,-15,-19,-14,-13,5,8,2,-13,-18,-15,-14,-13]+[-15]*8
    nail.draw_head(frame,(cx,cy,roll,(.60 if j in (8,9) else .79) if side else 1.37,gaze,'side' if side else 'back'),lag[j],depth,yaw[j])
    if reading:
        d=ImageDraw.Draw(frame)
        if j in (16,17):
            radius=5 if j==16 else 10
            d.ellipse([rig.point(hx-radius,hy-11-radius),rig.point(hx+radius,hy-9+radius)],fill='#b5afc1',outline=nail.ink,width=2*S)
            d.line([rig.point(hx-1,hy-10-radius),rig.point(hx+2,hy-10+radius)],fill='#716b80',width=S)
        else:
            paper(d,hx+3,hy-9,.88 if j==18 else 1.10,1)
        if j>=20:
            # A short quill stroke, separate from the small round mitten.
            x=[0,4,7,3][j-20]+hx
            y=hy-[9,10,8,9][j-20]
            end=(x+10,y-10)
            for color,w in [(nail.ink,3.2),('#e5dfce',1.25)]:
                d.line([rig.point(x,y),rig.point(*end)],fill=color,width=round(w*S))
            d.ellipse([rig.point(x+2,y-9),rig.point(x+9,y-2)],fill=nail.ink)
    return internal(outline(cool(rig.resolve(frame))))
page=Image.open(prev/'Hazel.png').convert('RGBA')
rows=list(csv.reader((prev/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
assert len(rows)==733
boxes=[tuple(map(int,r[1:5])) for r in rows]
slots=[(x,y) for y in [3340,3508,3676,3844,2836] for x in range(4,3950,152)
       if all(x+W+4<=l or x>=l+w+4 or y+H+4<=t or y>=t+h+4 for l,t,w,h in boxes)]
assert len(slots)>=len(names),len(slots)
pairs={}
sheet=Image.new('RGB',(3*336,8*176),'#52647c')
for j,s in enumerate(names):
    arr,x,y,_=unique[s]
    im=render(j)
    l,t=slots[j]
    assert not page.crop((l-3,t-3,l+W+3,t+H+3)).getbbox()
    assert all(0<q<lim for q,lim in zip(im.getbbox(),(144,160,144,160))),s
    page.paste(im,(l,t))
    pair=Image.new('RGB',(336,176),'#52647c')
    ref=Image.fromarray(arr)
    pair.paste(ref,(84+x,V+y),ref)
    pair.paste(im,(252-U,0),im)
    ImageDraw.Draw(pair).text((6,159),f'Original   {j:02}                               Hazel    {j:02}',fill='white')
    pairs[s]=pair
    sheet.paste(pair,(j%3*336,j//3*176))
sheet.save(out/'pairs.png')
for (n,i),(_,_,_,s) in raw.items():
    l,t=slots[names.index(s)]
    rows.append([f'{n}|{i}|{s}',l,t,W,H,U,V])
for title,order in [('sit',['Sit','Sit Idle','Get Off']),('lean',['Sit Lean','Sit Fall Asleep','Sitting Asleep','Wake To Sit']),('wake',['Sit Fall Asleep','Sitting Asleep','Wake']),('respawn',['Respawn Wake']),('map',['Sit','Map Update','Sit Idle','Get Off']),('open',['Sit Map Open','Sit Map Close'])]:
    seq=[(n,i) for n in order for i in range(len(clips[n]['frames']))]
    pics=[pairs[raw[k][3]].resize((672,352)) for k in seq]
    for rate in (1,3):
        times=np.cumsum([0]+[700 if n in ('Sitting Asleep','Sit Idle') else rate*1000/clips[n]['fps'] for n,i in seq])
        delay=np.diff(np.rint(times/10).astype(int)*10).tolist()
        delay[-1]+=480
        pics[0].save(out/(title+('' if rate==1 else '-slow')+'.gif'),save_all=True,append_images=pics[1:],duration=delay,loop=0,disposal=2)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
print(len(rows),len(names))

