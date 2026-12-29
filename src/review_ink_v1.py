from pathlib import Path
import sys,csv
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy import ndimage as nd
from native_v1 import read_clips
out=Path('result_show/1.0/ink-22')
out.mkdir(exist_ok=True,parents=True)
dest=Path(sys.argv[2])
rows={k:tuple(map(int,v)) for k,*v in csv.reader((dest/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
a=Image.open(Path(sys.argv[3])/'Hazel.png')
b=Image.open(dest/'Hazel.png')
clips,raw=read_clips(Path(sys.argv[1]),[0,1,2,4,5,13,22,49,55,83,84,129])
def pair(n,i):
 r,x,y,s=raw[n,i]
 l,t,w,h,u,v=rows[f'{n}|{i}|{s}']
 orig=Image.new('RGBA',(w,h));orig.alpha_composite(Image.fromarray(r),(u+x,v+y))
 return orig,a.crop((l,t,l+w,t+h)),b.crop((l,t,l+w,t+h))
def metric(im):
 z=np.array(im).astype(float);alpha=z[:,:,3]/255;lum=z[:,:,:3].mean(2)
 # Scan both directions from every exterior crossing into the light mask.
 widths=[];colors=[]
 for axis in (0,1):
  for sign in (1,-1):
   A=np.moveaxis(alpha,axis,1)[:,::sign];L=np.moveaxis(lum,axis,1)[:,::sign]
   yy,xx=np.where((A[:,:-8]<.5)&(A[:,1:-7]>=.5))
   sub=xx[:,None]+np.arange(9)
   aa=A[yy[:,None],sub];ll=L[yy[:,None],sub]
   light=(ll>135)&(aa>.85)
   inside=np.argmax(light,axis=1)
   ok=(inside>1)&(inside<8)&(yy<103 if axis==1 else True)&(np.minimum.accumulate(aa[:,1:],axis=1)[np.arange(len(yy)),np.maximum(0,inside-1)]>.49)
   ink=aa*np.clip((235-ll)/220,0,1)
   widths.extend((ink*(np.arange(9)<=inside[:,None])).sum(1)[ok])
   colors.extend(ll[ok,2])
 return widths,colors
def measure(fn):
 vals=[metric(fn(k)) for k in raw if k[0] in ['Idle','Run','Walk','Wall Slide','LookUp','Airborne']]
 print(len(vals),[np.round(np.percentile(np.concatenate(v),[25,50,75]),2) for v in zip(*vals)])
for j in range(3):measure(lambda k:pair(*k)[j])
def triple(n,i):
    return pair(n,i)
def board(k,bg,scale):
    w,h=144,160
    pic=Image.new('RGB',(3*w,h))
    for j,im in enumerate(triple(*k)):
        panel=bg.copy()
        panel.paste(im,(0,0),im)
        pic.paste(panel,(j*w,0))
    return pic.resize((round(432*scale),round(160*scale)),Image.Resampling.LANCZOS)
bg=Image.new('RGB',(144,160),'#687995')
p=Image.new('RGB',(864,960))
for j,k in enumerate([('Idle',0),('Run',6),('Wall Slide',0)]):
 p.paste(board(k,bg,2),(0,j*320))
p.save(out/'compare.png')

font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
def strip(bg,k,scale=1.0):
    cell=bg.crop((24,45,136,157)).resize((224,224),Image.Resampling.LANCZOS)
    row=Image.new('RGB',(672,224))
    for j,im in enumerate(pair(*k)):
        base=cell.copy()
        t=im.resize((int(im.width*scale),int(im.height*scale)),Image.Resampling.LANCZOS)
        base.paste(t,(112-int(72*scale),211-int(141*scale)),t)
        row.paste(base,(224*j,0))
    return row
def header(h):
    canvas=Image.new('RGB',(672,h),'#101625')
    for j,txt in enumerate(['原版','Test 21','Test 22']):
        ImageDraw.Draw(canvas).text((112+224*j,19),txt,font=font,anchor='mm',fill='white')
    return canvas
bg=[Image.open(out.parent/'outline-21'/f'crop{i}.png').convert('RGB') for i in [1,0,5]]
canvas=header(710)
for i,k in enumerate([('Idle',0),('Run',6),('LookUp',1)]):canvas.paste(strip(bg[i],k),(0,38+224*i))
canvas.save(out/'map.png')
frames=[]
for i in range(len(clips['Run']['frames'])):
    canvas=header(486)
    for j in range(2):canvas.paste(strip(bg[j],('Run',i)),(0,38+224*j))
    frames.append(canvas)
fps=clips['Run']['fps']
dur=np.diff(np.rint(np.arange(len(frames)+1)*100/fps).astype(int)*10).tolist()
frames[0].save(out/'run.gif',save_all=True,append_images=frames[1:],loop=0,duration=dur,disposal=2)

p=Image.new('RGB',(900,600),'#657994')
for j,k in enumerate([('Idle',0),('Run',6)]):
 for i,im in enumerate(pair(*k)):
    tile=im.crop((24,47,124,147)).resize((300,300),Image.Resampling.NEAREST)
    p.paste(tile,(300*i,300*j),tile)
p.save(out/'detail.png')

