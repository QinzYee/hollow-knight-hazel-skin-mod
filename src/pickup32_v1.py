"""Pickup keys in pivot-relative game pixels. Each key has its own silhouette."""
import math
from PIL import Image,ImageDraw,ImageFilter
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from inner_ink_v1 import internal
from outline_v1 import outline

# Jaw line and forehead, far and near horn contours, hair root and fall.
heads={
3:([(-32,33),(-30,23),(-15,12),(-4,8),(7,12),(14,24),(15,38),(6,48),(-12,55),(-23,52)],
 [(-26,20),(-32,9),(-32,-2),(-29,-10),(-26,-7),(-27,-4),(-24,-4),(-23,6),(-17,14)],
 [(-9,16),(-12,4),(-18,-8),(-21,-9),(-19,-11),(-22,-14),(-15,-14),(-5,-7),(0,4),(0,13)],(8,14,-8)),
4:([(-40,50),(-39,39),(-30,29),(-16,20),(-5,21),(5,33),(8,46),(0,58),(-17,68),(-27,65)],
 [(-37,36),(-45,26),(-49,13),(-48,6),(-44,10),(-44,13),(-41,12),(-37,20),(-28,29)],
 [(-21,28),(-25,16),(-33,7),(-39,4),(-36,2),(-39,-2),(-29,0),(-18,10),(-13,24)],(-1,24,-13)),
5:([(-45,57),(-43,46),(-34,34),(-24,27),(-13,27),(-2,36),(3,49),(-3,60),(-16,73),(-26,75),(-38,69)],
 [(-42,45),(-54,36),(-61,24),(-62,17),(-56,20),(-56,23),(-53,22),(-46,30),(-35,36)],
 [(-31,38),(-36,26),(-47,17),(-52,15),(-49,13),(-53,9),(-42,11),(-29,22),(-23,33)],(-7,29,-16)),
6:([(-44,54),(-42,43),(-32,31),(-20,24),(-9,26),(1,36),(4,48),(-3,61),(-17,72),(-27,74),(-39,66)],
 [(-40,42),(-52,33),(-59,20),(-59,13),(-54,16),(-54,19),(-51,18),(-45,27),(-33,33)],
 [(-29,35),(-35,22),(-45,14),(-50,11),(-47,9),(-51,6),(-40,8),(-27,18),(-21,31)],(-5,27,-10)),
7:([(-44,48),(-41,36),(-29,26),(-15,20),(-4,23),(3,35),(4,49),(-5,60),(-24,68),(-35,64)],
 [(-39,36),(-48,25),(-52,12),(-51,4),(-46,8),(-46,11),(-43,10),(-40,20),(-31,29)],
 [(-24,29),(-28,15),(-37,5),(-43,2),(-40,0),(-44,-5),(-33,-3),(-22,7),(-16,25)],(-3,23,-4))}
# Front foot folds under the knee. The trailing toe stays planted.
legs={
2:[(-7,65),(14,66),(18,80),(17,87),(13,86),(6,79),(0,88),(-4,85)],
3:[(-5,65),(16,63),(23,75),(25,88),(21,88),(14,83),(7,82),(2,89),(-1,86)],
4:[(-6,66),(17,65),(25,76),(25,87),(21,87),(14,83),(6,87),(-1,84),(-4,78)],
5:[(-6,68),(21,66),(26,76),(25,86),(22,87),(15,84),(6,86),(0,87),(-4,85),(-7,80)],
6:[(-7,67),(20,65),(26,77),(24,87),(21,86),(14,84),(5,87),(-3,85)],
7:[(-7,67),(19,64),(25,75),(26,88),(21,88),(13,85),(3,88),(-5,84)]}
# Shoulder, front/back extent of skirt, waist line, hem, grip, reach.
poses={2:(-2,41,-11,20,69,79,14,49,-12,None),
3:(-3,44,-6,26,68,79,15,50,-22,(-9,69)),
4:(-7,48,-4,29,69,79,13,50,-39,(-9,75)),
5:(-11,52,-5,29,70,80,11,51,-52,(-10,83)),
6:(-10,51,-5,28,70,80,11,51,-48,(-10,81)),
7:(-9,49,-6,28,69,80,12,49,-40,(-11,79))}
def draw(j,eyes,recover=False):
    im=Image.new('RGBA',rig.SIZE);d=ImageDraw.Draw(im)
    def path(p,col):rig.contour(d,p,col)
    nx,ny,l,r,y,b,gx,gy,tilt,hand=poses[j]
    if recover:hand=(-9,75)
    rig.back_grip(d,gx,gy,tilt)
    path(legs[j],nail.ink)
    mid=(l+r)/2
    soft=getattr(rig,'dress36',False)
    hem=[(r-.3,b-5),(r-.6,b-3.2),(r-3,b-1.9),(mid,b),(l+3,b-1.9),(l+.6,b-3.2),(l+.3,b-5)] if soft else [(r,b-3),(mid,b),(l,b-3)]
    path([(nx-8,ny),(nx+10,ny),(r-4,y-10),*hem,(l+2,y-9)],nail.ink)
    for i in range(4):
        x=l+2+i*(r-l-4)/4;w=(r-l-4)/4-1.7
        base=b-2.4-1.6*((x+w/2-mid)/16)**2
        path([(x,y+1),(x+w,y+1),(x+w,base),(x,base)],'#8493b5')
    hem=[(r+.3,y-3),(r+.4,y-.8),(r-2,y+1),(mid,y+3),(l+2,y+1),(l-.6,y-.7),(l-.5,y-3)] if soft else [(r+1,y),(mid,y+3),(l-1,y)]
    path([(nx-9,ny-3),(nx+8,ny-3),(r-6,y-13),*hem,(l+1,y-9)],nail.ink)
    path([(nx-6,ny),(nx+7,ny),(r-8,y-12),(r-2,y-2),(mid,y+.4),(l+2,y-2),(l+4,y-9)],'#413e4c')
    path([(nx-4,ny+2),(nx+5,ny+2),(r-11,y-10),(r-10,y-4),(mid,y-2),(l+4,y-3)],'#514c57')
    rig.bone(im,rig.uniform_trim,(360,1160),(nx,ny),(.068,-.012),(.012,.064))
    if hand:
        x,h=hand
        # The cuff passes under the jaw; the small round hand meets the floor.
        path([(x-2,h-3),(x-1,h-11),(x+5,h-15),(x+6,h-9),(x+2,h-1)],nail.ink)
        d.ellipse([rig.point(x-3.35,h-4.5),rig.point(x+3.35,h+3.6)],fill=nail.ink)
    if j==2:
        a=math.radians(-10);c,s=math.cos(a)*48/636,math.sin(a)*48/636
        rig.bone(im,rig.head,(283,957),(-9,30.7),(c,s),(-s,c))
    else:
        face,far,near,(x,h,angle)=heads[j]
        def shell(parts):
            mask=Image.new('L',rig.SIZE)
            for p in parts:rig.contour(ImageDraw.Draw(mask),p,255)
            im.paste(nail.ink,(0,0,*im.size),mask.filter(ImageFilter.MaxFilter(17)))
            im.paste('#f8f6fc',(0,0,*im.size),mask)
        shell([far]);shell([face,near])
        eyes(im,j)
        a=math.radians(angle);c,s=math.cos(a)*.072,math.sin(a)*.072
        rig.bone(im,nail.hair,(642,722),(x,h),(c,s),(-s,c))
    return internal(outline(cool(rig.resolve(im))))

