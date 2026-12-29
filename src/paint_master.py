"""Redraw all animation guides at a common scale, with final-size strokes."""
import json
from pathlib import Path
KEYS=json.loads(Path(__file__).with_name('pose-directions.json').read_text())
import numpy as np
from paint_lantern import LANTERN_STRIDE, lantern_in_hand
from paint_dream_nail import draw_dream_nail
from PIL import Image, ImageDraw
from math import cos,sin,pi

INK = (20, 18, 29)
S = 4


def path(start, *controls):
    points=[start]
    for group in controls:
        if len(group)==2:
            points.append(group)
            continue
        a,b=points[-1]
        c,d,e,f,g,h=group
        for i in range(1, 21):
            t=i/20
            r=1-t
            points.append((a*r**3+3*c*r*r*t+3*e*r*t*t+g*t**3,
                           b*r**3+3*d*r*r*t+3*f*r*t*t+h*t**3))
    return points


def pen(canvas, origin, angle=0, mirror=1):
    c,s=cos(angle*pi/180),sin(angle*pi/180)
    draw=ImageDraw.Draw(canvas)
    def paint(points, color, width=0, ink=INK):
        coords=[(round(S*(origin[0]+mirror*(x*c-y*s))),round(S*(origin[1]+x*s+y*c))) for x,y in points]
        if color is not None:
            draw.polygon(coords, fill=color)
        if width:
            draw.line(coords,fill=ink,width=round(width*S),joint='curve')
    return paint


def oval(x,y,w,h,slant=0):
    return [(x+w*cos(i*pi/40)+slant*sin(i*pi/40),y+h*sin(i*pi/40)) for i in range(81)]


def draw_mask(canvas, centre, angle, style, flip):
    # The cheek, crown and chin share one master contour across every view.
    p=pen(canvas,centre,angle,flip)
    face=path((-42,5),(-42,-25,-27,-42,0,-42),(26,-42,42,-25,42,4),
              (42,34,34,41,0,41),(-34,41,-42,35,-42,5))
    horns=[]
    for side in (-1,1):
        horn=path((20,-29),(34,-45,40,-68,28,-87),
                  (25,-92,29,-94,34,-90),(52,-72,48,-43,32,-23))
        horns.append([(side*x,y) for x,y in horn])
    ivory=(248,232,229)
    shade=(226,201,204)
    # Paint the shared silhouette first to keep the roots open and seamless.
    p(face,ivory,9)
    for horn in horns:
        p(horn,ivory,9)
    p(face,ivory)
    for horn in horns:
        p(horn,ivory)
    p(path((-37,27),(-15,39,24,32,36,8),(39,2,39,-6,38,-12),
           (47,28,36,41,0,41),(-23,41,-33,37,-37,27)),shade)
    p(path((22,-28),(36,-46,41,-68,29,-88),(44,-72,40,-48,22,-28)),shade)
    p(path((-31,-24),(-43,-43,-50,-70,-32,-89),(-43,-67,-40,-42,-27,-27)),shade)
    p(path((-33,-15),(-29,-30,-12,-40,3,-39)),None,1.7,(255,246,238))
    if style=='back':
        return
    if style=='sleep':
        for x in (-20,20):
            p(path((x-12,9),(x-8,16,x+6,16,x+12,9),(x+10,22,x-9,25,x-12,9)),(24,21,26))
        return
    if style=='dive':
        for sign in (-1,1):
            p([(sign*u,v) for u,v in path((5,29),(6,20,23,7,32,9),
               (38,25,19,37,5,29))],(24,21,26))
        return
    eyes={
        'side':((-34,5,5.3,17,0),(-7,2,10.7,21,0)),
        'near':((-36,4,3.7,15,0),(-13,3,10,20,0)),
        'front':((-20,3,10.8,21,0),(20,3,10.8,21,0)),
        'low':((-32,15,5,14,0),(-5,17,10,18,0)),
        'high':((-33,-8,5,15,0),(-6,-11,10.5,19,0)),
        'turn':((-29,4,7,19,0),),
        'shout':((-20,-12,14,11,1),(20,-12,14,11,-1)),
    }
    for eye in eyes[style]:
        p(oval(*eye), (24,21,26))


def tie(canvas, root, angle, flip):
    p=pen(canvas,root,angle,flip)
    knot=path((-13,6),(-17,-5,-9,-17,4,-16),(14,-16,21,-10,22,1),
              (15,7,0,14,-13,6))
    p(knot,(175,158,172))
    p(knot[:-19],None,3.5)
    p(path((-9,-7),(-4,-14,9,-15,13,-10)),None,2,(224,208,212))
    stem=path((-6,0),(-6,-6,-2,-10,1,-10),(5,-10,7,-6,8,-2))
    p(stem,None,4.4)
    p(stem,None,1.7,(167,80,96))
    p(path((-4,-9),(-4,-15,6,-16,10,-13),(7,-9,1,-8,-4,-9)),(180,76,96),2)
    for x,y,r,col in [(7.2,-.8,6.6,(198,72,94)),(-5.3,2.1,7.4,(224,97,108))]:
        p(oval(x,y,r,r),col,2.4)
        p(oval(x-1.6,y-2.5,2,1.35,-.5),(255,185,167))


def ponytail(art,root,flip,reach,drop):
    # Painted as overlapping locks, with a shared ribbon through the curl.
    p=pen(art,root,0,flip)
    if reach < 47 and drop > 43:
        def stroke(points,fill,width=0,line=INK):
            p([(x+(reach-19)*min(1,max(0,y/73)),y*drop/86) for x,y in points],fill,width,line)
        shape=path((-8,0),(1,-24,39,-14,33,11),(31,22,22,22,22,27),
                   (22,33,37,37,31,51),(29,57,20,59,21,63),
                   (21,68,33,75,22,85),(13,94,-3,85,4,76),
                   (6,73,9,76,10,78),(12,80,16,77,11,73),
                   (-4,66,-7,55,1,45),(-13,34,-10,28,-6,23),
                   (-15,16,-14,8,-8,0))
        stroke(shape,(194,180,192),8.6)
        stroke(shape,(191,177,190))
        stroke(path((-7,14),(0,16,13,17,23,10),(21,19,11,22,11,26),
                    (14,31,34,36,30,49),(26,40,11,39,2,35),
                    (-6,31,-7,25,-7,14)),(150,136,155))
        stroke(path((3,43),(13,49,23,49,29,43),(27,52,20,53,16,58),
                    (14,65,25,68,24,78),(20,66,-2,66,3,43)),(161,145,162))
        stroke(path((4,-5),(18,-15,34,-3,30,11),(27,4,21,2,15,3)),(224,208,211))
        stroke(path((-5,9),(3,21,33,13,25,1)),None,2,(103,90,110))
        stroke(path((-4,22),(1,35,26,30,31,43)),None,2.7)
        stroke(path((2,46),(9,52,17,55,24,54)),None,2.6)
        stroke(path((-5,14),(1,26,19,22,22,33)),None,5.7,(173,225,192))
        stroke(path((0,36),(4,45,19,42,22,49)),None,5,(173,225,192))
        stroke(path((5,56),(9,68,24,65,20,79),(17,85,10,84,8,80)),None,3.7,(169,220,187))
    else:
        # Bend the strand along the line of travel without shrinking its ink.
        def sweep(points,fill,width=0,line=INK):
            p([(x*reach/90,y+drop*x/90) for x,y in points],fill,width,line)
        shape=path((-10,3),(-1,-20,17,-22,34,-14),(51,-7,56,-26,76,-17),
                   (86,-13,101,-2,92,9),(88,17,75,16,75,8),
                   (75,4,80,6,82,8),(87,9,87,2,81,1),
                   (63,-3,61,16,39,14),(16,13,14,26,-2,17),(-10,13,-10,8,-10,3))
        sweep(shape,(188,175,190),8.6)
        sweep(shape,(188,175,190))
        sweep(path((6,9),(22,6,38,14,53,4),(63,-1,68,-5,79,-2),
                   (63,-3,59,14,39,14),(25,13,14,21,6,18)),(152,139,158))
        sweep(path((8,0),(26,-14,32,8,53,-2),(68,-8,77,-12,88,-2)),None,5,(172,225,193))
        sweep(path((12,-12),(25,-16,33,-4,45,-8)),None,2,(233,218,218))
        sweep(path((3,13),(20,4,30,13,42,10)),None,2.3)


def outline(p, points, fill, width=4.4):
    p(points+[points[0]], fill, width*2)
    p(points,fill)


STRIDE = [(-32,0,29,10),(-15,0,34,19),(7,0,0,20),(30,9,-27,5),
          (34,17,-23,0),(5,18,4,0),(-28,7,30,7)]
STEPS = [(-23,0,21,3),(-13,0,18,10),(0,0,0,13),(12,0,-16,7),
         (20,3,-22,0),(17,11,-13,0),(1,14,1,0),(-16,6,12,0)]
BLADES = {
    'slash':(-82,-100,-166,-131),'windup':(60,-70,135,-100),
    'slash_follow':(77,-100,175,-79),'slash_fold':(48,-70,118,-119),
    'reverse_hit':(50,-68,134,-155),'reverse_end':(82,-95,204,-109),
    'up_follow':(62,-74,139,-2),'slash_down':(70,-86,136,-190),
    'down_follow_nail':(72,-84,141,-182),'art_great5':(72,-84,160,-167),
    'art_great6':(76,-79,182,-135),'art_dash3':(43,-47,140,-62),
    'art_dash4':(76,-90,205,-81),'raise':(-62,-147,-81,-249),
    'kneel':(0,-71,0,-3),
}


def boot(p, hip, x, y):
    u,v=hip
    toe=path((u-10,v),(u-14,v+14,x-10,y,x,y),
             (x+10,y,u+14,v+14,u+10,v),(u+7,v-12,u-7,v-12,u-10,v))
    outline(p,toe,'#3c3741')
    p(path((u-8,v),(u-8,v+6,x-5,y-8,x-2,y-5)),None,2,'#534c59')


def arm(p,sx,sy,x,y):
    line=path((sx,sy),(sx,sy+11,(sx+x)/2,y+7,x,y))
    p(line,None,26)
    p(line,None,17,'#48424f')
    p([(a,b-5) for a,b in line],None,2,'#6e6472')
    outline(p,oval(x,y,9,10),'#39343f',3.8)


def nail(p,blade,sx,sy):
    x,y,u,v=blade
    n=((u-x)**2+(v-y)**2)**.5
    dx,dy=(u-x)/n,(v-y)/n
    def at(t,w):
        return (x+dx*t-dy*w,y+dy*t+dx*w)
    outline(p,[at(6,-8),at(n*.39,-7),at(n,0),at(n*.39,7),at(6,8)],'#d6d4d8',3)
    p([at(7,1),at(n-4,0),at(8,7)],'#a6a4b2')
    p([at(11,-5),at(n*.64,-2)],None,2,'#faf3f0')
    arm(p,sx,sy,x,y)


def bib(p,x,y,front=False):
    # Collar, enamel school tag, silver clasp and mint pendant.
    p([(x-21,y),(x+20,y),(x+9,y+21),(x,y+13),(x-10,y+21),(x-21,y)],'#faf3ee',2.7)
    p([(x,y+5),(x+6,y+12),(x+3,y+17),(x+6,y+30),(x-5,y+30),
       (x-3,y+17),(x-6,y+12),(x,y+5)],'#515d7a',2.3)
    p([(x-4,y+12),(x,y+9),(x+3,y+13)],None,1.6,'#9babc2')
    sign=1 if front else -1
    def tag(coords,col,w=0,ink=INK):
        p([(x+sign*(22+u+.32*v),y+27+v-.32*u) for u,v in coords],col,w,ink)
    tag([(-8,-12),(8,-12),(8,12),(-8,12),(-8,-12)],'#ce6265',2.5)
    ivory='#ffdfce'
    tag([(-6,-10),(6,-10),(6,10),(-6,10),(-6,-10)],None,1,ivory)
    for dy in (-5,3):
        tag([(-3,dy),(3,dy),(1,dy+3),(3,dy+5)],None,1.45,ivory)
        tag([(-1,dy-2),(-2,dy+5)],None,1.5,ivory)
    p([(x-11,y+31),(x+11,y+31)],None,6)
    p([(x-10,y+31),(x+10,y+31)],None,2.4,'#dfd8da')
    p(oval(x,y+31,3,5),'#e0dcdc',2)
    leaf=path((x,y+35),(x-12,y+35,x-22,y+57,x-7,y+53),
              (x-3,y+57,x+3,y+57,x+7,y+53),(x+22,y+57,x+12,y+35,x,y+35))
    outline(p,leaf,'#9dc4ac',2.5)
    for d in [-1,1]:
        p(path((x+3*d,y+39),(x+7*d,y+46,x+3*d,y+51,x+7*d,y+53)),None,1.6,'#496458')
        p(path((x+6*d,y+39),(x+9*d,y+40,x+10*d,y+42,x+11*d,y+45)),None,2,'#def2d7')


def cloak(p,mx,my,c,w,h,slope,back,front):
    # Parametric cloth panel. We move the seams before painting the ink.
    neck=my+32
    height=h-neck
    def panel(points,fill,width=0,ink=INK):
        a=[]
        for x,y in points:
            t=y/100
            a.append((mx+(c-mx)*t+x*(1+(w/46-1)*t), neck+height*t+slope*x/92*t))
        p(a,fill,width,ink)
    skirt=path((-32,59),(-36,71,-43,83,-46,92),(-33,103,30,103,46,92),
               (43,79,36,70,32,59),(-32,59))
    outline(panel,skirt,'#515977')
    for i in range(-2,2):
        x=22*i+11
        panel([(x-10,86),(x,76),(x+10,86),(x,96)],'#636b88')
    for t in [81,91]:
        panel(path((-41,t-3),(-22,t+2,23,t+2,41,t-3)),None,1.25,'#8387a1')
    for i in [-1,0,1]:
        panel([(15*i,63),(23*i,99-1.8*i*i)],None,2.8)
    coat=path((-19,0),(-33,19,-34,43,-48,66),(-32,78,30,79,48,66),
              (36,47,29,11,18,0),(-19,0))
    outline(panel,coat,'#49434f')
    panel(path((-19,4),(-24,22,-31,55,-44,65),(-28,74,-9,73,5,74),
               (-25,66,-31,61,-19,4)),'#393440')
    panel(path((13,8),(22,24,30,58,44,65),(30,60,22,43,13,8)),'#615865')
    panel(path((19,57),(29,44,29,34,27,23)),None,1.7,'#786d7b')
    if back:
        panel([(-20,5),(-7,25),(20,7)],'#ede4de',2.5)
        panel([(-24,22),(-13,16),(34,65),(-24,22)],'#b1aeb8',3)
        panel([(-9,30),(1,23),(9,32),(0,40),(-9,30)],'#565361',2)
    else:
        def costume(points,fill,width=0,ink=INK):
            depth=min(1,(height-6)/57)
            p([(mx*.64+c*.36-(0 if front else 7)+x+(c-mx)*.002*y,
                neck+3+y*depth) for x,y in points],fill,width,ink)
        bib(costume,0,0,front)


def map_book(p,x,y):
    book=[(-35,-25),(-6,-17),(28,-22),(28,19),(-6,25),(-35,12),(-35,-25)]
    p([(x+a,y+b) for a,b in book],'#f4e5ce',4)
    p([(x-6,y-17),(x-6,y+23)],None,2.7)
    p([(x-33,y-21),(x-8,y-15),(x-8,y+20),(x-33,y+10)],'#e3cfb4')
    for a,b in [(-32,7),(27,11)]:
        outline(p,oval(x+a,y+b,8,9,-2),'#47424d',3.7)

def redraw(name,bodies=None,props=None,jumps=None,tone=0):
    from_name='pickup_pause' if name.startswith('pickup_flash') else name
    angle,style,reach,drop,mx,my,c,w,h,slope=KEYS[from_name]
    ax,ay=260,340
    art=Image.new('RGBA',(520*S,420*S))
    mid=(ax+mx,ay+my)
    p=pen(art,(ax,ay))
    side=-1 if name in ('art_cyclone6','art_cyclone9') or name.startswith('unn_turn1') else 1
    sit=name.startswith('sit') or name=='recover'
    slug=(name.startswith(('unn_', 'sd_grub')) and name not in ('unn_down1','unn_up3'))
    dive=name.startswith(('quake_dive','down_dash_'))
    base=name.removeprefix('mid_')
    lamp=None
    if name=="quake_dive1":
        my+=10
        mid=(ax+mx,ay+my)
    if name.startswith("wall_slide"):
        phase=int(name[-1])
        drop+=[-4,1,3,0][phase-1]
        reach+=[0,2,4,1][phase-1]
    if name.startswith("sd_grub"):
        drop+={"1":0,"2":-5,"3":2,"4":6,"e":10}[name[-1]]
    if slug:
        if bodies:
            im,x,y=bodies[name]
            art.alpha_composite(im.resize((im.width*S,im.height*S),Image.Resampling.NEAREST),((ax-x)*S,(ay-y)*S))
    elif mx < -70 or name=='prone' or name.startswith('swim'):
        # Lay the entire garment on the shoulder axis, including the pin.
        prone=name=='prone'
        swim=name.startswith('swim')
        turn=-75 if prone else (-48 if swim else (-52 if my < -100 else -59))
        q=pen(art,(mid[0],mid[1]-(3 if swim else 10)),turn)
        distance=105 if prone else (101 if swim else 126)
        if name=="dash_plant":
            distance=133
        if swim:
            distance+=round((c-30)*.5)
        for i in (-1,1):
            boot(q,(i*12,distance-17),i*16,distance+20+i*6)
        cloak(q,0,-5,0,42,distance,12 if prone else -13,False,False)
        if name in BLADES:
            nail(p,BLADES[name],mx+55,my+34)
    elif dive:
        # The mantle points back along the plunge, leaving the mask at the tip.
        for sign in [-1,1]:
            u=sign*(48+(my+60)*2)
            tail=path((mx,-65),(u,-85,u*1.45,-178,u*.65,-231+sign*angle),
                      (u*.95,-173,-u*.42,-121,mx,-65))
            outline(p,tail,'#484250')
            p(path((mx,-82),(u*.5,-114,u*1.1,-159,u*.73,-205)),None,3,'#72708c')
        outline(p,path((-32,-93),(-12,-163,13,-155,-5,-255+angle),
                       (31,-183,43,-125,30,-91),(-32,-93)),'#373341')
    else:
        feet=(-12,0,12,0)
        if name.startswith('stride'):
            feet=STRIDE[int(name[-1])]
        elif name.startswith('lantern_run'):
            feet=STEPS[int(name[-1])-1]
            feet=tuple(round(v*1.48) for v in feet)
        elif name.startswith('map_step'):
            feet=STEPS[int(name[-1])]
        elif name.startswith('walk'):
            feet=STEPS[2*(int(name[-1])-1)]
        elif name in ('run1','run2','run_push','dash_step','dash_plant','run_brake','back_walk'):
            feet=STRIDE[1 if name=='run2' else 0]
        elif jumps and name in jumps:
            _,_,_,_,_,a,b,trail,split=jumps[name]
            feet=(-10-split+trail,a,11+split+trail,b)
        elif name.startswith(('mid_','down_','scream','wall_','swim','slash_down','hit_','pickup_float')):
            feet=(-19,14,24,7)
        elif base in BLADES:
            feet=(-24,0,22,0)
        if name.startswith('wall_') and name not in ('wall_push','wall_open','wall_release'):
            arm(p,mx-11,my+53,-48,my+64)
            feet=(-44,22,-23,9)
        if not sit:
            for i,sg in [(0,-1),(2,1)]:
                if feet[0]>feet[2]:
                    sg=-sg
                boot(p,(c*.32+sg*12,h-15),feet[i],-4-feet[i+1])
        if base in BLADES and base!='kneel':
            nail(p,BLADES[base],(mx+c)/2,my+58)
        if name.startswith(('dream_release','art_great3','art_great4','art_cyclone4')):
            arm(p,mx,my+54,mx-56,my+47)
        if name.startswith('pickup_') and style=='front':
            span={'pickup_open':71,'pickup_pulse':69,'pickup_drift':57,'pickup_float':46,'pickup_fold':33}[name]
            for d in [-1,1]:
                arm(p,mx,my+54,d*span,my+112-span)
        if name.startswith('lantern'):
            lamp=LANTERN_STRIDE[int(name[-1])-1][1:4] if name.startswith('lantern_run') else (-51,my+85,0)
        w=min(82,max(41,w))
        h=min(-9,h)
        slope=max(-32,min(slope,30))
        cloak(p,mx,my,c,w,h,slope,style=='back',style in ('front','shout') or base in ('slash_follow','reverse_end'))
        if name.startswith(('walk','run','stride','jump','wing','breath','fall','wind','glance','gaze')) or name in (
                'idle','up','down','front','rise','land','spring','air_fall'):
            x=(mx*.62+c*.38)+26
            y=my+62
            p([(x-8,y+13),(x+5,y-9),(x+12,y-5),(x-4,y+15)],'#99959f',3)
            p([(x-10,y+7),(x+1,y+14)],None,5)
            p([(x-9,y+7),(x+1,y+13)],None,2,'#837889')
        if sit:
            for x in [c-29,c+2]:
                outline(p,oval(x,-19,11,15,1),'#393640')
                p(oval(x-3,-22,5,9,1),'#4b4551')
        if name=='kneel':
            nail(p,BLADES[name],mx-21,my+49)
            arm(p,24,-92,7,-76)
        if lamp:
            arm(p,mx-12,my+56,lamp[0]-3,lamp[1]-7)
        if name in ('map','sit_map') or name.startswith('map_step'):
            map_book(p,mx-37,my+72)
    if name=='sit_sleep':
        style='sleep'
    root=(mid[0]+side*(48 if style in ('shout','front') else 44),mid[1]-13+angle*.37)
    ponytail(art,root,side,reach,drop)
    draw_mask(art,mid,angle,style,side)
    tie(art,root,angle*.38,side)
    l,t,r,b=art.getbbox()
    assert min(l,t,art.width-r,art.height-b)>0,name
    l,t,r,b=l//S-1,t//S-1,r//S+2,b//S+2
    art=art.crop((l*S,t*S,r*S,b*S))
    if tone or name.startswith('pickup_flash'):
        a=np.array(art)
        rgb=a[:,:,:3]
        if tone:
            eyes=(rgb==[24,21,26]).all(2)
            rgb[:]=rgb*(1-tone)+tone*(np.array([8,8,16])+rgb*.077)
            rgb[eyes]=np.array([24,21,26])*(1-tone)+np.array([170,245,209])*tone
        else:
            white=[.32,.72,.18][int(name[-1])-1]
            rgb[:]=rgb*(1-white)+255*white
        art=Image.fromarray(a)
    result=art.resize((r-l,b-t),Image.Resampling.LANCZOS),ax-l,ay-t
    if lamp:
        return lantern_in_hand(result,*lamp)
    if props and name in props:
        return draw_dream_nail(result,*props[name])
    return result


def repaint(bodies,props,jumps,quake_coat):
    from paint_shadow_dash import ink_stream
    from paint_shriek import void_cloak
    # Shadow and flash passes share the very same silhouette and eye contours.
    variants={
        'pickup_shadow':('pickup_open',.94),'pickup_shadow_fade':('pickup_hold',.44),
        'shade_down_open':('quake_antic2',.98),'shade_down_exit':('shade_down_exit',.23),
        'soul_recover':('soul_recover',.18),
        'quake_shadow_antic1':('quake_antic1',.24),'quake_shadow_antic2':('quake_antic2',.55),
    }
    for i in range(1,6):
        variants.setdefault('quake_shadow_antic'+str(i),('quake_antic'+str(i),.97))
    for i in range(1,4):
        variants['quake_shadow_dive'+str(i)]=('quake_dive'+str(i),.98)
    landing={}
    for phase,(key,pose,tone,reach,lift) in enumerate([
            ('hit','impact',.98,138,103),('press','press',.97,204,33),
            ('surge','impact',.95,224,58),('rebound','lift',.88,172,88),
            ('lift','lift',.73,121,66),('clear','stand',.32,53,18)]):
        name='quake_shadow_'+key
        variants[name]=('quake_'+pose,tone)
        landing[name]=(reach,lift,phase+.3)
    streams={}
    for i,(key,length) in enumerate(zip(['open','cast','fast','flow','hold'],[89,144,208,149,77])):
        name='shade_dash_'+key
        variants[name]=('dash' if i in (0,4) else 'dash_stream',.98)
        streams[name]=(length,i*1.3+.4,False)
    for i,key in enumerate(('tip','fast','flow')):
        name='down_dash_'+key
        variants['shade_'+name]=(name,.98)
        streams['shade_'+name]=(117,1+i*2,True)
        streams['quake_shadow_dive'+str(i+1)]=(220+i*16,i*2,True)
    for i,key in enumerate(('draw','burst','push','stream','release')):
        name='soul_'+key
        variants[name]=(['air_fall','fall_tip','fall_sweep','fall_release','fall_flutter'][i],.64 if not i else .97)
        streams[name]=([95,272,244,204,158][i],i*1.5,False)
    bursts={}
    for i,key in enumerate(('burst','draw','left','right','release')):
        name='shriek_'+key
        variants[name]=(['scream_open','scream_hold2','scream_hold1','scream_hold3','scream_release'][i],
                        .97 if i!=4 else .48)
        bursts[name]=([226,161,145,145,86][i],i*1.6+.4)
    packed=[]
    for name in dict.fromkeys([*KEYS,*variants]):
        key,tone=variants.get(name,(name,0))
        result=redraw(key,bodies,props,jumps,tone)
        if name in streams:
            result=ink_stream(result,*streams[name])
        if name in landing:
            result=quake_coat(result,*landing[name])
        if name in bursts:
            if name=="shriek_release":
                result=quake_coat(result,86,43,4.8)
            else:
                result=void_cloak(result,*bursts[name])
        image,ax,ay=result
        rgba=np.asarray(image).copy()
        rgba[rgba[:,:,3]<10]=0
        image=Image.fromarray(rgba)
        bounds=image.getbbox()
        if key in ('dash','dash_stream','dash_brake','dash_plant','art_dash1','art_dash2','art_dash3','prone'):
            # Plant the lowest opaque contact, ignoring transparent margins.
            contact=image.getchannel('A').point(lambda v: 255 if v>=128 else 0).getbbox()
            ay=contact[3]
        packed.append((name,image.crop(bounds),ax-bounds[0],ay-bounds[1]))
    return packed

