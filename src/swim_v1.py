from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,csv
out=Path('result_show/1.0/swim-15')
if 'test16' in sys.argv[2]:out=out.with_name(out.name.replace('-15','-16'))
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[128,129,130,209,210])
def orig(k):
 a,x,y,_=raw[k];im=Image.new('RGBA',(144,180));im.alpha_composite(Image.fromarray(a),(72+x,54+y));return im
import motion_v1 as rig
import nail_v1 as nail
dest=Path(sys.argv[2])
base=dest if 'test16' in str(dest) else Path(str(dest).replace('test15','test12'))
old=Image.open(base/'Hazel.png')
atlas=Image.new('RGBA',(old.width,old.height+192))
atlas.paste(old)
rows=list(csv.reader((base/'Hazel.tsv').open(),delimiter='\t'))
def pose(n,i):
    enter=n=='Surface In'
    swim=n=='Surface Swim'
    if enter:
        x,y,r,hip,b,lag=[(8,93,-52,34,114,-105),(-4,92,-29,23,113,-87),(-4,75,-20,22,111,-73),(-4,62,-14,23,107,-64),(-5,47,-12,16,97,-53),(-6,38,-4,11,90,-43),(-4,29,0,8,84,-34)][i]
        spread=2
    else:
        x=-3;r=0
        if swim:
            y,hip,b,spread,lag=[(30,12,84,4,-53),(28,12,81,7,-64),(26,13,84,10,-72),(28,14,84,9,-60),(29,12,81,5,-49)][i]
        else:
            y,hip,b,spread,lag=[(28,7,85,6,-40),(27,8,85,9,-49),(28,8,85,8,-53),(29,7,85,5,-43),(29,6,84,3,-36),(28,6,85,2,-34)][i-1]
    # Use a lower origin for underwater cels so entry never clips the soles.
    off=max(0,b-90);y-=off;b-=off
    im=Image.new('RGBA',rig.SIZE);back=Image.new('RGBA',rig.SIZE)
    nx=x+6-int(r*.16);ny=y+10
    hem=b-12
    if enter and i<2:ny=y-3;hem=b-4
    rig.back_grip(ImageDraw.Draw(back),hip+13,hem-12,14)
    d=ImageDraw.Draw(im)
    reach=6 if swim else 1
    rig.contour(d,[(hip-12,hem-13),(hip-9,hem+1),(hip-3,b-2),(hip+2,b),(hip+2,b-7),
        (hip+spread+reach,b-3),(hip+spread+reach+3,b-4),(hip+10,hem-4),(hip+9,hem-12)],nail.ink)
    mid=(nx+hip)/2
    nail.draw_coat(im,'side',ny,-.05,(nx,mid-13,mid+15,hem,6 if swim else 3),(hip-17,hip+18))
    back.alpha_composite(im)
    nail.draw_head(back,(x+5,y-6,r,.76,([(x-18,y+2-r*.13,3,7)] if r>-23 else [])+[(x,y,6.2,8.4)],'side'),lag,.95)
    return rig.resolve(back),off
cache={}
for n in ['Surface In','Surface Idle','Surface Swim']:
    for i in range(len(clips[n]['frames'])):
        sp=raw[n,i][3]
        if sp in cache:continue
        im,off=pose(n,i)
        x=4+152*len(cache);y=old.height+4
        atlas.paste(im,(x,y));cache[sp]=(im,off,[x,y,144,160,72,54-off])
for (n,i),(_,_,_,sp) in raw.items():rows.append([f'{n}|{i}|{sp}',*cache[sp][2]])
atlas.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
print(len(cache),len(rows))
def pair(k):
    im,off,_=cache[raw[k][3]]
    t=Image.new('RGB',(288,200),'#53647b')
    a=orig(k);t.paste(a,(0,0),a);t.paste(im,(144,off),im)
    d=ImageDraw.Draw(t)
    d.rectangle((0,180,287,199),'#192737')
    d.text((7,181),k[0]+' '+str(k[1]),font=nail.font(12),fill='white')
    d.text((167,181),'Hazel',font=nail.font(12),fill='white')
    return t
page=Image.new('RGB',(864,1200))
for j,k in enumerate([(n,i) for n in ['Surface In','Surface Idle','Surface Swim'] for i in range(len(clips[n]['frames'])) if (n,i)!=('Surface Idle',0)]):
    page.paste(pair(k),(j%3*288,j//3*200))
page.save(out/'poses.png')
for name in ['Idle','Swim']:
    start='Surface InTo'+name
    loop='Surface '+name
    seq=[(start,i) for i in range(len(clips[start]['frames']))]+[(loop,i) for i in range(int(clips[loop]['loopStart']),len(clips[loop]['frames']))]*2
    ims=[pair(k).resize((576,400)) for k in seq]
    ims[0].save(out/(name+'.gif'),save_all=True,append_images=ims[1:],loop=0,disposal=2,duration=[10*(round(100*(i+1)/12)-round(100*i/12)) for i in range(len(seq))])

# Render direct Antic -> Land as well as a repeated Fall, without scene movement.
out=Path('result_show/1.0/quake-15')
out.mkdir(exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[0,91,92,93,110,111])
db={key:list(map(int,v)) for key,*v in rows}
for dark in (False,True):
    suffix=' 2' if dark else ''
    for count in (0,2):
        ims=[];durations=[];t=0
        for n,repeat in [('Idle',1),('Quake Antic',1),('Quake Fall'+suffix,count),('Quake Land'+suffix,1)]:
            for i in list(range(3 if n=='Idle' else len(clips[n]['frames'])))*repeat:
                p=Image.new('RGB',(360,202),'#53647b')
                a,x,y,sp=raw[n,i]
                im=Image.fromarray(a);p.paste(im,(90+x,62+y),im)
                k=f'{n}|{i}|{sp}'
                if k in db:
                    l,b,w,h,u,v=db[k];im=atlas.crop((l,b,l+w,b+h));x,y=-u,-v
                p.paste(im,(270+x,62+y),im)
                d=ImageDraw.Draw(p);d.rectangle((0,177,360,202),'#192737')
                d.text((7,180),f'Original   {n} {i}',font=nail.font(12),fill='white')
                d.text((190,180),'Hazel' if k in db else 'Native',font=nail.font(12),fill='white')
                ims.append(p.resize((720,404)))
                t+=100/clips[n]['fps'];durations.append(round(t)*10-sum(durations))
        ims[0].save(out/(('void' if dark else 'normal')+('-short' if not count else '')+'.gif'),save_all=True,append_images=ims[1:],loop=0,disposal=2,duration=durations)

