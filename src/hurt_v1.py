"""Hit reactions and hazard recovery, measured in the hero's native pivot space."""
import math,sys,csv
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from native_v1 import read_clips
import motion_v1 as rig
import nail_v1 as nail
clips,raw=read_clips(Path(sys.argv[1]),[46,20,65,54,11,203,213,24,23,0])
out=rig.NATIVE/'hurt'
out.mkdir(exist_ok=True)
# Neck, hem, transverse tilt, hand-drawn lower silhouette. In recoil the
# feet trail the head and swing underneath only after the peak of the arc.
kick=[
 [(-10,49),(-23,62),(-24,69),(-20,72),(-15,68),(-14,71),(-23,79),(-23,82.7),(-16,82),(-6,76),(4,72),(8,51)],
 [(-7,40),(-27,52),(-32,58),(-33,64),(-30,66),(-23,62),(-25,72),(-24,75.8),(-18,74),(-5,65),(3,48)],
 [(-7,47),(-16,67),(-13,75),(-9,74),(-5,70),(-3,74),(-7,83),(-4,84.7),(3,81),(10,70),(11,52)],
 [(-18,54),(-17,72),(-12,82),(-8,83),(-6,78),(-1,78),(2,86.7),(8,85),(13,75),(10,56)],
 [(-14,53),(-13,76),(-8,85),(-4,87.5),(-2,81),(2,79),(6,87.7),(10,85),(11,73),(9,55)]]
impact=[(3,39,-14,70, .38),(6,36,-22,60,.62),(3,41,-7,73,.29),(-11,48,-1,77,-.16),(-8,42,1,78,-.06)]
# Distinct drawings in the order in which the animation library plays them.
hard=[(-12,50,0,76,-.24),(-10,62,0,82,-.13),(-11,58,-2,81,-.1),(-9,49,-2,80,-.08),(-5,41,1,79,-.03)]
kneel=[
 [(-13,55),(-14,79),(-10,86),(-4,88.7),(-4,82),(1,81),(6,88.6),(10,87),(11,76),(7,57)],
 [(-13,66),(-16,78),(-17,86),(-10,88.7),(-3,87),(1,85),(6,88.7),(17,88),(12,79),(7,65)],
 [(-12,60),(-16,75),(-18,86),(-13,88.6),(-5,88),(-1,84),(3,87),(12,88.7),(12,77),(8,63)],
 [(-13,54),(-15,75),(-14,85),(-10,88.6),(-4,88),(-1,82),(4,88.6),(10,87),(11,75),(9,55)],
 kick[4]]
getup=[(-5,58,19,79,-.52),(-6,64,19,81,-.56),(-6,65,19,81,-.58),
       (-5,56,17,79,-.56),(-3,47,10,79,-.25),(-4,43,5,78,-.11),(-1,41,3,78,-.04),(0,40,3,79,.04)]
prone=[(-3,65),(-7,76),(-8,86),(-5,89.8),(-2,87),(-2,82),(5,83),(13,88),(22,88),(26,85),(20,75),(9,64)]
rising=[(-7,55),(-6,77),(-4,88),(-1,90.5),(3,89),(5,83),(12,88),(19,90.5),(21,85),(15,70),(7,53)]
# Spike anticipation keeps its own folded pose.
spike_start=[(-11,45),(-16,65),(-12,73),(-8,70),(-4,71),(-8,79),(-4,79.8),(3,76),(12,64),(15,45)]
# Each leg begins inside the hem. The torso is the garment itself.
acidfeet=[
 [(-13,59),(-14,68),(-12,73),(-9,73),(-5,68),(-3,69),(-8,78),(-5,79.8),(1,76),(6,67),(7,61)],
 [(-12,65),(-14,74),(-13,80),(-9,82),(-6,77),(-3,74),(1,76),(7,83.7),(11,82),(10,76),(7,66)],
 [(-9,59),(-10,69),(-9,77),(-6,80.6),(-3,77),(0,70),(3,69),(7,75),(10,75),(11,68),(10,60)],
 [(-9,60),(-10,70),(-8,75),(-5,76),(-1,70),(2,71),(3,81),(6,83.7),(9,80),(11,72),(10,61)],
 [(-8,56),(-9,65),(-7,73),(-4,74.6),(-1,71),(2,66),(6,70),(10,73),(13,70),(11,58)],
 [(-9,61),(-10,72),(-9,81),(-6,83.7),(-3,81),(-1,74),(2,72),(8,78),(11,76),(10,69),(9,61)]]
def acid_outfit(im,pose,i):
    # Derive the exposed region from the actual transformed clothing, so
    # the feet cannot show through the waist at any angle.
    coat=Image.new('RGBA',rig.SIZE)
    outfit(coat,pose,None)
    rig.contour(ImageDraw.Draw(im),acidfeet[i],nail.ink)
    alpha=np.asarray(coat.getchannel('A'))>127
    bottom=alpha.shape[0]-1-np.argmax(alpha[::-1],axis=0)
    top=np.arange(alpha.shape[0])[:,None]
    feet=np.asarray(im.getchannel('A'))
    assert alpha.any(0)[feet.any(0)].all()
    im.putalpha(Image.fromarray(np.where(top>=bottom-2*rig.S,feet,0).astype('uint8')))
    im.alpha_composite(coat)
def outfit(im,pose,feet,grip=None):
    nx,ny,hx,hy,tilt=pose
    d=ImageDraw.Draw(im)
    if feet is not None:rig.contour(d,feet,nail.ink)
    if grip is None:
        grip=(nx+19+.35*(hx-nx),ny+min(12,(hy-ny)*.45),math.degrees(math.atan(tilt))*.72)
    width=.073/math.hypot(1,tilt)
    rig.carry(im,(nx,ny),(width,width*tilt),((hx-nx-2)/540,(hy-ny)/540),grip)
def head(im,centre,angle,eyes,spread=.96,view='back',lag=0,depth=1):
    nail.draw_head(im,(*centre,angle,spread,eyes,view),lag,depth)
def side(im,eye,angle,drop=3,height=8):
    ex,ey=eye
    head(im,(ex+5,ey-drop),angle,[(ex,ey,5.65,height),(ex-18,ey+2,3.3,6.6)],.78,'side',angle*.24)
def low(im,i,eye):
    ex,ey=eye
    heave=[0,0,0,1,1,2,2,1,0,-.4,-.5,-.2][i]
    feet=[(-11,59),(-10,78),(-8,86),(-4,88.6),(-1,88),(0,80),(4,80),(7,88.6),(11,87),(12,77),(10,60)]
    outfit(im,(ex+5,ey+12,3+heave,79+heave*.5,-.08-.035*heave),feet)
    side(im,eye,[-2,-8,-11,-13,-14,-16,-17,-15,-11,-10,-9,-10][i],4+heave)
def recover(im,j,eye):
    if j<3:
        outfit(im,getup[j],prone,(14,61+j*2,-34))
    elif j<5:outfit(im,getup[j],rising,(17,57-(j-3)*5,-19))
    else:outfit(im,getup[j],rig.stand)
    side(im,eye,[-26,-36,-42,-28,-19,-9,-4,-1][j],[8,10,11,8,6,4,3,3][j],[7,6.4,5.5,7,8,8,8,8][j])
def tumble(im,j,eyes):
    centres=[(8,16),(12,14),(23,18),(25,23),(31,31),(28,41),(27,45),(16,55)]
    rolls=[-7,-2,15,58,84,124,146,165]
    depth=[1,.64,.46,.46,.41,.35,.38,.39][j]
    if j<3:
        outfit(im,[(6,36,-5,71,.26),(10,34,-8,66,.35),(15,35,-10,64,.53)][j],
               [spike_start,[(x,y-5) for x,y in kick[0]],[(x,y-4) for x,y in kick[0]]][j])
    gaze=[(x,y,6.4,7.6) for x,y in eyes]
    if j==3:gaze=[(21,5,2.4,6),(41,15,3,6)]
    head(im,centres[j],rolls[j],gaze,1,('back' if j<4 else 'tumble'),[0,6,12,51,24,53,79,95][j],depth)
    if j<3:return
    # Over the crest the back of the coat passes in front of the skull.
    nx,ny,hx,hy=[(16,35,-12,46),(22,40,-7,37),(19,40,0,21),(19,40,1,17),(15,40,6,10)][j-3]
    a=math.atan2(hy-ny,hx-nx)
    c,s=math.cos(a),math.sin(a)
    def loc(u,v):return nx+u*c-v*s,ny+u*s+v*c
    d=ImageDraw.Draw(im)
    def path(points,col):rig.contour(d,[loc(u,v) for u,v in points],col)
    length=math.hypot(hy-ny,hx-nx)
    if j==3:rig.back_grip(d,nx-2,ny+7,43)
    path([(15,-12),(length+5,-11),(length+10,-7),(length+8,-4),(length+2,0),
          (length+9,7),(length+7,10),(length-5,12),(14,10)],nail.ink)
    for inset,col in [(0,nail.ink),(2.6,'#5b5562')]:
        w=18-inset;l=length-inset
        path([(-3+inset,-6),(7,-12+inset),(l-4,-w),(l,-w+3),(l+2,0),(l-1,w),(9,12-inset),(-3+inset,6)],col)
    path([(2,-6),(12,-1),(length-4,12),(length-5,8),(11,-5)],nail.ink)
    for v in [-12,-4,4,12]:
        path([(length-6,v-3),(length-1,v-3),(length,v+2),(length-6,v+3)],'#8997b7')
def draw(k):
    name,i=k
    a,x,y,sprite=raw[k]
    eyes,_,_=nail.marks(a,x,y)
    im=Image.new('RGBA',rig.SIZE)
    if sprite=='idle_still_020000':return rig.resolve(rig.frames['Idle',0])
    if name=='Idle Hurt':low(im,i,eyes[-1])
    elif name in ('Stun','Recoil'):
        j=int(sprite[-1])
        outfit(im,impact[j],kick[j],[(19,48,9),(18,43,18),(20,48,11),(12,55,-6),(14,52,0)][j])
        if j<3:
            gaze=[[(-4.8,20,6,7.6),(21.8,25.7,7,8)],
                  [(-1.5,10,5.6,7.3),(21.1,25.2,7,8)],
                  [(-4.8,24.5,6,7.6),(20.8,29.6,7,8)]][j]
            head(im,[(10,20),(17,16),(11,21)][j],[12,32,12][j],gaze,1.08,'back',[8,18,12][j])
        else:side(im,eyes[-1],-19 if j==3 else -6,4)
    elif name=='HardLand':
        j=int(sprite[-1]);outfit(im,hard[j],kneel[j]);side(im,eyes[-1],[-12,-14,-13,-9,-4][j],5)
    elif name=='Hazard Respawn':recover(im,0 if i<12 else i-11,eyes[-1])
    elif name=='Super Hard Land':recover(im,[3,2,1,0][i],eyes[-1])
    elif name.startswith('Spike Death'):tumble(im,i,eyes)
    elif name=='Acid Death':
        pose=[(5,36,-3,69,.22),(5,44,-1,74,.05),(10,36,1,68,.17),
              (8,36,2,69,.24),(10,35,2,65,.28),(10,36,0,71,.17)][i]
        acid_outfit(im,pose,i)
        head(im,[(6,16),(7,26),(12,17),(10,17),(12,16),(13,17)][i],[-7,-1,8,5,9,10][i],
             [(u,v,6.5,7.8) for u,v in eyes],1.05,'back',i*3,.72 if i==1 else 1)
    else:raise KeyError(k)
    return rig.resolve(im)
frames={};cache={}
for k,v in raw.items():
    if k[0]=='Idle':continue
    if v[3] not in cache:cache[v[3]]=draw(k)
    frames[k]=cache[v[3]]
def keys(n):return [(n,i) for i in range(len(clips[n]['frames']))]
assert frames['Stun',0] is frames['Recoil',0]
assert frames['Spike Death Antic',0] is frames['Spike Death',0]
def tile(k,src):
    t=Image.new('RGB',(144,160),'#53637a')
    if src:
        a,x,y,_=raw[k];pic=Image.fromarray(a);t.paste(pic,(72+x,54+y),pic)
    else:
        pic=frames[k] if k in frames else rig.resolve(rig.frames[k])
        t.paste(pic,mask=pic)
    return t
for title,ns in [('impact',['Recoil','Idle Hurt']),('recover',['Hazard Respawn','HardLand','Super Hard Land']),('hazard',['Spike Death','Acid Death'])]:
    seq=[]
    for n in ns:
        seen=set()
        for k in keys(n):
            if raw[k][3] not in seen:seq.append(k)
            seen.add(raw[k][3])
    width=6 if title!='hazard' else 7
    page=Image.new('RGB',(144*width,344*math.ceil(len(seq)/width)),'#192737')
    for j,k in enumerate(seq):
        x=j%width*144;y=j//width*344
        ImageDraw.Draw(page).text((x+5,y+2),k[0]+' '+str(k[1]),font=nail.font(12),fill='white')
        for r in range(2):page.paste(tile(k,r==0),(x,y+22+160*r))
    page.save(out/(title+'.png'))
audit=[]
for k,im in frames.items():
    p=np.array(im)[:,:,3]>127
    if p[[0,-1],:].any() or p[:,[0,-1]].any():print('CLIP',k)
    a,x,y,_=raw[k]
    eyes,_,b=nail.marks(a,x,y)
    ours,_,h=nail.marks(np.array(im),-72,-54)
    err=max([min([math.dist(e,o) for o in ours] or [99]) for e in eyes] or [0])
    audit.append([*k,raw[k][3],b,h,round(err,2)])
    if abs(b-h)>3 or err>2:print(k,'base',b,h,'eyes',eyes,ours)

with (out/'checks.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['clip','frame','sprite','source_bottom','new_bottom','eye_delta']);w.writerows(audit)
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
                    t=tile(k,col==0).crop((12,104,132,152)).resize((360,144),Image.Resampling.NEAREST)
                    im.paste(t,(360*col,38))
                    d.text((180+col*360,7),['原版','灰泽满'][col],anchor='mt',font=nail.font(16),fill='white')
            else:im=tile(k,False).resize((288,320),Image.Resampling.NEAREST)
            images.append(im)
        path=out/(title+('-sync' if detail else '')+'.gif')
        images[0].save(path,save_all=True,append_images=images[1:],duration=ticks,disposal=2,loop=0,optimize=False)
        with Image.open(path) as f:assert sum(t.info['duration'] for t in ImageSequence.Iterator(f))==sum(ticks)
movie('hit',keys('Idle')[:3]+keys('Recoil')+keys('Idle Hurt')+keys('Idle Hurt')[2:])
movie('spike',keys('Spike Death')+keys('Hazard Respawn')+keys('Idle')[:4])
movie('acid',keys('Acid Death')+keys('Acid Death')[2:]+keys('Hazard Respawn')+keys('Idle')[:4])
movie('hard-land',keys('HardLand')+keys('Idle')[:6])
assert frames['Hazard Respawn',19].tobytes()==rig.resolve(rig.frames['Idle',0]).tobytes()

