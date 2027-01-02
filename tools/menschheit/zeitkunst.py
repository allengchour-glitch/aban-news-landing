"""Im Projektverzeichnis mit blender -b -t 2 -P tools/menschheit/zeitkunst.py ausführen.
Quellen und Rechte in models/ASSET-CREDITS.md und models/TH5-ASSETS.md.
STL mit Z nach oben, Ausgabe für Three.js. Identische Eckpunkte teilen ihren Index.
"""
import base64
import json
import struct
from pathlib import Path
import bpy

def modell(name,limit):
    bpy.ops.wm.stl_import(filepath=str(Path('models/stl',name+'.stl').resolve()))
    obj=bpy.context.object
    if len(obj.data.polygons)>limit:
        mod=obj.modifiers.new('Handy','DECIMATE')
        mod.ratio=limit/len(obj.data.polygons)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    g=obj.data
    g.calc_loop_triangles()
    punkte=[(v.co.x,v.co.z,-v.co.y) for v in g.vertices]
    unten=list(map(min,zip(*punkte)))
    oben=list(map(max,zip(*punkte)))
    breite=max(b-a for a,b in zip(unten,oben))
    daten=bytearray(struct.pack('<H',len(punkte)))
    for p in punkte:
        for i,x in enumerate(p):
            daten.append(round(255*((x-unten[i])/breite+(0 if i==1 else .5-(oben[i]-unten[i])/breite/2))))
    for tri in g.loop_triangles:
        daten.extend(struct.pack('<3H',*tri.vertices))
    print(name,len(g.loop_triangles),len(daten))
    bpy.data.objects.remove(obj,do_unlink=True)
    return base64.b64encode(daten).decode()

namen='an_deer sv_tent_canvas an_cow cc0_fence wc_rowboat th_messingvase wp_hammer dk_shield_round bk_archway bk_column ftk_stall ftk_cart wc_sailboat pr_barrel th17_lokomotive th17_signal th25_flugzeug th25_radarturm nf_robot_small th18_windrad'.split()
teile=[modell(name,1350 if i==14 else 720 if i%2==0 else 280) for i,name in enumerate(namen)]
Path('assets/menschheit/v19/zeitkunst.js').write_text('// Aus models/stl mit tools/menschheit/zeitkunst.py\nexport default '+json.dumps(teile,indent=1)+'\n')
