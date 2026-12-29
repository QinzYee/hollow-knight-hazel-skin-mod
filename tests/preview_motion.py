"""Render the 0.5.48 comparison from MotionCheck's tab-separated output.
Run from the project root, passing the captured output path as argv[1].
Only the two packaged atlases and their pose tables are needed.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def load(v):
 d=Path('dist/HazelKnight-0.5.'+str(v)+'/BepInEx/plugins/HazelKnight')
 a=Image.open(d/'Hazel.png').convert('RGBA')
 poses={}
 for line in (d/'Hazel.tsv').read_text().splitlines():
  key,*fields=line.split()
  x,y,w,h,ax,ay=map(int,fields)
  poses[key]=(a.crop((x,y,x+w,y+h)),ax,ay)
 return poses

import sys
from functools import lru_cache
old,new=load(48),load(56)
clips={k:v.split() for k,v in (row.split('\t') for row in Path(sys.argv[1]).read_text().splitlines())}
def pair(name, previous, start=0, count=None):
    seq=clips[name][start:][:count]
    before=previous.split() if isinstance(previous,str) else previous
    assert len(seq)==len(before),name
    return list(zip(before,seq))

def both(k):
    return [(k,k)]

run=pair('Run','run2 run3 run3 run4 run1 run4 run1',6)
attack='slash_ready slash_follow slash_follow idle'
land=pair('Land','land land idle')
air=both('air_fall')
idle=both('idle')
actions=[
 ('轻落地与重落地',air+land+idle*2+air+pair('HardLand',['land']*7+['idle']*3)+idle,130),
 ('跑动、急停与转身',run*2+pair('Run To Idle','run_brake run_brake run_settle run_settle idle idle')+pair('Turn','front idle')+idle,115),
 ('正手与反手',idle+pair('Slash',attack,0,4)+pair('SlashAlt',attack,0,4)+idle*2,140),
 ('空中平砍与上劈',air+pair('Air Slash',attack,0,4)+pair('Air SlashAlt',attack,0,4)+pair('Air UpSlash','up_ready up_follow up_follow up_return up_return idle',0,6)+air,125),
 ('冲刺后站定、接跑、下落',both('dash_ready')+both('dash')*2+pair('Dash To Idle','dash_brake run_settle idle idle')+idle*2+both('dash')*2+pair('Dash Run','dash_brake run_settle idle idle')+run+both('dash')*2+pair('Air Dash To Idle','dash_brake run_settle idle idle')+air,115),
 ('蹬墙接腾空',pair('Walljump',['wall_push','wall_release','wall_release']+['rise']*6)+pair('Fall',['air_fall']*6),140)]
details=[
 ('受击与残血呼吸',idle+pair('Recoil',['hurt']*8)+pair('Idle Hurt',['hurt']*2+['down']*10),120),
 ('看地图时走动',pair('Map Walk',['map']*8)*2,145),
 ('迎风待机',list(zip(['idle']*6+['breath_in1']*2+['breath_in2']*2+['breath_hold']*5,clips['Idle Wind']*3)),140),
 ('抬头与低头',idle+pair('LookUp',['up']*6)+pair('LookUpEnd',['up']*3)+idle+pair('LookDown',['idle']+['down']*5)+pair('LookDownEnd','down idle')+idle,150),
 ('靠坐、打盹与醒来',pair('Sit','land sit sit')+pair('Sit Lean',['sit']*3)+pair('Sit Fall Asleep',['sit']*2)+pair('Sitting Asleep',['sit'])*4+pair('Wake To Sit',['sit']*9)+pair('Get Off','sit sit sit recover idle'),150)]
@lru_cache(None)
def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
def render(chapters,suffix):
    frames=[]
    times=[]
    for number,(title,seq,time) in enumerate(chapters,1):
        for j,(k0,k1) in enumerate(seq):
            pic=Image.new('RGB',(800,408),'#152234')
            draw=ImageDraw.Draw(pic)
            draw.text((28,19),f'{number:02}   {title}',fill='#f1f5fa',font=font(23))
            draw.text((770,36),'姿势对照   /   慢放',font=font(14),anchor='rm',fill='#a6b9ce')
            for side,(k,atlas,version) in enumerate([(k0,old,'0.5.48'),(k1,new,'0.5.56')]):
                x=204+side*392
                draw.rounded_rectangle((x-189,65,x+189,383),12,fill='#2b4159')
                draw.text((x,89),version,font=font(18),fill='#a8f6d2' if side else '#c4d1e0',anchor='mm')
                draw.line((x-153,355,x+153,355),fill='#597489')
                im,ax,ay=atlas[k]
                scale=.82
                if side==0 and title.startswith('轻落地') and k!='air_fall':
                    if 1<=j<=3:
                        scale*=.96+.04*(j-1)/2
                    if 7<=j<=16:
                        scale*=.96+.04*(j-7)/9
                im=im.resize(tuple(round(i*scale) for i in im.size),Image.Resampling.LANCZOS)
                xx=round(x-ax*scale)
                # Older map walk moved the entire drawing up on odd frames.
                dy = -5 if side==0 and k=='map' and j%2 else 0
                if side==0 and k=='hurt' and title.startswith('受击') and 1<=j<=8:
                    xx += round((.08-.07*(j-1)/7)*132*scale)
                    dy = -5
                if title.endswith('转身') and j>=len(seq)-2:
                    im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                    xx=2*x-xx-im.width
                yy=round(355+(dy-ay)*scale)
                assert xx>=x-189 and xx+im.width<=x+189 and yy>=94,(k,xx,yy)
                pic.paste(im,(xx,yy),im)
            draw.line((20,394,20+round(760*(j+1)/len(seq)),394),fill='#85dabe',width=3)
            frames.append(pic.quantize(colors=224,dither=Image.Dither.NONE))
            times.append(time+(330 if j==len(seq)-1 else 0))
    frames[0].save('result_show/Hazel-0.5.56-'+suffix+'.gif',save_all=True,append_images=frames[1:],duration=times,loop=0,disposal=2,optimize=False)
render(actions,'motion')
render(details,'details')

