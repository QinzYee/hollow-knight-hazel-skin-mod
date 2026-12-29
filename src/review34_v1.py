"""Inspect the actual staged atlases alongside the installed animation library."""
import csv,sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
out=Path('result_show/1.0/magic-34')
pickup='--pickup32' in sys.argv
if pickup:out=out.with_name('collect-32')
def load(j):
 d=Path(f'dist/HazelKnight-1.0.0-test{j}/BepInEx/plugins/HazelKnight')
 return Image.open(d/'Hazel.png').convert('RGBA'),{tuple(k.split('|')[:2]):list(map(int,r)) for k,*r in csv.reader((d/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
old,new=load(33),load(34)
assert list(old[1])==list(new[1])
def pic(data,n,i):
 a,db=data;x,y,w,h,u,v=db[n,str(i)]
 im=Image.new('RGBA',(192,168));im.alpha_composite(a.crop((x,y,x+w,y+h)),(96-u,54-v))
 return im
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)

from native_v1 import read_clips
import imageio_ffmpeg,subprocess,zipfile
game=Path(sys.argv[1])
clips,raw=read_clips(game,[0,27,28,29,62,63,138,67,68])
def original(n,i):
 a,x,y,s=raw[n,i]
 im=Image.new('RGBA',(192,168));im.alpha_composite(Image.fromarray(a),(96+x,54+y))
 return im
def panels(n,i):return [original(n,i),pic(old,n,i),pic(new,n,i)]
def f(size):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
def draw_panel(canvas,source,box,xy,scale):
 im=source.crop(box);im=im.resize((im.width*scale,im.height*scale),Image.Resampling.LANCZOS)
 canvas.paste(im,xy,im)
labels=['原版小骑士','Test 33','Test 34']

changes=[k for k in new[1] if pic(new,*k).tobytes()!=pic(old,*k).tobytes()]
assert changes and all(k[0].startswith(('Collect Magical','Collect Heart')) for k in changes)
print(len(changes))
sheet=Image.new('RGB',(930,590),'#192838')
for j,l in enumerate(labels):
 ImageDraw.Draw(sheet).text((155+310*j,25),l,font=f(23),anchor='mm',fill='white')
for i,(n,k,cx,cy) in enumerate([('Idle',0,3,63),('Collect Magical 1',0,1,62),('Collect Magical 2',6,3,51)]):
 for j,im in enumerate(panels(n,k)):
  x=j*310;y=50+i*180
  ImageDraw.Draw(sheet).rectangle((x,y,x+307,y+177),fill='#52647e')
  draw_panel(sheet,im,(46+cx,24+cy,146+cx,83+cy),(x+4,y),3)
sheet.save(out/'hem.png')
movie=out/'compare.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x576','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-g','30','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
ticks=0
for ns in [['Collect Magical 1','Collect Magical 2','Collect Magical 3','Collect Magical Fall','Collect Magical Land'],['Collect Magical 3b'],['Collect Heart Piece','Collect Heart Piece End']]:
 if pickup and ns[0]!='Collect Normal 1':continue
 print(ns,round(ticks/60,2))
 for rate in (1,3):
  t=0
  for n in ns:
   for i in range(len(clips[n]['frames'])):
    canvas=Image.new('RGB',(1152,576),'#192838');d=ImageDraw.Draw(canvas)
    for j,im in enumerate(panels(n,i)):
     d.rectangle((j*384+2,48,j*384+381,521),fill='#52647e')
     d.text((j*384+192,24),labels[j],font=f(23),anchor='mm',fill='#a1eddb' if j==2 else 'white')
     draw_panel(canvas,im,(2,-34,190,202),(384*j+4,48),2)
    d.text((576,549),f'{n}    /    {i:02}      '+('原速' if rate==1 else '慢放'),font=f(21),anchor='mm',fill='white')
    dt=round(t+60*rate/clips[n]['fps'])-round(t);t+=60*rate/clips[n]['fps']
    if n=='TurnToBG' and i==2:dt+=21
    if n==ns[-1] and i+1==len(clips[n]['frames']):dt+=24
    ticks+=dt
    b=canvas.tobytes()
    for _ in range(dt):proc.stdin.write(b)
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==ticks
ver='test34'
with zipfile.ZipFile(next(Path('dist').glob('*'+ver+'-HK-*.zip'))) as z:
 assert z.testzip() is None
 for name in z.namelist():
  assert z.read(name)==(Path('dist/HazelKnight-1.0.0-'+ver)/name).read_bytes()
print('OK',ticks,len(new[1]))



