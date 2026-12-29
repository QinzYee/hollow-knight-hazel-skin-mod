"""Shared mask-shard and magical acquisition poses."""
import math
from PIL import Image,ImageDraw
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from inner_ink_v1 import internal
from outline_v1 import outline
def lower(im,l,r,b,top,split=0):
    m=(l+r)/2
    rig.contour(ImageDraw.Draw(im),[(l-2,top),(r+2,top),(r+4,b-6),(r+1,b-split),(r-2,b-split-2),(m,b-6),(l+2,b-2),(l-1,b),(l-4,b-6)],nail.ink)
def shard(j):
    # Compressed approach, rising body, hover and tucked return.
    cx,cy,roll,spread,depth,l,r,b,hy,look=[
    (-12,27,-9,.99,.79,-1,8,87,78,11),
    (-13,30,-12,.88,.67,-6,7,84,75,12),
    (-14,30,-14,.84,.62,-3,12,76,68,12),
    (-1,21,-5,1.24,.82,-9,4,77,65,5),
    (3,16,11,1.32,.57,-2,12,81,65,-3),
    (3,16,11,1.32,.57,-4,8,81,65,-3),
    (3,16,11,1.32,.57,-2,9,81,65,-3),
    (3,16,11,1.32,.57,-3,9,80,64,-3),
    (3,16,11,1.32,.57,-3,9,80,65,-3),
    (-1,20,-5,1.24,.82,-10,5,79,67,6)][j-16]
    im=Image.new('RGBA',rig.SIZE)
    lower(im,l,r,b,hy-6,2 if j in (17,18,25) else 0)
    nx=cx*.55;mid=(l+r)*.5
    ny=cy+14
    if j<19:rig.back_grip(ImageDraw.Draw(im),nx+19,ny+10,-13)
    w=17 if j<19 else [20,21,20,19,20,19,19][j-19]
    nail.draw_coat(im,'back',ny,0,(nx,mid-16,mid+16,hy,0),(mid-w,mid+w),turn_deg=0)
    gaze=[(cx+i*11.5,cy+look+math.sin(math.radians(roll))*i*11,5.6,6 if j<19 else 7.8) for i in (-1,1)]
    nail.draw_head(im,(cx,cy,roll,spread,gaze,'back'),[-6,-10,-13,6,12,8,5,2,4,-4][j-16],depth,-18)
    return internal(outline(cool(rig.resolve(im))))

