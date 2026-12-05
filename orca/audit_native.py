#!/usr/bin/env python3
"""Read-only validation of the untouched native AD5X package."""
import hashlib,importlib.util,json,re,sys,zipfile
from pathlib import Path
import os as _os
FDM_TOOLS = Path(_os.environ.get('FDM_TOOLS', Path(__file__).resolve().parent.parent/'.fdm-tools'))
ORCA = _os.environ.get('ORCA_SLICER', 'orca-slicer')

ROOT=Path(__file__).resolve().parent.parent
SKILL=FDM_TOOLS/'slicecheck.py'
spec=importlib.util.spec_from_file_location('slicecheck',SKILL)
checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)

def deposited_layers(text):
    """Reconstruct extrusion footprints, honoring the slicer's varying line width."""
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    layers={};x=y=z=0.;width=0.42;cur=''
    for line in text.splitlines():
        if line.startswith(';TYPE:'):cur=line[6:].strip()
        if line.startswith(';WIDTH:'):width=float(line[7:])
        if not line.startswith(('G0 ','G1 ')):continue
        words={k:float(v) for k,v in re.findall(r'([XYZE])(-?[\d.]+)',line)}
        nx,ny,nz=words.get('X',x),words.get('Y',y),words.get('Z',z)
        if words.get('E',0)>0 and cur not in ('','Custom') and (nx,ny)!=(x,y):
            layers.setdefault(round(nz,3),[]).append(LineString([(x,y),(nx,ny)]).buffer(width/2,cap_style=2))
        x,y,z=nx,ny,nz
    return {z:unary_union(lines) for z,lines in layers.items()}


def validate_current_geometry(text):
    """Compare printed solid surfaces with CURRENT generated CAD, never a hash.

    Use the coupon top skin and all raised collar labels: these layers are solid,
    so their deposited footprints can be compared with the complete CAD section.
    Also probe each coupon web independently; large bodies cannot hide a stale web.
    """
    sys.path.insert(0,str(ROOT))
    from cad.fit_test import make_fit, fit_parts, BRIDGE_WIDTHS
    from cad.inspection import cad_mesh, section_plan
    from shapely.geometry import box
    from shapely import affinity
    parts=fit_parts();bounds=make_fit().bounding_box()
    sx=110-(bounds.min.X+bounds.max.X)/2
    sy=110-(bounds.min.Y+bounds.max.Y)/2
    layers=deposited_layers(text)
    for index,part in enumerate(parts):
        mesh=cad_mesh(part)
        # Include actual extrusion heights so thickness changes cannot hide
        # between the inspected solid-surface layers.
        bb=part.bounding_box()
        region=box(bb.min.X+sx-0.3,bb.min.Y+sy-0.3,bb.max.X+sx+0.3,bb.max.Y+sy+0.3)
        printed_top=max(z for z,footprint in layers.items() if footprint.intersects(region))
        assert abs(printed_top-bb.max.Z)<0.1, 'Stale native part height'
        is_coupon=index==5
        target=1.16 if is_coupon else 4.52
        z=min(layers,key=lambda v:abs(v-target))
        assert abs(z-target)<0.09, 'Missing current CAD surface layer'
        expected=affinity.translate(section_plan(mesh,z-0.01),sx,sy)
        area=box(expected.bounds[0]-0.8,expected.bounds[1]-0.8,
                 expected.bounds[2]+0.8,expected.bounds[3]+0.8)
        actual=layers[z].intersection(area)
        # Small slicing/arc/line-width deviations are allowed, shape changes are not.
        discrepancy = expected.buffer(-0.12).difference(actual).area + actual.difference(expected.buffer(0.12)).area
        assert discrepancy < max(0.4,expected.area*0.035), (index,'Stale native CAD surface',discrepancy)
        if not is_coupon:
            base_z=min(layers,key=lambda v:abs(v-3.88))
            base=affinity.translate(section_plan(mesh,base_z-0.01),sx,sy)
            a,b,c,d=base.bounds
            printed=layers[base_z].intersection(box(a-0.5,b-0.5,c+0.5,d+0.5))
            assert base.symmetric_difference(printed).area<max(2,base.area*0.015), 'Stale native collar geometry'
        if is_coupon:
            for x,width in zip((-11,-4,3,10),BRIDGE_WIDTHS):
                probe=box(60+sx+x-2,-36+sy-2,60+sx+x+2,-36+sy+1)
                wanted=expected.intersection(probe)
                printed=actual.intersection(probe)
                assert wanted.symmetric_difference(printed).area<0.18, 'Stale native coupon web'
            # Raised coupon text is independently checked, including removed text.
            z=min(layers,key=lambda v:abs(v-1.64))
            expected=affinity.translate(section_plan(mesh,z-0.01),sx,sy)
            actual=layers[z].intersection(box(45+sx,-45+sy,75+sx,-27+sy))
            discrepancy=expected.buffer(-0.12).difference(actual).area+actual.difference(expected.buffer(0.12)).area
            assert discrepancy<max(0.4,expected.area*0.035), 'Stale native coupon labels'
    return True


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
        validate_current_geometry(text)
        types=checker.line_types(text)
        assert not any(types.get(k,0)>0 for k in ('Bridge','Overhang wall','Support','Support interface'))
        points=[];internal_points=[];cur='';x=y=zpos=0
        for line in text.splitlines():
            if line.startswith(';TYPE:'):cur=line[6:].strip()
            if line.startswith(('G0 ','G1 ')):
                words=dict((k,float(v)) for k,v in re.findall(r'([XYZE])(-?[\d.]+)',line))
                x=words.get('X',x);y=words.get('Y',y);zpos=words.get('Z',zpos)
                if words.get('E',0)>0 and cur not in ('','Custom'):
                    points.append((x,y,zpos))
                    if cur=='Internal Bridge': internal_points.append((x,y,zpos))
        assert points, 'No model extrusion'
        bounds=[[min(q[i] for q in points) for i in range(3)],
                [max(q[i] for q in points) for i in range(3)]]
        assert all(0<=q[0]<=220 and 0<=q[1]<=220 and 0<=q[2]<=220 for q in points)
        sys.path.insert(0,str(ROOT))
        from cad import params as p
        from cad.fit_test import make_fit, CLEARANCES
        model_bounds=make_fit().bounding_box()
        # Native extrusion centerlines inset roughly half an outer line width.
        for i,size in enumerate((model_bounds.size.X,model_bounds.size.Y)):
            assert abs(bounds[1][i]-bounds[0][i]+0.42-size)<0.2, 'Stale native fit plate'
        # Each collar must have perimeter paths at its expected inner size.
        # Native project auto-centers the combined plate on (110,110).
        sx=110-(model_bounds.min.X+model_bounds.max.X)/2
        sy=110-(model_bounds.min.Y+model_bounds.max.Y)/2
        for i,c in enumerate(CLEARANCES):
            cx=(i%3-1)*60+sx;cy=(0.5-i//3)*72+sy
            half=(p.BLOCK_MM+2*c)/2+0.21
            for sign in (-1,1):
                assert any(abs(x-(cx+sign*half))<0.15 and abs(y-cy)<half+0.5 and 0.3<z<3.9
                           for x,y,z in points), f'Missing collar {c} inner wall'
        internal_regions={}
        for x,y,zpos in internal_points:
            region=None
            for i,c in enumerate(CLEARANCES):
                cx=(i%3-1)*60+sx;cy=(0.5-i//3)*72+sy
                outer=(p.BLOCK_MM+2*c)/2+1.2
                if abs(x-cx)<=8.5 and cy+outer-1<=y<=cy+outer+7.5:
                    region=f'collar-{c:.1f}-label-tab'
            if abs(x-(60+sx))<15.5 and abs(y-(-36+sy))<9.5:
                region='bridge-coupon'
            assert region, f'Unexplained internal bridge at {(x,y,zpos)}'
            internal_regions[region]=internal_regions.get(region,0)+1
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
                'current_cad_geometry_validated':True,'tools':[0],'physical_slot_intended':1,'physical_slot_verified':False,
                'internal_bridge_endpoint_counts':internal_regions,'model_extrusion_bounds_mm':bounds,'line_extrusion_mm':types,'printer_import_tested':False}
        (ROOT/'out/checks/native-audit.json').write_text(json.dumps(report,indent=2))
        # Extracting a separate preview leaves the native ZIP unchanged.
        (ROOT/'out/preview/fit-plate.png').write_bytes(z.read('Metadata/plate_1.png'))
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
