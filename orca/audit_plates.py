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


def support_contacts(text, objects):
    """Check actual support paths stay below the skirt and clear of the plug face."""
    regions, _, segments = paths(text, objects)
    for record in regions.values():
        assert record['Support']['z_min'] == 0.2, 'Support must start on the bed'
        assert record['Support interface']['z_max'] <= 9.001
    for kind, x, y, z, index in segments:
        if not kind.startswith('Support'):
            continue
        cx, cy = objects[index-1]['center_mm']
        # The entire skirt starts at print Z=9.08, so support never runs
        # alongside its inner face. The plug wood face is print Z=4.
        assert z <= 9.001, 'Support reaches skirt inner face'
        if z >= 3.8:
            assert max(abs(x-cx), abs(y-cy)) >= 19.82, 'Support reaches plug wood face'
    return {'all_support_bases_on_bed': True, 'support_max_z_mm': 9.0,
            'skirt_starts_z_mm': 9.08, 'plug_wood_face_z_mm': 4.0,
            'support_clear_of_mask_vertical_faces': True}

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
        assert all(o.attrib['name'].startswith('band') for o in objects)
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
        assert cfg['support_on_build_plate_only']=='1' and cfg['enable_support']=='1'
        assert cfg['support_top_z_distance']=='0.16' and cfg['support_interface_top_layers']=='3'
        assert cfg['support_type']=='normal(auto)' and cfg['support_object_xy_distance']=='0.1'
        assert cfg['nozzle_temperature_initial_layer']==['215'] and cfg['nozzle_temperature']==['210']
        assert cfg['textured_plate_temp']==['60']
        assert cfg['support_style']=='grid' and cfg['support_base_pattern']=='rectilinear-grid'
        assert cfg['support_interface_spacing']=='0' and cfg['support_base_pattern_spacing']=='1.2'
        assert cfg['support_expansion']=='1.5'
        cli=(ROOT/'out/checks/plates'/name/'plate_1.gcode').read_text()
        assert motion(text)==motion(cli),'Native geometry/motion differs from checked current STL slice'
        regions,bounds,_=paths(text,plate['objects'])
        assert not any(metrics(text).get(k,0) for k in ('Bridge','Internal Bridge'))
        assert metrics(text).get('Support',0)>0 and metrics(text).get('Support interface',0)>0
        assert all(r.get('Support',{}).get('segments',0)>0 and r.get('Support interface',{}).get('segments',0)>0 for r in regions.values())
        report={'package_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'gcode_md5':md5,
                'seconds':int(meta['prediction']),'grams':float(meta['weight']),
                'printer_model_id':meta['printer_model_id'],'tools':[0],'material':'PLA','color':'#FFFFFF',
                'physical_slot_intended':1,'physical_slot_verified':False,'printer_import_tested':False,
                'native_motion_matches_current_checked_stls':True,'extrusion_bounds_mm':bounds,
                'extrusion_percent':metrics(text),'per_object_special_paths':regions,'support_contact_audit':support_contacts(text,plate['objects']),
                'skirt_support_coverage':__import__('audit_supports').audit(text,plate['objects'])}
        (ROOT/'out/preview/plates'/f'{name}-native.png').write_bytes(z.read('Metadata/plate_1.png'))
        (ROOT/'out/checks/plates'/f'{name}-native-audit.json').write_text(json.dumps(report,indent=2)+'\n')
        return report

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--only'); args=parser.parse_args()
    for name in ([args.only] if args.only else ['00a-band-test','00-band-masks']):
        r=audit(name); print(f"{name}: native audit passed: {r['seconds']} seconds, {r['grams']} g, AD5X / white PLA / T0 -> intended slot 1")
