from pathlib import Path
import UnityPy,sys,json,csv,collections
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
g=Path(sys.argv[1]);out=Path('docs/v1.0/audit62')
gen=TypeTreeGenerator('6000.0.61f1');gen.load_local_dll_folder(str(g/'Managed'))
import numpy as np
raw=[]
fn='sharedassets13.assets'
e=UnityPy.load(str(g/fn));e.typetree_generator=gen
a=next(a for a in e.assets if a.name==fn)
cl=a.objects[121].read_typetree()
assert cl['spriteCollectionName']=='Quirrel'
tex=None
for slot in (21,22):
 c=a.objects[119].read_typetree()['clips'][slot]
 assert c['name']==('Knight Sit' if slot==21 else 'Knight Sit End') and c['fps']==12
 for f in c['frames']:
  assert f['spriteCollection']=={'m_FileID':0,'m_PathID':121}
  d=cl['spriteDefinitions'][f['spriteId']]
  s=d['name']
  assert s=='knight_sit%03d'%len(raw)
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
assert len(raw)==14
from PIL import Image
out=Path('result_show/1.0/sit-65');out.mkdir(exist_ok=True)
sheet=Image.new('RGB',(980,320),'#50637b')
for j,(a,x,y,s,fps) in enumerate(raw):
 p=Image.fromarray(a);sheet.paste(p,(j%7*140+70+x,j//7*160+70+y),p)
sheet.save(out/'reference.png')
from PIL import ImageDraw,ImageFont
import motion_v1 as rig
rig.NATIVE=out.resolve()
import nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
dest=Path(sys.argv[2])
page=Image.new('RGBA',(7*152,336))
slots=[(4+j%7*152,4+j//7*168) for j in range(14)]
frames=[]
# Head centre, roll, pelvis, skirt width, hem and hair angle on the local grid.
poses=[(0,19,0,4,16,78,-12),(-6,30,-10,4,18,81,-6),(-3,32,-5,5,20,84,-3)]
poses+=[(0,30,0,5,20,84,-10),(0,30,0,5,20,84,-13),(0,30,0,5,20,84,-14),(0,31,0,5,20,84,-13)]+[(0,30,0,5,20,84,-12)]*4
poses+=[(-1,30,-2,5,20,84,-11),(-4,32,-6,4,18,82,-7),(-2,20,-4,3,16,78,-10)]
for j,(a,x,y,s,fps) in enumerate(raw):
 cx,cy,roll,hx,w,b,lag=poses[j]
 im=Image.new('RGBA',rig.SIZE);d=ImageDraw.Draw(im)
 rig.back_grip(d,hx+18,cy+32,roll*.4)
 if j in (0,13):leg=[(-7,72),(12,72),(9,85),(6,89),(3,86),(2,82),(0,88),(-3,89)]
 elif j in (1,12):
  leg=[(-8,74),(10,74),(8,84),(4,88),(1,88),(-2,85),(-5,88),(-9,87),(-10,83)]
 else:
  # Keep both tips tucked inside the skirt.
  b=85.5
  leg=[(-9,76),(10,76),(8,85),(5,88),(1,89),(-2,86),(-5,88.5),(-8,88),(-10,85)]
 rig.contour(d,leg,nail.ink)
 neck=cy+13
 coat=Image.new('RGBA',rig.SIZE)
 nail.draw_coat(coat,'side',neck,0,(cx+2,hx-14,hx+14,b,0),(hx-w,hx+w))
 im.alpha_composite(coat)
 eyes=[(cx-21,cy+8-roll*.32,2.3,6.7),(cx-5,cy+8-roll*.09,5.6,8)]
 nail.draw_head(im,(cx,cy,roll,.83,eyes,'side'),lag,1.02,0)
 im=internal(outline(cool(rig.resolve(im))))
 assert all(0<i<m for i,m in zip(im.getbbox(),(144,160,144,160)))
 X,Y=slots[j];page.paste(im,(X,Y))
 pair=Image.new('RGB',(288,178),'#50637b')
 p=Image.fromarray(a);pair.paste(p,(72+x,58+y),p);pair.paste(im,(216-72,4),im)
 pen=ImageDraw.Draw(pair);pen.text((72,160),f'{j:02}   Original',anchor='mm',fill='white');pen.text((216,160),f'{j:02}   Hazel 65',anchor='mm',fill='#b7ffe3')
 frames.append(pair)
sheet=Image.new('RGB',(1008,712),'#50637b')
for j,pair in enumerate(frames):
 for k in range(2):sheet.paste(pair.crop((k*144,0,k*144+144,178)),(j%7*144,(j//7*2+k)*178))
sheet.save(out/'pairs.png')
pics=[p.resize((720,445),Image.Resampling.NEAREST) for p in frames]
pics[0].save(out/'normal.gif',save_all=True,append_images=pics[1:],duration=[80,90,80]*3+[80,850,80,90,580],loop=0)
pics[0].save(out/'sit.gif',save_all=True,append_images=pics[1:],duration=[250]*10+[850,250,250,650],loop=0)
old=Image.open(Path('dist/HazelKnight-1.0.0-test64/BepInEx/plugins/HazelKnight/SpecialSit.png'))
detail=Image.new('RGB',(264,90),'#50637b')
for k,label in enumerate(['Original','Test 64','Test 65']):
 source=frames[3];u=72 if k==0 else 216
 if k==1:
  source=source.copy();source.paste('#50637b',(144,0,288,152))
  X,Y=slots[3];sprite=old.crop((X,Y,X+144,Y+160));source.paste(sprite,(144,4),sprite)
 detail.paste(source.crop((u-44,82,u+44,152)),(88*k,0))
 ImageDraw.Draw(detail).text((44+88*k,79),label,anchor='mm',fill='white')
detail.resize((1056,360),Image.Resampling.NEAREST).save(out/'detail.png')
page.save(dest/'SpecialSit.png')
