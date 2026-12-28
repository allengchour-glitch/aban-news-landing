import os; ORT=os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0,ORT)
from teile import *
sys.path.insert(0,ORT+'/../objekte'); from richtung import richten
Z=ORT+'/aus/'; os_=__import__('os'); os_.makedirs(Z,exist_ok=True)
M,O=alles()
T=lambda x,y,z:Matrix.Translation((x,y,z)); ort={O[k].name:[T(n[0],.8,n[1])] for k,n in(('r',VR),('b1',VR),('r2',HR),('b2',HR))}
print('RICHTUNG',richten(list(O.values()),orte=ort)); print('DANACH',{k:v[2] for k,v in richten(list(O.values()),orte=ort,nur_messen=True).items()})
# Rad und Bremse spiegeln: Aussenseite liegt in Unreal danach auf +Y
for k in('r','r2','b1','b2'):
    me=O[k].data; me.transform(Matrix.Scale(-1,4,(0,1,0))); me.flip_normals()
def wahl(l): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active=l[0]
k=[O[n] for n in('Karosserie','Radkasten','Kastenwand','Himmel','Spiegel','Innen','Wischer')]; wahl(k); bpy.ops.object.join(); K=O['Karosserie']; K.name=K.data.name='SM_KN_Sportwagen'
# Glas abtrennen
me=K.data; gi=[i for i,m in enumerate(me.materials) if m.name=='M_Glas'][0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select',[p.material_index==gi for p in me.polygons]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
G=[o for o in bpy.context.selected_objects if o!=K][0]; G.name=G.data.name='SM_KN_Sportwagen_Glas'
A=O['Anbau']; A.name=A.data.name='SM_KN_Sportwagen_Anbau'; L=[K,G,A]
for a,b in(('r','SM_KN_Rad_vorn'),('r2','SM_KN_Rad_hinten'),('b1','SM_KN_Bremse_vorn'),('b2','SM_KN_Bremse_hinten')): O[a].name=O[a].data.name=b; L.append(O[a])
for o in L:
    wahl([o]); bpy.ops.object.material_slot_remove_unused(); me=o.data
    # Durchgehende UV in Metern ohne Nähte: u entlang des Autos, v von der Mitte über die Flanke nach unten
    uv=(me.uv_layers.new(name='UVMap')).data; n=len(me.loops); V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); li=np.zeros(n,int); me.loops.foreach_get('vertex_index',li); P=V[li]
    U=np.c_[P[:,0]+.35*P[:,2],np.abs(P[:,1])-P[:,2]] if 'Rad' not in o.name and 'Bremse' not in o.name else np.c_[P[:,0]+.01*P[:,1],P[:,2]+P[:,1]]
    uv.foreach_set('uv',U.ravel())
for o in L: wahl([o]); bpy.ops.export_scene.fbx(filepath=Z+o.name+'.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',use_triangles=True,add_leaf_bones=False,bake_anim=False)
# Gegenprobe: neu einlesen
for f in sorted(x for x in os_.listdir(Z) if x.endswith('.fbx')):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=Z+f); o=[x for x in bpy.data.objects if x.type=='MESH'][0]; c=np.array([o.matrix_world@v.co for v in o.data.vertices]); print('OK',f,os_.path.getsize(Z+f)//1024,'KB',len(o.data.polygons),'Dreiecke',(c.min(0)*100).round(1),(c.max(0)*100).round(1),[m.name for m in o.data.materials])
