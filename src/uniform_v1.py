"""Uniform material in local cloth coordinates, shared by all poses."""
import numpy as np
from PIL import Image, ImageDraw
def plaid(u,v):
    # Bias-cut tartan, alternating navy and powder blue threads over folded panels.
    shade=np.zeros_like(u,dtype=float)
    for q in (u*3.1+v*1.37,u*3.1-v*1.37):
        t=np.abs((q+.5)%1-.5)
        shade+=np.where(t<.135,-27,np.where(t>.4,32,0))
        shade+=np.where(abs(t-.25)<.044,16,0)
    f=(u*5)%1
    shade+=np.where(f<.12,-50,13-22*f)
    return np.clip(np.array([84,112,151])+shade[...,None],14,232).astype('uint8')
def uniform(base):
    # Keep the old collar, tie, badge, clasp, handle and all unrelated pixels.
    x0,y0=150,1180
    rect=(x0,y0,632,1710)
    crop=base.crop(rect)
    a=np.array(crop)
    y,x=np.mgrid[y0:1710,x0:632]
    u=(x-401)/(167+.19*(y-1530))
    v=(y-1508+30*u*u)/168
    body=(a[:,:,3]>150)&(x<596)&(y>=1198)
    grey=body&(a[:,:,0]>52)&(a[:,:,0]<126)&(abs(a[:,:,0].astype(float)-a[:,:,1])<13)&(x<570)
    a[grey,:3]=np.clip(a[grey,:3].astype(float)+[-17,-8,-14],0,255)
    # Knit ribbing and V binding sit behind the tie and enamel charm.
    mask=Image.new('L',crop.size)
    d=ImageDraw.Draw(mask)
    def pts(p):return [(x-x0,y-y0) for x,y in p]
    d.polygon(pts([(244,1360),(285,1372),(334,1385),(376,1376),(412,1400),(498,1403),(548,1367),(587,1514),(524,1537),(331,1540),(204,1508)]),255)
    m=(np.asarray(mask)>0)&body
    l=6*np.cos((x-.18*y)*.51)+4*np.sin((x+y)*.028)-16*(y>1472)-10*np.cos(x*.052)
    a[m,:3]=np.clip(np.array([76,78,85])+l[m,None],0,255)
    skirt=body&(v>=0)&(v<=1.09)&(abs(u)<1.065)
    a[skirt,:3]=[31,29,37]
    inside=skirt&(v>.11)&(v<.93)&(abs(u)<.96)
    a[inside,:3]=plaid((u[inside]+1)*.5,v[inside]*.60)
    crop=Image.fromarray(a)
    d=ImageDraw.Draw(crop)
    for width,col in [(29,'#292834'),(16,'#73747a'),(8,'#41444c')]:
        d.line(pts([(294,1285),(354,1402),(404,1357)]),fill=col,width=width,joint='curve')
    base.paste(crop,rect)
def hem(im,rig,rim,l,r):
    S=rig.S
    xx=np.arange(*[rig.point(x,0)[0] for x in (l,r)])
    u=(xx/S-72-l)/(r-l)
    bot=np.array([rig.point(*rim(v*2-1))[1] for v in u])
    yy=np.arange(max(0,bot.min()-12*S),min(im.height,bot.max()+1))
    v=1+(yy[:,None]-bot)/(12*S)
    m=(u>.045)&(u<.955)&(v>.08)&(v<.84)
    color=plaid(np.broadcast_to(u,m.shape),v*.63)
    pos=(int(xx[0]),int(yy[0]))
    im.paste(Image.fromarray(color),pos,Image.fromarray(m.astype('uint8')*255))

