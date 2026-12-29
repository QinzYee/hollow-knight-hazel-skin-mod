import sys,csv
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
out=Path('result_show/1.0/native-density/carry-05')
out.mkdir(exist_ok=True)
groups=[('Turn',[0,1]),('Airborne',[0,2,4,6,9]),('Fall',[1,5]),('Land',[0,1,2]),('Dash',[0,2,5,6]),('Dash To Idle',[0,2]),('Double Jump',[0,1,2,4,6,7]),('Wall Slide',[0]),('Walljump',[0,2,3,5,8]),('Slash',[3,5]),('SlashAlt',[3,5]),('Wall Slash',[0,3,5]),('UpSlash',[5]),('DownSlash',[5]),('Run',[0,6]),('Idle',[0])]
def atlas(p):
 p=Path(p); a=Image.open(p/'Hazel.png')
 return {k.rsplit('|',1)[0]:a.crop((x,y,x+w,y+h)) for k,*r in csv.reader(open(p/'Hazel.tsv'),delimiter='\t') for x,y,w,h,*_ in [map(int,r)]}
def board(frames,title):
 page=Image.new('RGB',(8*132,6*162),'#51637a')
 d=ImageDraw.Draw(page)
 for idx,(n,i) in enumerate((n,i) for n,ids in groups for i in ids):
  x=idx%8*132;y=idx//8*162
  t=frames[n+'|'+str(i)];page.paste(t,(x+66-t.width//2,y-5),t)
  d.rectangle((x,y+143,x+131,y+161),fill='#192737');d.text((x+5,y+143),n+' '+str(i),font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',12),fill='white')
 page.save(out/(title+'.png'))
if __name__=='__main__':
 if sys.argv[2]=='source':
  from native_v1 import read_clips
  clips,raw=read_clips(Path(sys.argv[1]),[47,2,60,10,1,78,97,83,132,5,3,124,8,9,4,0])
  frames={}
  for (n,i),(a,x,y,_) in raw.items():
   t=Image.new('RGBA',(192,160));t.paste(Image.fromarray(a),(96+x,54+y));frames[n+'|'+str(i)]=t
 else:frames=atlas(sys.argv[1])
 board(frames,sys.argv[2])
