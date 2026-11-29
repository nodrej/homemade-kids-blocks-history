"""Five independent painted-block collars and a flat bridge/web coupon."""
import build123d as b
from shapely.geometry import box
from shapely import affinity
from . import params as p
from .geometry import solid_from_plan, raw_text, ROOT

CLEARANCES = (0.2, 0.3, 0.4, 0.5, 0.6)
BRIDGE_WIDTHS = (0.8, 1.0, 1.2, 1.6)
COLLAR_H = 4.0
COLLAR_WALL = 1.2

# The fit test was printed with Andika labels on 2026-11-29; keep them so the
# printed package stays a valid record after the stencil font changed.
FIT_LABEL_FONT = ROOT / 'fonts/Andika-Regular.ttf'

def label(text, x, y):
    shape = raw_text(text, FIT_LABEL_FONT)
    x0,y0,x1,y1 = shape.bounds
    shape = affinity.scale(shape, 4/(y1-y0), 4/(y1-y0), origin=(0,0))
    x0,y0,x1,y1 = shape.bounds
    return affinity.translate(shape, x-(x0+x1)/2, y-(y0+y1)/2)

def collar(c):
    inner = (p.BLOCK_MM+2*c)/2
    outer = inner+COLLAR_WALL
    ring = box(-outer,-outer,outer,outer).difference(box(-inner,-inner,inner,inner))
    tab = box(-8,outer-0.5,8,outer+7)
    model = solid_from_plan(ring.union(tab), COLLAR_H)
    return model.fuse(solid_from_plan(label(f'{c:.1f}',0,outer+3.5),0.6,COLLAR_H))

def bridge_coupon():
    # Four through-slots split by measured webs: flat on the bed, like the
    # stencil bridges being tested, rather than unsupported elevated roofs.
    plan = box(-15,-9,15,9)
    for x,width in zip((-11,-4,3,10),BRIDGE_WIDTHS):
        slot = box(x-2.5,-5,x+2.5,3)
        web = box(x-width/2,-5.1,x+width/2,3.1)
        plan = plan.difference(slot.difference(web))
    model = solid_from_plan(plan,1.2)
    for x,width in zip((-11,-4,3,10),BRIDGE_WIDTHS):
        text = label(f'{width:.1f}',x,6)
        text = affinity.scale(text,0.90,0.90,origin=(x,6))
        model = model.fuse(solid_from_plan(text,0.6,1.2))
    return model

def fit_parts():
    parts = [collar(c).moved(b.Location(((i%3-1)*60, (0.5-i//3)*72, 0)))
             for i,c in enumerate(CLEARANCES)]
    parts.append(bridge_coupon().moved(b.Location((60,-36,0))))
    return parts

def make_fit():
    return b.Compound(children=fit_parts())
