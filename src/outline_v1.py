"""Final pass on a fresh (uninked) hero atlas. Never stack passes."""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage as nd
import sys,csv
def outline(im):
    z=np.asarray(im).astype(np.float32)
    a=z[:,:,3]/255
    rgb=z[:,:,:3]
    light=rgb.mean(axis=2)
    # Only expand opaque ink touching the transparent silhouette.
    core=np.clip((a-.06)/.94,0,1)*np.clip((130-light)/72,0,1)
    border=1-nd.minimum_filter(a,5,mode='constant')
    shade=border*np.clip((100-light)/60,0,1)
    rgb=rgb*(1-.89*shade[:,:,None])+np.array([0,0,3])*shade[:,:,None]
    # Fractional one-texel spread; diagonals have a smaller projection.
    sides=nd.maximum_filter(core,footprint=[[0,1,0],[1,1,1],[0,1,0]],mode='constant')
    corner=nd.maximum_filter(core,3,mode='constant')
    mask=np.maximum(.69*sides,.38*corner)
    extra=np.maximum(0,mask-.69*a)
    # Preserve negative space between feet, horn tips and small accessories.
    gap=np.maximum(np.minimum(np.roll(core,1,0),np.roll(core,-1,0)),
                   np.minimum(np.roll(core,1,1),np.roll(core,-1,1)))
    extra*=1-.88*gap
    # Keep the lowest solid pixel on the existing ground line.
    y=np.where(a>.5)[0]
    if y.size: extra[y.max()+1:]=0
    new=a+extra
    out=np.zeros_like(z,dtype=np.uint8)
    out[:,:,:3]=np.rint((rgb*a[:,:,None]+extra[:,:,None]*[2,3,8])/np.maximum(new[:,:,None],1e-6)).clip(0,255)
    out[:,:,3]=np.rint(new*255).clip(0,255)
    return Image.fromarray(out)

def finish(source,target):
    if source.resolve()==target.resolve():raise ValueError('Use a separate output directory')
    atlas=Image.open(source/'Hazel.png').convert('RGBA')
    result=atlas.copy()
    index=(source/'Hazel.tsv').read_bytes()
    rects={tuple(map(int,r[1:5])) for r in csv.reader(index.decode().splitlines(),delimiter='\t')}
    for x,y,w,h in sorted(rects):
        before=atlas.crop((x,y,x+w,y+h))
        after=outline(before)
        def floor(im):
            return im.getchannel('A').point(lambda p:255 if p>=128 else 0).getbbox()
        b,c=floor(before),floor(after)
        assert (b is None and c is None) or b[3]==c[3],(x,y,b,c)
        result.paste(after,(x,y))
    result.save(target/'Hazel.png')
    (target/'Hazel.tsv').write_bytes(index)
    print(len(rects),'tiles',atlas.size)
if __name__=='__main__':finish(Path(sys.argv[1]),Path(sys.argv[2]))

