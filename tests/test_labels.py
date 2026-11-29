"""Read the actual side-wall engraving, including its ID, from exported triangles."""
import pytest
import trimesh
from shapely.geometry import Polygon, box
from shapely import affinity
from cad import params as p
from cad.geometry import centered, raw_text
from test_designs import ROOT, DESIGNS


def expected_label(text,height):
    shape=centered(raw_text(text))
    factor=height/(shape.bounds[3]-shape.bounds[1])
    shape=affinity.scale(shape,factor,factor,origin=(0,0)).buffer(0.16)
    # Mirrored vertically in print coordinates so it reads right way up on the block.
    return affinity.scale(shape,1,-1,origin=(0,0))


def side_opening(mesh,outer,center_z,height):
    # Labels sit on the -Y wall (facing a painter reading the design upright).
    section=mesh.section(plane_origin=(0,-(outer-0.3),0),plane_normal=(0,1,0))
    material=Polygon()
    for loop in section.discrete:
        # x negated: the -Y wall is the +Y wall rotated 180 deg about Z.
        material=material.symmetric_difference(Polygon([(-v[0],v[2]-center_z) for v in loop]).buffer(0))
    return box(-23,-height/2-0.3,23,height/2+0.3).difference(material)


@pytest.mark.parametrize('id', [x[0] for x in DESIGNS]+['band-A','band-B'])
def test_exported_wall_id(id):
    mesh=trimesh.load_mesh(ROOT/'out/stl'/f'{id}.stl')
    text=id.split('-',1)[1]
    height,center_z=3.6,p.PLATE_MM+p.SKIRT_MM/2
    if id.startswith('dots-'):text=str(int(text))+' dots'
    if id.startswith('band-'):
        text='BAND '+text
        height=2.8
        center_z=p.COLLAR_DROP_MM+p.COLLAR_HEIGHT_MM+p.ARCH_CLEAR_MM+p.BRIDGE_MM-p.COLLAR_HEIGHT_MM/2
    outer=(p.BLOCK_MM+2*p.CLEARANCE_MM)/2+p.WALL_MM
    actual=side_opening(mesh,outer,center_z,height)
    assert actual.symmetric_difference(expected_label(text,height)).area<0.04


def test_blank_wall_rejected():
    from cad.geometry import make_cap
    from cad.inspection import cad_mesh
    # Through-openings alone cannot substitute for sorting labels.
    mesh=cad_mesh(make_cap(DESIGNS[0][1]))
    outer=(p.BLOCK_MM+2*p.CLEARANCE_MM)/2+p.WALL_MM
    actual=side_opening(mesh,outer,p.PLATE_MM+p.SKIRT_MM/2,3.6)
    with pytest.raises(AssertionError):
        assert actual.symmetric_difference(expected_label('A',3.6)).area<0.04
