"""Independent exported sections of the one-face cap."""
import pytest
import trimesh
from shapely.geometry import Polygon, box, Point
from test_designs import ROOT
from test_labels import expected_label, side_opening


def section(mesh,z):
    result=Polygon()
    for loop in mesh.section(plane_origin=(0,0,z),plane_normal=(0,0,1)).discrete:
        result=result.symmetric_difference(Polygon(loop[:,:2]).buffer(0))
    return result


def test_band_cap_dimensions_and_four_bridges():
    mesh=trimesh.load_mesh(ROOT/'out/stl/band.stl')
    assert mesh.is_watertight and len(mesh.split())==1
    assert mesh.bounds[:,2]==pytest.approx([0,7.2])
    outer=box(-27,-27,27,27)
    for z,inner in ((.001,19.121),(.4,19.52),(1.199,19.52)):
        material=section(mesh,z)
        ring=box(-25.4,-25.4,25.4,25.4).difference(box(-inner,-inner,inner,inner))
        bridges=box(-27,-2,27,2).union(box(-2,-27,2,27))
        expected=outer.difference(ring.difference(bridges))
        assert expected.symmetric_difference(material).area<.02
        assert material.covers(box(-19,-19,19,19))
        assert len(material.interiors)==4
        assert material.buffer(-.499).geom_type=='Polygon'
        for x,y in ((22,0),(-22,0),(0,22),(0,-22)):
            assert material.covers(Point(x,y))
    socket=section(mesh,1.3)
    assert Polygon(socket.interiors[0]).bounds==pytest.approx((-25.4,-25.4,25.4,25.4))
    actual=side_opening(mesh,27,4.2,3.6)
    assert actual.symmetric_difference(expected_label('BAND',3.6)).area<.04
    assert side_opening(mesh,26.69,4.2,3.6).area<.01
