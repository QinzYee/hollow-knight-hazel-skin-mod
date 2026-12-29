"""Test 12. Render standalone jelly spell layers into the game's native UV slots."""
import json,sys,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence,ImageFilter
from pack_scream import pack, SOURCE
from pack_superdash import into_atlas
from native_v1 import read_clips
from review_carry_v1 import atlas
root=Path(__file__).resolve().parents[1]
out=root/'result_show/1.0/jelly-12'
out.mkdir(parents=True,exist_ok=True)
dest=Path(sys.argv[2])
sheet=Image.open(root/'art/jelly-cels-v12.png').convert('RGBA')
assert sheet.size==(1536,1024)
cels={}
for z in range(2):
    for i in range(3):
        cel=sheet.crop((512*i,512*z,512*i+512,512*z+512))
        mask=cel.getchannel('A').point(lambda a:255 if a>124 else 0)
        cels[z,i]=cel.crop(mask.getbbox())
# Native object x,y and initial scale including the tk2d sprite's own scale.
geometry={'Scream1':(0,2.59,1.806,2.114),'Scream2':(-.02,3.66,2.520324*1.54,2.520324*1.45),
          'Scream1 Base':(0,-.01,1.92,1.776),'Scream2 Base':(0,1.03,3.13774*1.15,3.13774*1.12)}
def render(name,i,info,size):
    z=int('2' in name)
    ground='Base' in name
    w,h=size
    ox,oy,sx,sy=geometry[name]
    l,b,r,t=info['worldBounds']
    x=-l*w/(r-l)
    ss=3
    layer=Image.new('RGBA',(w*ss,h*ss))
    pen=ImageDraw.Draw(layer)
    ink,mid,lit=(('#161821','#36524e','#739388') if z else ('#303439','#79968c','#c9dbc6'))
    def brush(points,col):
        line=[]
        for k,p in enumerate(points):
            a,q,f=points[k-1],points[(k+1)%len(points)],points[(k+2)%len(points)]
            for j in range(9):
                v=j/9
                line.append(tuple(round(ss*(p[m]+(q[m]-p[m])*v*v*(3-2*v)+.44*v*(1-v)*((1-v)*(q[m]-a[m])-v*(f[m]-p[m])))) for m in (0,1)))
        pen.polygon(line,col)
    def bead(cx,cy,dx,dy,rad):
        def shape(s,c):
            brush([(cx+s*(a*rad+d*dx),cy+s*(b*rad+d*dy)) for a,b,d in
                   [(-1,0,0),(-.66,-.84,0),(.26,-1,0),(1,-.2,0),(.76,.68,.18),(0,0,1),(-.7,.61,.16)]],c)
        shape(1,ink);shape(.69,mid)
        if rad>4:shape(.36,lit)
    if ground and z and i==9:
        fade=.12
        bead(w*.55,h*.32,18,23,6)
    elif ground:
        fade=[1,1,1,.98,.88,.72,.5,.27,.14,.06][i]
        base=h*.92
        for s in [-1,1]:
            for j in range(5):
                u=(i*.115+j*.208)%1
                a=x+s*min(x,w-x)*(.17+.68*u)
                peak=base-h*(.13+.53*math.sin(math.pi*u))*(.8 if j%2 else 1)
                for factor,col in [(1,ink),(.76,mid),(.41,lit)]:
                    end=x+(a-x)*factor
                    top=base-(base-peak)*factor
                    brush([(x,base),(end-(end-x)*.32,top+(base-top)*.63),(end-s*5,top),(end+s*3,top+3),
                        (end-(end-x)*.12,top+(base-top)*.61),(end+(x-end)*.02,base-3)],col)
                if j%2:bead(a,peak,-s*5,6,3)
    elif i==11:
        fade=.29
        for j in range(9):
            u=j/8
            bead(w*(.14+.71*u),h*(.43+.22*math.sin(j*4)),(4-j)*3,13+2*j,3+j%5)
    elif i==12:
        fade=.16
        bead(w*.5,h*.4,-w*.14,h*.49,min(w,h)*.28)
    else:
        # Set different silhouettes on lift, impact, rebound and breakup.
        pose=[0,2,1,1,0,1,1,0,1,2,2,2][i]
        fade=[.94,1,1,1,1,1,1,.99,.93,.73,.44,.19][i]
        width=[.7,.72,.86,.89,.86,.9,.88,.82,.81,.62,.39,.18][i]
        room=min(w/2,x,w-x)-4
        cw=2*room*width
        cel=cels[z,pose]
        ch=min(cw*cel.height/cel.width*sx/sy,h*[.6,.76,.76,.75,.64,.75,.74,.64,.72,.76,.55,.32][i])
        top=h*[.19,.08,.04,.026,.12,.034,.03,.1,.04,.025,.04,.1][i]
        cy=top+ch*.59
        base=h-5
        for s in [-1,1]:
            def jet(pts,col):
                brush([(x+s*room*u*min(1,cw/(room*1.15)) if v>.54 else x+s*room*u,base+(cy-base)*v) for u,v in pts],col)
            wave=math.sin(i*1.73+s)*.08
            jet([(-.14,.03),(.13,.16),(.23,.51),(.61,.94),(.17,1.04),(-.11,.77)],ink)
            jet([(-.06,.04),(.09,.23),(.19,.51),(.56,.93),(.08,1.01),(-.09,.8)],mid)
            jet([(.03,.17),(.11,.43),(.34,.89),(.18,.84)],lit)
            if i:
                jet([(.1,.07),(.42,.29),(.78,.46+wave),(.85,.4+wave),(.58,.29),(.33,.18)],ink)
                jet([(.25,.16),(.57,.37+wave),(.76,.42+wave),(.52,.29)],mid)
                for j in range(6):
                    u=((j*17+i*7+s*3)%71)/71
                    bead(x+s*room*(.29+.62*u),base-(base-cy)*(.08+.82*u),-s*(5+7*u),8+13*u,2+j%3*2)
        layer=layer.filter(ImageFilter.GaussianBlur(1.1*ss))
        if i<11 and (i or not z):
            pic=cel.resize((round(cw*ss),round(ch*ss)),Image.Resampling.LANCZOS)
            layer.alpha_composite(pic,(round((x-cw/2)*ss),round(top*ss)))
    if ground:
        layer=layer.filter(ImageFilter.GaussianBlur(1.45*ss))
    result=layer.resize(size,Image.Resampling.LANCZOS)
    result.putalpha(result.getchannel('A').point(lambda a:round(a*fade)))
    return result
manifest=json.loads((SOURCE/'manifest.json').read_text(encoding='utf8'))
group=next(g for g in manifest['groups'] if g['id']=='scream')
clips={}
for row in group['rows']:
    for c in row['clips']:
        name=c['name']
        if name not in geometry:continue
        frames=[]
        for i,f in enumerate(c['frames']):
            stock=Image.open(SOURCE/f['file']).convert('RGBA')
            new=render(name,i,f,stock.size)
            assert new.getbbox(),(name,i,f)
            frames.append((f,stock,new))
        clips[name]=(c['fps'],frames)
pack(dest,clips)
for name,(fps,frames) in clips.items():
    sheet=Image.open(dest/('HazelShriek.png' if '2' in name else 'GreenJellyScream.png'))
    for f,stock,new in frames:
        tile=sheet.crop(f['atlasRect'])
        assert tile.tobytes()==into_atlas(new,f['uvCornerOrder']).tobytes()
    print(name,len(frames),fps)
hero=atlas(dest)
_,raw=read_clips(Path(sys.argv[1]),[0,115,112,114,116,113])
def compose(z,t,original):
    canvas=Image.new('RGBA',(448,482),'#49536a')
    d=ImageDraw.Draw(canvas)
    d.rectangle((0,441,448,482),'#1a1c2a')
    d.line((0,440,448,440),'#9790a2')
    scale=39
    for suffix in ('',' Base'):
        name='Scream'+str(1+z)+suffix
        fps,frames=clips[name]
        j=math.floor(t*fps+.00001)
        if 0<=j<len(frames):
            info,stock,new=frames[j]
            a=stock if original else new
            l,b,r,u=info['worldBounds']
            x,y,sx,sy=geometry[name]
            a=a.resize((round((r-l)*sx*scale),round((u-b)*sy*scale)),Image.Resampling.LANCZOS)
            canvas.alpha_composite(a,(round(224+(x+l*sx)*scale),round(387-(y+u*sy)*scale)))
    j=round(t*1000)//50
    suffix=' 2' if z else ''
    k=('Idle',0) if j<-2 or j>6 else ('Scream Start',j+2) if j<0 else (('Scream End' if j==6 else 'Scream')+suffix,j%6)
    key=k[0]+'|'+str(k[1])
    if original or key not in hero:
        a,x,y,_=raw[k];pic=Image.fromarray(a)
    else:pic=hero[key];x,y=-72,-54
    canvas.alpha_composite(pic.resize((round(pic.width*scale/64),round(pic.height*scale/64)),Image.Resampling.LANCZOS),(round(224+x*scale/64),round(387+y*scale/64)))
    return canvas.convert('RGB')
def save(seq,name,speed):
    path=out/(name+'.gif')
    durations=[(round((i+1)*100/60*speed)-round(i*100/60*speed))*10 for i in range(len(seq))]
    seq[0].save(path,save_all=True,append_images=seq[1:],duration=durations,disposal=1,loop=0,optimize=False)
    with Image.open(path) as g:assert sum(f.info['duration'] for f in ImageSequence.Iterator(g))==sum(durations)
for z,name in enumerate(['normal','void']):
    seq=[]
    page=Image.new('RGB',(4*224,4*241),'#222330')
    for tick in range(-15,60):
        pair=Image.new('RGB',(896,482))
        for col in range(2):pair.paste(compose(z,tick/60,col==0),(448*col,0))
        seq.append(pair)
        if tick==9:pair.save(out/(name+'.png'))
        if tick%3==0 and -2<=tick//3<=13:
            idx=tick//3+2
            frame=pair.crop((448,0,896,482)).resize((224,241))
            ImageDraw.Draw(frame).text((5,5),str(idx-2),fill='white')
            page.paste(frame,(224*(idx%4),241*(idx//4)))
    page.save(out/(name+'-sheet.png'))
    save(seq,name,1)
    save(seq,name+'-slow',3)

