import os,sys; ORT=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[ORT,os.path.join(ORT,'../auto')]
import numpy as np, math, bpy
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from szene import studio,bild
from teile import B
pi=math.pi; rng=np.random.default_rng(7)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_G=rng.standard_normal((256,256))
def rausch(u,v,s,o=3,seed=0):
    r=0;a=1;n=0
    for k in range(o): r=r+a*map_coordinates(_G,[(np.asarray(u)/s*2**k+seed*17.3+k*31)%256,(np.asarray(v)/s*2**k+seed*7.7+k*13)%256],order=1,mode='grid-wrap'); n+=a*a; a*=.5
    return r/math.sqrt(n)
def rausch3(P,s,seed=0): return (rausch(P[:,0]+.7*P[:,2],P[:,1]+.4*P[:,2],s,3,seed)+rausch(P[:,2]-.3*P[:,0],P[:,1],s,3,seed+5))/1.4
def stoff(n,f,me,r,farbe=False,rost=False,bump=0,skala=40,fleck=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=r; b.inputs['Base Color'].default_value=(*f,1); N=t.nodes.new; L=t.links.new
    co=N('ShaderNodeTexCoord'); quelle=None
    if fleck:
        v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=fleck; L(co.outputs['Object'],v.inputs['Vector']); h=N('ShaderNodeValToRGB'); s=N('ShaderNodeSeparateColor'); L(v.outputs['Color'],s.inputs[0]); L(s.outputs[0],h.inputs[0]); h.color_ramp.elements[0].color=(*[c*.72 for c in f],1); h.color_ramp.elements[1].color=(*[min(1,c*1.22) for c in f],1); quelle=h.outputs[0]
    if farbe or rost: a=N('ShaderNodeVertexColor'); a.layer_name='Farbe'
    if farbe:
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=.7; n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9; n2.inputs['Detail'].default_value=9; L(co.outputs['Object'],n2.inputs['Vector']); g=N('ShaderNodeValToRGB'); L(n2.outputs[0],g.inputs[0]); g.color_ramp.elements[0].position=.3; g.color_ramp.elements[1].position=.62; g.color_ramp.elements[0].color=(.45,.42,.4,1); L(a.outputs[0],x.inputs[6]); L(g.outputs[0],x.inputs[7]); quelle=x.outputs[2]
    if rost:
        s=N('ShaderNodeSeparateColor'); L(a.outputs[0],s.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; L(s.outputs[0],x.inputs[0])
        if quelle: L(quelle,x.inputs[6])
        else: x.inputs[6].default_value=(*f,1)
        x.inputs[7].default_value=(.16,.055,.018,1); quelle=x.outputs[2]; w=N('ShaderNodeMath'); w.operation='SUBTRACT'; w.inputs[0].default_value=me; L(s.outputs[0],w.inputs[1]); L(w.outputs[0],b.inputs['Metallic']); w=N('ShaderNodeMath'); w.operation='MULTIPLY_ADD'; w.inputs[1].default_value=.5; w.inputs[2].default_value=r; L(s.outputs[0],w.inputs[0]); L(w.outputs[0],b.inputs['Roughness'])
    if quelle: L(quelle,b.inputs['Base Color'])
    if bump: n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=skala; n1.inputs['Detail'].default_value=10; L(co.outputs['Object'],n1.inputs['Vector']); u=N('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.02; L(n1.outputs[0],u.inputs['Height']); L(u.outputs[0],b.inputs['Normal'])
    return m
def farbe(o,fkt):
    """Eckpunktfarben: fkt(Punkte)->(n,3)"""
    me=o.data; V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); C=np.clip(fkt(V.reshape(-1,3)),0,1); a=me.color_attributes.new('Farbe','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel())
def gitter(X,keep=None,dreh=False):
    a,b=X.shape[:2]; i=np.arange(a*b).reshape(a,b); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    if keep is not None: F=F[keep.reshape(-1)[F].all(1)]
    if dreh: F=F[:,::-1]
    u=np.unique(F); t=np.zeros(a*b,int); t[u]=np.arange(len(u)); return X.reshape(-1,3)[u],t[F],u
def netz(name,V,F,mats,L=None,winkel=40):
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist()); [me.materials.append(m) for m in mats]
    if L is not None: me.polygons.foreach_set('material_index',np.asarray(L,np.int32))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(winkel)); o.select_set(False); return o
def ausgabe(objs,ziel):
    os.makedirs(ziel,exist_ok=True)
    for o in objs:
        me=o.data; n=len(me.loops); V=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); li=np.zeros(n,int); me.loops.foreach_get('vertex_index',li); fn=np.zeros(len(me.polygons)*3); me.polygons.foreach_get('normal',fn); ax=np.abs(fn.reshape(-1,3)).argmax(1); lt=np.zeros(len(me.polygons),int); me.polygons.foreach_get('loop_total',lt); ax=np.repeat(ax,lt); P=V[li]; U=np.where((ax==0)[:,None],P[:,[1,2]],np.where((ax==1)[:,None],P[:,[0,2]],P[:,[0,1]])); (me.uv_layers.new(name='UVMap')).data.foreach_set('uv',U.ravel())
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.export_scene.fbx(filepath=f'{ziel}/{o.name}.fbx',use_selection=True,object_types={'MESH'},mesh_smooth_type='FACE',apply_scale_options='FBX_SCALE_UNITS',use_triangles=True,add_leaf_bones=False,bake_anim=False,colors_type='LINEAR')
        c=V*100; print('OK',o.name,sum(len(p.vertices)-2 for p in me.polygons),'Dreiecke',c.min(0).round(1),c.max(0).round(1),[m.name for m in me.materials],os.path.getsize(f'{ziel}/{o.name}.fbx')//1024,'KB')
