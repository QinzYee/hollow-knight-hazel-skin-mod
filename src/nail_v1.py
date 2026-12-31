"""Nail action poses, sampled on the original local grid. No slash effects."""
import sys,math,csv
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageSequence
import numpy as np
from scipy import ndimage as nd
from native_v1 import read_clips
import motion_v1 as rig
import jump_v1 as jump
clips,raw=read_clips(Path(sys.argv[1]),[5,3,8,9])
out=rig.NATIVE/'nail-shared-05'
out.mkdir(exist_ok=True,parents=True)
names=list(clips)
labels=['横斩一','横斩二','上劈','下劈']
keys=[[ (n,i) for i in range(15)] for n in names]
unique=[list({raw[k][3]:k for k in seq[::-1]}.values())[::-1] for seq in keys]
def marks(a,x,y):
    solid=a[:,:,3]>127
    lab,n=nd.label((a[:,:,0]>150)&solid)
    face=lab==np.bincount(lab.ravel())[1:].argmax()+1
    yy,xx=np.where(face)
    holes,n=nd.label(nd.binary_fill_holes(face)&~face)
    eyes=[]
    for i in range(1,n+1):
        v,u=np.where(holes==i)
        if len(u)>20:eyes.append((round(float(u.mean()+x),1),round(float(v.mean()+y),1)))
    return sorted(eyes),[int(xx.min()+x),int(yy.min()+y),int(xx.max()+x),int(yy.max()+y)],int(np.where(solid)[0].max()+y)
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
# Pose data indexed by action, then distinct source sprite in playback order.
# cx,cy,roll, horn spread, gaze, hair mode. Eye coordinates in pivot space.
poses=[
 [(7,23,3,.86,[(-13,24,5,8),(11,25,6,8)],'back'),
  (-13,22,-3,.405,[(-32,30,2,6)],'side'),
  (-6,22,-6,.45,[(-21,28,3.7,8)],'side'),
  (-7,21,-8,.69,[(-28,29,2.5,7),(-16,28,5,8)],'side'),
  (-3,20,-4,.72,[(-24,26,3,7),(-8,26,5.6,8)],'side')],
 [(-6,21,-7,.41,[(-26,32,3,7)],'rear'),
  (-26,23,-16,.41,[(-41,31,4,8)],'side'),
  (-12,22,-6,.78,[(-33,30,3,7),(-16,26,5.6,8)],'side'),
  (5,22,5,.88,[(-16,25,4,8),(6,24,6,8)],'back'),
  (0,20,4,.88,[(-19,24,4,8),(1,24,6,8)],'back')],
 [(0,23,13,1.03,[(-15,27,6,7),(11,30,7,7)],'back'),
  (6,22,14,0,[(-6,10,6.6,4),(20,14,6.5,4.7)],'sky'),
  (9,21,12,0,[(-4,7,7,4),(24,16,7,5)],'sky'),
  (8,20,9,0,[(-4,6,7,4),(22,14,7,5)],'sky'),
  (1,15,-7,1,[(-18,17,6,7),(8,14,7,7)],'back')],
 [(0,19,6,.96,[(-20,20,5,7),(4,21,6,8)],'back'),
  (0,20,4,1.12,[(-14,30,6,5),(12,30,7,5)],'back'),
  (0,17,5,1.1,[(-14,26,6,5),(12,28,6.7,4.8)],'back'),
  (0,15,7,1.08,[(-14,23,6,5),(10,26,7,5)],'back'),
  (-8,18,-7,.91,[(-23,25,4,6),(-1,23,5.6,6.6)],'back')]]
# Collar and hem joints, skirt bank, hair deflection.
body=[
 [(6,40,5,75,.02,0),(-9,39,5,72,-.16,-23),(-6,39,5,73,-.13,-18),(-4,39,4,76,-.06,-9),(-1,39,5,77,.02,-3)],
 [(-4,39,3,76,.09,7),(-17,40,-3,71,-.12,-18),(-9,40,1,73,-.15,-31),(4,40,6,76,.05,-12),(2,38,5,76,.08,0)],
 [(1,40,0,75,0,4),(7,39,0,74,.13,23),(9,39,5,72,.12,18),(8,38,8,71,.12,12),(1,32,2,68,.05,2)],
 [(-2,35,-1,69,-.08,0),(1,35,2,63,-.16,-24),(0,32,5,62,-.17,-27),(-1,31,6,61,-.1,-19),(-8,33,-1,64,-.14,-11)]]
# Weapon roots, tips and drawing order. Sword arcs belong to the VFX pass.
weapons=[
 [None,(14,56,44,34,0),(17,57,22,30,0),(14,58,22,27,0),(12,52,28,35,2)],
 [(14,41,6,84,1),(-6,49,35,8,0),(22,47,78,37,0),(11,46,34,79,0),(11,54,21,32,2)],
 [None,(21,56,76,86,0),(21,53,62,84,0),(21,54,55,79,0),(16,43,40,50,0)],
 [None,(21,32,85,4,0),(17,38,60,-21,0),(15,40,44,-24,0),(-14,43,-48,53,0)]]
legs=[
 [(-12,56),(-12,74),(-8,82),(-2,86.7),(1,85),(0,78),(4,76),(17,85),(22,86.6),(21,80),(16,66),(10,54)],
 [(-15,54),(-14,71),(-10,77),(-5,78.6),(1,77),(0,73),(6,74),(15,83),(18,85.7),(20,82),(16,72),(7,57)],
 [(-13,54),(-11,72),(-9,76),(1,76),(6,75),(13,81),(16,84.7),(18,83),(18,76),(12,60)],
 [(-12,55),(-10,75),(-7,81),(0,83),(2,81),(0,76),(5,77),(12,85),(15,86.8),(17,83),(14,65)],
 [(-12,56),(-9,77),(-6,84),(0,87.7),(2,85),(0,79),(5,78),(13,86),(18,87.7),(17,81),(13,63)]]
alt=[
 [(-13,55),(-12,76),(-8,83),(-2,85),(0,82),(-1,77),(4,79),(12,86.7),(16,86),(16,78),(11,58)],
 [(-23,52),(-23,71),(-19,77),(-12,78),(-8,77),(-10,73),(-3,73),(6,78),(13,84.8),(16,83),(13,73),(2,55)],
 [(-18,55),(-18,74),(-14,79),(-5,79),(-3,76),(2,75),(9,79),(15,87.8),(18,86),(18,78),(10,55)],
 [(-12,56),(-13,76),(-8,81),(-1,82),(2,80),(2,76),(7,78),(16,86),(20,87.8),(21,82),(14,62)],
 [(-12,57),(-10,75),(-7,82),(1,86),(3,84),(1,79),(6,78),(15,87),(19,87.7),(18,80),(12,59)]]
up=[
 [(-13,55),(-14,77),(-11,84),(-6,85.5),(-3,79),(2,77),(5,84),(8,85.8),(14,80),(16,59)],
 [(-16,51),(-19,69),(-16,74),(-13,73),(-12,69),(-7,72),(-3,79),(1,89.6),(5,89),(8,80),(11,62)],
 [(-13,53),(-14,70),(-10,75),(-4,77.8),(-3,73),(1,74),(1,83),(3,85.8),(7,83),(10,69),(11,55)],
 [(-12,51),(-12,68),(-8,74),(-4,75),(-3,72),(0,73),(-2,82),(0,84.7),(5,81),(10,67),(11,54)],
 [(-14,46),(-13,70),(-9,77),(-4,79),(-2,77),(-3,72),(1,70),(6,72),(7,81),(9,82.7),(13,78),(15,68),(12,49)]]
down=[jump.air[5],
 [(-13,47),(-9,62),(-7,69),(1,77),(8,78),(9,75),(4,68),(8,64),(13,61),(13,68),(16,69),(21,63),(21,57),(10,48)],
 [(-10,46),(-6,62),(3,73),(10,77),(15,76),(12,71),(8,66),(14,61),(16,66),(20,65),(23,58),(16,48)],
 [(-9,44),(-8,56),(-2,68),(6,74),(11,74),(11,70),(6,65),(10,62),(12,68),(16,68),(20,61),(17,48)],
 [(-16,44),(-18,61),(-12,67),(-8,65),(-10,60),(-4,60),(3,67),(5,76),(9,77),(14,67),(12,51)]]
hair=rig.layer([(616,675),(640,624),(689,576),(770,558),(813,631),(853,743),
    (854,1234),(583,1228),(585,1158),(552,1113),(539,1074),(544,1024),
    (576,971),(537,938),(516,880),(530,814),(582,752),(585,706)])
collar=rig.layer([(263,1170),(462,1170),(490,1225),(525,1304),(536,1364),
    (478,1399),(404,1390),(365,1372),(342,1382),(297,1352),(235,1361),(214,1335)])
ink='#201b19'
S=rig.S
# Extra horizontal clearance for extended attacks. Pivot stays fixed.
def point(x,y):return round((96+x)*S),round((54+y)*S)
def nail(im,w):
    x,y,X,Y,_=w
    d=ImageDraw.Draw(im)
    length=math.hypot(X-x,Y-y)
    c,s=(X-x)/length,(Y-y)/length
    def p(u,v):return point(x+u*c-v*s,y+u*s+v*c)
    d.line([p(-11,0),p(0,0)],fill=ink,width=7*S)
    d.line([p(-10,0),p(0,0)],fill='#867988',width=3*S)
    if w[-1]==2:
        d.line([p(-2,0),p(length,0)],fill=ink,width=8*S)
        d.line([p(0,0),p(length-2,0)],fill='#8e8494',width=4*S)
        d.line([p(length*.53,-5),p(length*.53,5)],fill=ink,width=5*S)
        return
    for off,color in [(0,ink),(1.9,'#cecbd4')]:
        d.polygon([p(0+off,-5+off),p(length*.37,-4+off),p(length-2.6*off,0),
                   p(length*.37,4-off),p(off,5-off)],fill=color)

# Left/right hem, hem centre height, lift on the trailing side.
# A tucked knee changes the outline, independently of the shoulder angle.
# Shoulder centre, left/right waist extents, hem centre height and signed lift.
# Attack recovery is shared in air and on the ground, as in library 20600.
cut=[
 [(4,-14,19,76,-3),(-10,-17,19,70,9),(-6,-15,21,72,5),(-5,-15,18,75,1),(-3,-13,17,78,-4)],
 [(-3,-14,17,76,-3),(-17,-25,8,70,8),(-9,-19,17,71,9),(4,-12,21,76,-4),(0,-13,18,77,-3)],
 [(-1,-16,15,75,-5),(7,-17,16,71,-8),(8,-15,18,70,-5),(7,-14,19,70,-4),(-4,-17,17,71,-8)],
 [(-2,-19,15,70,-3),(1,-18,20,63,6),(0,-11,21,62,8),(-1,-10,22,61,8),(-8,-18,13,63,0)]]
# Endpoints of each garment, independently directed from the shoulders.
edges=[
 [(-14,22),(-12,29),(-11,25),(-10,24),(-10,23)],
 [(-13,21),(-21,21),(-17,27),(-14,27),(-11,24)],
 [(-13,20),(-21,13),(-17,19),(-14,22),(-12,26)],
 [(-19,17),(-16,23),(-9,25),(-6,26),(-17,16)]]
def garment(im,z,i,view):
    nx,ny,_,_,slope,_=body[z][i]
    draw_coat(im,view,ny,slope,cut[z][i],edges[z][i])

def draw_coat(im,view,ny,slope,shape,hem_edges,turn_deg=None):
    nx,wl,wr,b,k=shape
    l,r=hem_edges
    mid=(l+r)*.5
    d=ImageDraw.Draw(im)
    def patch(pts,color):rig.contour(d,pts,color)
    uniform=getattr(rig,'school_knit',False)
    tailored=uniform and getattr(rig,'global_fit',False)
    fitted_skirt=tailored or (uniform and turn_deg is not None and getattr(rig,'pickup_hem',False))
    jacket_radius=(r-l)*.5+2
    if tailored:
        # Preserve the pose's shoulder/hip line, including seated lap width.
        # Only the pleats recede beneath the jacket.
        if turn_deg is not None:
            jacket_radius=18.55-2*abs(math.sin(math.radians(turn_deg)))
        radius=max(10,jacket_radius-2.6)
        l,r=mid-radius,mid+radius
    elif fitted_skirt:
        # The waist is hidden inside the jacket. Even the pleat tips
        # sit inside its outer silhouette, independent of the cape span.
        l,r=mid-16,mid+16
    def rim(u):
        if uniform:
            # A continuous skirt has no trailing cloak tip. Yaw moves pleats
            # across the band, never one end of the band above the other.
            return mid+(r-l)*.5*u,b-1.45*u*u
        return mid+(r-l)*.5*u,b-(3.4+.21*abs(k))*u*u-k*u*.60-max(0,k*u)*abs(u)*.42
    # The upper body terminates inside the curved hem, even at full lean.
    hem=[rim(j/8) for j in range(-8,9)]
    mask=Image.new('L',im.size)
    ImageDraw.Draw(mask).polygon([rig.point(*p) for p in hem+[(65,105),(-65,105)]],fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel('A')),np.asarray(mask))))
    def band(u,v):
        x,y=rim(u)
        if fitted_skirt:return x-u*(1-v)*3.7,y-9*(1-v)
        return x+u*(1-v)*1.3,y-8*(1-v)
    if fitted_skirt and getattr(rig,'dress36',False):
        corner=[band(1,.70),band(.99,.84),band(.95,.95)]
        hem=[(2*mid-x,y) for x,y in corner]+hem[1:-1]+corner[::-1]
    patch([band(u,0) for u in (-1,-.5,0,.5,1)]+hem[::-1],ink)
    if turn_deg is None:
        spans=[(-.92+j*.48,-.55+j*.48) for j in range(4)]
    else:
        # Project the pleats from the waist. A far pleat disappears at the silhouette.
        phase=math.radians(turn_deg)
        spans=[]
        for j in range(-8,12):
            start=j*math.pi/6-phase+.055
            stop=start+math.pi/6-.11
            a,c=max(-1.18,start),min(1.18,stop)
            if c>a and math.sin(c)-math.sin(a)>.085:
                spans.append((math.sin(a),math.sin(c)))
    for a,c in spans:
        m=(a+c)/2
        d.polygon([rig.point(*band(u,v)) for u,v in [(a,0),(c,0),(c,.74),(m,.76),(a,.74)]],fill='#7785a7')
        d.polygon([rig.point(*band(u,v)) for u,v in [(a,.42),(m,.1),(c,.42),(m,.73)]],fill='#96a6c4')
    def edge(u):
        x,y=rim(u)
        if tailored:return mid+u*jacket_radius,y-6
        return x+u*2,y-6
    def cloth(u,t):
        x,y=edge(u)
        if turn_deg is not None and uniform:
            # Match the idle shoulder span where the chin cuts across the
            # coat. Project the side view narrower without thinning the ink.
            side=abs(math.sin(phase))
            half=6.1+12.1*t-side*(.9+1.1*t)
            if fitted_skirt:half+=.35*t*t
            return nx+(mid-nx)*t+u*half,ny-4+(y-ny+4)*t
        waist=(wl+wr)*.5+u*(wr-wl)*.5
        centre=(nx+u*9)*(1-t)+x*t
        return centre+4*t*(1-t)*(waist-((nx+u*9)+x)*.5),ny-4+(y-ny+4)*t
    def panel(uv,color):patch([cloth(*p) for p in uv],color)
    if uniform:
        from school_knit_v1 import joint_top,CLOTH
        # Both edges follow the same shallow arc, even on a leaning torso.
        def shell(inset,colour):
            half=1-inset
            end=1-inset*.58
            path=[(-.86+inset,0),(-half,.46)]
            if fitted_skirt and getattr(rig,'dress36',False):
                curve=[(half*u,end*v) for u,v in [(1,.78),(.99,.89),(.95,.954),(.88,.989),(.76,1)]]
                panel(path+[(-u,v) for u,v in curve]+[(-.36*half,end),(0,end),(.36*half,end)]+curve[::-1]+[(half,.46),(.86-inset,0)],colour)
                return
            if fitted_skirt:
                path.extend([(-half,.83*end),(-.99*half,.96*end)])
                path.extend([(half*u,end) for u in (-.8,-.35,0,.35,.8)])
                panel(path+[(.99*half,.96*end),(half,.83*end),(half,.46),(.86-inset,0)],colour)
                return
            path += [(half*u,end) for u in (-1,-.72,-.35,0,.35,.72,1)]
            panel(path+[(half,.46),(.86-inset,0)],colour)
        shell(0,ink)
        shell(.145,CLOTH)
        if getattr(rig,'anchored_uniform',False):
            from school_knit_v1 import cloth_light
            cloth_light(im,lambda u,v:rig.point(*cloth(.86*u,.32+.60*v)),True)
            if getattr(rig,'dress36',False):
                if getattr(rig,'dress37',False):from trim37_v1 import dress
                else:from trim36_v1 import dress
                dress(im,cloth,ny,b,turn_deg if turn_deg is not None else (31 if view=='side' else 180 if view=='rear' else 0),view)
                return
            if view!='rear':
                offset=-8*math.sin(phase) if turn_deg is not None else (-3 if view=='side' else 0)
                trim=Image.new('RGBA',im.size) if tailored else im
                rig.bone(trim,rig.uniform_trim,(360,1160),(nx+offset,ny),(.069,.069*(slope+k*.025)),(((wl+wr)*.5-nx)/290,.064))
                if tailored:
                    # Keep the chest anchor fixed. The folded torso hides
                    # the clasp on contact rather than lowering it onto the skirt.
                    interior=Image.new('L',im.size)
                    panel_uv=[(-.69,0),(-.85,.46),(-.84,.82),(-.7,.91),(0,.92),(.7,.91),(.84,.82),(.85,.46),(.69,0)]
                    rig.contour(ImageDraw.Draw(interior),[cloth(*uv) for uv in panel_uv],255)
                    trim.putalpha(Image.fromarray(np.minimum(np.asarray(trim.getchannel('A')),np.asarray(interior))))
                    im.alpha_composite(trim)
        else:
            joint_top(im,cloth,turn_deg if turn_deg is not None else (32 if view=='side' else 0),view=='rear',ny,b)
        return
    panel([(-.9,0),(-1,.44),(-1,.95),(-.6,1),(0,1),(.65,1),(1,.96),(.97,.48),(.8,0)],ink)
    panel([(-.68,.05),(-.84,.48),(-.86,.88),(-.5,.91),(0,.92),(.54,.91),(.87,.88),(.81,.48),(.62,.05)],'#595461')
    if turn_deg is not None:
        # The same wrapped folds pass from front to flank to back. Clip each
        # continuous stroke to the filled cloth so no seam can cross the hem.
        bounds=im.getbbox()
        section=im.crop(bounds)
        fabric=np.all(np.asarray(section)[:,:,:3]==[89,84,97],axis=2)
        pen=ImageDraw.Draw(section)
        for row,level in enumerate((.105,.365,.625)):
            # Each overlap begins a little farther round the body. The cloth
            # bends sharply at the overlap, then curves as it recedes.
            for flank in (-1,1):
                points=[]
                for step in range(111):
                    angle=(step-55)*1.43/55
                    theta=angle+phase+.10*(row-1)
                    u=.89*math.sin(angle)
                    fold=math.asin(abs(math.sin(theta)))*2/math.pi
                    along=math.sin(2*theta)
                    value=level+(.54-.038*row)*fold+.075*along
                    width=(.037+.012*(1-fold))*(1+.19*along)
                    points.append((u,value+flank*width))
                if flank<0:upper=points
                else:
                    path=[rig.point(*cloth(u,v)) for u,v in upper+points[::-1]]
                    pen.polygon([(x-bounds[0],y-bounds[1]) for x,y in path],fill=ink)
        im.paste(section,bounds[:2],Image.fromarray(fabric))
    else:
        direction=-1 if view=='rear' else 1
        for curve in [[(-.76,.32),(-.48,.66),(.46,.94),(.77,.94),(-.18,.69)],
                      [(-.35,.27),(.18,.57),(.85,.72),(.86,.61),(.28,.51)],
                      [(-.78,.42),(-.69,.74),(-.43,.95),(-.25,.95),(-.57,.74)]]:
            panel([(u*direction,v) for u,v in curve],ink)
    if view!='rear':
        turn=(-8*math.sin(phase) if turn_deg is not None else (-3 if view=='side' else 0))
        slope+=k*.025
        rig.bone(im,collar,(360,1160),(nx+turn,ny),(.069,.069*slope),(((wl+wr)*.5-nx)/290,.064))

def draw_head(im,pose,lag,depth=1,yaw=None):
    cx,cy,roll,spread,eyes,view=pose
    d=ImageDraw.Draw(im)
    a=math.radians(roll); c,s=math.cos(a),math.sin(a)
    def loc(x,y):return cx+x*c-y*s,cy+x*s+y*c
    def surface(pts,col):rig.contour(d,[loc(u,v) for u,v in pts],col)
    angle=math.radians(lag+roll*.4)
    ca,sa=math.cos(angle)*.072,math.sin(angle)*.072
    profile_pose=spread<.43
    def lock():
        # Signed yaw away from the resting three-quarter pose. Project the
        # scalp attachment first, independently of the hanging curl's angle.
        root={'rear':-7,'side':(13 if profile_pose else 19)}.get(view,22)
        height=-7
        if yaw is not None:
            theta=math.radians(40+yaw)
            root=24.8*math.cos(theta)
            height=-7+4*(math.sin(theta)-.643)
        if view=='dive':
            # Looking down exposes the tie above the near horn.
            root,height=17,-24
        rig.bone(im,hair,(642,722),loc(root,height),(ca,sa),(-sa,ca))
    if view not in ('side','rear','tumble','roll_far','roll_front'):lock()
    # Grips emerge from under the coat. Keep the chest and hair clear.
    # Build a single white silhouette before inking. Only the far horn
    # passes behind the skull and retains a line at the intersection.
    white='#f8f6fc'
    profile=view in ('side','rear') and spread<.7
    width=23 if profile else 24.5
    def face(bottom):
        w=width
        return [(-w+1,-11),(-w+7,-20),(-3,-23),(w-8,-21),(w-1,-12),(w,5),
                (w-5,bottom-5),(w-14,bottom),(0,bottom+1),(-w+11,bottom-1),(-w+2,bottom-7),(-w,4)]
    def shell(paths):
        mask=Image.new('L',im.size)
        pen=ImageDraw.Draw(mask)
        for path in paths:
            rig.contour(pen,[loc(u,v) for u,v in path],255)
        im.paste(ink,(0,0,*im.size),Image.fromarray(nd.maximum_filter(np.asarray(mask),size=2*round(2*S)+1)))
        im.paste(white,(0,0,*im.size),mask)
    def antler(sign):
        base=sign*(17*spread)
        bend=sign*(.50+.50*spread)
        # A shallow step remains legible after downsampling.
        pts=[(-4,-15),(1,-26),(2,-35),(-1,-42),(-3.2,-45),
             (-1,-45.4),(-4,-51),(2,-49),(7,-42),(9,-33),(8,-26),(4,-17),(1,-13)]
        return [(base+bend*u,-16+(v+16)*depth) for u,v in pts]
    paths=[face(21)]
    if view=='dive':
        # Foreshortened from above, the tips project outside the temples.
        paths.append([(-18,-14),(-26,-16),(-29,-23),(-34,-20),(-35,-11),(-31,-6),(-22,-3)])
        paths.append([(17,-15),(23,-20),(23,-25),(29,-21),(30,-12),(24,-6),(18,-6)])
    elif view=='roll_far':
        paths.append(antler(1))
    elif view=='sky':
        # Screen-left horn recedes behind the top of the skull.
        shell([[(-22,-12),(-21,-21),(-16,-28),(-9,-30),(-12,-26),
                (-10.5,-26),(-14,-21),(-14,-13)]])
        paths.append([(16,-10),(23,-16),(24,-20),(22,-24),(24,-23.8),(22,-29),
                      (30,-25),(33,-19),(32,-10),(26,-4),(19,-3)])
    elif profile:
        near=-1 if view=='rear' else 1
        shell([antler(-near)])
        paths.append(antler(near))
    else:
        paths.extend([antler(-1),antler(1)])
    shell(paths)
    surface(face(21),'#dad7e4')
    surface(face(18.8),white)
    if profile:
        # Short edge on the viewer-facing side, open at the root.
        x=near*(16*spread+3)
        d.line([rig.point(*loc(x+near*1.5,-24)),rig.point(*loc(x,-19)),
                rig.point(*loc(x-near*3,-14))],fill=ink,width=2*S)
    for x,y,w,h in eyes:
        pts=[]
        for j in range(32):
            t=j*math.pi/16;u,v=w*math.cos(t),h*math.sin(t)
            pts.append((x+c*u-s*v,y+s*u+c*v))
        rig.contour(d,pts,ink)
    if view=='tumble':
        # The tie sits on the back of the turning skull, above the collar.
        a2=math.radians(roll+28)
        u,v=.063*math.cos(a2),.063*math.sin(a2)
        rig.bone(im,hair,(642,722),loc(-8,-1),(u,v),(-v,u))
    if view in ('side','rear'):lock()

swing_yaw={(0,1):51,(0,2):29,(0,3):8,(1,1):30}
def character(z,i,yaw=None):
    if yaw is None:yaw=swing_yaw.get((z,i))
    cx,cy,roll,spread,eyes,view=poses[z][i]
    nx,ny,hx,hy,slope,lag=body[z][i]
    im=Image.new('RGBA',rig.SIZE)
    d=ImageDraw.Draw(im)
    rig.contour(d,[legs,alt,up,down][z][i],ink)
    garment(im,z,i,view)
    draw_head(im,poses[z][i],lag,yaw=yaw)
    dst=Image.new('RGBA',(192*S,160*S))
    w=weapons[z][i]
    if w and w[-1]==2:
        # Composite behind the whole outfit, outside its leg clipping mask.
        back=Image.new('RGBA',rig.SIZE)
        rig.back_grip(ImageDraw.Draw(back),19+nx,ny+15,6)
        dst.alpha_composite(back,(24*S,0))
    if w and w[-1]==0:nail(dst,w)
    dst.alpha_composite(im,(24*S,0))
    if w and w[-1]==1:nail(dst,w)
    return dst.convert('RGBa').resize((192,160),Image.Resampling.LANCZOS).convert('RGBA')
poses_out=[[character(z,i) for i in range(5)] for z in range(4)]
def pair(z,i):
    k=unique[z][i]
    a,x,y,_=raw[k]
    tile=Image.fromarray(a)
    left=Image.new('RGB',(192,160),'#53637a')
    left.paste(tile,(96+x,54+y),tile)
    right=Image.new('RGB',left.size,'#53637a')
    right.paste(poses_out[z][i],mask=poses_out[z][i])
    return left,right
def sheet(types,name):
    page=Image.new('RGB',(2*510,5*252),'#182737')
    d=ImageDraw.Draw(page)
    for j,z in enumerate(types):
        for i,k in enumerate(unique[z]):
            x=j*510;y=i*252
            for col,im in enumerate(pair(z,i)):
                page.paste(im.resize((252,210),Image.Resampling.NEAREST),(x+2+254*col,y+36))
                d.text((x+85+340*col,y+10),['原版','灰泽满'][col],anchor='mt',font=font(15),fill='#f0f5fb')
            d.text((x+255,y+10),f'{labels[z]}  {k[1]:02}',font=font(15),anchor='mt',fill='#99e8d3')
    page.save(out/name)
sheet([0,1],'slashes.png')
sheet([2,3],'vertical.png')
# The source uses five poses over fifteen positions. Map by actual sprite
# reference, so later repeated frames retain their original dwell time.
timelines=[]
for z,seq in enumerate(keys):
    lookup={raw[k][3]:j for j,k in enumerate(unique[z])}
    timeline=[(z,lookup[raw[k][3]],k[1]) for k in seq]
    assert [j for _,j,_ in timeline]==[0,1,2,3,3]+[4]*10
    timelines.append(timeline)
def save(name,imgs,durations):
    dest=out/(name+'.gif')
    imgs[0].save(dest,save_all=True,append_images=imgs[1:],duration=durations,disposal=2,loop=0,optimize=False)
    with Image.open(dest) as check:
        total=sum(f.info['duration'] for f in ImageSequence.Iterator(check))
        assert total==sum(durations)
        print(name,total)
def full(im):
    bg=Image.new('RGB',(192,160),'#53637a')
    bg.paste(im,((192-im.width)//2,0),im)
    return bg.resize((384,320),Image.Resampling.NEAREST)
def detail(z,j,i):
    im=Image.new('RGB',(760,208),'#192737')
    d=ImageDraw.Draw(im)
    for col,tile in enumerate(pair(z,j)):
        crop=tile.crop((0,100,188,156))
        region=crop.resize((376,112),Image.Resampling.NEAREST)
        im.paste(region,(2+380*col,58))
    for x,title in [(92,'原版'),(380,f'{labels[z]}  {i:02}'),(668,'灰泽满')]:
        d.text((x,14),title,font=font(17),anchor='mt',fill='#d8edf5')
    d.line((2,163,757,163),fill='#788aa1')
    return im
for title,seq in [('horizontal',timelines[0]+timelines[1]),('up',timelines[2]),('down',timelines[3])]:
    delays=[round(1000/clips[names[z]]['fps']) for z,j,i in seq]
    imgs=[full(poses_out[z][j]) for z,j,i in seq]
    if title=='down':
        with (rig.ROOT/'docs/v1.0/landmarks.csv').open(encoding='utf-8-sig') as f:
            falls=[full(rig.resolve(jump.render(('Fall',int(r['frame'])),r))) for r in csv.DictReader(f) if r['clip']=='Fall']
        intro,outro=falls[:2],falls[2:]
        pre,post=[80,90],[80,90,80,80]
    else:
        intro=outro=[full(rig.frames['Idle',0])]
        pre,post=[240],[170]
    save(title,intro+imgs+outro,pre+delays+post)
    save(title+'-slow',imgs,[3*t for t in delays])
    save(title+'-sync',[detail(*t) for t in seq],[3*t for t in delays])
with (out/'checks.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['clip','frame','source','pose','fps','native_bottom','hazel_bottom','projected_eye_error'])
    for seq in timelines:
        for z,j,i in seq:
            k=(names[z],i)
            a,x,y,sprite=raw[k]
            pix=np.asarray(poses_out[z][j])
            alpha=pix[:,:,3]>127
            assert not (alpha[0].any() or alpha[-1].any() or alpha[:,0].any() or alpha[:,-1].any()),k
            components,count=nd.label(alpha,np.ones((3,3)))
            islands=sorted(np.bincount(components.ravel())[1:],reverse=True)[1:]
            if i==unique[z][j][1] and sum(islands)>4: print(k,'separate pixels',sum(islands))
            eyes,_,native_bottom=marks(a,x,y)
            drawn,_,bottom=marks(pix,-96,-54)
            errors=[min((math.dist(e,b) for b in drawn),default=999) for e in eyes]
            w.writerow([*k,sprite,j,clips[k[0]]['fps'],native_bottom,bottom,round(max(errors),2) if errors else ''])
            if i==unique[z][j][1] and (max(errors,default=0)>2 or abs(native_bottom-bottom)>3): print(k,eyes,drawn,native_bottom,bottom)

# Review the turn at native resolution with integer magnification.
focus=Image.new('RGB',(2*424,4*326),'#182737')
pen=ImageDraw.Draw(focus)
for row,(z,j) in enumerate([(0,1),(1,2),(2,2),(3,1)]):
    left,right=pair(z,j)
    for col,(pic,title) in enumerate([(left,'原版'),(right,'灰泽满')]):
        x=col*424;y=row*326
        focus.paste(pic.crop((20,0,190,152)).resize((340,304),Image.Resampling.NEAREST),(x+82,y+9))
        pen.text((x+4,y+33),title,font=font(17),fill='#d1dfea')
        pen.text((x+4,y+64),labels[z]+' %02d'%unique[z][j][1],font=font(16),fill='#99e8d3')
focus.save(out/'focus.png')





