from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import argparse, csv
parser=argparse.ArgumentParser()
parser.add_argument('game_data',type=Path)
game=parser.parse_args().game_data
from native_v1 import read_clips
clips,native=read_clips(game,[0,4,48])
import motion_v1 as hz
assert set(native)==set(hz.frames)
for row in hz.data:
    assert native[row['clip'],int(row['frame'])][3]==row['sprite']
out=hz.OUT
def font(n):
    return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def pair(k):
    a,x,y,_=native[k]
    left=Image.new('RGB',(144,160),'#53637a')
    src=Image.fromarray(a)
    left.paste(src,(72+x,54+y),src)
    right=Image.new('RGB',(144,160),'#53637a')
    im=hz.resolve(hz.frames[k])
    right.paste(im,mask=im)
    return left,right
def label(k):
    return {'Idle':'待机','Run':'跑动','Run To Idle':'收步'}[k[0]]+f'  {k[1]:02}'
def sheet(keys,cols,filename):
    w,h=440,278
    page=Image.new('RGB',(cols*w,((len(keys)+cols-1)//cols)*h),'#1b2737')
    pen=ImageDraw.Draw(page)
    for i,k in enumerate(keys):
        x,y=(i%cols)*w,(i//cols)*h
        pen.text((x+14,y+5),'原版',font=font(15),fill='#e4edfa')
        pen.text((x+w//2,y+5),label(k),font=font(15),anchor='mt',fill='#aae6db')
        pen.text((x+w-14,y+5),'灰泽满',font=font(15),anchor='rt',fill='#e4edfa')
        for j,tile in enumerate(pair(k)):
            px=x+4+j*217
            page.paste(tile.resize((216,240),Image.Resampling.NEAREST),(px,y+31))
            pen.line((px,y+246,px+215,y+246),fill='#91a6b9')
    page.save(out/filename)
sheet([('Idle',0),('Run',1),('Run',2),('Run',3),('Run',6),('Run',8),('Run To Idle',0),('Run To Idle',2)],2,'ground-audit.png')
sheet(list(native),4,'ground-all.png')

# Diagnostic crop of the hem and feet only. Use source clip timing.
def detail(k):
    im=Image.new('RGB',(800,334),'#1b2737')
    pen=ImageDraw.Draw(im)
    for j,tile in enumerate(pair(k)):
        x=4+j*398
        part=tile.crop((35,98,113,154)).resize((390,280),Image.Resampling.NEAREST)
        im.paste(part,(x,45))
        pen.line((x,270,x+389,270),fill='#96adbd')
        pen.text((x+10,9),['原版  /  原始帧','灰泽满  /  第三版'][j],font=font(18),fill='#e5ecf5')
    pen.text((400,10),label(k),font=font(18),anchor='mt',fill='#9ce8d5')
    return im
from PIL import ImageSequence
for speed in (1,3):
    imgs=[detail(k) for k in hz.seq]
    elapsed=0; durations=[]
    fps={name:clip['fps'] for name,clip in clips.items()}
    for k in hz.seq:
        end=elapsed+100*speed/fps[k[0]]
        durations.append(10*(round(end)-round(elapsed)))
        elapsed=end
    dest=out/f'feet-{speed}x.gif'
    imgs[0].save(dest,save_all=True,append_images=imgs[1:],duration=durations,disposal=2,loop=0,optimize=False)
    with Image.open(dest) as check:
        assert sum(f.info['duration'] for f in ImageSequence.Iterator(check))==sum(durations)
        print(dest.name, sum(durations),check.n_frames)


