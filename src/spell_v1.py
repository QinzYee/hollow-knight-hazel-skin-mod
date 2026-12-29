"""Player-only spell animation. Keep independent emitters and hitboxes in game."""
from pathlib import Path
import sys,csv,math
from PIL import Image,ImageDraw,ImageSequence
import numpy as np
from scipy import ndimage as nd
import motion_v1 as rig
import nail_v1 as nail
from native_v1 import read_clips
clips,raw=read_clips(Path(sys.argv[1]),[70,69,100,91,92,93,110,111,115,112,114,116,113])
out=rig.NATIVE/'spells-native'
out.mkdir(exist_ok=True)
def measure(k):
 a,x,y,s=raw[k]
 mask=(a[:,:,3]>127)
 white=(a[:,:,0]>156)&mask
 lab,m=nd.label(white)
 components=[]
 for i in range(1,m+1):
  v,u=np.where(lab==i)
  if len(u)>12:components.append((len(u),i))
 components.sort(reverse=True)
 if not components:return []
 face=lab==components[0][1]
 if components[0][0]>750:
  lab,m=nd.label(nd.binary_fill_holes(face)&~face)
 else:
  lab,m=nd.label((a[:,:,0]>216)&mask)
 eyes=[]
 for i in range(1,m+1):
  v,u=np.where(lab==i)
  if len(u)>26:eyes.append((round(float(u.mean()+x),1),round(float(v.mean()+y),1),int(np.ptp(u)+1),int(np.ptp(v)+1)))
 return sorted(eyes)

# Each shape follows the two soles through a single hip contour.
tuck=[(-15,46),(-13,66),(-19,71),(-19,77),(-14,79),(-12,73),(-6,74),(1,81),(6,82.7),(8,77),(9,56)]
lift=[(-16,46),(-15,62),(-18,70),(-12,73),(-9,69),(-4,70),(1,78),(7,81.7),(9,76),(10,52)]
cast=[
 [(-12,43),(-16,59),(-21,65),(-22,74),(-17,72),(-14,68),(-9,71),(-8,81.7),(-5,81),(3,70),(10,53)],
 [(-3,35),(-4,58),(-10,66),(-7,73),(-2,75),(0,69),(4,71),(6,79),(10,80.7),(14,66),(17,44)],
 [(-5,35),(-5,61),(-2,72),(3,77),(6,76),(4,68),(10,69),(19,78.7),(23,78),(19,71),(14,57),(15,37)],
 [(-6,35),(-5,60),(-2,69),(5,73.7),(8,72),(3,65),(8,65),(18,72),(23,71),(18,65),(13,51),(16,37)],
 [(-4,35),(-5,63),(-2,72),(4,78.6),(7,76),(4,68),(10,69),(19,78),(23,78),(19,71),(14,56),(15,37)],
 [(-12,44),(-14,59),(-20,67),(-17,74),(-13,73),(-11,68),(-8,71),(-4,78.7),(0,77),(7,66),(9,47)]]
launch=[
 [(-12,40),(-12,57),(-18,64),(-15,71),(-10,68),(-5,69),(0,76),(5,77.7),(11,68),(10,43)],
 [(-15,38),(-21,54),(-26,62),(-20,66),(-14,64),(-8,65),(3,72),(9,74.7),(9,67),(6,47)],
 [(-15,38),(-22,53),(-24,58),(-18,62),(-9,61),(-2,64),(6,72),(10,73.7),(10,65),(8,44)],
 [(-12,36),(-24,53),(-24,58),(-18,61),(-11,59),(-6,61),(3,70),(7,71.7),(9,66),(5,44)],
 [(-13,30),(-24,43),(-25,51),(-20,54),(-15,49),(-7,52),(-3,60.7),(2,60),(8,51),(9,32)]]
def feet(x,b,spread=9):
    return [(x-12,b-27),(x-12,b-9),(x-spread-2,b-1),(x-spread+1,b+.7),
            (x-3,b-6),(x,b-9),(x+4,b-6),(x+spread-1,b+.7),
            (x+spread+2,b-1),(x+12,b-10),(x+11,b-27)]
def body(im,shape,neck,hip,hem,swing,grip,wide=18):
    nx,ny=neck
    rig.contour(ImageDraw.Draw(im),shape,nail.ink)
    mid=(nx+hip)*.5
    nail.draw_coat(im,'back',ny,-.08,(nx,mid-15,mid+16,hem,swing),(hip-wide,hip+wide))
    back=Image.new('RGBA',rig.SIZE)
    rig.back_grip(ImageDraw.Draw(back),*grip)
    back.alpha_composite(im)
    return back
def finish(im,pose,lag,depth=1,shadow=0):
    cx,cy,angle,spread,eyes,view=pose
    nail.draw_head(im,pose,lag,depth)
    if shadow:
        # Tint the character only, then draw the light sockets inside the mask.
        a=np.asarray(im).copy()
        lum=a[:,:,:3].astype(float).mean(axis=2)/255
        rgb=np.array([7,8,18])+lum[:,:,None]*np.array([33,38,61])
        a[:,:,:3]=a[:,:,:3]*(1-shadow)+rgb*shadow
        im=Image.fromarray(a)
        d=ImageDraw.Draw(im)
        r=math.radians(angle);c,s=math.cos(r),math.sin(r)
        for x,y,w,h in eyes:
            pts=[]
            for t in np.arange(32)*math.pi/16:
                u,v=w*math.cos(t)*.9,h*math.sin(t)*.9
                pts.append((x+c*u-s*v,y+s*u+c*v))
            rig.contour(d,pts,'#faf6ff')
    return rig.resolve(im)
def side(ex,ey,roll):
    return ex+5,ey-5,roll,.76,[(ex-18,ey+2,3.1,7.4),(ex,ey,6.2,8.6)],'side'
def antic(i):
    ex,ey=[(-15.3,30.3),(-15.1,31.5),(-17.6,35.1)][i]
    im=body(Image.new('RGBA',rig.SIZE),[tuck,tuck,lift][i],(ex+6,ey+11),[2,3,3][i], [73,74,72][i],[-4,-2,2][i],(12,52+i,1))
    return finish(im,side(ex,ey,[-18,-19,-23][i]),-6-i*4)
def fire(i,up):
    ex,ey=([(-11.4,26),(21.9,10),(16.1,12.1),(19.2,11),(16.1,12),(-3,22)] if up else
           [(-11.1,24.2),(12.2,13),(16.6,13.7),(16.6,12.7),(16.6,13.7),(-3.2,22.5)])[i]
    roll=[-14,13,12,13,12,-9][i]
    stance=[(-6,36,-5,65,7),(11,33,6,66,8),(15,33,6,65,6),(14,32,5,62,5),(15,33,6,65,7),(-1,38,-4,66,5)][i]
    nx,ny,hx,b,k=stance
    dy=0
    shape=[(x,y+dy) for x,y in cast[i]]
    im=body(Image.new('RGBA',rig.SIZE),shape,(nx,ny),hx,b+dy,k,(nx+18,ny+11,10),20)
    pose=side(ex,ey,roll)
    if i in (1,2,3,4):
        pose=(ex+1.5,ey-2,roll,.84,[(ex-19,ey-2,3.8,8),(ex,ey,6.5,9.5)],'side')
    return finish(im,pose,[-14,-54,-62,-46,-52,-20][i],.88 if i in (1,2,3,4) else 1,{0:.85,5:.48}[i] if up else 0)
def dive_start(i):
    nx,ny,hx,b,lift=[(-3,36,-1,66,3),(0,32,-6,61,7),(1,32,-7,60,8),
                     (1,30,-8,59,9),(1,25,-8,51,7)][i]
    im=body(Image.new('RGBA',rig.SIZE),launch[i],(nx,ny),hx,b,lift,(nx+17,ny+12,10))
    pose=[side(-6.4,20.9,-5),
          (-1,13,14,1,[(-18.4,11.7,4.8,8.5),(3.9,18.2,7,9)],'back'),
          (1,12,17,1.04,[(-15,12,5.7,8),(9.6,19,7,8)],'back'),
          (2,13,15,1.07,[(-14,14,6,8),(11.2,19.9,7,8)],'back'),
          (0,7,7,1.13,[(-13,13,7,8),(11,15,7,8)],'back')][i]
    return finish(im,pose,[-8,-20,-28,-43,-57][i])
def dive_face(cx,cy,roll,eyes,shadow,depth,lag,land=False):
    # Fold the knees up behind the head in free fall. On impact the skirt
    # compresses sideways and both feet tuck behind the lower rim.
    im=Image.new('RGBA',rig.SIZE)
    if not land:
        # The near boot trails below the tilted jaw. The far knee is
        # tucked at the side. Nothing projects upward through the horns.
        d=ImageDraw.Draw(im)
        bottom=86
        rig.contour(d,[(-19,cy-4),(-17,cy+16),(-10,bottom-4),(-6,bottom+.6),
                       (-5,bottom-5),(-6,cy+12),(15,cy+6),(26,cy+4),
                       (29,cy+9),(30,cy+2),(24,cy-10),(1,cy-13)],nail.ink)
        rig.carry(im,(0,cy-12),(.083,.005),(0,.047),(17,cy-5,9))
    else:
        im=body(im,feet(0,88,14),(cx,cy+3),1,87,1,(17,cy+9,8),27)
    return finish(im,(cx,cy,roll,1.34,eyes,'back'),lag,depth,shadow)
def dive(k,up):
    name,i=k
    if 'Fall' in name:
        eyes=[(-10.6,56.7,14,15),(14.5,52.2,14,17)]
        eyes=[(x,y,6.6,7.1) for x,y,w,h in eyes]
        cy=[45,46,45][i]
        return dive_face(1,cy,-7,eyes,0,.94,[-138,-150,-142][i])
    if not up:
        if i<7:
            return dive_face(0,62 if i==0 else 64,-2,[(-12,76-i%2,6,4.6),(11,75,6,4.6)],0,.55,-93,True)
        j=i-7
    else:
        j=i-12
    ex,ey=[(-4.2,53),(-7.4,29.4)][j]
    im=body(Image.new('RGBA',rig.SIZE),feet(1,87),(ex+5,ey+10),3,[81,78][j],[2,-1][j],(19,ey+19,1))
    return finish(im,side(ex,ey,-12 if j==0 else -3),-15 if j==0 else 0,1,.87 if up and not j else 0)
def scream(k,up):
    n,i=k
    if 'End' in n:
        im=body(Image.new('RGBA',rig.SIZE),cast[0],(-3,38),-3,67,7,(16,48,7))
        return finish(im,(-4,21,-13,.94,[(-22.8,26.2,4.5,7.6),(.4,19.9,7,8)],'back'),-19,.76,.82 if up else 0)
    eyes=measure(k)
    if not eyes:eyes=[(-15,5,15,12),(13,5,15,12)]
    eyes=[(x,y,7.4,5.7) for x,y,w,h in eyes]
    cy=sum(e[1] for e in eyes)*.5+9
    b=[72,81,82,82,81,82,82][i]
    swing=[0,2,-2,0,2,-2,0][i]
    im=body(Image.new('RGBA',rig.SIZE),feet(0,b,8),(0,cy+18),swing,b-13,swing,(18,cy+29,4),21)
    return finish(im,(-1,cy,0,1.29,eyes,'back'),[-46,-68,-82,-74,-63,-78,-72][i],.64)
def draw(k):
    n,i=k
    if n in ('Fireball Antic','Scream Start'):return antic(i)
    if n.startswith('Fireball'):return fire(i,n=='Fireball2 Cast')
    if n=='Quake Antic':return dive_start(i)
    if n.startswith('Quake'):return dive(k,n.endswith(' 2'))
    if n.startswith('Scream'):return scream(k,n.endswith(' 2'))
    raise KeyError(k)
# Unmapped keys restore the game's own renderer, including its baked trails.
native={(n,i) for n,indices in [('Fireball2 Cast',range(1,5)),('Quake Fall 2',range(3)),
        ('Quake Land 2',range(12)),('Scream 2',range(7))] for i in indices}
assert native <= raw.keys()
frames={};cache={}
for k,(_,_,_,sprite) in raw.items():
    if k in native:continue
    if sprite not in cache:cache[sprite]=draw(k)
    frames[k]=cache[sprite]
def keys(n):return [(n,i) for i in range(len(clips[n]['frames']))]
def tile(k,src):
    t=Image.new('RGB',(144,160),'#53637a')
    if src or k in native:
        a,x,y,_=raw[k];pic=Image.fromarray(a);t.paste(pic,(72+x,54+y),pic)
    else:
        pic=frames[k] if k in frames else rig.resolve(rig.frames[k])
        t.paste(pic,mask=pic)
    return t
for title,ns in [('fire',['Fireball Antic','Fireball1 Cast','Fireball2 Cast']),('dive',['Quake Antic','Quake Fall','Quake Land']),('dark',['Quake Fall 2','Quake Land 2']),('scream',['Scream Start','Scream','Scream End','Scream 2','Scream End 2'])]:
    seen=set();seq=[]
    for n in ns:
        for k in keys(n):
            if raw[k][3] not in seen:seq.append(k)
            seen.add(raw[k][3])
    width=6 if title!='dive' else 4
    page=Image.new('RGB',(144*width,344*math.ceil(len(seq)/width)),'#192737')
    for j,k in enumerate(seq):
        x=j%width*144;y=j//width*344
        ImageDraw.Draw(page).text((x+5,y+2),k[0]+' '+str(k[1])+(' 原' if k in native else ''),font=nail.font(12),fill='white')
        for r in range(2):page.paste(tile(k,r==0),(x,y+22+160*r))
    page.save(out/(title+'.png'))
with (out/'checks.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['clip','frame','sprite','top','bottom','edge'])
    for k in sorted(native):w.writerow([*k,raw[k][3],"native","",""])
    for k,im in frames.items():
        p=np.array(im)[:,:,3]>127
        y,x=np.where(p)
        edge=p[[0,-1],:].any() or p[:,[0,-1]].any()
        w.writerow([*k,raw[k][3],min(y)-54,max(y)-54,edge])
        if edge:print("CLIP",k,min(x),max(x),min(y),max(y))
print(len(frames),len(cache))

def movie(title,seq):
    for detail in [False,True]:
        images=[];ticks=[];elapsed=0
        for k in seq:
            elapsed+=(3 if detail else 1)/clips[k[0]]['fps']
            ticks.append(round(elapsed*100)*10-sum(ticks))
            if detail:
                im=Image.new('RGB',(720,183),'#192737')
                d=ImageDraw.Draw(im)
                for col in range(2):
                    t=tile(k,col==0).crop((12,103,132,151)).resize((360,144),Image.Resampling.NEAREST)
                    im.paste(t,(360*col,38))
                    d.text((180+col*360,7),['原版','灰泽满'][col],anchor='mt',font=nail.font(16),fill='white')
            else:im=tile(k,False).resize((288,320),Image.Resampling.NEAREST)
            images.append(im)
        path=out/(title+('-sync' if detail else '')+'.gif')
        images[0].save(path,save_all=True,append_images=images[1:],duration=ticks,disposal=2,loop=0,optimize=False)
        with Image.open(path) as f:assert sum(t.info['duration'] for t in ImageSequence.Iterator(f))==sum(ticks)
idle=[('Idle',i) for i in range(4)]
idle_clips,idle_raw=read_clips(Path(sys.argv[1]),[0]);clips.update(idle_clips);raw.update(idle_raw)
for up in (False,):
    suffix=' 2' if up else ''
    fireseq=keys('Fireball Antic')+keys('Fireball2 Cast' if up else 'Fireball1 Cast')
    fall=keys('Quake Fall'+suffix)
    diveseq=keys('Quake Antic')+fall*2+keys('Quake Land'+suffix)
    cry=keys('Scream'+suffix)
    screamseq=keys('Scream Start')+cry+cry[1:]+keys('Scream End'+suffix)
    for title,seq in [('fire',fireseq),('dive',diveseq),('scream',screamseq)]:
        movie(title+('2' if up else '1'),idle+seq+idle)

