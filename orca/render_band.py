#!/usr/bin/env python3
"""Render the actual mask meshes fitted to the specified wooden block."""
from pathlib import Path
import sys
import json
from PIL import Image, ImageDraw
import build123d as b
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import trimesh
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from cad.band_mask import make_band

def main():
    fig=plt.figure(figsize=(13,7))
    for i,variant in enumerate(('A','B'),1):
        path=ROOT/'out/checks/band-v3'/f'{variant}-in-use.stl'
        b.export_stl(make_band(variant,'in-use'),path,tolerance=.025,angular_tolerance=.1)
        mesh=trimesh.load_mesh(path)
        ax=fig.add_subplot(1,2,i,projection='3d')
        wood=trimesh.creation.box((49.2,49.2,49.2));wood.apply_translation((0,0,-24.6))
        ax.add_collection3d(Poly3DCollection(wood.triangles,facecolors='#f3ede1',edgecolors='#c8bda8',linewidths=.3))
        # Colored surfaces show the exposed 5.08 mm top/side bands, beneath the arms.
        bands=[]
        for x0,x1,y0,y1 in [(-24.6,-19.52,-24.6,24.6),(19.52,24.6,-24.6,24.6),(-19.52,19.52,-24.6,-19.52),(-19.52,19.52,19.52,24.6)]:
            bands.append([(x0,y0,.01),(x1,y0,.01),(x1,y1,.01),(x0,y1,.01)])
        for sign in (-1,1):
            bands.append([(sign*24.61,-24.6,0),(sign*24.61,24.6,0),(sign*24.61,24.6,-5.08),(sign*24.61,-24.6,-5.08)])
            bands.append([(-24.6,sign*24.61,0),(24.6,sign*24.61,0),(24.6,sign*24.61,-5.08),(-24.6,sign*24.61,-5.08)])
        ax.add_collection3d(Poly3DCollection(bands,facecolors='#ec9060',edgecolors='none'))
        ax.add_collection3d(Poly3DCollection(mesh.triangles,facecolors='#527d96',edgecolors='#345368',linewidths=.07,alpha=1))
        ax.set(xlim=(-33,33),ylim=(-33,33),zlim=(-50,10),title=f'BAND {variant}: {12 if variant=="A" else 8} arms')
        ax.set_box_aspect((66,66,60));ax.view_init(elev=26,azim=-56);ax.set_axis_off()
    fig.suptitle('Actual v3 masks on 49.2 mm blocks | orange = top and side paint bands')
    fig.tight_layout();fig.savefig(ROOT/'out/preview/plates/band-v3-on-block.png',dpi=150);plt.close(fig)
    # Refresh both established contact sheets so no v2 mask tile remains.
    manifest=json.loads((ROOT/'out/manifest.json').read_text())
    sheet=Image.new('RGB',(1440,((len(manifest)+8)//9)*172),'#ece8df')
    for index,ident in enumerate(manifest):
        sheet.paste(Image.open(ROOT/'out/preview'/f'{ident}.png').resize((160,172)),((index%9)*160,(index//9)*172))
    sheet.save(ROOT/'out/preview/contact-sheet.png')
    plates=json.loads((ROOT/'plates/manifest.json').read_text())
    sheet=Image.new('RGB',(1200,((len(plates)+3)//4)*325),'#ece8df');draw=ImageDraw.Draw(sheet)
    for index,plate in enumerate(plates):
        x,y=(index%4)*300,(index//4)*325
        sheet.paste(Image.open(ROOT/'out/preview/plates'/(plate['name']+'.png')).resize((300,300)),(x,y))
        draw.text((x+8,y+303),plate['name'],fill='#203543',font_size=16)
    sheet.save(ROOT/'out/preview/plates/contact-sheet.png')
if __name__=='__main__':main()
