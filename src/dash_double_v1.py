from pathlib import Path
import csv,sys,math
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from scipy import ndimage as nd
import numpy as np
from native_v1 import read_clips
import motion_v1 as rig
clips,raw=read_clips(Path(sys.argv[1]),[1,78,97,0])
out=rig.NATIVE/'dash-double-02'
out.mkdir(exist_ok=True,parents=True)
def profile(a,x,y):
    solid=a[:,:,3]>127
    lab,n=nd.label((a[:,:,0]>150)&solid)
    face=lab==np.bincount(lab.ravel())[1:].argmax()+1
    yy,xx=np.where(face)
    holes,n=nd.label(nd.binary_fill_holes(face)&~face)
    eyes=[]
    for i in range(1,n+1):
        v,u=np.where(holes==i)
        if len(u)>20:eyes.append((round(float(u.mean()+x),1),round(float(v.mean()+y),1)))
    return sorted(eyes),[int(xx.min()+x),int(yy.min()+y),int(xx.max()+x),int(yy.max()+y)],int(np.where(solid)[0].max()+y)
# Screen-space outline from waist through both feet. No separate boot pivots.
dash=[
 [(-24,51),(-17,67),(-18,76),(-12,81),(-6,80),(-9,75),(-2,75),(10,84),(18,89),(21,88),(16,79),(8,70),(-3,55)],
 [(-26,49),(-21,72),(-14,80),(-8,81),(-7,78),(-11,73),(-4,75),(6,82),(16,85),(18,83),(11,75),(1,63)],
 [(-26,48),(-21,68),(-19,76),(-11,81),(-7,81),(-10,75),(-4,74),(6,82),(15,86),(19,85),(12,75),(3,67)],
 [(-26,48),(-21,68),(-19,76),(-11,81),(-7,81),(-10,75),(-4,74),(6,82),(14,86),(18,85),(12,75),(3,67)],
 [(-26,48),(-21,68),(-19,76),(-11,81),(-7,81),(-10,75),(-4,74),(6,82),(14,86),(18,85),(12,75),(3,67)],
 [(-21,57),(-16,75),(-12,80),(-6,82),(-5,78),(-2,80),(4,88),(7,88),(8,80),(5,73),(-1,62)],
 [(-16,57),(-13,74),(-8,81),(-3,83),(-1,81),(2,85),(7,88),(10,86),(12,77),(8,63)]]
stop=[
 [(-15,55),(-12,75),(-9,84),(-5,87),(-1,86),(-2,80),(2,79),(5,86),(8,87),(9,80),(10,65)],
 [(-13,58),(-12,79),(-10,85),(-6,87),(-4,81),(-2,83),(3,87),(8,86),(11,79),(11,64)],
 [(-10,61),(-8,78),(-4,87),(-1,88),(1,80),(4,80),(6,88),(9,87),(12,77),(11,62)],rig.stand]
double=[
 [(-14,54),(-11,72),(-6,77),(2,78),(1,74),(6,74),(13,85),(17,87),(20,82),(19,71),(9,56)],
 [(-13,45),(-12,68),(-7,76),(1,79),(3,77),(-1,72),(4,71),(11,82),(14,84),(17,80),(14,66),(9,48)],
 # Fold at the hips below the chin. The hanging wing tips in the
 # source are not foot landmarks.
 [(-13,32),(-12,51),(-9,58),(-5,61),(-3,60),(-2,55),(1,56),(4,63),(7,63),(10,56),(12,42),(9,32)],
 [(-13,42),(-14,57),(-11,66),(-7,70),(-5,69),(-4,62),(-1,60),(3,63),(8,68),(11,67),(12,59),(9,43)],
 [(-14,43),(-15,58),(-12,68),(-8,71),(-6,69),(-6,63),(-3,61),(1,64),(7,68),(10,67),(12,59),(9,44)],
 [(-14,49),(-13,64),(-9,70),(-5,71),(-4,68),(-5,65),(-1,66),(5,73),(10,75),(12,73),(12,61),(6,48)],
 [(-16,52),(-17,64),(-13,71),(-7,74),(-5,72),(-7,68),(-3,68),(3,75),(10,80),(13,79),(11,68),(4,51)],
 [(-23,52),(-21,72),(-16,80),(-13,80),(-12,74),(-8,74),(-6,83),(0,88),(4,88),(7,74),(3,57)]]
# Skull pitch, collar, hem, transverse garment axis. The torso leans into the dash.
D=[(-17,-19,59,4,76,.067,-.042),(-7,-25,53,2,73,.055,-.053),
   (-3,-27,50,1,71,.053,-.057),(-3,-27,50,1,71,.054,-.055),
   (-3,-27,50,1,71,.055,-.053),(-7,-22,55,-3,74,.066,-.041),
   (-15,-15,53,2,79,.074,-.026)]
B=[(-8,-8,44,-2,79,.076,.006),(-4,-4,41,1,79,.076,.009),
   (1,1,40,4,79,.074,.003),(0,.6,40.7,3.5,79,.073,.00365)]
J=[(-15,-14,57,4,71,.064,-.042),(-7,-8,45,1,70,.073,-.02),
   (0,-4,20,1,54,.074,.004),(0,-3,28,0,60,.077,-.012),
   (0,-3,28,-1,61,.078,-.009),(0,-5,33,0,64,.077,-.006),
   (0,-9,39,-2,67,.078,-.018),(-14,-16,38,-8,69,.074,-.028)]
curl=rig.layer([(616,675),(640,624),(689,576),(770,558),(813,631),(853,743),
    (854,1234),(583,1228),(585,1158),(552,1113),(539,1074),(544,1024),
    (576,971),(537,938),(516,880),(530,814),(582,752),(585,706)])
def sky(im,i,eyes):
    # Foreshortening brings the forehead over the far horn as the chin rises.
    x,y=eyes[-1]
    d=ImageDraw.Draw(im)
    ink='#201b19'
    extent=[0,0,3,3,3,7,17][i]
    def surface(points,col):
        rig.contour(d,[(x+u,y+v) for u,v in points],col)
    def rim(points):
        surface(points,'#f7f5fc')
        line=[rig.point(x+u,y+v) for u,v in points]
        d.line(line+[line[0]],fill=ink,width=round(2.9*rig.S),joint='curve')
    if i==6:
        rim([(-23,2),(-28,-7),(-29,-19),(-25,-30),(-17,-37),(-13,-37),
             (-18,-30),(-15,-31),(-20,-22),(-19,-12),(-15,-5)])
    elif extent:
        rim([(-23,2),(-28,-9),(-24,-16-extent),(-17,-20-extent),
             (-19,-13-extent),(-20,-7),(-12,-2)])
    rise=[0,0,0,0,0,10,22][i]
    rim([(12,2),(21,-8),(22,-17-rise),(18,-23-rise),(25,-21-rise),
         (32,-11-rise),(33,-3-rise*.4),(28,5),(19,11)])
    surface([(-31,6),(-27,-8),(-13,-17),(3,-19),(16,-14),(25,-4),(26,11),
             (20,26),(8,36),(-6,39),(-20,34),(-30,21)],ink)
    surface([(-28,6),(-24,-7),(-12,-14),(3,-16),(15,-11),(23,-3),(23,11),
             (17,25),(7,33),(-6,36),(-18,32),(-27,20)],'#d8d6e4')
    surface([(-28,6),(-24,-7),(-12,-14),(3,-16),(15,-11),(23,-3),(23,10),
             (15,23),(4,30),(-8,31),(-20,27),(-27,17)],'#f8f6fc')
    ex,ey=eyes[0] if len(eyes)>1 else (x-22,y+4)
    for u,v,w,h in [(ex,ey,3.6,7),(x,y,7.4,7.7)]:
        d.ellipse([rig.point(u-w,v-h),rig.point(u+w,v+h)],fill=ink)
    rig.bone(im,curl,(642,722),(x+23,y+8),(.069,.011),(-.011,.069))
def draw(k):
    name,i=k
    if name=='Idle': return rig.frames[k]
    if name=='Dash To Idle' and i==3:return rig.frames['Idle',0]
    i=min(i,6) if name=='Dash' else i
    shape,pose={'Dash':(dash,D),'Dash To Idle':(stop,B),'Double Jump':(double,J)}[name]
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),shape[i],'#1b1718')
    angle,nx,ny,hx,hy,w,s=pose[i]
    # On a deep lean the handle clears the trailing curl almost horizontally.
    grip={'Dash':[(10,61,13),(10,55,16),(10,53,17),(10,53,17),(10,53,17),(10,57,15),(12,58,10)],
          'Dash To Idle':[(14,56,7),(16,54,4),(20,53,1)],
          'Double Jump':[(12,60,13),(15,55,10),(18,34,10),(18,41,8),
                         (18,41,8),(17,46,9),(15,50,9),(9,49,7)]}[name][i]
    rig.carry(im,(nx,ny),(w,s),((hx-nx-2)/540,(hy-ny)/540),grip)
    eyes=profile(*raw[k][:3])[0]
    if name=='Double Jump' and 2<=i<=6:sky(im,i,eyes)
    else:
        a=math.radians(angle)
        c,s=math.cos(a)*48/636,math.sin(a)*48/636
        rig.bone(im,rig.head,(283,957),eyes[-1],(c,s),(-s,c))
    return im
frames={k:rig.resolve(draw(k)) for k in raw}
def pair(k):
    a,x,y,_=raw[k]
    tile=Image.fromarray(a)
    left=Image.new('RGB',(144,160),'#53637a')
    left.paste(tile,(72+x,54+y),tile)
    right=Image.new('RGB',left.size,'#53637a')
    right.paste(frames[k],mask=frames[k])
    return left,right
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def label(k):
    return {'Dash':'冲刺','Dash To Idle':'收势','Double Jump':'二段跳','Idle':'待机'}[k[0]]+f'  {k[1]:02}'
def sheet(keys,cols,file):
    page=Image.new('RGB',(cols*420,270*((len(keys)+cols-1)//cols)),'#192737')
    d=ImageDraw.Draw(page)
    for n,k in enumerate(keys):
        x=n%cols*420;y=n//cols*270
        for j,im in enumerate(pair(k)):
            page.paste(im.resize((205,228),Image.Resampling.NEAREST),(x+4+207*j,y+35))
            d.text((x+65+j*289,y+9),['原版','灰泽满'][j],font=font(15),anchor='mt',fill='#eff3fa')
        d.text((x+210,y+9),label(k),font=font(15),anchor='mt',fill='#a4ead8')
    page.save(out/file)
def keys(name):return [(name,i) for i in range(len(clips[name]['frames']))]
A=keys('Dash'); Bk=keys('Dash To Idle'); Jk=keys('Double Jump')
sheet(Jk,2,'double.png')
sheet(A[:7]+Bk+[('Idle',0)],3,'dash.png')

def write(stem,images,times):
    end=np.rint(np.cumsum([0]+times)*100).astype(int)
    durations=(np.diff(end)*10).tolist()
    dest=out/(stem+'.gif')
    images[0].save(dest,save_all=True,append_images=images[1:],duration=durations,
                   loop=0,disposal=2,optimize=False)
    with Image.open(dest) as check:
        assert sum(f.info['duration'] for f in ImageSequence.Iterator(check))==sum(durations)
        print(stem,sum(durations))
def lower(k):
    top=99 if k[0]=='Double Jump' else 109
    im=Image.new('RGB',(760,44+4*(152-top)),'#192737')
    d=ImageDraw.Draw(im)
    for j,tile in enumerate(pair(k)):
        im.paste(tile.crop((23,top,117,152)).resize((376,4*(152-top)),Image.Resampling.NEAREST),(2+380*j,41))
    for pos,text in [(95,'原版'),(380,label(k)),(665,'灰泽满')]:
        d.text((pos,9),text,font=font(18),anchor='mt',fill='#dbecef')
    return im
def stage(key,offset=0):
    im=Image.new('RGB',(320,520),'#53637a')
    ImageDraw.Draw(im).line((24,487,296,487),fill='#8898ae')
    tile=frames[key].resize((288,320),Image.Resampling.NEAREST)
    im.paste(tile,(16,202-offset),tile)
    return im
def times(seq):return [1/clips[n]['fps'] for n,i in seq]
for name,seq in [('dash',A+Bk),('double',Jk)]:
    for speed in (1,3):
        write(name+'-sync'+str(speed),[lower(k) for k in seq],[t*speed for t in times(seq)])
    write(name+'-pose',[pair(k)[1].resize((288,320),Image.Resampling.NEAREST) for k in seq],times(seq))
idle=keys('Idle')
seq=idle[:4]+A+Bk+idle[1:5]
write('dash-motion',[stage(k).crop((0,200,320,520)) for k in seq],times(seq))
# The demonstration uses a second input near the apex. The vertical
# displacement and exit from the first jump are preview choices only.
import jump_v1 as jump
extra,poses=read_clips(Path(sys.argv[1]),[2,60,10])
clips.update(extra)
with (rig.ROOT/'docs/v1.0/landmarks.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        k=r['clip'],int(r['frame'])
        if k in poses:
            assert r['sprite']==poses[k][3]
            frames[k]=rig.resolve(jump.render(k,r))
first=keys('Airborne')[:7]
fall=keys('Fall')+keys('Fall')[3:]
seq=idle[:4]+first+Jk+fall+keys('Land')+idle[:4]
offsets=[0]*4+[round(91*(1-(1-i/7)**2)) for i in range(7)]
offsets += [round(91+93*(1-(1-i/8)**2)) for i in range(8)]
offsets += [round(184*(1-(i/9)**2)) for i in range(9)]+[0]*7
assert len(offsets)==len(seq)
write('double-motion',[stage(k,dy) for k,dy in zip(seq,offsets)],times(seq))
assert len({frames[k].tobytes() for k in A[6:]})==1
assert frames[Bk[-1]].tobytes()==frames[idle[0]].tobytes()
with (out/'check.csv').open('w',encoding='utf-8-sig',newline='') as f:
    wr=csv.writer(f)
    wr.writerow(['clip','frame','source','fps','eye_dx','eye_dy','bottom_delta'])
    for k in A+Bk+Jk:
        pix=np.asarray(frames[k])
        solid=pix[:,:,3]>127
        assert not (solid[0].any() or solid[-1].any() or solid[:,0].any() or solid[:,-1].any())
        orig,_,ob=profile(*raw[k][:3])
        now,_,nb=profile(pix,-72,-54)
        dx,dy=np.subtract(now[-1],orig[-1])
        wr.writerow([*k,raw[k][3],clips[k[0]]['fps'],round(dx,2),round(dy,2),nb-ob])
        assert max(abs(dx),abs(dy))<=1,k
        if k[0]=='Double Jump' and 2<=k[1]<=6:
            # Measure actual mask bottom to foot, excluding the source wings.
            chin=profile(pix,-72,-54)[1][3]
            print(k, 'chin to toe',nb-chin,'px')
            assert 26<=nb-chin<=44,(k,nb-chin)
        else:
            assert abs(nb-ob)<=1,k


# Both study sheets are rendered at the same pivot and magnification.
prior=rig.NATIVE/'dash-double'/'double.png'
if prior.exists():
    page=Image.new('RGB',(672,3*254+42),'#192737')
    pen=ImageDraw.Draw(page)
    for j,name in enumerate(['原版','修改前','修改后']):
        pen.text((112+j*224,10),name,font=font(17),anchor='mt',fill='#a4ead8' if j==2 else '#eef3fa')
    with Image.open(prior) as prev, Image.open(out/'double.png') as updated:
        for i in (2,3,4):
            px=(i%2)*420+4
            py=(i//2)*270+35
            for j,(source,delta) in enumerate([(prev,0),(prev,207),(updated,207)]):
                page.paste(source.crop((px+delta,py,px+delta+205,py+228)),(9+j*224,41+(i-2)*254))
            pen.text((336,272+(i-2)*254),label(('Double Jump',i)),font=font(14),anchor='mt',fill='#a4ead8')
    page.save(out/'proportion.png')
