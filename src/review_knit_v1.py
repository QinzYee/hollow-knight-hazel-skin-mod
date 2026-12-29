"""Offline wardrobe study, reads release assets but writes only to result_show."""
from pathlib import Path
import sys,csv
from PIL import Image,ImageDraw,ImageFont
import motion_v1 as rig,nail_v1 as nail,doors_v1 as doors
from native_v1 import read_clips
from school_knit_v1 import knit_texture
from cool_v1 import cool
from inner_ink_v1 import internal
from outline_v1 import outline
lighting='--light' in sys.argv
out=Path('result_show/1.0')/('jk-057-light' if lighting else 'jk-057-level')
out.mkdir(exist_ok=True,parents=True)
dest=Path(sys.argv[2])
a=Image.open(dest/'Hazel.png')
rows={(k.split('|')[0],int(k.split('|')[1])):tuple(map(int,r)) for k,*r in csv.reader((dest/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
clips,raw=read_clips(Path(sys.argv[1]),[0,4])
clips.update(doors.clips);clips.update(nail.clips)
raw.update(doors.raw);raw.update(nail.raw)
def grade(im):return internal(outline(cool(im)))
def old(k):
    x,y,w,h,u,v=rows[k]
    return a.crop((x,y,x+w,y+h))
def render():
    poses={(r['clip'],int(r['frame'])):grade(rig.resolve(rig.render(r))) for r in rig.data if r['clip'] in ('Idle','Run')}
    dr=[doors.render(i) for i in range(18)]
    for k,v in doors.raw.items():poses[k]=dr[doors.names.index(v[3])]
    for seq in nail.timelines:
        cache={}
        for z,j,i in seq:
            if j not in cache:cache[j]=grade(nail.character(z,j))
            poses[nail.names[z],i]=cache[j]
    return poses
base=render()
diff=[k for k,v in base.items() if old(k).tobytes()!=v.tobytes()]
assert all(k[0] in ('Enter','TurnToBG','TurnFromBG') for k in diff),diff
print(len(base),'grip fixes',len(diff),diff[:5])
rig.school_knit=True
texture=rig.carry_coat
rig.carry_coat=knit_texture(rig.carry_coat)
new=render()
if lighting:
    flat=new
    rig.cloth_light=True
    rig.carry_coat=knit_texture(texture,shade=True)
    new=render()
    # The outline filter derives coverage from luminance. Hold its entire
    # antialiased fringe fixed for the lighting-only comparison.
    for k,im in new.items():
        alpha=flat[k].getchannel('A')
        im.paste(flat[k],mask=alpha.point(lambda a:255 if a<255 else 0))
        im.putalpha(alpha)
    assert all(im.getchannel('A').tobytes()==flat[k].getchannel('A').tobytes() for k,im in new.items())
    print('shaded, identical silhouettes',len(new))
    if '--film' in sys.argv:
        cache=out/'film-frames'
        cache.mkdir(exist_ok=True)
        for i,k in enumerate(rows):
            if k in new:
                new[k].save(cache/f'{i}.png')
                flat[k].save(cache/f'{i}-flat.png')
        sys.exit(0)
for k,v in new.items():
    assert v.getbbox() and v.size==base[k].size
print('alpha changes',sum(base[k].getchannel('A').tobytes()!=v.getchannel('A').tobytes() for k,v in new.items()))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
def frame(k,which):
    pic=Image.new('RGBA',(192,160))
    if which==0:
        arr,x,y,_=raw[k];pic.alpha_composite(Image.fromarray(arr),(96+x,54+y))
    else:
        u,v=rows[k][-2:];pic.alpha_composite((flat[k] if lighting else old(k)) if which==1 else new[k],(96-u,54-v))
    return pic
def strip(k):
    p=Image.new('RGB',(576,184),'#52627b')
    for j,title in enumerate(('原版','纯色','轻阴影') if lighting else ('原版','Test 29','纯色上衣')):
        pic=frame(k,j)
        p.paste(pic,(j*192,0),pic)
        ImageDraw.Draw(p).text((j*192+96,166),title,font=font,anchor='mm',fill='white')
    return p.resize((864,276),Image.Resampling.LANCZOS)
cases=[('Idle',0),('Exit',2),('Enter',1),('Enter',4),('Run',6),('Slash',1)]
for name,zoom in [('study',False),('detail',True)]:
    w,h=(186,188) if zoom else (150,196)
    sheet=Image.new('RGB',(w*6,h*3+42),'#172237')
    for i,k in enumerate(cases):
        for j in (1,2):
            im=frame(k,j)
            im=im.crop((66,86,128,149) if zoom else (33,0,158,160)).resize((w,h-4),Image.Resampling.LANCZOS)
            x=i*w;y=(j-1)*(h+30)+32
            bg=Image.new('RGB',im.size,'#596981');bg.paste(im,(0,0),im);sheet.paste(bg,(x,y))
            suffix=(' · 纯色' if j==1 else ' · 轻阴影') if lighting else (' · 29' if j==1 else ' · 新')
            ImageDraw.Draw(sheet).text((x+w//2,y-17),['待机','正面','侧身','背面','跑步','横斩'][i]+suffix,font=font,anchor='mm',fill='white')
    sheet.crop((0,0,w*6,2*(h+30))).save(out/(name+'.png'))
for name,ns in [('turn',['Idle','TurnToBG','TurnFromBG','Idle']),('run',['Run']),('attack',['Slash','SlashAlt']),('vertical',list(nail.names[2:])),('door',['Enter','Exit','Exit Door To Idle'])]:
    seq=[(n,i) for n in ns for i in range(1 if n=='Idle' else len(clips[n]['frames']))]
    pics=[strip(k) for k in seq]
    durations=[500 if n=='Idle' or n=='TurnToBG' and i==2 else round((3 if name!='run' else 1)*100/clips[n]['fps'])*10 for n,i in seq]
    if name=='run':
        durations=[10*(round((i+1)*100/clips['Run']['fps'])-round(i*100/clips['Run']['fps'])) for i in range(len(seq))]
    else: durations[-1]+=300
    pics[0].save(out/(name+'.gif'),save_all=True,append_images=pics[1:],loop=0,disposal=2,duration=durations)

sheet=Image.new('RGB',(900,544),'#52627b')
for z in range(4):
    for j,k in enumerate(nail.unique[z]):
        im=frame(k,2).crop((51,77,141,145)).resize((180,136),Image.Resampling.LANCZOS)
        sheet.paste(im,(180*j,136*z),im)
sheet.save(out/'attack-check.png')
if lighting: sys.exit(0)
import zipfile,glob,io
from pathlib import Path
from PIL import Image,ImageDraw

def read(v):
 z=zipfile.ZipFile(glob.glob('dist/*0.5.'+str(v)+'-*.zip')[0])
 prefix='BepInEx/plugins/HazelKnight/Hazel.'
 a=Image.open(io.BytesIO(z.read(prefix+'png')))
 rows=[l.split('\t') for l in z.read(prefix+'tsv').decode('utf-8-sig').splitlines()]
 return a,rows

legacy,r=read(57)
sheet=Image.new('RGB',(816,690),'#1c2739')
for i,title in enumerate(['0.5.57 实装','Test 29','1.0 纯色试配']):
 ImageDraw.Draw(sheet).text((136+i*272,22),title,anchor='mm',font=font,fill='white')
for y,(n,k) in enumerate([('idle',('Idle',0)),('front',('Exit',2)),('back',('Enter',4)),('run1',('Run',6))]):
 x,t,w,h,u,v=map(int,next(row[1:] for row in r if row[0]==n))
 for j in range(3):
    if j==0:
        im=legacy.crop((x,t,x+w,t+h))
        im=im.crop((u-63,v-132,u+75,v-10))
    else:im=frame(k,j).crop((61,69,136,137))
    im=im.resize((180,160),Image.Resampling.LANCZOS)
    cell=Image.new('RGB',(270,160),'#556780');cell.paste(im,(45,0),im)
    sheet.paste(cell,(272*j,44+y*162))
sheet.save(out/'legacy-fit.png')

sheet=Image.new('RGB',(720,384),'#596981')
for j,k in enumerate([('Enter',1),('Enter',4)]):
 for i in range(3):
    im=frame(k,i).crop((58,83,138,147)).resize((240,192),Image.Resampling.NEAREST)
    sheet.paste(im,(240*i,192*j),im)
sheet.save(out/'grip.png')

seq=[('Idle',0)]+[('TurnToBG',i) for i in range(3)]
sheet=Image.new('RGB',(896,462),'#52627b')
for i,k in enumerate(seq):
    for j in range(3):
        if j==1:
            prev=Image.open(out.parent/'jk-057-continuity'/'turn.gif')
            prev.seek(i)
            cell=prev.convert('RGB').crop((660,114,780,198))
        else:
            cell=Image.new('RGB',(80,56),'#52627b')
            im=frame(k,j).crop((56,76,136,132))
            cell.paste(im,(0,0),im)
        sheet.paste(cell.resize((220,154),Image.Resampling.LANCZOS),(224*i,154*j))
sheet.save(out/'match.png')

prevpath=out.parent/'jk-057-continuity'/'turn.gif'
if prevpath.exists():
    previous=Image.open(prevpath)
    current=Image.open(out/'turn.gif')
    frames=[];times=[]
    assert current.n_frames==previous.n_frames
    for i in range(current.n_frames):
        previous.seek(i);current.seek(i)
        pic=current.convert('RGB')
        pic.paste(previous.crop((576,0,864,240)),(288,0))
        pen=ImageDraw.Draw(pic)
        pen.rectangle((0,231,863,275),fill='#172237')
        for j,title in enumerate(('原版','上次纯色版','本次修正')):
            pen.text((144+288*j,257),title,font=font,fill='white',anchor='mm')
        frames.append(pic);times.append(current.info['duration'])
    frames[0].save(out/'turn-compare.gif',save_all=True,append_images=frames[1:],duration=times,loop=0,disposal=2)

