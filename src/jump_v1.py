"""Character-only jump study, calibrated in native pivot space."""
from pathlib import Path
import argparse, csv, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageSequence
from scipy import ndimage as nd
import motion_v1 as rig
from native_v1 import read_clips

OUT=rig.NATIVE/'jump'
OUT.mkdir(parents=True,exist_ok=True)
# One continuous lower silhouette per pose. The first foot folds up as
# the other pushes off, then the leading leg extends before contact.
air=[
 [(-16,53),(-14,73),(-10,81),(-3,86),(-1,84),(-3,77),(0,76),(9,86),(14,89),(16,88),(13,79),(8,63),(1,53)],
 [(-15,53),(-14,74),(-10,80),(-5,81),(-6,76),(-2,74),(2,80),(7,90),(10,89),(12,80),(10,68),(1,54)],
 [(-15,49),(-18,66),(-16,74),(-11,78),(-9,76),(-9,71),(-4,71),(-2,79),(4,88),(7,87),(6,77),(7,63),(2,49)],
 [(-13,47),(-18,64),(-16,71),(-11,76),(-10,72),(-9,69),(-4,69),(-2,78),(4,85),(7,84),(6,75),(9,61),(5,48)],
 [(-14,46),(-19,65),(-17,71),(-13,73),(-11,69),(-8,68),(-5,69),(-2,80),(1,84),(4,83),(5,73),(9,60),(4,47)],
 [(-13,46),(-19,64),(-18,72),(-13,75),(-12,70),(-9,67),(-6,68),(-2,77),(2,82),(5,81),(5,74),(9,62),(3,46)],
 [(-13,46),(-20,65),(-18,74),(-14,78),(-12,76),(-11,69),(-8,67),(-5,69),(-2,77),(1,80),(4,79),(5,72),(8,60),(3,46)],
 [(-11,48),(-16,65),(-19,72),(-18,78),(-15,81),(-13,79),(-10,72),(-7,71),(-4,76),(0,82),(2,81),(3,75),(7,66),(5,48)],
 [(-10,49),(-12,65),(-18,73),(-18,81),(-15,84),(-12,82),(-10,75),(-7,74),(-5,80),(-2,83),(0,82),(2,74),(9,62),(5,50)],
 [(-11,49),(-13,67),(-17,80),(-15,88),(-13,89),(-10,83),(-8,80),(-6,80),(-3,84),(0,82),(1,77),(8,66),(4,49)],
 [(-10,50),(-13,67),(-16,80),(-15,87),(-13,88),(-10,84),(-8,80),(-6,80),(-3,83),(0,81),(2,75),(8,65),(4,50)],
 [(-11,49),(-13,68),(-17,80),(-15,88),(-13,89),(-10,83),(-8,78),(-6,78),(-3,84),(0,82),(1,77),(8,65),(4,49)]]
land=[
 [(-14,60),(-10,70),(-12,79),(-9,84),(-3,87),(-1,86),(-4,78),(-1,76),(1,82),(6,87),(10,87),(9,81),(12,70),(2,58)],
 [(-17,62),(-16,74),(-11,83),(-5,87),(0,87),(-3,82),(0,80),(5,86),(10,87),(11,85),(9,80),(12,68),(0,60)],
 [(-12,55),(-10,73),(-5,83),(-2,87),(0,87),(1,80),(3,79),(6,85),(8,87),(11,85),(13,74),(9,56)]]
# Head roll, waist centre, skirt hem, lateral slope, width, collar offset.
poses=[(-15,1,76,-.09,.081,11),(-10,0,74,-.13,.082,12),
       (-6,-3,70,-.17,.083,13),(1,-3,67,-.18,.083,13),
       (-2,-4,65,-.19,.082,14),(-5,-5,64,-.20,.080,14),
       (-7,-6,63,-.17,.079,14),(-7,-6,65,-.12,.079,14),
       (-10,-5,68,-.09,.078,14),(-10,-5,72,-.05,.076,14),
       (-10,-5,71,-.08,.077,14),(-10,-5,72,-.06,.076,14)]
touch=[(-3,-1,75,-.14,.085,9),(-4,-1,81,-.11,.093,7),(-3,0,80,.08,.080,14)]

def render(k,row):
    name,i=k
    if name=='Fall': i+=6
    outline=(land if name=='Land' else air)[i]
    angle,hx,hy,slope,width,offset=(touch if name=='Land' else poses)[i]
    x,y=float(row['eye_x']),float(row['eye_y'])
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),outline,'#1b1718')
    neck=(x+5,y+offset)
    gx=neck[0]+19+(hx-neck[0])*.38
    gy=neck[1]+min(13,(hy-neck[1])*.45)
    rig.carry(im,neck,(width,slope*width),((hx-neck[0]-2)/540,(hy-neck[1])/540),
              (gx,gy,6+22*slope))
    a=math.radians(angle)
    c,s=math.cos(a)*48/636,math.sin(a)*48/636
    rig.bone(im,rig.head,(283,957),(x,y),(c,s),(-s,c))
    return im

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('game_data',type=Path)
    clips,raw=read_clips(parser.parse_args().game_data,[2,60,10])
    rows={(r['clip'],int(r['frame'])):r for r in csv.DictReader(
        (rig.ROOT/'docs/v1.0/landmarks.csv').read_text(encoding='utf-8-sig').splitlines())}
    assert len(raw)==21
    frames={}
    qa=[]
    for k,(a,x,y,sprite) in raw.items():
        r=rows[k]
        assert sprite==r['sprite']
        frame=render(k,r)
        frames[k]=frame
        pixels=np.asarray(frame)
        solid=pixels[:,:,3]>127
        bright=(pixels[:,:,0]>150)&solid
        lab,_=nd.label(bright)
        face=lab==np.bincount(lab.ravel())[1:].argmax()+1
        holes,_=nd.label(nd.binary_fill_holes(face)&~face)
        v,u=nd.center_of_mass(holes==np.bincount(holes.ravel())[1:].argmax()+1)
        errors=[u/rig.S-72-float(r['eye_x']),v/rig.S-54-float(r['eye_y']),
                np.where(solid)[0].max()/rig.S-54-float(r['bottom_y'])]
        qa.append([*k,sprite,*[round(float(t),3) for t in errors]])
        assert not any(solid[0]) and not any(solid[-1])
        assert max(map(abs,errors))<1,(k,errors)
    for i in range(6):
        assert frames['Fall',i].tobytes()==frames['Airborne',i+6].tobytes()
    with (OUT/'checks.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows([['clip','frame','sprite','eye_dx','eye_dy','bottom_dy'],*qa])
    print('max error',np.abs(np.array([r[-3:] for r in qa])).max(axis=0))

    def pair(k):
        a,x,y,_=raw[k]
        left=Image.new('RGB',(144,160),'#53637a')
        tile=Image.fromarray(a)
        left.paste(tile,(72+x,54+y),tile)
        right=Image.new('RGB',(144,160),'#53637a')
        tile=rig.resolve(frames[k])
        right.paste(tile,mask=tile)
        return left,right
    def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
    def label(k):
        return {'Airborne':'腾空','Fall':'下落','Land':'落地'}[k[0]]+f'  {k[1]:02}'
    def sheet(keys,file):
        page=Image.new('RGB',(3*376,240*((len(keys)+2)//3)),'#1b2737')
        pen=ImageDraw.Draw(page)
        for idx,k in enumerate(keys):
            x=idx%3*376;y=idx//3*240
            for j,tile in enumerate(pair(k)):
                px=x+3+186*j
                page.paste(tile.resize((184,204),Image.Resampling.NEAREST),(px,y+32))
                pen.text((px+92,y+7),['原版','灰泽满'][j],anchor='mt',font=font(14),fill='#eef3fb')
            pen.text((x+188,y+7),label(k),anchor='mt',font=font(15),fill='#a3ebd4')
        page.save(OUT/file)
    A=[('Airborne',i) for i in range(12)]
    F=[('Fall',i) for i in range(6)]
    L=[('Land',i) for i in range(3)]
    sheet(A+F+L,'all.png')
    sheet([A[0],A[3],A[6],A[8],A[9],A[11],*L],'key.png')
    def detail(k):
        im=Image.new('RGB',(800,334),'#1b2737')
        p=ImageDraw.Draw(im)
        for j,tile in enumerate(pair(k)):
            x=4+398*j
            im.paste(tile.crop((33,98,111,154)).resize((390,280),Image.Resampling.NEAREST),(x,45))
            p.text((x+12,10),['原版','灰泽满'][j],font=font(18),fill='#eff5fc')
        p.text((400,10),label(k),font=font(18),anchor='mt',fill='#a3ebd4')
        return im
    def write(name,imgs,seconds):
        ticks=np.rint(np.cumsum([0]+seconds)*100).astype(int)
        delays=(np.diff(ticks)*10).tolist()
        dest=OUT/(name+'.gif')
        imgs[0].save(dest,save_all=True,append_images=imgs[1:],duration=delays,loop=0,disposal=2,optimize=False)
        with Image.open(dest) as check:
            assert sum(f.info['duration'] for f in ImageSequence.Iterator(check))==sum(delays)
            print(name,sum(delays))
    for name,seq in [('jump',A+L),('fall',F+F[3:]+L)]:
        times=[1/clips[k[0]]['fps'] for k in seq]
        for speed in (1,3):
            write(name+'-compare'+str(speed),[detail(k) for k in seq],[speed*t for t in times])
        # A demonstration arc only. Clip order and per-frame times come from the library.
        imgs=[]
        for i,k in enumerate([None]+seq+[None]):
            im=Image.new('RGB',(384,544),'#53637a')
            d=ImageDraw.Draw(im)
            d.line((32,496,352,496),fill='#92a4bc',width=2)
            pos=0
            if k and k[0]!='Land':
                t=(i-1)/(len(seq)-3)
                pos=round(172*(4*t*(1-t) if name=='jump' else 1-t*t))
            frame=frames[k] if k else rig.frames['Idle',0]
            tile=rig.resolve(frame).resize((288,320),Image.Resampling.NEAREST)
            im.paste(tile,(48,210-pos),tile)
            imgs.append(im)
        if name=='jump': write('jump-motion',imgs,[.35]+times+[.25])

