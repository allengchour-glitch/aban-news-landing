"""Vorbereitung ohne Brokerzugang oder echte Installation im Test prüfen."""
import json
import io
import urllib.error
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import t4_vorbereiten as T


class PreparationTest(unittest.TestCase):
    def setUp(self):
        patcher=patch.object(T,'prepare_protocol')
        patcher.start();self.addCleanup(patcher.stop)

    def test_missing_environment_never_executes(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(T.subprocess,'run') as run:
            result=T.setup_status(Path(directory))
        self.assertFalse(result['runtimeReady']);self.assertFalse(result['connected'])
        self.assertFalse(result['ordersEnabled']);run.assert_not_called()

    def probe(self,output=None,error=None):
        with tempfile.TemporaryDirectory() as directory:
            python=T.interpreter(Path(directory));python.parent.mkdir();python.touch()
            try:
                report=json.loads(output)
                if isinstance(report,dict):
                    report.setdefault('prefix',directory);output=json.dumps(report)
            except (ValueError,TypeError):
                pass
            with patch.object(T.subprocess,'run',return_value=Mock(stdout=output),side_effect=error) as run:
                result=T.setup_status(Path(directory))
                self.assertIn('-I',run.call_args.args[0])
                self.assertIn('-B',run.call_args.args[0])
                self.assertEqual(run.call_args.kwargs['timeout'],10)
                return result

    def test_packages_do_not_imply_schema_certification_or_connection(self):
        result=self.probe(json.dumps({'packages':T.EXPECTED,'isolated':True,'pythonVersion':'3.12.0'}))
        self.assertTrue(result['runtimeReady'])
        for key in ('connected','ordersEnabled','schemaReady','certified'):
            self.assertFalse(result[key])
        self.assertEqual(result['environment'],'simulator')

    def test_bad_or_wrong_versions_not_ready(self):
        for text in ('bad','{}','{"websockets":"old","protobuf":"7.36.2"}'):
            self.assertFalse(self.probe(text)['runtimeReady'])

    def test_probe_errors_do_not_expose_raw_output(self):
        result=self.probe(error=subprocess.TimeoutExpired('private-data',10))
        self.assertFalse(result['runtimeReady'])
        self.assertEqual(result['runtimeIssue'],'probe-timeout')
        self.assertNotIn('private-data',json.dumps(result))

    def test_wrong_packages_and_nonisolated_environment_have_distinct_causes(self):
        cases=[({'packages':{},'isolated':True},'wrong-packages'),
               ({'packages':T.EXPECTED,'isolated':False},'not-isolated')]
        for report,expected in cases:
            result=self.probe(json.dumps(report))
            self.assertEqual(result['runtimeIssue'],expected)
            self.assertEqual(result['checks'][0]['state'],'error')

    def test_existing_terminal_reused_without_start_or_private_reads(self):
        opener=Mock()
        opener.open.return_value=io.BytesIO(json.dumps({'broker':'plus500-futures','apiVersion':2,'connected':False,'ordersEnabled':False}).encode())
        with patch.object(T.urllib.request,'build_opener',return_value=opener),patch.object(T.subprocess,'run') as run,patch.object(T.webbrowser,'open') as browser:
            self.assertEqual(T.start_terminal(),0)
        run.assert_not_called();browser.assert_called_once_with('http://127.0.0.1:8784/#plus500-setup')
        self.assertEqual(opener.open.call_args.args[0],'http://127.0.0.1:8784/api/plus500/setup')

    def test_only_refused_connection_starts_server(self):
        for reason,starts in [(ConnectionRefusedError(111,'refused'),True),(TimeoutError(),False)]:
            opener=Mock();opener.open.side_effect=urllib.error.URLError(reason)
            with patch.object(T.urllib.request,'build_opener',return_value=opener),patch.object(T.subprocess,'run',return_value=Mock(returncode=0)) as run:
                if starts:
                    self.assertEqual(T.start_terminal(),0)
                    self.assertIn('--ohne-autobot',run.call_args.args[0])
                    self.assertNotIn('--autobot-starten',run.call_args.args[0])
                else:
                    with self.assertRaises(T.PreparationError):T.start_terminal()
                    run.assert_not_called()

    def test_wrong_service_and_oversized_response_never_start(self):
        for raw in (b'{}',b' '*32769,b'not-json'):
            opener=Mock();opener.open.return_value=io.BytesIO(raw)
            with patch.object(T.urllib.request,'build_opener',return_value=opener),patch.object(T.subprocess,'run') as run:
                with self.assertRaises(T.PreparationError):T.start_terminal()
                run.assert_not_called()

    def test_no_redirects(self):
        self.assertIsNone(T.NoRedirect().redirect_request(None,None,302,'',{},'https://other.invalid'))

    def test_windows_interpreter_path(self):
        with patch.object(T.sys,'platform','win32'):
            self.assertEqual(T.interpreter(Path('example')),Path('example/Scripts/python.exe'))

    def test_install_stays_isolated_and_checks_result(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(T,'VENV',Path(directory)/'env'):
            with patch.object(T.venv,'EnvBuilder') as builder,patch.object(T.subprocess,'run') as run, \
                    patch.object(T,'setup_status',return_value={'runtimeReady':True}),patch.object(T,'verify_environment'):
                T.install(repair=True)
            builder.return_value.create.assert_called_once_with(T.VENV)
            calls=[c.args[0] for c in run.call_args_list]
            self.assertEqual(calls[0][0],str(T.interpreter()))
            self.assertIn('--force-reinstall',calls[0]);self.assertIn('--only-binary=:all:',calls[0]);self.assertIn('https://pypi.org/simple',calls[0])
            self.assertEqual(calls[1][1:],['-m','pip','--isolated','check'])

    def test_existing_interpreter_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(T,'VENV',Path(directory)):
            python=T.interpreter();python.parent.mkdir();python.touch()
            with patch.object(T.venv,'EnvBuilder') as builder,patch.object(T.subprocess,'run'), \
                    patch.object(T,'setup_status',return_value={'runtimeReady':True}),patch.object(T,'verify_environment'):
                T.install()
            builder.assert_not_called()

    def test_environment_creation_failure_is_actionable(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(T,'VENV',Path(directory)/'env'), \
                patch.object(T.venv,'EnvBuilder') as builder,patch.object(T.subprocess,'run') as run:
            builder.return_value.create.side_effect=PermissionError('private-path')
            with self.assertRaisesRegex(T.PreparationError,'Schreibrechte'):T.install()
            run.assert_not_called()

    def test_install_and_dependency_failures_are_distinct(self):
        for failures,phrase in [([subprocess.CalledProcessError(1,'private')],'Paketinstallation'),
                                ([Mock(),subprocess.CalledProcessError(1,'private')],'Paketabhängigkeiten')]:
            with tempfile.TemporaryDirectory() as directory,patch.object(T,'VENV',Path(directory)),patch.object(T.venv,'EnvBuilder'), \
                    patch.object(T.subprocess,'run',side_effect=failures),patch.object(T,'verify_environment'), \
                    patch.object(T,'setup_status',return_value={'runtimeReady':False}):
                with self.assertRaisesRegex(T.PreparationError,phrase) as error:T.install()
                self.assertNotIn('private',str(error.exception))

    def test_nonisolated_environment_never_runs_pip(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(T,'VENV',Path(directory)):
            python=T.interpreter();python.parent.mkdir();python.touch()
            (T.VENV/'pyvenv.cfg').write_text('home = example')
            report={'isolated':False,'prefix':directory,'version':[3,12,0]}
            with patch.object(T.subprocess,'run',return_value=Mock(stdout=json.dumps(report))) as run, \
                    patch.object(T,'setup_status',return_value={'runtimeReady':False,'runtimeDetail':'Nicht isoliert'}):
                with self.assertRaises(T.PreparationError):T.install()
            self.assertFalse(any('pip' in c.args[0] for c in run.call_args_list))

    def test_ready_environment_never_downloads_packages(self):
        with patch.object(T,'verify_environment'),patch.object(T,'setup_status',return_value={'runtimeReady':True}), \
                patch.object(T.subprocess,'run') as run,patch.object(T.venv,'EnvBuilder'):
            T.install()
        self.assertEqual(run.call_count,1)
        self.assertEqual(run.call_args.args[0][-1],'check')
        self.assertNotIn('install',run.call_args.args[0])

    def test_missing_venv_config_never_executes(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(T,'VENV',Path(directory)),patch.object(T.subprocess,'run') as run:
            with self.assertRaisesRegex(T.PreparationError,'pyvenv.cfg'):T.verify_environment()
            run.assert_not_called()

    def test_environment_identity_and_python_version_checked(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(T,'VENV',Path(directory)):
            (T.VENV/'pyvenv.cfg').write_text('home = example')
            for prefix,version,valid in [(directory,[3,12,0],True),('/wrong-place',[3,12,0],False),(directory,[3,9,1],False)]:
                with patch.object(T.subprocess,'run',return_value=Mock(stdout=json.dumps({'isolated':True,'prefix':prefix,'version':version}))):
                    if valid:T.verify_environment()
                    else:
                        with self.assertRaises(T.PreparationError):T.verify_environment()

    def test_no_start_without_successful_preparation(self):
        with patch.object(T.sys,'argv',['t4_vorbereiten.py','--starten']), \
                patch.object(T,'setup_status',return_value={'runtimeReady':False}),patch.object(T.subprocess,'run') as run:
            with self.assertRaises(RuntimeError):T.main()
            run.assert_not_called()


class RuntimeTargetTest(unittest.TestCase):
    release=Path('/opt/aban-paper/releases')/('a'*40)

    def test_only_installed_linux_release_uses_fixed_state_directory(self):
        for platform,root,mode in [('linux',self.release,'server'),('linux',Path('/opt/aban-paper/releases/not-a-release'),'local'),
                                   ('linux',Path('/home/example/bot'),'local'),('win32',self.release,'local'),('darwin',self.release,'local')]:
            with self.subTest(platform=platform,root=root),patch.object(T,'ROOT',root),patch.object(T.sys,'platform',platform):
                self.assertEqual(T.setup_context()['setupMode'],mode)
                self.assertEqual(T.runtime_directory(),T.SERVER_RUNTIME if mode=='server' else T.VENV)
                if platform!='win32':self.assertNotIn('.bat',T.setup_context()['setupHint'])
                if mode=='server':self.assertEqual(T.interpreter(),Path('/var/lib/aban-paper/t4-runtime/bin/python'))

    def test_server_status_does_not_create_runtime_or_start_any_process(self):
        with tempfile.TemporaryDirectory() as folder:
            target=Path(folder)/'t4-runtime'
            with patch.object(T,'ROOT',self.release),patch.object(T.sys,'platform','linux'),patch.object(T,'SERVER_RUNTIME',target), \
                    patch.object(T.subprocess,'run') as run,patch.object(T.venv,'EnvBuilder') as builder:
                result=T.setup_status()
            self.assertFalse(target.exists());run.assert_not_called();builder.assert_not_called()
            self.assertEqual(result['platform'],'linux');self.assertEqual(result['setupMode'],'server')
            self.assertIn('PLUS500-VORBEREITEN.sh',result['setupHint'])
            self.assertEqual(result['runtimeIssue'],'missing-environment')
            for field in ('runtimeReady','connected','ordersEnabled','certified'):self.assertIs(result[field],False)

    def test_server_install_targets_state_and_reads_requirements_from_release(self):
        with tempfile.TemporaryDirectory() as folder:
            target=Path(folder)/'t4-runtime'
            with patch.object(T,'ROOT',self.release),patch.object(T.sys,'platform','linux'),patch.object(T,'SERVER_RUNTIME',target), \
                    patch.object(T.venv,'EnvBuilder') as builder,patch.object(T.subprocess,'run') as run, \
                    patch.object(T,'verify_environment'),patch.object(T,'setup_status',return_value={'runtimeReady':True}), \
                    patch.object(T,'prepare_protocol') as protocol:
                T.install(repair=True)
            builder.return_value.create.assert_called_once_with(target)
            commands=[call.args[0] for call in run.call_args_list]
            self.assertEqual(commands[0][0],str(target/'bin/python'))
            self.assertEqual(commands[0][-2:],['-r',str(self.release/'t4-requirements.txt')])
            protocol.assert_called_once_with(target/'bin/python',target/'t4-protocol')

    def test_server_environment_requires_exact_state_prefix(self):
        with tempfile.TemporaryDirectory() as folder:
            target=Path(folder);(target/'pyvenv.cfg').write_text('home = example')
            with patch.object(T,'ROOT',self.release),patch.object(T.sys,'platform','linux'),patch.object(T,'SERVER_RUNTIME',target):
                for prefix,valid in [(str(target),True),(str(self.release/'.venv-t4'),False)]:
                    with self.subTest(prefix=prefix),patch.object(T.subprocess,'run',return_value=Mock(stdout=json.dumps({'isolated':True,'prefix':prefix,'version':[3,12,0]}))):
                        if valid:T.verify_environment()
                        else:
                            with self.assertRaises(T.PreparationError):T.verify_environment()

    def test_runtime_symlink_never_executes_or_installs(self):
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder);real=base/'real';real.mkdir();link=base/'linked';link.symlink_to(real,target_is_directory=True)
            for target in (link,link/'nested'):
                with self.subTest(target=target),patch.object(T,'VENV',target),patch.object(T.subprocess,'run') as run,patch.object(T.venv,'EnvBuilder') as builder:
                    result=T.setup_status()
                    self.assertEqual(result['runtimeIssue'],'unsafe-runtime-path')
                    with self.assertRaises(T.PreparationError):T.install()
                    with self.assertRaises(T.PreparationError):T.verify_environment()
                    run.assert_not_called();builder.assert_not_called()

    def test_server_never_starts_second_local_terminal(self):
        with patch.object(T,'ROOT',self.release),patch.object(T.sys,'platform','linux'), \
                patch.object(T.urllib.request,'build_opener') as opener,patch.object(T.subprocess,'run') as run,patch.object(T.webbrowser,'open') as browser:
            with self.assertRaisesRegex(T.PreparationError,'Kein zweiter'):T.start_terminal()
            opener.assert_not_called();run.assert_not_called();browser.assert_not_called()


if __name__=='__main__':unittest.main()
