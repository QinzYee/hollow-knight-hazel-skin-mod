"""Test 36. Separate chest and upper-arm projections in cloth coordinates."""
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
    if abs(side)<.85:
        sign=-1 if math.cos(a)>0 else 1
        width=.38*max(.22,1-.78*abs(side))
        def arm(u,t):return sign*(.96-u*width),t
        def band(t,b,left,right,c):
            patch([arm(left,t),arm(right,t+.04),arm(right,b+.04),arm(left,b)],c)
        band(.40,.80,0,1.12,ink)
        band(.42,.77,.12,.92,'#454252')
        band(.46,.72,.02,1.08,ink)
        band(.49,.685,.10,.92,'#d56970')
        band(.52,.55,.14,.87,'#f9daca')
        band(.59,.65,.39,.65,'#f6d6be')
    if view!='rear' and math.cos(a)>.12:
        # A white collar and navy knot frame the tie. The mint pendant
        # has its own attachment on the wearer's left breast.
        shift=-.37*side
        def chest(u,t):return shift+u*(1-.3*abs(side)),t
        def piece(pts,c):patch([chest(*p) for p in pts],c)
        top=.035 if master else .22
        piece([(-.85,top),(.79,top),(.43,.49),(.17,.59),(-.08,.49),(-.4,.60),(-.66,.48)],ink)
        piece([(-.69,top+.045),(-.09,.36),(-.38,.524),(-.54,.45)],'#fff9f6')
        piece([(-.03,.36),(.65,top+.045),(.38,.455),(.21,.513)],'#fff9f6')
        piece([(-.34,.42),(-.11,.337),(.14,.41),(.052,.542),(.108,.743),(-.13,.86),(-.36,.76),(-.26,.553)],ink)
        piece([(-.235,.438),(-.11,.39),(.036,.438),(-.027,.51),(-.18,.51)],'#a0b3cf')
        piece([(-.17,.564),(-.063,.564),(.006,.724),(-.13,.793),(-.251,.734)],'#607ea5')
        # Silver toggle and three rounded lobes, readable at native size.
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

