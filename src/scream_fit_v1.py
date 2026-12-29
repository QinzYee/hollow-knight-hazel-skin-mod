from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
from scipy.spatial import ConvexHull
import sys,UnityPy
a=UnityPy.load(sys.argv[1]+'/resources.assets')
o=next(f for f in a.assets if f.name=='resources.assets').objects

out=Path('result_show/1.0/native-density/spells-native')
page=Image.new('RGB',(1040,660),'#141c2b')
d=ImageDraw.Draw(page)
def label(x,y,s,size=17,c='#ebf3ff'):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size),fill=c,anchor='mm')
for idx,id in enumerate([9250,10154]):
 t=o[id].read()
 assert t.m_Father.read().m_GameObject.read().m_Name=='Spells'
 cx=260+520*idx
 paths=[]
 for ref in t.m_Children:
  u=ref.read()
  g=u.m_GameObject.read()
  assert g.m_Name in ('Hit L','Hit R','Hit U')
  assert t.m_LocalRotation.w==u.m_LocalRotation.w==1
  q=next(c.component.read() for c in g.m_Component if c.component.type.name=='PolygonCollider2D')
  for path in q.m_Points.m_Paths:
   pts=[]
   for v in path:
    def axis(k):
     return getattr(t.m_LocalPosition,k)+getattr(t.m_LocalScale,k)*(getattr(u.m_LocalPosition,k)+getattr(u.m_LocalScale,k)*(getattr(v,k)+getattr(q.m_Offset,k)))
    pts.append((round(cx+47*axis('x')),round(483-47*axis('y'))))
   paths.append(pts)
 assert len(paths)==3
 pts=np.array(sum(paths,[]))
 m=Image.new('L',page.size)
 ImageDraw.Draw(m).polygon([tuple(map(int,pts[j])) for j in ConvexHull(pts).vertices],255)
 m=m.filter(ImageFilter.GaussianBlur(23)).point(lambda v:255 if v>118 else 0)
 a=Image.new('L',page.size)
 for path in paths:ImageDraw.Draw(a).polygon(path,255)
 x=np.asarray(a)>0;y=np.asarray(m)>0
 print(id,paths,'coverage', (x&y).sum()/x.sum(),'spill',(y&~x).sum()/y.sum())
 page.paste('#8efcdc',mask=m.filter(ImageFilter.MaxFilter(9)))
 page.paste(['#459d7d','#092d30'][idx],mask=m)
 for path in paths:d.line(path+[path[0]],'#ffcb7e',2)
 cy=[310,242][idx]
 for side in [-1,1]:
  x=cx+side*(40+idx*10)
  d.ellipse((x-8,cy-15,x+8,cy+15),['#102732','#b2ffcf'][idx])
 d.line((cx-7,483,cx+7,483),'white',3);d.line((cx,476,cx,490),'white',3)
 label(cx,35,['普通上托','深渊上托'][idx],23)
d.line((520,74,520,571),'#35445d',1)
label(520,597,'金线为原版左、右、上判定   ·   薄荷线为绿冻轮廓草案   ·   十字为 Spells 局部原点',16)
label(520,630,'两图同尺度，按资源初始变换叠合，未模拟判定启停与运行时缩放',15,'#a1b5c9')
page.save(out/'scream-fit.png')

