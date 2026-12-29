"""Inspect the actual staged atlases alongside the installed animation library."""
import csv,sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
out=Path('result_show/1.0/collect-31')
pickup='--pickup32' in sys.argv
if pickup:out=out.with_name('collect-32')
def load(j):
 d=Path(f'dist/HazelKnight-1.0.0-test{j}/BepInEx/plugins/HazelKnight')
 return Image.open(d/'Hazel.png').convert('RGBA'),{tuple(k.split('|')[:2]):list(map(int,r)) for k,*r in csv.reader((d/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
old,new=(load(31),load(32)) if pickup else (load(30),load(31))
assert list(old[1])==list(new[1])
def pic(data,n,i):
 a,db=data;x,y,w,h,u,v=db[n,str(i)]
 im=Image.new('RGBA',(192,168));im.alpha_composite(a.crop((x,y,x+w,y+h)),(96-u,54-v))
 return im
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)

from native_v1 import read_clips
import imageio_ffmpeg,subprocess,zipfile
game=Path(sys.argv[1])
clips,raw=read_clips(game,[0,4,30,31,32,104,199,1,5])
def original(n,i):
 a,x,y,s=raw[n,i]
 im=Image.new('RGBA',(192,168));im.alpha_composite(Image.fromarray(a),(96+x,54+y))
 return im
def panels(n,i):return [original(n,i),pic(old,n,i),pic(new,n,i)]
def f(size):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
def draw_panel(canvas,source,box,xy,scale):
 im=source.crop(box);im=im.resize((im.width*scale,im.height*scale),Image.Resampling.LANCZOS)
 canvas.paste(im,xy,im)
labels=['原版小骑士','Test 30','Test 31']
if pickup:
 labels=['原版小骑士','Test 31','Test 32']
 changes=[k for k in new[1] if pic(new,*k).tobytes()!=pic(old,*k).tobytes()]
 assert changes and all(k[0].startswith('Collect Normal') for k in changes),changes
 print('changed',len(changes))
def board(keys,eye=False):
 w=300 if eye else 320
 h=156 if eye else 230
 sheet=Image.new('RGB',(w*3,48+h*len(keys)),'#192838')
 d=ImageDraw.Draw(sheet)
 for j,label in enumerate(labels):d.text(((j+.5)*w,24),label,font=f(21),anchor='mm',fill='#a1eddb' if j==2 else 'white')
 for row,(n,i) in enumerate(keys):
  for j,im in enumerate(panels(n,i)):
   y=48+row*h
   d.rectangle((j*w+1,y,(j+1)*w-2,y+h-3),fill='#52647e')
   if eye:
    x0=96+[-4,-5,-9,-11,-18,-26,-26,-25][i];y0=54+[25,26,31,41,54,63,61,55][i]
    draw_panel(sheet,im,(x0-36,y0-17,x0+24,y0+21),(j*w+30,y),4)
   else:draw_panel(sheet,im,(23,36,169,149),(j*w+14,y),2)
   d.text((w*j+8,y+8),str(i).zfill(2) if eye or n.startswith('Collect') else n,font=f(15),fill='white')
 return sheet
board([('Collect Normal 1',i) for i in [2,3,4,5,6,7]],True).save(out/'eye-review.png')
board([('Idle',0),('Run',1),('Dash',0),('TurnToBG',2)]).save(out/'uniform-review.png')
movie=out/'test31.mp4'
if pickup:
 movie=out/'pickup32.mp4'
 board([('Collect Normal 1',i) for i in (2,3,4,5,7)]).save(out/'pose-review.png')
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x576','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-g','30','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
ticks=0
for ns in [['Collect Normal 1','Collect Normal 2','Collect Normal 3'],['Idle','Run'],['TurnToBG','TurnFromBG'],['Dash','Slash']]:
 if pickup and ns[0]!='Collect Normal 1':continue
 print(ns,round(ticks/60,2))
 for rate in ((1,1,4) if pickup else (1,3)):
  t=0
  for n in ns:
   for i in range(len(clips[n]['frames'])):
    canvas=Image.new('RGB',(1152,576),'#192838');d=ImageDraw.Draw(canvas)
    for j,im in enumerate(panels(n,i)):
     d.rectangle((j*384+2,48,j*384+381,521),fill='#52647e')
     d.text((j*384+192,24),labels[j],font=f(23),anchor='mm',fill='#a1eddb' if j==2 else 'white')
     draw_panel(canvas,im,(24,0,150,158) if pickup else (33,0,159,158),(384*j+3,48),3)
    d.text((576,549),f'{n}    /    {i:02}      '+('原速' if rate==1 else '慢放'),font=f(21),anchor='mm',fill='white')
    dt=round(t+60*rate/clips[n]['fps'])-round(t);t+=60*rate/clips[n]['fps']
    if n=='TurnToBG' and i==2:dt+=21
    if n==ns[-1] and i+1==len(clips[n]['frames']):dt+=24
    ticks+=dt
    b=canvas.tobytes()
    for _ in range(dt):proc.stdin.write(b)
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==ticks
ver='test32' if pickup else 'test31'
with zipfile.ZipFile(next(Path('dist').glob('*'+ver+'-HK-*.zip'))) as z:
 assert z.testzip() is None
 for name in z.namelist():
  assert z.read(name)==(Path('dist/HazelKnight-1.0.0-'+ver)/name).read_bytes()
print('OK',ticks,len(new[1]))

