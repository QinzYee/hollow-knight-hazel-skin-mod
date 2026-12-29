from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import sys,csv,math
import numpy as np
from scipy import ndimage as nd
out=Path(sys.argv[4]) if len(sys.argv)>4 else Path('result_show/1.0/dream-24')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[162,21,26,146,147])
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
S=rig.S
dest=Path(sys.argv[2])
prev=Path(sys.argv[3])
W,H,U,V=352,160,180,54
keys=list(raw)
# Head position, roll, horn separation, eye locations, curl, pelvis and stance.
poses=[
 (2,23,-6,.87,(-17,30,3,3,28,6),0,3,9),
 (6,28,7,1.14,(-9,40,5,15,37,7),-4,6,14),
 (-1,27,4,1.01,(-14,39,4,8,33,6),-9,5,13),
 (-5,24,-7,.91,(-21,37,3,1,32,6),-14,5,15)]
for i in range(7):
 poses.append((-4-(i>0),[25,26,27,26,27,26,27][i],-9,.55,(-15-(i>0),[32,33,34,33,34,33,34][i],5),[-21,-24,-28,-31,-26,-23,-27][i],11,15))
poses += [
 (-2,29,-8,.70,(-22,40,3,-7,37,6),-12,8,14),
 (-7,24,-8,.79,(-26,34,3,-7,31,6),-6,4,10),
 (0,20,-4,.8,(-20,27,3,-5,26,6),0,2,7),
 (-5,26,-9,.55,(-16,33,5),-28,11,15),
 (-5,27,-9,.55,(-16,34,5),-31,11,15),
 (-6,30,-12,.54,(-16,37,5),-36,11,16),
 (-6,34,-14,.53,(-16,42,5),-41,11,16),
 (-8,40,-17,.56,(-19,48,5),-49,11,17),
 (-30,36,-20,.58,(-40,44,5),-64,-2,20),
 (-46,39,-22,.61,(-57,47,5),-72,-5,20),
 (-39,36,-16,.39,(-57,43,3),-68,-4,18),
 (-38,36,-14,.42,(-54,43,3),-62,-4,18),
 (-37,36,-13,.48,(-51,43,4),-57,-4,18),
 (-36,33,-11,.51,(-48,40,4),-46,-4,18),
 (-36,32,-10,.57,(-46,39,5),-35,-5,16),
 (-30,30,-10,.75,(-50,40,3,-35,37,6),-26,-10,12),
 (-11,20,-6,.79,(-30,28,3,-13,26,6),-9,-5,8),
 (0,20,-4,.80,(-20,27,3,-5,26,6),0,2,7)]
grips=[(-7,52,4),(-22,45,10),(-18,48,9),(14,54,6)]+[(42,61,10)]*7+[(18,64,8),(-5,65,6),None,(41,60,10),(42,61,10),(39,46,10),(37,41,10),(31,40,9)]
def weapon(im,j,origin):
    gx,gy,r=grips[j];d=ImageDraw.Draw(im)
    sx,sy=origin
    def pt(x,y):return rig.point(x,y)
    def oval(x,y,rx,ry,color):
        d.ellipse([pt(x-rx,y-ry),pt(x+rx,y+ry)],fill=color)
    sign=1 if gx>sx else -1
    mx=gx-sign*(r*.8+3)
    my=gy+2
    if abs(mx-sx)>6:
        for col,w in [(nail.ink,9),('#575366',5)]:
            d.line([pt(sx,sy),pt((sx+mx)/2,(sy+my)/2+1),pt(mx,my)],fill=col,width=w*S,joint='curve')
    oval(mx,my,5,5,nail.ink)
    oval(mx,my,3,3,'#595066')
    # Recessed rose setting, with the same centre as the charge light.
    ry=10 if j!=3 else 6
    for scale,color in [(1,nail.ink),(.78,'#aa9bae'),(.62,'#302738')]:
        oval(gx,gy,r*scale,ry*scale,color)
    for q in range(4):
        a=q*math.pi/2+.37
        d.line([pt(gx+r*.21*math.cos(a),gy+ry*.21*math.sin(a)),pt(gx+r*.69*math.cos(a),gy+ry*.69*math.sin(a))],fill='#b5a8b9',width=5)
    oval(gx,gy,2,2,'#fae0ed')
def glow(j):
    layer=Image.new('RGBA',(W,H))
    if not 14<=j<=24:return layer
    arr,x,y,s=raw[keys[j]]
    file=next((rig.ROOT/'art/original-vfx/dream-nail').glob('*/??-'+s+'.png'))
    z=np.array(Image.open(file).convert('RGBA'))
    assert z.shape==arr.shape
    v,u=np.indices(z.shape[:2]);u+=x;v+=y
    # Keep only the exposed luminous layer of the project's mixed frames.
    cutoff=[23,23,22,21,18,-6,-21,-13,-12,-11,-10][j-14]
    exposed=(u>=cutoff)
    if j in (19,20,21):exposed|=u<[-57,-74,-65][j-19]
    alpha=np.clip((z[:,:,:3].min(2).astype(float)-65)/120,0,1)*exposed
    if 14<=j<=18:
        alpha*=np.clip((z[:,:,:3].min(2).astype(float)-120)/60,0,1)
    if 19<=j<=21:
        # Blend the clipped edge behind the moving head, without the cape silhouette.
        for row in range(len(z)):
            edge=np.flatnonzero((alpha[row]>.60)&(u[row]>=cutoff)&(z[row,:,3]>90))
            if len(edge)>=10 and edge[9]-edge[0]==9 and u[row,edge[0]]<cutoff+15 and v[row,0]>=10:
                start=edge[0]
                target=slice(max(0,start-12),start)
                z[row,target]=z[row,start]
                alpha[row,target]=np.linspace(0,alpha[row,start],start-max(0,start-12))
        alpha*=np.clip(([49,44,45][j-19]-v)/8,0,1)
    z[:,:,3]=np.rint(z[:,:,3]*alpha).astype('uint8')
    layer.alpha_composite(Image.fromarray(z),(int(U+x),int(V+y)))
    return layer
def render(j):
    if j in (13,28):
        x,y,w,h,ax,ay=map(int,next(r for r in rows if r[0].startswith('Idle|0|'))[1:])
        ready=Image.new('RGBA',(W,H))
        ready.alpha_composite(base.crop((x,y,x+w,y+h)),(U-ax,V-ay))
        return ready
    cx,cy,roll,spread,coords,lag,hip,stance=poses[j]
    im=Image.new('RGBA',rig.SIZE)
    floor=[86,87,87,87,86,86,86,86,86,86,86,87,88,87,86,86,87,87,86,85,86,88,87,87,87,87,87,88,87][j]
    hx=hip-cx;hy=floor-10
    nx=round(hx*.35);ny=min(cy+16,hy-19)
    k=min(10,hx*.27)
    dx=stance
    feet=[(hx-10,hy-12),(hx+10,hy-12),(hx+dx, floor-4),(hx+dx-1,floor),
          (hx+dx*.42,floor-5),(hx,floor-7),(hx-dx*.55,floor-4),(hx-dx+1,floor),(hx-dx,floor-4)]
    if dx>=12:
        feet=[(hx-10,hy-10),(hx+10,hy-10),(hx+dx-1,floor-6),(hx+dx,floor-1),
              (hx+dx-3,floor),(hx+5,floor-6),(hx,floor-8),(hx-6,floor-6),
              (hx-dx+4,floor),(hx-dx+1,floor-1),(hx-dx+2,floor-6)]
    if j in (19,20):
        feet=[(hx-13,hy-10),(hx+9,hy-10),(hx+21,floor-2),(hx+18,floor),(hx+3,floor-5),(hx-7,floor-1),(hx-14,floor-5)]
    rig.contour(ImageDraw.Draw(im),feet,nail.ink)
    mid=(nx+hx)/2
    nail.draw_coat(im,'side',ny,-k*.02,(nx,mid-16,mid+16,hy,k),(hx-18,hx+18))
    eyes=[(coords[i]-cx,coords[i+1],coords[i+2],8) for i in range(0,len(coords),3)]
    # The eye moves out to the mask rim, then returns over the recovery.
    # The braid swings across the visible back of the skull at peak yaw.
    turn=[12,31,54,45,35,26,15,5,0]
    yaw=turn[j-19] if 19<=j<=27 else None
    nail.draw_head(im,(0,cy,roll,spread,eyes,'back' if j in (1,2) else 'side'),lag,.76 if j in (1,2) else 1,yaw)
    body=Image.new('RGBA',(W*S,H*S))
    offset=((U-72)*S,0)
    back=Image.new('RGBA',rig.SIZE)
    if j in (0,11,12,13,26,27,28):
        rig.back_grip(ImageDraw.Draw(back),cx+nx+18,ny+13,0)
    prop=Image.new('RGBA',rig.SIZE)
    if j<len(grips) and grips[j]:
        weapon(prop,j,(cx+nx+6,ny+10))
    front=j in (0,1,2,3,11)
    body.alpha_composite(back,offset)
    if not front:body.alpha_composite(prop,offset)
    body.alpha_composite(im,((U+cx-72)*S,0))
    if front:body.alpha_composite(prop,offset)
    pic=internal(outline(cool(body.convert('RGBa').resize((W,H),Image.Resampling.LANCZOS).convert('RGBA'))))
    fx=glow(j)
    if j<19:pic.alpha_composite(fx)
    else:fx.alpha_composite(pic);pic=fx
    return pic
base=Image.open(prev/'Hazel.png')
page=base.copy()
rows=list(csv.reader((prev/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
assert len(rows)==675 and len(raw)==len(poses)==29
slots=[(x+360*i,y) for x,y,count in [(1220,1684,6),(4,1852,9),(4,2020,11),(1372,3844,3)] for i in range(count)]
pairs={}
sheet=Image.new('RGB',(2*704,15*164),'#54647a')
for j,(key,(arr,x,y,s)) in enumerate(raw.items()):
    n,i=key
    im=render(j)
    l,t=slots[j]
    assert not base.crop((l-3,t-3,l+W+3,t+H+3)).getbbox()
    page.paste(im,(l,t))
    rows.append([f'{n}|{i}|{s}',l,t,W,H,U,V])

    ref=Image.fromarray(arr)

    pair=Image.new('RGB',(2*W,164),'#54647a')
    pair.paste(ref,(U+x,V+y),ref);pair.paste(im,(W,0),im)
    ImageDraw.Draw(pair).text((6,148),f'{n} {i:02}                                                                        Hazel',fill='white')
    sheet.paste(pair,(j%2*704,j//2*164))
    pairs[key]=pair
sheet.save(out/'pairs.png')
for title,order in [('strike',[0,1,3,4]),('cancel',[0,1,2])]:
    seq=[(n,i) for z in order for n in [list(clips)[z]] for i in range(len(clips[n]['frames']))]
    pics=[pairs[k].resize((1056,246)) for k in seq]
    for rate in [1,3]:
        times=np.cumsum([0]+[rate*1000/clips[n]['fps'] for n,i in seq])
        delay=np.diff(np.rint(times/10).astype(int)*10).tolist()
        delay[-1]+=420
        pics[0].save(out/(title+('' if rate==1 else '-slow')+'.gif'),save_all=True,append_images=pics[1:],duration=delay,loop=0,disposal=2)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
print(len(rows))

