"""Map interactions and charm sprint, with the game's own pivots and frame order."""
import sys,math,csv
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
from native_v1 import read_clips
import motion_v1 as rig
import nail_v1 as nail
import walk_wall_v1 as ww
clips,raw=read_clips(Path(sys.argv[1]),[101,58,94,200,59,211])
out=rig.NATIVE/'map-sprint'
out.mkdir(exist_ok=True)
ink='#201b19'
# The map gait has an extra passing pose on the second step.
maplegs=[
 [(-12,56),(-12,74),(-9,82),(-5,84),(-2,82),(-3,78),(1,78),(4,84),(7,86.7),(9,85),(9,75),(11,58)],
 [(-11,57),(-12,75),(-10,83),(-9,87.6),(-6,87.7),(-3,81),(0,79),(7,85),(13,87.6),(14,84),(9,74),(10,56)],
 [(-13,56),(-11,77),(-10,83),(-8,86.6),(-5,86.6),(-4,79),(0,78),(4,82),(7,81),(6,75),(10,57)],
 ww.stride[6],
 [(-12,57),(-12,77),(-9,82),(-6,83),(-4,81),(-4,77),(0,78),(3,84),(7,85.7),(9,83),(8,74),(10,57)],
 [(-12,55),(-12,76),(-12,84),(-11,86.7),(-8,86.7),(-4,81),(0,77),(6,83),(11,86.7),(15,86.7),(13,82),(8,69),(10,55)],
 [(-13,55),(-13,74),(-12,81),(-10,86.7),(-7,86.7),(-4,79),(0,78),(7,82),(11,81),(9,77),(6,72),(10,56)],
 ww.stride[2]]
sprint=[
 [(-13,56),(-10,80),(-6,87),(-3,88.6),(-2,82),(-3,77),(2,77),(12,86),(17,88.6),(16,83),(8,71),(9,55)],
 [(-11,56),(-6,74),(-10,84),(-10,88.6),(-6,88.6),(2,81),(6,80),(12,83),(16,81),(12,76),(13,59)],
 [(-11,56),(-5,75),(0,82),(5,88.7),(9,88.7),(9,83),(13,76),(11,56)],
 [(-12,55),(-10,78),(-9,83),(-5,82),(0,78),(6,80),(13,88.6),(16,88),(15,81),(11,71),(8,54)],
 [(-12,53),(-13,76),(-9,79),(-3,79),(-5,74),(3,75),(16,81),(25,83.6),(25,80),(18,73),(10,62),(7,53)],
 [(-12,54),(-8,76),(-5,85),(-2,88.8),(2,88),(0,82),(-1,78),(8,81),(16,82),(16,79),(9,73),(10,55)],
 [(-11,56),(-5,76),(2,82),(8,88.7),(12,88.4),(11,83),(10,79),(15,74),(10,56)],
 [(-13,55),(-13,76),(-7,81),(-2,80),(-6,74),(0,75),(14,81),(25,84.6),(27,82),(19,74),(11,65),(8,54)],
 [(-12,54),(-8,76),(-5,85),(-3,88.7),(1,88.5),(0,82),(-2,79),(6,81),(13,83),(14,80),(9,75),(9,55)],
 [(-11,55),(-6,75),(1,82),(6,87.7),(11,87.6),(10,82),(9,78),(13,73),(8,56)]]
from map_paper_v1 import paper
def draw(k):
    name,i=k
    a,x,y,sprite=raw[k]
    eyes,_,bottom=nail.marks(a,x,y)
    ex,ey=eyes[-1]
    im=Image.new('RGBA',rig.SIZE);d=ImageDraw.Draw(im)
    if name=='Sprint':
        rig.contour(d,sprint[i],ink)
        nx,ny=ex+6,ey+10
        hx,hy,roll=[(1,76,-12),(4,78,-9),(6,76,-8),(6,75,-9),
                    (5,73,-9),(4,76,-9),(5,74,-9),(6,72,-9),(4,76,-9),(5,74,-9)][i]
        rig.carry(im,(nx,ny),(.081,-.025),((hx-nx-2)/540,(hy-ny)/540),(14,ny+12,9))
        angle=math.radians(roll)
        c,s=math.cos(angle)*48/636,math.sin(angle)*48/636
        rig.bone(im,rig.head,(283,957),(ex,ey),(c,s),(-s,c))
    else:
        turning=name=='Map Turn'
        walking=name=='Map Walk'
        phase=int(sprite[-1]) if not (turning or walking) else 3
        shape=maplegs[i] if walking else rig.stand
        if turning:shape=[(-12,56),(-12,76),(-8,87),(-4,88.6),(-1,82),(1,78),(5,85),(9,86),(11,77),(11,56)]
        rig.contour(d,shape,ink)
        hx=[-2,2,-1,-2,-2,2,-1,-2][i] if walking else 2
        breath=[0,0,0,.25,.5,.85,.5,.15,0][phase]
        ny=ey+10+breath;nx=ex+6
        hy=77+(ey-33)*.45+breath
        if turning:
            nx=0
            rig.back_grip(d,(-13 if i else 13),54,4,(-1 if i else 1))
            rig.bone(im,rig.carry_coat,(360,1160),(nx,ny),(.073,.002),((hx-nx-2)/540,(hy-ny)/540))
        else:
            rig.carry(im,(nx,ny),(.074,.004),((hx-nx-2)/540,(hy-ny)/540),(nx+20,ny+11,0))
        if turning:
            pose=[(-5,24,-10,.98,[(-20,36.2,4.7,7),(1.6,33.4,6.3,7.5)],'back'),
                  (2,24,6,1,[(-5.7,34.8,6,8),(17,37,4.7,7)],'back')][i]
            if i:
                # Face and tie rotate together around the skull at the turn.
                cx,cy,angle,spread,sockets,view=pose
                layer=Image.new('RGBA',rig.SIZE)
                nail.draw_head(layer,(-cx,cy,-angle,spread,[(-x,y,w,h) for x,y,w,h in sockets],view),0)
                im.alpha_composite(layer.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
            else:
                nail.draw_head(im,pose,0)
        else:
            # Roll the skull down; set the pupils independently of the horns.
            roll=-7 if phase==0 else -14
            nail.draw_head(im,(ex+5,ey-10,roll,.78,[(ex-18,ey+2,3.3,7),(ex,ey,5.6,8)],'side'),0)
        if phase:
            flip=-1 if turning and i else 1
            cx=(9 if i else -5) if turning else ex-1
            paper(d,cx,ey+25+breath,.58 if phase==1 else 1,flip)
    return rig.resolve(im)
by_sprite={}
frames={}
for k,v in raw.items():
    if v[3] not in by_sprite:by_sprite[v[3]]=draw(k)
    frames[k]=by_sprite[v[3]]
def keys(n):return [(n,i) for i in range(len(clips[n]['frames']))]
def tile(k,src):
    t=Image.new('RGB',(144,160),'#53637a')
    if src:
        a,x,y,_=raw[k];pic=Image.fromarray(a);t.paste(pic,(72+x,54+y),pic)
    else:t.paste(frames[k],mask=frames[k])
    return t
for title,seq in [('map',keys('Map Open')+keys('Map Idle')+keys('Map Walk')+keys('Map Turn')+keys('Map Away')),('sprint',keys('Sprint'))]:
    width=6 if title=='map' else 5
    page=Image.new('RGB',(144*width,344*math.ceil(len(seq)/width)),'#192737')
    for j,k in enumerate(seq):
        x=j%width*144;y=j//width*344
        ImageDraw.Draw(page).text((x+6,y+2),k[0]+' '+str(k[1]),font=nail.font(13),fill='white')
        for r in range(2):page.paste(tile(k,r==0),(x,y+22+160*r))
    page.save(out/(title+'.png'))
def gif(title,seq,detail):
    frames_out=[];ms=[];elapsed=0
    for k,flip in seq:
        elapsed+=(3 if detail else 1)/clips[k[0]]['fps']
        ms.append(round(100*elapsed)*10-sum(ms))
        if detail:
            im=Image.new('RGB',(720,192),'#192737')
            for j in range(2):
                p=tile(k,j==0).crop((12,102,132,152)).resize((360,150),Image.Resampling.NEAREST)
                if flip:p=p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                im.paste(p,(360*j,40))
                ImageDraw.Draw(im).text((180+j*360,8),['原版','灰泽满'][j],anchor='mt',font=nail.font(16),fill='white')
        else:
            im=tile(k,False).resize((288,320),Image.Resampling.NEAREST)
            if flip:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        frames_out.append(im)
    path=out/(title+('-sync' if detail else '')+'.gif')
    frames_out[0].save(path,save_all=True,append_images=frames_out[1:],duration=ms,disposal=2,loop=0)
    with Image.open(path) as f:assert sum(x.info['duration'] for x in ImageSequence.Iterator(f))==sum(ms)
mapseq=[(k,False) for k in keys('Map Open')+keys('Map Idle')+keys('Map Walk')*2+keys('Map Turn')]+[(k,True) for k in keys('Map Walk')+keys('Map Away')]
fast=[(k,False) for k in keys('Sprint')+keys('Sprint')[4:]*3]
for detail in (True,False):
    gif('map',mapseq,detail);gif('sprint',fast,detail)
with (out/'audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['clip','frame','source','native_bottom','new_bottom','eye_error'])
    for k,im in frames.items():
        a,x,y,sprite=raw[k];eyes,_,b=nail.marks(a,x,y)
        ours,_,h=nail.marks(np.array(im),-72,-54)
        err=max(min((math.dist(e,o) for o in ours),default=99) for e in eyes)
        assert np.array(im)[[0,-1],:,3].max()<128 and np.array(im)[:,[0,-1],3].max()<128
        w.writerow([*k,sprite,b,h,round(err,2)])
        if err>1.6 or abs(b-h)>1:print('check',k,eyes,ours,b,h)

