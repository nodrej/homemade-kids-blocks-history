#!/usr/bin/env python3
"""Top views of actual native G-code, including the skirt support interface."""
from pathlib import Path
import re
import zipfile
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]

def main():
    with zipfile.ZipFile(ROOT/'plates/00-band-masks.gcode.3mf') as archive:
        text=archive.read('Metadata/plate_1.gcode').decode()
    segments=[];x=y=z=0.;kind='';width=.42
    for line in text.splitlines():
        if line.startswith(';TYPE:'):kind=line[6:].strip()
        if line.startswith(';WIDTH:'):width=float(line[7:])
        if not line.startswith(('G0 ','G1 ')):continue
        v={k:float(n) for k,n in re.findall(r'([XYZE])(-?[\d.]+)',line)}
        nx,ny,nz=v.get('X',x),v.get('Y',y),v.get('Z',z)
        if v.get('E',0)>0 and (x,y)!=(nx,ny) and kind not in ('','Custom'):
            segments.append((kind,x,y,nx,ny,nz,width))
        x,y,z=nx,ny,nz
    image=Image.new('RGB',(1800,990),'#ece8df');draw=ImageDraw.Draw(image)
    for panel in (0,1):
        origin=panel*900+10;scale=4
        draw.rectangle((origin,55,origin+880,935),fill='#212b36')
        draw.text((origin+12,17),'Actual native toolpaths: full height' if panel==0 else 'At Z = 9.0 mm: supports beneath the skirt',fill='#203543',font_size=22)
        # Draw support first so the complete model remains recognizable.
        for support in (True,False):
            for kind,x,y,nx,ny,z,width in segments:
                if kind.startswith('Support')!=support:continue
                if panel==1 and (z>9.001 or z<8.85):continue
                color='#43bf76' if support else '#eeeede'
                draw.line((origin+x*scale,55+(220-y)*scale,origin+nx*scale,55+(220-ny)*scale),fill=color,width=max(1,round(width*scale)))
        draw.text((origin+12,950),'Green = support / interface; cream = mask. T0 -> intended physical slot 1.',fill='#203543',font_size=17)
    image.save(ROOT/'out/preview/plates/00-band-masks-supports.png')
if __name__=='__main__':main()
