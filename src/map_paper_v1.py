import motion_v1 as rig
ink='#201b19'
def paper(d,x,y,fold,flip):
    # Folded outer edge, pale blue inner leaf and the central crease.
    def at(u,v):return rig.point(x+flip*u*fold,y+v)
    def fill(pts,color):rig.contour(d,[(x+flip*u*fold,y+v) for u,v in pts],color)
    fill([(-24,-7),(-12,-4),(-3,-3),(10,-6),(16,-6),(18,4),(15,7),(3,9),(-7,8),(-18,2)],ink)
    fill([(-20,-4),(-10,-1),(-3,0),(12,-3),(15,3),(4,6),(-6,5),(-14,1)],'#b5afc1')
    fill([(-19,-4),(-4,0),(12,-3),(12,-1),(-3,2),(-12,0)],'#ece1d6')
    d.line([at(-3,1),at(-1,6)],fill='#706577',width=rig.S)
    for u,v in [(14,3),(-16,0)]:
        cx,cy=at(u,v);r=round(2.6*rig.S)
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=ink)
