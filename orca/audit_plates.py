#!/usr/bin/env python3
"""Audit untouched native GUI packages; never repack a native archive."""
import hashlib
from collections import Counter
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'orca'))
from check_plates import paths, metrics

def motion(text):
    # Explicit physical commands, independent of timestamps, comments, thumbnail
    # encodings and the GUI's object labels. Bind GUI slice to checked STL paths.
    return [l.split(';',1)[0].strip() for l in text.splitlines()
            if re.match(r'^(?:G(?:0|1|2|3|90|91|92)|M(?:82|83)|T\d+)(?:\s|$)',l)]


def audit(name='00-band-masks'):
    path=ROOT/'plates'/f'{name}.gcode.3mf'
    plate=next(p for p in json.loads((ROOT/'plates/manifest.json').read_text()) if p['name']==name)
    project=ROOT/'plates'/f'{name}.3mf'
    summary=next(p for p in json.loads((ROOT/'out/checks/plates/summary.json').read_text()) if p['name']==name)
    assert hashlib.sha256(project.read_bytes()).hexdigest()==summary['source_project_sha256']
    for o in plate['objects']:
        assert hashlib.sha256((ROOT/'out/stl'/f"{o['id']}.stl").read_bytes()).hexdigest()==o['stl_sha256']
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        gc=z.read('Metadata/plate_1.gcode');text=gc.decode()
        md5=z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        assert hashlib.md5(gc).hexdigest()==md5
        info=ET.fromstring(z.read('Metadata/slice_info.config'))
        meta={v.attrib['key']:v.attrib['value'] for v in info.findall('.//plate/metadata')}
        assert meta['printer_model_id']=='Flashforge-AD5X',meta
        filament=info.findall('.//plate/filament');assert len(filament)==1
        assert filament[0].attrib['type']=='PLA' and filament[0].attrib['color']=='#FFFFFF'
        assert meta['filament_maps']=='1'
        assert re.findall(r'^T(\d+)\b',text,re.M)==['0'], 'Require explicit T0 only'
        assert '; thumbnail begin ' in text
        objects=info.findall('.//plate/object')
        assert len(objects)==len(plate['objects']) and all(o.attrib.get('skipped')=='false' for o in objects)
        assert Counter(re.sub(r'_id_\d+_copy_\d+$','',o.attrib['name']) for o in objects)==Counter(o['id'] for o in plate['objects']), 'Object inventory differs from manifest'
        for n in ('Metadata/plate_1.png','Metadata/plate_1_small.png','Metadata/top_1.png','Metadata/pick_1.png','Metadata/plate_no_light_1.png'):
            data=z.read(n);assert data.startswith(b'\x89PNG\r\n\x1a\n') and len(data)>100
        for member in z.namelist():
            if member.endswith('.config'):
                try:settings=json.loads(z.read(member))
                except (ValueError,UnicodeDecodeError): continue
                for k,v in settings.items():
                    if any(t in k.lower() for t in ('print_host','apikey','password','serial_number')):
                        assert not v,f'Connection field {k}'
        cfg=json.loads(z.read('Metadata/project_settings.config'))
        assert cfg['curr_bed_type']=='Textured PEI Plate'
        assert cfg['printer_model']=='Flashforge AD5X'
        assert cfg['enable_support']=='0'
        assert cfg['nozzle_temperature_initial_layer']==['215'] and cfg['nozzle_temperature']==['210']
        assert cfg['textured_plate_temp']==['60']
        for key,value in {'filament_type':'PLA','nozzle_temperature':'210',
                          'nozzle_temperature_initial_layer':'215','textured_plate_temp':'60',
                          'textured_plate_temp_initial_layer':'60','curr_bed_type':'Textured PEI Plate'}.items():
            assert re.search(r'^; '+key+r' = '+re.escape(value)+r'$',text,re.M), (key,value)
        cli=(ROOT/'out/checks/plates'/name/'plate_1.gcode').read_text()
        assert motion(text)==motion(cli),'Native geometry/motion differs from checked current STL slice'
        regions,bounds,_=paths(text,plate['objects'])
        assert not any(metrics(text).get(k,0) for k in ('Bridge','Internal Bridge'))
        assert not any(metrics(text).get(k,0) for k in ('Support','Support interface','Support transition'))
        report={'package_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'gcode_md5':md5,
                'seconds':int(meta['prediction']),'grams':float(meta['weight']),
                'printer_model_id':meta['printer_model_id'],'tools':[0],'material':'PLA','color':'#FFFFFF',
                'physical_slot_intended':1,'physical_slot_verified':False,'printer_import_tested':False,
                'native_motion_matches_current_checked_stls':True,'extrusion_bounds_mm':bounds,
                'extrusion_percent':metrics(text),'per_object_special_paths':regions}
        (ROOT/'out/preview/plates'/f'{name}-native.png').write_bytes(z.read('Metadata/plate_1.png'))
        (ROOT/'out/checks/plates'/f'{name}-native-audit.json').write_text(json.dumps(report,indent=2)+'\n')
        return report

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--only'); args=parser.parse_args()
    for name in ([args.only] if args.only else [p['name'] for p in json.loads((ROOT/'plates/manifest.json').read_text())]):
        r=audit(name); print(f"{name}: native audit passed: {r['seconds']} seconds, {r['grams']} g, AD5X / white PLA / T0 -> intended slot 1")
