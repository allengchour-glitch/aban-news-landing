# Rendert eine fertige Level Sequence (Vorgabe «Beat01») als Clip für das Gitarrenstudio.
# Für Projekte ohne Figur «Lehrer»: nimmt Sequenz, Kameras und Schnitte so, wie sie sind.
#
# In Unreal: Werkzeuge → Python-Skript ausführen… → diese Datei.
# Ergebnis: Bilder in C:\Gitarrenlehrer\render\spielt\0000.png …, danach mp4_machen.bat doppelklicken.
# Am 21.12.2026 in UE 5.9 (Projekt GPStudio) gelaufen: 1280x720, 300 Bilder, 32 s.
# Automatisch: tools/ue5/alles_automatisch.bat startet Unreal mit -GitarreAuto; dann lädt das
# Skript das Level selbst und schliesst Unreal nach dem Rendern.
import os
import shutil
import unreal

SEQUENZ = 'Beat01'        # Name der Level Sequence im Inhaltsbrowser
ZIEL = 'spielt'           # ruhe, spricht, spielt oder lob: welcher Clip im Studio daraus wird
AUSGABE = r'C:\Gitarrenlehrer\render'
FPS = 30


def melde(text):
    unreal.log('[Gitarrenlehrer] ' + text)


def finde_sequenz(name):
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    try:
        reg.wait_for_completion()   # beim Start über die Kommandozeile ist der Index noch nicht fertig
    except Exception:
        pass
    try:
        daten = reg.get_assets_by_class(unreal.TopLevelAssetPath('/Script/LevelSequence', 'LevelSequence'))
    except Exception:
        daten = reg.get_assets_by_class('LevelSequence')
    treffer = [d for d in daten if str(d.asset_name) == name]
    if not treffer:
        raise RuntimeError('Keine Level Sequence mit dem Namen %s gefunden. Oben im Skript SEQUENZ anpassen.' % name)
    # In GPStudio liegt Beat01 je Durchgang (/Game/Groove/Take01, Take02 ...): den neuesten nehmen.
    treffer.sort(key=lambda d: str(d.package_name))
    if len(treffer) > 1:
        melde('Mehrere Sequenzen heissen %s, nehme die neueste: %s' % (name, treffer[-1].package_name))
    return treffer[-1].get_asset()


def aktuelles_level():
    welt = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if not welt:
        raise RuntimeError('Kein Level offen. Bitte zuerst das Level «Studio» öffnen.')
    return welt.get_path_name()


AUTO = '-gitarreauto' in unreal.SystemLibrary.get_command_line().lower()
_halten = []   # Referenz auf den Executor, damit Python ihn nicht vorzeitig aufräumt


def level_zur_sequenz(seq):
    # GPStudio legt Level und Sequenz in denselben Ordner (/Game/Groove/Take02/Studio, .../Beat01).
    ordner = seq.get_path_name().rsplit('/', 1)[0]
    kandidat = ordner + '/Studio'
    if unreal.EditorAssetLibrary.does_asset_exist(kandidat):
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(kandidat)
        return kandidat + '.Studio'
    return aktuelles_level()


def fertig(executor, erfolg):
    melde('Rendern fertig (%s).' % ('ok' if erfolg else 'mit Fehlern'))
    if AUTO:
        # Nicht sofort schliessen: laufende Ladevorgänge (Ton-Streaming) brauchen ein paar Sekunden,
        # sonst stürzt Unreal beim Beenden ab (Assertion NumberOfLoadsInFlight == 0).
        warte = {'t': 0.0}

        def tick(dt):
            warte['t'] += dt
            if warte['t'] > 5.0:
                unreal.unregister_slate_post_tick_callback(griff)
                unreal.SystemLibrary.quit_editor()
        griff = unreal.register_slate_post_tick_callback(tick)


def main():
    seq = finde_sequenz(SEQUENZ)
    level = level_zur_sequenz(seq) if AUTO else aktuelles_level()
    ordner = os.path.join(AUSGABE, ZIEL)
    if os.path.isdir(ordner):
        shutil.rmtree(ordner)      # alte Bilder weg, sonst landen sie im Clip
    os.makedirs(ordner)

    sub = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
    queue = sub.get_queue()
    queue.delete_all_jobs()
    job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
    job.job_name = 'Gitarrenstudio_' + ZIEL
    job.sequence = unreal.SoftObjectPath(seq.get_path_name())
    job.map = unreal.SoftObjectPath(level)
    cfg = job.get_configuration()
    aus = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    aus.output_resolution = unreal.IntPoint(1280, 720)
    aus.output_directory = unreal.DirectoryPath(ordner.replace('\\', '/'))
    aus.file_name_format = '{frame_number}'
    aus.zero_pad_frame_numbers = 4
    aus.use_custom_frame_rate = True
    aus.output_frame_rate = unreal.FrameRate(FPS, 1)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.spatial_sample_count = 4
    melde('Rendere %s aus Level %s nach %s ...' % (SEQUENZ, level, ordner))
    ausfuehrer = sub.render_queue_with_executor(unreal.MoviePipelinePIEExecutor)
    if ausfuehrer:
        _halten.append(ausfuehrer)
        ausfuehrer.on_executor_finished_delegate.add_callable(fertig)
    melde('Läuft. Wenn das Render-Fenster fertig ist: mp4_machen.bat doppelklicken.')


main()
