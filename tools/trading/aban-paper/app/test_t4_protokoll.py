"""Integrität und Installation prüfen, ohne Brokerzugriff oder fremden Code auszuführen."""
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import t4_protokoll as P


class ProtocolTest(unittest.TestCase):
    def setUp(self):
        self.source=b'syntax = "proto3";'
        self.generated=b'# fixed generated fixture\n'
        meta=lambda raw:{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
        self.spec={'commit':'a'*40,'source':{'t4/v2/service.proto':meta(self.source)},'generated':{'t4/v2/service_pb2.py':meta(self.generated)}}
        patcher=patch.object(P,'manifest',return_value=self.spec);patcher.start();self.addCleanup(patcher.stop)
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/'protocol'

    def files(self):
        for section,name,raw in [('source','t4/v2/service.proto',self.source),('python','t4/v2/service_pb2.py',self.generated)]:
            target=self.root/section/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)

    def test_missing_files_never_execute(self):
        with patch.object(P.subprocess,'run') as run:
            self.assertFalse(P.protocol_status('python',self.root)['ready'])
        run.assert_not_called()

    def test_valid_files_require_roundtrip(self):
        self.files()
        with patch.object(P.subprocess,'run',return_value=Mock(stdout='{"roundTrip":true}')) as run:
            self.assertTrue(P.protocol_status('python',self.root)['ready'])
        self.assertIn('-I',run.call_args.args[0]);self.assertIn('-B',run.call_args.args[0])

    def test_tampered_source_or_generated_code_never_imported(self):
        for name in ('source/t4/v2/service.proto','python/t4/v2/service_pb2.py'):
            self.files();(self.root/name).write_bytes(b'changed')
            with patch.object(P.subprocess,'run') as run:
                self.assertFalse(P.protocol_status('python',self.root)['ready'])
            run.assert_not_called()

    def test_unverified_init_or_bytecode_is_rejected(self):
        self.files()
        for name in ('python/t4/__init__.py','python/t4/v2/service_pb2.pyc'):
            extra=self.root/name;extra.write_bytes(b'unverified')
            with patch.object(P.subprocess,'run') as run:
                self.assertFalse(P.protocol_status('python',self.root)['ready'])
            run.assert_not_called();extra.unlink()

    def test_symlink_is_rejected(self):
        self.files();extra=self.root/'python/t4/link.py';extra.symlink_to(self.root/'python/t4/v2/service_pb2.py')
        self.assertFalse(P.matches(self.root,self.spec))

    def test_download_mismatch_stops_before_compilation(self):
        opener=Mock();opener.open.return_value=io.BytesIO(b'wrong')
        with patch.object(P.urllib.request,'build_opener',return_value=opener),patch.object(P.subprocess,'run') as run:
            with self.assertRaises(P.ProtocolError):P.prepare_protocol('python',self.root)
            run.assert_not_called()
        self.assertFalse(self.root.exists())

    def test_valid_download_and_generation_are_pinned(self):
        opener=Mock();opener.open.return_value=io.BytesIO(self.source)
        def execute(command,**kwargs):
            if 'grpc_tools.protoc' in command:
                folder=Path(next(arg.split('=',1)[1] for arg in command if arg.startswith('--python_out=')))
                target=folder/'t4/v2/service_pb2.py';target.parent.mkdir(parents=True);target.write_bytes(self.generated)
            return Mock(stdout=json.dumps({'roundTrip':True}))
        with patch.object(P.urllib.request,'build_opener',return_value=opener),patch.object(P.subprocess,'run',side_effect=execute):
            P.prepare_protocol('python',self.root)
        self.assertTrue(P.matches(self.root,self.spec))
        self.assertIn('/'+'a'*40+'/proto/',opener.open.call_args.args[0])

    def test_unexpected_compiler_output_not_installed(self):
        opener=Mock();opener.open.return_value=io.BytesIO(self.source)
        with patch.object(P.urllib.request,'build_opener',return_value=opener),patch.object(P.subprocess,'run'):
            with self.assertRaises(P.ProtocolError):P.prepare_protocol('python',self.root)
        self.assertFalse(self.root.exists())

    def test_ready_installation_never_downloads_again(self):
        self.files()
        with patch.object(P.subprocess,'run',return_value=Mock(stdout='{"roundTrip":true}')),patch.object(P.urllib.request,'build_opener') as opener:
            P.prepare_protocol('python',self.root)
        opener.assert_not_called()

    def test_no_redirects(self):
        self.assertIsNone(P.NoRedirect().redirect_request(None,None,302,'',{},'https://other.invalid'))


if __name__=='__main__':unittest.main()
