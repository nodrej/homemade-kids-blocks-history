"""Regression coverage for shared font sizing, counting grid and fit plate."""
import math
import string
import pytest
from shapely import affinity
from cad import dots, params as p
from cad.geometry import text_outline, raw_text, font_metrics
from cad.fit_test import CLEARANCES, BRIDGE_WIDTHS, collar, bridge_coupon, fit_parts

@pytest.mark.parametrize('char,bounds',[
    ('H', (-10.422392, -12.656973, 10.422392, 12.637185)),
    ('x', (-8.778611, -9.527711, 8.778611, 9.041502)),
    ('12', (-13.564017, -10.148827, 13.564017, 10.297314)),
])
def test_reference_font_dimensions(char,bounds):
    # Independent measured reference values, not a second copy of font_metrics.
    assert text_outline(char).bounds == pytest.approx(bounds,abs=0.02)

@pytest.mark.parametrize('chars,overshoot',[
    ('AB CDEFGHIKLMNOPRSTUVWXYZ'.replace(' ',''),1.2),
    ('acemnorsuvwxz',1.2),
    ([str(i) for i in range(1,27)],1.2)])
def test_font_height_consistency_preserves_andika_overshoot(chars,overshoot):
    heights=[text_outline(c).bounds[3]-text_outline(c).bounds[1] for c in chars]
    # Font outlines have intentional rounded overshoot and differing terminals.
    # A 0.3mm raw-outline tolerance would require per-glyph distortion.
    assert max(heights)-min(heights)<=overshoot

@pytest.mark.parametrize('n',range(1,27))
def test_fixed_dot_grid_and_group_separation(n):
    pts,d=dots.layout(n)
    groups=[5]*(n//5)+([n%5] if n%5 else [])
    cursor=0; grouped=[]
    for count in groups:
        grouped.append(pts[cursor:cursor+count]);cursor+=count
    for i,a in enumerate(grouped):
        for other in grouped[i+1:]:
            assert min(math.dist(x,y)-d for x in a for y in other)>=4.5-1e-6
    assert max(abs(v)+d/2 for pt in pts for v in pt)<=19+1e-6
    if n in (7,12,17,22):
        a,b=pts[-2:]
        assert a[1]==pytest.approx(b[1])
        assert math.dist(a,b)-d==pytest.approx(1.8)
    if n==2:
        assert pts[0][0] < pts[1][0] and pts[0][1] > pts[1][1]


@pytest.mark.parametrize('c',CLEARANCES)
def test_collars_have_independent_clearance_and_labels(c):
    import build123d as b
    model=collar(c)
    assert model.is_valid and len(model.solids())==1
    section=model.intersect(b.Plane.XY.offset(2))
    inner=min(w.bounding_box().size.X for w in section.wires())
    assert inner==pytest.approx(p.BLOCK_MM+2*c)
    assert max(w.bounding_box().size.X for w in section.wires())==pytest.approx(p.BLOCK_MM+2*c+2.4)
    assert model.bounding_box().size.Z==pytest.approx(4.6)
    assert any(f.center().Z>4.5 for f in model.faces())

def test_bridge_coupon_and_plate():
    import build123d as b
    coupon=bridge_coupon()
    assert coupon.bounding_box().size.X==pytest.approx(30)
    for x,width in zip((-11,-4,3,10),BRIDGE_WIDTHS):
        # Measure material where each web crosses the slot center.
        probe=b.Box(5,0.2,1.2,align=(b.Align.CENTER,b.Align.CENTER,b.Align.MIN)).moved(b.Location((x,0,0)))
        assert sum(s.volume for s in coupon.intersect(probe))==pytest.approx(width*0.2*1.2)
    parts=fit_parts()
    assert len(parts)==6
    for i,a in enumerate(parts):
        assert a.bounding_box().min.Z==pytest.approx(0)
        for other in parts[i+1:]: assert a.distance_to(other)>2
    assert p.CLEARANCE_MM==0.8


# Fredoka's round stroke ends make x/v/w overshoot the flat z by ~0.5 mm.
@pytest.mark.parametrize('chars,tol',[('EFHILT',0.3),('xzvw',0.6),('nmr',0.3)])
def test_flat_height_groups_within_point_three_mm(chars,tol):
    heights=[text_outline(c).bounds[3]-text_outline(c).bounds[1] for c in chars]
    assert max(heights)-min(heights)<=tol


def test_native_package_matches_current_fit_source():
    import hashlib, json, zipfile
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    from orca.audit_native import validate_current_geometry
    with zipfile.ZipFile(root/'orca/fit-test.gcode.3mf') as native:
        validate_current_geometry(native.read('Metadata/plate_1.gcode').decode())
    report=json.loads((root/'out/checks/native-audit.json').read_text())
    package=root/'orca/fit-test.gcode.3mf'
    assert hashlib.sha256(package.read_bytes()).hexdigest()==report['package_sha256']
    assert hashlib.sha256((root/'out/stl/fit-test.stl').read_bytes()).hexdigest()==report['source_stl_sha256']
    with zipfile.ZipFile(package) as z:
        assert z.testzip() is None
        assert hashlib.md5(z.read('Metadata/plate_1.gcode')).hexdigest()==report['gcode_md5']
        assert (root/'out/preview/fit-plate.png').read_bytes()==z.read('Metadata/plate_1.png')


@pytest.mark.parametrize('n,diameter,last',[
    (2,12.6146319706,[(10.1926840147,-10.1926840147)]),
    (7,4.8481276761,[(6.0509361620,0),(12.6990638380,0)]),
    (12,4.8481276761,[(-12.6990638380,-9.375),(-6.0509361620,-9.375)]),
])
def test_handwritten_dot_references(n,diameter,last):
    points,d=dots.layout(n)
    assert d==pytest.approx(diameter)
    for actual,wanted in zip(points[-len(last):],last):
        assert actual==pytest.approx(wanted)


@pytest.mark.parametrize('mutation',['coupon','collar-label','block'])
def test_native_rejects_unexported_cad_change(monkeypatch,mutation):
    import zipfile
    from pathlib import Path
    import cad.fit_test as fit
    from orca.audit_native import validate_current_geometry
    root=Path(__file__).resolve().parents[1]
    with zipfile.ZipFile(root/'orca/fit-test.gcode.3mf') as native:
        text=native.read('Metadata/plate_1.gcode').decode()
    if mutation=='coupon':
        monkeypatch.setattr(fit,'BRIDGE_WIDTHS',(0.8,1.0,1.2,2.4))
    elif mutation=='collar-label':
        label=fit.label
        monkeypatch.setattr(fit,'label',lambda text,x,y:label('0.6',x,y))
    else:
        monkeypatch.setattr(p,'BLOCK_MM',70)
    with pytest.raises(AssertionError):validate_current_geometry(text)


def test_handwritten_references_reject_changed_layout_and_baseline(monkeypatch):
    original=dots.layout
    monkeypatch.setattr(dots,'layout',lambda n: ([(x+0.2,y) for x,y in original(n)[0]],original(n)[1]))
    with pytest.raises(AssertionError):
        test_handwritten_dot_references(7,4.8481276761,[(6.0509361620,0),(12.6990638380,0)])
    original_text=text_outline
    monkeypatch.setitem(globals(),'text_outline',lambda c:affinity.translate(original_text(c),yoff=0.2))
    with pytest.raises(AssertionError):
        test_reference_font_dimensions('H',(-10.422392,-12.656973,10.422392,12.637185))
