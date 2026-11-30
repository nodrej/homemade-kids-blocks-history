"""One-face band cap, sharing the standard socket, rim and label."""
from shapely.geometry import box
from shapely.ops import unary_union
from . import params as p
from .geometry import make_cap


def band_plan(bevel=0):
    outer = p.BLOCK_MM/2 + p.CLEARANCE_MM
    inner = p.BLOCK_MM/2 - p.BAND_MM - bevel
    bridges = unary_union([box(-outer,-p.BAND_BRIDGE_MM/2,outer,p.BAND_BRIDGE_MM/2),
                           box(-p.BAND_BRIDGE_MM/2,-outer,p.BAND_BRIDGE_MM/2,outer)])
    return box(-outer,-outer,outer,outer).difference(box(-inner,-inner,inner,inner)).difference(bridges)


def make_band():
    # Bevel the center paint edge only. Straight outer and bridge boundaries
    # retain the entire 1.6 mm rim and exactly 4 mm bridge width at every Z.
    return make_cap(band_plan(), 'BAND', expanded=band_plan(p.BEVEL_MM))
