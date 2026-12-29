"""Offline character-only motion rig. No game files or effects required."""
from pathlib import Path
import csv, math
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
NATIVE=ROOT/'result_show/1.0/native-density'
OUT=NATIVE/'ground'
OUT.mkdir(parents=True,exist_ok=True)
S=4
school_knit=False
SIZE=(144*S,160*S)
def point(x,y): return (round((72+x)*S),round((54+y)*S))
base=Image.open(ROOT/'art/Hazel-idle-baseline.png').convert('RGBA')
assert base.size==(860,1828)
def layer(poly):
    mask=Image.new('L',base.size)
    ImageDraw.Draw(mask).polygon(poly,fill=255)
    return Image.composite(base,Image.new('RGBA',base.size),mask)
head=layer([(0,0),(860,0),(860,1228),(558,1228),(523,1170),(465,1179),(382,1192),(266,1192),(0,1200)])
coat=layer([(270,1140),(458,1140),(505,1177),(552,1234),(860,1234),(860,1720),(505,1720),(490,1697),(402,1706),(290,1696),(0,1720),(0,1220),(249,1220)])
# Exclude the old short grip from the walking torso.
carry_coat=coat.copy()
ImageDraw.Draw(carry_coat).polygon([(545,1229),(860,1229),(860,1402),(592,1402),
                                   (569,1350),(542,1298),(519,1240)],fill=(0,0,0,0))
def bone(dst,tex,anchor,origin,axis,down):
    # Inverse UV mapping from the two joint axes in game pixels.
    ax,ay=axis; bx,by=down
    fitted=globals().get('anchored_uniform',False) and tex is carry_coat
    if school_knit and tex is carry_coat:
        # Keep the cross-grain level in local body space. Whole-pose
        # rotations are applied separately, after dressing the actor.
        # Strong whole-body rolls (e.g. recoil) keep the garment attached
        # to the hips. Facing changes do not rotate either hem.
        if not (fitted and abs(bx)>.50*abs(by) and ay*bx<0):
            ay=0
    det=(ax*by-ay*bx)*S
    a,b,d,e=by/det,-bx/det,-ay/det,ax/det
    u,v=point(*origin)
    coeff=(a,b,anchor[0]-a*u-b*v,d,e,anchor[1]-d*u-e*v)
    dst.alpha_composite(tex.transform(SIZE,Image.Transform.AFFINE,coeff,Image.Resampling.BICUBIC))
    if fitted:
        # Project the original chest artwork using the shoulder axes,
        # independent of any correction to the waistline.
        bone(dst,uniform_trim,anchor,origin,axis,down)
# Each closed outline describes the entire lower body, including the negative
# space between the thighs. Coordinates are relative to the actor pivot.
stand=[(-9,64),(-8,76),(-5,82),(-2,87),(0,87),(1,79),(3,78),(5,87),(8,87),(11,81),(12,65)]
launch=[
 [(-18,59),(-16,74),(-11,82),(-5,85),(-4,80),(0,81),(8,88),(10,87),(7,77),(3,63)],
 [(-22,60),(-20,73),(-15,81),(-7,85),(-5,82),(-2,81),(8,87),(10,86),(5,74),(0,62)],
 [(-14,57),(-15,70),(-18,78),(-16,86),(-13,86),(-8,79),(-1,78),(10,87),(13,87),(9,78),(7,67),(3,57)],
 [(-13,56),(-14,73),(-21,83),(-20,86),(-16,86),(-8,80),(-2,79),(10,82),(17,81),(16,78),(9,76),(5,64)],
 [(-13,56),(-13,75),(-10,86),(-6,88),(-4,86),(-3,81),(7,83),(8,80),(3,73),(4,60)],
 [(-11,55),(-8,75),(-4,82),(0,83),(0,78),(4,78),(13,85),(16,85),(12,77),(7,62)],
 [(-13,55),(-10,74),(-12,85),(-10,88),(-8,87),(-3,80),(2,78),(13,82),(22,82),(20,79),(10,75),(6,61)],
 [(-11,58),(-9,76),(-7,84),(-2,87),(0,86),(-1,81),(4,80),(11,83),(14,81),(11,78),(5,73),(5,60)],
 [(-10,58),(-8,73),(-5,80),(0,82),(5,88),(9,88),(8,83),(6,80),(9,80),(7,75),(4,58)],
 [(-11,55),(-12,78),(-8,84),(-4,84),(-5,79),(-2,78),(9,86),(13,86),(10,78),(6,59)],
 [(-12,55),(-11,74),(-12,85),(-10,88),(-7,87),(-3,80),(3,79),(14,83),(21,82),(19,79),(9,75),(5,60)],
 [(-11,58),(-9,77),(-7,85),(-3,88),(-1,87),(-2,82),(2,81),(11,83),(14,81),(10,78),(6,72),(5,59)],
 [(-10,57),(-8,73),(-5,80),(0,82),(5,87),(8,87),(7,83),(5,80),(8,79),(6,74),(4,57)]]
brake=[
 [(-9,61),(-8,76),(-4,85),(-1,88),(1,87),(2,80),(6,80),(14,88),(17,88),(14,79),(10,63)],
 [(-9,63),(-7,76),(-3,86),(0,88),(2,87),(2,81),(6,82),(9,87),(12,87),(12,79),(10,63)],
 [(-8,62),(-7,76),(-4,84),(-1,87),(1,87),(2,80),(5,81),(8,87),(11,87),(12,77),(9,61)],
 stand,stand,stand]
# Hem centre, slope, head pitch.
run=[(0,78,-.10,1.5),(-2,77,-.10,1.5),
     (-3,71,-.16,1),(-2,73,-.11,2.5),
     (1,77,.04,1),(2,75,.09,0),
     (2,77,.08,-.8),(3,77,-.05,-.6),
     (3,75,.08,-.7),(0,74,.11,1),
     (1,76,.12,-.8),(3,77,-.04,-.6),
     (2,75,.1,-.6)]
stop=[(5,79,-.07,-4),(2,81,.08,-1),
      (1,80,.1,0),(2,80,.08,.7),
      (4,79,.1,1),(5,79,.08,1.6)]

def contour(pen,pts,fill):
    # Smooth a closed contour, keeping the contact points on the floor.
    path=[]
    for k,b in enumerate(pts):
        a,c,d=pts[k-1],pts[(k+1)%len(pts)],pts[(k+2)%len(pts)]
        for j in range(8):
            t=j/8
            path.append(point(*(b[m]+(c[m]-b[m])*t*t*(3-2*t)+.37*t*(1-t)*(
                (1-t)*(c[m]-a[m])-t*(d[m]-b[m])) for m in (0,1))))
    pen.polygon(path,fill=fill)

# Mount behind the shoulder, below the curl. Local units are game pixels.
def back_grip(pen,x,y,tilt=0,side=1):
    a=math.radians(-29+tilt)
    c,s=math.cos(a),math.sin(a)
    def pt(u,v):return point(x+side*(c*u-s*v),y+s*u+c*v)
    def bar(start,end,width,col):
        pen.line([pt(start,0),pt(end,0)],fill=col,width=round(width*S))
    ink='#211c20'
    bar(-12,17,8.2,ink)
    bar(-10,15.2,4.4,'#a89dae')
    for u in [8.5,13.5]:
        pen.line([pt(u,-2.2),pt(u,2.2)],fill='#65576b',width=round(1.1*S))
    pen.line([pt(3,-6),pt(3,6)],fill=ink,width=6*S)
    pen.line([pt(3,-4.3),pt(3,4.3)],fill='#d4cdda',width=round(2.6*S))
    pen.line([pt(15,-2),pt(15,2)],fill='#e6dee8',width=round(1.4*S))

def carry(im,neck,axis,down,grip):
    # The guard stays on the shoulder, behind the coat and below the hair.
    back_grip(ImageDraw.Draw(im),*grip)
    bone(im,carry_coat,(360,1160),neck,axis,down)

def render(r):
    name=r['clip']; i=int(r['frame'])
    ex,ey=map(float,(r['eye_x'],r['eye_y']))
    idle=(3.5,79+(ey-25.7)*.5,.05,0)
    hx,hy,slope,pitch={'Run':run,'Run To Idle':stop,'Idle':[idle]*9}[name][i]
    frame=Image.new('RGBA',SIZE)
    pen=ImageDraw.Draw(frame)
    shape={'Run':launch,'Run To Idle':brake,'Idle':[stand]*9}[name][i]
    contour(pen,shape,'#1b1718')
    lean=max(0,min(1,(-ex-5)/19))
    neck=(ex+5,ey+15-6*lean)
    width=.073 if name=='Idle' else .078
    if name=='Run':
        width += .010 if i<4 else .003
        hx += [2,2,3,3,0,0,0,1,0,0,0,1,0][i]
    if name=='Run' and i<4:
        back_grip(pen,[15,13,13,15][i],neck[1]+13,10)
    else:
        back_grip(pen,neck[0]+19,neck[1]+13,tilt=12*slope)
    bone(frame,carry_coat,(360,1160),neck,(width,width*(slope-.21*lean)),
         ((hx-neck[0]-2)/540,(hy-neck[1])/540))
    rad=math.radians(pitch)
    c,s=math.cos(rad)*48/636,math.sin(rad)*48/636
    bone(frame,head,(283,957),(ex,ey),(c,s),(-s,c))
    return frame
with (ROOT/'docs/v1.0/landmarks.csv').open(encoding='utf-8-sig') as f:
    data=[r for r in csv.DictReader(f) if r['clip'] in ('Idle','Run','Run To Idle')]
assert len(data)==28
frames={(r['clip'],int(r['frame'])):render(r) for r in data}
def resolve(im):
    # One sample per game pixel. Preserve the full frame and local origin.
    if im.size==(144,160):
        return im
    assert im.size==SIZE and im.mode=='RGBA'
    return im.convert('RGBa').resize((144,160),Image.Resampling.LANCZOS).convert('RGBA')

def display(key):
    bg=Image.new('RGB',(144,160),'#53637a')
    d=ImageDraw.Draw(bg)
    d.line([(16,143),(128,143)],fill='#75849a',width=1)
    im=resolve(frames[key])
    bg.paste(im,mask=im)
    return bg.resize((288,320),Image.Resampling.NEAREST)
seq=[('Idle',i) for i in range(9)]+[('Run',i) for i in list(range(13))+list(range(6,13))*3]+[('Run To Idle',i) for i in range(6)]
def movie(slow):
    imgs=[display(k) for k in seq]
    ticks=0; durations=[]
    for k in seq:
        last=ticks
        ticks+=slow*(1 if k[0]=='Run To Idle' else 2)
        durations.append((round(ticks*100/24)-round(last*100/24))*10)
    imgs[0].save(OUT/('ground-slow.gif' if slow>1 else 'ground.gif'),save_all=True,append_images=imgs[1:],duration=durations,loop=0,disposal=2,optimize=False)
if __name__ == '__main__':
    movie(1);movie(3)
    sheet=Image.new('RGB',(960,4*176),'#53637a')
    pen=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    for n,k in enumerate([('Idle',0)]+[('Run',i) for i in range(13)]+[('Run To Idle',i) for i in range(6)]):
        x=n%5*192;y=n//5*176
        sheet.paste(display(k).resize((144,160),Image.Resampling.NEAREST),(x+24,y))
        pen.text((x+96,y+162),f'{k[0]}  {k[1]:02}',font=font,anchor='mm',fill='#e5effa')
    sheet.save(OUT/'ground-sheet.png')
