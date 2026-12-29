from PIL import Image,ImageDraw
import motion_v1 as rig
import nail_v1 as nail
def rider(phase,z):
    # Knees spread to either side of the seat. Hair rises into the slipstream.
    x,y,r,b,lag,dep=[(-3,20,-7,62,-30,.96),(-1,18,-4,60,-56,.93),
      (0,15,-2,58,-83,.91),(1,16,-4,59,-116,.91),(0,15,-2,58,-128,.92),(-1,17,-3,60,-119,.90),
      (0,31,-3,65,-94,.78),(0,39,-1,70,-65,.7)][phase]
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    back=Image.new("RGBA",rig.SIZE)
    rig.back_grip(ImageDraw.Draw(back),20,b-12,7)
    h=16 if phase==0 else 21
    nail.draw_coat(im,'back',y+15,-.06,(0,-14,15,b,1),(-h,h))
    for s in (-1,1):
        def mark(p,col):rig.contour(d,[(s*u,v+b) for u,v in p],col)
        mark([(9,-6),(17,-8),(22,-6),(24,1),(22,8),(18,9),(15,5),(14,1),(10,-1)],nail.ink)
        mark([(13,-6),(19,-6),(20,-2),(17,0),(13,-2)],'#707d9b')
        mark([(15,-15),(19,-17),(23,-15),(23,-11),(20,-9),(16,-10)],nail.ink)
    eyes=[(x-13,y+9,5.6,7),(x+9,y+8,6.5,7.4)]
    nail.draw_head(im,(x,y,r,1.04,eyes,'back'),lag,dep)
    back.alpha_composite(im)
    im=back
    if z and phase>=3:
        a=im.getchannel('A')
        im=Image.new('RGBA',rig.SIZE,'#0c0d18');im.putalpha(a)
        d=ImageDraw.Draw(im)
        for u,v,w,h in eyes:d.ellipse([rig.point(u-w,v-h),rig.point(u+w,v+h)],'#fffffa')
        for s in (-1,1):
            rig.contour(d,[(s*u,y+v) for u,v in [(9,35),(24,25),(30,8),(35,-7),(33,-20),(41,-5),(36,14),(34,27),(25,35)]],'#0c0d18')
    return rig.resolve(im)

