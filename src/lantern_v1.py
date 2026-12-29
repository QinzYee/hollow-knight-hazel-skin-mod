from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,csv
import numpy as np
from scipy.ndimage import maximum_filter
from paint_lantern import lantern_in_hand,LANTERN_STRIDE
out=Path('result_show/1.0/lantern-19')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[22,82,0,4])
dest=Path(sys.argv[2])
base=Path(str(dest).replace('test19','test15'))
a=Image.open(base/'Hazel.png')
db={k:list(map(int,v)) for k,*v in csv.reader((base/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
y0=a.height+4
page=Image.new('RGBA',(a.width,y0+164))
from cool_v1 import cool
for x,y,w,h,u,v in set(map(tuple,db.values())):
    page.paste(cool(a.crop((x,y,x+w,y+h))),(x,y))
def get(n,i,source=page):
 k=next(k for k in db if k.startswith(f'{n}|{i}|'))
 x,y,w,h,u,v=db[k]
 return source.crop((x,y,x+w,y+h))
def orig(k):
 a,x,y,_=raw[k];im=Image.new('RGBA',(144,160));im.alpha_composite(Image.fromarray(a),(72+x,54+y));return im
pt=[(-12,68),(-11,68),(-16,68),(-17,64),(-18,61),(-18,61),(-18,63),(-18,64),(-18,63),(-18,63),(-18,63),(-18,64)]
run=[(-24,59),(-25,58),(-24,57),(-24,59),(-23,59),(-23,57),(-24,56),(-24,58)]
def lamp(n,i,x,y,hand):
    running=n=='Lantern Run'
    im=get('Run',i+5) if running else get('Idle',i%9)
    x+=72;y+=54
    angle=LANTERN_STRIDE[i][3]*.7 if running else [0,0,3,6,4,1,-2,-4,-2,0,2,1][i]
    metal=lantern_in_hand((Image.new('RGBA',(96,120)),48,32),0,0,angle,casing_only=True)
    metal=metal.resize((round(metal.width/6),round(metal.height/6)),Image.Resampling.LANCZOS)
    light=Image.new('RGBA',im.size)
    if hand:ImageDraw.Draw(light).ellipse((x+1,y-10,x+10,y-1),fill='#10111c')
    light.alpha_composite(metal,(x-metal.width//2,y-metal.height//2))
    yy,xx=np.indices((160,144))
    glow=Image.new('RGBA',im.size,'#ffe8a7')
    glow.putalpha(Image.fromarray((np.exp(-((xx-x+1)**2+(yy-y)**2)/118)*82).astype('uint8')))
    if not running and i<2:
        light.alpha_composite(im)
        im=light
    else:im.alpha_composite(light)
    im.alpha_composite(glow)
    return im
def board(rows,name):
    p=Image.new('RGB',(len(rows[0])*112,len(rows)*150),'#4c5c76')
    for j,row in enumerate(rows):
        for i,im in enumerate(row):
            p.paste(im,(112*i+56-im.width//2,j*150),im)
    p.resize((p.width*3,p.height*3),Image.Resampling.NEAREST).save(out/name)
board([[lamp(n,i,*pts[i],hand) for n,pts,i in [('Lantern Idle',pt,4),('Lantern Run',run,0),('Lantern Run',run,4)]] for hand in [False,True]],'hands.png')
board([[get(n,i,source) for n,i in [('Idle',0),('Run',6),('Slash',1),('Surface Swim',0)]] for source in [Image.open(Path(str(dest).replace('test19','test18'))/'Hazel.png'),page]],'color.png')
seq=[]
for n,points in [('Lantern Idle',pt),('Lantern Run',run)]:
 ims=[]
 for i,(x,y) in enumerate(points):
    im=lamp(n,i,x,y,True)
    l=4+152*len(seq)
    page.paste(im,(l,y0));seq.append((n,i))
    db[f'{n}|{i}|{raw[n,i][3]}']=[l,y0,144,160,72,54]
    frame=Image.new('RGB',(288,180),'#37445e')
    src=orig((n,i))
    frame.paste(src,(0,0),src);frame.paste(im,(144,0),im)
    ImageDraw.Draw(frame).text((10,155),f'Original   {i:02}                    Hazel   {i:02}',fill='white')
    ims.append(frame.resize((576,360)))
 times=[10*(round((i+1)*100/12)-round(i*100/12)) for i in range(len(ims))]
 ims[0].save(out/(n.replace(' ','-')+'.gif'),save_all=True,append_images=ims[1:],duration=times,loop=0,disposal=2)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows([[k,*v] for k,v in db.items()])
print(len(db),page.size)

