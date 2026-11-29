"""Planar geometry is the single source for CAD, previews and dimensional checks."""
from pathlib import Path
import math
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon, Point, box, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity
import build123d as b
from . import params as p

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / 'fonts/Andika-Regular.ttf'

def polygons(shape):
    if shape.is_empty:
        return []
    return [shape] if shape.geom_type == 'Polygon' else list(shape.geoms)

def centered(shape):
    x0,y0,x1,y1 = shape.bounds
    return affinity.translate(shape, -(x0+x1)/2, -(y0+y1)/2)

def text_outline(text):
    # Explicit extra inter-character space avoids fragile webs in two-digit labels.
    pieces, x = [], 0
    for char in text:
        path = TextPath((0,0), char, size=30, prop=FontProperties(fname=str(FONT)))
        outers,holes = [],[]
        for contour in path.to_polygons():
            poly=Polygon(contour)
            # FreeType uses clockwise filled contours; overlapping component
            # strokes (e.g. K) must be UNIONED, never XORed.
            (holes if poly.exterior.is_ccw else outers).append(poly.buffer(0))
        shape=unary_union(outers).difference(unary_union(holes))
        shape = centered(shape)
        width = shape.bounds[2]-shape.bounds[0]
        pieces.append(affinity.translate(shape, x+width/2, 0))
        x += width + 2.4
    shape = unary_union(pieces)
    x0,y0,x1,y1 = shape.bounds
    scale = min((p.DESIGN_MM-2)/(x1-x0), (p.DESIGN_MM-2)/(y1-y0))
    return centered(affinity.scale(shape, scale, scale, origin=(0,0)))

def stencil_text(text):
    shape = text_outline(text)
    bridges = []
    # A full horizontal strip through each counter joins it to material on both
    # sides. Unlike a shortest-path cut it cannot leave an unanchored counter.
    for poly in polygons(shape):
        for ring in poly.interiors:
            y = Polygon(ring).representative_point().y
            x0,_,x1,_=poly.bounds
            bridges.append(box(x0-0.001, y-p.BRIDGE_MM/2,
                               x1+0.001, y+p.BRIDGE_MM/2))
    cuts = shape.difference(unary_union(bridges)) if bridges else shape
    return cuts, bridges

def solid_from_plan(shape, height, z=0):
    solids = []
    for poly in polygons(shape):
        outer = b.Wire.make_polygon([(x,y,z) for x,y in poly.exterior.coords])
        inners = [b.Wire.make_polygon([(x,y,z) for x,y in r.coords]) for r in poly.interiors]
        face = b.Face(outer, inners)
        solids.append(b.extrude(face, amount=height, dir=(0,0,1)))
    if not solids:
        raise ValueError('Empty geometry')
    result = solids[0]
    for other in solids[1:]:
        result = result.fuse(other)
    return result

def cap_plan(cuts):
    outer = (p.BLOCK_MM+2*p.CLEARANCE_MM)/2+p.WALL_MM
    return box(-outer,-outer,outer,outer).difference(cuts)

def make_cap(cuts):
    # The cavity opens up on the printer. Flip around Y to place on wood;
    # mirroring here makes the painted letters read correctly from outside.
    cuts=affinity.scale(cuts,xfact=-1,yfact=1,origin=(0,0))
    inner = (p.BLOCK_MM+2*p.CLEARANCE_MM)/2
    outer = inner+p.WALL_MM
    ring = box(-outer,-outer,outer,outer).difference(box(-inner,-inner,inner,inner))
    # Flat plate on bed; the socket opens upward. Flip it over to paint.
    return solid_from_plan(cap_plan(cuts), p.PLATE_MM).fuse(
        solid_from_plan(ring, p.SKIRT_MM, p.PLATE_MM))

def measure_plan(cuts):
    ps = polygons(cuts)
    gaps = [a.distance(b_) for i,a in enumerate(ps) for b_ in ps[i+1:]]
    return min(gaps, default=999)

def svg_stencil(path):
    """Future animal/food SVG hook. SVG must be closed, mm-sized, centered art.

    Import with build123d, tessellate the wires, then use the same bridge logic
    as lettering. Deliberately not auto-built until the owner approves the art.
    """
    return b.import_svg(str(path))
