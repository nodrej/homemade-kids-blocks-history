#!/usr/bin/env python3
"""Slice every STL separately, checking actual tool paths, including supports.

Uses the same AD5X settings as the fit coupon. Band masks get normal supports
from the plate with a 0.16 mm top gap, under the hidden plug/collar surfaces.
CLI outputs here are CHECKS ONLY, never stock-firmware printer packages.
"""
import json,os,subprocess,tempfile,zipfile,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Path.home()/'homelab/agent-skills/fdm-print-design/scripts'))
from slicecheck import line_types

def check(path):
    settings=json.loads((ROOT/'orca/ad5x-fit-settings.json').read_text())
    band=path.stem.startswith('band-')
    settings.update({'enable_support':'1' if band else '0','support_type':'normal(auto)',
                     'support_on_build_plate_only':'1','support_top_z_distance':'0.16',
                     'support_interface_top_layers':'3'})
    with tempfile.TemporaryDirectory(prefix='stencil-slice-') as t:
        t=Path(t); config=t/'settings.json';config.write_text(json.dumps(settings))
        env=dict(os.environ);env.pop('APPDIR',None)
        cmd=['/usr/bin/orca-slicer','--load-settings',str(config),'--slice','0',
             '--outputdir',str(t),'--export-3mf','sliced.3mf',str(path)]
        r=subprocess.run(cmd,capture_output=True,text=True,env=env)
        sliced=t/'sliced.3mf'
        if not sliced.exists():
            return path.stem,{'error':(r.stdout+r.stderr)[-1500:]}
        with zipfile.ZipFile(sliced) as z:
            gc=z.read('Metadata/plate_1.gcode').decode()
            types=line_types(gc)
            total=sum(types.values())
            return path.stem,{'supported':band,'extrusion_percent':{k:round(100*v/total,4) for k,v in types.items()},
                              'slice_info':z.read('Metadata/slice_info.config').decode()}

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=dict(pool.map(check,sorted((ROOT/'out/stl').glob('*.stl'))))
    (ROOT/'out/checks/part-slices.json').write_text(json.dumps(results,indent=2))
    errors={k:v for k,v in results.items() if 'error' in v}
    print(f'Sliced {len(results)} parts. Errors: {len(errors)}')
    if errors:print(json.dumps(errors,indent=2));sys.exit(1)
