"""Independent sections verify v3 mask lines, arms, clearances and engraving."""
import json
import pytest
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from test_designs import ROOT
from test_labels import expected_label, side_opening


def section(mesh, z):
    contours = mesh.section(plane_origin=(0,0,z), plane_normal=(0,0,1))
    shape = Polygon()
    for loop in contours.discrete:
        shape = shape.symmetric_difference(Polygon(loop[:,:2]).buffer(0))
    return shape


def legs(offsets, inner, outer):
    shapes=[]
    for along in offsets:
        for sign in (-1,1):
            a,b=sorted((sign*inner,sign*outer))
            shapes += [box(a,along-1.5,b,along+1.5),box(along-1.5,a,along+1.5,b)]
    return unary_union(shapes)


@pytest.mark.parametrize('variant,offsets,count', [('A',[-16,0,16],12),('B',[-8,8],8)])
def test_exported_band_sections(variant,offsets,count):
    mesh=trimesh.load_mesh(ROOT/'out/stl'/f'band-{variant}.stl')
    assert mesh.is_watertight and len(mesh.split())==1
    assert mesh.bounds[:,2]==pytest.approx([0,19.08])
    # Undo the supplied print transform to inspect wood-top z=0 coordinates.
    mesh.vertices[:,2]=4-mesh.vertices[:,2]
    plug=box(-19.52,-19.52,19.52,19.52)
    leg=legs(offsets,25.6,28.0)
    for z in (.001,1.0,2.399):
        actual=section(mesh,z)
        assert actual.symmetric_difference(plug.union(leg)).area<.01
        assert len(actual.geoms)==count+1
    assert section(mesh,-.001).symmetric_difference(leg).area<.01
    assert section(mesh,-5.079).symmetric_difference(leg).area<.01
    skirt=box(-26.9,-26.9,26.9,26.9).difference(box(-25.3,-25.3,25.3,25.3))
    for z in (-5.081,-6,-15.079):
        assert section(mesh,z).symmetric_difference(skirt).area<.01
    roof=legs(offsets,19.32,28)
    assert section(mesh,2.401).symmetric_difference(plug.union(roof)).area<.01
    assert section(mesh,3.999).symmetric_difference(plug.union(roof)).area<.01


def test_variants_expose_each_others_arm_shadows():
    a=trimesh.load_mesh(ROOT/'out/stl/band-A.stl')
    b=trimesh.load_mesh(ROOT/'out/stl/band-B.stl')
    white=box(-19.52,-19.52,19.52,19.52)
    assert section(a,.1).difference(white).intersection(section(b,.1).difference(white)).area<.01


@pytest.mark.parametrize('variant',['A','B'])
def test_skirt_labels_and_remaining_wall(variant):
    mesh=trimesh.load_mesh(ROOT/'out/stl'/f'band-{variant}.stl')
    actual=side_opening(mesh,26.9,14.08,3.6)
    assert actual.symmetric_difference(expected_label('BAND '+variant,3.6)).area<.04
    # At 0.61 mm below the outer surface the label is gone: >=1 mm wall remains.
    assert side_opening(mesh,26.59,14.08,3.6).area<.01


def test_two_orientation_real_slice_comparison():
    records=json.loads((ROOT/'out/checks/band-v3/comparison.json').read_text())
    assert {(r['variant'],r['orientation']) for r in records}=={(v,o) for v in 'AB' for o in ('upside-down','right-side-up')}
    for r in records:
        shares=r['extrusion_percent']
        assert r['seconds']>0 and r['grams']>0
        assert shares['Support']>0 and shares['Support interface']>0
        if r['orientation']=='upside-down':
            assert not shares.get('Bridge',0)


def test_native_support_contact_heights():
    import sys
    import zipfile
    sys.path.insert(0,str(ROOT/'orca'))
    from audit_plates import support_contacts
    objects=json.loads((ROOT/'plates/manifest.json').read_text())[0]['objects']
    with zipfile.ZipFile(ROOT/'plates/00-band-masks.gcode.3mf') as archive:
        text=archive.read('Metadata/plate_1.gcode').decode()
    report=support_contacts(text,objects)
    assert report['all_support_bases_on_bed']
    assert report['support_max_z_mm']<report['skirt_starts_z_mm']
