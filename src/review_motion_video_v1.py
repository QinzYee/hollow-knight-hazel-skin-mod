"""Offline atlas review. Run review_knit_v1.py --light --film first."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,sys,subprocess,math,imageio_ffmpeg
from native_v1 import read_clips
root=Path('result_show/1.0/motion-review')
root.mkdir(parents=True,exist_ok=True)
cache=root.parent/'jk-057-light/film-frames'
dest=Path(sys.argv[2])
atlas=Image.open(dest/'Hazel.png').convert('RGBA')
rows={}
for j,(key,*vals) in enumerate(csv.reader((dest/'Hazel.tsv').read_text().splitlines(),delimiter='\t')):
    n,i,s=key.split('|')
    rows[n,int(i)]=j,s,*map(int,vals)
names=list(dict.fromkeys(n for n,i in rows))
clips,raw=read_clips(Path(sys.argv[1]),dict.fromkeys(names))
assert len(names)==127 and all(raw[k][3]==r[1] for k,r in rows.items())
groups=[('日常与移动',[16,51,35,36,45,48,49,22,23,24,19,20,21]),('转身与进出门',[125,126,122,123,124]),('跳跃与冲刺',[1,4,6,18,14,47,2,3,53,54]),('骨钉攻击',[41,42,50,5,52]),('骨钉技',[94,95,96,97,98]),('法术与聚集',[7,8,9,30,31,32,33,40,37,38,39,10,12,13,11]),('超级冲刺',[62,63,64,65,67,66]),('梦之钉与梦之门',list(range(99,110))),('提灯与地图',[60,61,27,26,28,29,25]),('水面动作',[57,58,56,59,55]),('长椅与苏醒',[110,111,112,119,120,121,114,115,116,118,113,117]),('受伤与复归',[34,17,46,44,43,0,15]),('乌恩形态',list(range(68,94)))]
assert sorted(sum([g for _,g in groups],[]))==list(range(127))
study=[('待机与奔跑',[16,35]),('转身',[16,125,126,16]),('进出门',[122,123,124]),('横斩',[41,42]),('上劈与下劈',[50,5])]
fonts={s:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',s) for s in (18,20,23,26,30)}
ff=imageio_ffmpeg.get_ffmpeg_exe()
mint='#9fe6cf';white='#f1f5ff';dim='#b0c2da'
def paint(k):
    a,x,y,s=raw[k]
    native=(Image.fromarray(a),x,y)
    if k not in rows:return [native,native],'原帧回退'
    j,_,l,t,w,h,u,v=rows[k]
    if (cache/f'{j}.png').exists():
        return [native,(Image.open(cache/f'{j}-flat.png').convert('RGBA'),-u,-v),(Image.open(cache/f'{j}.png').convert('RGBA'),-u,-v)],'轻阴影试穿'
    return [native,(atlas.crop((l,t,l+w,t+h)),-u,-v)],'Test 29'
def movie(short):
    title='uniform' if short else 'all-motions'
    data=study if short else groups
    folder=root/title
    folder.mkdir(exist_ok=True)
    paths=[];markers=[];index=[];tick=0;seen=set()
    for g,(label,ids) in enumerate(data,1):
        markers.append((tick,label))
        print(title,label,tick/30,flush=True)
        for idx in ids:
            n=names[idx];fps=clips[n]['fps']
            keys=[(n,i) for i in range(len(clips[n]['frames']))]
            poses=[paint(k) for k in keys]
            if short: assert all(len(p)==3 for p,_ in poses)
            seen.update(keys)
            count=len(keys)
            index.append((f'{tick//1800:02}:{tick//30%60:02}.{tick%30*1000//30:03}',label,n,count))
            # One scale and pivot across a clip, including long nail arcs.
            scale=min([3.22]+[min((194 if short else 294)/max(1,abs(x+box[0]),abs(x+box[2])),202/max(1,-y-box[1]),291/max(1,y+box[3])) for pics,_ in poses for im,x,y in pics if (box:=im.getbbox())])
            for rate in ([1,.35] if short else [1,.5]):
                if count==1 and rate!=1:continue
                span=max(30 if count==1 else 1,round(count*30/fps/rate))
                if rate!=1:span=max(span,28)
                for i,(pics,status) in enumerate(poses):
                    dt=round((i+1)*span/count)-round(i*span/count)
                    if dt<=0:continue
                    im=Image.new('RGB',(1280,720),'#131f31');d=ImageDraw.Draw(im)
                    def txt(x,y,t,size=23,c=white,anchor='lm'):d.text((x,y),t,font=fonts[size],fill=c,anchor=anchor)
                    txt(36,40,f'{g:02}   /   {label}',26,mint)
                    txt(1244,40,n,26,white,'rm')
                    centers=[224,640,1056] if short else [328,952]
                    labels=['原版','纯色上衣','轻阴影上衣'] if short else ['原版','灰泽满  ·  '+status]
                    for cx,(pic,x,y),tag in zip(centers,pics if short else (pics[0],pics[-1]),labels):
                        half=205 if short else 308
                        d.rounded_rectangle((cx-half,82,cx+half,610),13,fill='#465974')
                        txt(cx,110,tag,20,white,'mm')
                        px,py=cx+round(scale*x),310+round(scale*y)
                        pic=pic.resize((round(scale*pic.width),round(scale*pic.height)),Image.Resampling.LANCZOS)
                        im.paste(pic,(px,py),pic)
                    txt(36,653,f'帧号   {i:02}  /  {count-1:02}',23)
                    txt(640,653,'原速' if rate==1 else '慢放',23,mint,'mm')
                    txt(1244,653,raw[keys[i]][3],18,dim,'rm')
                    d.rectangle((36,693,1244,697),fill='#344860')
                    d.rectangle((36,693,36+round(1208*(i+1)/count),697),fill=mint)
                    path=folder/f'{len(paths):05}.png'
                    im.save(path,compress_level=1)
                    paths.append((path,dt));tick+=dt
    assert len(seen)==(112 if short else 860)
    meta=root/(title+'.ffmeta')
    with meta.open('w',encoding='utf8') as f:
        print(';FFMETADATA1',file=f)
        for (t,label),(end,_) in zip(markers,markers[1:]+[(tick,'')]):
            print(f'[CHAPTER]\nTIMEBASE=1/30\nSTART={t}\nEND={end}\ntitle={label}',file=f)
    (root/(title+'.tsv')).write_text('\n'.join('\t'.join(map(str,r)) for r in index),encoding='utf-8-sig')
    manifest=root/(title+'.ffconcat')
    manifest.write_text('ffconcat version 1.0\n'+''.join(f"file '{p.relative_to(root).as_posix()}'\noption framerate 30\nduration {dt/30:.8f}\n" for p,dt in paths)+f"file '{paths[-1][0].relative_to(root).as_posix()}'\noption framerate 30\n",encoding='utf8')
    subprocess.run([ff,'-loglevel','error','-y','-safe','0','-f','concat','-i',str(manifest),'-i',str(meta),'-map','0:v','-map_chapters','1','-vf','fps=30','-frames:v',str(tick),'-c:v','libx264','-preset','veryfast','-crf','15','-g','30','-pix_fmt','yuv420p','-movflags','+faststart',str(root/(title+'.mp4'))],check=True)
    print('OK',title,tick,flush=True)
movie(True)
movie(False)

