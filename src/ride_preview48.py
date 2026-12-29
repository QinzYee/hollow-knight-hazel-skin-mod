from pathlib import Path
import imageio_ffmpeg as ff,subprocess,numpy as np,sys,csv
import zipfile,io
g=Path(sys.argv[1]);out=Path('result_show/1.0/stag-48')
out.mkdir(exist_ok=True,parents=True)
from PIL import Image,ImageDraw,ImageFont
cmd=[ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(g/'sharedassets8.resource'),'-vf','crop=400:240:680:260','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
d=subprocess.check_output(cmd)
frames=np.frombuffer(d,dtype='uint8').reshape(-1,240,400,3)

with zipfile.ZipFile('dist/HazelKnight-1.0.0-test48-HK-1.5.12620-win64.zip') as z:
    folder='BepInEx/plugins/HazelKnight/'
    atlas=Image.open(io.BytesIO(z.read(folder+'Rider.png'))).convert('RGBA')
    lookup={int(r[0]):list(map(int,r[1:])) for r in csv.reader(z.read(folder+'Rider.tsv').decode().splitlines(),delimiter='\t')}
assert len(frames)==115 and len(lookup)==97
shots=[]
for i,a in enumerate(frames):
    p=Image.fromarray(a).convert('RGBA')
    if i in lookup:
        x,y,u,v=lookup[i]
        p.alpha_composite(atlas.crop((u,v,u+104,v+104)),(x-680,y-260))
    shots.append(p.convert('RGB').crop((12,16,396,232)))
def export(slow):
    path=out/('ride-review.mp4' if slow else 'ride.mp4')
    w,h=1152,704 if slow else 648
    proc=subprocess.Popen([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
    for i,p in enumerate(shots):
        img=p.resize((1152,648),Image.Resampling.LANCZOS)
        if slow:
            frame=Image.new('RGB',(w,h),'#121c31');frame.paste(img)
            pen=ImageDraw.Draw(frame)
            pen.text((26,674),'灰泽满  /  鹿角虫乘车     Test 48     ·     三倍慢放',font=font,anchor='lm',fill='#e4eaff')
            pen.text((1126,674),f'{i:03d} / 114',font=font,anchor='rm',fill='#93e2ce')
            pen.rectangle((0,700,round(1151*i/114),703),fill='#86d5c1')
            img=frame
        proc.stdin.write(img.tobytes()*(3 if slow else 1))
    proc.stdin.close();assert proc.wait()==0
    n,t=ff.count_frames_and_secs(str(path));assert n==115*(3 if slow else 1)
    print(path,n,t,path.stat().st_size)
export(False);export(True)

