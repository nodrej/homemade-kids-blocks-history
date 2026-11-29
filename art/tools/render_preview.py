#!/usr/bin/env python3
"""Render actual SVGs to a labelled contact sheet using installed rsvg-convert.

Python imports are standard library only. Requires the system librsvg CLI;
does not install anything, access the network, or execute downloaded code.
"""
from pathlib import Path
import html
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = '{http://www.w3.org/2000/svg}'


def main():
    converter = shutil.which('rsvg-convert')
    if not converter:
        raise SystemExit('rsvg-convert is required (provided by system librsvg).')
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1960" viewBox="0 0 1600 1960">',
           '<rect width="1600" height="1960" fill="white"/>',
           '<g fill="black" font-family="DejaVu Sans,sans-serif">',
           '<text x="30" y="40" font-size="27" font-weight="bold">Alphabet block stencil art</text>',
           '<text x="30" y="68" font-size="16">Original silhouettes • black = painted area • white = unpainted gap • 40 × 40 mm SVGs</text>']
    for block, category in enumerate(('animals','food')):
        top = 100 + block*920
        out.append(f'<text x="30" y="{top}" font-size="24" font-weight="bold">{category.upper()}</text>')
        for i,path in enumerate(sorted((ROOT/category).glob('*.svg'))):
            x = 30+(i%7)*222
            y = top+18+(i//7)*213
            root = ET.parse(path).getroot()
            title = root.find(NS+'title').text
            word = re.sub(r'^[A-Z]: ', '', title)
            out.append(f'<rect x="{x}" y="{y}" width="208" height="202" fill="white" stroke="#dddddd"/>')
            out.append(f'<svg x="{x+18}" y="{y+6}" width="172" height="172" viewBox="0 0 40 40">')
            for node in root.findall(NS+'path'):
                out.append(ET.tostring(node,encoding='unicode'))
            out.append('</svg>')
            out.append(f'<text x="{x+104}" y="{y+191}" text-anchor="middle" font-size="14">'
                       f'<tspan font-weight="bold">{path.stem}</tspan>  {html.escape(word)}</text>')
    out.append('</g></svg>')
    subprocess.run([converter,'--format=png','--output',str(ROOT/'preview.png')],
                   input='\n'.join(out).encode(),check=True)
    print('Rendered art/preview.png (1600 × 1960).')


if __name__ == '__main__':
    main()
