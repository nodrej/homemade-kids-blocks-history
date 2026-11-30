"""Two-face edge mask. Functional coordinates: wood top z=0, wood below."""
import build123d as b
from shapely.geometry import box
from . import params as p
from .geometry import solid_from_plan, wall_label


def make_band(variant, orientation='upside-down'):
    if variant not in p.BAND_OFFSETS:
        raise ValueError(variant)
    plug = p.BLOCK_MM / 2 - p.BAND_MM
    inner = p.BLOCK_MM / 2 + p.BAND_CLEARANCE_MM
    outer = inner + p.WALL_MM
    leg_inner = p.BLOCK_MM / 2 + p.BAND_RELIEF_MM
    leg_outer = leg_inner + p.BAND_LEG_MM
    top = p.BAND_PLUG_MM
    ring = box(-outer, -outer, outer, outer).difference(box(-inner, -inner, inner, inner))
    result = solid_from_plan(ring, p.BAND_SKIRT_HEIGHT_MM, -p.BAND_MM-p.BAND_SKIRT_HEIGHT_MM)
    arms = []
    for angle in (0, 90, 180, 270):
        for along in p.BAND_OFFSETS[variant]:
            roof = solid_from_plan(box(plug-.2, along-p.BAND_ARM_MM/2,
                                       leg_outer, along+p.BAND_ARM_MM/2),
                                   top-p.ARCH_CLEAR_MM, p.ARCH_CLEAR_MM)
            leg = solid_from_plan(box(leg_inner, along-p.BAND_ARM_MM/2,
                                      leg_outer, along+p.BAND_ARM_MM/2),
                                  top+p.BAND_MM, -p.BAND_MM)
            arms.append(roof.fuse(leg).rotate(b.Axis.Z, angle))
    result = result.fuse(*arms, solid_from_plan(box(-plug,-plug,plug,plug),top))
    # Existing label routine engraves 0.60 mm deep, retaining 1.00 mm wall.
    # Apply in the supplied print coordinates to retain its established reading direction.
    result = result.mirror(b.Plane.XY).translate((0,0,top))
    result = wall_label(result, 'BAND '+variant, outer,
                        top+p.BAND_MM+p.BAND_SKIRT_HEIGHT_MM/2)
    if orientation == 'upside-down':
        return result
    in_use = result.mirror(b.Plane.XY).translate((0,0,top))
    if orientation == 'in-use':
        return in_use
    if orientation == 'right-side-up':
        return in_use.translate((0,0,p.BAND_MM+p.BAND_SKIRT_HEIGHT_MM))
    raise ValueError(orientation)
