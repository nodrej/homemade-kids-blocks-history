#!/usr/bin/env python3
"""Reproducible two-orientation mask comparison using the shared FDM tools."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
import build123d as b
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from cad.band_mask import make_band
from build_plates import mesh_element, triangles, NS
from check_plates import metrics
SKILL=Path.home()/'homelab/agent-skills/fdm-print-design/scripts'
ENV=dict(os.environ,ORCA_SLICER='/usr/bin/orca-slicer');ENV.pop('APPDIR',None)

def main():
    folder=ROOT/'out/checks/band-v3';folder.mkdir(exist_ok=True,parents=True)
    result=[]
    for orientation in ('upside-down','right-side-up'):
        for variant in ('A','B'):
            stem=f'{variant}-{orientation}'
            stl=folder/(stem+'.stl');b.export_stl(make_band(variant,orientation),stl,tolerance=.025,angular_tolerance=.1)
            with zipfile.ZipFile(ROOT/'plates/00-band-masks.3mf') as z:
                data={n:z.read(n) for n in z.namelist()}
            model=ET.Element(f'{{{NS}}}model',unit='millimeter')
            resources=ET.SubElement(model,f'{{{NS}}}resources');resources.append(mesh_element(1,triangles(stl)))
            build=ET.SubElement(model,f'{{{NS}}}build');ET.SubElement(build,f'{{{NS}}}item',objectid='1',transform='1 0 0 0 1 0 0 0 1 110 110 0')
            data['3D/3dmodel.model']=ET.tostring(model)
            cfg=ET.fromstring(data['Metadata/model_settings.config'])
            for obj in cfg.findall('object')[1:]:cfg.remove(obj)
            plate=cfg.find('plate')
            for inst in plate.findall('model_instance')[1:]:plate.remove(inst)
            data['Metadata/model_settings.config']=ET.tostring(cfg)
            project=folder/(stem+'.3mf')
            with zipfile.ZipFile(project,'w',zipfile.ZIP_DEFLATED) as z:
                for n,v in data.items():z.writestr(n,v)
            for tool,args in [('printcheck',['--material','PLA','--current-only','--top','1']),('slicecheck',[])]:
                r=subprocess.run([sys.executable,str(SKILL/(tool+'.py')),str(project),*args],env=ENV,capture_output=True,text=True)
                (folder/(stem+'-'+tool+'.txt')).write_text(r.stdout+r.stderr)
                assert 'slice FAILED' not in r.stdout,r.stdout
            dest=ROOT/'out/checks/tmp/band-v3'/stem;dest.mkdir(exist_ok=True,parents=True)
            r=subprocess.run(['/usr/bin/orca-slicer','--slice','0','--outputdir',str(dest),'--export-3mf','sliced.3mf',str(project)],env=ENV,capture_output=True,text=True)
            (folder/(stem+'-slice.log')).write_text(r.stdout+r.stderr)
            with zipfile.ZipFile(dest/'sliced.3mf') as z:
                gc=z.read('Metadata/plate_1.gcode').decode()
                info=ET.fromstring(z.read('Metadata/slice_info.config'))
                meta={v.attrib['key']:v.attrib['value'] for v in info.findall('.//plate/metadata')}
                pct=metrics(gc)
                assert pct.get('Support',0)>0 and pct.get('Support interface',0)>0
                result.append(dict(variant=variant,orientation=orientation,seconds=int(meta['prediction']),grams=float(meta['weight']),extrusion_percent=pct,project_sha256=hashlib.sha256(project.read_bytes()).hexdigest()))
            print(result[-1],flush=True)
    (folder/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
