"""Test 37. Separate chest and upper-arm projections in cloth coordinates."""
import math
from PIL import Image,ImageDraw
import motion_v1 as rig

def dress(im,cloth,ny,b,angle,view,master=False):
    span=b-ny-2
    if span<16:return
    layer=Image.new('RGBA',im.size)
    pen=ImageDraw.Draw(layer)
    ink='#211c24'
    def point(u,t):return cloth(u,t) if master else rig.point(*cloth(u,t))
    def patch(pts,c):pen.polygon([point(*p) for p in pts],fill=c)
    # The band wraps around the outside of the upper arm.
    a=math.radians(angle)
    side=math.sin(a)
    # The near left sleeve travels across the body in profile.
    c=math.cos(a)
    visibility=max(0,min(1,1+1.4*side))
    if visibility>.12:
        width=(.43+.15*max(side,0))*visibility
        center=(.95-width/2)*c
        def arm(u,t):return center+(.5-u)*width*(1 if c>=0 else -1),t
        def band(t,b,left,right,color):
            pts=[]
            for v,base in [(i/8,t) for i in range(9)]+[(i/8,b) for i in range(8,-1,-1)]:
                u=left+v*(right-left)
                pts.append(arm(u,base+.042*u*abs(c)+.025*side*(1-(2*u-1)**2)))
            patch(pts,color)
        band(.395,.79,-.03,1.03,ink)
        band(.425,.753,.09,.91,'#454252')
        band(.455,.718,.015,.985,ink)
        band(.49,.683,.10,.90,'#d56970')
        band(.52,.55,.14,.87,'#f9daca')
        band(.59,.65,.39,.65,'#f6d6be')
    if view!='rear' and math.cos(a)>.12:
        # A white collar and navy knot frame the tie. The mint pendant
        # has its own attachment on the wearer's right breast.
        shift=-.37*side
        def chest(u,t):return shift+(u+.11)*(1-.30*abs(side)),t
        def piece(pts,color):patch([chest(*p) for p in pts],color)
        top=.085 if master else .21
        tip=.365 if master else .455
        piece([(-.84,top),(.62,top),(.30,tip+.072),(-.11,.422),(-.52,tip+.072)],ink)
        piece([(-.715,top+.045),(-.11,.349),(-.46,tip)],'#fff9f6')
        piece([(-.11,.349),(.495,top+.045),(.24,tip)],'#fff9f6')
        piece([(-.34,.42),(-.11,.337),(.14,.41),(.052,.542),(.108,.743),(-.13,.86),(-.36,.76),(-.26,.553)],ink)
        piece([(-.235,.438),(-.11,.39),(.036,.438),(-.027,.51),(-.18,.51)],'#a0b3cf')
        piece([(-.17,.564),(-.063,.564),(.006,.724),(-.13,.793),(-.251,.734)],'#607ea5')
        # Silver toggle and three rounded lobes, readable at native size.
        # The far breast narrows into the silhouette before the sleeve crosses it.
        if side>.86:
            im.alpha_composite(layer)
            return
        def piece(pts,color):
            scale=1-.60*max(0,side)**1.7
            patch([(shift-(.535+(u-.45)*.91)*scale,t) for u,t in pts],color)
        piece([(.08,.53),(.82,.51),(.82,.628),(.08,.646)],ink)
        piece([(.15,.563),(.75,.544),(.75,.589),(.15,.607)],'#f5eee1')
        def oval(x,y,w,h,c):
            piece([(x+w*math.cos(i*math.pi/12),y+h*math.sin(i*math.pi/12)) for i in range(24)],c)
        oval(.45,.59,.107,.082,ink)
        oval(.45,.59,.043,.049,'#f7eddc')
        for width,height,color in [(.189,.121,ink),(.128,.082,'#8ddaac')]:
            for k in (-1,1,0):
                oval(.45+k*.19,.777-.023*abs(k),width,height,color)
            oval(.45,.715,width+.087,height-.012,color)
        for k in (-1,1):
            piece([(.45+k*.07,.733),(.45+k*.16,.836),(.45+k*.099,.858)],'#42765f')
        oval(.397,.693,.089,.031,'#e2ffdc')
    im.alpha_composite(layer)

def master_trim():
    art=Image.new('RGBA',rig.base.size)
    def project(u,t):
        return (round(360+49*t+(95+118*t)*u),round(1140+447*t))
    dress(art,project,0,40,30,'side',True)
    return art

