from pathlib import Path
import csv,sys,zipfile,shutil,subprocess,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
from native_v1 import read_clips
out=Path('result_show/1.0/bench-44')
stage=Path('dist/HazelKnight-1.0.0-test44')
target=stage/'BepInEx/plugins/HazelKnight'
base=Path('dist/HazelKnight-1.0.0-test43/BepInEx/plugins/HazelKnight')
for f in base.iterdir():
    if f.name!='HazelKnight.dll':shutil.copy2(f,target/f.name)
assert (target/'HazelKnight.dll').read_bytes()!=(base/'HazelKnight.dll').read_bytes()
info=(base.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 43','Test 44')
(stage/'README.txt').write_text('\n'.join(info+['修正长椅等单次动作停在末帧时退回原版的问题，沿用 Test 43 的全部美术资源。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==12 and z.testzip() is None
    for name in z.namelist():
        assert z.read(name)==(stage/name).read_bytes()
        if name.endswith(('.tsv','.png','.txt')) and name!='README.txt':assert z.read(name)==(base/Path(name).name).read_bytes()
page=Image.open(target/'Hazel.png').convert('RGBA')
poses={k:list(map(int,r)) for k,*r in csv.reader((target/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
holds={a.split('|')[0]:(a,b) for a,b in csv.reader((out/'held.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t')}
clips,raw=read_clips(Path(sys.argv[1]),[38,39,193,42,57,43,41,56,76,75,77,185])
assert len(raw)==77 and all(f'{n}|{i}|{s}' in poses for (n,i),(_,_,_,s) in raw.items())
movie=out/'bench.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x486','-r','60','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
count=0
def show(n,i,hold=0):
    global count
    a,x,y,s=raw[n,i];orig=Image.new('RGBA',(180,192));orig.alpha_composite(Image.fromarray(a),(90+x,78+y))
    key=f'{n}|{i}|{s}'
    if hold:
        before,after=holds[n];assert before not in poses and after==key
    X,Y,w,h,u,v=poses[key]
    new=Image.new('RGBA',orig.size);new.alpha_composite(page.crop((X,Y,X+w,Y+h)),(90-u,78-v))
    canvas=Image.new('RGB',(1080,486),'#192839');d=ImageDraw.Draw(canvas)
    for j,(title,p) in enumerate(zip(['原版小骑士','修复前 · 离线模拟','Test 44 · 离线模拟'],[orig,orig if hold else new,new])):
        l=j*360
        d.rectangle((l+2,48,l+357,431),fill='#526781')
        d.text((l+180,24),title,anchor='mm',font=font,fill='white')
        q=p.resize((360,384),0);canvas.paste(q,(l,48),q)
    label='播放结束，保持坐姿' if hold else f'第 {i:02} 帧'
    d.text((540,458),n+'    /    '+label,font=font,anchor='mm',fill='#b6f6df' if hold else 'white')
    if hold and n=='Sit':canvas.save(out/'seated.png')
    dt=hold or round(60/clips[n]['fps'])
    proc.stdin.write(canvas.tobytes()*dt);count+=dt
for n,duration in [('Sit',96),('Sit Idle',0),('Sit Map Open',48),('Map Update',0),('Sit Map Close',60),('Sit Fall Asleep',40),('Wake To Sit',72),('Get Off',0)]:
    for i in range(len(clips[n]['frames'])):show(n,i)
    if duration:show(n,i,duration)
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print(archive,count)

