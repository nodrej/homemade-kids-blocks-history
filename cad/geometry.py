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
FONT = ROOT / 'fonts/Fredoka-SemiBold.ttf'  # stencil font; any thick TTF works

def polygons(shape):
    if shape.is_empty:
        return []
    return [shape] if shape.geom_type == 'Polygon' else list(shape.geoms)

def centered(shape):
    x0,y0,x1,y1 = shape.bounds
    return affinity.translate(shape, -(x0+x1)/2, -(y0+y1)/2)

def raw_text(text, font=None):
    """Unscaled font outlines retain the font's common baseline."""
    pieces, x = [], 0
    for char in text:
        if char.isspace():
            x += 9.0   # a real word space at the 30-unit raw size (labels only)
            continue
        path = TextPath((0, 0), char, size=30, prop=FontProperties(fname=str(font or FONT)))
        outers, holes = [], []
        for contour in path.to_polygons():
            poly = Polygon(contour)
            (holes if poly.exterior.is_ccw else outers).append(poly.buffer(0))
        shape = unary_union(outers).difference(unary_union(holes))
        x0, _, x1, _ = shape.bounds
        pieces.append(affinity.translate(shape, x-x0, 0))
        x += x1-x0 + 2.4
    return unary_union(pieces)


from functools import lru_cache
import string

@lru_cache(maxsize=1)
def font_metrics():
    upper = [raw_text(c) for c in string.ascii_uppercase]
    lower = [raw_text(c) for c in string.ascii_lowercase]
    cap = raw_text('H').bounds[3]
    scale = min(32/cap, (p.DESIGN_MM-2)/max(g.bounds[2]-g.bounds[0] for g in upper))
    # One baseline per alphabet, including Q/J tails and all lower descenders.
    def midpoint(glyphs):
        return (min(g.bounds[1] for g in glyphs)+max(g.bounds[3] for g in glyphs))/2
    # Andika j's dot plus the deepest descender span slightly more than W's
    # width; constrain the common font size to preserve every lower glyph.
    scale = min(scale, (p.DESIGN_MM-0.2)/(max(g.bounds[3] for g in lower)-min(g.bounds[1] for g in lower)))
    digits = [raw_text(str(n)) for n in range(1, 27)]
    digit_scale = min(scale, (p.DESIGN_MM-2)/max(g.bounds[2]-g.bounds[0] for g in digits))
    return scale, midpoint(upper), midpoint(lower), digit_scale, midpoint(digits)


def text_outline(text):
    scale, upper_mid, lower_mid, digit_scale, digit_mid = font_metrics()
    mid = lower_mid if text.islower() else upper_mid
    if text.isdigit():
        scale, mid = digit_scale, digit_mid
    shape = raw_text(text)
    x0, _, x1, _ = shape.bounds
    shape = affinity.translate(shape, -(x0+x1)/2, -mid)
    return affinity.scale(shape, scale, scale, origin=(0,0))

def stencil_text(text):
    shape = text_outline(text)
    bridges = []
    # A full horizontal strip through each counter joins it to material on both
    # sides. Unlike a shortest-path cut it cannot leave an unanchored counter.
    for poly in polygons(shape):
        for ring in poly.interiors:
            y = Polygon(ring).representative_point().y
            x0,_,x1,_=poly.bounds
            bridges.append(box(x0-0.001, y-(p.BRIDGE_MM+2*p.BEVEL_MM)/2,
                               x1+0.001, y+(p.BRIDGE_MM+2*p.BEVEL_MM)/2))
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

def wall_label(model, text, outer, center_z, height=3.6):
    """Engrave the +Y outside wall; retain at least 1 mm of socket wall.

    Dilating the font by 0.16 mm makes its thinnest strokes >=0.6 mm.
    The 0.6 mm deep recess has only a short printable roof.
    """
    shape = centered(raw_text(text))
    factor = height/(shape.bounds[3]-shape.bounds[1])
    shape = affinity.scale(shape, factor, factor, origin=(0,0)).buffer(0.16)
    # The label reads right way up while the stencil sits on the block.
    # The part is flipped about Y after printing (x and z both negate), and the
    # X-axis rotation below maps text-right to +x, which reads leftward from +Y.
    # A vertical mirror is the transform that reads correctly in use (verified
    # with a Blender render of dots-21 on a block).
    shape = affinity.scale(shape, 1, -1, origin=(0,0))
    # Rotating 180 deg about Z puts the label on the -Y wall, the side facing a
    # painter who is reading the design upright.
    tool = solid_from_plan(shape, 0.62).rotate(b.Axis.X,90).translate((0,outer+0.02,center_z)).rotate(b.Axis.Z,180)
    return model.cut(tool)


def beveled_plate(cuts, expanded=None):
    """Build a planar bevel shell with constrained triangles at acute corners.

    Both boundary profiles are exact offsets. No kernel loft correspondence or
    tiny-edge chamfer heuristics can silently distort a glyph.
    """
    if expanded is not None:
        # Band openings have matching six-corner profiles; loft each cutter
        # explicitly so shared straight boundaries stay vertical to the bed.
        plate = solid_from_plan(cap_plan(GeometryCollection()), p.PLATE_MM)
        for top, bottom in zip(polygons(cuts), polygons(expanded)):
            lower = b.Face(b.Wire.make_polygon([(x,y,0) for x,y in bottom.exterior.coords]))
            upper = b.Face(b.Wire.make_polygon([(x,y,p.BEVEL_MM) for x,y in top.exterior.coords]))
            cutter = b.loft([lower,upper], ruled=True).fuse(solid_from_plan(top,p.PLATE_MM,p.BEVEL_MM))
            plate = plate.cut(cutter)
        return plate
    from shapely import constrained_delaunay_triangles
    if expanded is None:
        expanded = cuts.buffer(p.BEVEL_MM,join_style='mitre')
    faces=[]
    def face(points):
        faces.append(b.Face(b.Wire.make_polygon(points)))
    for shape,z in ((cap_plan(expanded),0),(cap_plan(cuts),p.PLATE_MM)):
        for poly in polygons(shape):
            outer=b.Wire.make_polygon([(x,y,z) for x,y in poly.exterior.coords])
            holes=[b.Wire.make_polygon([(x,y,z) for x,y in r.coords]) for r in poly.interiors]
            faces.append(b.Face(outer,holes))
    for poly in polygons(cuts):
        coords=list(poly.exterior.coords)
        for (x,y),(u,v) in zip(coords,coords[1:]):
            face([(x,y,p.BEVEL_MM),(u,v,p.BEVEL_MM),(u,v,p.PLATE_MM),(x,y,p.PLATE_MM)])
    rim=expanded.difference(cuts)
    for tri in constrained_delaunay_triangles(rim).geoms:
        face([(x,y,p.BEVEL_MM if cuts.boundary.distance(Point(x,y))<1e-7 else 0)
              for x,y in list(tri.exterior.coords)[:-1]])
    coords=list(cap_plan(cuts).exterior.coords)
    for (x,y),(u,v) in zip(coords,coords[1:]):
        face([(x,y,0),(u,v,0),(u,v,p.PLATE_MM),(x,y,p.PLATE_MM)])
    return b.Solid(b.Shell(faces)).fix()


def make_cap(cuts, label=None, expanded=None):
    # The cavity opens up on the printer. Flip around Y to place on wood;
    # mirroring here makes the painted letters read correctly from outside.
    cuts=affinity.scale(cuts,xfact=-1,yfact=1,origin=(0,0))
    inner = (p.BLOCK_MM+2*p.CLEARANCE_MM)/2
    outer = inner+p.WALL_MM
    ring = box(-outer,-outer,outer,outer).difference(box(-inner,-inner,inner,inner))
    # Flat plate on bed; the socket opens upward. Flip it over to paint.
    if expanded is not None:
        expanded=affinity.scale(expanded,xfact=-1,yfact=1,origin=(0,0))
    plate = beveled_plate(cuts, expanded)
    model = plate.fuse(solid_from_plan(ring, p.SKIRT_MM, p.PLATE_MM))
    return wall_label(model, label, outer, p.PLATE_MM+p.SKIRT_MM/2) if label else model

def measure_plan(cuts):
    ps = polygons(cuts)
    gaps = [a.distance(b_) for i,a in enumerate(ps) for b_ in ps[i+1:]]
    return min(gaps, default=999)

def svg_stencil(path):
    """Future animal/food SVG hook. SVG must be closed, mm-sized, centered art.

    Import with build123d, tessellate the wires, then use the same bridge logic
    as lettering. Not part of the default build: the animals and foods are painted freehand.
    """
    return b.import_svg(str(path))
