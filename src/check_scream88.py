import json,csv,sys
from pathlib import Path
from PIL import Image
import numpy as np
from native_v1 import read_clips
p=Path('dist/HazelKnight-1.0.0-test87/BepInEx/plugins/HazelKnight')
out=Path('result_show/1.0/scream-88');out.mkdir(exist_ok=True)
_,raw=read_clips(Path('F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data'),[116])
atlas=Image.open(p/'Hazel.png').convert('RGBA')
hero={k:tuple(map(int,v)) for k,*v in csv.reader((p/'Hazel.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t')}
clips={c['name']:c for g in json.load(open('art/original-vfx/manifest.json',encoding='utf8'))['groups'] if g['id']=='scream' for row in g['rows'] for c in row['clips'] if c}
geo={'Scream1':(0,2.59,1.806,2.114),'Scream2':(-.02,3.66,2.520324*1.54,2.520324*1.45),'Scream1 Base':(0,-.01,1.92,1.776),'Scream2 Base':(0,1.03,3.13774*1.15,3.13774*1.12)}
ops={(0,1,2,3):None,(1,0,3,2):0,(2,3,0,1):1,(3,2,1,0):3,(1,3,0,2):2,(2,0,3,1):4,(0,2,1,3):5,(3,1,2,0):6}
def blank():return Image.new('RGBA',(512,480))
def layer(name,j,tex):
 f=clips[name]['frames'][j];q=tex.crop(f['atlasRect']);op=ops[tuple(f['uvCornerOrder'])]
 if op is not None:q=q.transpose(op)
 assert list(q.size)==f['pixelSize']
 x,y,sx,sy=geo[name];l,b,r,t=f['worldBounds']
 im=blank();im.alpha_composite(q.resize((max(1,round((r-l)*sx*64)),max(1,round((t-b)*sy*64))),Image.Resampling.BILINEAR),(round(256+(x+l*sx)*64),round(336-(y+t*sy)*64)));return im
log=[]
for z in [1,2]:
 tex=Image.open(p/('GreenJellyScream.png' if z==1 else 'HazelShriek.png')).convert('RGBA')
 name='Scream'+str(z)
 heads=[layer(name,j,tex) for j in range(13)]
 bases=[layer(name+' Base',j,tex) for j in range(len(clips[name+' Base']['frames']))]
 def actor(i):
  im=blank()
  if z==1:
   x,y,w,h,u,v=next(v for k,v in hero.items() if k.startswith('Scream|'+str(i)+'|'));im.alpha_composite(atlas.crop((x,y,x+w,y+h)),(256-u,336-v))
  else:
   a,x,y,_=raw['Scream 2',i];im.alpha_composite(Image.fromarray(a),(256+x,336+y))
  return im
 def alpha(im):return np.asarray(im)[:,:,3]
 def overlap(a,b):
  m=alpha(a)>=128;return round(100*((alpha(b)>=128)&m).sum()/m.sum(),2)
 body=[actor(i) for i in range(7)]
 for i in range(7):
  a=body[i];b=bases[i*3//4];h=heads[i];log.append([z,i,overlap(a,h),overlap(a,b),overlap(a,Image.alpha_composite(h,b))])
 print(name,log[-7:])
 print('max all phase pairs',*[max(overlap(a,q) for a in body for q in frames) for frames in [heads,bases]])
 if z==1:
  sheet=Image.new('RGBA',(4*224,2*258),'#48556b')
  for j,i in enumerate([0,1,2,4]):
   fx=Image.alpha_composite(heads[i],bases[i*3//4])
   for row,(a,b) in enumerate([(body[i],fx),(fx,body[i])]):
    sheet.alpha_composite(Image.alpha_composite(a,b).crop((144,183,368,441)),(224*j,row*258))
  sheet.save(out/'white-order.png')
with (out/'overlap.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['level','cast_frame','heads_pct','base_pct','combined_pct']);w.writerows(log)

