import os; ORT=os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0,ORT)
from teile import *
Z=ORT+'/aus/'; os_=__import__('os'); os_.makedirs(Z,exist_ok=True)
M,O=alles()
def wahl(l): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active=l[0]
k=[O[n] for n in('Karosserie','Radkasten','Kastenwand','Himmel','Spiegel','Innen','Wischer')]; wahl(k); bpy.ops.object.join(); K=O['Karosserie']; K.name=K.data.name='SM_KN_Sportwagen'
# Glas abtrennen
me=K.data; gi=[i for i,m in enumerate(me.materials) if m.name=='M_Glas'][0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select',[p.material_index==gi for p in me.polygons]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
G=[o for o in bpy.context.selected_objects if o!=K][0]; G.name=G.data.name='SM_KN_Sportwagen_Glas'
A=O['Anbau']; A.name=A.data.name='SM_KN_Sportwagen_Anbau'; L=[K,G,A]
for a,b in(('r','SM_KN_Rad_vorn'),('r2','SM_KN_Rad_hinten'),('b1','SM_KN_Bremse_vorn'),('b2','SM_KN_Bremse_hinten')): O[a].name=O[a].data.name=b; L.append(O[a])
for o in L:
    wahl([o]); bpy.ops.object.material_slot_remove_unused(); me=o.data
    # UV in Metern, je Fläche aus der Hauptrichtung (für Lack-Flitter, Carbon, Gummi)
    uv=(me.uv_layers.new(name='UVMap')).data; n=len(me.loops); V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); li=np.zeros(n,int); me.loops.foreach_get('vertex_index',li); fn=np.zeros(len(me.polygons)*3); me.polygons.foreach_get('normal',fn); ax=np.abs(fn.reshape(-1,3)).argmax(1); lt=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_total',lt); ax=np.repeat(ax,lt); P=V[li]; U=np.where((ax==0)[:,None],P[:,[1,2]],np.where((ax==1)[:,None],P[:,[0,2]],P[:,[0,1]])); uv.foreach_set('uv',U.ravel())
for o in L: wahl([o]); bpy.ops.export_scene.fbx(filepath=Z+o.name+'.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',use_tspace=False,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',use_triangles=True,add_leaf_bones=False,bake_anim=False)
# Gegenprobe: neu einlesen
for f in sorted(x for x in os_.listdir(Z) if x.endswith('.fbx')):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=Z+f); o=[x for x in bpy.data.objects if x.type=='MESH'][0]; c=np.array([o.matrix_world@v.co for v in o.data.vertices]); print(f,os_.path.getsize(Z+f)//1024,'KB',len(o.data.polygons),'Dreiecke',(c.min(0)*100).round(1),(c.max(0)*100).round(1),[m.name for m in o.data.materials])
