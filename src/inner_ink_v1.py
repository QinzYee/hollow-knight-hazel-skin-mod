"""Balance internal ink on Test 21 silhouettes, without expanding their alpha."""
import csv,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image

def internal(im):
    src=np.array(im)
    r,g,b,a=src.astype(np.float32).transpose(2,0,1)
    def ramp(t):return np.clip(t,0,1)
    def density(m):return nd.uniform_filter(m.astype(np.float32),7,mode='constant')
    def spread(m):
        cross=nd.maximum_filter(m,footprint=[[0,1,0],[1,1,1],[0,1,0]])
        return np.maximum(cross,nd.maximum_filter(m,3)*.65)
    solid=a>238
    # Silver coils, mask, and cool cloth sampled from the unmodified palette.
    silver=solid&(g>145)&(g<219)&(g-r>=8)&(b-g<22)&(b-r>10)
    white=solid&(g>227)&(r>218)
    wool=solid&(g>68)&(g<110)&(np.abs(g-r)<6)&(b-g>=12)&(b-g<26)
    hair=ramp((density(silver)-.055)*6)
    face=ramp((density(white)-.08)*4)
    cloth=ramp((density(wool)-.16)*4)
    # Use a stronger line where silver meets white. Spare narrow gaps and colour accents.
    ink=ramp((74-g)/55)*solid
    interior=ramp((nd.minimum_filter(a,5)-128)/100)
    seam=ink*hair*face*interior
    fold=ramp((58-g)/40)*cloth*solid*interior
    curl=ink*hair*interior
    weight=np.maximum.reduce([.71*spread(seam),.23*spread(curl),.43*spread(fold)])
    gap=np.maximum(np.minimum(np.roll(ink,1,0),np.roll(ink,-1,0)),
                   np.minimum(np.roll(ink,1,1),np.roll(ink,-1,1)))
    weight*=(1-.92*gap)*(1-.58*ramp((density(ink)-.27)*5))
    weight=np.maximum(weight,.66*np.maximum.reduce([seam,fold,curl*.74]))
    protect=(g-r>24)|(r-g>16)|(b-g>27)
    weight*=solid&~protect&(nd.minimum_filter(a,3)>196)
    rgb=src[:,:,:3].astype(np.float32)
    src[:,:,:3]=np.rint(rgb-np.maximum(rgb-[2,3,9],0)*weight[:,:,None]).astype(np.uint8)
    return Image.fromarray(src)
def finish(source,target):
    if source.resolve()==target.resolve():raise ValueError('Use a separate output directory')
    atlas=Image.open(source/'Hazel.png').convert('RGBA')
    result=atlas.copy()
    index=(source/'Hazel.tsv').read_bytes()
    rects={tuple(map(int,r[1:5])) for r in csv.reader(index.decode().splitlines(),delimiter='\t')}
    for x,y,w,h in sorted(rects):
        before=atlas.crop((x,y,x+w,y+h))
        after=internal(before)
        def floor(im):
            return im.getchannel('A').point(lambda p:255 if p>=128 else 0).getbbox()
        b,c=floor(before),floor(after)
        assert (b is None and c is None) or b[3]==c[3],(x,y,b,c)
        result.paste(after,(x,y))
    result.save(target/'Hazel.png')
    (target/'Hazel.tsv').write_bytes(index)
    print(len(rects),'tiles',atlas.size)
if __name__=='__main__':finish(Path(sys.argv[1]),Path(sys.argv[2]))

