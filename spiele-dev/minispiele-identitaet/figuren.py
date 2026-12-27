"""Blender 4.3. Aus dem Projektordner mit blender -b -P spiele-dev/minispiele-identitaet/figuren.py rendern."""
import math
from pathlib import Path
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 28
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 4
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 192
scene.render.resolution_percentage = 100
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new("Atelier")
scene.world.color = (.32, .38, .49)
ziel = Path.cwd() / "assets/minispiele/figuren"
ziel.mkdir(parents=True, exist_ok=True)


def richten(objekt):
    objekt.rotation_euler = (-objekt.location).to_track_quat('-Z', 'Y').to_euler()


bpy.ops.object.camera_add(location=(0,-9,1.1))
scene.camera = bpy.context.object
scene.camera.data.type = 'ORTHO'
scene.camera.data.ortho_scale = 3.18
richten(scene.camera)
for ort, farbe, kraft, radius in [
        ((-4,-4,5),(1,.84,.70),620,4), ((3,-4,1),(.72,.86,1),240,3),
        ((2,2,3),(1,.79,.55),720,2)]:
    bpy.ops.object.light_add(type='AREA', location=ort)
    lampe = bpy.context.object
    richten(lampe)
    lampe.data.energy, lampe.data.color, lampe.data.size = kraft, farbe, radius

weiss, rosa, dunkel, gold = 'fff5d8','ff788e','231626','ffa21d'
stoffe = {}


def stoff(hexcode):
    if hexcode not in stoffe:
        m = bpy.data.materials.new(hexcode)
        m.use_nodes = True
        shader = m.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value = [pow(int(hexcode[i:i+2],16)/255,2.2) for i in (0,2,4)]+[1]
        shader.inputs['Roughness'].default_value = .19 if hexcode == dunkel else .43
        if hexcode == gold:
            shader.inputs['Metallic'].default_value = .48
        stoffe[hexcode] = m
    return stoffe[hexcode]


def teil(farbe, x,y,z, breite,tiefe,hoehe, winkel=0, ecke=0):
    if ecke:
        bpy.ops.mesh.primitive_cube_add(location=(x,y,z))
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=(x,y,z))
        bpy.ops.object.shade_smooth()
    o = bpy.context.object
    o.scale = (breite,tiefe,hoehe)
    if ecke:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        k = o.modifiers.new('Kante','BEVEL')
        k.width, k.segments = ecke, 5
    o.rotation_euler[1] = winkel
    o.data.materials.append(stoff(farbe))


def speichern(name):
    scene.render.filepath = str(ziel/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    for o in list(scene.objects):
        if o.type == 'MESH':
            bpy.data.objects.remove(o,do_unlink=True)


for nr, (name, fell, ohr) in enumerate([
    ('hund','d08b4d','70391e'),('katze','ffae35','ff9434'),('fuchs','ef5018','61261e'),
    ('panda',weiss,dunkel),('loewe','ffc548','a23b13'),('frosch','6fc736','4aa939'),
    ('krake','d74f9a','b6397c'),('einhorn','f0defe','a069ef'),
    ('hamster','ebad69','c3814d'),('biber','9c5129','592e1e'),('maus','9ea3bc','787292')]):
    teil(fell,0,0,-.12,1.12,.86,.98)
    if nr == 4:
        for i in range(12):
            t = math.pi*i/6
            teil(ohr,1.04*math.sin(t),.24,math.cos(t)-.06,.40,.42,.4)
    if nr == 7:
        for i in range(4):
            teil(gold,0,-.04,.72+.17*i,.25-i*.05,.21-i*.04,.18)
        for i,f in enumerate(['40e1cd','f26eb4','ac57e0']):
            teil(f,-.54+i*.26,-.49,.64,.22,.24,.37,.65)
    for s in [-1,1]:
        if nr in (1,2,7):
            for k,f in [(1,fell),(.6,rosa)]:
                teil(f,s*.78,-.34+k*.36,.70,.34*k,.26*k,.60*k,.32*s,.28*k)
        elif nr == 6:
            for i in range(2):
                teil(fell,s*(.40+.50*i),-.22,-.96+.19*i,.26,.34,.45,-.65*s)
        elif nr == 0:
            teil(ohr,s*1.04,-.18,.08,.32,.42,.83,-.24*s)
        elif nr!=5:
            k=.51 if nr==10 else .37
            teil(ohr,s*.81,0,.72,k,.23,k)
            if nr in (8,9,10):
                teil(rosa,s*.81,-.16,.72,k*.72,.12,k*.72)
        z=.55 if nr==5 else .07
        if nr==5:
            teil(fell,s*.48,-.3,.54,.52,.47,.56)
            teil(weiss,s*.48,-.69,.54,.36,.17,.37)
        if nr==3:
            teil(dunkel,s*.47,-.72,.03,.32,.14,.42,-s*.47)
        if nr in (2,8,9,10):
            teil(weiss,s*.45,-.58,-.42,.57,.28,.41,s*-.38)
        teil(dunkel,s*.46,-.84,z,.156,.111,.202)
        teil('ffffff',s*.46-.04,-.947,z+.063,.049,.022,.049)
        teil(rosa,s*.70,-.78,-.21,.145,.065,.082)
    if nr in (5,6):
        teil(dunkel,0,-.84,-.29,.21,.09,.095 if nr==5 else .19)
        teil(rosa,0,-.91,-.32,.14,.03,.07)
    else:
        if nr==9:
            for s in [-1,1]:
                teil(weiss,.10*s,-.98,-.67,.09,.07,.18,0,.035)
        for s in [-1,1]:
            teil(weiss,s*.164,-.84,-.36,.25,.126,.21)
        teil(rosa if nr in (1,7,10) else dunkel,0,-.99,-.21,.179,.126,.122)
    speichern(name)

for i in range(5):
    t=math.pi*2*i/5
    teil(gold,.73*math.sin(t),0,.73*math.cos(t),.46,.31,.74,t)
teil(gold,0,0,0,.90,.45,.90)
for s in [-1,1]:
    teil(dunkel,s*.32,-.43,.08,.09,.07,.15)
    teil(rosa,s*.48,-.41,-.12,.12,.045,.08)
teil(dunkel,0,-.45,-.18,.13,.05,.06)
speichern('stern')
