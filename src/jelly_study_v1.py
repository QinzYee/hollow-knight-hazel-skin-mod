"""Offline Scream motion study. Does not write to game or pack."""
import sys, math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageSequence
from native_v1 import read_clips
import motion_v1 as rig
import nail_v1 as nail
from review_carry_v1 import atlas
out=rig.ROOT/'result_show/1.0/jelly-01'
out.mkdir(exist_ok=True,parents=True)
clips,raw=read_clips(Path(sys.argv[1]),[0,115,112,114,116,113])
idle=atlas(sys.argv[2])['Idle|0']
assert len(clips['Scream Start']['frames'])==2 and clips['Scream 2']['fps']==20
# pose: mask pivot, pitch, hip, hem, lateral fold, curl, gaze
start=[(-7,28,-12,2,75,3,-8,7),(-12,35,-24,4,76,6,-21,10)]
rise=[(4,14,18,-4,66,4,-22,-9),(12,9,32,-5,63,5,-10,-11),
 (10,12,28,-5,67,3,5,-11),(8,13,25,-4,68,2,8,-10),
 (11,10,30,-6,64,5,-5,-11),(9,12,26,-5,67,4,4,-10),(5,16,19,-3,68,3,9,-8)]
void=[(-14,21,-30,7,65,8,-48,8),(-21,31,-48,9,60,11,-84,8),
 (-19,33,-44,10,63,10,-91,8),(-17,29,-38,9,65,7,-72,9),
 (-21,32,-46,10,62,10,-92,8),(-18,30,-40,9,64,8,-78,8),(-14,27,-31,6,67,7,-60,8)]
def actor(j,dark):
    if j< -2 or j>6:return idle
    shade=dark and 0<=j<6
    x,y,r,h,b,k,lag,gaze=(start[j+2] if j<0 else (void if dark else rise)[j])
    if j==6:x,y,r,h,b,k,lag,gaze=(-6,24,-9,2,73,3,-14,5)
    nx=x-r*.19
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    if shade:
        for s in (-1,1):
            a=math.sin(j*2+s)*6
            rig.contour(d,[(h,52),(h+s*24,41),(h+s*32,19+a),(h+s*29,3+a),(h+s*38,21+a),(h+s*30,48),(h+s*20,59)],'#121322')
    rig.back_grip(d,h+14,b-19,-k)
    z=9 if shade else -4 if 0<=j<6 else 0
    rig.contour(d,[(h-11,b-16),(h-10+z,b+6),(h-6+z,b+11),(h-3+z,b+10),(h+z,b+4),(h+6+z,b+11),(h+9+z,b+10),(h+12,b-15)],nail.ink)
    mid=(nx+h)/2
    nail.draw_coat(im,'back',y+16,-r*.004,(nx,mid-15,mid+15,b,k),(h-19,h+19))
    if j<0 or j==6:
        for u in (-1,1):
            xx=nx+u*6
            d.ellipse([rig.point(xx-4,b-21),rig.point(xx+4,b-13)],fill=nail.ink)
    else:
        xx=h+(13 if shade else 18)
        d.ellipse([rig.point(xx-4,b-13),rig.point(xx+4,b-4)],fill=nail.ink)
    a=math.radians(r)
    eyes=[(x+u*math.cos(a)-gaze*math.sin(a),y+u*math.sin(a)+gaze*math.cos(a),w,6 if gaze<0 else 7) for u,w in [(-16,4),(5,6)]]
    nail.draw_head(im,(x,y,r,.92,eyes,'back' if shade else 'side'),lag,.69 if gaze<0 else .95)
    if shade:
        im.paste('#0b0c17',(0,0,*im.size),im.getchannel('A'))
        for s in [-1,1]:
            v=math.sin(j*2+s)*7
            rig.contour(ImageDraw.Draw(im),[(1,50),(s*28,43),(s*43,24+v),(s*39,10+v),(s*52,23+v),(s*40,43),(s*17,54)],'#0b0c17')
        for u,v,w,l in eyes:
            rig.contour(ImageDraw.Draw(im),[(u+w*math.cos(t)*math.cos(a)-l*math.sin(t)*math.sin(a),v+w*math.cos(t)*math.sin(a)+l*math.sin(t)*math.cos(a)) for t in [i*math.pi/12 for i in range(24)]],'#f0fff9')
    return rig.resolve(im)
W,H=544,600
def bg():
    im=Image.new('RGB',(W,H))
    d=ImageDraw.Draw(im)
    for y in range(H):
        f=math.sin(y/H*2.1)
        d.line((0,y,W,y),(int(19+38*f),int(22+51*f),int(40+62*f)))
    for x in (13,109,435,531):
        d.line((x,0,x,560),'#212c48',25)
        for s in (-1,1):d.arc((x-85+s*85,50,x+85+s*85,392),180,360,'#202942',12)
    im=im.filter(ImageFilter.GaussianBlur(7))
    d=ImageDraw.Draw(im)
    d.rectangle((0,557,W,H),'#101124')
    for i in range(23):
        x=i*26-12;y=558+int(math.sin(i*5)*2)
        d.ellipse((x-5,y,x+31,y+13),'#171a30','#465075',2)
    return im
back=bg()
def effect(j,dark):
    im=Image.new('RGBA',(W*2,H*2)); d=ImageDraw.Draw(im)
    if j<0 or j>12:return im.resize((W,H))
    def pt(x,y):return (round(2*(272+x)),round(2*y))
    def path(pts,col):
        p=[]
        for i,b in enumerate(pts):
            a,c,e=pts[i-1],pts[(i+1)%len(pts)],pts[(i+2)%len(pts)]
            for t in (0,.2,.4,.6,.8):
                p.append(pt(*(b[k]+(c[k]-b[k])*t*t*(3-2*t)+.48*t*(1-t)*((1-t)*(c[k]-a[k])-t*(e[k]-b[k])) for k in (0,1))))
        d.polygon(p,col)
    def oval(x,y,w,h,col):d.ellipse([pt(x-w,y-h),pt(x+w,y+h)],col)
    edge,base,low,lit,eye=('#68e4a8','#132c33','#090d1b','#46ad81','#e1fff6') if dark else ('#d3ffe1','#7fdcae','#429d88','#b6f3be','#1f4949')
    scale=1 if dark else .83
    q=[.36,.86,1.05,.98,1.02,.96,1,.97,.92,.74,.42,.21,.08][j]*scale
    y=[377,267,204,183,194,174,182,166,150,132,112,93,71][j]+(1-scale)*277
    w=q*160;h=q*[65,94,105,108,99,111,100,110,96,75,62,49,32][j]
    for s in [-1,1]:
        f=math.sin(2*j+s)
        def jet(pts,c):path([(s*x*scale,v) for x,v in pts],c)
        jet([(0,552),(38,419),(w*.74,y+40),(w*.93,y),(w*.79,y+83),(63,414),(33,535)],low)
        jet([(4,556),(43,454),(114,365+f*14),(152,315),(139,357),(66,428),(33,488),(87,467)],lit)
        jet([(9,550),(74,455),(180,395+f*20),(203,319),(193,380),(155,414),(85,455)],low if dark else edge)
        if dark:
            jet([(19,540),(66,431),(148,411),(207,375+f*24),(210,336+f*24),(189,328+f*24),(177,347+f*24),(192,335+f*24),(199,361+f*24),(166,380),(93,398)],low)
        for i in range(12):
            t=((j*7+i*17+s*3)%80)/80
            x=s*(30+t*(116+(i*37)%110))*scale
            v=545-t*(290+(i*73)%240)
            r=2+(i*13)%7
            oval(x,v,r,r*1.37,edge if i%3==0 else low if dark else base)
            if r>5:oval(x-1,v-3,1.5,2,lit)
    path([(-w*.88,y),(-w*.56,y+103),(-30,402),(-4,523),(27,391),(w*.64,y+78),(w*.88,y),(0,y-12)],base)
    for s in [-1,1]:
        f=math.sin(j*1.45+s)*12
        path([(s*8,518),(s*20,388),(s*(w*.48+f),y+56),(s*w*.83,y+31),(s*(46+f),351),(s*25,420)],low)
        path([(s*6,470),(s*14,380),(s*w*.51,y+59),(s*w*.75,y+43),(s*39,354)],lit)
        path([(s*9,410),(s*5,353),(s*w*.18,y+69),(s*w*.34,y+65),(s*20,343)],edge)
        path([(s*36,463),(s*88,363),(s*151,315+f),(s*180,254+f),(s*163,325+f),(s*108,366)],edge)
    def ball(x,v,rx,ry):
        oval(x,v,rx+3,ry+3,edge)
        oval(x,v,rx,ry,low)
        oval(x,v-ry*.1,rx*.98,ry*.86,base)
        oval(x-rx*.36,v-ry*.58,rx*.27,ry*.14,lit)
    for s in (-1,1):
        ball(s*w*.64,y-h*.79,w*.235,h*.39)
        ball(s*w*.97,y+h*(.08+.12*math.sin(j+s)),w*.208,h*.255)
    ball(0,y,w,h)
    def glaze(coords,c):path([(u*w,y+v*h) for u,v in coords],c)
    glaze([(-.98,.02),(-.73,.48),(-.28,.53),(.28,.38),(.71,.42),(.97,-.05),(.83,.48),(.51,.75),(-.1,.83),(-.73,.63)],low)
    glaze([(-.87,.32),(-.51,.61),(-.18,.6),(.14,.49),(.38,.51),(.12,.56),(-.25,.76),(-.59,.65)],lit)
    glaze([(.82,-.44),(.93,-.13),(.85,.21),(.68,.31),(.84,.07)],lit)
    glaze([(-.88,-.32),(-.63,-.72),(-.21,-.91),(-.48,-.75),(-.72,-.55)],edge)
    oval(-w*.69,y-h*.56,w*.063,h*.058,edge)
    oval(-w*.79,y-h*.38,w*.031,h*.042,edge)
    for s in (-1,1):
        ball(s*w*.42,y+h*.85,w*.18,h*.22)
        x=s*w*.32
        d.rounded_rectangle([pt(x-.056*w,y-.25*h),pt(x+.056*w,y+.074*h)],radius=max(1,round(q*8)),fill=eye)
        oval(s*w*.53,y+h*.12,w*.102,h*.053,'#88465f' if dark else '#f5a1a2')
        d.arc([pt(s*w*.046-w*.05,y-.05*h),pt(s*w*.046+w*.05,y+.076*h)],0,180,eye,max(2,round(8*q)))
    for x in [-.56,-.32,.63]:
        oval(x*w,y+h*.42,w*.047,h*.068,lit)
        oval(x*w+1,y+h*.42,w*.036,h*.051,base)
    for s in (-1,1,0):oval(s*15*q,y-h-4*q-(s==0)*6*q,18*q,12*q,low if dark else '#fffaec')
    cy=y-h-23*q
    d.line([pt(0,cy),pt(7*q,cy-20*q),pt(19*q,cy-26*q)],'#522c43',max(2,int(6*q)))
    oval(0,cy,14*q,13*q,'#9c2446' if dark else '#e95060')
    oval(-4*q,cy-5*q,4*q,3*q,'#ffc3b2')
    im=im.resize((W,H),Image.Resampling.LANCZOS)
    glow=im.filter(ImageFilter.GaussianBlur(4))
    im=Image.blend(im,glow,.28)
    if j>=8:im.putalpha(im.getchannel('A').point(lambda v:round(v*[.82,.55,.32,.16,.05][j-8])))
    return im
def save(name,seq,ms):
    file=out/(name+'.gif')
    seq[0].save(file,save_all=True,append_images=seq[1:],duration=ms,loop=0,disposal=2,optimize=False)
    with Image.open(file) as f:assert sum(a.info['duration'] for a in ImageSequence.Iterator(f))==ms*len(seq)
def panel(images):
    w,h=images[0].size
    p=Image.new('RGB',(w*len(images),h))
    for i,im in enumerate(images):p.paste(im,(i*w,0))
    return p
seq=[];detail=[]
for j in range(-6,21):
    pair=[];row=[]
    for dark in (False,True):
        a=actor(j,dark)
        key=('Idle',0) if j< -2 or j>6 else ('Scream Start',j+2) if j<0 else (('Scream End' if j==6 else 'Scream')+(' 2' if dark else ''),j%6)
        pixels,x,y,_=raw[key]
        src=Image.fromarray(pixels)
        for title,pic,loc in [('原版',src,(72+x,54+y)),('试作',a,(0,0))]:
            cell=Image.new('RGB',(144,180),'#53637a')
            cell.paste(pic,loc,pic)
            ImageDraw.Draw(cell).text((72,166),('黑吼' if dark else '普通')+' · '+title,anchor='mm',font=nail.font(12),fill='white')
            row.append(cell)
        p=back.copy()
        fx=effect(j,dark)
        p.paste('#53c88b' if dark else '#98ffcf',(0,0,W,H),fx.getchannel('A').filter(ImageFilter.GaussianBlur(19)).point(lambda v:v//2))
        p.paste(fx,mask=fx)
        if dark and 0<=j<6:
            p.paste('#7aeab6',(200,416,344,576),a.getchannel('A').filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(5)))
        p.paste(a,(200,416),a)
        pair.append(p)
    seq.append(panel(pair))
    detail.append(panel(row).resize((1152,360),Image.Resampling.NEAREST))
    if j==3:seq[-1].save(out/'peak.png')
save('release',seq,50)
save('slow',seq,150)
save('poses',detail,180)
page=Image.new('RGB',(1152,360*5))
for i,j in enumerate([-2,-1,0,1,3]):page.paste(detail[j+6],(0,360*i))
page.resize((768,1200)).save(out/'check.png')

