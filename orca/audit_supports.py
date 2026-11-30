"""Measure skirt support coverage from actual extrusion segments (stdlib only)."""
import math
import re


def segments(text):
    x = y = z = 0.0
    kind, width = '', .42
    result = []
    for line in text.splitlines():
        if line.startswith(';TYPE:'): kind = line[6:].strip()
        if line.startswith(';WIDTH:'): width = float(line[7:])
        if not line.startswith(('G0 ', 'G1 ')): continue
        v = {k: float(n) for k,n in re.findall(r'([XYZE])(-?[\d.]+)', line)}
        nx, ny, nz = v.get('X',x), v.get('Y',y), v.get('Z',z)
        if v.get('E',0)>0 and (x,y)!=(nx,ny) and kind not in ('','Custom'):
            result.append((kind,x,y,nx,ny,nz,width,v['E']))
        x,y,z = nx,ny,nz
    return result


def distance(x,y,s):
    _,ax,ay,bx,by,_,width,_ = s
    dx,dy = bx-ax,by-ay
    t = max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
    return max(0,math.hypot(x-ax-t*dx,y-ay-t*dy)-width/2)


def audit(text, objects):
    all_segments = segments(text)
    result = {}
    for i,obj in enumerate(objects,1):
        cx,cy = obj['center_mm']
        ss = [(k,x-cx,y-cy,u-cx,v-cy,z,w,e) for k,x,y,u,v,z,w,e in all_segments
              if max(abs(x-cx),abs(y-cy),abs(u-cx),abs(v-cy))<32]
        interface = [s for s in ss if s[0]=='Support interface']
        levels = sorted({s[5] for s in interface})
        assert len(levels)>=3, 'Missing interface layers'
        top = max(levels)
        interface = [s for s in interface if abs(s[5]-top)<.001]
        bearing = interface + [s for s in ss if not s[0].startswith('Support') and abs(s[5]-top)<.081]
        base = [s for s in ss if abs(s[5]-.2)<.001]
        side_gaps,footprint_gaps,base_widths = {},[],[]
        interface_edge_gaps=[]
        # Every 0.5 mm along all four inner edges, including the corners.
        alongs = [-25.3+j*50.6/102 for j in range(103)]
        for axis in (0,1):
            for sign in (-1,1):
                gaps=[]
                for along in alongs:
                    for radial in (25.3,25.7,26.1,26.5,26.9):
                        x,y = (sign*radial,along) if axis==0 else (along,sign*radial)
                        gap=min(distance(x,y,s) for s in bearing)
                        footprint_gaps.append(gap)
                        if radial==25.3:
                            gaps.append(gap)
                            if abs(along)>=2:interface_edge_gaps.append(min(distance(x,y,s) for s in interface))
                side_gaps[f'{"XY"[axis]}{sign:+}'] = max(gaps)
                # Radial support material extent at regular cross-sections of each side.
                for along in (-24,-16,-8,0,8,16,24):
                    values=[]
                    for j in range(101):
                        radial=23+j*.07
                        x,y=(sign*radial,along) if axis==0 else (along,sign*radial)
                        if min(distance(x,y,s) for s in base)<.05:values.append(radial)
                    base_widths.append(max(values)-min(values))
        first = [s for s in ss if not s[0].startswith('Support') and
                 9.08<=s[5]<=9.5 and max(abs(s[1]),abs(s[2]),abs(s[3]),abs(s[4]))>=25.2]
        exceptional = [s for s in first if s[0] in ('Bridge','Internal Bridge','Overhang wall')]
        rec = {'interface_top_z_mm':top,'interface_layer_z_mm':levels,'bearing_includes_four_existing_legs':True,'inner_edge_max_uncovered_distance_mm':side_gaps,
               'whole_skirt_max_uncovered_distance_mm':max(footprint_gaps),
               'interface_only_max_inner_edge_gap_away_from_legs_mm':max(interface_edge_gaps),
               'min_support_and_model_base_radial_width_mm':min(base_widths),
               'skirt_first_layers_z_mm':sorted({s[5] for s in first}),
               'first_layers_bridge_segments':sum(s[0] in ('Bridge','Internal Bridge') for s in exceptional),
               'first_layers_overhang_wall_segments':sum(s[0]=='Overhang wall' for s in exceptional),
               'first_layers_overhang_wall_extrusion_mm':sum(s[7] for s in exceptional if s[0]=='Overhang wall'),
               'literal_no_overhang_path_requirement_passed':not exceptional}
        assert max(side_gaps.values())<=.5,rec
        assert rec['whole_skirt_max_uncovered_distance_mm']<=.5,rec
        assert rec['min_support_and_model_base_radial_width_mm']>=3,rec
        result[str(i)] = rec
    return result


if __name__=='__main__':
    import argparse,json
    from pathlib import Path
    import zipfile
    parser=argparse.ArgumentParser();parser.add_argument('name');parser.add_argument('--cli',action='store_true');args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    obj=next(p['objects'] for p in json.loads((root/'plates/manifest.json').read_text()) if p['name']==args.name)
    if args.cli:text=(root/'out/checks/plates'/args.name/'plate_1.gcode').read_text()
    else:
        with zipfile.ZipFile(root/'plates'/f'{args.name}.gcode.3mf') as z:text=z.read('Metadata/plate_1.gcode').decode()
    report=audit(text,obj)
    (root/'out/checks/plates'/f'{args.name}-support-audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
