#!/usr/bin/env python3
"""Slice every STL separately, checking actual tool paths, including supports.

Uses the same AD5X settings as the fit coupon. All caps print plate-down without supports.
CLI outputs here are CHECKS ONLY, never stock-firmware printer packages.
"""
import json,os,subprocess,tempfile,zipfile,sys
from pathlib import Path
import os as _os
FDM_TOOLS = Path(_os.environ.get('FDM_TOOLS', Path(__file__).resolve().parent.parent/'.fdm-tools'))
ORCA = _os.environ.get('ORCA_SLICER', 'orca-slicer')

from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(FDM_TOOLS))
from slicecheck import line_types

def check(path):
    settings=json.loads((ROOT/'orca/ad5x-fit-settings.json').read_text())
    band=path.stem == 'band'
    settings.update({'enable_support':'0','support_type':'normal(auto)',
                     'support_on_build_plate_only':'1','support_top_z_distance':'0.16',
                     'support_interface_top_layers':'3','support_threshold_angle':'40',
                     'support_object_xy_distance':'0.1','support_style':'grid',
                     'support_interface_spacing':'0','support_base_pattern':'rectilinear-grid',
                     'support_base_pattern_spacing':'1.2','support_expansion':'1.5'})
    if band: settings.update(sparse_infill_density='100%', sparse_infill_pattern='rectilinear')
    with tempfile.TemporaryDirectory(prefix='stencil-slice-') as t:
        t=Path(t); config=t/'settings.json';config.write_text(json.dumps(settings))
        env=dict(os.environ);env.pop('APPDIR',None)
        cmd=[ORCA,'--load-settings',str(config),'--slice','0',
             '--outputdir',str(t),'--export-3mf','sliced.3mf',str(path)]
        r=subprocess.run(cmd,capture_output=True,text=True,env=env)
        sliced=t/'sliced.3mf'
        if not sliced.exists():
            return path.stem,{'error':(r.stdout+r.stderr)[-1500:]}
        with zipfile.ZipFile(sliced) as z:
            gc=z.read('Metadata/plate_1.gcode').decode()
            types=line_types(gc)
            total=sum(types.values())
            return path.stem,{'supported':False,'extrusion_percent':{k:round(100*v/total,4) for k,v in types.items()},
                              'slice_info':z.read('Metadata/slice_info.config').decode()}

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--only-band',action='store_true');args=parser.parse_args()
    paths=sorted((ROOT/'out/stl').glob('band.stl' if args.only_band else '*.stl'))
    results=json.loads((ROOT/'out/checks/part-slices.json').read_text()) if args.only_band else {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        results.update(pool.map(check,paths))
    (ROOT/'out/checks/part-slices.json').write_text(json.dumps(results,indent=2))
    errors={k:v for k,v in results.items() if 'error' in v}
    print(f'Sliced {len(results)} parts. Errors: {len(errors)}')
    if errors:print(json.dumps(errors,indent=2));sys.exit(1)
