import os; ORT=os.path.dirname(os.path.abspath(__file__))
import bpy,sys,math,numpy as np
sys.path.insert(0,ORT)
def stoffe():
    M={}
    def m(n,f,me=0,r=.5,cc=0,em=None,st=0,tr=0,al=1):
        x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*f,1); b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=r; b.inputs['Coat Weight'].default_value=cc; b.inputs['Coat Roughness'].default_value=.03
        if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=st
        b.inputs['Transmission Weight'].default_value=tr; b.inputs['Alpha'].default_value=al; M[n]=x
    m('M_Lack',(.17,.006,.012),.75,.32,1); m('M_Glas',(.012,.016,.018),0,.02,1,al=.66); m('M_Schwarz',(.008,.008,.009),0,.45); m('M_Gitter',(.006,.006,.007),.2,.6); m('M_Licht',(1,1,1),0,.3,0,(1,.98,.95),3); m('M_Ruecklicht',(.5,0,0),0,.3,0,(1,.02,.01),7); m('M_Linse',(.010,.011,.013),0,.6)
    m('M_Carbon',(.018,.018,.02),.3,.38,.6); m('M_Felge',(.26,.265,.28),.95,.27); m('M_Reifen',(.014,.014,.014),0,.82); m('M_Bremse',(.16,.16,.165),.9,.42); m('M_Sattel',(.42,.012,.010),.1,.3,1); m('M_Innen',(.022,.021,.021),0,.75)
    return M
def objekt(name,V,N,F,L,mats,M):
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist()); 
    for x in mats: me.materials.append(M[x])
    me.polygons.foreach_set('material_index',np.asarray(L,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); 
    if N is not None: me.normals_split_custom_set_from_vertices(N.tolist())
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def studio(res=(1100,620),n=48):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=n; s.cycles.use_denoising=True; s.cycles.device='CPU'; s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=12
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
    p=[];R=14
    for i in range(60): a=i/59*math.pi/2; p.append((8+4*math.sin(a),4-4*math.cos(a)))
    pr=[(-14,0)]+p+[(12,12)]; V=[];F=[]
    for x in (-25,25):
        for a,z in pr: V.append((x,a,z))
    k=len(pr); F=[(i,i+1,k+i+1,k+i) for i in range(k-1)]
    me=bpy.data.meshes.new('boden'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); g=bpy.data.materials.new('b'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.42,.42,1); g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55; me.materials.append(g); o=bpy.data.objects.new('boden',me); bpy.context.collection.objects.link(o)
    def licht(ort,gr,e,ziel=(0,0,.5),glanz=True):
        l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=gr; l.energy=e; q=bpy.data.objects.new('l',l); q.location=ort; from mathutils import Vector; q.rotation_euler=(Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(q); q.visible_glossy=glanz
    licht((0,0,5.2),(6,2.4),420); licht((0,-7,3.0),(9,.5),130); licht((1.5,-5.0,5.6),(11,3.0),150,glanz=False); licht((6.5,-3,2.4),(3,1.2),150); licht((-6.5,-2.5,2.6),(3,1.2),160,glanz=False)
    return o
def bild(pfad,ort,ziel,mm=50):
    from mathutils import Vector
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); c.lens=mm; o=bpy.data.objects.new('c',c); o.location=ort; o.rotation_euler=(Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); s.camera=o; s.render.filepath=pfad; bpy.ops.render.render(write_still=True)
