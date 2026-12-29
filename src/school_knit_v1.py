"""Flat uniform study, using the actual 0.5.57 collar and accessories."""
from PIL import Image,ImageDraw
from math import sin,radians
from pathlib import Path
from functools import lru_cache
from io import BytesIO
from zipfile import ZipFile

CLOTH='#514c57'
@lru_cache(maxsize=2)
def insignia(front):
    root=Path(__file__).resolve().parents[1]
    with ZipFile(next((root/'dist').glob('HazelKnight-0.5.57-HK-*.zip'))) as z:
        prefix='BepInEx/plugins/HazelKnight/Hazel.'
        rows=z.read(prefix+'tsv').decode('utf-8-sig').splitlines()
        name='front' if front else 'idle'
        x,y,w,h,u,v=map(int,next(line.split()[1:] for line in rows if line.startswith(name+'\t')))
        x+=u-48;y+=v-128
        piece=Image.open(BytesIO(z.read(prefix+'png'))).crop((x,y,x+103,y+83)).convert('RGBA')
    # Isolate the two badges and V collar, leaving behind the old sleeve creases.
    mask=Image.new('L',piece.size)
    d=ImageDraw.Draw(mask)
    if front:
        d.polygon([(35,7),(68,7),(69,13),(55,33),(62,34),(64,40),(56,42),(63,52),(62,59),(49,63),(31,60),(32,51),(39,41),(34,39),(35,34),(42,32)],255)
        d.polygon([(23,22),(38,30),(28,49),(13,43)],255)
    else:
        d.polygon([(34,7),(60,7),(63,11),(47,33),(53,34),(54,40),(46,42),(54,53),(52,59),(39,62),(23,59),(24,51),(32,41),(28,40),(30,34),(34,32),(30,19)],255)
        d.polygon([(19,22),(34,28),(26,49),(9,43)],255)
    piece.putalpha(mask)
    return piece

def trim(canvas,x,y,scale_x,scale_y,front):
    badge=insignia(front)
    w,h=round(103*scale_x),round(83*scale_y)
    canvas.alpha_composite(badge.resize((w,h),Image.Resampling.LANCZOS),
                           (round(x-(48 if front else 40)*scale_x),round(y-7*scale_y)))
def cloth_light(im,project,clip=False):
    """Two broad shadow shapes in garment coordinates. No stroke or print."""
    import numpy as np
    from PIL import ImageChops
    mask=Image.new('L',im.size)
    pen=ImageDraw.Draw(mask)
    def shape(points):
        pen.polygon([project(x,y) for x,y in points],255)
    # Shade beneath the chin, wrapping into the receding side of the torso.
    shape([(-1.2,-.1),(1.2,-.1),(1.2,1.1),(-1.2,1.1),(-1.2,.91),
           (-.62,.87),(-.08,.86),(.29,.82),(.48,.75),(.60,.63),
           (.62,.48),(.54,.34),(.29,.27),(-.18,.22),(-.72,.13),(-1.2,.08)])
    if clip:
        fabric=Image.fromarray((np.all(np.asarray(im)[:,:,:3]==[81,76,87],axis=2)*255).astype('uint8'))
        mask=ImageChops.multiply(mask,fabric)
    im.paste('#413e4c',(0,0,*im.size),mask)

def joint_top(im,cloth,turn,back,ny,hem):
    import motion_v1 as rig
    if getattr(rig,'cloth_light',False):
        cloth_light(im,lambda u,v:rig.point(*cloth(.86*u,.32+.60*v)),True)
    if back:return
    front=abs(turn)<20
    p=cloth(-.32*sin(radians(turn)),.32)
    x,y=rig.point(*p)
    trim(im,x,y,1.5,min(1.6,max(.83,(hem-ny-12)*.068)),front)
def original_trim(source):
    # Artwork coordinates on the 1.0 master, shared by the two clothing rigs.
    mask=Image.new('L',source.size)
    d=ImageDraw.Draw(mask)
    def keep(points):
        d.polygon([(160+x,1150+y) for x,y in points],255)
    keep([(112,30),(306,28),(322,67),(226,160),(226,193),(189,229),(150,191),(162,127),(133,107)])
    keep([(96,106),(168,132),(133,226),(62,201)])
    keep([(238,127),(350,121),(361,158),(347,170),(371,201),(364,224),(328,238),(295,245),(246,235),(235,218),(240,194),(262,166),(239,163)])
    return Image.composite(source,Image.new('RGBA',source.size),mask)

def knit_texture(source,shade=False,original=False):
    # Paint only the old torso interior; keep the 1.0 skirt, grip and edge ink.
    tex=Image.new('RGBA',source.size,CLOTH)
    if shade:
        cloth_light(tex,lambda u,v:(380+22*v+u*(106+94*v),1220+374*v))
    if not original:trim(tex,377,1200,5.4,5.7,False)
    mask=Image.new('L',source.size)
    ImageDraw.Draw(mask).polygon([(212,1337),(254,1230),(283,1183),(456,1179),(492,1220),(520,1270),(556,1344),
         (586,1429),(595,1503),(584,1510),(593,1540),(595,1565),(576,1572),(558,1573),(533,1571),(519,1588),(504,1592),(474,1596),(433,1598),(390,1596),(329,1584),(272,1570),(240,1557),(211,1538),(207,1523),
         (203,1501),(217,1424),(231,1362)],fill=255)
    # The shoulder slopes inside the old fill polygon. Protect both sides
    # in source space before resampling the coat for idle and run.
    import numpy as np
    alpha=np.asarray(source.getchannel('A'))
    edge=ImageDraw.Draw(tex)
    for y in range(1192,1460):
        row=np.flatnonzero(alpha[y]>128)
        if not row.size: continue
        inset=round(32*min(1,(1460-y)/45))
        edge.line((0,y,int(row[0])+inset,y),'#201c1b')
        edge.line((int(row[-1])-inset,y,source.width-1,y),'#201c1b')
    result=Image.composite(tex,source,mask)
    if original is True:result.alpha_composite(original_trim(source))
    result.putalpha(source.getchannel('A'))
    return result

