"""Aus dem Projektordner mit blender -b --factory-startup -P spiele-dev/minigolf/golfer.py starten."""
import base64
import json
import struct
import sys
from pathlib import Path
from math import pi
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
teile = {}
farben = {}
haut, haar, trikot = 'd38b60', '372235', '099e9a'
nacht, creme, gold, stahl = '162445', 'fff5db', 'ffae26', 'adcdd6'


def gelenk(name, eltern, pos):
    global gruppe
    gruppe = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(gruppe)
    gruppe.parent = eltern
    gruppe.location = pos
    teile[name] = gruppe
    return gruppe


def form(farbe, pos, masse, radius=0, neigung=0):
    if radius:
        bpy.ops.mesh.primitive_cube_add(size=1)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.5)
    o = bpy.context.object
    o.scale = masse
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if radius:
        m = o.modifiers.new('Kante', 'BEVEL')
        m.width, m.segments = radius, 3
        bpy.ops.object.modifier_apply(modifier=m.name)
    o.parent, o.location = gruppe, pos
    o.rotation_euler.z = neigung
    if farbe not in farben:
        mat = bpy.data.materials.new(farbe)
        mat.diffuse_color = [pow(c / 255, 2.2) for c in bytes.fromhex(farbe)] + [1.]
        farben[farbe] = mat
    o.data.materials.append(farben[farbe])
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def stab(farbe, a, b, dicke):
    v = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=dicke, depth=v.length)
    o = bpy.context.object
    o.parent, o.location = gruppe, Vector(a) + v / 2
    o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(farben[farbe])


basis = gelenk('stand', None, (-1.02, 0, 0))
basis.rotation_euler.x = pi / 2
for d in (-1, 1):
    x, z = d * .05, d * .222
    form(nacht, (x,.535,z), (.26,.43,.256), .065)
    form(haut, (x,.29,z), (.18,.24,.177), .06)
    form(creme, (x,.202,z), (.19,.15,.19), .04)
    form(trikot, (x,.243,z), (.196,.029,.196), .014)
    form(nacht, (x+.049,.041,z), (.366,.078,.231), .036)
    form(creme, (x+.048,.114,z), (.353,.153,.227), .07)
    form(trikot, (x-.047,.14,z), (.15,.12,.235), .042)
    form(gold, (x+.02,.125,z), (.04,.11,.234), .014, -.42)

rumpf = gelenk('rumpf', basis, (0,.71,0))
form(trikot, (0,.285,0), (.395,.557,.522), .123)
form(nacht, (0,.063,0), (.394,.097,.513), .043)
form(gold, (.197,.065,0), (.023,.065,.103), .01)
form(haut, (.04,.598,0), (.23,.25,.235))
form(creme, (0,.531,0), (.397,.1,.483), .049)
form(nacht, (-.192,.305,0), (.045,.32,.335), .022)
for d in (-1,1):
    form(creme, (-.219,.307,d*.066), (.02,.18,.047), .009).rotation_euler.x = d*.65

gelenk('kopf', rumpf, (.06,.89,0))
form(haut, (.027,-.014,0), (.552,.535,.56), .187)
form(haar, (-.124,.073,0), (.403,.463,.593), .158)
form(haut, (.306,-.055,0), (.082,.069,.083))
for d in (-1,1):
    for j in range(3):
        form(haar, (-.224+j*.156,.097,d*.229), (.211,.257,.166))
    form(haut, (-.033,-.048,d*.286), (.115,.146,.085))
    form('a45440', (-.037,-.047,d*.321), (.061,.083,.024))
    form(nacht, (.299,.003,d*.12), (.039,.097,.056))
    form(creme, (.316,.025,d*.116), (.014,.023,.021))
    form('e57859', (.282,-.079,d*.159), (.025,.043,.082))
    stab(haar, (.289,.09,d*.081), (.278,.105,d*.162), .013)
    stab(haar, (.296,-.146,0), (.297,-.13,d*.054), .009)
# Schirm mit goldener Paspel und Bergabzeichen
form(trikot, (-.012,.216,0), (.71,.426,.726))
form(nacht, (0,.167,0), (.691,.115,.701), .057)
form(gold, (.015,.143,0), (.697,.036,.713), .017)
form(nacht, (.298,.149,0), (.523,.067,.663), 0, -.14)
form(trikot, (.298,.168,0), (.536,.062,.665), 0, -.14)
form(gold, (-.013,.427,0), (.098,.052,.095))
for d in (-1,1):
    form(nacht, (0,.227,d*.355), (.196,.165,.022))
    for j in (-1,1):
        form(creme, (j*.033,.229,d*.369), (.029,.113,.014), .006, j*.61)
    form(gold, (.057,.27,d*.37), (.032,.032,.012))

gelenk('arm', rumpf, (.12,.49,0))
form(stahl, (.895,-1.052,.228), (.437,.064,.097), .025)
for d in (-1,1):
    a, b, c = (0,0,d*.25), (.111,-.242,d*.2), (.259,-.413,d*.055)
    stab(haut,b,c,.078)
    form(haut,b,(.16,.16,.16))
    stab(trikot,a,b,.109)
    form(trikot,a,(.219,.22,.218))
    stab(creme,(.084,-.184,d*.212),(.102,-.223,d*.204),.112)
    stab(gold,(.18,-.32,d*.134),(.208,-.355,d*.104),.086)
    form(creme,c,(.19,.188,.17),.076,-.62)
    form(creme,(.311,-.368,d*.041),(.118,.083,.084))
    form(nacht,(.249,-.406,d*.136),(.067,.062,.016))
stab(stahl,(.28,-.44,.037),(.897,-1.074,.252),.022)
stab(nacht,(.174,-.329,0),(.411,-.575,.082),.043)
stab(gold,(.392,-.555,.076),(.412,-.577,.083),.045)
form(nacht,(.90,-1.085,.273),(.458,.155,.168),.042)
form(gold,(.9,-1.084,.191),(.419,.096,.023),.01)
for d in (-1,1):
    form(stahl,(.90+d*.17,-1.042,.32),(.097,.078,.155),.026)
form(creme,(.9,-1.006,.301),(.021,.009,.126),.004)

bpy.context.view_layer.update()
daten = {}
for name, g in teile.items():
    punkte, index = bytearray(), bytearray()
    for o in g.children:
        if o.type != 'MESH':
            continue
        start = len(punkte)//8
        farbe = list(farben).index(o.data.materials[0].name)
        for v in o.data.vertices:
            xyz = [round(x*4096) for x in o.matrix_local @ v.co]
            punkte.extend(struct.pack('<hhhH', *xyz, farbe))
        for t in o.data.loop_triangles:
            index.extend(struct.pack('<HHH', *(start+i for i in t.vertices)))
    daten[name] = [list(g.location), len(punkte)//8, base64.b64encode(punkte+index).decode()]
ziel = Path(__file__).resolve().parents[2]/'js/minigolf/golfer-daten.mjs'
ziel.write_text('// Aus spiele-dev/minigolf/golfer.py\nexport const palette='
                + json.dumps(['#'+c for c in farben]) + ',teile=' + json.dumps(daten) + ';' + chr(10))
if '--' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1])
