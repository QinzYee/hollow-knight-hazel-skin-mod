"""Build the preview atlas from the same renderers used for offline review."""
import sys,csv
from pathlib import Path
from PIL import Image
import motion_v1 as rig
import look_v1 as look
import dash_double_v1 as dash
import wall_v1 as wall
import nail_v1 as nail
import walk_wall_v1 as ww
import map_sprint_v1 as ms
import hurt_v1 as hurt
import focus_v1 as focus
import spell_v1 as spell
frames={k:rig.resolve(im) for k,im in rig.frames.items()}
for dataset in (look.frames,dash.frames,wall.frames):
    for k,im in dataset.items():
        frames.setdefault(k,rig.resolve(im))
for seq in nail.timelines:
    for z,j,i in seq:
        frames[nail.names[z],i]=nail.poses_out[z][j]
frames.update(ww.frames)
frames.update(ms.frames)
frames.update(hurt.frames)
frames.update(focus.frames)
frames.update(spell.frames)
dest=Path(sys.argv[2])
atlas=Image.new('RGBA',(3584,2304))
slots={}
rows=[]
left=top=4
with (rig.ROOT/'docs/v1.0/frames.csv').open(encoding='utf-8-sig') as f:
    source={(r['clip'],int(r['frame'])):r['sprite'] for r in csv.DictReader(f) if r['library']=='20600'}
for (clip,i),im in sorted(frames.items()):
    assert im.size in [(144,160),(192,160)] and im.getbbox()
    key=(im.size,im.tobytes())
    if key not in slots:
        if left+im.width+4>atlas.width:
            left=4
            top+=168
        slots[key]=(left,top)
        left+=im.width+8
    x,y=slots[key]
    assert y+160<atlas.height
    atlas.paste(im,(x,y))
    rows.append((clip+'|'+str(i)+'|'+source[clip,i],x,y,im.width,160,im.width//2,54))
atlas.save(dest/'Hazel.png')
with (dest/'Hazel.tsv').open('w',encoding='utf-8',newline='') as f:
    csv.writer(f,delimiter='\t').writerows(rows)
with Image.open(dest/'Hazel.png') as a:
    for row,im in zip(rows,[frames[k] for k in sorted(frames)]):
        _,x,y,w,h,*_=row
        assert a.crop((x,y,x+w,y+h)).tobytes()==im.tobytes()
print(len(rows),len(slots),sorted(set(k[0] for k in frames)))


