from pathlib import Path
import UnityPy,sys
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
g=Path(sys.argv[1])
gen=TypeTreeGenerator('6000.0.61f1');gen.load_local_dll_folder(str(g/'Managed'))
import numpy as np
raw=[]
fn='sharedassets304.assets'
e=UnityPy.load(str(g/fn));e.typetree_generator=gen
a=next(a for a in e.assets if a.name==fn)
cl=a.objects[48].read_typetree()
assert cl['spriteCollectionName']=='Spider Cutscene Cln'
tex=None
timeline=[];seen=set()
for slot in range(9):
 c=a.objects[49].read_typetree()['clips'][slot]
 print(c['name'],c['fps'])
 for f in c['frames']:
  assert f['spriteCollection']=={'m_FileID':0,'m_PathID':48}
  d=cl['spriteDefinitions'][f['spriteId']]
  s=d['name']
  timeline.append((slot,s,c['fps']))
  if s in seen:continue
  seen.add(s)
  t=cl['textures'][d['materialId']]
  if tex is None:
   tid=t['m_PathID'];tex=np.array(a.objects[tid].read().image.convert('RGBA'))
  assert not t['m_FileID'] and t['m_PathID']==tid
  xy=np.array([[p['x'],p['y']] for p in d['positions']])*64
  uv=np.rint(np.array([[p['x'],1-p['y']] for p in d['uvs']])*tex.shape[1::-1]).astype(int)
  x,y=np.rint(xy.min(0)).astype(int);X,Y=np.rint(xy.max(0)).astype(int)
  yy,xx=np.mgrid[Y-1:y-1:-1,x:X];lut=np.linalg.lstsq(np.c_[xy,np.ones(len(xy))],uv,rcond=None)[0]
  u,v=np.floor(np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@lut).astype(int).transpose(2,0,1)
  aa=tex[v.clip(0,tex.shape[0]-1),u.clip(0,tex.shape[1]-1)]
  raw.append((aa,x,-Y,s,c['fps']))
from PIL import Image,ImageDraw
out=Path('result_show/1.0/web-67');out.mkdir(exist_ok=True)
sheet=Image.new('RGB',(960,1000),'#52647c')
for j,(arr,x,y,s,fps) in enumerate(raw):

 p=Image.fromarray(arr);sheet.paste(p,(j%5*192+96+x,j//5*200+92+y),p)
 ImageDraw.Draw(sheet).text((j%5*192+4,j//5*200+180),str(j),fill='white')
sheet.save(out/'reference.png')
import motion_v1 as rig
rig.NATIVE=out.resolve()
import nail_v1 as nail

import math
from PIL import ImageOps,ImageFilter
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
dest=Path(sys.argv[2])
page=Image.new('RGBA',(1080,1376))
pairs={};S=rig.S
assert len(raw)==25 and len(timeline)==34
for j,(arr,x,y,s,fps) in enumerate(raw):
 cut=j>=20
 bound=15<=j<20
 offset=14
 body=Image.new('RGBA',rig.SIZE)
 d=ImageDraw.Draw(body)
 if not cut:
  (l,r),_,foot=nail.marks(arr,x,y)
  roll=math.degrees(math.atan2(r[1]-l[1],r[0]-l[0]))
  cx=(l[0]+r[0])/2+8*math.sin(math.radians(roll));cy=(l[1]+r[1])/2-8
  eyes=[(u-cx,v-cy,6.4,7.3) for u,v in (l,r)]
  spread=1.37;view='back';yaw=-14
  hip=(4 if j<15 else 7)-cx;floor=foot-cy
  nx=-.28*cx
  rig.back_grip(d,nx+18,30+offset,-roll*.26)
 else:
  # Draw profile facing left in local space, mirror the complete cel at export.
  cx,cy,roll,spread,hip,floor=[(30,15,-24,.65,34,51),(31,12,-20,.53,32,55),(35,8,-15,.32,35,49),(38,6,-13,.31,35,51),(25,0,-5,.81,23,59)][j-20]
  nx=hip*.43;view='side';yaw=16 if j==20 else 26 if j<24 else 5
  eyes=[(-15,8,3.6,9)] if j in (21,22,23) else [(-21,8,2.5,7),(-6,8,5.4,8)]
  if j==24:rig.back_grip(d,nx+17,30+offset,4)
 if j>=15:
  from web_ink67 import paint
  garment=paint(j,cx,cy,offset)
  if cut:garment=ImageOps.mirror(garment)
  body.alpha_composite(garment)
 else:
  legs=[(-12,-17),(11,-17),(9,-7),(6,0),(3,-1),(0,-9),(-2,-2),(-5,0),(-9,-6)]
  rig.contour(d,[(hip+u+(0 if cut else -(v+2)*cx/85),floor+v+offset) for u,v in legs],nail.ink)
  coat=Image.new('RGBA',rig.SIZE)
  w=16 if bound or cut else 21
  mid=(hip+nx)/2
  nail.draw_coat(coat,view,14+offset,0,(nx,mid-15,mid+15,floor+offset-(10 if bound or cut else 13),0),(hip-w,hip+w))
  body.alpha_composite(coat)
 eyes=[(u,v+offset,w,h) for u,v,w,h in eyes]
 nail.draw_head(body,(0,offset,roll,spread,eyes,view),-12-roll*.46,1.06,yaw)
 sprite=internal(outline(cool(rig.resolve(body))))
 assert sprite.getbbox()[1]>0 and sprite.getbbox()[3]<160,(j,sprite.getbbox())
 if cut:sprite=ImageOps.mirror(sprite)
 W,H=(672,368) if j==20 else (208,192)
 U,V=W//2,H//2
 im=Image.new('RGBA',(W,H))
 if 20<=j<=23:
  blade=Image.new('RGBA',(192*S,160*S))
  nail.nail(blade,(3,26,-40 if j!=23 else -18,-36,0))
  im.alpha_composite(blade.resize((192,160),Image.Resampling.LANCZOS),(U-96,V-54))
 im.alpha_composite(sprite,(U+round(cx)-72,V+round(cy)-54-offset))
 fx=Image.new('RGBA',(W*S,H*S));pen=ImageDraw.Draw(fx)
 def stroke(points,width,alpha):
  pen.line([((U+u)*S,(V+v)*S) for u,v in points],fill=(224,232,250,alpha),width=round(width*S),joint='curve')
 if j in (3,4,5,8,9,10):
  sign=1 if cx<0 else -1
  for k in range(3 if j in (4,5,9,10) else 1):
   stroke([(cx*.6+sign*6,30+k*5),(sign*22,49+k*3),(sign*(56-k*8),59-k*2)],1.6,155)
  stroke([(-sign*9,42),(-sign*25,54),(-sign*39,60)],1.4,125)
 if j in (21,22):
  for k in range(7):
   t=[.8,1.18,2.66,3.42,4.14,4.51,5.89][k]+(j-21)*.21
   stroke([((58+k%3*9+i*.85)*math.cos(t+i*.045),(67-k%2*12+i)*math.sin(t+i*.045)) for i in range(17-k%4*3)],1.3+k%3*.85,142 if j==21 else 94)
  if j==21:
   for k in range(5):stroke([(-61+k*5,-44+k*4),(-24+k*4,15),(1+k*2,40),(29+k*4,53+k*2)],1.6+k*.62,145)
 fx=fx.resize(im.size,Image.Resampling.LANCZOS)
 if j in (21,22):fx=fx.filter(ImageFilter.GaussianBlur(1.05))
 if j==20:
  # The native flash has a visible face. Keep Hazel underneath a separate sweep.
  yy,xx=np.mgrid[-V:V,-U:U];t=xx*.88+yy*.475;v=yy*.88-xx*.475
  core=np.clip(1-(t/147)**2-((v-32)/17)**2,0,1)
  beam=np.clip(1-abs(v-32)/3,0,1)*np.clip(1-abs(t)/365,0,1)
  light=np.maximum(core**.68,beam)
  alpha=np.uint8(255*np.clip(light+.47*np.exp(-((v-32)/36)**2-(t/156)**2),0,1))
  fx=Image.new('RGBA',im.size,'#f9faff');fx.putalpha(Image.fromarray(alpha))
 im.alpha_composite(fx)
 X,Y=(4,1004) if j==20 else (4+j%5*216,4+j//5*200)
 page.paste(im,(X,Y))
 pair=Image.new('RGB',(432,210),'#465971')
 for col,(pic,dx,dy) in enumerate([(Image.fromarray(arr),x,y),(im,-U,-V)]):
  tile=Image.new('RGBA',(216,186));tile.alpha_composite(pic,(108+dx,94+dy))
  pair.paste(tile,(216*col,0),tile)
  ImageDraw.Draw(pair).text((108+216*col,195),f'{j:02}    '+('Original' if not col else 'Hazel 67'),anchor='mm',fill='white')
 pairs[s]=pair
sheet=Image.new('RGB',(1296,1890),'#354358')
for j,pair in enumerate(pairs.values()):sheet.paste(pair,(j%3*432,j//3*210))
sheet.save(out/'pairs.png')
detail=Image.new('RGB',(900,720),'#465971')
for k,p in enumerate(list(pairs.values())[15:]):
 for m in range(2):
  x=108+216*m
  detail.paste(p.crop((x-44,90,x+46,180)).resize((180,180),0),(k%5*180,(k//5*2+m)*180))
detail.save(out/'detail.png')
for name,slots in [('bench',range(6)),('break',range(6,9))]:
 seq=[(pairs[s],fps) for slot,s,fps in timeline if slot in slots]
 for slow in [1,3]:
  pics=[p.resize((864,420),Image.Resampling.NEAREST) for p,_ in seq]
  times=[round(1000*slow/fps) for _,fps in seq];times[0]=600;times[-1]=620
  pics[0].save(out/(name+('-slow' if slow>1 else '')+'.gif'),save_all=True,append_images=pics[1:],duration=times,loop=0)
before=np.asarray(Image.open(dest/'Web.png'))
after=np.asarray(page)
assert np.array_equal(before[:600],after[:600])
for j in range(15,25):
 x,y,w,h=(4,1004,672,368) if j==20 else (4+j%5*216,4+j//5*200,208,192)
 assert not np.array_equal(before[y:y+h,x:x+w],after[y:y+h,x:x+w]),j
page.save(dest/'Web.png')
