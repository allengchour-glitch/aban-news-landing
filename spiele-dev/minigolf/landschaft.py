"""blender -b --factory-startup --python-exit-code 1 -P spiele-dev/minigolf/landschaft.py -- /tmp/Alpengolf-75.blend"""
import base64
import json
import random
import struct
import subprocess
import sys
from math import atan2, cos, sin, pi, hypot, ceil
from pathlib import Path
import bpy
import bmesh

root = Path(__file__).resolve().parents[2]
js = """import {bahnen,gipfel,tropen,welten} from './js/minigolf/physik.mjs';
console.log(JSON.stringify([...bahnen,...gipfel,...tropen,...welten.flat()]))"""
kurse = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', js], cwd=root))
bpy.ops.wm.read_factory_settings(use_empty=True)
modelle, formen, plaene = {}, {}, []
# Grund, Verkleidung, Einlage, Metall, Schatten, Laub, Blüte, Licht
farben = [
 '402338 995133 de9347 ffca51 124343 479553 f65f49 fff4cf',
 '2b2943 326278 62afad ffc252 173953 4a9989 ff7756 ffe3b1',
 '402641 99452e f5ab5c ffd568 086057 33ad70 ff5367 fff1bc',
 '233452 467298 82bbdc f9b85d 164468 538e99 c1ebf4 fffcff',
 '362138 98293a e24f34 ffb651 244c42 8fb844 ff799f ffe0cf',
 '15172f 283c70 38e3ef ff4c9d 212351 6353cf ff5bee c8fdff',
 '26182f 583344 e85421 ffc23e 573344 923a36 ff6824 ffea96',
 '151731 454183 8784ee 54faff 283562 6853bb d89cff d9f6ff'
]
paletten = [p.split() for p in farben]
materialien = []
for pal in paletten:
    materialien.append([])
    for farbe in pal:
        mat = bpy.data.materials.new(farbe)
        mat.diffuse_color = [(c/255)**2.2 for c in bytes.fromhex(farbe)] + [1]
        materialien[-1].append(mat)

punkte, flaechen, farbindex = [], [], []


def profil(x, z, ringe, seiten, lack, winkel=0):
    start = len(punkte)
    for y, rx, rz, dx, dz in ringe:
        for j in range(seiten):
            a = winkel + j*2*pi/seiten
            punkte.append((x+dx+rx*cos(a), y, z+dz+rz*sin(a)))
    for k in range(len(ringe)-1):
        for j in range(seiten):
            a, b = start+k*seiten+j, start+k*seiten+(j+1)%seiten
            flaechen.append((a, a+seiten, b+seiten, b))
            farbindex.append(lack[k])
    flaechen.append(tuple(range(start, start+seiten)))
    flaechen.append(tuple(reversed(range(len(punkte)-seiten, len(punkte)))))
    farbindex.extend([lack[0], lack[-1]])


def block(x,y,z,w,h,d,f):
    profil(x,z,[(v,w*.707107,d*.707107,0,0) for v in (y-h/2,y+h/2)],4,[f],pi/4)


def modell(name):
    m = bpy.data.meshes.new(name)
    m.from_pydata(punkte, [], flaechen)
    for mat in materialien[0]:
        m.materials.append(mat)
    for f, i in zip(m.polygons, farbindex):
        f.material_index = i
    bm = bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    m.update()
    modelle[name] = m
    formen[name] = [[round(c*1000) for v in m.vertices for c in v.co],
                    [i for f in m.polygons for i in (*f.vertices,f.material_index)]]
    punkte.clear()
    flaechen.clear()
    farbindex.clear()


# Außenkante mit Fase und eingelassener Zierleiste
profil(0,0,[(y,w,d,0,0) for y,w,d in [(-.21,.707,.15),(.073,.707,.15),
       (.127,.707,.17),(.157,.694,.134)]],4,[0,1,2],pi/4)
block(0,.16,.061,.988,.009,.025,3)
block(-.415,.163,-.021,.046,.012,.052,0)
modell('Bande')
# Büschel aus spitzen Blättern mit einzelnen Knospen
for i in range(6):
    a = i*2.4
    x,z = cos(a)*.19,sin(a)*.19
    profil(0,0,[(-.11,.065,.061,0,0),(.105,.078,.069,.67*x,.67*z),
                (.18+i*.034,.003,.003,x,z)],3,[4,5],a)
    if i in (2,5):
        profil(x,z,[(.17+i*.034,.048,.048,0,0),(.24+i*.034,.064,.064,0,0),
                    (.268+i*.034,.036,.036,0,0)],5,[6,7])
modell('Blumen')
for i in range(3):
    x = (i-1)*.195
    profil(x,0,[(-.23,.17,.16,0,0),(.13,.103,.1,x*.24,0),
                (.23+.19*(i==1),.078,.076,x*.42,0),(.33+.19*(i==1),.008,.009,x*.63,0)],5,[4,5,6])
modell('Kristalle')
for i in range(3):
    profil((i-1)*.25,0,[(-.32,.3,.26,0,0),(.013,.28,.235,.03,.02),
           (.11+.084*(i==1),.135,.15,-.04,0)],6,[4,5 if i!=1 else 7],i)
modell('Klippe')
profil(0,0,[(y,r,r,0,0) for y,r in [(-.28,.147),(.12,.133),(.19,.088),
       (.39,.087),(.431,.159),(.47,.137),(.705,.117),(.732,.21),(.85,.044),(.91,.027)]],
       6,[0,1,0,3,1,7,3,1,3])
for x in [-.084,.084]:
    for z in [-.082,.082]:
        block(x,.59,z,.022,.249,.022,0)
modell('Laterne')
for i in range(4):
    y = i*.216
    r = .61-.113*i
    profil(0,0,[(y,r,.92*r,0,0),(y+.12,r*.83,r*.77,0,0),
                (y+.58,.024,.022,.015,0)],7,[4,5 if i<3 else 7],i)
modell('Tanne')
profil(0,0,[(-.3,1,1,0,0),(.34,.6,.59,.08,0),(.72,.27,.25,.11,0),
            (1,.045,.043,.18,0)],8,[4,5,7])
modell('Gipfel')
profil(0,0,[(y,r,r,0,0) for y,r in [(0,1),(.08,1),(.14,.91),(.2,1),
        (.24,1),(.38,.92),(.43,1),(.5,1),(.56,.83),(.566,.71)]],
       20,[0,1,3,7,1,3,7,2,1])
block(0,.571,0,.29,.012,1.08,7)
block(0,.571,0,1.08,.012,.29,7)
modell('Puffer')
# Auf der Rampe folgt jede Leiste derselben Neigung.
def rampe(x,z,w,d,y,f):
    start=len(punkte)
    block(x,y,z,w,.041,d,f)
    for j in range(start,len(punkte)):
        u,v,t = punkte[j]
        punkte[j] = (u,v+.262-t*.253,t)

rampe(0,0,2,2,0,0)
for i in range(10):
    rampe(0,-.896+.2*i,1.98,.186,.044,2 if i%2 else 1)
for d in (-1,1):
    rampe(d*.955,0,.072,2,.098,3)
    rampe(d*.83,0,.044,2,.066,7)
    for j in range(3):
        start=len(punkte)
        rampe(d*.22,(j-1)*.57,.46,.105,.095,7)
        for i in range(start,len(punkte)):
            x,y,z=punkte[i]
            punkte[i]=(x,y-.13*abs(x),z+.51*abs(x)-.12)
modell('Rampe')
# Die Turmdächer und Fenster werden in einem Stück eingesetzt.
profil(0,0,[(y,r,r,0,0) for y,r in [(0,.44),(.14,.44),(.18,.398),(.74,.377),
        (.81,.416),(.86,.37),(1.48,.35),(1.51,.5),(1.58,.504),(1.94,.222),
        (1.97,.24),(2.25,.044),(2.32,.055)]],10,[0,3,7,1,3,7,0,3,1,2,1,3])
for d in (-1,1):
    for y in [.42,1.16]:
        block(0,y,d*.369,.213,.316,.041,0)
        block(0,y,d*.393,.147,.235,.019,3)
        block(0,y,d*.405,.023,.239,.012,1)
        block(0,y-.024,d*.405,.153,.027,.012,1)
        block(0,y-.16,d*.387,.282,.045,.089,1)
modell('Turm')

def kodieren(daten):
    return base64.b64encode(daten).decode()


for nr,b in enumerate(kurse):
    thema = b['welt']+3 if 'welt' in b else 2 if b.get('tropen') else 1 if b.get('cup') else 0
    rng = random.Random(7001+nr)
    plan = bytearray()
    gruppe = bpy.data.collections.new('%02d %s' % (nr+1,b['name']))
    bpy.context.scene.collection.children.link(gruppe)
    gruppe.hide_viewport = gruppe.hide_render = nr != 0

    def setzen(name,x,z,a=0,w=1,h=1,d=1):
        o = bpy.data.objects.new(name, modelle[name])
        gruppe.objects.link(o)
        o.location = (x,-z,0)
        o.rotation_euler = (pi/2,0,a)
        o.scale = (w,h,d)
        for j,slot in enumerate(o.material_slots):
            slot.link = 'OBJECT'
            slot.material = materialien[thema][j]
        plan.extend(struct.pack('<Bhhhhhh',list(formen).index(name),
                                *(round(v*1000) for v in (x,z,a,w,h,d))))

    for x,z,u,v in b['rand']:
        l = hypot(u-x,v-z)
        a = -atan2(v-z,u-x)
        n = ceil(l/.94)
        for i in range(n):
            t = (i+.5)/n
            X,Z = x+(u-x)*t,z+(v-z)*t
            setzen('Bande',X,Z,a,l/n+.016)
            if i%2 and rng.random()<.55:
                continue
            f = rng.uniform(.37,.43)
            X,Z = X-(v-z)*f/l,Z+(u-x)*f/l
            art = 'Kristalle' if thema>=5 else 'Blumen'
            if thema==3 or rng.random()<.24:
                art = 'Klippe'
            if i==0 and l>1.7 and abs(Z)>3.4:
                art = 'Laterne'
            s = rng.uniform(.69,1.03)
            setzen(art,X,Z,a,s,s,s)
    for typ,x,z,*rest in b['teile']:
        if typ in ('muehle','burg'):
            for seite in [-1,1]:
                setzen('Turm',x+seite*1.07,z)
        elif typ=='pilz':
            setzen('Puffer',x,z,0,rest[0],1,rest[0])
        elif typ=='rampe':
            setzen('Rampe',x,z,0,rest[0],1,rest[1])
        elif typ=='b':
            u,v = rest
            l = hypot(u-x,v-z)
            n = ceil(l/.9)
            for i in range(n):
                t = (i+.5)/n
                setzen('Bande',x+t*(u-x),z+t*(v-z),-atan2(v-z,u-x),l/n,2,.99)
    if thema in (0,1,4,6):
        for i in range(11):
            x = i*1.44-7.2
            setzen('Gipfel',x,-12-rng.random()*2,i*.4,3.5,rng.uniform(1.5,3.55),3.45)
            s = rng.uniform(.81,1.82)
            versatz = rng.uniform(-.4,.4)
            if thema in (0,1):
                setzen('Tanne',x+versatz,-9.53,i*.5,s,s,s)
    plaene.append([b['name'],thema,kodieren(plan)])

ziel = root/'js/minigolf/landschaft-daten.mjs'
ziel.write_text('// Aus spiele-dev/minigolf/landschaft.py\nexport const ' +
                ',\n'.join(k+'='+json.dumps(v,separators=(',',':'),ensure_ascii=False)
                            for k,v in [('farben',paletten),('formen',formen),('plaene',plaene)])+';\n')
if '--' in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
