"""Measure actual triangulated exports in fixed world coordinates."""
import trimesh
from shapely.geometry import Polygon, GeometryCollection, box
from . import params as p


def section_plan(mesh, z):
    section = mesh.section(plane_origin=(0,0,z), plane_normal=(0,0,1))
    result = GeometryCollection()
    if section is not None:
        for loop in section.discrete:
            result = result.symmetric_difference(Polygon([(v[0],v[1]) for v in loop]).buffer(0))
    return result


def opening_plan(mesh, z):
    half = (p.BLOCK_MM+2*p.CLEARANCE_MM)/2+p.WALL_MM
    # A fixed square excludes skirt labels and leaves all through-openings.
    roi = p.BLOCK_MM/2-1  # all openings, clear of STL outer-edge float rounding
    return box(-roi,-roi,roi,roi).difference(section_plan(mesh,z))


def cad_mesh(model):
    vertices, faces = model.tessellate(0.01)
    return trimesh.Trimesh(vertices=[tuple(v) for v in vertices], faces=faces, process=True)
