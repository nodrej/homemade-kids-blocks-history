#!/usr/bin/env python3
"""Run with ~/.venvs/cad/bin/python build.py. Optional --only ID."""
import argparse,json
from pathlib import Path
import build123d as b
from PIL import Image,ImageDraw,ImageFont
from cad import params as p
from cad import letters,numbers,dots
from cad.geometry import polygons,make_cap,cap_plan,measure_plan
from cad.band_mask import make_band
from cad.fit_test import make_fit, fit_parts

ROOT=Path(__file__).resolve().parent

def preview(id,cuts=None):
    im=Image.new('RGB',(400,430),'#ece8df'); d=ImageDraw.Draw(im)
    scale=6.3
    def xy(coords):
        return [(200+x*scale,200-y*scale) for x,y in coords]
    if cuts is not None:
        for poly in polygons(cap_plan(cuts)):
            d.polygon(xy(poly.exterior.coords),fill='#597f90')
            for ring in poly.interiors:
                d.polygon(xy(ring.coords),fill='#ffffff')
        inner=(p.BLOCK_MM+2*p.CLEARANCE_MM)/2
        d.rectangle([200-inner*scale,200-inner*scale,200+inner*scale,200+inner*scale],outline='#243e4e',width=2)
    elif id=='fit-test':
        # Top projection of actual arranged CAD, including embossed labels.
        scale=2.0
        for part in fit_parts():
            for face in part.faces():
                if face.normal_at().Z < 0.99: continue
                # Face tessellation preserves holes and counter shapes.
                vertices, triangles = face.tessellate(0.05)
                for tri in triangles:
                    d.polygon(xy([(vertices[j].X, vertices[j].Y) for j in tri]),
                              fill='#253d4b' if face.center().Z>4.1 else '#597f90')

    else:
        half=p.BLOCK_MM/2; plug=half-p.BAND_MM; outer=half+p.CLEARANCE_MM+p.WALL_MM
        d.rectangle([200-outer*scale,200-outer*scale,200+outer*scale,200+outer*scale],fill='#597f90')
        v=(half+p.CLEARANCE_MM)*scale
        d.rectangle([200-v,200-v,200+v,200+v],fill='white')
        d.rectangle([200-plug*scale,200-plug*scale,200+plug*scale,200+plug*scale],fill='#597f90')
        offset=(-1 if id.endswith('A') else 1)*p.BLOCK_MM*.18
        for axis in (0,1):
            for sign in (-1,1):
                lo,hi=sorted((sign*(plug-p.BRIDGE_MM),sign*outer))
                pts=[(lo,offset-p.BRIDGE_MM/2),(hi,offset-p.BRIDGE_MM/2),(hi,offset+p.BRIDGE_MM/2),(lo,offset+p.BRIDGE_MM/2)]
                if axis: pts=[(y,x) for x,y in pts]
                d.polygon(xy(pts),fill='#d09a4d')
    font=ImageFont.truetype(str(ROOT/'fonts/Andika-Regular.ttf'),22)
    d.text((200,397),id,fill='#203543',font=font,anchor='mm')
    im.save(ROOT/'out/preview'/f'{id}.png')

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--only'); args=parser.parse_args()
    for folder in ['stl','preview','checks']: (ROOT/'out'/folder).mkdir(parents=True,exist_ok=True)
    manifest={}
    for module in (letters,numbers,dots):
        for id,cuts,bridges in module.designs():
            if args.only and args.only!=id: continue
            label = id.split('-',1)[1]
            if id.startswith('dots-'): label = str(int(label))+' dots'
            model=make_cap(cuts,label)
            assert len(model.solids())==1, id
            assert model.is_valid, id
            b.export_stl(model,ROOT/'out/stl'/f'{id}.stl',tolerance=.025,angular_tolerance=.1)
            preview(id,cuts)
            manifest[id]={'solids':len(model.solids()),'volume_mm3':model.volume,'cut_bounds':cuts.bounds,
                          'cut_components':len(polygons(cuts)),'min_gap_mm':measure_plan(cuts),
                          'bridges':len(bridges),'bridge_mm':p.BRIDGE_MM}
            print(id,flush=True)
    for id,fn in [('band-A',lambda:make_band('A')),('band-B',lambda:make_band('B')),('fit-test',make_fit)]:
        if args.only and args.only!=id: continue
        model=fn(); assert len(model.solids())==(6 if id=='fit-test' else 1),id; assert model.is_valid,id
        b.export_stl(model,ROOT/'out/stl'/f'{id}.stl',tolerance=.025,angular_tolerance=.1)
        preview(id); manifest[id]={'solids':len(model.solids()),'volume_mm3':model.volume}
        print(id,flush=True)
    if not args.only:
        (ROOT/'out/manifest.json').write_text(json.dumps(manifest,indent=2))
        tiles=[Image.open(ROOT/'out/preview'/f'{id}.png').resize((160,172)) for id in manifest]
        cols=9; sheet=Image.new('RGB',(cols*160,((len(tiles)+cols-1)//cols)*172),'#ece8df')
        for i,tile in enumerate(tiles):sheet.paste(tile,((i%cols)*160,(i//cols)*172))
        sheet.save(ROOT/'out/preview/contact-sheet.png')
        dot_sheet=Image.new('RGB',(9*160,3*172),'#ece8df')
        for i in range(26):
            tile=Image.open(ROOT/'out/preview'/f'dots-{i+1:02}.png').resize((160,172))
            dot_sheet.paste(tile,((i%9)*160,(i//9)*172))
        dot_sheet.save(ROOT/'out/preview/dot-contact-sheet.png')
        from orca.prepare_fit import main as prepare_fit
        prepare_fit()

if __name__=='__main__': main()
