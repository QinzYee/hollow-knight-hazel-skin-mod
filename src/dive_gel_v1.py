"""Independent dive cels. Frame origins match PreviewV1's Sprite.Create pivot."""
import sys,csv,math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageSequence
from native_v1 import read_clips
from scipy.ndimage import gaussian_filter
root=Path(__file__).resolve().parents[1]
dest=Path(sys.argv[2])
prev=Path(str(dest).replace('test14','test13'))
out=root/'result_show/1.0/dive-14'
out.mkdir(parents=True,exist_ok=True)
sheet=Image.open(root/'art/jelly-cels-v12.png')
atlas=Image.new('RGBA',(3840,2816))
def fluid(z,i):
    # Signed distance union of a spreading pool, branching liquid sheets and free beads.
    field=np.full((352,640),-80,np.float32)
    def blob(x,y,r,v=None):
        v=r if v is None else v
        if min(r,v)<.5:return
        x+=320;y=321-y
        l=max(0,int(x-r-7));t=max(0,int(y-v-7))
        a=field[t:max(0,int(y+v+8)),l:max(0,int(x+r+8))]
        if not a.size:return
        yy,xx=np.ogrid[t:t+a.shape[0],l:l+a.shape[1]]
        np.maximum(a,(1-np.hypot((xx-x)/r,(yy-y)/v))*min(r,v),out=a)
    rng=np.random.default_rng(158+z)
    if i<8:
        for j in range(25):
            x=rng.choice([-1,1])*rng.uniform(70,133)
            y=(j*37+i*31)%235
            if i>=5:blob(x,y,2+j%4,6+j%17)
            elif i>0:blob(x*(5-i)*.33,30+y*.5,2+j%5)
    else:
        f=i-8
        for beat in ([0,5] if z else [0]):
            k=f-beat
            if k<0:continue
            s=min(1,(k+1)/4)
            decay=max(.16,1-(k-4)/13)
            spread=(.75+.25*z)*(1-.23*bool(beat))
            blob(0,2,(76+92*s)*decay, (4+13*math.exp(-.29*k))*decay)
            for sign in (-1,1):
                rng=np.random.default_rng(380+z*111+beat*11+sign)
                for h in np.linspace(0,1,80):
                    arc=math.sin(min(1,k/9)*math.pi)
                    tip=(80+180*s)*spread
                    crest=(.36+.48*math.sin(3.1*h)**2+.14*math.sin(16*h+sign+k*.6))*arc
                    thickness=(9+44*crest)*(1-.45*h)*decay
                    blob(sign*h*tip,thickness*.65,12,thickness)
                    if .13<h<.98 and k<8:
                        blob(sign*h*tip,thickness*1.31,10,thickness*.57)
                for j in range(7):
                    # Jet tips travel on separate parabolic arcs. Pinch off behind the leading edge.
                    height=[58,112,177,78,136,38,97][j]*(1+.23*z)*(.93+.09*sign)
                    if beat:height*=1.14
                    reach=[274,217,140,252,184,286,99][j]*spread
                    if beat:reach*=.78
                    t=(k+.4)/(8.3+j*.48)
                    if t>1.15:continue
                    for u in np.linspace(0,1,94):
                        if k>3 and u<min(.93,(k-3)*.16):continue
                        a=reach*(.12+min(1,t*1.36)*.88)
                        x=sign*(a*(.23+.77*u)+math.sin(u*5+j)*12*s+math.sin(math.pi*u)*(.28*a if j%2 else -.16*a))
                        y=height*4*t*(1-t)*u**1.5+math.sin(u*6+j)*6*s
                        r=(34*(1-u)**2+4+10*u**10)*(1+.22*math.sin(u*13+j))*decay
                        blob(x,y,r)
                for j in range(58):
                    t=(k+.15)/rng.uniform(7,17)
                    reach=rng.uniform(55,298)*(.9+.1*z)
                    height=rng.uniform(28,270)
                    radius=rng.uniform(3,8)*decay
                    if t<1:
                        blob(sign*(reach*(.24+.76*t)),4*height*t*(1-t),radius)
        if f>=10:
            for side in (-1,1):
                for m in range(4):
                    blob(side*(51+m*41+f*2),2,14-m,4-(f-10)*.4)
    field=gaussian_filter(field,1.32)
    gy,gx=np.gradient(field)
    y,x=np.indices(field.shape)
    tone=np.clip(.26+.45*(321-y)/240+.32*np.sin(x*.045+y*.06+i*.6)-.24*gy,.04,1)
    pal=np.array([[10,13,24],[35,63,63],[81,154,122],[200,249,211]] if z else [[36,62,69],[86,147,135],[166,221,186],[248,247,219]])
    rgb=pal[0]+(pal[2]-pal[0])*tone[:,:,None]*(.48 if z else 1)
    rgb[field<1.6]=pal[0]*.63
    rgb[(field>1.6)&(field<5)&(gy+.45*gx>.46)]=pal[2]
    rgb[(field>2)&(field<4)&(gy+.55*gx>.94)]=pal[3]
    alpha=np.clip(field+.45,0,1)*np.clip((329-y)/5,0,1)
    if i>19:alpha*=max(0,(24-i)/5)
    a=Image.fromarray(np.dstack((rgb,alpha*255)).astype('uint8'))
    if i<10:
        pose,w,h=[(0,19,14),(0,51,35),(0,100,66),(1,137,104),(1,169,136),
             (2,173,163),(2,178,158),(2,171,165),(0,264,97),(0,334,67)][i]
        cel=sheet.crop((512*pose,512*z,512*pose+512,512*z+512))
        cel=cel.crop(cel.getchannel('A').point(lambda p:255 if p>120 else 0).getbbox())
        a.alpha_composite(cel.resize((w,h),Image.Resampling.LANCZOS),(320-w//2,321-h))
    return a
for z in range(2):
    for i in range(24):
        n=z*24+i
        a=fluid(z,i)
        atlas.paste(a,(n%6*640,n//6*352))
atlas.save(dest/'DiveGel.png')
from quake_rider import rider
clips,raw=read_clips(Path(sys.argv[1]),[0,91,92,93,110,111])
base=Path(str(prev).replace('test13','test12'))
hero=Image.open(base/'Hazel.png')
dst=Image.new('RGBA',(hero.width,hero.height+168))
dst.paste(hero)
rows={r[0]:list(map(int,r[1:])) for r in csv.reader((base/'Hazel.tsv').open(),delimiter='\t')}
def key(n,i,z):
    return ('Void ' if z and n=='Quake Antic' and i>=2 else '')+f'{n}|{i}|{raw[n,i][3]}'
for z in range(2):
    for phase in range(8):
        n,i=('Quake Antic',phase+2) if phase<3 else (('Quake Fall' if phase<6 else 'Quake Land')+(' 2' if z else ''),phase-3 if phase<6 else phase-6)
        x=(8*z+phase)*152+4
        y=hero.height+4
        dst.paste(rider(phase,z),(x,y))
        rows[key(n,i,z)]=[x,y,144,160,72,54+[38,77,117,153,148,155,61,30][phase]]
dst.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows([[k,*v] for k,v in rows.items()])
print(len(rows))
def scene(z,t,orig):
    s=' 2' if z else ''
    n,i=('Idle',0)
    lift=0
    j=None
    if -33<=t<-18:
        n='Quake Antic';i=(t+33)//3;j=i;lift=[0,10,34,62,92][i]
    elif -18<=t<0:
        n='Quake Fall'+s;i=(t+18)//3%3;j=5+i;lift=105*(1-((t+18)/18)**2)
    elif t>=0:
        land='Quake Land'+s
        idx=int(t*clips[land]['fps']/60)
        if idx<len(clips[land]['frames']):n,i=land,idx
        if t<40:j=8+t*24//60
    k=key(n,i,z)
    a=Image.new('RGB',(640,438),'#37435d')
    d=ImageDraw.Draw(a)
    d.rectangle((0,392,640,438),'#171a2b')
    d.line((0,391,640,391),'#73758b')
    yy=round(337-lift)
    if not orig and j!=None:
        m=z*24+j
        l=m%6*640;v=m//6*352
        fx=atlas.crop((l,v,l+640,v+352))
        a.paste(fx,(0,yy-266),fx)
    if not orig and k in rows:
        x,y,w,h,u,v=rows[k]
        pic=dst.crop((x,y,x+w,y+h))
    else:
        pixels,x,y,_=raw[n,i];pic=Image.fromarray(pixels);u=-x;v=-y
    pic=pic.resize((round(pic.width*.625),round(pic.height*.625)),Image.Resampling.LANCZOS)
    a.paste(pic,(320-round(u*.625),yy-round(v*.625)),pic)
    d.text((320,413),('Original pose' if orig else 'Hazel  /  Test 14')+'   '+n+'  %02d'%i,anchor='mm',fill='white')
    return a
for z,title in enumerate(['normal','void']):
    seq=[];page=Image.new('RGB',(960,1312))
    for t in range(-42,60):
        a=scene(z,t,False)
        ticks=[-21,-9,0,3,8,14,20,28]
        if t in ticks:
            ix=ticks.index(t);page.paste(a.resize((480,328)),(ix%2*480,ix//2*328))
        p=Image.new('RGB',(960,438))
        p.paste(scene(z,t,True).crop((160,0,480,438)))
        p.paste(a,(320,0))
        seq.append(p)
    page.save(out/(title+'.png'))
    for speed in [1,3]:
        path=out/(title+('' if speed==1 else '-slow')+'.gif')
        times=[10*(round((j+1)*speed*100/60)-round(j*speed*100/60)) for j in range(len(seq))]
        seq[0].save(path,save_all=True,append_images=seq[1:],duration=times,loop=0,disposal=1,optimize=False)
        with Image.open(path) as g:assert sum(f.info['duration'] for f in ImageSequence.Iterator(g))==sum(times)

