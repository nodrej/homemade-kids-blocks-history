"""Verify the actual editable meshes, production inventory, and native pilot."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NS = {'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
MANIFEST = json.loads((ROOT/'plates/manifest.json').read_text())

def expected_inventory():
    result=[('00-band-masks',Counter({'band':9}))]
    for kind,labels in [('upper','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),('lower','abcdefghijklmnopqrstuvwxyz'),
                        ('number',[f'{i:02d}' for i in range(1,27)]),('dots',[f'{i:02d}' for i in range(1,27)])]:
        for start in (0,9,18):
            group=labels[start:start+9]
            result.append((f'{len(result):02d}-{kind}-{group[0]}-{group[-1]}',Counter(f'{kind}-{x}' for x in group)))
    return [('00a-band-test',Counter({'band':1}))]+result

def read_project(plate):
    with zipfile.ZipFile(ROOT/'plates'/f"{plate['name']}.3mf") as z:
        return ET.fromstring(z.read('3D/3dmodel.model')),ET.fromstring(z.read('Metadata/model_settings.config')),json.loads(z.read('Metadata/project_settings.config'))

def test_inventory_order_and_cap_uniqueness():
    expected=expected_inventory()
    assert len(MANIFEST)==14
    assert [p['name'] for p in MANIFEST]==[n for n,_ in expected]
    actual=[]
    for p,(name,counts) in zip(MANIFEST,expected):
        _,metadata,_=read_project(p)
        names=[o.find("metadata[@key='name']").attrib['value'] for o in metadata.findall('object')]
        assert Counter(names)==counts
        assert names==[o['id'] for o in p['objects']]
        if not name.startswith('00'):
            assert names==list(counts)
            actual.extend(names)
    assert len(actual)==104 and len(set(actual))==104
    assert {p.stem for p in (ROOT/'plates').glob('*.3mf') if not p.name.endswith('.gcode.3mf')}=={n for n,_ in expected}

def test_exported_meshes_are_unchanged_with_plate_down_orientation():
    for plate in MANIFEST:
        model,_,_=read_project(plate)
        objects={int(o.attrib['id']):o for o in model.findall('m:resources/m:object',NS)}
        items=model.findall('m:build/m:item',NS)
        assert len(items)==len(plate['objects'])
        for record,item in zip(plate['objects'],items):
            transform=list(map(float,item.attrib['transform'].split()))
            assert transform[:9]==[1,0,0,0,1,0,0,0,1]
            assert transform[9:]==record['center_mm']+[0]
            obj=objects[int(item.attrib['objectid'])]
            vertices=[tuple(float(v.attrib[k]) for k in 'xyz') for v in obj.findall('m:mesh/m:vertices/m:vertex',NS)]
            faces=obj.findall('m:mesh/m:triangles/m:triangle',NS)
            data=(ROOT/'out/stl'/f"{record['id']}.stl").read_bytes()
            assert hashlib.sha256(data).hexdigest()==record['stl_sha256']
            count=struct.unpack_from('<I',data,80)[0]
            assert len(faces)==count
            for i,face in enumerate(faces):
                original=struct.unpack_from('<9f',data,84+i*50+12)
                points=sum((vertices[int(face.attrib[k])] for k in ('v1','v2','v3')),())
                assert all(abs(a-b)<1e-6 for a,b in zip(original,points))
            assert abs(min(p[2] for p in vertices))<1e-6

def test_bed_clearance_and_nonoverlap_including_adhesion_margin():
    for plate in MANIFEST:
        model,_,cfg=read_project(plate)
        bounds=[]
        objects={int(o.attrib['id']):o for o in model.findall('m:resources/m:object',NS)}
        assert cfg['brim_type']=='no_brim' and cfg['skirt_loops']=='1'
        for item in model.findall('m:build/m:item',NS):
            t=list(map(float,item.attrib['transform'].split()))
            vertices=objects[int(item.attrib['objectid'])].findall('m:mesh/m:vertices/m:vertex',NS)
            xs=[float(v.attrib['x'])+t[9] for v in vertices]
            ys=[float(v.attrib['y'])+t[10] for v in vertices]
            # Masks have 6.4 mm between boxes. The single global skirt is
            # audited by extrusion width in the native G-code bounds check.
            margin = 3.1 if plate['name'].startswith('00') else 4.5
            b=(min(xs)-margin,min(ys)-margin,max(xs)+margin,max(ys)+margin)
            assert b[0]>0 and b[1]>0 and b[2]<220 and b[3]<219
            bounds.append(b)
        for i,a in enumerate(bounds):
            for b in bounds[i+1:]:
                assert a[2]<b[0] or b[2]<a[0] or a[3]<b[1] or b[3]<a[1]

def test_support_settings_and_actual_slices():
    reports=json.loads((ROOT/'out/checks/plates/summary.json').read_text())
    assert len(reports)==14
    for plate,report in zip(MANIFEST,reports):
        _,metadata,cfg=read_project(plate)
        assert cfg['enable_support']=='0'
        assert plate['supports'] is False
        assert cfg['curr_bed_type']=='Textured PEI Plate'
        assert cfg['filament_type']==['PLA'] and cfg['filament_colour']==['#FFFFFF']
        assert cfg['machine_start_gcode'].splitlines()[0]=='T0'
        assert all(o.find("metadata[@key='extruder']").attrib['value']=='1' for o in metadata.findall('object'))
        assert not metadata.findall(".//metadata[@key='enable_support']")
        assert report['name']==plate['name']
        project=ROOT/'plates'/f"{plate['name']}.3mf"
        assert hashlib.sha256(project.read_bytes()).hexdigest()==report['source_project_sha256']
        assert report['seconds']>0 and report['grams']>0
        if plate['name'].startswith('00'):
            assert cfg['sparse_infill_density']=='100%'
            assert cfg['sparse_infill_pattern']=='rectilinear'
            assert all(not any(v.get(k,{}).get('segments',0) for k in ('Support','Support interface')) for v in report['per_object_special_paths'].values())
        shares=report['extrusion_percent']
        assert not any(shares.get(k,0) for k in ('Bridge','Internal Bridge'))
        if not plate['supports']:
            assert not any(shares.get(k,0) for k in ('Support','Support interface','Support transition'))
        assert shares.get('Overhang wall',0)<0.5
        logs=ROOT/'out/checks/plates'/plate['name']
        for i in range(1,len(plate['objects'])+1):
            text=(logs/f'orientation-{i}.txt').read_text()
            assert '<- as modelled' in text
            assert not re.search(r'^\s*FAIL\b',text,re.M)
        assert 'all recommended settings already match' in (logs/'settings.txt').read_text()
        assert 'slice FAILED' not in (logs/'slicecheck.txt').read_text()

def test_native_packages_and_audit_provenance():
    names = [plate['name'] for plate in MANIFEST]
    assert {p.name for p in (ROOT/'plates').glob('*.gcode.3mf')}=={n+'.gcode.3mf' for n in names}
    for name in names:
        report=json.loads((ROOT/'out/checks/plates'/f'{name}-native-audit.json').read_text())
        path=ROOT/'plates'/f'{name}.gcode.3mf'
        assert hashlib.sha256(path.read_bytes()).hexdigest()==report['package_sha256']
        assert report['native_motion_matches_current_checked_stls'] is True
        assert not any(report['extrusion_percent'].get(k,0) for k in ('Bridge','Internal Bridge'))
        assert not any(report['extrusion_percent'].get(k,0) for k in ('Support','Support interface','Support transition'))
        assert report['printer_model_id']=='Flashforge-AD5X'
        assert report['tools']==[0] and report['physical_slot_intended']==1
        assert report['physical_slot_verified'] is False and report['printer_import_tested'] is False
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
            gc=z.read('Metadata/plate_1.gcode')
            assert hashlib.md5(gc).hexdigest()==z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
            assert set(re.findall(rb'^T(\d+)\b',gc,re.M))=={b'0'}
            for key,value in {'filament_type':'PLA','nozzle_temperature':'210',
                              'nozzle_temperature_initial_layer':'215','textured_plate_temp':'60',
                              'textured_plate_temp_initial_layer':'60','curr_bed_type':'Textured PEI Plate'}.items():
                assert re.search(rb'^; '+key.encode()+rb' = '+re.escape(value.encode())+rb'$',gc,re.M)
            info=ET.fromstring(z.read('Metadata/slice_info.config'))
            objects=info.findall('.//plate/object')
            plate=next(p for p in MANIFEST if p['name']==name)
            assert Counter(re.sub(r'_id_\d+_copy_\d+$','',o.attrib['name']) for o in objects)==Counter(o['id'] for o in plate['objects'])
            assert all(o.attrib['skipped']=='false' for o in objects)
            assert z.read('Metadata/plate_1.png')==(ROOT/'out/preview/plates'/f'{name}-native.png').read_bytes()
    for p in MANIFEST:
        image=ROOT/'out/preview/plates'/f"{p['name']}.png"
        assert image.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
        assert image.stat().st_size>1000


def test_pilot_center_and_band_inventory():
    pilot = next(p for p in MANIFEST if p['name']=='00a-band-test')
    assert len(pilot['objects'])==1
    assert pilot['objects'][0]['id']=='band'
    assert pilot['objects'][0]['center_mm']==[110,110]
