"""Read the distributable, check registration and render at fixed pixels per unit."""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import label

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'result_show'
OUT.mkdir(exist_ok=True)
BASE='Hazel-0.5.58-'


def load(version):
    with ZipFile(ROOT/f'dist/HazelKnight-0.5.{version}-HK-1.5.12620-win64.zip') as z:
        assert not z.testzip()
        files={Path(s.replace(chr(92),'/')).name:s for s in z.namelist()}
        assert 'HazelKnight.dll' in files
        atlas=Image.open(BytesIO(z.read(files['Hazel.png']))).convert('RGBA')
        assert max(atlas.size)<=4096
        index=z.read(files['Hazel.tsv']).decode().splitlines()
    poses={}
    occupied=Image.new('1',atlas.size)
    known=set()
    for row in index:
        k,*f=row.split()
        x,y,w,h,ax,ay=map(int,f)
        assert k not in poses and x>0 and y>0 and x+w<atlas.width and y+h<atlas.height,k
        rect=x,y,x+w,y+h
        if rect not in known:
            assert not occupied.crop((x-1,y-1,x+w+1,y+h+1)).getbbox(),k
            occupied.paste(1,rect)
            known.add(rect)
        im=atlas.crop(rect)
        assert im.getbbox(),k
        poses[k]=im,ax,ay
    print(version,atlas.size,len(poses),len(known))
    return poses


def place(a,pose,x,y):
    im,u,v=pose
    a.paste(im,(x-u,y-v),im)


def compare(old,new):
    a=Image.new('RGB',(1200,622),'#27374b')
    d=ImageDraw.Draw(a)
    for i,p in enumerate([old,new]):
        y=i*311
        d.rectangle((0,y+30,1199,y+310),fill='#50627a')
        d.text((16,y+7),'0.5.'+str(57+i)+'    /    132 PX PER UNIT',fill='#e1eaf1',font_size=14)
        for x,k in zip([99,291,477,700,1035],['idle','stride0','jump_apex','slash_follow','sit_sleep']):
            place(a,p[k],x,y+298)
    a.save(OUT/(BASE+'compare.png'))


def preview(p,clips):
    tracks=[clips['Run'][-7:],clips['Airborne']+clips['Double Jump'],
            clips['Slash'][:6]+clips['SlashAlt'][:6],['sit','sit_lean','sit_nod','sit_sleep','sit_sleep','sit_nod','sit_lean','sit']]
    frames=[]
    for i in range(48):
        a=Image.new('RGB',(720,672),'#25344a')
        d=ImageDraw.Draw(a)
        for j,track in enumerate(tracks):
            x=j%2*360
            y=j//2*336
            k=track[(i//2 if j==3 else i)%len(track)]
            d.rectangle((x+3,y+3,x+356,y+332),fill='#50627a')
            d.line((x+10,y+305,x+350,y+305),fill='#718098')
            d.text((x+14,y+310),k,fill='white',font_size=13)
            place(a,p[k],x+(130 if j==2 else 165),y+304)
        frames.append(a)
    frames[0].save(OUT/(BASE+'motion.gif'),save_all=True,append_images=frames[1:],duration=105,loop=0,disposal=2)


def catalog(p,keys):
    for z in range(0,len(keys),100):
        a=Image.new('RGB',(2200,3030),'#52667a')
        for j,k in enumerate(keys[z:z+100]):
            im=p[k][0].copy()
            im.thumbnail((214,276),Image.Resampling.LANCZOS)
            u=j%10*220
            v=j//10*303
            a.paste(im,(u+(220-im.width)//2,v+277-im.height),im)
            ImageDraw.Draw(a).text((u+10,v+281),str(z+j)+' '+k,fill='white',font_size=13)
        a.save(OUT/(BASE+f'frames-{1+z//100}.png'))


if __name__=='__main__':
    old,p=load(57),load(58)
    assert old.keys()==p.keys() and len(p)==397
    clips={}
    for line in (ROOT/'dist/motion-work/clips58.tsv').read_text().splitlines():
        name,keys=line.split('\t')
        clips[name]=keys.split()
        assert all(k in p for k in clips[name]),name
    assert len(clips)==39
    for k,(im,x,y) in p.items():
        ids,n=label(np.asarray(im)[:,:,3]>125,structure=np.ones((3,3)))
        sizes=sorted(np.bincount(ids.ravel())[1:],reverse=True)
        assert len(sizes)==1 or sizes[1]<=8,(k,sizes)
    print('Passed clip, geometry and connected-component checks.')
    compare(old,p)
    preview(p,clips)
    catalog(p,list(old))

