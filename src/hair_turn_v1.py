from pathlib import Path
import sys,csv,runpy
from PIL import Image,ImageDraw
import numpy as np
import nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
from native_v1 import read_clips
game=Path(sys.argv[1])
dest=Path(sys.argv[2])
base=Path(str(dest).replace('test25','test22'))
prev=Path(str(dest).replace('test25','test24'))
out=Path('result_show/1.0/hair-25')
out.mkdir(exist_ok=True,parents=True)
def run(file,src,sub):
    sys.argv=[file,str(game),str(dest),str(src),str(out/sub)]
    return runpy.run_path(str(Path('src')/file))
arts=run('nail_arts_v1.py',base,'arts')
dream=run('dream_nail_v1.py',dest,'dream')
page=Image.open(dest/'Hazel.png').convert('RGBA')
old=Image.open(prev/'Hazel.png')
assert (dest/'Hazel.tsv').read_bytes()==(prev/'Hazel.tsv').read_bytes()
rows={(k.split('|')[0],int(k.split('|')[1])):tuple(map(int,v)) for k,*v in csv.reader((dest/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
def tile(a,k):
 x,y,w,h,u,v=rows[k]
 return a.crop((x,y,x+w,y+h))
# Guard against painting over any later costume revision or unrelated shared tile.
for seq in nail.timelines[:2]:
 for z,j,i in seq:
    yaw=nail.swing_yaw.get((z,j))
    if yaw is None:continue
    k=(nail.names[z],i)
    x,y,w,h,u,v=rows[k]
    def grade(im):return internal(outline(cool(im)))
    assert all(r[:2]!=(x,y) or key[0]==k[0] for key,r in rows.items())
    page.paste(grade(nail.poses_out[z][j]),(x,y))
page.save(dest/'Hazel.png')
changed=[k for k in rows if tile(page,k).tobytes()!=tile(old,k).tobytes()]
print('changed',changed)
refs={**arts['raw'],**dream['raw'],**nail.raw}
clips={**arts['clips'],**dream['clips'],**nail.clips}
def compare(k):
    arr,x,y,_=refs[k]
    width=236
    pic=Image.new('RGB',(3*width,166),'#52637c')
    for col,title in enumerate(['Original','Test 24','Test 25']):
        panel=Image.new('RGBA',(width,160))
        if col==0:panel.alpha_composite(Image.fromarray(arr),(118+x,54+y))
        else:
            u,v=rows[k][-2:];panel.alpha_composite(tile(old if col==1 else page,k),(118-u,54-v))
        pic.paste(panel,(col*width,0),panel)
        ImageDraw.Draw(pic).text((col*width+7,149),title+'   '+k[0]+' %02d'%k[1],fill='white')
    return pic
for title,ns in [('dream',['DN Slash Antic','DN Slash']),('arts',['NA Big Slash','NA Dash Slash','NA Cyclone Start','NA Cyclone','NA Cyclone End']),('slash',['Slash','SlashAlt'])]:
    ks=[(n,i) for n in ns for i in range(len(clips[n]['frames']))]
    pics=[compare(k) for k in ks]
    for rate in (1,3):
        times=np.cumsum([0]+[rate*1000/clips[n]['fps'] for n,i in ks])
        delay=np.diff(np.rint(times/10).astype(int)*10).tolist()
        delay[-1]+=350
        pics[0].save(out/(title+('' if rate==1 else '-slow')+'.gif'),save_all=True,append_images=pics[1:],duration=delay,loop=0,disposal=2)
    if title=='dream':
        sheet=Image.new('RGB',(708,166*6))
        for j,i in enumerate([0,1,2,4,6,8]):sheet.paste(compare(('DN Slash',i)),(0,j*166))
        sheet.save(out/'turn.png')

