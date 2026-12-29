"""Ordinary walk and wall attack. Coordinates are local game pixels."""
from pathlib import Path
import sys, csv
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from native_v1 import read_clips
import motion_v1 as rig
import nail_v1 as nail
import wall_v1 as wall
clips,raw=read_clips(Path(sys.argv[1]),[55,124,83])
out=rig.NATIVE/'walk-wall'
out.mkdir(exist_ok=True)
stride=[
 [(-11,58),(-11,74),(-14,83),(-13,86.7),(-10,86.6),(-4,80),(0,77),(5,82),(10,86.7),(14,86.6),(12,81),(8,70),(9,56)],
 [(-12,56),(-13,72),(-10,81),(-8,87.4),(-5,87.5),(-3,84),(-4,78),(0,78),(6,81),(11,80),(8,76),(4,70),(8,57)],
 [(-10,56),(-10,73),(-6,80),(-1,87.6),(2,87.8),(4,84),(3,77),(8,71),(8,57)],
 [(-12,56),(-11,74),(-11,80),(-7,84),(-4,83),(-5,79),(-2,77),(2,83),(6,86.8),(9,86.5),(8,80),(6,70),(9,57)],
 [(-12,55),(-11,74),(-15,83),(-14,87.7),(-11,87.6),(-5,81),(0,77),(6,83),(11,87.6),(15,87.7),(13,82),(7,69),(9,55)],
 [(-12,57),(-13,74),(-11,84),(-10,87.8),(-7,87.7),(-5,84),(-4,77),(0,79),(7,83),(11,83),(10,79),(6,71),(9,56)],
 [(-11,56),(-9,74),(-6,80),(-1,87.4),(2,87.4),(4,83),(3,77),(8,71),(8,56)]]
def walk(i):
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),stride[i],'#1b1718')
    ey=[25.7,27.7,26.7,24.7,25.7,27.7,26.7][i]
    x,b,tilt=[(2,77,.045),(-1,78,.09),(-2,78,.08),(-2,76,.12),
              (2,77,.04),(-1,78,.07),(-2,78,.085)][i]
    rig.back_grip(ImageDraw.Draw(im),16.6,ey+27,tilt=12*tilt)
    rig.bone(im,rig.carry_coat,(360,1160),(-2.4,ey+14),(.073,.073*tilt),((x+.4)/540,(b-ey-14)/540))
    scale=48/636
    rig.bone(im,rig.head,(283,957),(-7.4,ey),(scale,0),(0,scale))
    return rig.resolve(im)

# Wall is to screen left in raw local space. The attack turns out to the
# right. The descending point on frames 1 and 2 is the nail, not a foot.
feet=[
 [(-12,55),(-12,69),(-8,75),(-3,77),(-10,81),(-13,85.6),(-8,85.8),(0,82),(4,78),(10,80),(14,76),(11,57)],
 [(-14,50),(-17,70),(-16,76),(-12,79),(-5,80),(-1,78),(1,74),(8,72),(13,78),(19,79),(17,74),(10,56)],
 [(-13,53),(-13,70),(-7,74),(-5,76),(-11,80),(-11,82),(-5,82),(1,79),(4,74),(13,69),(12,55)],
 [(-14,56),(-15,70),(-12,75),(-9,75),(-7,72),(-5,75),(-11,83),(-10,84.8),(-4,84),(2,79),(7,73),(13,58)],
 [(-13,55),(-14,69),(-12,74),(-9,74),(-7,72),(-5,76),(-12,84),(-11,85.8),(-5,85),(1,80),(8,74),(12,57)]]
heads=[(1,15,5,1.12,[(-7,15.6,7,8),(18.6,17.5,4.8,7.8)],'back'),
       (15,22,14,.4,[(29.7,31.5,3.5,8.2)],'side'),
       (10,21,9,.86,[(9.8,27.2,6.4,8),(30,30,3.6,7)],'back'),
       (5,20,7,.95,[(5.3,26.4,6.6,8),(27,29,4,7.4)],'back'),
       (9,19,6,1.04,[(-.2,26.3,6.4,8),(25,29.2,4.1,7.5)],'back')]
blades=[None,(3,55,-22,92,1),(0,53,-28,87,1),(-2,41,-43,67,0),(-7,42,-26,34,2)]
def strike(i):
    im=Image.new('RGBA',rig.SIZE)
    rig.contour(ImageDraw.Draw(im),feet[i],nail.ink)
    shape,edge=[((3,-14,18,74,2),(-10,16)),
                ((7,-15,17,74,-3),(-16,21)),
                ((4,-15,15,72,3),(-11,23)),
                ((2,-14,15,72,1),(-12,21)),
                ((3,-14,17,73,2),(-11,19))][i]
    shape,edge=[((3,-14,18,74,2),(-10,16)),
                ((7,-15,17,74,-3),(-16,21)),
                ((4,-15,15,72,3),(-11,23)),
                ((2,-14,15,72,1),(-12,21)),
                ((3,-14,17,73,2),(-11,19))][i]
    if blades[i] and blades[i][-1]==2:
        rig.back_grip(ImageDraw.Draw(im),-16,49,3,-1)
    nail.draw_coat(im,'side' if i==1 else 'back',35 if i==0 else 39,.04,shape,edge)
    cx,cy,roll,spread,eyes,view=heads[i]
    layer=Image.new('RGBA',rig.SIZE)
    nail.draw_head(layer,(-cx,cy,-roll,spread,[(-x,y,w,h) for x,y,w,h in eyes],view),[0,-22,-15,-7,0][i])
    im.alpha_composite(layer.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    dst=Image.new('RGBA',(192*rig.S,160*rig.S))
    w=blades[i]
    if w and w[-1]==2:
        back=Image.new('RGBA',rig.SIZE)
        rig.back_grip(ImageDraw.Draw(back),-16,50,5,-1)
        dst.alpha_composite(back,(24*rig.S,0))
    if w and w[-1]==0:nail.nail(dst,w)
    dst.alpha_composite(im,(24*rig.S,0))
    if w and w[-1]==1:nail.nail(dst,w)
    return dst.convert('RGBa').resize((192,160),Image.Resampling.LANCZOS).convert('RGBA')
frames={('Walk',i):walk(i) for i in range(7)}
unique=[strike(i) for i in range(5)]
frames.update({('Wall Slash',i):unique[j] for i,j in enumerate([0,1,2,3,3,4,4])})
frames.update({k:v for k,v in wall.frames.items() if k[0]=='Wall Slide'})
def tile(k,src):
    im=Image.new('RGB',(192,160),'#53637a')
    if src:
        a,x,y,_=raw[k]
        t=Image.fromarray(a);im.paste(t,(96+x,54+y),t)
    else:
        t=frames[k];im.paste(t,((192-t.width)//2,0),t)
    return im
def gif(title,seq,detail=False):
    images=[]; times=[]; seconds=0
    for k in seq:
        if detail:
            im=Image.new('RGB',(720,183),'#182737')
            for col,src in enumerate([True,False]):
                im.paste(tile(k,src).crop((36,103,156,151)).resize((360,144),Image.Resampling.NEAREST),(360*col,36))
            d=ImageDraw.Draw(im)
            d.text((180,5),'原版',font=nail.font(16),anchor='mt',fill='white')
            d.text((540,5),'灰泽满',font=nail.font(16),anchor='mt',fill='white')
            d.line((0,153,719,153),fill='#8fb5c0')
        else:im=tile(k,False).resize((384,320),Image.Resampling.NEAREST)
        images.append(im)
        seconds+=(3 if detail else 1)/clips[k[0]]['fps']
        times.append(round(seconds*100)*10-sum(times))
    file=out/(title+'.gif')
    images[0].save(file,save_all=True,append_images=images[1:],duration=times,loop=0,disposal=2)
    with Image.open(file) as f:assert sum(t.info['duration'] for t in ImageSequence.Iterator(f))==sum(times)
with (out/'audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['clip','frame','sprite','source_base','new_base','eye_delta'])
    for k,im in frames.items():
        a,x,y,sprite=raw[k];pixels=np.array(im)
        eyes,_,b=nail.marks(a,x,y)
        ours,_,h=nail.marks(pixels,-im.width//2,-54)
        err=max([min([np.linalg.norm(np.subtract(e,t)) for t in ours] or [99]) for e in eyes] or [0])
        assert not (pixels[[0,-1],:,3]>127).any() and not (pixels[:,[0,-1],3]>127).any()
        w.writerow([*k,sprite,b,h,round(err,2)])
        print(k,b,h,round(err,2))
for name,title in [('Walk','walk'),('Wall Slash','wall-slash')]:
    seq=[(name,i) for i in range(7)]
    page=Image.new('RGB',(7*152,342),'#192737')
    for i,k in enumerate(seq):
        for j in range(2):page.paste(tile(k,j==0).crop((20,0,172,160)),(152*i,22+j*160))
        ImageDraw.Draw(page).text((76+152*i,1),f'{name} {i:02}',font=nail.font(13),anchor='mt',fill='white')
    page.save(out/(title+'.png'))
    if name=='Wall Slash':seq=[('Wall Slide',i) for i in range(4)]+seq+[('Wall Slide',i) for i in range(4)]
    gif(title,seq);gif(title+'-sync',seq,True)

