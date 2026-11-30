#!/usr/bin/env python3
"""Deterministic editable AD5X plates from unchanged exported STL meshes.

No native printer package is assembled here. Export pilot with Orca GUI only.
"""
import hashlib
import json
import struct
import string
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
NS = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
ET.register_namespace('', NS)
CENTERS = [(x, y) for y in (174, 110, 46) for x in (46, 110, 174)]

def plan():
    result = [('00-band-masks', ['band'] * 9)]
    for kind, labels in [('upper', list(string.ascii_uppercase)), ('lower', list(string.ascii_lowercase)),
                         ('number', [f'{i:02d}' for i in range(1, 27)]), ('dots', [f'{i:02d}' for i in range(1, 27)])]:
        for first in (0, 9, 18):
            group = labels[first:first+9]
            result.append((f'{len(result):02d}-{kind}-{group[0]}-{group[-1]}', [f'{kind}-{v}' for v in group]))
    return [('00a-band-test', ['band'])] + result

def triangles(path):
    data = path.read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    assert len(data) == 84 + 50 * count, 'Expected binary STL'
    return [tuple(struct.unpack_from('<9f', data, 84+50*i+12)) for i in range(count)]

def mesh_element(ident, tris):
    obj = ET.Element(f'{{{NS}}}object', id=str(ident), type='model')
    mesh = ET.SubElement(obj, f'{{{NS}}}mesh')
    vertices = ET.SubElement(mesh, f'{{{NS}}}vertices')
    faces = ET.SubElement(mesh, f'{{{NS}}}triangles')
    index = {}
    for tri in tris:
        ids = []
        for j in (0, 3, 6):
            p = tri[j:j+3]
            if p not in index:
                index[p] = len(index)
                ET.SubElement(vertices, f'{{{NS}}}vertex', dict(zip(('x','y','z'), (f'{v:.9g}' for v in p))))
            ids.append(index[p])
        ET.SubElement(faces, f'{{{NS}}}triangle', dict(zip(('v1','v2','v3'), map(str, ids))))
    return obj

def png(path, objects):
    """Orthographic silhouette of exact arranged STL triangles, viewed from above.

    White = plastic; dark = openings/bed. This is a model preview, no supports.
    """
    w = h = 880
    pixels = bytearray(bytes((33, 43, 54)) * w * h)
    scale = w / 220
    def span(y, a, b, color):
        if 0 <= y < h:
            a, b = max(0, int(a)), min(w, int(b)+1)
            if b > a: pixels[(y*w+a)*3:(y*w+b)*3] = bytes(color)*(b-a)
    for g in range(0, 221, 10):
        x = min(w-1, int(g*scale))
        for y in range(h): span(y, x, x, (48,60,72))
        span(x, 0, w-1, (48,60,72))
    # Reserved AD5X startup purge strip, Y=219.6..220.
    for y in range(4): span(y, 50*scale, 200*scale, (235,160,50))
    for record in objects:
        cx, cy = record['center_mm']
        for tri in triangles(ROOT/'out/stl'/f"{record['id']}.stl"):
            pts = [((tri[j]+cx)*scale, (220-tri[j+1]-cy)*scale) for j in (0,3,6)]
            ymin, ymax = max(0, int(min(p[1] for p in pts))), min(h-1, int(max(p[1] for p in pts)))
            if ymax-ymin < 1: continue
            for y in range(ymin, ymax+1):
                yy = y+0.5
                xs = []
                for a,b in zip(pts, pts[1:]+pts[:1]):
                    if min(a[1],b[1]) <= yy < max(a[1],b[1]):
                        xs.append(a[0]+(yy-a[1])*(b[0]-a[0])/(b[1]-a[1]))
                if len(xs)==2: span(y, min(xs), max(xs), (240,240,230))
    def chunk(tag, data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    raw = b''.join(b'\0'+pixels[y*w*3:(y+1)*w*3] for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))

def main(only=None):
    with zipfile.ZipFile(ROOT/'orca/fit-test.3mf') as z:
        base = {n:z.read(n) for n in z.namelist() if not n.startswith('3D/Objects/') and not n.endswith('.png')}
    # Retain only the model relationship; the fit project's thumbnails do not
    # describe these plates. Native export will produce its own thumbnails.
    base['_rels/.rels'] = b'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
    settings = json.loads((ROOT/'orca/ad5x-fit-settings.json').read_text())
    # Keep the first (white PLA) material only. Tool 0 maps to physical slot 1.
    for k,v in list(settings.items()):
        if isinstance(v,list) and len(v)==3: settings[k] = v[:1]
    settings['printer_settings_id'] = 'Flashforge AD5X 0.4 nozzle - Slot 1'
    settings['print_compatible_printers'] = [settings['printer_settings_id']]
    settings['machine_start_gcode'] = 'T0\n' + settings['machine_start_gcode']
    settings.update({'filament_colour':['#FFFFFF'], 'filament_type':['PLA'],
                     'flush_volumes_matrix':['0'], 'flush_volumes_vector':['140','140'],
                     'filament_map':['1'], 'filament_map_2':['1'], 'filament_nozzle_map':['1'],
                     'filament_self_index':['1'], 'outer_wall_speed':['40'],
                     'brim_type':'no_brim', 'brim_width':'0', 'skirt_loops':'1', 'skirt_distance':'3',
                     'support_type':'normal(auto)', 'support_on_build_plate_only':'1',
                     'support_top_z_distance':'0.16', 'support_interface_top_layers':'3',
                     'support_threshold_angle':'40', 'support_object_xy_distance':'0.1', 'support_style':'grid',
                     'support_interface_spacing':'0', 'support_base_pattern':'rectilinear-grid',
                     'support_base_pattern_spacing':'1.2', 'support_expansion':'1.5'})
    for k in ('name','type','from'): settings.pop(k,None)
    all_records = []
    previous = {r['name']: r for r in json.loads((ROOT/'plates/manifest.json').read_text())} if only else {}
    for name, ids in plan():
        if only and name != only:
            all_records.append(previous[name])
            continue
        cfg = dict(settings, enable_support='1' if name.startswith('00') else '0')
        if name.startswith('00'):
            cfg.update(sparse_infill_density='100%', sparse_infill_pattern='rectilinear')
        changed = 'enable_support;outer_wall_speed;brim_type;brim_width;skirt_loops;skirt_distance;support_type;support_on_build_plate_only;support_top_z_distance;support_interface_top_layers;support_threshold_angle;support_object_xy_distance;support_style;support_interface_spacing;support_base_pattern;support_base_pattern_spacing;support_expansion'
        if name.startswith('00'): changed += ';sparse_infill_density;sparse_infill_pattern'
        cfg['different_settings_to_system'] = [changed, 'machine_start_gcode', 'filament_colour']
        model = ET.Element(f'{{{NS}}}model',unit='millimeter')
        ET.SubElement(model,f'{{{NS}}}metadata',name='Application').text='OrcaSlicer-2.5.2'
        resources=ET.SubElement(model,f'{{{NS}}}resources');build=ET.SubElement(model,f'{{{NS}}}build')
        metadata=ET.Element('config');plate=ET.SubElement(metadata,'plate')
        for k,v in [('plater_id','1'),('plater_name',name),('locked','false')]: ET.SubElement(plate,'metadata',key=k,value=v)
        records=[]
        for ident,(part,(x,y)) in enumerate(zip(ids,[(110,110)] if len(ids)==1 else CENTERS),1):
            source=ROOT/'out/stl'/f'{part}.stl'; tris=triangles(source)
            resources.append(mesh_element(ident,tris))
            ET.SubElement(build,f'{{{NS}}}item',objectid=str(ident),transform=f'1 0 0 0 1 0 0 0 1 {x} {y} 0',printable='1')
            obj=ET.SubElement(metadata,'object',id=str(ident))
            for k,v in [('name',part),('extruder','1')]: ET.SubElement(obj,'metadata',key=k,value=v)
            sub=ET.SubElement(obj,'part',id=str(ident),subtype='normal_part')
            ET.SubElement(sub,'metadata',key='name',value=part)
            inst=ET.SubElement(plate,'model_instance')
            for k,v in [('object_id',str(ident)),('instance_id','0'),('identify_id',str(ident))]: ET.SubElement(inst,'metadata',key=k,value=v)
            bounds=[[min(t[j+a] for t in tris for j in (0,3,6)) for a in range(3)],
                    [max(t[j+a] for t in tris for j in (0,3,6)) for a in range(3)]]
            records.append({'id':part,'object_id':ident,'center_mm':[x,y],'local_bounds_mm':bounds,
                            'stl_sha256':hashlib.sha256(source.read_bytes()).hexdigest()})
        content=dict(base)
        content['3D/3dmodel.model']=ET.tostring(model,encoding='utf-8',xml_declaration=True)
        content['Metadata/model_settings.config']=ET.tostring(metadata,encoding='utf-8',xml_declaration=True)
        content['Metadata/project_settings.config']=json.dumps(cfg,indent=2).encode()
        # Remove dangling old object/thumbnail relationships; editable core project.
        for n in list(content):
            if n.endswith('.rels') and n!='_rels/.rels': del content[n]
        path=ROOT/'plates'/f'{name}.3mf'
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
            for n,data in content.items(): z.writestr(n,data)
        record={'name':name,'supports':cfg['enable_support']=='1','objects':records}
        all_records.append(record)
        png(ROOT/'out/preview/plates'/f'{name}.png',records)
        print(name, len(ids), flush=True)
    (ROOT/'plates/manifest.json').write_text(json.dumps(all_records,indent=2)+'\n')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--only');args=parser.parse_args()
    main(args.only)
