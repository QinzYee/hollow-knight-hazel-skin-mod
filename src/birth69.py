from pathlib import Path
import UnityPy,sys
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
g=Path(sys.argv[1])
gen=TypeTreeGenerator('6000.0.61f1');gen.load_local_dll_folder(str(g/'Managed'))
import numpy as np
raw=[]
fn='sharedassets339.assets'
e=UnityPy.load(str(g/fn));e.typetree_generator=gen
a=next(a for a in e.assets if a.name==fn)
cl=a.objects[23].read_typetree()
assert cl['spriteCollectionName']=='Abyss Dream Cln'
tex=None
timeline=[];seen=set()
for slot in [0,1,2,3,4,21,22,23]:
 c=a.objects[22].read_typetree()['clips'][slot]
 print(c['name'],c['fps'])
 for f in c['frames']:
  assert f['spriteCollection']=={'m_FileID':0,'m_PathID':23}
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
out=Path('result_show/1.0/birth-69');out.mkdir(exist_ok=True)
sheet=Image.new('RGB',(1120,1080),'#516481')
for j,(arr,x,y,s,fps) in enumerate(raw):
 p=Image.fromarray(arr);sheet.paste(p,(j%7*160+80-p.width//2,j//7*180+84-p.height//2),p)
 ImageDraw.Draw(sheet).text((j%7*160+6,j//7*180+158),f'{j}   {x},{y}',fill='white')
sheet.save(out/'reference.png')
import motion_v1 as rig
rig.NATIVE=out.resolve()
import nail_v1 as nail
from outline_v1 import outline
from inner_ink_v1 import internal
from cool_v1 import cool
from PIL import ImageOps
import math,csv
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
# Head centre and roll, shoulder-to-hip pitch, hem distance, leg reach, hair sweep.
poses=[
 (17,25,21,13,49,61,-27),(19,24,20,11,51,63,-25),(10,19,13,2,54,68,-18),(0,18,1,-6,56,69,-13),
 (-12,23,-12,-24,54,66,2),(-37,45,-36,-59,53,66,21),(-42,61,-78,-83,54,66,48),
 (-45,63,-89,-86,55,68,60),(-45,62,-90,-87,55,68,63),(-45,62,-90,-88,55,68,65),(-45,62,-90,-88,55,68,65),
 (7,129,4,0,54,68,-13),(10,102,3,1,54,68,-14),(22,81,8,0,54,68,-16),(18,74,4,-2,54,68,-14),
 (21,65,9,-2,54,68,-17),(16,63,4,-1,54,68,-14),(9,60,-6,-8,54,68,-13),(5,57,-22,-20,52,65,-7),
 (-3,51,-22,-25,51,63,-6),(-11,48,-25,-30,49,60,-5),(-18,51,-29,-36,48,61,-1),
 (-20,51,-34,-40,48,61,1),(-21,57,-41,-48,46,58,7),(-20,52,-39,-46,47,59,4),
 (-13,45,-29,-32,47,58,0),(-6,34,-18,-18,44,54,-4),(-5,23,-7,-6,49,63,-8),
 (-1,20,-4,-1,54,68,-11),(0,18,-2,0,56,69,-12),(1,18,-1,0,56,69,-13),
 (5,-14,-6,3,56,70,-10),(10,-22,-5,5,55,70,-9),(7,-22,-4,4,56,71,-10),(7,-22,-4,4,57,73,-11),
 (-5,7,-32,-19,52,65,4),(-5,6,-31,-18,54,68,1),(-5,6,-31,-17,55,69,-2),
 (-9,48,-61,-103,48,60,44),(-10,49,-62,-109,49,60,48),(-10,50,-62,-111,50,61,51)]
# Hanging knee and free foot are independently keyed to the ledge.
hang=[
 [(2,25),(12,21),(17,11),(23,10),(28,17),(30,26),(25,24),(21,20),(18,32),(7,38)],
 [(4,20),(13,16),(21,9),(27,10),(30,18),(27,23),(22,18),(19,27),(12,33)],
 [(3,21),(13,14),(20,9),(25,11),(27,21),(24,25),(20,20),(17,30),(10,34)],
 [(3,22),(13,17),(19,12),(24,14),(26,24),(23,27),(19,21),(17,32),(9,35)],
 [(10,39),(21,31),(26,31),(31,39),(34,44),(29,44),(24,40),(20,50),(11,53)],
 [(10,39),(21,34),(25,34),(30,42),(32,48),(28,47),(24,42),(20,53),(11,55)],
 [(10,40),(21,35),(25,36),(30,44),(31,49),(27,48),(24,44),(20,54),(11,55)]]
page=Image.new('RGBA',(8*232,6*216))
pairs={};S=rig.S
def put(canvas,im,x,y):
 canvas.alpha_composite(im,(round(x*S),round(y*S)))
def angle_layer(layer,deg):
 return layer.rotate(-deg,center=rig.point(0,0),resample=Image.Resampling.BICUBIC)
assert len(raw)==len(poses)==41 and len(timeline)==80
for j,(arr,x,y,s,fps) in enumerate(raw):
 cx,cy,roll,tilt,b,f,lag=poses[j]
 big=Image.new('RGBA',(224*S,208*S));d=ImageDraw.Draw(big)
 def patch(points,color):rig.contour(d,[(u+40,v+42) for u,v in points],color)
 def place(layer):put(big,layer,cx+40,cy+42)
 if 6<=j<=10:
  lag=[-12,-3,1,2,2][j-6];tilt=[-76,-74,-74,-74,-74][j-6]
 if j>=38:
  lag=[-11,-15,-19][j-38]
  tilt=[-119,-126,-129][j-38]
  b=[42,41,40][j-38]
 if 21<=j<=26:
  b=[42,42,39,41,42,44][j-21]
  tilt=[-41,-46,-55,-51,-35,-18][j-21]
  # Plant the toes in stage coordinates. The far ankle disappears behind the skirt.
  far,near=[
   ([(6,77),(15,74),(22,83),(23,88),(17,89),(10,85)],[(1,78),(9,77),(13,85),(11,89),(5,89),(1,85)]),
   ([(6,76),(15,74),(22,82),(24,88),(17,89),(8,85)],[(0,78),(10,76),(14,84),(11,89),(4,89),(1,86)]),
   ([(3,76),(14,73),(21,80),(24,88),(19,89),(9,85)],[(0,78),(9,77),(15,84),(13,89),(6,89),(1,86)]),
   ([(4,74),(14,72),(22,81),(24,88),(18,89),(10,85)],[(0,76),(9,75),(15,84),(12,89),(6,89),(1,85)]),
   ([(4,73),(15,73),(21,82),(22,88),(16,89),(9,85)],[(0,75),(9,74),(13,85),(10,89),(4,89),(1,83)]),
   ([(4,71),(15,72),(19,83),(18,88),(13,89),(7,81)],[(-2,74),(8,74),(10,83),(7,89),(2,89),(-1,83)])][j-21]
  patch([(u,min(v,89)) for u,v in far],'#0d0d19');patch(near,nail.ink)
 if j>=38:
  # Receding foot behind the knee. Near shin folds toward the mask.
  far=[[(23,30),(29,15),(34,9),(38,13),(36,24),(33,32)],[(19,27),(24,11),(30,6),(34,10),(33,19),(30,27)],[(17,27),(22,12),(28,7),(33,10),(31,21),(28,27)]][j-38]
  patch(far,'#0d0d19')
 if 31<=j<=37:patch(hang[j-31],nail.ink)
 torso=Image.new('RGBA',rig.SIZE);pen=ImageDraw.Draw(torso)
 if j<31 and j not in (6,7,8,9,10):rig.back_grip(pen,18,31,3)
 if j in range(31,38):
  u=[-3,-6,-5,-4,-6,-4,-2][j-31]
  legs=[(-9,b-8),(6,b-7),(5,f-7),(u+8,f-2),(u+5,f),(u-3,f-5)]
 elif j>=38:
  u=[-7,-3,1][j-38]
  legs=[(-12,b-9),(9,b-9),(14,f-4),(12,f),(4,f-3),(0,b+2),(u-3,f-1),(u-8,f-4)]
 elif 18<=j<=26:
  u=[0,-1,-4,-7,-6,-3,-1,1,2][j-18]
  legs=[(-11,b-8),(9,b-8),(11,f-5),(7,f-1),(1,f-7),(u-2,f),(u-7,f-2)]
 else:
  u=[-3,-2,0,1,3,6,3,0,0,0,0][j] if j<11 else 0
  legs=[(-11,b-8),(10,b-7),(u+8,f-5),(u+5,f),(u+1,f-3),(u,f-9),(u-4,f),(u-8,f-4)]
 if not (21<=j<=26 or j>=38):rig.contour(pen,legs,nail.ink)
 coat=Image.new('RGBA',rig.SIZE)
 front=11<=j<=17
 w=20 if front or j in (5,6,38,39,40) else 17
 nail.draw_coat(coat,'back' if front else 'side',13,0,(0,-14,14,b,0),(-w,w))
 if j>=31:coat=ImageOps.mirror(coat)
 torso.alpha_composite(coat)
 # Shift the rotation centre into the padded canvas so neither hem nor feet clip.
 temp=Image.new('RGBA',(224*S,320*S));put(temp,torso,cx+40,cy+42)
 big.alpha_composite(temp.rotate(-tilt,center=((112+cx)*S,(96+cy)*S),resample=Image.Resampling.BICUBIC).crop((0,0,*big.size)))
 if j>=38:
  patch([[(24,25),(20,16),(16,12),(14,18),(16,28),(11,35),(17,40),(24,34)],[(22,23),(18,13),(14,10),(12,14),(14,25),(9,32),(15,37),(22,32)],[(21,23),(17,12),(13,9),(11,14),(13,24),(8,31),(14,36),(21,32)]][j-38],nail.ink)
 if 15<=j<=24:
  for u,v in {15:[(-4,87)],16:[(-6,88),(25,88)],17:[(-6,87),(23,87)],18:[(-4,87)],19:[(-9,85)],20:[(-8,84)],21:[(-11,85)],22:[(-11,85)],23:[(-11,85)],24:[(-10,85)]}[j]:
   patch([(u-6,v),(u-4,v-5),(u+3,v-5),(u+6,v),(u+3,v+4),(u-4,v+4)],nail.ink)
 head=Image.new('RGBA',rig.SIZE)
 side=not front
 spread=1.35 if front else .82
 if j in (18,19,20,21,22,23,24,25):spread=[.73,.64,.68,.74,.77,.72,.72,.76][j-18]
 # Near and far eye positions are independent of horn spread. Far silhouettes
 # touch the inked rim in profile, but separate as the face turns forward.
 eyes=[(-22.5,7,2.55,6.3),(-5,7,5.6,8)]
 if front:
  l,r=[(-13,13),(-13,13),(-13,13),(-14,12),(-16,11),(-14,13),(-13,11)][j-11]
  eyes=[(l,7,5.3 if j==15 else 6.1,7.1),(r,7,6.3,7.4)]
 if 6<=j<=10:eyes=[(-22,10,3.6,6),(-1,10,6,8)]
 if 18<=j<=26:
  u,v,w,h,far=[(-6,7,5,8,3.1),(-10,6,4.8,8,2.4),(-10,6,4.7,8,2.4),(-10,5,4.8,8,2.3),(-11,5,4.5,8,2.1),(-12,5,3.6,8.7,1.5),(-12,5,3.8,8.5,1.6),(-9,5,4.7,8,2.3),(-7,6,5.2,8,2.7)][j-18]
  eyes=[(-22.7,v+1,far,5.7),(u,v,w,h)]
 if 35<=j<=37:eyes=[(-22.8,6,2.3,6),(-6,7,5.7,8)]
 if j>=38:
  eyes=[(-21.5,4,3.9,6.6),(-7,6,5.8,8.2)]
 nail.draw_head(head,(0,0,0,spread,eyes,'side' if side else 'back'),lag,1.01,-14 if front else 0)
 if j>=31:head=ImageOps.mirror(head)
 temp=Image.new('RGBA',big.size);put(temp,head,cx+40,cy+42)
 big.alpha_composite(temp.rotate(-roll,center=((112+cx)*S,(96+cy)*S),resample=Image.Resampling.BICUBIC))
 if j>=38:
  # Foot comes forward across the far edge, the eye remains part of the rim.
  patch([[(18,21),(21,19),(23,27),(19,31),(16,29)],[(16,18),(19,16),(21,25),(17,29),(14,27)],[(15,17),(18,15),(20,24),(16,28),(13,26)]][j-38],nail.ink)
 if 15<=j<=17:
  for u in ([-4] if j==15 else [-5,25] if j==16 else [-5,22]):
   patch([(u-6,88),(u-5,83),(u,81),(u+6,84),(u+6,89),(u-4,91)],nail.ink)
 if 31<=j<=37:
  ax,ay=[(33,-4),(36,-10),(35,-9),(34,-8),(25,-5),(24,-4),(23,-3)][j-31]
  bx,by=[(6,11),(9,5),(8,6),(8,6),(10,34),(11,35),(11,36)][j-31]
  patch([(bx-3,by+5),(bx,by-3),(ax-4,ay-2),(ax+1,ay-2),(ax+2,ay+2),(ax-3,ay+5),(bx+6,by+8)],nail.ink)
 im=internal(outline(cool(big.convert('RGBa').resize((224,208),Image.Resampling.LANCZOS).convert('RGBA'))))
 if j<=20:
  line=96+y+arr.shape[0]
  im.paste((0,0,0,0),(0,line,224,208))
 assert im.getbbox() and all(0<a<b for a,b in zip(im.getbbox(),(224,208,224,208))),j
 if 21<=j<=26:
  floor=89
  im.paste((0,0,0,0),(0,96+floor+1,224,208))
  sole=np.where(np.asarray(im)[96+floor,:,3]>127)[0]-112
  print('contact',j,list(map(int,sole)))
  assert any(sole>0) and (j not in (23,24) or any(sole>=16))
 X,Y=4+j%8*232,4+j//8*216;page.paste(im,(X,Y))
 pair=Image.new('RGB',(448,228),'#495d77')
 ref=Image.fromarray(arr);pair.paste(ref,(112+x,96+y),ref);pair.paste(im,(224,0),im)
 for i,label in enumerate(['Original','Hazel 69']):ImageDraw.Draw(pair).text((112+i*224,213),f'{j:02}   '+label,anchor='mm',fill='white')
 pairs[s]=pair
for name,slots in [('collapse',[0]),('climb',[1,2,3,4]),('ledge',[21,22,23])]:
 seq=[(pairs[s],fps) for slot,s,fps in timeline if slot in slots]
 unique=list(dict.fromkeys(s for slot,s,fps in timeline if slot in slots))
 sheet=Image.new('RGB',(448*3,228*((len(unique)+2)//3)),'#495d77')
 for i,s in enumerate(unique):sheet.paste(pairs[s],(448*(i%3),228*(i//3)))
 sheet.save(out/(name+'.png'))
 for rate in (1,3):
  pics=[p.resize((896,456),0) for p,_ in seq]
  times=[round(rate*1000/fps) for _,fps in seq];times[-1]+=600
  pics[0].save(out/(name+('-slow' if rate>1 else '')+'.gif'),save_all=True,append_images=pics[1:],duration=times,loop=0)
detail=Image.new('RGB',(1008,960),'#495d77')
for k,j in enumerate([23,24,40]):
 pair=pairs[raw[j][3]]
 for m in range(2):
  a=112+m*224+(-20 if j<40 else -6);b=96+(60 if j<40 else 39)
  detail.paste(pair.crop((a-63,b-40,a+63,b+40)).resize((504,320),0),(504*m,k*320))
detail.save(out/'depth.png')
page.save(Path(sys.argv[2])/'Birth.png')
