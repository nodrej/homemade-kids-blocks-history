"""Support-free mask: use wood top z=0, then flip the flat roof onto the bed."""
import build123d as b
from shapely.geometry import box
from . import params as p
from .geometry import solid_from_plan


def make_band(variant):
    if variant not in ('A', 'B'):
        raise ValueError(variant)
    plug = p.BLOCK_MM / 2 - p.BAND_MM
    inner = p.BLOCK_MM / 2 + p.CLEARANCE_MM
    outer = inner + p.BAND_LEG_MM + p.BAND_RELIEF_MM
    top = p.ARCH_CLEAR_MM + p.BRIDGE_MM
    result = solid_from_plan(box(-plug, -plug, plug, plug), top)
    offset = p.BAND_OFFSETS[variant]
    for angle in (0, 90, 180, 270):
        for along in (-offset, offset):
            roof = solid_from_plan(box(plug - 0.2, along-p.BAND_ARM_MM/2,
                                       outer, along+p.BAND_ARM_MM/2), p.BRIDGE_MM,
                                   p.ARCH_CLEAR_MM)
            # Grip below the painted strip; expand inward at 45 degrees when printed.
            profile = [(inner+p.BAND_RELIEF_MM, top), (outer, top),
                       (outer, -p.COLLAR_DROP_MM),
                       (outer-p.BAND_RELIEF_MM, -p.COLLAR_DROP_MM-p.BAND_RELIEF_MM),
                       (outer-p.BAND_RELIEF_MM, -p.COLLAR_DROP_MM-p.COLLAR_HEIGHT_MM),
                       (inner, -p.COLLAR_DROP_MM-p.COLLAR_HEIGHT_MM),
                       (inner, -p.COLLAR_DROP_MM-p.BAND_RELIEF_MM),
                       (inner+p.BAND_RELIEF_MM, -p.COLLAR_DROP_MM)]
            wire = b.Wire.make_polygon([(x, along-p.BAND_ARM_MM/2, z) for x,z in profile], close=True)
            leg = b.Solid.extrude(b.Face(wire), (0, p.BAND_ARM_MM, 0))
            result = result.fuse(roof.rotate(b.Axis.Z, angle), leg.rotate(b.Axis.Z, angle))
    # No engraving: leg width cannot fit a legible ID without bridge roofs.
    return result.mirror(b.Plane.XY).translate((0, 0, top))
