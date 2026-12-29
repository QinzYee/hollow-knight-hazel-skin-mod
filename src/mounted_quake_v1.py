"""Append mounted Quake poses to the last verified build; retain stock spell timings."""
import csv,sys,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageSequence
import motion_v1 as rig
import nail_v1 as nail
from native_v1 import read_clips
root=rig.ROOT
out=root/'result_show/1.0/dive-13'
out.mkdir(parents=True,exist_ok=True)
dest=Path(sys.argv[2])
prev=Path(str(dest).replace('test13','test12'))
clips,raw=read_clips(Path(sys.argv[1]),[0,91,92,93,110,111])
old=Image.open(prev/'Hazel.png')
rows={}
for row in csv.reader((prev/'Hazel.tsv').open(),delimiter='\t'):
    rows[row[0]]=list(map(int,row[1:]))
sheet=Image.open(root/'art/jelly-cels-v12.png')
cels={}
for z in (0,1):
    for j in range(3):
        a=sheet.crop((512*j,512*z,512*j+512,512*z+512))
        cels[z,j]=a.crop(a.getchannel('A').point(lambda p:255 if p>120 else 0).getbbox())
def key(n,i,z=0):
    return ('Void ' if z and n=='Quake Antic' and i>=2 else '')+f'{n}|{i}|{raw[n,i][3]}'
def tile(atlas,k):
    x,y,w,h,u,v=rows[k]
    return atlas.crop((x,y,x+w,y+h)),u,v
def stock(n,i):
    im,x,y,_=raw[n,i]
    return Image.fromarray(im),-x,-y
def rider(phase,z):
    # Knees spread to either side of the seat. Hair rises into the slipstream.
    x,y,r,b,lag,dep=[(-3,20,-7,62,-30,.96),(-1,18,-4,60,-56,.93),
      (0,15,-2,58,-83,.91),(1,16,-4,59,-116,.91),(0,15,-2,58,-128,.92),(-1,17,-3,60,-119,.90),
      (0,31,-3,65,-94,.78),(0,39,-1,70,-65,.7)][phase]
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    back=Image.new("RGBA",rig.SIZE)
    rig.back_grip(ImageDraw.Draw(back),20,b-12,7)
    h=16 if phase==0 else 21
    nail.draw_coat(im,'back',y+15,-.06,(0,-14,15,b,1),(-h,h))
    for s in (-1,1):
        def mark(p,col):rig.contour(d,[(s*u,v+b) for u,v in p],col)
        mark([(9,-6),(17,-8),(22,-6),(24,1),(22,8),(18,9),(15,5),(14,1),(10,-1)],nail.ink)
        mark([(13,-6),(19,-6),(20,-2),(17,0),(13,-2)],'#707d9b')
        mark([(15,-15),(19,-17),(23,-15),(23,-11),(20,-9),(16,-10)],nail.ink)
    eyes=[(x-13,y+9,5.6,7),(x+9,y+8,6.5,7.4)]
    nail.draw_head(im,(x,y,r,1.04,eyes,'back'),lag,dep)
    back.alpha_composite(im)
    im=back
    if z and phase>=3:
        a=im.getchannel('A')
        im=Image.new('RGBA',rig.SIZE,'#0c0d18');im.putalpha(a)
        d=ImageDraw.Draw(im)
        for u,v,w,h in eyes:d.ellipse([rig.point(u-w,v-h),rig.point(u+w,v+h)],'#fffffa')
        for s in (-1,1):
            rig.contour(d,[(s*u,y+v) for u,v in [(9,35),(24,25),(30,8),(35,-7),(33,-20),(41,-5),(36,14),(34,27),(25,35)]],'#0c0d18')
    return rig.resolve(im)
W,H=400,240
X,Y=200,136
def paint(z,phase):
    pic=Image.new('RGBA',(W,H))
    ink,fill,light=('#10121c','#385651','#94b9a6') if z else ('#1d2229','#81ae99','#dbede3')
    def put(im,u,v,dx=0,dy=0):pic.alpha_composite(im,(X-u+dx,Y-v+dy))
    spray=Image.new("RGBA",(W*3,H*3))
    def drop(x,y,a,b,r):
        d=ImageDraw.Draw(spray)
        for k,col in [(1,ink),(.72,fill),(.35,light)]:
            length=math.hypot(a,b)
            def p(t,v):return (3*(X+x+k*(a*t-b*r*v/length)),3*(Y+y+k*(b*t+a*r*v/length)))
            d.polygon([p(math.cos(t)*r/length,math.sin(t)) for t in [math.pi/2+m*math.pi/14 for m in range(15)]]+[p(.42,-.45),p(1,0),p(.42,.45)],col)
    if phase>=6:
        j=phase-6
        for s in (-1,1):
            if j<3:
                for size,col in [(1,ink),(.76,fill),(.34,light)]:
                    u=37+j*26
                    pts=[(u-19,85),(u,81),(u+20,69-j*7),(u+35,55-j*7),(u+28,75-j*4),(u+14,83),(u+3,86)]
                    ImageDraw.Draw(spray).polygon([(3*(X+s*x),3*(Y+86+(y-86)*size)) for x,y in pts],col)
            for q in range(10):
                v=(q*19%13)/13
                x=(27+v*42)*(1+j*.55)
                y=82-(7+math.sin(v*math.pi)*31)*(1+.36*j)*(.65+.35*math.cos(q*7+s)) + j*j*2
                drop(round(s*x),round(y),-s*(10+j*3),min(87-y,12),max(1,4+q%3-j))
        pic=spray.resize((W,H),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.65))
        if j>1:pic.putalpha(pic.getchannel('A').point(lambda a:int(a*(.54 if j==2 else .24))))
    if phase<=7:
        pose,w,h,bottom=[(0,32,24,84),(1,64,48,86),(1,87,69,87),
            (2,82,82,87),(2,85,80,87),(2,83,81,87),(0,124,45,88),(0,152,29,88)][phase]
        if 3<=phase<=5:
            for s in (-1,1):
                for j in range(6):
                    v=(phase*13+j*23+s*5)%74
                    drop(s*(41+j%3*5),48-v,2*s,-18-j*4,2+j%2)
            pic=spray.resize((W,H),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.85))
        jelly=cels[z,pose].resize((w,h),Image.Resampling.LANCZOS)
        put(jelly,w//2,h-bottom)
        seat=[-3,-18,-34,-45,-44,-43,-15,-3][phase]
        put(rider(phase,z),72,54,0,seat)
    else:
        put(*tile(old,key('Quake Land',phase-7)))
    return pic
new={}
for z in (0,1):
    suffix=' 2' if z else ''
    for n,idx,offset in [('Quake Antic',range(2,5),-2),('Quake Fall'+suffix,range(3),3),('Quake Land'+suffix,range(2 if z else 4),6)]:
        for i in idx:new[key(n,i,z)]=paint(z,i+offset)
atlas=Image.new('RGBA',(old.width,old.height+744))
atlas.paste(old)
for j,(k,pic) in enumerate(new.items()):
    x=4+j%8*408;y=old.height+4+j//8*248
    assert x+W<atlas.width and y+H<atlas.height
    atlas.paste(pic,(x,y))
    rows[k]=[x,y,W,H,X,Y]
atlas.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:
    csv.writer(f,delimiter='\t').writerows([[k,*r] for k,r in rows.items()])
atlas=Image.open(dest/'Hazel.png')
for k,pic in new.items():
    assert tile(atlas,k)[0].tobytes()==pic.tobytes()
    l,t,r,b=pic.getchannel('A').point(lambda a:255 if a>120 else 0).getbbox()
    assert l>0 and t>0 and r<W and b<H,(k,l,t,r,b)
print(len(rows),len(new))
for z in (0,1):
    suffix=' 2' if z else ''
    title='void' if z else 'normal'
    seq=[];ticks=[];elapsed=0;stills=[]
    for n,indices in [('Idle',range(3)),('Quake Antic',range(5)),('Quake Fall'+suffix,list(range(3))*2),('Quake Land'+suffix,range(len(clips['Quake Land'+suffix]['frames']))),('Idle',range(5))]:
        for i in indices:
            k=key(n,i,z)
            elapsed+=100/clips[n]['fps']
            ticks.append(round(elapsed)-sum(ticks))
            p=Image.new('RGB',(800,444),'#45526a');d=ImageDraw.Draw(p)
            ground=410
            y=ground-87
            if n=='Quake Antic':y-=[0,18,49,92,122][i]
            if 'Fall' in n:y-=[143,140,127,108,81,46][len(seq)-8]
            d.rectangle((0,ground,800,444),fill='#1d2132')
            d.line((400,0,400,444),'#273448')
            for col in range(2):
                im,u,v=tile(atlas,k) if col and k in rows else stock(n,i)
                p.paste(im,(200+400*col-u,y-v),im)
                d.text((200+400*col,18),('Original','Hazel')[col]+'   /   '+n+'   %02d'%i,anchor='mm',font=nail.font(14),fill='white')
            seq.append(p)
            if len(seq) in (5,6,7,8,10,15,16,17,18):
                stills.append(p.crop((410,max(32,y-143),790,max(32,y-143)+240)))
    page=Image.new('RGB',(1140,720),'#1d2132')
    for i,p in enumerate(stills):page.paste(p,(380*(i%3),240*(i//3)))
    page.save(out/(title+'.png'))
    for rate in [1,3]:
        path=out/(title+('' if rate==1 else '-slow')+'.gif')
        seq[0].save(path,save_all=True,append_images=seq[1:],duration=[v*10*rate for v in ticks],loop=0,disposal=2)
        with Image.open(path) as f:assert sum(a.info['duration'] for a in ImageSequence.Iterator(f))==sum(ticks)*10*rate

