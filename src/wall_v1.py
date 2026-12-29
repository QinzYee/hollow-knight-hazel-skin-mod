"""Wall movement: offline original-frame measurements and character proofs."""
from pathlib import Path
import csv,sys,math
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from native_v1 import read_clips
import motion_v1 as rig
import jump_v1 as jump
clips,raw=read_clips(Path(sys.argv[1]),[83,132,60,10])
out=rig.NATIVE/'wall-02'
out.mkdir(parents=True,exist_ok=True)
def marks(a,x,y):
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
slide=[('Wall Slide',i) for i in range(4)]
kick=[('Walljump',i) for i in range(9)]
# Native wall slide faces the viewer. The two boots stack, one pressed
# against the wall, one trailing beneath the hem.
support=[
 [(-12,56),(-14,67),(-14,74),(-11,77),(-9,73),(-6,74),(-7,81),(-11,89),(-9,90),(-4,87),(2,80),(10,76),(12,60)],
 [(-12,55),(-15,65),(-14,74),(-11,77),(-9,73),(-6,74),(-7,81),(-11,88),(-9,89),(-3,86),(2,79),(11,75),(11,60)]]
push=[
 [(-19,52),(-15,65),(-8,73),(2,79),(10,82),(16,81),(18,78),(12,73),(8,70),(20,71),(23,68),(17,62),(5,51)],
 [(-22,49),(-16,64),(-9,70),(5,76),(14,78),(19,77),(19,74),(10,69),(15,66),(11,62),(0,52)],
 [(-18,49),(-13,63),(-8,72),(-3,75),(1,74),(-1,69),(4,67),(10,74),(15,79),(18,77),(17,68),(10,57),(4,48)]]
hair=rig.layer([(616,675),(640,624),(689,576),(770,558),(813,631),(853,743),
    (854,1234),(583,1228),(585,1158),(552,1113),(539,1074),(544,1024),
    (576,971),(537,938),(516,880),(530,814),(582,752),(585,706)])
ink='#201b19'
def shell(im,loc,angle,eyes,motion):
    # Face centre is separate from the gaze so the eyes lead the pivot.
    pen=ImageDraw.Draw(im)
    r=math.radians(angle)
    c,s=math.cos(r),math.sin(r)
    def to_world(x,y):
        return loc[0]+x*c-y*s,loc[1]+y*c+x*s
    def surface(points,col):
        rig.contour(pen,[to_world(*p) for p in points],col)
    # Project the tie around the temple. Wind and angular lag bend the
    # free curl progressively, with zero displacement at the attachment.
    tx,ty,roll,bend=motion
    ax,ay=to_world(tx,ty)
    lock=Image.new('RGBA',rig.SIZE)
    ar=math.radians(roll)
    ca,sa=math.cos(ar)*.068,math.sin(ar)*.068
    rig.bone(lock,hair,(642,722),(ax,ay),(ca,sa),(-sa,ca))
    if bend:
        pixels=np.asarray(lock)
        v,u=np.indices(pixels.shape[:2])
        weight=np.clip((v/rig.S-54-ay-3)/29,0,1)**2
        source=np.clip(np.rint(u-bend*weight*rig.S).astype(int),0,pixels.shape[1]-1)
        lock=Image.fromarray(pixels[v,source])
    # In front and three-quarter views the side ponytail is behind the skull.
    im.alpha_composite(lock)
    # The brow and both antlers share one continuous outer silhouette.
    def skull(widen,top,edge):
        w=widen
        left=[(-24-w,18),(-27-w,7),(-27-w,-6),(-28-w,-12),
              (-34-w,-19),(-37-w,-30),(-36-w,-40),(-31-w,-49),
              (-25-w,-53-edge),(-23+w,-53-edge),(-26+w,-48),
              (-24+w,-48),(-28+w,-41),(-29+w,-32),(-26+w,-23),
              (-21+w,-19+top),(-13,-21+top),(0,-22+top)]
        return left+[( -x,y) for x,y in left[-2::-1]]+[(15,24+w),(0,26+w),(-15,24+w)]
    surface(skull(1.5,0,1),ink)
    surface(skull(-1.3,2.8,-1.4),'#f8f6fc')
    surface([(-23,17),(-14,21),(0,22),(15,20),(23,15),(16,22),(0,24.5),(-15,22)],'#d8d6e4')
    for x,y,w,h in eyes:
        pts=[]
        for j in range(32):
            a=j*math.pi/16
            u,v=w*math.cos(a),h*math.sin(a)
            pts.append((x+u*c-v*s,y+u*s+v*c))
        rig.contour(pen,pts,ink)
def release(frame,j,row,i):
    # The body holds, but the tied lock continues settling behind the head.
    rot=[-34,-23,-11,-3,3,0][i-3]
    if not rot:return frame
    a=math.radians(jump.poses[j[1]][0])
    c,s=math.cos(a)*48/636,math.sin(a)*48/636
    x,y=float(row['eye_x']),float(row['eye_y'])
    def uv(u,v):
        return (x+(u-283)*c-(v-957)*s,y+(u-283)*s+(v-957)*c)
    layer=Image.new('RGBA',rig.SIZE)
    rig.bone(layer,hair,(283,957),(x,y),(c,s),(-s,c))
    arr=np.asarray(frame).copy()
    arr[np.asarray(layer)[:,:,3]>15]=(0,0,0,0)
    face=Image.fromarray(arr)
    frame=Image.new('RGBA',rig.SIZE)
    pen=ImageDraw.Draw(frame)
    for shift,col in [(0,ink),(-32,'#d8d6e4'),(-47,'#f7f5fc')]:
        points=[(470,770),(573,669),(660+shift,658),(701+shift,760),
                (710+shift,908),(679+shift,1036),(593+shift,1113),
                (477,1179+shift),(407,1169+shift),(434,932)]
        rig.contour(pen,[uv(u,v) for u,v in points],col)
    frame.alpha_composite(face)
    b=a+math.radians(rot)
    ca,sa=math.cos(b)*48/636,math.sin(b)*48/636
    rig.bone(frame,hair,(642,722),uv(642,722),(ca,sa),(-sa,ca))
    return frame
def draw(k):
    name,i=k
    a,x,y,sprite=raw[k]
    if sprite in common:
        j,row=common[sprite]
        base=jump.render(j,row)
        if name=='Walljump':base=release(base,j,row,i)
        return rig.resolve(base)
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    if name=='Wall Slide':
        t=i%2
        rig.contour(d,support[t],ink)
        rig.carry(im,(1,39),(.070,.005),(-.006,(37-t)/540),(16,52-t*.5,-2))
        shell(im,(6,17-t*.5),6,[(-5.6,25.9,6.4,8.6),(21.8,29,4.8,7.4)],[(-26,-5,3,1),(-26,-5,1,1),
              (-26,-5,4,0),(-26,-5,6,0)][i])
    else:
        rig.contour(d,push[i],ink)
        nx,ny,hx,hy,wx,wy=[(-12,46,4,73,.066,-.039),(-16,43,3,69,.065,-.044),(-12,41,1,65,.073,-.032)][i]
        rig.carry(im,(nx,ny),(wx,wy),((hx-nx)/540,(hy-ny)/540),[(12,54,14),(10,52,13),(12,51,9)][i])
        loc,angle,eyes=[
          ((-10,27),-22,[(-7.7,42.3,5.8,7.7),(12.8,32.6,3.9,6.1)]),
          ((-14,23),-18,[(-24.1,36.1,6.4,7.7),(3.3,28.2,5.6,7.4)]),
          ((-14,21),-15,[(-28.9,35.1,4.5,7.3),(-7.4,28.8,6.1,8.7)])][i]
        shell(im,loc,angle,eyes,[(21,-6,-23,4),
              (22,-5,-41,6),(24,-6,-48,5)][i])
    return rig.resolve(im)
with (rig.ROOT/'docs/v1.0/landmarks.csv').open(encoding='utf-8-sig') as f:
    common={r['sprite']:((r['clip'],int(r['frame'])),r) for r in csv.DictReader(f) if r['clip'] in ('Airborne','Fall','Land')}
frames={k:draw(k) for k in raw}
def pair(k):
    a,x,y,_=raw[k]
    left=Image.new('RGB',(144,160),'#53637a')
    tile=Image.fromarray(a)
    left.paste(tile,(72+x,54+y),tile)
    right=Image.new('RGB',left.size,'#53637a')
    right.paste(frames[k],mask=frames[k])
    return left,right
def label(k):return ('滑墙' if k[0]=='Wall Slide' else '蹬墙')+f'  {k[1]:02}'
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def sheet(keys,cols,name):
    page=Image.new('RGB',(cols*450,((len(keys)+cols-1)//cols)*291),'#182737')
    d=ImageDraw.Draw(page)
    for n,k in enumerate(keys):
        x=n%cols*450;y=n//cols*291
        for j,im in enumerate(pair(k)):
            page.paste(im.resize((222,247),Image.Resampling.NEAREST),(x+2+j*224,y+37))
            d.text((x+72+j*306,y+10),['原版','灰泽满'][j],font=font(16),anchor='mt',fill='#eff5fc')
        d.text((x+225,y+10),label(k),font=font(16),anchor='mt',fill='#a3ebd4')
    page.save(out/name)
sheet(slide[:1]+kick[:5]+kick[5:6]+kick[7:8],2,'key.png')
sheet(slide,2,'slide.png')
sheet(kick,3,'kick.png')
# A wall contact guide is illustrative, not a game collision coordinate.
# For a left wall, the slide looks out and the jump travels to the right.
def mirror(im):
    return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
def proof(k,flip=False):
    page=Image.new('RGB',(758,222),'#182737')
    d=ImageDraw.Draw(page)
    for j,im in enumerate(pair(k)):
        if flip:im=mirror(im)
        crop=im.crop((24,108,118,153))
        page.paste(crop.resize((376,180),Image.Resampling.NEAREST),(2+378*j,40))
    for x,title in [(85,'原版'),(379,label(k)),(668,'灰泽满')]:
        d.text((x,9),title,anchor='mt',font=font(16),fill='#eaf1fd')
    return page
def write(name,imgs,seq,slow=1):
    ticks=np.rint(np.cumsum([0]+[100*slow/clips[n]['fps'] for n,i in seq])).astype(int)
    path=out/(name+'.gif')
    imgs[0].save(path,save_all=True,append_images=imgs[1:],duration=(np.diff(ticks)*10).tolist(),loop=0,disposal=2,optimize=False)
    with Image.open(path) as check:
        assert sum(f.info['duration'] for f in ImageSequence.Iterator(check))==ticks[-1]*10
        print(name,check.n_frames,ticks[-1]*10)
focus=slide*2+kick
write('body-sync',[proof(k,k[0]=='Walljump') for k in focus],focus,3)
def close(k):
    src=pair(k)[1].crop((10,0,134,112))
    im=Image.new('RGB',(372,376),'#182737')
    im.paste(src.resize((372,336),Image.Resampling.NEAREST))
    ImageDraw.Draw(im).text((186,345),label(k),font=font(16),anchor='mt',fill='#b8ede5')
    return im
def in_scene(k):
    if k[0]=='Wall Slide':return close(k)
    im=close(k)
    im.paste(mirror(im.crop((0,0,372,336))),(0,0))
    return im
write('hair-slow',[in_scene(k) for k in focus],focus,3)
# Two alternate sides use the identical pose sequence and timing.
seq=slide*3+kick+[('Fall',i) for i in range(6)]+[('Land',i) for i in range(3)]
def panel(index,k):
    im=Image.new('RGB',(216,248),'#53637a')
    pen=ImageDraw.Draw(im)
    pen.rectangle((0,0,19,247),fill='#35465b')
    pen.line((19,0,19,247),fill='#99acbc')
    for y in range(0,248,24):pen.line((9,y,18,y),fill='#63788c')
    pen.line((20,230,215,230),fill='#889aad')
    tile=frames[k]
    if k[0]=='Wall Slide':
        px,py=35,70+index*4
    else:
        tile=mirror(tile)
        t=index-12
        px=49+min(98,round(t*9.7))
        py=114-round(59*(1-((t-6)/6)**2)) if t<6 else 55+round(87*((min(15,t)-6)/9)**2)
    im.paste(tile,(px-72,py-54),tile)
    return im
panels=[panel(i,k) for i,k in enumerate(seq)]
def both(im):
    board=Image.new('RGB',(438,248),'#1a2838')
    board.paste(im)
    board.paste(mirror(im),(222,0))
    return board.resize((876,496),Image.Resampling.NEAREST)
write('walls',[both(im) for im in panels],seq)
for j in range(3,9):
    k=kick[j]
    ordinary,row=common[raw[k][3]]
    ref=rig.resolve(jump.render(ordinary,row))
    assert frames[k].crop((0,111,144,160)).tobytes()==ref.crop((0,111,144,160)).tobytes()
assert frames[kick[-1]].tobytes()==ref.tobytes()
for k in focus:
    a=np.array(frames[k])[:,:,3]>127
    assert not (a[0].any() or a[-1].any() or a[:,0].any() or a[:,-1].any()),k

p=Image.new('RGB',(216*4,248))
for j,i in enumerate([11,12,13,14]):p.paste(panels[i],(216*j,0))
p.save(out/'contact.png')

