"""Künstliche Protobuf-/Socket-Prüfungen; niemals Netzwerk oder echte Zugangsdaten."""
import asyncio
import json
import unittest
from unittest.mock import AsyncMock,patch

import t4_simulator_probe as P


class ConfigurationTests(unittest.TestCase):
    def test_default_never_loads_runtime_or_connects_and_redacts_credentials(self):
        with patch.object(P,'load_protocol') as load,patch.object(P,'connect_once') as connect:
            report=P.main([],env={'T4_SIM_API_KEY':'PRIVATE_TEST_KEY'})
        self.assertEqual(report['result'],'NOT_CONNECTED');self.assertTrue(report['credentialsConfigured'])
        self.assertNotIn('PRIVATE',json.dumps(report));load.assert_not_called();connect.assert_not_called()

    def test_connect_requires_credentials_before_runtime(self):
        with patch.object(P,'load_protocol') as load:
            report=P.main(['--connect'],env={})
        self.assertEqual(report['code'],'SIMULATOR_CREDENTIALS_REQUIRED');load.assert_not_called()

    def test_auth_methods_are_explicit_and_mutually_exclusive(self):
        user={variable:'SYNTHETIC' for variable in P.USER_FIELDS.values()}
        self.assertEqual(set(P.credentials(user)),set(P.USER_FIELDS))
        with self.assertRaisesRegex(P.ProbeError,'ONE_AUTHENTICATION'):P.credentials({**user,P.KEY:'SYNTHETIC'})
        with self.assertRaises(P.ProbeError):P.credentials({'T4_SIM_USERNAME':'SYNTHETIC'})

    def test_unexpected_errors_never_expose_provider_text(self):
        with patch.object(P,'load_protocol',side_effect=RuntimeError('PRIVATE PROVIDER TEXT')):
            report=P.main(['--connect'],env={P.KEY:'SYNTHETIC'})
        self.assertEqual(report['result'],'FAILED');self.assertNotIn('PRIVATE',json.dumps(report))
        self.assertFalse(report['connected']);self.assertFalse(report['ordersEnabled'])


class SessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol,cls.enums=P.load_protocol()

    def frame(self,kind):
        message=self.protocol.ServerMessage();getattr(message,kind).SetInParent();return message

    def frames(self):
        login=self.frame('login_response');login.login_response.session_id='PRIVATE_SESSION'
        login.login_response.accounts.add(account_id='PRIVATE_ACCOUNT')
        ack=self.frame('account_subscribe_response');ack.account_subscribe_response.success=True
        snapshot=self.frame('account_snapshot');snapshot.account_snapshot.account_id='PRIVATE_ACCOUNT'
        update=snapshot.account_snapshot.messages.add().account_update;update.account_id='PRIVATE_ACCOUNT';update.balance=123.45
        snapshot.account_snapshot.messages.add().order_status.SetInParent()
        return [login,ack,snapshot]

    def session(self,frames,account=None):
        socket=AsyncMock();socket.recv.side_effect=[m.SerializeToString() if hasattr(m,'SerializeToString') else m for m in frames]
        result=asyncio.run(P.read_session(socket,self.protocol,self.enums,{'api_key':'PRIVATE_TEST_KEY'},account))
        return result,[self.protocol.ClientMessage.FromString(c.args[0]) for c in socket.send.call_args_list]

    def test_login_and_one_account_snapshot_without_private_values_or_orders(self):
        result,sent=self.session(self.frames())
        self.assertEqual(result['result'],'SIMULATOR_SNAPSHOT_RECEIVED')
        self.assertEqual([m.WhichOneof('payload') for m in sent],['login_request','account_subscribe'])
        self.assertEqual(list(sent[1].account_subscribe.account_id),['PRIVATE_ACCOUNT'])
        self.assertFalse(sent[1].account_subscribe.subscribe_all_accounts)
        self.assertEqual(result['snapshotMessages'],2);self.assertEqual(result['unsupportedMessages'],1)
        self.assertFalse(result['accountDataComplete']);self.assertFalse(result['marketDataConfirmed'])
        self.assertNotIn('PRIVATE',json.dumps(result));self.assertNotIn('123.45',json.dumps(result))

    def test_empty_or_rejected_login_never_subscribes(self):
        for login in [self.frame('login_response'),self.frames()[0]]:
            login.login_response.result=self.enums.LOGIN_RESULT_UNAUTHORIZED
            with self.assertRaisesRegex(P.ProbeError,'LOGIN_REJECTED'):self.session([login])

    def test_multiple_accounts_require_explicit_selection(self):
        frames=self.frames();frames[0].login_response.accounts.add(account_id='OTHER')
        with self.assertRaisesRegex(P.ProbeError,'SELECT_ONE'):self.session(frames)
        result,sent=self.session(frames,'PRIVATE_ACCOUNT');self.assertTrue(result['loginConfirmed'])
        with self.assertRaisesRegex(P.ProbeError,'NOT_AUTHORIZED'):self.session(frames,'WRONG')

    def test_snapshot_requires_matching_ack_and_account(self):
        frames=self.frames()
        with self.assertRaisesRegex(P.ProbeError,'SUBSCRIPTION_NOT_CONFIRMED'):self.session([frames[0],frames[2]])
        frames=self.frames();frames[1].account_subscribe_response.errors.append('PRIVATE ERROR')
        with self.assertRaisesRegex(P.ProbeError,'SUBSCRIPTION_REJECTED'):self.session(frames)
        frames=self.frames();frames[2].account_snapshot.account_id='OTHER';del frames[2].account_snapshot.messages[:]
        with self.assertRaisesRegex(P.ProbeError,'SNAPSHOT_MISMATCH'):self.session(frames)

    def test_malformed_and_oversized_frames_fail_closed(self):
        for raw in ('text',b'',b'\xff',b'x'*(P.MAX_FRAME+1)):
            with self.subTest(raw_type=type(raw).__name__),self.assertRaises(P.ProbeError):self.session([raw])

    def test_outbound_order_is_rejected_before_socket_send(self):
        message=self.protocol.ClientMessage();message.order_submit.SetInParent();socket=AsyncMock()
        with self.assertRaisesRegex(P.ProbeError,'OUTBOUND_MESSAGE_REFUSED'):
            asyncio.run(P.send_readonly(socket,message))
        socket.send.assert_not_called()

    def test_transport_fixes_endpoint_disables_proxies_redirects_and_closes(self):
        socket=AsyncMock();socket.recv.side_effect=[message.SerializeToString() for message in self.frames()]
        calls=[];closed=[];redirect_error=RuntimeError('synthetic redirect')
        class Transport:
            def __init__(self,uri,**kwargs):calls.append((uri,kwargs));self.error=self.process_redirect(redirect_error)
            async def __aenter__(self):
                self_test.assertIs(self.error,redirect_error)
                return socket
            async def __aexit__(self,*args):closed.append(True)
        self_test=self
        with patch('websockets.asyncio.client.connect',Transport):
            report=asyncio.run(P.connect_once(self.protocol,self.enums,{'api_key':'SYNTHETIC'},None))
        self.assertTrue(report['accountSnapshotReceived']);self.assertEqual(closed,[True])
        self.assertEqual(calls[0][0],'wss://wss-sim.t4login.com/v2')
        self.assertIsNone(calls[0][1]['proxy']);self.assertIsNone(calls[0][1]['compression'])
        self.assertEqual(calls[0][1]['max_size'],P.MAX_FRAME)
        self.assertEqual(calls[0][1]['open_timeout'],10)

    def test_overall_deadline_cancels_silent_socket_and_closes_without_retry(self):
        socket=AsyncMock();closed=[];opened=[]
        async def silent():await asyncio.sleep(60)
        socket.recv.side_effect=silent
        class Transport:
            def __init__(self,*args,**kwargs):opened.append(True)
            async def __aenter__(self):return socket
            async def __aexit__(self,*args):closed.append(True)
        with patch('websockets.asyncio.client.connect',Transport),patch.object(P,'TIMEOUT',0.01):
            with self.assertRaisesRegex(P.ProbeError,'PROBE_TIMEOUT'):
                asyncio.run(P.connect_once(self.protocol,self.enums,{'api_key':'SYNTHETIC'},None))
        self.assertEqual(opened,[True]);self.assertEqual(closed,[True])


if __name__=='__main__':unittest.main()
