#!/usr/bin/env python3
"""Validate the exported polygon-only SVG stencil contract (Shapely required).

Width check: open painted geometry with an 0.8 mm disk; close it with the
same disk to test gaps. Components/holes must survive, lost/gained area must
be <= 0.25 mm² and boundary displacement <= 0.12 mm. These small allowances
cover polygon approximation of round corners, not usable narrow features.
This is a morphological screening test, not a proof of local width at every
point on every curve. Visual review and a physical paint trial remain useful.
"""
from pathlib import Path
import math
import re
import string
import sys
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon, GeometryCollection

ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'
NUMBER = r'[-+]?(?:\d*\.\d+|\d+\.?\d*)(?:[eE][-+]?\d+)?'
TOKEN = re.compile(r'[MLZ]|' + NUMBER)


def polygons(g):
    if g.geom_type == 'Polygon':
        return [g]
    if g.geom_type == 'MultiPolygon':
        return list(g.geoms)
    return []


def hole_count(g):
    return sum(len(p.interiors) for p in polygons(g))


def load_art(path):
    root = ET.parse(path).getroot()
    assert root.tag == NS+'svg', 'root must be SVG'
    assert root.get('viewBox') == '0 0 40 40', 'viewBox must be exactly 0 0 40 40'
    assert root.get('width') == root.get('height') == '40mm', 'physical size must be 40mm'
    assert len(root.findall(NS+'path')) >= 1, 'missing filled path'
    geom = GeometryCollection()
    for node in root.iter():
        assert node.tag in {NS+'svg', NS+'title', NS+'path'}, 'only paths/title allowed'
        assert set(node.attrib) <= {'width','height','viewBox','fill','fill-rule','d'}, 'unsupported attributes'
        if node.tag != NS+'path':
            continue
        assert node.get('fill') in {'#000000','black','#000'}, 'must be filled solid black'
        assert node.get('fill-rule') == 'evenodd', 'explicit evenodd required'
        d = node.get('d', '')
        assert re.sub(r'[\s,]', '', TOKEN.sub('', d)) == '', 'unsupported path command'
        tokens = TOKEN.findall(d)
        rings = []
        cursor = 0
        while cursor < len(tokens):
            assert tokens[cursor] == 'M', 'subpath must start with M'
            cursor += 1
            points = []
            while cursor < len(tokens) and tokens[cursor] != 'Z':
                if tokens[cursor] == 'L':
                    cursor += 1
                assert cursor+1 < len(tokens), 'incomplete point'
                x,y = float(tokens[cursor]),float(tokens[cursor+1])
                assert math.isfinite(x) and math.isfinite(y), 'nonfinite coordinate'
                points.append((x,y))
                cursor += 2
            assert cursor < len(tokens) and tokens[cursor] == 'Z', 'open path'
            assert len(points) >= 3, 'degenerate subpath'
            cursor += 1
            ring = Polygon(points)
            assert ring.is_valid and ring.area > 0, 'invalid ring'
            rings.append(ring)
        part = GeometryCollection()
        for ring in rings:
            part = part.symmetric_difference(ring)
        geom = geom.union(part)
    assert geom.is_valid and not geom.is_empty and polygons(geom), 'invalid geometry'
    return geom


def check(path):
    g = load_art(path)
    x0,y0,x1,y1 = g.bounds
    assert x0 >= .85 and y0 >= .85 and x1 <= 39.15 and y1 <= 39.15, 'outside safe bounds'
    assert abs((x0+x1)/2-20) < .01 and abs((y0+y1)/2-20) < .01, 'not centered'
    assert 36.5 <= max(x1-x0,y1-y0) <= 38.1, 'longer side must be approximately 38mm'
    assert 1 <= len(polygons(g)) <= 6, 'must have 1..6 painted islands'
    opened = g.buffer(-.8, quad_segs=24).buffer(.8, quad_segs=24)
    closed = g.buffer(.8, quad_segs=24).buffer(-.8, quad_segs=24)
    assert len(polygons(opened)) == len(polygons(g)), 'paint region disappears/splits at 1.6mm'
    assert hole_count(closed) == hole_count(g), 'gap disappears/merges at 1.6mm'
    assert len(polygons(closed)) == len(polygons(g)), 'separate painted regions closer than 1.6mm'
    for name, candidate, area in [('paint',opened,g.difference(opened).area),
                                  ('gap',closed,closed.difference(g).area)]:
        assert area <= .25, f'{name} narrower than 1.6mm: buffer difference {area:.3f}mm²'
        distance = g.boundary.hausdorff_distance(candidate.boundary)
        assert distance <= .12, f'{name} narrow tip/notch: buffer displacement {distance:.3f}mm'
    return g


def main():
    errors = []
    files = []
    for category in ('animals','food'):
        expected = {f'{c}.svg' for c in string.ascii_uppercase}
        actual = {p.name for p in (ROOT/category).glob('*.svg')}
        if actual != expected:
            errors.append(f'{category}: missing {sorted(expected-actual)}, unexpected {sorted(actual-expected)}')
        files.extend(sorted((ROOT/category).glob('*.svg')))
    islands = holes = 0
    for path in files:
        try:
            g = check(path)
            islands += len(polygons(g))
            holes += hole_count(g)
        except (AssertionError, ValueError, ET.ParseError) as e:
            errors.append(f'{path.relative_to(ROOT)}: {e}')
    sources = ROOT/'SOURCES.md'
    if not sources.exists():
        errors.append('missing SOURCES.md')
    else:
        for path in files:
            if str(path.relative_to(ROOT)) not in sources.read_text():
                errors.append(f'missing source record: {path.relative_to(ROOT)}')
    if not (ROOT/'preview.png').is_file():
        errors.append('missing preview.png')
    if errors:
        print('FAIL: artwork validation')
        for error in errors:
            print('  '+error)
        return 1
    print('PASS: 52 SVGs (26 animals, 26 food).')
    print('PASS: 40mm viewBox, centered ~38mm art, black closed paths; no strokes/transforms.')
    print('PASS: 1.6mm paint/gap buffer checks; 1..6 painted islands per design.')
    print(f'PASS: {islands} painted islands, {holes} interior gaps; all source records and preview present.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
