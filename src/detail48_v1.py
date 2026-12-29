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
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
# Equal-scale face and hand checks on the actual packaged artwork.
detail=Image.new('RGB',(1008,710),'#142139')
d=ImageDraw.Draw(detail)
for k,v in enumerate(['原版','Test 47','Test 48']):d.text((168+k*336,22),v,fill='white',anchor='mm',font=font)
for col,version in enumerate([None,47,48]):
 if version:
    root=Path(f'dist/HazelKnight-1.0.0-test{version}/BepInEx/plugins/HazelKnight')
    page=Image.open(root/'Acquisition.png')
    meta={int(r[0]):list(map(int,r[1:])) for r in csv.reader((root/'Acquisition.tsv').read_text().splitlines(),delimiter='\t')}
 for k,(j,x,y) in enumerate([(10,-19,12),(18,-1,8)]):
    p=list(raw.values())[j]
    if version:
        X,Y,w,h,u,v=meta[j];p=Image.new('RGBA',(448,400));p.paste(page.crop((X,Y,X+w,Y+h)),(224-u,200-v))
    q=p.crop((224+x-55,200+y-55,224+x+55,200+y+55)).resize((330,330),Image.Resampling.LANCZOS)
    cx=col*336+3;cy=45+k*333
    d.rectangle((cx,cy,cx+329,cy+329),fill='#495973');detail.paste(q,(cx,cy),q)
detail.save(out/'detail.png')

