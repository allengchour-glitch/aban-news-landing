import os; ORT=os.path.dirname(os.path.abspath(__file__))
"""Fertige FBX einlesen und Rückseiten durchsichtig machen, wie Unreal"""
import sys; sys.path.insert(0,ORT)
from szene import *; from mathutils import Matrix
Z=ORT+'/aus/'; bpy.ops.wm.read_factory_settings(use_empty=True); M=stoffe()
for m in M.values():
    t=m.node_tree; b=t.nodes['Principled BSDF']; o=t.nodes['Material Output']; g=t.nodes.new('ShaderNodeNewGeometry'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); x=t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'],x.inputs[0]); t.links.new(b.outputs[0],x.inputs[1]); t.links.new(tr.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0])
def lade(n):
    v=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=Z+n+'.fbx'); o=[x for x in bpy.data.objects if x not in v][0]
    for i,s in enumerate(o.data.materials): o.data.materials[i]=M[s.name.split('.')[0]]
    return o
for n in('SM_KN_Sportwagen','SM_KN_Sportwagen_Anbau','SM_KN_Sportwagen_Glas'): lade(n)
# Unreal +Y ist hier -Y: Aussenseite der Datei liegt auf -Y
for n,x,z in(('vorn',1.35,.39),('hinten',-1.292,.40)):
    for a in('Rad_','Bremse_'):
        o=lade('SM_KN_'+a+n); w=o.matrix_world.copy(); o.matrix_world=Matrix.Translation((x,-.8,z))@w; k=o.copy(); bpy.context.collection.objects.link(k); k.matrix_world=Matrix.Translation((x,.8,z))@Matrix.Scale(-1,4,(0,1,0))@w
studio((1000,562),18); a=sys.argv[-1]; K={'vorn':((6.0,-3.9,1.5),(.35,0,.52),62),'rad':((2.9,-3.4,.7),(1.1,-.9,.5),62),'hinten':((-6.2,-3.6,1.6),(-.3,0,.52),62)}; o,z,m=K[a]; bild(fORT+'/ue_{a}.png',o,z,m)
