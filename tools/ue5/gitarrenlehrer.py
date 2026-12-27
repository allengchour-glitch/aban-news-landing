"""Gitarrenlehrer-Clips automatisch aus Unreal Engine 5 rendern.

Im Unreal-Editor: Tools > Execute Python Script... > diese Datei.
(Vorher einmal: Edit > Plugins > «Python Editor Script Plugin» und «Movie Render Queue» an, Neustart.)

Voraussetzung (einmal von Hand, siehe docs/GITARRE-UE5-ANLEITUNG.md):
  - ein Level mit dem Lehrer (MetaHuman), der Gitarre und einer Cine Camera,
  - vier Animationen (Ruhe, Spricht, Spielt, Lob) als Animation Sequence für das Skelett des Lehrers.
Das Skript legt je Clip eine Level Sequence an (Animation + Kamera), stellt alle vier in die
Movie Render Queue und rendert PNG-Bilder nach AUSGABE/<clip>/. Danach mp4_machen.bat starten.

Nicht auf einem echten Unreal-Projekt getestet (in der Cloud gibt es kein Unreal). Bei einer
Fehlermeldung den Text an Claude geben.
"""
import os
import unreal

# ---------- Einstellungen: an dein Projekt anpassen ----------
LEVEL = '/Game/Gitarrenlehrer/Studio'          # Level mit Lehrer, Gitarre, Kamera
LEHRER = 'Lehrer'                               # Name des Lehrers im Outliner
KAMERA = 'Kamera'                               # Name der Cine Camera im Outliner
ANIMATIONEN = {                                 # Animation Sequence je Clip
    'ruhe': '/Game/Gitarrenlehrer/Anim/Ruhe',
    'spricht': '/Game/Gitarrenlehrer/Anim/Spricht',
    'spielt': '/Game/Gitarrenlehrer/Anim/Spielt',
    'lob': '/Game/Gitarrenlehrer/Anim/Lob',
}
SEKUNDEN = {'ruhe': 8, 'spricht': 10, 'spielt': 8, 'lob': 3}
ORDNER = '/Game/Gitarrenlehrer/Clips'          # hier entstehen die Level Sequences
AUSGABE = 'C:/Gitarrenlehrer/render'           # PNG-Bilder je Clip
FPS = 30
# --------------------------------------------------------------


def melde(text):
    unreal.log('[Gitarrenlehrer] ' + text)
    print('[Gitarrenlehrer] ' + text)


def finde_actor(name):
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    for a in actors:
        if a.get_actor_label() == name:
            return a
    raise RuntimeError('Im Level fehlt ein Objekt namens «%s» (Outliner-Name prüfen).' % name)


def koerper(lehrer):
    teile = lehrer.get_components_by_class(unreal.SkeletalMeshComponent)
    if not teile:
        raise RuntimeError('Der Lehrer hat kein Skeletal Mesh.')
    for t in teile:
        if 'body' in t.get_name().lower():
            return t
    return teile[0]


def neue_sequenz(name):
    pfad = ORDNER + '/Lehrer_' + name
    if unreal.EditorAssetLibrary.does_asset_exist(pfad):
        unreal.EditorAssetLibrary.delete_asset(pfad)
    werkzeug = unreal.AssetToolsHelpers.get_asset_tools()
    return werkzeug.create_asset('Lehrer_' + name, ORDNER, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())


def spur(seq_or_binding, klasse):
    # Ab UE 5.2 heisst es add_track, davor add_master_track.
    if hasattr(seq_or_binding, 'add_track'):
        return seq_or_binding.add_track(klasse)
    return seq_or_binding.add_master_track(klasse)


def bindung_id(seq, bindung):
    if hasattr(seq, 'get_binding_id'):
        return seq.get_binding_id(bindung)
    return seq.make_binding_id(bindung, unreal.MovieSceneObjectBindingSpace.LOCAL)


def baue(name, lehrer, kamera):
    anim = unreal.load_asset(ANIMATIONEN[name])
    if not anim:
        raise RuntimeError('Animation fehlt: ' + ANIMATIONEN[name])
    bilder = SEKUNDEN[name] * FPS
    seq = neue_sequenz(name)
    seq.set_display_rate(unreal.FrameRate(FPS, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(bilder)
    # Animation auf den Körper (Abschnitt länger als die Animation = sie wiederholt sich).
    teil = seq.add_possessable(koerper(lehrer))
    abschnitt = teil.add_track(unreal.MovieSceneSkeletalAnimationTrack).add_section()
    abschnitt.set_range(0, bilder)
    werte = abschnitt.get_editor_property('params')
    werte.set_editor_property('animation', anim)
    abschnitt.set_editor_property('params', werte)
    # Kamera
    kam = seq.add_possessable(kamera)
    schnitt = spur(seq, unreal.MovieSceneCameraCutTrack).add_section()
    schnitt.set_range(0, bilder)
    schnitt.set_camera_binding_id(bindung_id(seq, kam))
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
    melde('Sequenz %s: %d Bilder' % (name, bilder))
    return seq


def in_warteschlange(sequenzen):
    sub = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    queue = sub.get_queue()
    queue.delete_all_jobs()
    for name, seq in sequenzen.items():
        job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
        job.job_name = 'Lehrer_' + name
        job.sequence = unreal.SoftObjectPath(seq.get_path_name())
        job.map = unreal.SoftObjectPath(LEVEL)
        cfg = job.get_configuration()
        aus = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
        aus.output_resolution = unreal.IntPoint(1280, 720)
        aus.output_directory = unreal.DirectoryPath(os.path.join(AUSGABE, name).replace('\\', '/'))
        aus.file_name_format = '{frame_number}'
        aus.zero_pad_frame_numbers = 4
        aus.use_custom_frame_rate = True
        aus.output_frame_rate = unreal.FrameRate(FPS, 1)
        cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
        cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
        aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
        aa.spatial_sample_count = 4
    melde('Rendere %d Clips nach %s ...' % (len(sequenzen), AUSGABE))
    sub.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)


def main():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(LEVEL)
    lehrer, kamera = finde_actor(LEHRER), finde_actor(KAMERA)
    sequenzen = {name: baue(name, lehrer, kamera) for name in ANIMATIONEN}
    in_warteschlange(sequenzen)
    melde('Läuft. Wenn das Render-Fenster fertig ist: mp4_machen.bat doppelklicken.')


main()
