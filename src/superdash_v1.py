from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import sys,csv,math
import numpy as np
from scipy import ndimage as nd
flight_only='--flight52' in sys.argv
out=Path('result_show/1.0/dash-52' if flight_only else 'result_show/1.0/sd-19')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[84,87,85,90,95,96])
def stock(k):
 a,x,y,_=raw[k];t=Image.new('RGBA',(192,180));t.alpha_composite(Image.fromarray(a),(96+x,54+y));return t
import motion_v1 as rig, nail_v1 as nail
from cool_v1 import cool
dest=Path(sys.argv[2])
keys=list(raw)
assert len(keys)==34
grub=Image.open(rig.ROOT/'art/v0.5.12/grub-body.png').convert('RGBA')
def grub_body(im,x,y,w,h,angle=0,mirror=False):
    part=grub.resize((round(w*rig.S),round(h*rig.S)),Image.Resampling.LANCZOS)
    if mirror: part=part.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    part=part.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    u,v=rig.point(x,y)
    im.alpha_composite(part,(u-part.width//2,v-part.height//2))
def render(j):
    if 8<=j<12:j=11-j
    wall=j==16 or j>=25
    fly=12<=j<=15
    if j<8:
        ex,ey=[(-2,28),(-4,30),(-5,35),(-6,40),(-6,41),(-6,42),(-7,42),(-6,42)][j]
        foot=87+(j==6)
        hx,hy=4+min(j,3)*.35,foot-9
        lag=[0,-5,-15,-32,-49,-54,-61,-53][j]
        roll=-min(15,j*5)
    elif wall:
        t=0 if j==16 else j-24
        ey=[26,28,33,34,33,34,34,35,36,34][t]
        ex=-6 if t==0 else -5
        foot=[90,86,85,86,85,87,86,85,86,86][t]
        hx,hy=1,foot-10
        lag=[-17,-6,-12,-17,-22,-26,-38,-56,-58,-51][t]
        roll=5
    elif fly:
        ex,ey=-27-j%2,36
        hx,hy=19,[54,52,56,51][j-12]
        lag=[-76,-82,-73,-81][j-12]
        roll=-8
    else:
        t=j-17
        ex,ey=[(5,46),(24,47),(13,40),(-4,35),(-6,26),(-13,24),(-14,23),(-16,22)][t]
        foot=[87,86,83,82,81,85,84,82][t]
        hx,hy=[14,9,2,-3,1,4,3,1][t],foot-10
        lag=[-60,-22,11,20,6,-22,-39,-43][t]
        roll=[-14,-21,-17,-12,-9,-7,-4,-4][t]
    im=Image.new('RGBA',rig.SIZE)
    pen=ImageDraw.Draw(im)
    cx=8 if wall else ex+5
    nx,ny=(cx,ey+14) if not fly else (-14,46)
    if fly or j in (17,18):
        # v0.5.12 pulse and compressed brake, registered to the new jaw.
        if fly:
            w,h,angle=[(77,33,-5),(85,31,-1),(91,30,3),(83,32,0)][j-12]
            grub_body(im,cx-9+w/2,50,w,h,angle)
        else:
            grub_body(im,24 if j==17 else 33,66,60 if j==17 else 52,37,8 if j==17 else 14)
    else:
        if j==19:
            hx=nx-13
            ny=ey+10
        if wall or j<8:
            # Keep both roots inside the plaid hem and bend at the ankle only.
            shift=-3 if wall else 0
            rig.contour(pen,[(hx-7,hy-7),(hx+7,hy-7),(hx+7+shift,foot-5),
                (hx+4+shift,foot),(hx+1+shift,foot-3),(hx+shift,foot-7),
                (hx-3+shift,foot-1),(hx-5+shift,foot),(hx-8+shift,foot-6)],nail.ink)
        else:
            s=-7 if j in (19,20) else 1
            rig.contour(pen,[(hx-12,hy-10),(hx+10,hy-9),(hx+8+s,foot-6),(hx+5+s,foot),(hx+1+s,foot-3),(hx+s,foot-7),(hx-3+s,foot-1),(hx-6+s,foot),(hx-10+s,foot-6)],nail.ink)
        rig.carry(im,(nx,ny),(.074,-.006 if not wall else .007),((hx-nx-1)/540,(hy-ny)/540),(nx+8,ny+6,-18) if j in (18,19) else (nx+18,ny+11,5))
    eyes=[(ex,ey,6,7),(ex+26,ey+2,5,7)] if wall else [(ex-18,ey+3,3,7),(ex,ey,6,8)]
    if fly:
        # Project both eyes in the same rotated skull coordinates as the horns.
        c,s=math.cos(math.radians(roll)),math.sin(math.radians(roll))
        eyes=[(cx+x*c-4*s,ey-6+x*s+4*c,w,h) for x,w,h in [(-19.6,2.5,7.1),(-5.2,5.6,8.5)]]
    nail.draw_head(im,(cx,ey-6,roll,1.12 if wall else .76,eyes,'back' if wall else 'side'),lag,.80 if wall else 1)
    return cool(rig.resolve(im))
if flight_only:
    from outline_v1 import outline
    from inner_ink_v1 import internal
    for j in range(12,16):
        assert keys[j]==('SD Dash',j-12)
        internal(outline(render(j))).save(out/f'flight{j-12}.png')
    sys.exit()
frames=[render(j) for j in range(34)]
old=Image.open(dest/'Hazel.png')
rows=list(csv.reader((dest/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))[:440]
assert len(rows)==440 and old.height in (2664,3000)
page=Image.new('RGBA',(old.width,3000))
page.paste(old.crop((0,0,old.width,2664)))
sheet=Image.new('RGB',(4*336,9*162),'#53637a')
pairs=[]
for j,(n,i) in enumerate(keys):
    x,y=4+j%20*152,2668+j//20*168
    im=frames[j]
    page.paste(im,(x,y))
    rows.append([f'{n}|{i}|{raw[n,i][3]}',x,y,144,160,72,54])
    pair=Image.new('RGB',(336,162),'#53637a')
    ref=stock((n,i))
    pair.paste(ref,(-12,0),ref)
    pair.paste(im,(180,0),im)
    ImageDraw.Draw(pair).text((5,147),f'{n} {i:02}                           Hazel',fill='white')
    sheet.paste(pair,(j%4*336,j//4*162))
    pairs.append(pair.resize((672,324)))
sheet.save(out/'pairs.png')
for name,seq in [('flight',list(range(8))+[4,5,6,7]*2+[12,13,14,15]*4+list(range(17,25))),('wall',[12,13,14,15]*3+[16]+list(range(25,34))+[30,31,32,33]*2),('cancel',list(range(8))+list(range(8,12)))]:
    pics=[pairs[j] for j in seq]
    times=np.cumsum([0]+[350 if j==16 else 1000/clips[keys[j][0]]['fps'] for j in seq])
    duration=np.diff(np.rint(times/10).astype(int)*10).tolist()
    duration[-1]+=400
    pics[0].save(out/(name+'.gif'),save_all=True,append_images=pics[1:],duration=duration,loop=0,disposal=2)
page.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
print(len(rows),[j for j,f in enumerate(frames) if 0 in f.getbbox() or f.getbbox()[2]==144 or f.getbbox()[3]==160])

