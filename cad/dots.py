import math
from shapely.geometry import Point
from shapely.ops import unary_union
from . import params as p

PATTERNS = {1:[(0,0)], 2:[(-1,1),(1,-1)], 3:[(-1,1),(0,0),(1,-1)],
            4:[(-1,1),(1,1),(-1,-1),(1,-1)],
            5:[(-1,1),(1,1),(0,0),(-1,-1),(1,-1)]}

TENS_FROM = 1    # owner 2026-11-29: all 26 use rows of five paired into tens
TENS_GAP_MM = 4.0

def tens_layout(n):
    """Rows of five, read left to right; every two rows (a ten) get a wider gap."""
    gap = max(p.DOT_GAP_MM, p.MIN_WEB_MM + 2*p.BEVEL_MM)
    rows = math.ceil(n/5); tens = math.ceil(rows/2)
    size = p.DESIGN_MM
    d = min((size-(rows-tens)*gap-(tens-1)*TENS_GAP_MM)/rows, (size-4*gap)/5)
    ys, y = [], 0.0
    for r in range(rows):
        ys.append(y)
        y += d + (gap if r % 2 == 0 else TENS_GAP_MM)
    mid = ys[-1]/2
    # 1-4: a lone short row is centered; longer counts fill rows left to right.
    shift = (5-n)/2*(d+gap) if n < 5 else 0.0
    return [((i % 5 - 2)*(d+gap)+shift, mid-ys[i//5]) for i in range(n)], d

def layout(n):
    if n >= TENS_FROM:
        return tens_layout(n)
    groups = [5]*(n//5) + ([n%5] if n%5 else [])
    cols = 1 if len(groups)==1 else 2 if len(groups)<=4 else 3
    rows = math.ceil(len(groups)/cols)
    gap = max(p.DOT_GAP_MM, p.MIN_WEB_MM + 2*p.BEVEL_MM)
    group_gap = 2.5*gap
    # Five pattern: nearest centers are sqrt(2)*pitch apart. Solve the
    # larger grid dimension for the largest diameter, including empty cells.
    cells = max(cols, rows)
    d = (p.DESIGN_MM-2-(cells-1)*group_gap-cells*math.sqrt(2)*gap)/(cells*(1+math.sqrt(2)))
    pitch = (d+gap)/math.sqrt(2)
    group_pitch = 2*pitch+d+group_gap
    pts=[]
    for i,count in enumerate(groups):
        row,col=divmod(i,cols)
        cx=(col-(cols-1)/2)*group_pitch
        cy=((rows-1)/2-row)*group_pitch
        pattern = PATTERNS[count]
        if count == 2 and n > 5:
            pattern = [(-(d+gap)/(2*pitch),0), ((d+gap)/(2*pitch),0)]
        pts.extend((cx+x*pitch,cy+y*pitch) for x,y in pattern)
    return pts,d

def designs():
    for n in range(1,27):
        pts,d=layout(n)
        yield f'dots-{n:02}', unary_union([Point(x,y).buffer(d/2,quad_segs=24) for x,y in pts]), []
