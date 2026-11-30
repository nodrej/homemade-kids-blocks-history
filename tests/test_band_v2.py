"""Independent sections verify the exported support-free geometry."""
import pytest
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from test_designs import ROOT


def section(mesh, z):
    contours = mesh.section(plane_origin=(0,0,z), plane_normal=(0,0,1))
    shape = Polygon()
    for loop in contours.discrete:
        shape = shape.symmetric_difference(Polygon(loop[:,:2]).buffer(0))
    return shape


def legs(offset, inner, outer):
    shapes=[]
    for along in (-offset, offset):
        for sign in (-1,1):
            a,b=sorted((sign*inner,sign*outer))
            shapes += [box(a,along-1.5,b,along+1.5),box(along-1.5,a,along+1.5,b)]
    return unary_union(shapes)


@pytest.mark.parametrize('variant,offset', [('A',9),('B',16)])
def test_exported_band_sections(variant,offset):
    mesh=trimesh.load_mesh(ROOT/'out/stl'/f'band-{variant}.stl')
    assert mesh.is_watertight and len(mesh.split())==1
    assert mesh.bounds[0][2]==pytest.approx(0)
    assert mesh.bounds[1][2]==pytest.approx(14)
    # Wood contact plug is 39.04 square, 4 mm solid, no pad suspended below it.
    expected=box(-19.52,-19.52,19.52,19.52).union(legs(offset,26.4,28.8))
    assert section(mesh,3.9).symmetric_difference(expected).area<.01
    assert section(mesh,9.9).symmetric_difference(legs(offset,26.4,28.8)).area<.01
    assert section(mesh,10.5).symmetric_difference(legs(offset,25.9,28.3)).area<.01
    assert section(mesh,13.9).symmetric_difference(legs(offset,25.4,27.8)).area<.01
    # Roofs and plug begin on the bed, all eight legs share this foundation.
    base=section(mesh,.1)
    assert base.geom_type=='Polygon'
    previous=section(mesh,.1)
    for index in range(1,70):
        current=section(mesh,.1+index*.2)
        # Every next layer lies within a 45 degree expansion of its predecessor.
        assert current.difference(previous.buffer(.201,join_style=2)).area<.01
        previous=current


def test_variants_expose_each_others_arm_shadows():
    a=trimesh.load_mesh(ROOT/'out/stl/band-A.stl')
    b=trimesh.load_mesh(ROOT/'out/stl/band-B.stl')
    white=box(-19.52,-19.52,19.52,19.52)
    assert section(a,.1).difference(white).intersection(section(b,.1).difference(white)).area<.01
