from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import sys,csv,math
import numpy as np
from scipy import ndimage as nd
out=Path('result_show/1.0/cloth-29')
out.mkdir(parents=True,exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[36,201,202,104,199])
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
S=rig.S
W,H,U,V=144,160,72,54
unique={v[3]:v for v in raw.values()}
names=list(unique)
assert len(names)==18
def sample(data):
    a,x,y,s=data
    solid=a[:,:,3]>128
    m,_=nd.label(solid&(a[:,:,0]>165))
    face=m==np.bincount(m.ravel())[1:].argmax()+1
    holes,num=nd.label(nd.binary_fill_holes(face)&~face)
    eyes=sorted((float(u+x),float(v+y)) for v,u in nd.center_of_mass(holes>0,holes,range(1,num+1)))
    v,u=np.where(face)
    return eyes,int(v.min()+y),int(v.max()+y),int(np.where(solid)[0].max()+y)
# The grip comes round the shoulder before the full back is visible.
def carried(im,j,x,y):
    d=ImageDraw.Draw(im)
    angle=math.radians(60 if j==1 else 31)
    c,s=math.cos(angle),math.sin(angle)
    def pt(u,v):return rig.point(x+c*u-s*v,y+s*u+c*v)
    length=36 if j==1 else 53
    def bar(start,end,r,color):
        d.polygon([pt(start,-r),pt(end,-r),pt(end,r),pt(start,r)],fill=color)
    # The inset metal stops before the end cap, even at 60 degrees.
    bar(-15,1,4.4,nail.ink)
    bar(-12.7,0,2.1,'#a49aae')
    for pos in [-10,-6]:
        d.line([pt(pos,-2),pt(pos,2)],fill='#524a60',width=S)
    for color,off in [(nail.ink,0),('#b6aabd',2)]:
        d.polygon([pt(off,-6+off),pt(16,-5+off),pt(length-off*4,0),
                   pt(16,5-off),pt(off,6-off)],fill=color)
    bar(-4,2,7,nail.ink)
    bar(-2.1,.1,4.7,'#d5c7da')
# Left and right toe contacts sampled separately, including the lifted foot.
toes=[(2,86,11,82),(3,86,10,84),(-1,87,8,87),(-1,85,8,86),
      (-1,85,8,86),(-1,87,8,85),(-1,86,9,86),(-1,87,9,85),(-1,87,8,83),(-1,87,8,85),
      (-2,87,7,87),(-3,87,6,87),(-3,87,5,85),(-3,86,5,85),(-2,86,6,83),(-2,86,6,87),(-3,85,5,87),(-3,84,5,87)]
def render(j):
    eyes,top,bottom,foot=sample(unique[names[j]])
    cx=[-3,-6,-2,2,2,2,2,2,2,2,-2,-1,1,1,1,1,1,1][j]
    cy=bottom-22
    bank=[-4,5,3,2,0,-3,-2,1,3,2,-3,-2,2,3,2,-2,-3,-1][j]
    pitch=[-7,-8,-3,0,0,1,1,0,-1,-1,-3,0,1,1,0,-1,0,1][j]
    nx=[1,-1,0,3,3,3,4,4,3,3,1,2,2,2,2,2,1,1][j]
    lx,ly,rx,ry=toes[j]
    assert max(ly,ry)==foot,(j,foot)
    hx=(lx+rx)/2+bank*.28
    ny=cy+15
    hy=foot-10+(cy-19)*.45
    layer=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(layer)
    middle=(lx+rx)*.5
    rig.contour(d,[(lx-6,hy-10),(rx+6,hy-10),(rx+4,ry-6),(rx+1,ry),
                   (rx-2,ry-2),(middle,foot-8),(lx+2,ly-2),(lx-1,ly),(lx-4,ly-6)],nail.ink)
    mid=(nx+hx)*.5
    # Torso trails the head during the turn, with small counter-rotation on each step.
    torso=[68,119,163,175,180,185,187,182,177,174,46,17,5,0,-5,-6,0,5][j]
    uniform=getattr(rig,'school_knit',False)
    radius=16.6-1.7*abs(math.sin(math.radians(torso))) if uniform else 18
    if uniform: hy+=2
    nail.draw_coat(layer,'rear' if j<10 else 'back',ny,bank*.012,(nx,mid-16,mid+16,hy,bank),(hx-radius,hx+radius),turn_deg=torso)
    im=Image.new('RGBA',rig.SIZE)
    if j==0 or j>=10:
        rig.back_grip(ImageDraw.Draw(im),nx+(14 if uniform and j==0 else 17),ny+12,5 if j==0 else 0)
    im.alpha_composite(layer)
    if j==1:carried(im,j,12,47)
    elif j<10 and j>1:carried(im,j,nx-17,ny+15)
    gaze=[(x,y,5 if j==0 else 6.3,8 if j==0 else 7) for x,y in eyes]
    if j==0:gaze=[(-13,25,5,8)]
    if j==10:gaze=[(-17,27,4.5,7.5),(4,27,6,7.5)]
    if j==1:gaze=[(-26,29,2.7,7)]
    spread=[.68,.39,1.26,1.30,1.30,1.3,1.30,1.30,1.30,1.30,.93,1.2,1.3,1.3,1.3,1.3,1.3,1.3][j]
    view='side' if j in (0,10) else ('rear' if j<10 else 'back')
    yaw=[17,61,89,94,94,94,94,94,94,94,-17,-13,-14,-14,-14,-14,-14,-14][j]
    angle=[-5,1,-6,-4,-2,1,3,1,-2,-5,-13,-5,-3,-2,-4,-7,-8,-6][j]
    nail.draw_head(im,(cx,cy,pitch,spread,gaze,view),angle,(cy-top-18)/35,yaw)
    return internal(outline(cool(rig.resolve(im))))
if __name__=='__main__':
    dest=Path(sys.argv[2])
    prev=Path(sys.argv[3])
    page=Image.open(prev/'Hazel.png').convert('RGBA')
    rows=list(csv.reader((prev/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
    assert len(rows)==810
    boxes=[tuple(map(int,r[1:5])) for r in rows]
    slots=[(x,y) for y in [2308,2836,3004,3172,3844] for x in range(4,3950,152)
           if all(x+W+4<=l or x>=l+w+4 or y+H+4<=t or y>=t+h+4 for l,t,w,h in boxes)]
    assert len(slots)>=len(names),len(slots)
    pairs={}
    sheet=Image.new('RGB',(3*336,6*176),'#52647c')
    for j,s in enumerate(names):
        arr,x,y,_=unique[s]
        im=render(j)
        l,t=slots[j]
        assert not page.crop((l-3,t-3,l+W+3,t+H+3)).getbbox()
        assert all(0<q<lim for q,lim in zip(im.getbbox(),(144,160,144,160))),s
        page.paste(im,(l,t))
        pair=Image.new('RGB',(336,176),'#52647c')
        ref=Image.fromarray(arr)
        pair.paste(ref,(84+x,V+y),ref)
        pair.paste(im,(252-U,0),im)
        ImageDraw.Draw(pair).text((6,159),f'Original   {j:02}                               Hazel    {j:02}',fill='white')
        pairs[s]=pair
        sheet.paste(pair,(j%3*336,j//3*176))
    sheet.save(out/'pairs.png')
    for (n,i),(_,_,_,s) in raw.items():
        l,t=slots[names.index(s)]
        rows.append([f'{n}|{i}|{s}',l,t,W,H,U,V])
    for title,ns in [('enter',['Enter']),('exit',['Exit','Exit Door To Idle']),('turn',['TurnToBG','TurnFromBG'])]:
        seq=[]
        for n in ns:
            seq.extend((n,i) for i in range(len(clips[n]['frames'])))
            if n in ('Enter','Exit'):
                seq.extend((n,i) for i in range(clips[n]['loopStart'],len(clips[n]['frames'])))
        pics=[pairs[raw[k][3]].resize((672,352)) for k in seq]
        for rate in (1,3):
            times=np.cumsum([0]+[rate*1000/clips[n]['fps'] for n,i in seq])
            delay=np.diff(np.rint(times/10).astype(int)*10).tolist()
            if title=='turn':delay[2]+=600
            delay[-1]+=400
            pics[0].save(out/(title+('' if rate==1 else '-slow')+'.gif'),save_all=True,append_images=pics[1:],duration=delay,loop=0,disposal=2)
    page.save(dest/'Hazel.png')
    with (dest/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
    print(len(rows),len(names))
    
