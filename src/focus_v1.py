"""Focus: use the source sprite identities across charge, heal and cancel."""
from pathlib import Path
import sys,csv,math
import numpy as np
from PIL import Image,ImageDraw,ImageSequence
from native_v1 import read_clips
import motion_v1 as rig
import nail_v1 as nail
clips,raw=read_clips(Path(sys.argv[1]),[49,50,51,53,0])
out=rig.NATIVE/'focus'
out.mkdir(exist_ok=True)
# Head roll, curl angle, depth of collar, waist bounds, hem bounds, height,
# right edge lift, and grip angle. The in-place hold keeps both soles still.
poses=[
 (-4,0,43,-13,16,-12,21,78,-3,0),
 (-9,-3,46,-14,15,-12,20,79,-2,-3),
 (-12,-7,50,-15,16,-12,24,78,-1,-6),
 (-12,-10,50,-14,16,-11,23,77,1,-6),
 (-12,-5,50,-15,15,-14,22,78,2,-6),
 (-12,-3,50,-16,16,-15,21,79,0,-6),
 (-12,-5,50,-15,17,-13,23,78,-2,-6),
 (-19,-55,52,-13,18,-8,24,77,6,-2),
 (-18,-61,51,-13,18,-8,25,77,7,-1),
 (-15,-40,49,-14,18,-10,26,77,5,1),
 (-12,-19,47,-15,18,-13,26,77,4,-4),
 (-12,1,49,-16,16,-15,20,80,-2,-6)]
start=[(-10,63),(-8,77),(-5,85),(-2,86.8),(0,86),(0,80),(4,79),(7,85),(11,86.7),(12,81),(10,60)]
brace=[(-11,63),(-11,78),(-7,85),(-4,87.7),(-2,86),(-2,80),(4,78),(8,85),(12,87.7),(14,86),(13,78),(10,60)]
hold=[(-11,61),(-12,78),(-10,83),(-5,86.7),(-2,86.6),(-3,80),(2,77),(8,80),(14,86.6),(19,86.7),(17,81),(12,68),(9,59)]
burst=[(-6,61),(-4,73),(-8,80),(-7,84),(-4,87),(-2,86),(-3,81),(1,78),(7,80),(14,86.6),(18,86.7),(16,81),(15,71),(10,59)]
def draw(k):
    a,x,y,sprite=raw[k]
    j=int(sprite[-4:])
    ex,ey=nail.marks(a,x,y)[0][-1]
    roll,lag,ny,wl,wr,l,r,b,lift,tilt=poses[j]
    nx=ex+6
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    shape=start if j==0 else brace if j==1 else hold
    if j>=7:
        shape=[(u,v+((1.65 if j==11 else .7) if j>7 and v>84 else 0)) for u,v in burst]
    rig.contour(d,shape,nail.ink)
    nail.draw_coat(im,'back',ny,-.04,(nx,wl,wr,b,lift),(l,r))
    # The waist mask must never erase the grip. The tie belongs to the
    # temple, the nail to the shoulder, independent of the head roll.
    back=Image.new('RGBA',rig.SIZE)
    rig.back_grip(ImageDraw.Draw(back),[18,16,16,16,16,16,16,19,19,19,17,16][j],
                  [54,55,56,56,56,56,56,57,56,55,54,55][j],tilt)
    back.alpha_composite(im)
    head=(ex+5,ey-6,roll,.76,[(ex,ey,5.9,8.5),(ex-18,ey+2,3,7.3)],'side')
    nail.draw_head(back,head,lag)
    return rig.resolve(back)
frames={};cache={}
for k,(_,_,_,sprite) in raw.items():
    if k[0]=='Idle':continue
    if sprite not in cache:cache[sprite]=draw(k)
    frames[k]=cache[sprite]
assert len(frames)==26 and len(cache)==12
for j in range(5):
    assert frames['Focus Get',j+6] is frames['Focus',j+2]
    assert frames['Focus Get Once',j] is frames['Focus Get',j+1]
for j in range(3):assert frames['Focus End',j] is frames['Focus',2-j]
def keys(n):return [(n,i) for i in range(len(clips[n]['frames']))]
def tile(k,src):
    t=Image.new('RGB',(144,160),'#53637a')
    if src:
        a,x,y,_=raw[k];pic=Image.fromarray(a);t.paste(pic,(72+x,54+y),pic)
    else:
        pic=frames[k] if k in frames else rig.resolve(rig.frames[k])
        t.paste(pic,mask=pic)
    return t
page=Image.new('RGB',(864,3*346),'#182737')
seq=keys('Focus')+keys('Focus Get Once')+keys('Focus End')+keys('Idle')[:1]
for j,k in enumerate(seq):
    x=j%6*144;y=j//6*346
    ImageDraw.Draw(page).text((x+8,y+3),k[0]+' %02d'%k[1],font=nail.font(12),fill='white')
    for row in range(2):page.paste(tile(k,row==0),(x,y+24+160*row))
page.save(out/'poses.png')
with (out/'checks.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['clip','frame','sprite','source_bottom','new_bottom','eye_delta'])
    for k,im in frames.items():
        a,x,y,sprite=raw[k]
        eyes,_,b=nail.marks(a,x,y)
        ours,_,h=nail.marks(np.array(im),-72,-54)
        error=min([math.dist(eyes[-1],e) for e in ours] or [99])
        w.writerow([*k,sprite,b,h,round(error,2)])
        if abs(h-b)>1 or error>1.5:print('check',k,b,h,error)
        assert np.array(im)[[0,-1],:,3].max()<128 and np.array(im)[:,[0,-1],3].max()<128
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
idle=keys('Idle')[:4]
charge=keys('Focus')+keys('Focus')[2:]
movie('once',idle+charge+keys('Focus Get Once')+idle)
movie('repeat',idle+charge+keys('Focus Get')+keys('Focus')[2:]+keys('Focus Get Once')+idle)
movie('cancel',idle+keys('Focus')+keys('Focus End')+idle)

