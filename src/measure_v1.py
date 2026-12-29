import csv,os
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import argparse
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description="Measure local sprite landmarks without exporting original artwork.")
parser.add_argument('atlas',type=Path,help='Local RGBA texture 376, top-left origin')
atlas=Image.open(parser.parse_args().atlas).convert('RGBA')
rows=list(csv.DictReader(open(root/'docs/v1.0/frames.csv',encoding='utf-8-sig')))
def pixels(r):
    xy=np.array([list(map(float,p.split(','))) for p in r['boundsXY'].split()])*64
    uv=np.array([list(map(float,p.split(','))) for p in r['uvXY'].split()])
    uv[:,1]=1-uv[:,1]
    uv=np.rint(uv*atlas.size).astype(int)
    x,y=np.rint(xy.min(0)).astype(int); X,Y=np.rint(xy.max(0)).astype(int)
    yy,xx=np.mgrid[Y-1:y-1:-1,x:X]
    lut=np.linalg.lstsq(np.c_[xy,np.ones(len(xy))],uv,rcond=None)[0]
    u,v=np.floor(np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@lut).astype(int).transpose(2,0,1)
    return np.array(atlas.crop((*uv.min(0),*uv.max(0))))[v-uv[:,1].min(),u-uv[:,0].min()],x,-Y
def measure(a,x,y):
    solid=a[:,:,3]>127
    light=(a[:,:,0]>150)&solid
    lab,n=nd.label(light)
    face=lab==np.bincount(lab.ravel())[1:].argmax()+1
    lab,n=nd.label(nd.binary_fill_holes(face)&~face)
    eyes=[]
    for k,sl in enumerate(nd.find_objects(lab),1):
        j,i=sl
        if (j.stop-j.start)>7 and i.stop-i.start>4:
            ey,ex=nd.center_of_mass(lab==k)
            eyes.append((round(x+ex,1),round(y+ey,1)))
    fy,fx=np.where(face)
    bottom=np.where(solid)[0].max()
    foot=np.where(solid[bottom-3:bottom+1])[1]
    # Lower silhouette span includes both boots even when their heights differ.
    band=np.where(solid[bottom-round((fx.max()-fx.min()+1)*.18):bottom+1])[1]
    width=int(fx.max()-fx.min()+1)
    ex,ey=max(eyes) if eyes else (None,None)
    return [round(x+fx.mean(),1),round(y+fy.mean(),1),width,ex,ey,len(eyes),x+foot.min(),x+foot.max(),y+bottom,int(np.ptp(band))+1]

names=['Idle','Run','Run To Idle','Turn','TurnToIdle','Airborne','DownSlash','Fall','Land']
output=[]
for r in rows:
    if r['library']!='20600' or r['clip'] not in names: continue
    assert r['texture']=='376'
    output.append([r['clip'],r['frame'],r['sprite'],*measure(*pixels(r))])
assert len(output)==77
with (root/'docs/v1.0/landmarks.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['clip','frame','sprite','light_cx','light_cy','light_width','eye_x','eye_y','enclosed_eyes','bottom4_left','bottom4_right','bottom_y','lower_span'])
    w.writerows(output)
for row in output:
    if row[0] in ['Run','Run To Idle'] or row[0]=='Idle' and row[1]=='0': print(*row)
print('baseline',*measure(np.array(Image.open(root/'art/Hazel-idle-baseline.png').convert('RGBA')),0,0))

