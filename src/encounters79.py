"""Read the two independent animation libraries in their original pivot space."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

game, target, out = map(Path,sys.argv[1:4])
version = int(sys.argv[4])
gen = TypeTreeGenerator('6000.0.61f1')
gen.load_local_dll_folder(str(game/'Managed'))

def library(level, libid, collection, slots):
    fn = f'sharedassets{level}.assets'
    env = UnityPy.load(str(game/fn))
    env.typetree_generator = gen
    objects = next(a for a in env.assets if a.name == fn).objects
    data = objects[collection].read_typetree()
    clips = objects[libid].read_typetree()['clips']
    textures = {}
    result = {}
    for slot in slots:
        clip = clips[slot]
        for frame in clip['frames']:
            assert frame['spriteCollection']=={'m_FileID':0,'m_PathID':collection}
            sid = frame['spriteId']
            d = data['spriteDefinitions'][sid]
            tid = data['textures'][d['materialId']]['m_PathID']
            if tid not in textures:
                textures[tid] = objects[tid].read().image.convert('RGBA')
            tex = textures[tid]
            xy = np.array([(p['x'],-p['y']) for p in d['positions']])*64
            uv = np.rint(np.array([(p['x'],1-p['y']) for p in d['uvs']])*tex.size).astype(int)
            x,y = np.rint(xy.min(0)).astype(int)
            X,Y = np.rint(xy.max(0)).astype(int)
            yy,xx = np.mgrid[y:Y,x:X]
            mat = np.linalg.lstsq(np.c_[xy,np.ones(len(xy))],uv,rcond=None)[0]
            u,v = np.floor(np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@mat).astype(int).transpose(2,0,1)
            crop = np.array(tex.crop((*uv.min(0),*uv.max(0))))
            sprite = Image.fromarray(crop[v-uv[:,1].min(),u-uv[:,0].min()])
            result.setdefault(sid,(sprite,int(x),int(y),d['name'],clip['fps']))
    return result

nosk = library(290,94,92,range(21))
rad = library(407,264,267,[53,54,55,39])

import csv
from native_v1 import read_clips
from PIL import ImageFilter
from tempfile import TemporaryDirectory

rad_ids = [273,284,270,275,278,282,271,272,280,283]
nosk_ids = list(range(19,25))
wardrobe=list(range(25,53))+list(range(19))
if version>=78:
    import nosk_clothes

with (out/'rules.tsv').open('w', encoding='utf8') as checks:
    for scenes, actor, parent, collection, data, ids, start, minimum in [
        (['Deepnest_32','GG_Nosk','GG_Nosk_V'],'Mimic Spider','','Mimic Spider',nosk,nosk_ids,0,78),
        (['Dream_Final_Boss','GG_Radiance'],'Knight Split','Death','Radiance Cln',rad,rad_ids,6,79)]:
        for scene in scenes:
            for sid,(_,_,_,name,_) in data.items():
                index = start+ids.index(sid) if sid in ids and version>=minimum else -1
                if data is nosk and version>=78 and sid in wardrobe: index=16+wardrobe.index(sid)
                print(scene,actor,parent,collection,name,index,sep='\t',file=checks)

atlas = Image.open(target/'Hazel.png')
table = {r[0]:list(map(int,r[1:])) for r in csv.reader(
    (target/'Hazel.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t')}
clips,hero = read_clips(game,[0,13,4,2])
def hero_cel(clip,i):
    pixels,dx,dy,sprite = hero[clip,i]
    x,y,w,h,u,v = table[f'{clip}|{i}|{sprite}']
    return (Image.fromarray(pixels),dx,dy), (atlas.crop((x,y,x+w,y+h)),-u,-v)

def compare(label,old,new,pivot=(112,100)):
    height=304 if label.startswith('Radiance') else 252
    frame=Image.new('RGB',(448,height),'#4a607a')
    draw=ImageDraw.Draw(frame)
    for side,(im,x,y) in enumerate([old,new]):
        origin=224*side+pivot[0]
        draw.text((112+224*side,12),('Original' if side==0 else 'Hazel')+'   '+label,anchor='mm')
        frame.paste(im,(origin+int(x),pivot[1]+int(y)),im)
    return frame

def review(name,frames,rates,cols):
    sheet=Image.new('RGB',(448*cols,frames[0].height*((len(frames)+cols-1)//cols)),'#4a607a')
    for j,p in enumerate(frames):
        sheet.paste(p,(448*(j%cols),p.height*(j//cols)))
    sheet.save(out/(name+'.png'))
    frames=[p.resize((896,p.height*2),Image.Resampling.NEAREST) for p in frames]
    for scale in [1,4]:
        t=0
        durations=[]
        for hz in rates:
            before=round(t)
            t+=scale*100/hz
            durations.append((round(t)-before)*10)
        frames[0].save(out/f'{name}-{scale}x.gif',save_all=True,append_images=frames[1:],
                       duration=durations,loop=0,disposal=2,optimize=False)

samples=[]
rates=[]
for clip in ['Idle','LookUp','Run','Airborne']:
    for i in range(len(clips[clip]['frames'])):
        samples.append(compare(f'{clip} {i:02}',*hero_cel(clip,i)))
        rates.append(clips[clip]['fps'])
review('decoys',samples,rates,4)
if version==77:
    sys.exit(0)

import motion_v1 as rig
with TemporaryDirectory() as scratch:
    previous=rig.NATIVE
    rig.NATIVE=Path(scratch)
    import nail_v1 as artist
    rig.NATIVE=previous
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal

rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
S=rig.S
page=Image.new('RGBA',(800,864))

def finish(fig):
    return internal(outline(cool(rig.resolve(fig))))

def store(index, sprite, x, y):
    anchor=(112,8) if index<6 else (96,76)
    cell=Image.new('RGBA',(192,208))
    u,v=anchor[0]+x,anchor[1]+y
    l,t,r,b=sprite.getbbox()
    assert 0 < u+l < u+r < 192 and 0 < v+t < v+b < 208, (index,u+l,v+t,u+r,v+b)
    cell.alpha_composite(sprite,(u,v))
    page.paste(cell,(4+index%4*200,4+index//4*216))

def head(angle,eyes,lag,view='side',spread=.86,depth=1,yaw=0):
    layer=Image.new('RGBA',rig.SIZE)
    artist.draw_head(layer,(0,0,angle,spread,eyes,view),lag,depth,yaw)
    return layer

def uniform(hem,feet,roll,span=17,grip=True):
    body=Image.new('RGBA',rig.SIZE)
    pen=ImageDraw.Draw(body)
    rig.contour(pen,feet,artist.ink)
    if grip:
        rig.back_grip(pen,18,30,4)
    coat=Image.new('RGBA',rig.SIZE)
    artist.draw_coat(coat,'side',13,0,(0,-14,14,hem,0),(-span,span))
    body.alpha_composite(coat)
    return body.rotate(-roll,center=rig.point(0,0),resample=Image.Resampling.BICUBIC)

# The separate Knight Idle child is (-.46,-1.45) in the boss's local space.
idle,ax,ay=hero_cel('Idle',0)[1]
for j in (0,1):
    store(j,idle,ax-29,ay+93)
# Keep the registered Idle torso including the weapon, waist and foot contacts.
# The lower centre of the mask sits directly on the collar in every pose.
torso=idle.crop((0,98,144,160))
for j,(cx,cy,angle,lag) in enumerate([(-26,115,-16,12),(-26,115,-43,21),
                                      (-26,115,-43,15),(-26,115,-43,12)],2):
    fig=Image.new('RGBA',rig.SIZE)
    eyes=[(-11,13,5.6,7.9),(10,7,5.9,8.1)] if j==2 else [(-4,14,6.1,8.3),(12,0,5.3,7.9)]
    face=head(angle,eyes,lag,'back',.98,.87 if j==2 else .95,36 if j==2 else 50)
    if j==2:
        face=face.filter(ImageFilter.GaussianBlur(1.25*S))
    fig.alpha_composite(face)
    composed=Image.new('RGBA',(144,160))
    composed.alpha_composite(torso,(72+ax-29-cx,54+ay+93+98-cy))
    composed.alpha_composite(finish(fig))
    store(j,composed,cx-72,cy-54)

if version>=79:
    # The dark band travels with the head. Preserve the ink and eye shapes
    # under the shadow while the player's own outfit recedes into black.
    def eclipse(im,angle,midpoint):
        y,x=np.indices((im.height,im.width))
        a=np.radians(angle)
        local=(y-54)*np.cos(a)-(x-72)*np.sin(a)
        light=np.clip((midpoint+17-local)/34,0,1)
        light=light**2*(3-2*light)
        rgba=np.array(im)
        rgba[:,:,:3]=(rgba[:,:,:3]*(.09+.91*light[:,:,None])).astype('uint8')
        return Image.fromarray(rgba)
    # Head centre, head tilt, body roll, skirt length, curl lag and shadow.
    keys=[(5,25,-19,-44,47,-41,0),(8,19,-7,-10,43,-14,-2),
          (8,17,12,18,47,-10,-3),(8,18,12,12,48,-6,-5),
          (8,18,12,9,47,-4,-6),(8,18,12,13,48,-7,-6),
          (8,18,12,17,47,-9,-5),(8,18,12,14,47,-7,-4),
          (8,18,12,12,47,-5,-4),(8,18,12,10,44,-5,-5)]
    for j,(cx,cy,angle,tilt,hem,lag,mid) in enumerate(keys):
        reach=[60,51,60,60,58,60,60,59,58,55][j]
        feet=[(-11,hem-10),(11,hem-10),(9,reach-3),(5,reach),(1,reach-7),
              (-4,reach-1),(-9,reach-2)]
        fig=uniform(hem,feet,tilt,17 if j!=1 else 20)
        if j==0:
            trail=Image.new('RGBA',rig.SIZE)
            for offset in range(16,0,-2):
                shadow=fig.copy()
                shadow.putalpha(shadow.getchannel('A').point(lambda v:v//6))
                trail.alpha_composite(shadow,(offset*S,offset*S))
            trail=trail.filter(ImageFilter.GaussianBlur(2*S))
            trail.alpha_composite(fig)
            fig=trail
        eyes=[(1,15,6,7.4),(14,6,4,7)] if j==0 else [(-7,14,6,7),(13,11,5,6.6)] if j==1 else [(-8,12,6,7),(12,14,5.5,6.6)]
        # Frontal yaw projects the tie behind the mask, independent of roll.
        face=head(angle,eyes,lag,'back',1.04,.64 if j>0 else .79,66 if j==0 else 50)
        fig.alpha_composite(face)
        store(6+j,eclipse(finish(fig),angle,mid),cx-72,cy-54)
dressed=nosk_clothes.assemble(nosk,game,target,out,wardrobe,idle,gen,version)
page.save(target/'Encounters.png')
page=Image.open(target/'Encounters.png')
def from_page(i):
    x=4+i%4*200
    y=4+i//4*216
    return (page.crop((x,y,x+192,y+208)), -112, -8) if i<6 else (page.crop((x,y,x+192,y+208)), -96, -76)

def sequence(name,original,ids,first,count,pivot,cols):
    frames=[]
    rates=[]
    for j,sid in enumerate(ids):
        im,x,y,s,hz=original[sid]
        before=(im,x,y)
        after=from_page(first+j) if j<count else dressed[sid] if name=='Nosk' and sid in dressed else before
        frames.append(compare(f'{name}  {sid}',before,after,pivot))
        rates.append(hz)
    if name=='Nosk':
        rates[0]=2
    else:
        rates[0]=12
    review(name,frames,rates,cols)
sequence('Nosk',nosk,nosk_ids+[25,26,27],0,6,(119,57),3)
if version>=79:
    sequence('Radiance',rad,rad_ids+[279,274],6,10,(112,142),3)

# Comparison only. This order samples the clips without driving the FSM.
def preview_mimic():
    frames=[]
    ids=list(range(19,51))+[0,1,2,1,0,51,52]+list(range(9,15))*2+[6,7,8,0,1,2,15,16,17,18,3,4,5]
    for sid in ids:
        src,x,y,_,_=nosk[sid]
        new=from_page(sid-19) if 19<=sid<=24 else dressed[sid]
        frame=Image.new('RGB',(1088,608),'#687886')
        for k,(p,dx,dy) in enumerate(((src,x,y),new)):
            frame.paste(p,(272+544*k+dx,374+dy),p)
            ImageDraw.Draw(frame).text((272+544*k,18),('Original   ' if k==0 else 'Hazel   ')+str(sid),anchor='mm')
        frames.append(frame)
    frames[0].save(out/'nosk-review.gif',save_all=True,append_images=frames[1:],
                   duration=[600]+[210]*(len(frames)-1),loop=0,disposal=2,optimize=False)
    alignment=Image.new('RGB',(144*4,160),'#586e85')
    for j,idx in enumerate((1,2,3,5)):
        p,x,y=from_page(idx)
        alignment.paste(p,(j*144+72+26+x, y-37),p)
        guide=ImageDraw.Draw(alignment,'RGBA')
        guide.line((j*144+72,0,j*144+72,159),fill=(255,200,88,160))
        guide.text((j*144+4,4),str(19+idx))
    alignment.resize((1152,320),Image.Resampling.NEAREST).save(out/'axis.png')
preview_mimic()
if version>=80:
    # Same registration and exposure for both builds, including the loop seam.
    original=Image.open(out.parent/'encounters-79'/'uniform.png') if (out.parent/'encounters-79'/'uniform.png').exists() else None
    current=Image.open(out/'uniform.png')
    if original:
        def closeup(sid):
            j=wardrobe.index(sid)
            x,y=j%8*154,j//8*154
            row=Image.new('RGB',(304,172),'#243444')
            for k,page in enumerate((original,current)):
                row.paste(page.crop((x,y,x+152,y+152)),(k*152,20))
                ImageDraw.Draw(row).text((k*152+76,10),f'Test {79+k}   /   {sid}',anchor='mm')
            return row.resize((608,344),Image.Resampling.NEAREST)
        def loop(name,ids):
            frames=[closeup(i) for i in ids]
            frames[0].save(out/(name+'.gif'),save_all=True,append_images=frames[1:],duration=260,loop=0,disposal=2,optimize=False)
        loop('run',[9,10,11,12,13,14])
        loop('reveal',range(33,51))
        sheet=Image.new('RGB',(1216,688))
        for j,sid in enumerate((41,46,50,8)):
            sheet.paste(closeup(sid),(j%2*608,j//2*344))
        sheet.save(out/'repair.png')