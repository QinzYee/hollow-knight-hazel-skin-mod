"""Inspect the actual staged atlases alongside the installed animation library."""
import csv,sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
out=Path('result_show/1.0/uniform-35')
pickup='--pickup32' in sys.argv
if pickup:out=out.with_name('collect-32')
def load(j):
 d=Path(f'dist/HazelKnight-1.0.0-test{j}/BepInEx/plugins/HazelKnight')
 return Image.open(d/'Hazel.png').convert('RGBA'),{tuple(k.split('|')[:2]):list(map(int,r)) for k,*r in csv.reader((d/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
old,new=load(34),load(35)
assert list(old[1])==list(new[1])
def pic(data,n,i):
 a,db=data;x,y,w,h,u,v=db[n,str(i)]
 im=Image.new('RGBA',(192,168));im.alpha_composite(a.crop((x,y,x+w,y+h)),(96-u,54-v))
 return im
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)

from native_v1 import read_clips
import imageio_ffmpeg,subprocess,zipfile
game=Path(sys.argv[1])
sequences=[['Exit','Exit Door To Idle','TurnToBG','TurnFromBG'],['Sit','Sit Idle','Sit Lean','Get Off'],['Scream Start','Scream','Scream End','DG Warp Charge'],['Focus','Slash','DownSlash','NA Cyclone'],['Slug Up','Quake Land','Surface In','Surface Idle']]
clips,raw=read_clips(game,dict.fromkeys(n for ns in sequences for n in ns))
def original(n,i):
 a,x,y,s=raw[n,i]
 im=Image.new('RGBA',(192,168));im.alpha_composite(Image.fromarray(a),(96+x,54+y))
 return im
def panels(n,i):return [original(n,i),pic(old,n,i),pic(new,n,i)]
def f(size):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
def draw_panel(canvas,source,box,xy,scale):
 im=source.crop(box);im=im.resize((im.width*scale,im.height*scale),Image.Resampling.LANCZOS)
 canvas.paste(im,xy,im)
labels=['原版小骑士','Test 34','Test 35']
samples=[('Exit',4,'出门'),('Sit Idle',0,'长椅正坐'),('Scream',0,'上吼'),('DG Warp Charge',3,'梦门蓄力'),('DownSlash',0,'下劈'),('NA Cyclone',1,'旋风斩'),('Focus',0,'聚集'),('Slash',0,'横斩'),('Slug Up',2,'乌恩恢复'),('Quake Land',7,'下砸落地'),('Surface In',2,'入水'),('Surface In',3,'入水')]
for page in range(2):
 sheet=Image.new('RGB',(960,648),'#1d2b40')
 pen=ImageDraw.Draw(sheet)
 for i,(n,k,title) in enumerate(samples[6*page:6*page+6]):
  x=i%3*320;y=i//3*324
  pen.text((x+160,y+17),f'{title}  {k:02}',font=f(18),anchor='mm',fill='white')
  for j,data in enumerate([old,new]):
   cx=96+(15 if n=='Surface In' else 0);cy=54+(85 if n=='Surface In' else (71 if n=='Quake Land' else 61))
   b=y+36+j*143
   pen.rectangle((x+2,b,x+317,b+140),fill='#53677f')
   draw_panel(sheet,pic(data,n,k),(cx-43,cy-25,cx+43,cy+22),(x+46,b),3)
   pen.text((x+10,b+8),str(34+j),font=f(16),fill='white' if j==0 else '#acffdb')
 sheet.save(out/f'check{page}.png')
movie=out/'compare.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x576','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-g','30','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
ticks=0
for ns in sequences:
 if pickup and ns[0]!='Collect Normal 1':continue
 print(ns,round(ticks/60,2))
 for rate in (1,3):
  t=0
  for n in ns:
   for i in range(len(clips[n]['frames'])):
    if (n,str(i)) not in new[1]:continue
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
ver='test35'
with zipfile.ZipFile(next(Path('dist').glob('*'+ver+'-HK-*.zip'))) as z:
 assert z.testzip() is None
 for name in z.namelist():
  assert z.read(name)==(Path('dist/HazelKnight-1.0.0-'+ver)/name).read_bytes()
print('OK',ticks,len(new[1]))





