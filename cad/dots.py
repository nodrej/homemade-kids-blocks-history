import math
from shapely.geometry import Point
from shapely.ops import unary_union
from . import params as p

PATTERNS = {1:[(0,0)], 2:[(-1,1),(1,-1)], 3:[(-1,1),(0,0),(1,-1)],
            4:[(-1,1),(1,1),(-1,-1),(1,-1)],
            5:[(-1,1),(1,1),(0,0),(-1,-1),(1,-1)]}

def layout(n):
    groups = [5]*(n//5) + ([n%5] if n%5 else [])
    cols = min(3, len(groups))
    rows = math.ceil(len(groups)/cols)
    # A dice group occupies 2*pitch+diameter; intergroup gap > intra gap.
    # Worst-case six groups get ~3.3 mm dots, larger for smaller counts.
    d = min(7.5, (p.DESIGN_MM-2-(cols-1)*2*p.DOT_GAP_MM-(cols*2)*p.DOT_GAP_MM/math.sqrt(2))/(cols*(1+math.sqrt(2))),
            (p.DESIGN_MM-2-(rows-1)*2*p.DOT_GAP_MM-(rows*2)*p.DOT_GAP_MM/math.sqrt(2))/(rows*(1+math.sqrt(2))))
    pitch = (d+p.DOT_GAP_MM)/math.sqrt(2)
    group_pitch = 2*pitch+d+2*p.DOT_GAP_MM
    pts=[]
    for i,count in enumerate(groups):
        row,col=divmod(i,cols)
        row_count=min(cols,len(groups)-row*cols)
        cx=(col-(row_count-1)/2)*group_pitch
        cy=((rows-1)/2-row)*group_pitch
        pts.extend((cx+x*pitch,cy+y*pitch) for x,y in PATTERNS[count])
    # Center actual ink bounds, including asymmetric remainder groups.
    xmid=(min(x for x,y in pts)+max(x for x,y in pts))/2
    ymid=(min(y for x,y in pts)+max(y for x,y in pts))/2
    return [(x-xmid,y-ymid) for x,y in pts],d

def designs():
    for n in range(1,27):
        pts,d=layout(n)
        yield f'dots-{n:02}', unary_union([Point(x,y).buffer(d/2,quad_segs=24) for x,y in pts]), []
