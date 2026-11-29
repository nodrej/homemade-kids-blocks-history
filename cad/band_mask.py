"""Use coordinates: wood top z=0; exports lifted so collar sits on bed.

Arches deliberately require support under hidden spans. Do not print these
without supported slicing; their geometry preserves access to the edge band.
"""
from shapely.geometry import box
from . import params as p
from .geometry import solid_from_plan, wall_label

def make_band(variant):
    half=p.BLOCK_MM/2
    plug=half-p.BAND_MM
    inner=half+p.CLEARANCE_MM
    outer=inner+p.WALL_MM
    lift=p.COLLAR_DROP_MM+p.COLLAR_HEIGHT_MM
    ring=box(-outer,-outer,outer,outer).difference(box(-inner,-inner,inner,inner))
    result=solid_from_plan(ring,p.COLLAR_HEIGHT_MM)
    result=result.fuse(solid_from_plan(box(-plug,-plug,plug,plug),p.PLATE_MM,lift))
    w=p.BRIDGE_MM
    # A at -9 mm along each edge, B at +9: covered spots never overlap.
    offset=(-1 if variant=='A' else 1)*p.BLOCK_MM*0.18
    for axis in (0,1):
        for sign in (-1,1):
            def rect(lo,hi):
                coords=(lo,offset-w/2,hi,offset+w/2)
                return box(*coords) if axis==0 else box(coords[1],coords[0],coords[3],coords[2])
            lo,hi=sorted((sign*(plug-w),sign*outer))
            # Roof underside clears wood by ARCH_CLEAR_MM.
            roof=solid_from_plan(rect(lo,hi),w,lift+p.ARCH_CLEAR_MM)
            lo,hi=sorted((sign*(plug-w),sign*plug))
            post=solid_from_plan(rect(lo,hi),p.ARCH_CLEAR_MM+p.BRIDGE_MM,lift)
            lo,hi=sorted((sign*inner,sign*outer))
            outer_post=solid_from_plan(rect(lo,hi),p.COLLAR_DROP_MM+p.ARCH_CLEAR_MM+w,p.COLLAR_HEIGHT_MM-0.1)
            result=result.fuse(roof,post,outer_post)
    # Roofs on bed; supports touch the plug's upper surface, leaving its
    # wood-contact face facing up and the gripping socket walls vertical.
    result = result.mirror(__import__('build123d').Plane.XY).translate((0,0,lift+p.ARCH_CLEAR_MM+w))
    return wall_label(result, 'BAND '+variant, outer, lift+p.ARCH_CLEAR_MM+w-p.COLLAR_HEIGHT_MM/2, height=2.8)
