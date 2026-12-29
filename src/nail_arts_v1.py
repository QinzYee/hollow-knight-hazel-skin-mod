from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import sys,csv,math
import numpy as np
from scipy import ndimage as nd
out=Path(sys.argv[4]) if len(sys.argv)>4 else Path('result_show/1.0/arts-23')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[102,149,109,107,108])
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
S=rig.S
dest=Path(sys.argv[2])
prev=Path(sys.argv[3])
# Head centre, lean, horn spread, gaze, head turn, hair angle; hip offset, hem, bank, foot contact.
poses=[
 (-10,28,-19,.66,[(-20,11,2),(-5,7,6)],'side',-12,17,76,4,87),
 (-20,48,-19,.65,[(-20,10,2),(-7,7,5)],'side',-48,22,78,7,87),
 (-23,43,-17,.60,[(-20,10,2),(-8,7,5)],'side',-60,24,77,7,87),
 (-62,41,-16,.74,[(-13,8,4)],'side',-66,25,72,10,81),
 (-57,37,-17,.48,[(-12,7,4)],'side',-58,22,73,8,83),
 (-53,37,-15,.32,[(-18,7,3)],'side',-52,20,73,8,83),
 (-45,35,-16,.36,[(-17,7,3)],'side',-38,19,74,6,85),
 (-30,29,-8,.82,[(-21,10,3),(-5,6,6)],'side',-25,14,75,4,87),
 (-62,40,-13,.62,[(-13,8,4)],'side',-73,26,73,9,83),
 (-54,38,-12,.57,[(-10,7,5)],'side',-69,25,72,8,82),
 (-46,34,-12,.34,[(-18,7,3)],'side',-54,22,72,7,82),
 (-34,32,-16,.35,[(-17,7,3)],'side',-38,18,72,5,82),
 (-23,24,-7,.83,[(-21,10,3),(-5,6,6)],'side',-18,12,71,3,82),
 (-5,25,-4,.80,[(-19,8,3),(-1,6,6)],'side',-4,6,78,1,88),
 (-16,43,-11,.80,[(-20,13,4),(6,15,6)],'side',-52,21,76,7,86),
 (-18,49,-11,.80,[(-18,13,4),(5,16,6)],'side',-69,22,77,7,87),
 (-13,26,-9,.53,[(-15,7,4)],'side',-67,14,77,7,89),
 (6,19,5,1.12,[(-17,4,4),(8,5,6)],'back',32,-4,76,-5,87),
 (-4,17,-12,1.02,[(2,5,6),(20,2,3)],'back',49,-8,76,-7,88),
 (-7,17,4,1.10,[],'tumble',0,-5,76,-5,87),
 (-13,28,-11,.42,[(-18,7,3)],'side',-36,11,76,6,88),
 (-16,43,-11,.80,[(-19,13,4),(6,15,6)],'side',-44,19,78,6,88),
 (-17,41,-11,.77,[(-19,10,3),(2,7,5)],'side',-28,17,78,4,89),
 (-16,27,-6,.82,[(-21,10,3),(-5,6,6)],'side',-16,13,74,3,85)]
# Nail guard and tip in actor coordinates; 1 crosses in front of the face.
weapons={3:(-80,70,21,-8,1),4:(-22,34,17,-14,0),5:(-21,34,10,-15,0),
 6:(-14,35,11,-3,0),9:(-46,36,63,43,1),10:(-17,41,51,30,0),11:(-6,24,12,44,0),
 14:(25,39,55,16,0),15:(22,39,84,35,0),16:(-42,42,-104,33,0),
 17:(24,47,96,49,0),19:(-33,43,-95,41,0),20:(1,49,44,17,1),21:(8,43,37,6,0)}
def render(j):
    cx,cy,roll,spread,eyes,view,lag,hx,hy,k,f=poses[j]
    tucked=j in (14,15,21)
    im=Image.new('RGBA',rig.SIZE)
    nx=round(hx*.41)
    ny=min(hy-18,cy+16)
    if j in (17,18,19):ny=cy+16
    dx=1 if hx>=0 else -1
    reach=16 if j in (1,2,3,8,9,10,14,15,16,21) else 10
    feet=[(-10,-10),(9,-10),(reach-2,0),(reach,f-hy-1),(reach-7,5),(0,3),(-3,f-hy),(-10,f-hy-4),(-11,0)]
    if j in (4,5,6,11,14,15,21,22):
        feet=[(-10,-10),(9,-9),(16,0),(17,8),(9,4),(-2,3),(1,f-hy),(-8,f-hy-1),(-11,2)]
    elif j in (13,17,18,19):
        feet=[(-9,-9),(9,-9),(8,4),(5,f-hy),(1,6),(0,3),(-4,f-hy-1),(-8,5)]
    elif j in (1,2,3,8,9,10):
        feet=[(-11,-8),(9,-11),(17,0),(21,f-hy),(11,5),(1,3),(-1,f-hy),(-9,f-hy-2),(-11,1)]
    rig.contour(ImageDraw.Draw(im),[(hx+dx*x,hy+y) for x,y in feet],nail.ink)
    mid=(hx+nx)/2
    nail.draw_coat(im,'rear' if j in (18,19,20) else view,ny,-k*.025,(nx,mid-16,mid+16,hy,k),(hx-18,hx+18))
    gaze=[(x,y+cy,w,4 if tucked else 8) for x,y,w in eyes]
    if j==18:
        head=Image.new('RGBA',rig.SIZE)
        nail.draw_head(head,(0,cy,-roll,spread,[(-x,y,w,h) for x,y,w,h in gaze],'side'),-49,.68)
        im.alpha_composite(head.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    else:
        turn={1:5,2:8,3:17,4:23,5:52,6:42,8:15,9:18,10:51,11:40,16:29,20:43}
        nail.draw_head(im,(0,cy,roll,spread,gaze,view),lag,.51 if tucked else (.68 if j in (17,19) else 1),turn.get(j))
    dst=Image.new('RGBA',(240*S,160*S))
    def blade():
        x,y,X,Y,front=weapons[j]
        layer=Image.new('RGBA',dst.size)
        if j in (3,9):
            # The crossing frames show a foreshortened moving blade, no visible grip.
            ax,ay=(x-15,y+6) if j==3 else (x-4,y)
            length=math.hypot(X-ax,Y-ay)
            def pos(t,b):
                return (round((120+ax+(X-ax)*t-(Y-ay)*b/length)*S),
                        round((54+ay+(Y-ay)*t+(X-ax)*b/length)*S))
            pen=ImageDraw.Draw(layer)
            for thick,col in [(1,'#201b26'),(.68,'#b5adbd')]:
                pen.polygon([pos(u,v*thick) for u,v in [(0,0),(.22,-5),(.51,-7),(.87,-4),(1,0),(.7,4),(.36,6),(.15,3)]],fill=col)
            pix=np.array(layer)
            fade=np.clip((np.arange(layer.width)/S-120-ax)/27,0,1)
            pix[:,:,3]=(pix[:,:,3]*fade).astype('uint8')
            layer=Image.fromarray(pix)
        else:
            nail.nail(layer,(x+24,y,X+24,Y,front))
        dst.alpha_composite(layer)
    if j in (0,7,12,13,23):
        grip=Image.new('RGBA',rig.SIZE)
        rig.back_grip(ImageDraw.Draw(grip),nx+17,ny+12,-5)
        dst.alpha_composite(grip,((120+cx-72)*S,0))
    if j in weapons and not weapons[j][-1]:blade()
    dst.alpha_composite(im,((120+cx-72)*S,0))
    if j in weapons and weapons[j][-1]:blade()
    return internal(outline(cool(dst.convert('RGBa').resize((240,160),Image.Resampling.LANCZOS).convert('RGBA'))))
base=Image.open(prev/'Hazel.png')
page=Image.new('RGBA',(4096,base.height))
page.paste(base,(0,0))
rows=list(csv.reader((prev/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
assert len(rows)==651 and len(raw)==len(poses)
pairs={}
sheet=Image.new('RGB',(3*480,8*164),'#54647a')
for j,(key,(arr,x,y,s)) in enumerate(raw.items()):
    n,i=key
    im=render(j)
    l,t=3588+j%2*248,4+j//2*168
    page.paste(im,(l,t))
    rows.append([f'{n}|{i}|{s}',l,t,240,160,120,54])
    pair=Image.new('RGB',(480,164),'#54647a')
    ref=Image.fromarray(arr)
    pair.paste(ref,(120+x,54+y),ref)
    pair.paste(im,(240,0),im)
    ImageDraw.Draw(pair).text((6,148),f'{n} {i:02}                                                        Hazel',fill='white')
    sheet.paste(pair,(j%3*480,j//3*164))
    pairs[key]=pair
    assert min(im.getbbox())>0 and im.getbbox()[2]<240 and im.getbbox()[3]<160
sheet.save(out/'pairs.png')
for title,order in [('great',[0]),('dash',[1]),('cyclone',[2,3,3,3,4])]:
    seq=[(n,i) for z in order for n in [list(clips)[z]] for i in range(len(clips[n]['frames']))]
    pics=[pairs[k].resize((720,246)) for k in seq]
    for rate in [1,3]:
        times=np.cumsum([0]+[rate*1000/clips[n]['fps'] for n,i in seq])
        delay=np.diff(np.rint(times/10).astype(int)*10).tolist()
        delay[-1]+=420
        pics[0].save(out/(title+('' if rate==1 else '-slow')+'.gif'),save_all=True,append_images=pics[1:],duration=delay,loop=0,disposal=2)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
print(len(rows))

