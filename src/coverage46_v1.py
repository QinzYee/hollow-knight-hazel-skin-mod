from pathlib import Path
import sys,csv,zipfile,re,subprocess,struct
import UnityPy,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
g=Path(sys.argv[1])
stage=Path('dist/HazelKnight-1.0.0-test46')
target=stage/'BepInEx/plugins/HazelKnight'
out=Path('result_show/1.0/coverage-46')
base=stage.with_name(stage.name[:-2]+'45')
import UnityPy,re,struct
def level(i):
 e=UnityPy.load(str(g/f'level{i}'))
 a=next(a for a in e.assets if a.name==f'level{i}')
 return a.objects,a.externals
env=UnityPy.load(str(g/'globalgamemanagers'))
scenes=next(a for a in env.objects if a.type.name=='BuildSettings').read().scenes

# Verify authored actors and referenced libraries directly in the game scenes.
for i,scene in [(76,'Crossroads_ShamanTemple'),(27,'Room_Fungus_Shaman'),(101,'Ruins1_24'),(102,'Ruins1_24_boss')]:
    assert Path(scenes[i]).stem==scene
    o,ext=level(i)
    actors=[v.read() for v in o.values() if v.type.name=='GameObject' and b'Knight Cutscene Animator' in v.get_raw_data() and v.read().m_Name=='Knight Cutscene Animator']
    assert len(actors)==1
    blobs=[o[p.component.path_id].get_raw_data() for p in actors[0].m_Component]
    ref=next(j+1 for j,x in enumerate(ext) if x.path=='resources.assets')
    assert any(b[44:60]==struct.pack('<iqi',ref,20600,27) for b in blobs)
    assert any(b[32:44]==struct.pack('<iq',ref,20598) for b in blobs)
assert 'Dream_Mighty_Zote' in (target/'ArrivalScenes.txt').read_text().splitlines()
src=Path('src/DreamArrival.cs').read_text(encoding='utf-8-sig')
assert re.findall(r'new Vector3\((-?w),(-?h),0\)',src)==[('-w','-h'),('w','-h'),('-w','h'),('w','h')]
assert 'mesh.triangles = new [] {0,3,1,2,3,0}' in src
order=re.findall(r'uv\[(\d)\]=new Vector2\(([lr]),([bt])\)',src)
assert order==[('0','l','b'),('1','r','b'),('2','l','t'),('3','r','t')]
def raster(im,old=False):
    # Sample pixel centres through both triangles. The old upper corners were reversed.
    w,h=im.size
    y,x=np.mgrid[:h,:w];t=1-(y+.5)/h;s=(x+.5)/w
    u=[float(a=='r') for _,a,b in order]
    if old:u[2],u[3]=u[3],u[2]
    q=np.where(s>=t,(1-s)*u[0]+t*u[3]+(s-t)*u[1],(t-s)*u[2]+s*u[3]+(1-t)*u[0])
    return Image.fromarray(np.asarray(im)[y,(q*w).astype(int)])
tiles={}
for name,w,h,cols,n in [('Arrival',448,400,4,17),('ShadeCloak',192,192,5,25)]:
    page=Image.open(target/(name+'.png')).convert('RGBA')
    for j in range(n):
        x=j%cols*(w+4)+2;y=j//cols*(h+4)+2
        cell=page.crop((x,y,x+w,y+h));p=raster(cell)
        assert p.tobytes()==cell.tobytes()
        if name=='Arrival':tiles[j+2]=p
def original(r):
 def pts(key):return np.array([list(map(float,p.split(','))) for p in r[key].split()])
 xy=np.rint(pts('boundsXY')*64).astype(int)
 uv=np.rint(pts('uvXY')*atlas.size).astype(int);uv[:,1]=atlas.height-uv[:,1]
 x,y=xy.min(0);X,Y=xy.max(0)
 yy,xx=np.mgrid[Y-1:y-1:-1,x:X]
 lut=np.linalg.lstsq(np.c_[xy,np.ones(len(xy))],uv,rcond=None)[0]
 u,v=np.floor(np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@lut).astype(int).transpose(2,0,1)
 p=Image.new('RGBA',(448,400));p.paste(Image.fromarray(pixels[v,u]),(224+x,200-Y))
 return p

def texture(asset,i):
    env=UnityPy.load(str(g/asset))
    return next(a for a in env.assets if a.name==asset).objects[i].read().image.convert('RGBA')
rows=list(csv.DictReader(open('docs/v1.0/frames.csv',encoding='utf-8-sig')))
db={r[0]:list(map(int,r[1:])) for r in csv.reader((target/'Hazel.tsv').read_text().splitlines(),delimiter='\t')}
selected=dict(csv.reader((out/'magic.tsv').read_text().splitlines(),delimiter='\t'))
page=Image.open(target/'Hazel.png').convert('RGBA')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
movie=out/'compare.mp4'
proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1344x496','-r','24','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=subprocess.PIPE)
count=0
for lib,asset,tid in [('48','sharedassets242.assets',7),('20600','resources.assets',376)]:
    atlas=texture(asset,tid);pixels=np.asarray(atlas)
    for r in rows:
        if r['library']!=lib:continue
        arrival=lib=='48'
        if (r['slot']!='0' if arrival else not r['clip'].startswith('Collect Magical ')):continue
        assert int(r['texture'])==tid
        a=original(r);i=int(r['frame'])
        if arrival:
            j=int(r['sprite'][-4:])
            c=tiles.get(j,a);b=raster(c,True) if j>=2 else a
        else:
            b=a
            k=selected[r['clip']+'|'+r['frame']+'|'+r['sprite']]
            x,y,w,h,u,v=db[k]
            c=Image.new('RGBA',a.size);c.paste(page.crop((x,y,x+w,y+h)),(224-u,200-v))
        frame=Image.new('RGB',(1344,496),'#151e31');d=ImageDraw.Draw(frame)
        for m,(p,label) in enumerate([(a,'原版'),(b,'Test 45 · 离线复现'),(c,'Test 46 · 修正后')]):
            x=m*448;d.rectangle((x+1,46,x+446,445),fill='#495773')
            d.text((x+224,23),label,font=font,fill='white',anchor='mm')
            if not arrival:p=p.crop((112,100,336,300)).resize((448,400),0)
            frame.paste(p,(x,46),p)
        d.text((672,470),r['clip']+'   /   '+str(i).zfill(2)+'     三倍慢放 · 分段展示',font=font,fill='white',anchor='mm')
        if arrival and i==13:frame.save(out/'zote.png')
        if r['clip']=='Collect Magical 2' and i==6:frame.save(out/'fireball.png')
        proc.stdin.write(frame.tobytes()*6);count+=6
proc.stdin.close()
assert proc.wait()==0 and imageio_ffmpeg.count_frames_and_secs(str(movie))[0]==count==390
info=(base/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 45','Test 46')
(stage/'README.txt').write_text('\n'.join(info+['修正入梦抵达、暗影披风及黑吼获取贴图错位。接入白波等四处获取演出。离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==12 and z.testzip() is None
    for name in z.namelist():
        assert z.read(name)==(stage/name).read_bytes()
        if name.endswith(('.png','.tsv','.txt')) and name!='README.txt':assert z.read(name)==(base/name).read_bytes()
print(archive,count)

