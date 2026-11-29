#!/usr/bin/env python3
"""Read-only validation of the untouched native AD5X package."""
import hashlib,importlib.util,json,re,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
SKILL=Path.home()/'homelab/agent-skills/fdm-print-design/scripts/slicecheck.py'
spec=importlib.util.spec_from_file_location('slicecheck',SKILL)
checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)

def main():
    path=ROOT/'orca/fit-test.gcode.3mf'
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        gc=z.read('Metadata/plate_1.gcode')
        expected=z.read('Metadata/plate_1.gcode.md5').decode().strip().lower()
        assert hashlib.md5(gc).hexdigest()==expected, 'Native G-code MD5 mismatch'
        info=z.read('Metadata/slice_info.config').decode()
        assert 'Flashforge-AD5X' in info
        assert re.search(r'type="PLA"',info), 'Native export is not PLA'
        text=gc.decode()
        assert re.search(r'^T0(?:\s|;|$)',text,re.M)
        assert not re.search(r'^T[1-9]\d*\b',text,re.M)
        types=checker.line_types(text)
        assert not any(types.get(k,0)>0 for k in ('Bridge','Overhang wall','Support','Support interface'))
        points=[];cur='';x=y=zpos=0
        for line in text.splitlines():
            if line.startswith(';TYPE:'):cur=line[6:].strip()
            if line.startswith(('G0 ','G1 ')):
                words=dict((k,float(v)) for k,v in re.findall(r'([XYZE])(-?[\d.]+)',line))
                x=words.get('X',x);y=words.get('Y',y);zpos=words.get('Z',zpos)
                if words.get('E',0)>0 and cur not in ('','Custom'):
                    points.append((x,y,zpos))
        assert points, 'No model extrusion'
        bounds=[[min(q[i] for q in points) for i in range(3)],
                [max(q[i] for q in points) for i in range(3)]]
        assert all(0<=q[0]<=220 and 0<=q[1]<=220 and 0<=q[2]<=220 for q in points)
        sys.path.insert(0,str(ROOT))
        from cad import params as p
        expected=p.BLOCK_MM+2*p.CLEARANCE_MM+2*p.WALL_MM
        # Extrusion coordinates run down the center of the 0.42 mm perimeter.
        for i in (0,1):
            assert abs(bounds[1][i]-bounds[0][i]+0.42-expected)<0.1, 'Stale native package: rebuild its GUI export'
        expected_width=p.BLOCK_MM+2*p.CLEARANCE_MM+2*p.WALL_MM
        assert all(abs((bounds[1][i]-bounds[0][i])-expected_width)<1 for i in (0,1))
        for name in ('Metadata/plate_1.png','Metadata/plate_1_small.png'):
            assert name in z.namelist(), name
        # Connection fields are empty, including machine/filament preset data.
        for name in z.namelist():
            if name.endswith('.config'):
                data=z.read(name).decode(errors='ignore')
                try:settings=json.loads(data)
                except json.JSONDecodeError:continue
                for k,v in settings.items():
                    if any(s in k.lower() for s in ('print_host','apikey','password','serial_number')):
                        assert not v, f'Connection field {k} is populated'
        report={'package_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'source_stl_sha256':hashlib.sha256((ROOT/'out/stl/fit-test.stl').read_bytes()).hexdigest(),
                'gcode_md5':expected,'seconds':int(re.search(r'key="prediction" value="(\d+)"',info)[1]),
                'grams':float(re.search(r'key="weight" value="([\d.]+)"',info)[1]),
                'tools':[0],'physical_slot_intended':1,'physical_slot_verified':False,
                'model_extrusion_bounds_mm':bounds,'line_extrusion_mm':types,'printer_import_tested':False}
        (ROOT/'out/checks/native-audit.json').write_text(json.dumps(report,indent=2))
        # Extracting a separate preview leaves the native ZIP unchanged.
        (ROOT/'out/preview/fit-plate.png').write_bytes(z.read('Metadata/plate_1.png'))
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
