import csv,sys,re,struct,UnityPy,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
g=Path(sys.argv[1]);out=Path('result_show/1.0/acquire-48');out.mkdir(exist_ok=True,parents=True)
base=Path('dist/HazelKnight-1.0.0-test46/BepInEx/plugins/HazelKnight')
rows=list(csv.DictReader(open('docs/v1.0/frames.csv',encoding='utf-8-sig')))
def original(r):
 def pts(key):return np.array([list(map(float,p.split(','))) for p in r[key].split()])
 xy=np.rint(pts('boundsXY')*64).astype(int)
 uv=np.rint(pts('uvXY')*atlas.size).astype(int);uv[:,1]=atlas.height-uv[:,1]
 x,y=xy.min(0);X,Y=xy.max(0)
 yy,xx=np.mgrid[Y-1:y-1:-1,x:X]
 lut=np.linalg.lstsq(np.c_[xy,np.ones(len(xy))],uv,rcond=None)[0]
 u,v=np.floor(np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@lut).astype(int).transpose(2,0,1)
 if r['library']=='19':full[r['sprite']]=(x, -Y,wingpixels[v,u])
 p=Image.new('RGBA',(448,400));p.paste(Image.fromarray(np.array(atlas)[v,u]),(224+x,200-Y))
 return p

raw={};full={}
for lib,i in [('19',345),('48',242)]:
 a=f'sharedassets{i}.assets';env=UnityPy.load(str(g/a));atlas=next(x for x in env.assets if x.name==a).objects[8].read().image.convert('RGBA')
 if i==345:wingpixels=np.asarray(atlas)
 for r in rows:
    if r['library']==lib and r['sprite'].startswith('collect_'):raw[r['sprite']]=original(r)
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
from PIL import ImageFilter
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
def draw(j):
    if j in (4,5):return None
    # skull centre, tilt, horn separation, eye anchors, hip, toes, head yaw, curl
    cx,cy,tilt,spread,eyes,hx,b,yaw,lag={
    0:(-19,39,-19,.92,[(-39,46),(-20,49)],0,89,-2,-35),
    1:(-10,27,-12,.93,[(-31,36),(-10,36)],5,85,-5,-44),
    2:(-11,10,-5,1.23,[(-24,4),(1,2)],-9,75,-24,-44),
    3:(-10,20,0,1.21,[(-22,14),(2,14)],-9,87,-26,-54),
    6:(-11,20,0,1.21,[(-23,14),(1,14)],-9,86,-26,-54),
    7:(-11,22,0,1.2,[(-23,15),(1,15)],-9,89,-26,-38),
    8:(-12,20,-5,1.08,[(-28,24),(-5,22)],-6,88,-9,-44),
    9:(-14,24,-12,.96,[(-34,31),(-14,31)],-6,88,-4,-43),
    10:(-20,21,-18,.96,[(-40,27),(-20,30)],-9,92,-2,-22),
    11:(2,17,0,1,[(-19,24),(1,24)],4,88,0,0),
    12:(0,17,0,1,[(-21,24),(-1,24)],3,88,0,2),
    13:(-6,21,-7,.96,[(-27,27),(-8,29)],3,87,0,-9),
    14:(-6,21,-7,.96,[(-27,27),(-8,29)],3,87,0,-11),
    15:(7,26,9,1.08,[(-12,28),(8,32)],3,87,-6,-8),
    16:(10,20,17,1.05,[(-10,16),(7,24)],3,87,2,2),
    }.get(j,(12,18,31,.74,[(0,12)],7,88,13,[0,4,9,6][j%4]))
    im=Image.new('RGBA',rig.SIZE);d=ImageDraw.Draw(im)
    hem=b-14
    if j in (0,1,2,8,9,10):
        feet=[(-14,-25),(-18,-13),(-15,-6),(-8,-4),(-10,-10),(-5,-11),(3,-6),(7,0),(10,-1),(12,-8),(9,-22)]
    else:feet=[(-12,-22),(-11,-8),(-7,-1),(-5,0),(-3,-7),(0,-8),(3,-2),(6,0),(9,-3),(11,-11),(11,-21)]
    rig.contour(d,[(hx+x,b+y) for x,y in feet],nail.ink)
    if 11<=j<=14:rig.back_grip(d,hx+18,cy+29,-12)
    coat=Image.new('RGBA',rig.SIZE)
    nail.draw_coat(coat,'side',cy+14,0,(cx*.65,hx-16,hx+16,hem,0),(hx-16,hx+16),turn_deg=43 if j>=17 else 8 if j in (2,3,6,7) else 30)
    im.alpha_composite(coat)
    gaze=[(x,y,3.3 if x-cx<=-18 else 5.95,7 if x-cx<=-18 else 8.3) for x,y in eyes]
    import math
    # Visible eye sockets in game pivot coordinates. Clip the far eye to the face.
    if j>=17:gaze=[(0,12,4.95,9.1)]
    if j<11:gaze=[]
    nail.draw_head(im,(cx,cy,tilt,spread,gaze,'side' if j>=11 or j in (0,1,9,10) else 'back'),lag,1,yaw)
    if j<11:
        dots={
          0:[(-40,54,3.1,7,-23),(-18,49,5.9,8.8,-24)],
          1:[(-32,38,3.5,7.7,-11),(-11,34,5.4,8.8,-10)],
          2:[(-24,0,5.8,8.2,18),(1,-1,5.5,7.5,-26)],
          3:[(-24,8,4.8,7.1,10),(1,7,4.8,7.1,-16)],
          6:[(-24,8,4.3,6.5,5),(1,7,4.3,6.5,-12)],
          7:[(-25,11,5.35,8.3,6),(0,10,5.35,8.3,-14)],
          8:[(-28,22,4.9,9,-9),(-5,19,5.7,9,-8)],
          9:[(-36,34,3.4,7.7,-12),(-16,29,5.5,8.8,-11)],
          10:[(-42,32,3.2,7.5,-20),(-22.5,25,5.65,8.9,-20)]}[j]
        mask=Image.new('L',im.size)
        pen=ImageDraw.Draw(mask)
        for x,y,w,h,angle in dots:
            a=math.radians(angle);c,s=math.cos(a),math.sin(a)
            pen.polygon([rig.point(x+c*w*math.cos(t)-s*h*math.sin(t),y+s*w*math.cos(t)+c*h*math.sin(t)) for t in np.arange(0,6.284,.12)],255)
        from PIL import ImageChops
        im.paste(nail.ink,(0,0,*im.size),ImageChops.multiply(mask,im.getchannel('A')))
    if j>=15:
        x,y=[(-9,47),(-29,19)][j-15] if j<17 else (-25,2)
        d=ImageDraw.Draw(im)
        def circle(u,v,r,col):d.ellipse([rig.point(u-r,v-r),rig.point(u+r,v+r)],fill=col)
        circle(x+6,y+11,5.5,nail.ink)
        # An edge-on lift turns into a dark disc. Two arcs and three inset
        # tapered reflections turn with it, then the light catches its rim.
        angle=math.radians(39 if j==15 else (13 if j==16 else -23 if j==17 else -8))
        def pt(u,v):
            u*=.44 if j==15 else .97
            return rig.point(x+u*math.cos(angle)-v*math.sin(angle),y+u*math.sin(angle)+v*math.cos(angle))
        def arc(radius,start,end,colour,width):
            d.line([pt(radius*math.cos(t),radius*math.sin(t)) for t in np.linspace(start,end,42)],fill=colour,width=round(width*rig.S))
        d.polygon([pt(11.6*math.cos(t),11.6*math.sin(t)) for t in np.arange(0,6.29,.09)],fill='#161322')
        arc(9.6,1.72,4.98,'#aba6c4',1.65)
        arc(9.6,-1.03,1.58,'#514d69',1.2)
        arc(8.7,2.45,3.92,'#efe7fc',.85)
        arc(7.6,-1.09,.34,'#8885ac',1.2)
        for k in range(3):
            a=-1.55+2*math.pi*k/3
            def petal(u,v):return pt(u*math.cos(a)-v*math.sin(a),u*math.sin(a)+v*math.cos(a))
            d.polygon([petal(u,v) for u,v in [(2,0),(5,-1.75),(7.2,-1.3),(7.6,.3),(6.4,1.7),(4.5,1.4)]],fill=['#ece5ff','#c3bedf','#a49ebb'][k])
            d.line([petal(5,-.4),petal(6.5,-.4)],fill='#fff9ff',width=rig.S)
        arc(6.7,.78,1.5,'#646181',1.2)
        arc(6.8,3.4,4.04,'#777294',1.15)
    p=internal(outline(cool(rig.resolve(im))))
    l,t,r,b=p.getbbox();assert l*t and r<144 and b<160,(j,p.getbbox())
    q=Image.new('RGBA',(448,400));q.alpha_composite(p,(152,146))
    if j in (3,6):
        if j==3:q=q.filter(ImageFilter.GaussianBlur(1.5))
        f=Image.new('RGBA',q.size,'#f5faff');f.putalpha(q.getchannel('A'))
        q=Image.blend(q,f,.32 if j==3 else .58)
    if j>=21:
        Y,X=np.mgrid[:400,:448];X=X-197;Y=Y-202
        level=[.2,.89,1,.93,1,.94,.97,1][j-21]
        a=np.exp(-(X**2+Y**2)/[2200,3200,510,240,200,250,260,280][j-21])*.88
        a+=np.exp(-(Y/3)**2-(X/110)**2)*(.85 if j<24 else .28)
        # Narrow beam with a feathered base and broken, tapering strands.
        rng=np.random.default_rng(847+j);grain=rng.uniform(.77,1.13,X.shape)
        height=np.clip(-Y/83,0,1)
        a*=np.where(np.abs(X)>18,grain,1)
        for dx,w,top,power in [(0,4.6,86,1.48),(-5,1.7,68,.73),(5,1.3,73,.78),(-8,.75,45,.56)]:
            u=X-dx-.6*np.sin(.19*Y+j+dx)
            a+=np.exp(-(u/(w*(1-.67*height)))**2)*np.clip((-Y+8)/12,0,1)*np.clip((Y+top)/10,0,1)*level*power*grain
        a+=.37*np.exp(-(X/10)**2-(Y/62)**2)*np.clip((-Y+6)/8,0,1)
        for _ in range(8):
            u=rng.choice([-1,1])*rng.uniform(5,13);v=rng.uniform(-69,-12)
            a+=np.exp(-((X-u)**2+(Y-v)**2)/rng.uniform(.65,2.1))*.58
        a+=np.exp(-(X**2+Y**2)/110)
        if j==21:a+=.87*np.exp(-((X-28)**2+(Y-35)**2)/630)
        f=Image.new('RGBA',q.size,'#fff0f5');f.putalpha(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')))
        q.alpha_composite(f)
        if j>=22:
            pen=ImageDraw.Draw(q)
            pen.ellipse((191,196,203,208),outline='#fffafe',width=2)
    return q
poses=[draw(j) for j in range(29)]
def sheet(ims,name,cols=5):
 img=Image.new('RGB',(cols*202,((len(ims)+cols-1)//cols)*174),'#495b72')
 for k,(n,p) in enumerate(ims.items()):
    x=k%cols*202;y=k//cols*174; q=p.crop((123,132,325,306));img.paste(q,(x,y),q);ImageDraw.Draw(img).text((x+2,y+3),str(k),fill='white')
 img.save(out/(name+'.png'))
def wings(j,y):
    if j not in (1,2,3,6,7,8,9):return []
    l={
    1:[(-90,-40,42),(13,-40,25),(36,-36,19),(51,-24,6),(66,-28,14),(85,-38,25)],
    2:[(-90,-49,34),(-16,-49,28),(12,-36,15),(30,-28,6),(46,-23,4),(78,-35,18)],
    3:[(-90,-52,32),(-24,-52,32),(0,-43,21),(36,-34,14),(52,-24,5),(79,-37,16)],
    6:[(-90,-52,32),(-24,-52,32),(0,-43,21),(36,-34,14),(52,-24,5),(79,-37,16)],
    7:[(-90,-50,31),(-20,-48,29),(17,-38,16),(39,-33,11),(52,-23,5),(75,-26,6),(94,-33,13)],
    8:[(-90,-49,26),(6,-47,22),(29,-38,16),(49,-23,6),(70,-22,12),(94,-29,15)],
    9:[(-90,-45,27),(10,-45,25),(31,-40,24),(48,-29,9),(60,-21,5),(78,-22,11),(95,-34,16)]
    }[j]
    ys,ls,rs=zip(*l)
    if j in (1,9):return [(round(np.interp(y,ys,rs)),256)]
    return [(-256,round(np.interp(y,ys,ls))),(round(np.interp(y,ys,rs)),256)]
art=[];strips=[]
for j,(key,p) in enumerate(raw.items()):
    if poses[j] is None:art.append(p);continue
    q=Image.new('RGBA',p.size)
    row=next(r for r in rows if r['sprite']==key and r['library'] in ('19','48'))
    def pts(k):return np.array([list(map(float,s.split(','))) for s in row[k].split()])
    xy=np.rint(pts('boundsXY')*[64,-64]).astype(int)
    uv=pts('uvXY')
    lut=np.linalg.lstsq(np.c_[xy,np.ones(4)],uv,rcond=None)[0]
    x,y=xy.min(0);X,Y=xy.max(0)
    for v in range(y,Y):
        for a,b in wings(j,v):
            a=max(a,x);b=min(b,X)
            if b<=a:continue
            corners=np.array([[a,v+1,1],[b,v+1,1],[b,v,1],[a,v,1]])@lut
            strips.append([j,a,b,v,*corners.ravel()])
            q.paste(p.crop((224+a,200+v,224+b,201+v)),(224+a,200+v))
    q.alpha_composite(poses[j]);art.append(q)
sheet(dict(enumerate(art)),'custom')
import subprocess,imageio_ffmpeg,zipfile
stage=Path('dist/HazelKnight-1.0.0-test48');target=stage/'BepInEx/plugins/HazelKnight'
packed=Image.new('RGBA',(4*452,8*324))
with (target/'Acquisition.tsv').open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t')
 for j,p in enumerate(poses):
    if p is None:continue
    x,y=j%4*452+2,j//4*324+2
    x0,y0,x1,y1=p.getbbox();assert x1-x0<=448 and y1-y0<=320,(j,p.getbbox())
    packed.paste(p.crop((x0,y0,x1,y1)),(x,y))
    w.writerow([j,x,y,x1-x0,y1-y0,224-x0,200-y0])
packed.save(target/'Acquisition.png')
with (target/'WingStrips.tsv').open('w',newline='') as f:
 for row in strips:f.write('\t'.join(map(str,row[:4]))+'\t'+'\t'.join('%.9f'%x for x in row[4:])+'\n')
# Independently replay the actual UV strips, including rotated source sprites.
for line in (target/'WingStrips.tsv').read_text().splitlines():
 f=line.split('\t');j,a,b,y=map(int,f[:4])
 coords=np.array(f[4:],float).reshape(4,2)
 assert np.allclose(coords[0]+coords[2],coords[1]+coords[3])
 s=(np.arange(b-a)+.5)/(b-a)
 uv=coords[0]+s[:,None]*(coords[1]-coords[0])+.5*(coords[3]-coords[0])
 ix,iy=np.floor(uv*[1024,-1024]+[0,1024]).astype(int).T
 dx,dy,img=full[list(raw)[j]]
 assert np.array_equal(wingpixels[iy,ix],img[y-dy,a-dx:b-dx]),(j,a,b,y)
check=Image.open(target/'Acquisition.png')
for row in csv.reader((target/'Acquisition.tsv').read_text().splitlines(),delimiter='\t'):
 j,x,y,w,h,u,v=map(int,row)
 p=Image.new('RGBA',(448,400));p.paste(check.crop((x,y,x+w,y+h)),(224-u,200-v))
 assert p.convert('RGBa').tobytes()==poses[j].convert('RGBa').tobytes(),j
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
movie=out/'compare.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x492','-r','24','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
count=0
for rate in (1,3):
 for clip in ['DJ Get','DJ Get End','DN Get 1','DN Get 2','DN Get 3','DN End']:
    seq=[r for r in rows if r['clip']==clip and r['library'] in ('19','48')]
    if clip in ('DJ Get','DN Get 2','DN Get 3'):seq+=seq[{'DJ Get':4,'DN Get 2':2,'DN Get 3':3}[clip]:]*2
    for ix,r in enumerate(seq):
        n=r['sprite'];j=list(raw).index(n)
        frame=Image.new('RGB',(1152,492),'#162038');d=ImageDraw.Draw(frame)
        for off,im,label in [(0,raw[n],'原版'),(576,art[j],'灰泽满  Test 48')]:
            d.rectangle((off+1,43,off+574,442),fill='#495873')
            d.text((off+288,21),label,font=font,fill='white',anchor='mm')
            p=im.crop((8,50,440,350) if j<11 else (80,100,368,300)).resize((576,400),Image.Resampling.LANCZOS)
            frame.paste(p,(off,43),p)
        d.text((576,466),clip+'   /   '+r['frame'].zfill(2)+'      '+('原速' if rate==1 else '三倍慢放'),font=font,fill='white',anchor='mm')
        dt=rate*2+(12 if ix==len(seq)-1 and clip in ('DJ Get End','DN End') else 0)
        proc.stdin.write(frame.tobytes()*dt);count+=dt
        if j in (7,10,16,18,24):frame.save(out/f'pose-{j}.png')
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print('poses',len(poses)-2,'strips',len(strips),'video',count)

