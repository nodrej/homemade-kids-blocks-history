import json
from pathlib import Path
import pytest
import trimesh
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from cad import params as p, letters, numbers, dots
from cad.geometry import cap_plan, polygons, measure_plan, make_cap
from cad.fit_test import make_fit
from cad.band_mask import make_band

ROOT=Path(__file__).resolve().parents[1]
DESIGNS=list(letters.designs())+list(numbers.designs())+list(dots.designs())

@pytest.mark.parametrize('id,cuts,bridges',DESIGNS,ids=[x[0] for x in DESIGNS])
def test_cutouts_webs_and_bridges(id,cuts,bridges):
    assert box(-p.DESIGN_MM/2,-p.DESIGN_MM/2,p.DESIGN_MM/2,p.DESIGN_MM/2).covers(cuts)
    material=cap_plan(cuts.buffer(p.BEVEL_MM,join_style="mitre"))
    assert material.geom_type=='Polygon', 'Loose counter'
    # Eroding half the required width must not break any material neck.
    assert len(polygons(material.buffer(-p.MIN_WEB_MM/2+0.001)))==1
    assert measure_plan(cuts)>=p.MIN_WEB_MM-1e-6
    for bridge in bridges:
        # Measure the surviving plastic, with the bevel's loss at both edges.
        plastic = material.intersection(bridge)
        assert not plastic.buffer(-p.BRIDGE_MM/2+0.001).is_empty
        assert cuts.intersection(bridge).area<1e-6

def test_output_counts():
    ids=json.loads((ROOT/'out/manifest.json').read_text())
    for prefix in ('upper','lower','number','dots'):
        assert sum(id.startswith(prefix+'-') for id in ids)==26
    assert 'band' in ids and not any(id.startswith('band-') for id in ids)
    assert 'fit-test' in ids and len(ids)==106
    assert {f.stem for f in (ROOT/'out/stl').glob('*.stl')}==set(ids)

@pytest.mark.parametrize('path',sorted((ROOT/'out/stl').glob('*.stl')),ids=lambda p:p.stem)
def test_exported_mesh_is_one_closed_solid(path):
    mesh=trimesh.load_mesh(path,process=True)
    assert mesh.is_watertight
    assert mesh.is_winding_consistent
    assert mesh.volume>0
    assert len(mesh.split())==(6 if path.stem=='fit-test' else 1)
    assert abs(mesh.bounds[0,2])<1e-5

@pytest.mark.parametrize('id,cuts,bridges',list(dots.designs()),ids=[x[0] for x in dots.designs()])
def test_dot_count(id,cuts,bridges):
    n=int(id.split('-')[1])
    assert len(polygons(cuts))==n
    assert len(cap_plan(cuts).interiors)==n

def test_cap_socket_measured_from_cad():
    cuts=DESIGNS[0][1]
    model=make_cap(cuts)
    # Cross-section through the skirt has exactly one square socket.
    section=model.intersect(__import__('build123d').Plane.XY.offset(p.PLATE_MM+p.SKIRT_MM/2))
    wires=section.wires()
    sizes=sorted([w.bounding_box().size.X for w in wires])
    assert sizes[0]==pytest.approx(p.BLOCK_MM+2*p.CLEARANCE_MM)
    assert sizes[1]==pytest.approx(p.BLOCK_MM+2*p.CLEARANCE_MM+2*p.WALL_MM)

def test_band_masks_and_fit_valid():
    assert make_fit().is_valid and len(make_fit().solids())==6
    for model in (make_band(),):
        assert model.is_valid and len(model.solids())==1
    assert p.ARCH_CLEAR_MM>=2
    assert p.COLLAR_DROP_MM>p.BAND_MM

def test_stencil_font_is_fredoka_semibold():
    from fontTools.ttLib import TTFont
    from cad.geometry import FONT
    assert FONT.name=='Fredoka-SemiBold.ttf'
    font=TTFont(FONT)
    assert 'fvar' not in font, 'use the static 600-weight instance, not the variable font'
    assert font['OS/2'].usWeightClass==600
