"""Regression coverage for shared font sizing, counting grid and fit plate."""
import math
import string
import pytest
from shapely import affinity
from cad import dots, params as p
from cad.geometry import text_outline, raw_text, font_metrics
from cad.fit_test import CLEARANCES, BRIDGE_WIDTHS, collar, bridge_coupon, fit_parts

@pytest.mark.parametrize('chars',[string.ascii_uppercase,string.ascii_lowercase,[str(i) for i in range(1,27)]])
def test_one_scale_and_baseline_per_set(chars):
    scale,up,low,ds,dm=font_metrics()
    if chars[0].isdigit(): scale,mid=ds,dm
    else: mid=low if chars[0].islower() else up
    for c in chars:
        raw=raw_text(c); x0,_,x1,_=raw.bounds
        expected=affinity.scale(affinity.translate(raw,-(x0+x1)/2,-mid),scale,scale,origin=(0,0))
        assert text_outline(c).equals_exact(expected,1e-8)
        assert max(abs(v) for v in text_outline(c).bounds)<=p.DESIGN_MM/2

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
    cols=1 if len(groups)==1 else 2 if len(groups)<=4 else 3
    rows=math.ceil(len(groups)/cols)
    gap=max(p.DOT_GAP_MM,p.MIN_WEB_MM)
    pitch=(d+gap)/math.sqrt(2)
    cell=2*pitch+d+2.5*gap
    cursor=0; group_pts=[]
    for i,count in enumerate(groups):
        row,col=divmod(i,cols)
        cx=(col-(cols-1)/2)*cell; cy=((rows-1)/2-row)*cell
        expected=[(cx+x*pitch,cy+y*pitch) for x,y in dots.PATTERNS[count]]
        for actual,wanted in zip(pts[cursor:cursor+count],expected):
            assert actual==pytest.approx(wanted)
        group_pts.append(expected);cursor+=count
    for i,a in enumerate(group_pts):
        for other in group_pts[i+1:]:
            assert min(math.dist(x,y)-d for x in a for y in other)>=2.5*gap-1e-6
    assert max(abs(v)+d/2 for pt in pts for v in pt)<= (p.DESIGN_MM-2)/2+1e-6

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
    assert p.CLEARANCE_MM==0.35


@pytest.mark.parametrize('chars',['EFHILT','xzvw','nmr'])
def test_flat_height_groups_within_point_three_mm(chars):
    heights=[text_outline(c).bounds[3]-text_outline(c).bounds[1] for c in chars]
    assert max(heights)-min(heights)<=0.3


def test_native_package_matches_current_fit_source():
    import hashlib, json, zipfile
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    report=json.loads((root/'out/checks/native-audit.json').read_text())
    package=root/'orca/fit-test.gcode.3mf'
    assert hashlib.sha256(package.read_bytes()).hexdigest()==report['package_sha256']
    assert hashlib.sha256((root/'out/stl/fit-test.stl').read_bytes()).hexdigest()==report['source_stl_sha256']
    with zipfile.ZipFile(package) as z:
        assert z.testzip() is None
        assert hashlib.md5(z.read('Metadata/plate_1.gcode')).hexdigest()==report['gcode_md5']
        assert (root/'out/preview/fit-plate.png').read_bytes()==z.read('Metadata/plate_1.png')
