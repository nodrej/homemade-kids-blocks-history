"""Bind intended designs to the actual STL triangles, including both faces."""
import pytest
import trimesh
from shapely import affinity
from shapely.geometry import GeometryCollection, box
from cad import params as p
from cad.geometry import polygons, cap_plan, solid_from_plan
from cad.inspection import opening_plan, cad_mesh
from test_designs import DESIGNS, ROOT


def assert_openings(mesh, cuts, z=p.PLATE_MM-0.01, bevel=0):
    actual = affinity.scale(opening_plan(mesh,z), -1, 1, origin=(0,0))
    expected = cuts.buffer(bevel,join_style="mitre") if bevel else cuts
    assert len(polygons(actual)) == len(polygons(expected)), 'Wrong opening count'
    assert actual.symmetric_difference(expected).area < 0.08, 'Wrong opening geometry/area'
    return actual


@pytest.mark.parametrize('id,cuts,bridges',DESIGNS,ids=[x[0] for x in DESIGNS])
def test_exported_openings_and_narrowest_material(id,cuts,bridges):
    mesh = trimesh.load_mesh(ROOT/'out/stl'/f'{id}.stl')
    assert_openings(mesh,cuts)
    actual = assert_openings(mesh,cuts,z=0.01,bevel=p.BEVEL_MM-0.01)
    material = cap_plan(actual)
    assert len(polygons(material.buffer(-p.MIN_WEB_MM/2+0.002))) == 1
    for bridge in bridges:
        assert not material.intersection(bridge).buffer(-p.BRIDGE_MM/2+0.012).is_empty


def test_blank_cap_is_rejected():
    mesh = cad_mesh(solid_from_plan(cap_plan(GeometryCollection()),p.PLATE_MM))
    with pytest.raises(AssertionError,match='opening count'):
        assert_openings(mesh,DESIGNS[0][1])


def test_thin_plastic_bridge_is_rejected():
    # The box is wide enough; the actual material inside it is only 0.5 mm.
    bridge = box(-3,-0.8,3,0.8)
    broken_material = box(-3,-0.25,3,0.25)
    with pytest.raises(AssertionError):
        assert not broken_material.intersection(bridge).buffer(-p.BRIDGE_MM/2+0.001).is_empty


@pytest.mark.parametrize('id,count,area',[
    ('upper-A',2,267.1488960941),
    ('upper-B',2,330.3029165600),
    ('number-12',2,306.5750348182),
])
def test_handwritten_export_references(id,count,area):
    mesh=trimesh.load_mesh(ROOT/'out/stl'/f'{id}.stl')
    openings=opening_plan(mesh,p.PLATE_MM-0.01)
    assert len(polygons(openings))==count
    assert openings.area==pytest.approx(area,abs=0.01)


def test_missing_bevel_is_rejected():
    cuts=DESIGNS[0][1]
    mirrored=affinity.scale(cuts,-1,1,origin=(0,0))
    mesh=cad_mesh(solid_from_plan(cap_plan(mirrored),p.PLATE_MM))
    with pytest.raises(AssertionError,match='opening geometry'):
        assert_openings(mesh,cuts,z=0.01,bevel=0.39)


def test_shifted_reference_openings_are_rejected():
    cuts=DESIGNS[0][1]
    shifted=affinity.translate(cuts,xoff=0.2)
    mirrored=affinity.scale(shifted,-1,1,origin=(0,0))
    mesh=cad_mesh(solid_from_plan(cap_plan(mirrored),p.PLATE_MM))
    with pytest.raises(AssertionError,match='opening geometry'):
        assert_openings(mesh,cuts)
