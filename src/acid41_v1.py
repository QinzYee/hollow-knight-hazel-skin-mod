from native_v1 import read_clips
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,sys,numpy as np
out=Path('result_show/1.0/acid-41');out.mkdir(exist_ok=True)
clips,raw=read_clips(Path(sys.argv[1]),[169,168,135,136])
base=Path('dist/HazelKnight-1.0.0-test40/BepInEx/plugins/HazelKnight')
rows=list(csv.reader((base/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))
import shutil,zipfile,subprocess,imageio_ffmpeg
# Select the previously approved performance explicitly: the same source sprite
# can be mapped differently for a hard landing and an ordinary pickup.
sources={
 'Collect Acid':[('Collect SD 1',3)]*5+[('Collect SD 1 Back',i) for i in range(3)],
 'DJ Get Land':[('Collect Normal 1',i) for i in (4,5,6,7,7,7,7)],
 'ToProne':[('Collect Normal 1',i) for i in range(3,8)],
 'GetUpToIdle':[('Collect Normal 3',i) for i in range(5)]}
for n in ('Collect Acid','GetUpToIdle'):
    assert clips[n]['wrapMode']==1 and clips[n]['loopStart']==len(sources[n])
    sources[n].extend(('Idle',i) for i in range(9))
assert len(rows)==974 and len(raw)==43
index={r[0]:r[1:] for r in rows}
for n,seq in sources.items():
    assert len(seq)==len(clips[n]['frames']) and clips[n]['fps']==12
    for i,(m,j) in enumerate(seq):
        sprite=raw[n,i][3]
        key=f'{m}|{j}|{sprite}'
        assert key in index,key
        rows.append([f'{n}|{i}|{sprite}',*index[key]])
assert len(rows)==len(set(r[0] for r in rows))==1017
stage=Path('dist/HazelKnight-1.0.0-test41')
target=stage/'BepInEx/plugins/HazelKnight';target.mkdir(parents=True,exist_ok=True)
for f in base.iterdir():
    if f.name!='Hazel.tsv':shutil.copy2(f,target/f.name)
with (target/'Hazel.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(rows)
info=(base.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 40','Test 41')
(stage/'README.txt').write_text('\n'.join(info+['补齐伊思玛的眼泪获取、二段跳获取落地、伏地与起身。沿用 Test 40 图集与程序。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==11 and z.testzip() is None
    for name in z.namelist():assert z.read(name)==(stage/name).read_bytes()

page=Image.open(target/'Hazel.png').convert('RGBA')
saved=list(csv.reader((target/'Hazel.tsv').read_text().splitlines(),delimiter='\t'))

assert saved==rows
assert (target/'Hazel.tsv').read_bytes().startswith((base/'Hazel.tsv').read_bytes())
for f in base.iterdir():
    if f.name!='Hazel.tsv':assert (target/f.name).read_bytes()==f.read_bytes()
lookup={r[0]:r[1:] for r in saved}
def pair(n,i):
    a,x,y,s=raw[n,i]
    ref=Image.new('RGBA',(192,180));ref.alpha_composite(Image.fromarray(a),(96+x,64+y))
    X,Y,w,h,u,v=map(int,lookup[f'{n}|{i}|{s}'])
    tile=page.crop((X,Y,X+w,Y+h))
    assert tile.getbbox()
    p=Image.new('RGBA',ref.size);p.alpha_composite(tile,(96-u,64-v))
    return ref,p
pairs={key:pair(*key) for key in raw}
for i in range(9):
    assert pairs['Collect Acid',8+i][1].tobytes()==pairs['GetUpToIdle',5+i][1].tobytes()
for i in range(4):
    assert pairs['DJ Get Land',i][1].tobytes()==pairs['ToProne',i+1][1].tobytes()
def font(pt):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',pt)
samples=[('Collect Acid',i) for i in (0,5,6,7,8,16)]+[('DJ Get Land',i) for i in (0,1,3)]+[('GetUpToIdle',i) for i in (0,1,2)]
sheet=Image.new('RGB',(1050,980),'#172636')
d=ImageDraw.Draw(sheet)
for j,key in enumerate(samples):
    x=j%3*350;y=j//3*245
    d.text((x+175,y+17),f'{key[0]}   {key[1]:02}',font=font(17),anchor='mm',fill='white')
    d.rectangle((x+2,y+34,x+347,y+242),fill='#516780')
    for k,p in enumerate(pairs[key]):
        q=p.crop((32,9,162,167)).resize((171,208),1)
        sheet.paste(q,(x+3+173*k,y+34),q)
sheet.save(out/'sheet.png')
movie=out/'acid.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1152x630','-r','60','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
count=0
for rate in (1,3):
    for n in sources:
        seq=list(range(len(sources[n])))
        if clips[n]['wrapMode']==1:seq+=seq[clips[n]['loopStart']:]
        for i in seq:
            canvas=Image.new('RGB',(1152,630),'#192839');d=ImageDraw.Draw(canvas)
            for k,(im,label) in enumerate(zip(pairs[n,i],['原版小骑士','灰泽满   Test 41'])):
                x=k*576
                d.rectangle((x+2,42,x+573,581),fill='#50637d')
                d.line((x+2,501,x+573,501),fill='#778da6')
                d.text((x+288,21),label,font=font,anchor='mm',fill='white')
                q=im.resize((576,540),0);canvas.paste(q,(x,42),q)
            label='原速' if rate==1 else '三倍慢放'
            d.text((576,605),f'{n}   /   {i:02}      '+label,font=font,anchor='mm',fill='white')
            dt=round(60/clips[n]['fps'])*rate
            proc.stdin.write(canvas.tobytes()*dt);count+=dt
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count
print(archive,count)

