from shapely.geometry import box
from . import params as p
from .geometry import solid_from_plan

def make_fit():
    """Full square open ring tests both block axes, with only 3 mm of wall."""
    inner=(p.BLOCK_MM+2*p.CLEARANCE_MM)/2
    outer=inner+p.WALL_MM
    return solid_from_plan(box(-outer,-outer,outer,outer).difference(box(-inner,-inner,inner,inner)),3)
