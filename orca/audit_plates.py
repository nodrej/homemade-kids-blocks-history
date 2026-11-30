#!/usr/bin/env python3
"""Read-only audit of the untouched GUI pilot; never repack a native archive."""
import hashlib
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

def audit():
    path=ROOT/'plates/00-band-masks.gcode.3mf'
    plate=json.loads((ROOT/'plates/manifest.json').read_text())[0]
    project=ROOT/'plates/00-band-masks.3mf'
    summary=json.loads((ROOT/'out/checks/plates/summary.json').read_text())[0]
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
        assert len(objects)==9 and all(o.attrib.get('skipped')=='false' for o in objects)
        assert sum(o.attrib['name'].startswith('band-A') for o in objects)==5
        assert sum(o.attrib['name'].startswith('band-B') for o in objects)==4
        for n in ('Metadata/plate_1.png','Metadata/plate_1_small.png','Metadata/top_1.png','Metadata/pick_1.png','Metadata/plate_no_light_1.png'):
            data=z.read(n);assert data.startswith(b'\x89PNG\r\n\x1a\n') and len(data)>100
        for name in z.namelist():
            if name.endswith('.config'):
                try:settings=json.loads(z.read(name))
                except (ValueError,UnicodeDecodeError): continue
                for k,v in settings.items():
                    if any(t in k.lower() for t in ('print_host','apikey','password','serial_number')):
                        assert not v,f'Connection field {k}'
        cfg=json.loads(z.read('Metadata/project_settings.config'))
        assert cfg['curr_bed_type']=='Textured PEI Plate'
        assert cfg['printer_model']=='Flashforge AD5X'
        assert cfg['support_on_build_plate_only']=='1' and cfg['enable_support']=='1'
        assert cfg['support_top_z_distance']=='0.16' and cfg['support_interface_top_layers']=='3'
        cli=(ROOT/'out/checks/plates/00-band-masks/plate_1.gcode').read_text()
        assert motion(text)==motion(cli),'Native geometry/motion differs from checked current STL slice'
        regions,bounds,_=paths(text,plate['objects'])
        for region in regions.values():
            assert region['Support interface']['z_max']<=9.81
            assert region['Bridge']['z_max']<=2.93
        report={'package_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'gcode_md5':md5,
                'seconds':int(meta['prediction']),'grams':float(meta['weight']),
                'printer_model_id':meta['printer_model_id'],'tools':[0],'material':'PLA','color':'#FFFFFF',
                'physical_slot_intended':1,'physical_slot_verified':False,'printer_import_tested':False,
                'native_motion_matches_current_checked_stls':True,'extrusion_bounds_mm':bounds,
                'extrusion_percent':metrics(text),'per_object_special_paths':regions}
        (ROOT/'out/preview/plates/00-band-masks-native.png').write_bytes(z.read('Metadata/plate_1.png'))
        (ROOT/'out/checks/plates/native-audit.json').write_text(json.dumps(report,indent=2)+'\n')
        return report

if __name__=='__main__':
    r=audit(); print(f"Native pilot audit passed: {r['seconds']} seconds, {r['grams']} g, AD5X / white PLA / T0 -> intended slot 1")
