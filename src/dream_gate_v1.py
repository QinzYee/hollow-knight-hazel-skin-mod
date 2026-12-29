from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import sys,csv,math
import numpy as np
from scipy import ndimage as nd
out=Path('result_show/1.0/gate-26')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[125,131,205,206,207,208])
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
S=rig.S
dest=Path(sys.argv[2])
prev=Path(sys.argv[3])
W,H,U,V=160,180,80,68
keys=list(raw)
# Pose coordinates in the original actor pivot, including brief airborne and bowed poses.
# Head, roll, horns, eyes, grip, hip, lowest foot, shoulder lean, hair deflection.
poses=[
 (0,34,-23,.95,.84,(-17,48,2,45),(21,53),9,87,6,-23),
 (-4,38,-20,.99,.82,(-18,54,2,50),(13,48),6,87,5,-14),
 (-12,3,-28,1.06,.87,(-28,19,-5,13),(14,3),14,63,10,-43),
 (-7,13,-16,1.10,.83,(-22,27,1,23),(13,28),12,71,8,-53),
 (11,50,-6,1.42,.47,(-3,66,21,66),(12,80),11,93,1,-65),
 (11,47,0,1.46,.50,(-3,63,22,63),(12,79),11,90,1,-28),
 (11,47,0,1.46,.50,(-3,63,22,63),(12,79),11,90,0,-19),
 (11,47,0,1.46,.50,(-3,63,22,63),(12,79),11,90,-1,-24),
 (0,40,-6,.91,.88,(-16,55,5,55),(5,77),7,90,3,-13),
 (6,23,-5,.78,1,(-14,32,2,30),None,7,88,1,-3),
 None,None,
 (0,22,-16,1.01,.84,(-15,37,4,33),(22,41),7,80,5,-27)]
for i in range(6):
    y=[6,5,6,5,5,5][i]
    poses.append((9,y,0,1.48,.57,(-6,y-4,23,y-4),(9,26),9,[77,76,77,77,77,76][i],
                   [2,0,-2,1,2,-1][i],[-48,-55,-50,-43,-38,-42][i]))
reuse={10:0,11:1,24:2,25:1,26:0,29:21,30:20,31:19,32:12}
beam={22,23,27,28}
def rosette(im,gx,gy,rx):
    d=ImageDraw.Draw(im)
    def oval(x,y,w,h,col):d.ellipse([rig.point(x-w,y-h),rig.point(x+w,y+h)],fill=col)
    for z,c in [(1,nail.ink),(.77,'#b2a8c1'),(.62,'#302738')]:
        oval(gx,gy,rx*z,10*z,c)
    for q in range(4):
        angle=q*math.pi/2+.37
        d.line([rig.point(gx+f*rx*math.cos(angle),gy+f*10*math.sin(angle)) for f in [.18,.70]],fill='#b5a8b9',width=5)
    oval(gx,gy,2,2,'#fae0ed')
def render(j):
    if j>=19:
        source=np.array(render(15)).astype(float)
        # Whiten Hazel's own silhouette before the native light-only frames.
        mix=[.24,.88,1][j-19]
        source[:,:,:3]=source[:,:,:3]*(1-mix)+np.array([255,251,255])*mix
        if j>=20:
            a=source[:,:,3]
            blur=nd.gaussian_filter(a,1.15 if j==20 else 3.6)
            source[:,:,3]=np.maximum(a*(.87 if j==20 else .46),np.minimum(255,blur*1.38))
        return Image.fromarray(np.rint(source).astype('uint8'))
    cx,cy,roll,spread,depth,gaze,grip,hx,f,k,lag=poses[j]
    im=Image.new('RGBA',rig.SIZE)
    midair=j in (2,3,12)
    bow=4<=j<=7
    sky=j>=13
    ny=cy+16
    nx=cx+(hx-cx)*.38
    hy=f-(13 if sky else 9)
    if sky:ny=26;hy=f-16
    if bow:ny=62;hy=f-3
    if sky or j==9:
        feet=[(-9,-22),(9,-22),(7,-5),(4,0),(1,-2),(0,-8),(-3,0),(-7,-3)]
    elif bow:
        feet=[(-24,-8),(22,-9),(25,-4),(20,-1),(5,-1),(-6,0),(-19,-1),(-24,-4)]
    elif midair:
        feet=[(-16,-23),(12,-21),(14,-6),(12,0),(9,-2),(5,-10),(-7,-13),(-18,-9),(-24,-15),(-21,-21)]
        if j in (2,3):hy=f-14
    else:
        feet=[(-13,-15),(13,-15),(16,-4),(13,0),(7,-4),(-4,-5),(-11,0),(-16,-2)]
    rig.contour(ImageDraw.Draw(im),[(hx+x,f+y) for x,y in feet],nail.ink)
    center=(nx+hx)*.5
    width=24 if bow else (20 if sky else 18)
    if bow:
        # Tuck the chest under the tilted face. Keep only the hem and folded legs visible.
        nail.draw_coat(im,'rear',ny,0,(nx,center-20,center+20,hy,k),(hx-width,hx+width))
    else:
        nail.draw_coat(im,'back',ny,-.02*k,(nx,center-16,center+16,hy,k),(hx-width,hx+width))
    if j==9:
        back=Image.new('RGBA',rig.SIZE)
        rig.back_grip(ImageDraw.Draw(back),nx+17,ny+11,0)
        back.alpha_composite(im);im=back
    ex,ey,rx,ry=gaze
    eyes=[(ex,ey,6 if sky or bow else 4.5,5 if bow else 8),(rx,ry,6,5 if bow else 8)]
    # Far-side tie slips behind the mask as both eyes turn toward the viewer.
    view='side' if j==9 else 'back'
    nail.draw_head(im,(cx,cy,roll,spread,eyes,view),lag,depth,-11 if sky else (-17 if bow else None))
    if grip:
        gx,gy=grip
        d=ImageDraw.Draw(im)
        if sky:
            for sign in (-1,1):
                mx=gx+sign*11
                d.ellipse([rig.point(mx-4,gy-2),rig.point(mx+4,gy+6)],fill=nail.ink)
        else:
            d.ellipse([rig.point(gx-7,gy+1),rig.point(gx+2,gy+10)],fill=nail.ink)
        rosette(im,gx,gy,8 if j==0 else 10)
    dst=Image.new('RGBA',(W*S,H*S))
    dst.alpha_composite(im,((U-72)*S,(V-54)*S))
    result=internal(outline(cool(dst.convert('RGBa').resize((W,H),Image.Resampling.LANCZOS).convert('RGBA'))))
    if j==4:
        streak=Image.new('RGBA',(W,H))
        for y in range(26,0,-2):
            trail=result.copy()
            trail.putalpha(trail.getchannel('A').point(lambda p:round(p*.095*(1-y/28))))
            streak.alpha_composite(trail,(0,-y))
        streak.alpha_composite(result)
        result=streak
    return result
page=Image.open(prev/'Hazel.png').convert('RGBA')
rows=list(csv.reader((prev/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
assert len(rows)==704
slots=[(3044+168*c,2308+188*r) for r in range(4) for c in range(6)]
cache={}
pairs=[]
sheet=Image.new('RGB',(3*360,11*200),'#52647c')
for j,key in enumerate(keys):
    n,i=key
    arr,x,y,s=raw[key]
    src=Image.fromarray(arr)
    if j not in beam:
        z=reuse.get(j,j)
        if z not in cache:
            im=render(z)
            l,t=slots[len(cache)]
            assert not page.crop((l-3,t-3,l+W+3,t+H+3)).getbbox()
            page.paste(im,(l,t));cache[z]=l,t,im
        l,t,im=cache[z]
        rows.append([f'{n}|{i}|{s}',l,t,W,H,U,V])
    pair=Image.new('RGB',(360,200),'#52647c')
    pair.paste(src,(90+x,V+y),src)
    if j in beam:pair.paste(src,(270+x,V+y),src)
    else:pair.paste(im,(270-U,0),im)
    ImageDraw.Draw(pair).text((6,180),f'{n} {i:02}                           Hazel',fill='white')
    pairs.append(pair)
    sheet.paste(pair,(j%3*360,j//3*200))
sheet.save(out/'pairs.png')
for title,seq in [('set',list(range(8))+[5,6,7]*2+[8,9]),('warp',list(range(10,19))+list(range(13,19))+list(range(19,24))+list(range(27,33))),('cancel',list(range(10,19))+[24,25,26])]:
    pics=[pairs[j].resize((648,360)) for j in seq]
    for rate in [1,3]:
        times=np.cumsum([0]+[rate*1000/clips[keys[j][0]]['fps'] for j in seq])
        delay=np.diff(np.rint(times/10).astype(int)*10).tolist()
        delay[-1]+=450
        pics[0].save(out/(title+('' if rate==1 else '-slow')+'.gif'),save_all=True,append_images=pics[1:],duration=delay,loop=0,disposal=2)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
print(len(rows),len(cache))

