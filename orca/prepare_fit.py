#!/usr/bin/env python3
"""Create an EDITABLE AD5X project, never a hand-built printer package.

Settings are sanitized stock PLA/AD5X values. Finish with Orca GUI Export plate
sliced file; the native export must remain untouched for the stock printer.
"""
import os,subprocess,json,zipfile
from pathlib import Path
import os as _os
FDM_TOOLS = Path(_os.environ.get('FDM_TOOLS', Path(__file__).resolve().parent.parent/'.fdm-tools'))
ORCA = _os.environ.get('ORCA_SLICER', 'orca-slicer')

ROOT=Path(__file__).resolve().parent.parent

def main():
    env=dict(os.environ); env.pop('APPDIR',None)
    cmd=[ORCA,'--load-settings',str(ROOT/'orca/ad5x-fit-settings.json'),
         '--export-3mf',str(ROOT/'orca/fit-test.3mf'),str(ROOT/'out/stl/fit-test.stl')]
    result=subprocess.run(cmd,env=env,capture_output=True,text=True)
    (ROOT/'out/checks/fit-assemble.log').write_text(result.stdout+result.stderr)
    if result.returncode: raise SystemExit(result.returncode)
    # A combined CLI machine preset omits some filament values on export.
    # Patch the EDITABLE project with the complete, sanitized configuration.
    project=ROOT/'orca/fit-test.3mf'
    settings=json.loads((ROOT/'orca/ad5x-fit-settings.json').read_text())
    with zipfile.ZipFile(project) as z:
        contents={n:z.read(n) for n in z.namelist()}
    config=json.loads(contents['Metadata/project_settings.config'])
    config.update(settings)
    config.pop('name',None);config.pop('type',None);config.pop('from',None)
    contents['Metadata/project_settings.config']=json.dumps(config,indent=2).encode()
    with zipfile.ZipFile(project,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in contents.items():z.writestr(name,data)
    print('Editable project: orca/fit-test.3mf. GUI slicing/export still required.')

if __name__=='__main__':main()
