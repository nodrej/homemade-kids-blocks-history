#!/usr/bin/env python3
"""Run shared print checks on every mesh and plate; retain real slice evidence."""
import importlib.util
import json
import os
from pathlib import Path
import os as _os
FDM_TOOLS = Path(_os.environ.get('FDM_TOOLS', Path(__file__).resolve().parent.parent/'.fdm-tools'))
ORCA = _os.environ.get('ORCA_SLICER', 'orca-slicer')

import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
ROOT = Path(__file__).resolve().parent.parent
SKILL = FDM_TOOLS
spec = importlib.util.spec_from_file_location('slicecheck', SKILL/'slicecheck.py')
sc = importlib.util.module_from_spec(spec); spec.loader.exec_module(sc)
ENV = dict(os.environ, ORCA_SLICER=ORCA); ENV.pop('APPDIR',None)

def run(args, log):
    r = subprocess.run(args,env=ENV,text=True,capture_output=True,cwd=ROOT)
    log.write_text(r.stdout+r.stderr)
    return r

def metrics(gc):
    types = sc.line_types(gc); total = sum(types.values())
    return {k:round(v/total*100,5) for k,v in types.items()}

def paths(gc, objects):
    """Map each exceptional extrusion segment to its object's XY box and height."""
    output = {str(i):{} for i in range(1,len(objects)+1)}
    x=y=z=0.;cur='';width=.42
    segments=[];allbounds=[ [float('inf')]*3, [float('-inf')]*3 ]
    for line in gc.splitlines():
        if line.startswith(';TYPE:'): cur=line[6:].strip()
        if line.startswith(';WIDTH:'): width=float(line[7:])
        if not line.startswith(('G0 ','G1 ')): continue
        v={k:float(n) for k,n in re.findall(r'([XYZE])(-?[\d.]+)',line)}
        nx,ny,nz=v.get('X',x),v.get('Y',y),v.get('Z',z)
        if v.get('E',0)>0 and (x,y)!=(nx,ny) and cur not in ('','Custom'):
            assert min(x,nx)-width/2>=0 and max(x,nx)+width/2<=220
            assert min(y,ny)-width/2>=0 and max(y,ny)+width/2<=219, 'Extrusion reaches purge strip'
            for p in ((x,y,z),(nx,ny,nz)):
                for a in range(3):
                    allbounds[0][a]=min(allbounds[0][a],p[a]-width/2 if a<2 else p[a])
                    allbounds[1][a]=max(allbounds[1][a],p[a]+width/2 if a<2 else p[a])
            if cur in sc.WATCH:
                hits=[]
                for i,o in enumerate(objects,1):
                    cx,cy=o['center_mm']; lo,hi=o['local_bounds_mm']
                    # Supports can extend slightly outside model bounds.
                    if abs(nx-cx)<32 and abs(ny-cy)<32:
                        hits.append(i)
                assert len(hits)==1, (cur,nx,ny,hits)
                rec=output[str(hits[0])].setdefault(cur,{'segments':0,'z_min':nz,'z_max':nz})
                rec['segments']+=1;rec['z_min']=min(rec['z_min'],nz);rec['z_max']=max(rec['z_max'],nz)
                segments.append((cur,nx,ny,nz,hits[0]))
        x,y,z=nx,ny,nz
    return output,allbounds,segments

def main(only=None):
    manifest=json.loads((ROOT/'plates/manifest.json').read_text());reports=[]
    previous = json.loads((ROOT/'out/checks/plates/summary.json').read_text()) if only else []
    if only: manifest = [p for p in manifest if p['name'] == only]
    for plate in manifest:
        name=plate['name']; project=ROOT/'plates'/f'{name}.3mf'
        folder=ROOT/'out/checks/plates'/name;folder.mkdir(parents=True,exist_ok=True)
        for index,obj in enumerate(plate['objects']):
            r=run([sys.executable,str(SKILL/'printcheck.py'),str(project),'--material','PLA','--current-only','--top','1','--object',str(index+1)],folder/f'orientation-{index+1}.txt')
            # Checker is geometry-only: supported mask overhangs are expected.
            assert r.returncode==0,(name,index,r.stdout)
            assert not re.search(r'^\s*FAIL\b',r.stdout,re.M),(name,index,r.stdout)
        args=[sys.executable,str(SKILL/'printsettings.py'),'--material','PLA','--purpose','fit','--set','outer_wall_speed=40','--set','brim_type=no_brim']
        if name.startswith('00'): args += ['--set','sparse_infill_density=100%','--set','sparse_infill_pattern=rectilinear']
        if plate['supports']: args += ['--supports','--set','support_type=normal(auto)','--set','support_threshold_angle=40']
        r=run(args+['--check',str(project)],folder/'settings.txt')
        assert r.returncode==0,r.stdout
        r=run([sys.executable,str(SKILL/'slicecheck.py'),str(project)],folder/'slicecheck.txt')
        assert r.returncode in (0,1),r.stdout
        assert 'slice FAILED' not in r.stdout,r.stdout
        slicecheck_returncode=r.returncode
        r=run([ORCA,'--slice','0','--outputdir',str(folder),'--export-3mf','check-sliced.3mf',str(project)],folder/'slice.log')
        sliced=folder/'check-sliced.3mf';assert sliced.exists(),r.stdout[-2000:]
        with zipfile.ZipFile(sliced) as z:
            gc=z.read('Metadata/plate_1.gcode').decode()
            info=ET.fromstring(z.read('Metadata/slice_info.config'))
            meta={v.attrib['key']:v.attrib['value'] for v in info.findall('.//plate/metadata')}
            pct=metrics(gc)
            per_object,bounds,segments=paths(gc,plate['objects'])
            if not plate['supports']:
                assert not any(pct.get(k,0) for k in ('Bridge','Internal Bridge','Support','Support interface','Support transition')),pct
                assert pct.get('Overhang wall',0)<.5,pct
            else:
                assert pct.get('Support',0)>0 and pct.get('Support interface',0)>0
            rec={'name':name,'seconds':int(meta['prediction']),'grams':float(meta['weight']),
                 'extrusion_percent':pct,'per_object_special_paths':per_object,'extrusion_bounds_mm':bounds,
                 'slicecheck_returncode':slicecheck_returncode,
                 'source_project_sha256':__import__('hashlib').sha256(project.read_bytes()).hexdigest()}
        (folder/'metrics.json').write_text(json.dumps(rec,indent=2)+'\n')
        # This is checking evidence only, never a deliverable printer package.
        reports.append(rec)
        merged = {r['name']: r for r in previous}
        merged.update({r['name']: r for r in reports})
        (ROOT/'out/checks/plates/summary.json').write_text(json.dumps([merged[p['name']] for p in json.loads((ROOT/'plates/manifest.json').read_text()) if p['name'] in merged],indent=2)+'\n')
        print(name,rec['seconds'],rec['grams'],pct,flush=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--only');args=parser.parse_args()
    main(args.only)
