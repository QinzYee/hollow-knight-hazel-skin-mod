"""Offline pixel-density proofs, fixed anchor and original clip fps."""
from pathlib import Path
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageSequence
import numpy as np
import motion_v1 as rig
from native_v1 import read_clips
parser=argparse.ArgumentParser()
parser.add_argument('game_data',type=Path)
clips,raw=read_clips(parser.parse_args().game_data,[0,4,48])
out=rig.ROOT/'result_show/1.0/pixel-study'
out.mkdir(exist_ok=True,parents=True)
bg='#53637a'
dark='#182435'
base=(144,160)
def native(key):
    a,x,y,_=raw[key]
    im=Image.new('RGBA',base)
    im.alpha_composite(Image.fromarray(a),(72+x,54+y))
    return im
def render(key,mode,scale):
    # Logical frame boundaries are fixed for every pose, including padding.
    # Resolve premultiplied coverage before scaling to display resolution.
    im=rig.frames[key]
    if mode==0:im=native(key)
    if mode>=2:
        res={2:(144,160),3:(108,120)}[mode]
        im=im.convert('RGBa').resize(res,Image.Resampling.LANCZOS).convert('RGBA')
    surface=Image.new('RGB',im.size,bg)
    surface.paste(im,mask=im)
    return surface.resize((144*scale,160*scale),Image.Resampling.LANCZOS if mode==1 else Image.Resampling.NEAREST)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
def proof(keys,filename):
    w=254;h=304
    page=Image.new('RGB',(4*w,64+len(keys)*h),dark)
    d=ImageDraw.Draw(page)
    for i,name in enumerate(['原版原帧','灰泽满 · 现有高清','灰泽满 · 原版密度','灰泽满 · 75% 密度']):
        d.text((w*i+w//2,17),name,anchor='mt',font=font(19),fill='#a2ecd6' if i==2 else '#f1f4fb')
    for j,k in enumerate(keys):
        for i in range(4):
            im=render(k,i,2).crop((20,10,268,308))
            page.paste(im,(i*w+3,60+h*j))
    page.save(out/filename)
proof([('Idle',0),('Run',1),('Run',6)],'density.png')
# Same pixel scale, with the fine strokes of the eye, hair, tag and skirt magnified.
im=Image.new('RGB',(1080,454),dark)
d=ImageDraw.Draw(im)
for i,name in enumerate(['原版原帧','现有高清','原版密度','75% 密度']):
    d.text((135+i*270,11),name,font=font(18),anchor='mt',fill='#e5edf7')
    crop=render(('Idle',0),i,4).crop((172,166,436,574))
    im.paste(crop,(3+i*270,42))
im.save(out/'detail.png')
for m in [0,1,2,3]:
    im=native(('Idle',0)) if not m else rig.frames['Idle',0]
    if m>1:im=im.resize(base if m==2 else (108,120),Image.Resampling.LANCZOS)
    a=np.array(im)[:,:,3]>127
    print(m, int(np.ptp(np.where(a)[0]))+1)

cache={(k,m):render(k,m,2) for k in set(rig.seq) for m in range(4)}
def comparison(k,detail):
    modes=[0,1,2,3] if detail else [1,2,3]
    w=220;h=120 if detail else 296
    im=Image.new('RGB',(w*len(modes),h+44),dark)
    d=ImageDraw.Draw(im)
    for j,m in enumerate(modes):
        crop=cache[k,m].crop((36,192 if detail else 16,252,312))
        im.paste(crop,(j*w+2,40))
        d.text((j*w+110,9),['原版原帧','现有高清','原版密度','75% 密度'][m],anchor='mt',
               font=font(17),fill='#a2ecd6' if m==2 else '#f1f4fb')
    return im
ticks=np.rint(np.cumsum([0]+[100/clips[k[0]]['fps'] for k in rig.seq])).astype(int)
durations=(np.diff(ticks)*10).tolist()
for detail in [False,True]:
    seq=[comparison(k,detail) for k in rig.seq]
    dest=out/('hem.gif' if detail else 'density.gif')
    seq[0].save(dest,save_all=True,append_images=seq[1:],duration=durations,loop=0,disposal=2,optimize=False)
    with Image.open(dest) as check:
        assert sum(f.info['duration'] for f in ImageSequence.Iterator(check))==sum(durations)
        print(dest.name,check.n_frames,sum(durations))

