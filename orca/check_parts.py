#!/usr/bin/env python3
"""Run the skill's orientation checker on every export; save inspectable logs."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,json
ROOT=Path(__file__).resolve().parent.parent
CHECK=Path.home()/'homelab/agent-skills/fdm-print-design/scripts/printcheck.py'

def check(path):
    result=subprocess.run(['python3',str(CHECK),str(path),'--material','PLA','--top','1'],capture_output=True,text=True)
    (ROOT/'out/checks'/f'{path.stem}-orientation.txt').write_text(result.stdout+result.stderr)
    return path.stem,result.returncode

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=dict(pool.map(check,sorted((ROOT/'out/stl').glob('*.stl'))))
    (ROOT/'out/checks/orientation-status.json').write_text(json.dumps(results,indent=2))
    print(f'Checked {len(results)} parts; {sum(v!=0 for v in results.values())} tool failures. Review band warnings: supports required.')
