from pathlib import Path
import sys,math,csv
import numpy as np
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from native_v1 import read_clips
import motion_v1 as rig
clips,raw=read_clips(Path(sys.argv[1]),[0,12,13,47,61,64,66,134,204])
OUT=rig.NATIVE/'look-02'
OUT.mkdir(parents=True,exist_ok=True)
def marks(a,x,y):
    solid=a[:,:,3]>127
    lab,n=nd.label((a[:,:,0]>150)&solid)
    face=lab==np.bincount(lab.ravel())[1:].argmax()+1
    yy,xx=np.where(face)
    holes,n=nd.label(nd.binary_fill_holes(face)&~face)
    eyes=[]
    for i in range(1,n+1):
        v,u=np.where(holes==i)
        if len(u)>20:eyes.append((round(float(u.mean()+x),2),round(float(v.mean()+y),2),int(np.ptp(u)+1),int(np.ptp(v)+1)))
    return sorted(eyes),round(float(xx[yy<yy.min()+18].mean()+x),2),int(yy.min()+y),int(yy.max()+y),int(np.where(solid)[0].max()+y)
keys=[('Idle',0),('LookUp',0),('LookUp',1),('LookDown',0),('LookDown',1),('Turn',0),('Turn',1)]
def original(k):
    a,x,y,_=raw[k]
    tile=Image.new('RGBA',(144,160))
    tile.alpha_composite(Image.fromarray(a),(72+x,54+y))
    return tile

S=rig.S
point=rig.point
ink='#201b19'
# Side view: keep the costume upright while the mask pivots over the collar.
# The curl and cherries are part of the user's baseline head texture.
front_hair=rig.layer([(616,675),(640,624),(689,576),(770,558),(813,631),
    (853,743),(854,1234),(583,1228),(585,1158),(552,1113),(539,1074),
    (544,1024),(576,971),(537,938),(516,880),(530,814),(582,752),(585,706)])
# Trim the protruding hilt when the shoulders rotate through frontal view.
front_coat=rig.layer([(270,1140),(458,1140),(493,1200),(519,1240),(542,1298),
    (569,1350),(595,1418),(628,1520),(653,1635),(607,1690),(405,1704),
    (290,1696),(0,1720),(0,1220),(249,1220)])
if getattr(rig,'anchored_uniform',False):
    from school_knit_v1 import knit_texture
    front_coat=knit_texture(front_coat,True,True)
turn_legs=[
 [(-11,62),(-10,75),(-8,85),(-5,89),(-3,88),(-2,78),(3,77),(3,84),(6,86),
  (9,83),(11,72),(10,61)],
 [(-11,63),(-10,79),(-6,85),(-2,87),(0,86),(-1,78),(3,77),(6,87),
  (8,88),(12,84),(13,76),(10,62)]]
def ellipse(d,cx,cy,w,h,color):
    d.ellipse([point(cx-w/2,cy-h/2),point(cx+w/2,cy+h/2)],fill=color)

def front(frame,eyes):
    # The face occludes the rear tie as the character turns toward the viewer.
    rig.bone(frame,front_hair,(642,722),(16,12),(.074,0),(0,.074))
    # Wider foreshortened face. Both horns and eyes are drawn in this view.
    d=ImageDraw.Draw(frame)
    def curve(start,*commands):
        pts=[start]
        for a,b,c,e,x,y in commands:
            u,v=pts[-1]
            for i in range(1,21):
                t=i/20;q=1-t
                pts.append((q**3*u+3*q*q*t*a+3*q*t*t*c+t**3*x,
                            q**3*v+3*q*q*t*b+3*q*t*t*e+t**3*y))
        return list(map(lambda p:point(*p),pts))
    path=curve((-27,4),(-39,-9,-37,-27,-26,-32),(-23,-33,-22,-31,-24,-29),
        (-27,-25,-28,-23,-26,-23),(-33,-11,-26,1,-19,1),
        (-11,1,2,-1,9,-2),(17,-4,21,-17,13,-25),
        (16,-24,16,-26,12,-30),(10,-33,14,-34,17,-32),
        (28,-25,29,-8,19,2),(26,13,25,33,14,41),
        (6,47,-15,48,-24,42),(-34,36,-34,14,-27,4))
    d.polygon(path,fill='#f7f5fc')
    shadow=curve((-29,32),(-21,47,11,47,21,29),(17,47,-13,50,-24,42),(-27,39,-29,35,-29,32))
    d.polygon(shadow,fill='#d8d6e4')
    d.line(path+[path[0]],fill=ink,width=round(2.7*S),joint='curve')
    for x,y,w,h in eyes:
        ellipse(d,x,y,w*.9,h*.94,ink)

def gaze_texture():
    # Back the two eye sockets with pale mask material so the eyes can be
    # animated independently of the tilt of the head.
    tex=np.asarray(rig.head).copy()
    yy,xx=np.indices(tex.shape[:2])
    outside=np.argmax(tex[:,:,3]>127,axis=1)[:,None]
    zone=(yy>=820)&(yy<1080)&(xx>=outside+30)&(xx<372)
    zone &= (tex[:,:,0]<237)
    # Keep the lower rim and antialiasing outside the socket boundaries.
    zone &= ((xx<135)&(yy<1058))|((xx>193)&(xx<367))
    v,u=np.where(zone)
    tex[v,u,:3]=tex[v,390+u%65,:3]
    return Image.fromarray(tex)
mask_up=gaze_texture()

def gaze_rig(frame,index,ex,ey,up):
    held=index>0
    # Eye centres are fixed in the native pivot system. The head trails the
    # gaze; the eyes turn less than the skull, preserving the upper sightline.
    angle=math.radians(20 if held else 13)
    c,s=math.cos(angle)*48/636,math.sin(angle)*48/636
    origin=(ex-(3.4 if held else 1.1),ey+(4.4 if held else 1.6))
    if not up:
        angle=math.radians(-13 if held else -4)
        c,s=math.cos(angle)*48/636,math.sin(angle)*48/636
        origin=(ex+(.7 if held else .4),ey-(3.2 if held else 1.7))
    tex=Image.new('RGBA',rig.SIZE)
    rig.bone(tex,mask_up,(283,957),origin,(c,s),(-s*.96,c*.96))
    pix=np.asarray(tex).copy()
    yy,xx=np.indices(pix.shape[:2],dtype=float)
    xx=xx/S-72; yy=yy/S-54
    sockets=[(ex,ey,11.7,18.6,13 if held else 9),
            (ex-17.5,ey-(4.1 if held else 3.3),9.4,16.7,12 if held else 8)]
    if not up:
        sockets=[(ex,ey,11.8 if held else 11.2,15.8 if held else 17.4,-11 if held else -4),
                 (ex-16.8,ey+(1.6 if held else .6),8.7,14.2 if held else 15.4,-10 if held else -4)]
    for cx,cy,w,h,tilt in sockets:
        ang=math.radians(tilt)
        u=(xx-cx)*math.cos(ang)+(yy-cy)*math.sin(ang)
        v=(yy-cy)*math.cos(ang)-(xx-cx)*math.sin(ang)
        inside=(abs(2*u/w)**2.35+abs(2*v/h)**2.35<=1)&(pix[:,:,3]>128)
        pix[inside,:3]=(31,27,26)
    frame.alpha_composite(Image.fromarray(pix))

def pose(k):
    name,i=k
    a,l,t,sprite=raw[k]
    eyes,_,_,_,bottom=marks(a,l,t)
    if name=='Idle':return rig.frames[k]
    ex,ey,*_=eyes[-1]
    turning=name=='Turn'
    frame=Image.new('RGBA',rig.SIZE)
    pen=ImageDraw.Draw(frame)
    rig.contour(pen,turn_legs[i] if turning else rig.stand,'#1b1718')
    if turning:
        nx,ny,hx,hy,slant=[(-3,43,-2,80,.01),(2,43,5,79,-.05)][i]
        angle=-10
    else:
        up=name=='LookUp'

        nx,ny=(1,39) if up else (-1,43)
        hx,hy,slant=3.5,79+[0,.1,.35,.5,.25,0][i],.05
    if turning and i==1:rig.back_grip(pen,16,54,5)
    if not turning:rig.back_grip(ImageDraw.Draw(frame),nx+19,ny+13,tilt=12*slant)
    rig.bone(frame,front_coat if turning else rig.carry_coat,(360,1160),(nx,ny),
        (.075,.075*slant),((hx-nx-2)/540,(hy-ny)/540))
    if turning and i==0:
        front(frame,eyes)
    elif not turning:
        gaze_rig(frame,i,ex,ey,up)
    else:
        angle=math.radians(angle)
        c,s=math.cos(angle)*48/636,math.sin(angle)*48/636
        rig.bone(frame,rig.head,(283,957),(ex,ey),(c,s),(-s,c))
    return frame

by_sprite={}
for name in ['Idle','LookDown','LookUp','Turn']:
    for i in range(len(clips[name]['frames'])):
        k=(name,i)
        by_sprite[raw[k][3]]=pose(k)
frames={k:by_sprite[v[3]] for k,v in raw.items()}
assert len(frames)==59 and len(by_sprite)==23
labels={'Idle':'待机','LookUp':'抬头','LookDown':'低头','Turn':'转身',
    'TurnToIdle':'转身回正','LookUpEnd':'抬头结束','LookDownEnd':'低头结束',
    'LookUpToIdle':'抬头回正','LookDownToIdle':'低头回正'}
def label(k):return f'{labels[k[0]]}  {k[1]:02}'
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def tile(img,size):
    img=rig.resolve(img)
    bg=Image.new('RGB',img.size,'#53637a')
    bg.paste(img,mask=img)
    return bg.resize(size,Image.Resampling.LANCZOS if img.width>size[0] else Image.Resampling.NEAREST)
def sheet(order,columns,file):
    w,h=430,273
    page=Image.new('RGB',(w*columns,h*((len(order)+columns-1)//columns)),'#192737')
    d=ImageDraw.Draw(page)
    for i,k in enumerate(order):
        x=i%columns*w;y=i//columns*h
        for j,im in enumerate((original(k),frames[k])):
            page.paste(tile(im,(210,233)),(x+4+212*j,y+34))
            d.text((x+66+298*j,y+7),['原版','灰泽满'][j],anchor='mt',font=font(15),fill='#f3f7fb')
        d.text((x+215,y+7),label(k),font=font(15),anchor='mt',fill='#93e6d1')
    page.save(OUT/file)
sheet([keys[1],keys[2],keys[3],keys[4],keys[5],keys[6]],2,'key.png')

def before(k):
    a,x,y,_=raw[k]
    ex,ey,*_=marks(a,x,y)[0][-1]
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),rig.stand,'#1b1718')
    rig.bone(im,rig.coat,(360,1160),(1,39),(.075,.075*.05),(.5/540,(79+.1*k[1]-39)/540))
    ang=math.radians(14 if k[1]==0 else 21)
    c,s=math.cos(ang)*48/636,math.sin(ang)*48/636
    rig.bone(im,rig.head,(283,957),(ex,ey),(c,s),(-s,c))
    return im
def gaze_sheet():
    sheet=Image.new('RGB',(966,586),'#1b2737')
    d=ImageDraw.Draw(sheet)
    for j,name in enumerate(['原版','调整前','调整后']):
        d.text((161+322*j,10),name,font=font(19),anchor='mt',fill='#a5ecdc' if j==2 else '#f0f3f9')
    for n,k in enumerate(keys[1:3]):
        for j,im in enumerate([original(k),before(k),frames[k]]):
            im=rig.resolve(im)
            m=im.width//144
            crop=im.crop(tuple(v*m for v in (36,41,115,108)))
            bg=Image.new('RGB',crop.size,'#53637a')
            bg.paste(crop,mask=crop)
            sheet.paste(bg.resize((316,268),Image.Resampling.NEAREST),(j*322+3,42+n*272))
    sheet.save(OUT/'up-eyes.png')
gaze_sheet()
for k in keys[1:3]:
    for im in [before(k),frames[k]]:
        print(k,marks(np.array(im.resize((144,160),Image.Resampling.LANCZOS)),-72,-54))

# Only show the eye band for the synchronized gaze check.
def eye_pair(k):
    row=Image.new('RGB',(732,188),'#192737')
    d=ImageDraw.Draw(row)
    for j,im in enumerate([original(k),frames[k]]):
        im=rig.resolve(im)
        unit=im.width//144
        crop=im.crop(tuple(v*unit for v in (40,57,100,81)))
        bg=Image.new('RGB',crop.size,'#53637a')
        bg.paste(crop,mask=crop)
        row.paste(bg.resize((360,144),Image.Resampling.NEAREST if unit==1 else Image.Resampling.LANCZOS),(4+j*364,40))
    for pos,txt in [(94,'原版'),(366,label(k)),(636,'灰泽满')]:
        d.text((pos,9),txt,font=font(17),anchor='mt',fill='#ebf1f9')
    return row
def playback(seq,fn,stem,speed):
    imgs=[fn(k) for k in seq]
    end=np.rint(np.cumsum([0]+[100*speed/clips[n]['fps'] for n,i in seq])).astype(int)
    times=(np.diff(end)*10).tolist()
    dest=OUT/(stem+'.gif')
    imgs[0].save(dest,save_all=True,append_images=imgs[1:],duration=times,loop=0,disposal=2,optimize=False)
    with Image.open(dest) as im:
        assert sum(f.info['duration'] for f in ImageSequence.Iterator(im))==sum(times)
        print(stem,len(seq),sum(times))
def seq_of(name):return [(name,i) for i in range(len(clips[name]['frames']))]
seq=seq_of('Idle')[:5]+seq_of('LookUp')+seq_of('LookUp')[1:]+seq_of('LookUpEnd')+seq_of('Idle')[1:4]
playback(seq,eye_pair,'up-sync',3)
playback(seq,lambda k:tile(frames[k],(288,320)),'up-motion',1)
assert frames['LookUpEnd',2] is frames['Idle',0]
assert frames['LookUpToIdle',1] is frames['Idle',0]
assert frames['LookUpEnd',0] is frames['LookUp',1]
assert frames['LookUpEnd',1] is frames['LookUp',0]


# An ordinary turn changes facing once. The idle holds are for inspection.
down=seq_of('Idle')[:5]+seq_of('LookDown')+seq_of('LookDown')[1:]+seq_of('LookDownEnd')+seq_of('Idle')[:4]
playback(down,eye_pair,'down-sync',3)
playback(down,lambda k:tile(frames[k],(288,320)),'down-motion',1)
for n,hold in [('TurnToIdle',2),('LookUpToIdle',1),('LookDownToIdle',1)]:
    assert all(frames[n,i+hold] is frames['Idle',i] for i in range(9))
assert all(frames['LookDownEnd',i] is frames['LookDown',1-i] for i in range(2))
def full(k):
    return tile(frames[k],(288,320))
def turn_preview(fn,stem,speed):
    half=seq_of('Turn')+seq_of('Idle')[:7]
    order=half+half
    imgs=[fn(k) for k in half]
    if fn==full:
        imgs=imgs+[im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in imgs]
    else:
        flipped=[]
        for im in imgs:
            other=im.copy()
            for x in (4,368):
                other.paste(im.crop((x,40,x+360,184)).transpose(Image.Transpose.FLIP_LEFT_RIGHT),(x,40))
            flipped.append(other)
        imgs+=flipped
    end=np.rint(np.cumsum([0]+[100*speed/clips[n]['fps'] for n,i in order])).astype(int)
    dest=OUT/(stem+'.gif')
    imgs[0].save(dest,save_all=True,append_images=imgs[1:],duration=(np.diff(end)*10).tolist(),loop=0,disposal=2,optimize=False)
    with Image.open(dest) as im:
        assert sum(f.info['duration'] for f in ImageSequence.Iterator(im))==10*end[-1]
turn_preview(full,'turn-motion',1)
turn_preview(eye_pair,'turn-sync',3)
