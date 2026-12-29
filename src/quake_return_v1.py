"""Test 15: tint stock dive cels; reuse the archived 0.5.58 shadow assets."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageSequence
import numpy as np
from pack_superdash import into_atlas
from pack_quake import SHADOW_SLAM,SHADOW_STRANDS,shadow_energy,SOURCE,MINT_CLIPS,SHADOW_CLIPS
dest=Path(sys.argv[1])
old=Path('dist/HazelKnight-0.5.58/BepInEx/plugins/HazelKnight')
out=Path('result_show/1.0/quake-16')
out.mkdir(parents=True,exist_ok=True)
group=next(g for g in json.loads((SOURCE/'manifest.json').read_text(encoding='utf8'))['groups'] if g['id']=='quake')
names={235:'GreenJellyQuake.png',400:'GreenJellyQuakeNeutral.png'}
sheets={235:Image.new('RGBA',(2048,2048)),400:Image.open(old/names[400]).copy()}
shadow='GreenJellyQuakeShadow.png'
legacy=Image.open(old/shadow).copy()
def unpack(sheet,f):
    order=f['uvCornerOrder']
    return into_atlas(sheet.crop(f['atlasRect']),[order.index(i) for i in range(4)])
def green(im):
    a=np.array(im)
    v=a[:,:,:3].max(axis=2)
    for channel,stops in enumerate([(0,15,49,105,175),(0,74,157,224,255),(0,50,110,168,199)]):
        a[:,:,channel]=np.interp(v,[0,64,128,192,255],stops)
    return Image.fromarray(a)
for row in group['rows']:
 for c in row['clips']:
    n=c['name']
    if n not in MINT_CLIPS|SHADOW_CLIPS:continue
    seq=[]
    for f in c['frames']:
        im=Image.open(SOURCE/f['file']).convert('RGBA')
        sheet=sheets[f['texturePathID']]
        if n in MINT_CLIPS:
            sheet.paste(into_atlas(green(im),f['uvCornerOrder']),f['atlasRect'])
        new=unpack(sheet,f)
        assert new.size==im.size and new.getbbox()
        if n in MINT_CLIPS:assert new.tobytes()==green(im).tobytes()
        if n=='Quake Blast':
            clean=shadow_energy(im,SHADOW_STRANDS[SHADOW_SLAM][len(seq)],((68,118,89),(51,92,71)))
            legacy.paste(into_atlas(clean,f['uvCornerOrder']),f['atlasRect'])
        pics=[im,new]
        if n in ('Quake Charge','Quake Blast'):pics.append(unpack(legacy,f))
        page=Image.new('RGB',(320*len(pics),240),'#344059')
        for i,p in enumerate(pics):
            p.thumbnail((315,210))
            page.paste(p,(320*i+160-p.width//2,122-p.height//2),p)
            ImageDraw.Draw(page).text((320*i+8,4),['Stock','Mint' if n in MINT_CLIPS else 'Shadow','Shadow'][i])
        seq.append(page)
    times=[round(100*(i+1)/c['fps']*3)*10-round(100*i/c['fps']*3)*10 for i in range(len(seq))]
    seq[0].save(out/(n.replace(' ','-')+'.gif'),save_all=True,append_images=seq[1:],duration=times,loop=0,disposal=2)
    if n=='Quake Blast':seq[1].save(out/'impact.png')
    print(n,len(seq))
for i,a in sheets.items():a.save(dest/names[i])


legacy.save(dest/shadow)
