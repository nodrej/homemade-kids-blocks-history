#!/usr/bin/env python3
"""Check the supplied plate-down orientation of every export; save inspectable logs."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,json
ROOT=Path(__file__).resolve().parent.parent
CHECK=Path.home()/'homelab/agent-skills/fdm-print-design/scripts/printcheck.py'

def check(path):
    result=subprocess.run(['python3',str(CHECK),str(path),'--material','PLA','--current-only','--top','1'],capture_output=True,text=True)
    (ROOT/'out/checks'/f'{path.stem}-orientation.txt').write_text(result.stdout+result.stderr)
    return path.stem,result.returncode

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--only-band',action='store_true');args=parser.parse_args()
    paths=sorted((ROOT/'out/stl').glob('band-*.stl' if args.only_band else '*.stl'))
    results=json.loads((ROOT/'out/checks/orientation-status.json').read_text()) if args.only_band else {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        results.update(pool.map(check,paths))
    (ROOT/'out/checks/orientation-status.json').write_text(json.dumps(results,indent=2))
    print(f'Checked {len(results)} parts; {sum(v!=0 for v in results.values())} tool failures. V3 masks use build-plate supports.')
