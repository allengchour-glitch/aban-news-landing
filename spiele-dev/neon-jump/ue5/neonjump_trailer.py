"""Neon Jump: Trailer und Titelbilder mit Unreal Engine 5.

Start mit trailer.bat (Doppelklick). Das Skript legt in einem eigenen, leeren Projekt je Szene
ein Level an, holt die Netze aus dem Ordner «paket», setzt für jedes Bild die Bewegungen aus dem
Spiel und rendert alles mit der Movie Render Queue.

In der Cloud gibt es kein Unreal: Die Rechnung ist getestet (test_trailer.py), der Lauf in Unreal nicht.
Bei einer Fehlermeldung hilft C:/NeonJump/protokoll.txt.
"""
import glob
import json
import math
import os
import time
import traceback

HIER = os.environ.get('NEONJUMP_ORDNER') or os.path.dirname(os.path.abspath(__file__))
PAKET = os.path.join(HIER, 'paket')
ZIEL = os.environ.get('NEONJUMP_ZIEL', 'C:/NeonJump').replace('\\', '/')
BREITE, HOEHE = 1920, 1080        # Trailer
GROSS = (3840, 2160)              # Titelbilder
STANDBILD = {'strand': 80, 'stadt': 60, 'flut': 75, 'hoehle': 60, 'bagger': 80, 'himmel': 30,
             'wurm': 75, 'gewitter': 75, 'nacht': 50, 'dunkel': 75, 'schatten': 60, 'garten': 20}
SONNE, FUELLUNG, UMGEBUNG, LEUCHTEN = 3.4, 0.9, 0.32, 1.35   # Helligkeiten
HIMMEL_WEIT = 380.0               # Meter hinter der Kamera


# ---------- Rechnung ohne Unreal ----------
def tausch(v):
    """Spiel (rechtshändig, y oben) nach Unreal (linkshändig, z oben)."""
    return (v[0], v[2], v[1])


def eichung(mitte):
    """Mitte des Eichkörpers liegt im Spiel bei (1, 2, 4) Metern. Liefert je Unreal-Achse (Spielachse, Vorzeichen, Massstab)."""
    lagen = (1.0, 2.0, 4.0)
    betrag = sorted((abs(x), i) for i, x in enumerate(mitte))
    raus = [None] * 3
    for spiel, (b, i) in enumerate(betrag):
        raus[i] = (spiel, 1.0 if mitte[i] > 0 else -1.0, b / lagen[spiel])
    k = [r[2] for r in raus]
    if min(k) <= 0 or max(k) / min(k) > 1.02:
        raise RuntimeError('Eichkörper kommt verzerrt an: %s' % (tuple(mitte),))
    return raus


def laenge(v):
    return math.sqrt(sum(x * x for x in v))


def kreuz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def winkel(x, y, z):
    """Achsen einer Drehung nach (roll, pitch, yaw) in Grad, wie FMatrix::Rotator."""
    pitch = math.atan2(x[2], math.hypot(x[0], x[1]))
    yaw = math.atan2(x[1], x[0])
    s = (-math.sin(yaw), math.cos(yaw), 0.0)
    roll = math.atan2(sum(a * b for a, b in zip(z, s)), sum(a * b for a, b in zip(y, s)))
    return tuple(math.degrees(w) for w in (roll, pitch, yaw))


def zerlege(m, eich):
    """4x4 aus dem Spiel (spaltenweise) nach (Ort, Winkel, Grösse) in Unreal."""
    spalten = [m[0:3], m[4:7], m[8:11]]
    a = []
    for achse, vz, k in eich:
        a.append([c * 100.0 * vz / k for c in tausch(spalten[achse])])
    g = [laenge(c) for c in a]
    ort = [c * 100.0 for c in tausch(m[12:15])]
    if min(g) < 1e-6:
        return ort, (0.0, 0.0, 0.0), [0.0, 0.0, 0.0]
    x = [c / g[0] for c in a[0]]
    d = sum(p * q for p, q in zip(a[1], x))
    y = [p - d * q for p, q in zip(a[1], x)]
    ly = laenge(y) or 1.0
    y = [c / ly for c in y]
    z = kreuz(x, y)
    if sum(p * q for p, q in zip(z, a[2])) < 0:      # gespiegelt
        z = [-c for c in z]
        x = [-c for c in x]
        g[0] = -g[0]
    return ort, winkel(x, y, z), g


def nahe(alt, neu):
    """Winkel so wählen, dass sie ohne Sprung an die vorigen anschliessen."""
    def dran(a, w):
        return w + 360.0 * round((a - w) / 360.0)
    r, p, y = neu
    wahl = [[dran(a, w) for a, w in zip(alt, q)] for q in ((r, p, y), (r + 180.0, 180.0 - p, y + 180.0))]
    return min(wahl, key=lambda q: sum(abs(a - b) for a, b in zip(alt, q)))


def bahn(matrizen, eich):
    """Neun Spuren (Ort, Winkel, Grösse). Fehlt ein Bild, ist das Ding dort unsichtbar (Grösse 0)."""
    spuren = [[] for _ in range(9)]
    zuletzt = None
    erste = next(m for m in matrizen if m)
    start = zerlege(erste, eich)
    for m in matrizen:
        if m:
            ort, w, g = zerlege(m, eich)
            w = nahe(zuletzt[1], w) if zuletzt else w
            zuletzt = (ort, w)
        else:
            ort, w = zuletzt or start[:2]
            g = [0.0, 0.0, 0.0]
        for i, x in enumerate(list(ort) + list(w) + list(g)):
            spuren[i].append(x)
    return spuren


def kamerabahn(kameras):
    """Die Kamera schaut im Spiel nach -z, in Unreal nach +x mit z oben."""
    spuren = [[] for _ in range(6)]
    alt = None
    for m in kameras:
        vor = tausch([-c for c in m[8:11]])
        oben = tausch(m[4:7])
        w = winkel(vor, kreuz(oben, vor), oben)
        w = nahe(alt, w) if alt else w
        alt = w
        for i, x in enumerate([c * 100.0 for c in tausch(m[12:15])] + list(w)):
            spuren[i].append(x)
    return spuren


def himmelsbahn(kameras):
    raus = []
    for m in kameras:
        h = 2.0 * HIMMEL_WEIT * math.tan(math.radians(m[16]) / 2.0) * 1.02
        b = h * 16.0 / 9.0
        ort = [m[12 + i] - m[8 + i] * HIMMEL_WEIT for i in range(3)]
        raus.append([c * b for c in m[0:3]] + [0] + [c * h for c in m[4:7]] + [0] + list(m[8:11]) + [0] + ort + [1])
    return raus


def blick(vor):
    """Winkel einer Richtung (für Lichter)."""
    v = tausch(vor)
    return math.degrees(math.atan2(v[2], math.hypot(v[0], v[1]))), math.degrees(math.atan2(v[1], v[0]))


def linear(c):
    return [max(0.0, x) ** 2.2 for x in c]


# ---------- Unreal ----------
if os.environ.get('NEONJUMP_TEST') != '1':
    import unreal

ORT = '/Game/NeonJump'
LAUF = ORT + time.strftime('/Lauf_%m%d_%H%M%S')
_halten = []


def melde(text):
    unreal.log('[NeonJump] ' + text)
    os.makedirs(ZIEL, exist_ok=True)
    with open(ZIEL + '/protokoll.txt', 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + text + '\n')


def setze(ding, **werte):
    """Eigenschaften setzen; was diese Unreal-Version nicht kennt, wird nur gemeldet."""
    for k, v in werte.items():
        try:
            ding.set_editor_property(k, v)
        except Exception as e:
            melde('  übersprungen: %s (%s)' % (k, str(e)[:120]))


def hole(dateien, ordner):
    """GLB oder PNG einlesen. Jede Datei bekommt ihren eigenen Ordner, so ist der Name im Netz egal."""
    lib, auftraege = unreal.EditorAssetLibrary, []
    for d in dateien:
        ziel = '%s/%s' % (ordner, 'N_' + os.path.splitext(os.path.basename(d))[0])
        if lib.does_directory_exist(ziel) and lib.list_assets(ziel):
            continue
        a = unreal.AssetImportTask()
        for k, v in dict(filename=d, destination_path=ziel, automated=True, save=True, replace_existing=True).items():
            a.set_editor_property(k, v)
        auftraege.append(a)
    werkzeug = unreal.AssetToolsHelpers.get_asset_tools()
    with unreal.ScopedSlowTask(max(1, len(auftraege)), 'Neon Jump: Netze einlesen') as balken:
        balken.make_dialog(False)
        for i in range(0, len(auftraege), 20):
            balken.enter_progress_frame(min(20, len(auftraege) - i))
            werkzeug.import_asset_tasks(auftraege[i:i + 20])


def finde(ordner, name, klasse):
    for p in unreal.EditorAssetLibrary.list_assets('%s/N_%s' % (ordner, name), recursive=True):
        a = unreal.load_asset(p.split('.')[0])
        if isinstance(a, klasse):
            return a
    raise RuntimeError('Nach dem Einlesen fehlt %s (%s).' % (name, klasse.__name__))


def stoffe():
    """Grundstoff: Farbe aus UV0 (rot, grün) und UV1 (blau, Leuchtkraft)."""
    M, werkzeug, P = unreal.MaterialEditingLibrary, unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialProperty
    m = werkzeug.create_asset('M_Neon', LAUF, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided', True)

    def neu(klasse, x, y, **w):
        e = M.create_material_expression(m, klasse, x, y)
        for k, v in w.items():
            e.set_editor_property(k, v)
        return e

    def an(von, nach, eingang='', ausgang=''):
        if not M.connect_material_expressions(von, ausgang, nach, eingang):
            raise RuntimeError('Stoff: Verbindung %s nach %s.%s ging nicht.' % (von.get_name(), nach.get_name(), eingang))

    def mal(a, b, x, y):
        e = neu(unreal.MaterialExpressionMultiply, x, y)
        an(a, e, 'A')
        an(b, e, 'B')
        return e
    uv0 = neu(unreal.MaterialExpressionTextureCoordinate, -1500, 0, coordinate_index=0)
    uv1 = neu(unreal.MaterialExpressionTextureCoordinate, -1500, 200, coordinate_index=1)
    blau = neu(unreal.MaterialExpressionComponentMask, -1300, 160, r=True, g=False, b=False, a=False)
    licht = neu(unreal.MaterialExpressionComponentMask, -1300, 280, r=False, g=True, b=False, a=False)
    an(uv1, blau)
    an(uv1, licht)
    rgb = neu(unreal.MaterialExpressionAppendVector, -1100, 40)
    an(uv0, rgb, 'A')
    an(blau, rgb, 'B')
    farbe = neu(unreal.MaterialExpressionPower, -900, 40, const_exponent=2.2)
    an(rgb, farbe, 'Base')
    matt = neu(unreal.MaterialExpressionOneMinus, -1100, 320)
    an(licht, matt)
    grund = mal(farbe, matt, -600, 0)
    umgebung = neu(unreal.MaterialExpressionVectorParameter, -900, 460, parameter_name='Umgebung', default_value=unreal.LinearColor(0.2, 0.2, 0.25, 1))
    leuchten = neu(unreal.MaterialExpressionScalarParameter, -900, 640, parameter_name='Leuchten', default_value=LEUCHTEN)
    summe = neu(unreal.MaterialExpressionAdd, -300, 300)
    an(mal(grund, umgebung, -500, 400), summe, 'A')
    an(mal(mal(farbe, licht, -700, 600), leuchten, -500, 620), summe, 'B')
    rau = neu(unreal.MaterialExpressionConstant, -300, 160, r=0.55)
    M.connect_material_property(grund, '', P.MP_BASE_COLOR)
    M.connect_material_property(summe, '', P.MP_EMISSIVE_COLOR)
    M.connect_material_property(rau, '', P.MP_ROUGHNESS)
    M.recompile_material(m)

    h = werkzeug.create_asset('M_Himmel', LAUF, unreal.Material, unreal.MaterialFactoryNew())
    h.set_editor_property('two_sided', True)
    h.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    t = M.create_material_expression(h, unreal.MaterialExpressionTextureSampleParameter2D, -400, 0)
    t.set_editor_property('parameter_name', 'Bild')
    M.connect_material_property(t, 'RGB', P.MP_EMISSIVE_COLOR)
    M.recompile_material(h)
    for x in (m, h):
        unreal.EditorAssetLibrary.save_loaded_asset(x)
    return m, h


def abart(name, eltern):
    i = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, LAUF, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(i, eltern)
    return i


def spuren_setzen(bindung, spuren, bilder):
    abschnitt = bindung.add_track(unreal.MovieScene3DTransformTrack).add_section()
    abschnitt.set_range(0, bilder)
    kanaele = abschnitt.get_all_channels()
    if len(kanaele) < 9:
        raise RuntimeError('Bewegungsspur hat nur %d Kanäle.' % len(kanaele))
    for kanal, werte in zip(kanaele, spuren):
        kanal.set_default(werte[0])
        if max(werte) - min(werte) > 1e-5:
            for i, w in enumerate(werte):
                kanal.add_key(unreal.FrameNumber(i), w)


def baue(szene, eich, stoff, himmelstoff):
    name, bilder = szene['name'], szene['bilder']
    akt = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    lev = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    pfad = '%s/L_%s' % (LAUF, name)
    if not lev.new_level(pfad):
        raise RuntimeError('Level %s liess sich nicht anlegen.' % pfad)
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset('S_' + name, LAUF, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(szene['fps'], 1))
    seq.set_playback_start(0)
    seq.set_playback_end(bilder)
    L = szene['licht']

    mi = abart('MI_' + name, stoff)
    mitte = [(a + b) / 2.0 * UMGEBUNG for a, b in zip(linear(L['oben']), linear(L['unten']))]
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, 'Umgebung', unreal.LinearColor(mitte[0] + 0.05, mitte[1] + 0.05, mitte[2] + 0.06, 1))
    unreal.MaterialEditingLibrary.update_material_instance(mi)
    mh = abart('MH_' + name, himmelstoff)
    unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(mh, 'Bild', finde(ORT + '/Bilder', name, unreal.Texture2D))
    unreal.MaterialEditingLibrary.update_material_instance(mh)

    def ding(netz, material, schatten=True):
        a = akt.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
        c = a.static_mesh_component
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_static_mesh(netz)
        c.set_material(0, material)
        c.set_editor_property('cast_shadow', schatten)
        return a

    ruhe = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    alles = [(szene['welt'], [ruhe], mi, True)] + [(d['n'], d['w'], mi, True) for d in szene['dinge']] + [('himmel', himmelsbahn(szene['kamera']), mh, False)]
    with unreal.ScopedSlowTask(len(alles), 'Neon Jump: ' + name) as balken:
        balken.make_dialog(False)
        for n, w, material, schatten in alles:
            balken.enter_progress_frame(1)
            a = ding(finde(ORT + '/Netze', n, unreal.StaticMesh), material, schatten)
            s = bahn(w, eich)
            a.set_actor_location_and_rotation(unreal.Vector(*[q[0] for q in s[0:3]]), unreal.Rotator(roll=s[3][0], pitch=s[4][0], yaw=s[5][0]), False, False)
            a.set_actor_scale3d(unreal.Vector(*[q[0] for q in s[6:9]]))
            if len(w) > 1:
                spuren_setzen(seq.add_possessable(a), s, bilder)

    # Licht: Sonne mit Schatten, dazu ein weiches Gegenlicht ohne Schatten
    for richtung, farbe, kraft, schatten in ((L['richtung'], L['sonne'], SONNE, True), ([-L['richtung'][0], 0.25, 0.7], L['rand'], FUELLUNG, False)):
        a = akt.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 0))
        p, y = blick([-c for c in richtung])
        a.set_actor_rotation(unreal.Rotator(roll=0, pitch=p, yaw=y), False)
        c = a.get_component_by_class(unreal.DirectionalLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        f = linear(farbe)
        c.set_light_color(unreal.LinearColor(f[0], f[1], f[2], 1))
        c.set_intensity(kraft)
        setze(c, cast_shadows=schatten, light_source_angle=1.5)

    v = akt.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
    v.set_editor_property('unbound', True)
    p = v.get_editor_property('settings')
    for k, w in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=0.3,
                     tone_curve_amount=0.45, expand_gamut=0.0, blue_correction=0.0, bloom_intensity=0.7, vignette_intensity=0.35, motion_blur_amount=0.25,
                     ambient_occlusion_intensity=0.7).items():
        setze(p, **{'override_' + k: True, k: w})
    v.set_editor_property('settings', p)

    k = akt.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 0))
    kc = k.camera_component
    hoch = math.radians(szene['kamera'][bilder // 2][16])
    kc.set_editor_property('field_of_view', math.degrees(2 * math.atan(math.tan(hoch / 2) * 16 / 9)))
    kc.set_editor_property('aspect_ratio', 16 / 9)
    kc.set_editor_property('constrain_aspect_ratio', True)
    kb = seq.add_possessable(k)
    spuren_setzen(kb, kamerabahn(szene['kamera']) + [[1.0]] * 3, bilder)
    schnitt = (seq.add_track if hasattr(seq, 'add_track') else seq.add_master_track)(unreal.MovieSceneCameraCutTrack).add_section()
    schnitt.set_range(0, bilder)
    schnitt.set_camera_binding_id(seq.get_binding_id(kb) if hasattr(seq, 'get_binding_id') else seq.make_binding_id(kb, unreal.MovieSceneObjectBindingSpace.LOCAL))
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
    lev.save_current_level()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    melde('Szene %s: %d Dinge, %d Bilder' % (name, len(alles), bilder))
    return seq, pfad


def auftrag(queue, name, seq, level, ordner, groesse, fps, nur=None):
    os.makedirs(ordner, exist_ok=True)
    for alt in glob.glob(ordner + '/' + (name + '*.png' if nur is not None else '*.png')):
        os.remove(alt)
    job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
    job.job_name = 'NeonJump_' + name
    job.sequence = unreal.SoftObjectPath(seq.get_path_name())
    job.map = unreal.SoftObjectPath(level + '.' + level.rsplit('/', 1)[1])
    cfg = job.get_configuration()
    aus = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    aus.output_resolution = unreal.IntPoint(*groesse)
    aus.output_directory = unreal.DirectoryPath(ordner)
    aus.file_name_format = name if nur is not None else '{frame_number}'
    aus.zero_pad_frame_numbers = 4
    aus.use_custom_frame_rate = True
    aus.output_frame_rate = unreal.FrameRate(fps, 1)
    if nur is not None:
        aus.use_custom_playback_range = True
        aus.custom_start_frame = nur
        aus.custom_end_frame = nur + 1
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 4
    setze(aa, engine_warm_up_count=48, render_warm_up_count=48, use_camera_cut_for_warm_up=False)


def ende(executor=None, erfolg=True):
    melde('Rendern fertig (%s).' % ('ok' if erfolg else 'mit Fehlern'))
    if '-neonjumpauto' not in unreal.SystemLibrary.get_command_line().lower():
        return
    # Nicht sofort schliessen: laufende Ladevorgänge brauchen ein paar Sekunden, sonst stürzt Unreal beim Beenden ab.
    seit = {'t': 0.0}

    def tick(dt):
        seit['t'] += dt
        if seit['t'] > 5.0:
            unreal.unregister_slate_post_tick_callback(griff)
            unreal.SystemLibrary.quit_editor()
    griff = unreal.register_slate_post_tick_callback(tick)


def main():
    szenen = []
    for d in glob.glob(PAKET + '/*.json'):
        with open(d, encoding='utf-8') as f:
            szenen.append(json.load(f))
    if not szenen:
        raise RuntimeError('Der Ordner «paket» fehlt neben dem Skript: ' + PAKET)
    szenen.sort(key=lambda s: s['nr'])
    melde('Start mit %d Szenen, Unreal %s' % (len(szenen), unreal.SystemLibrary.get_engine_version()))
    try:
        unreal.AssetRegistryHelpers.get_asset_registry().wait_for_completion()
    except Exception:
        pass
    hole([PAKET + '/netze/eich.glb'], ORT + '/Netze')
    b = finde(ORT + '/Netze', 'eich', unreal.StaticMesh).get_bounds().origin
    eich = eichung((b.x, b.y, b.z))
    melde('Achsen: %s' % (eich,))
    hole(sorted(glob.glob(PAKET + '/netze/*.glb')), ORT + '/Netze')
    hole([PAKET + '/' + s['himmel'] for s in szenen], ORT + '/Bilder')
    melde('Netze eingelesen')
    sm = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    n = sm.get_num_uv_channels(finde(ORT + '/Netze', szenen[0]['welt'], unreal.StaticMesh), 0)
    if n < 2:
        raise RuntimeError('Die Netze kamen mit %d statt 2 Texturkoordinaten an, darin steckt die Farbe.' % n)
    stoff, himmel = stoffe()
    fertig = [(s,) + baue(s, eich, stoff, himmel) for s in szenen]
    sub = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    queue = sub.get_queue()
    queue.delete_all_jobs()
    for s, seq, level in fertig:
        auftrag(queue, s['name'], seq, level, '%s/render/%02d_%s' % (ZIEL, s['nr'], s['name']), (BREITE, HOEHE), s['fps'])
    for s, seq, level in fertig:
        auftrag(queue, s['name'], seq, level, ZIEL + '/titelbilder', GROSS, s['fps'], STANDBILD.get(s['name'], s['bilder'] // 2))
    melde('Rendere %d Szenen und %d Titelbilder ...' % (len(fertig), len(fertig)))
    ex = sub.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    if not ex:
        raise RuntimeError('Die Movie Render Queue ist nicht gestartet.')
    _halten.append(ex)
    ex.on_executor_finished_delegate.add_callable(ende)


if os.environ.get('NEONJUMP_TEST') != '1':
    try:
        main()
    except Exception:
        melde('FEHLER\n' + traceback.format_exc())
        ende(erfolg=False)
        raise
