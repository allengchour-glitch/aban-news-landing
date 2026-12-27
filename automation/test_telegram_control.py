"""Button-Freigabe mit synthetischen Telegram-Antworten prüfen."""
from contextlib import redirect_stdout
from datetime import date, datetime, timezone
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import telegram_control as C
import telegram_post as P


OWNER = 1234
CHANNEL = 'fixture-channel'
NOW = 1797861600
MESSAGE_ID = 18
BOT_ID = 321
BOT = {'id': BOT_ID, 'is_bot': True}


def draft(item_id='one', text='Bestätigter Text', **fields):
    return {'id': item_id, 'status': 'ready', 'text': text, **fields}


def sender(user=OWNER):
    return {'id': user, 'is_bot': False}


def private_message(chat=OWNER, *, message_id=MESSAGE_ID, kind='private'):
    return {'message_id': message_id, 'date': NOW, 'chat': {'id': chat, 'type': kind}, 'from': BOT}


def response(_token, method, **params):
    if method == 'getMe':
        return BOT
    if method == 'sendMessage' and params['chat_id'] == OWNER:
        return private_message()
    if method == 'sendMessage':
        return {'message_id': 501}
    return True


class QueueTests(unittest.TestCase):
    def test_queue_uses_only_unique_ready_due_rows(self):
        rows = [
            {**draft('skipped'), 'status': 'skipped'},
            {**draft('posted'), 'status': 'posted'},
            draft('future', date='2026-12-22'),
            draft('invalid', date='2026-12-21T00:00:00'),
            draft('duplicate'), draft('duplicate'),
            draft('first', date='2026-12-21'), draft('second'),
        ]
        today = date(2026, 12, 21)
        self.assertEqual(P.next_due(rows, today=today)['id'], 'first')
        self.assertEqual(P.next_due(rows, excluded={'first'}, today=today)['id'], 'second')
        self.assertIsNone(P.next_due(rows, selected_id='duplicate', today=today))
        self.assertIsNone(P.next_due(rows, selected_id='future', today=today))


class ControllerTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.state = self.root / 'state'
        self.db = C.open_state(self.state)
        self.addCleanup(lambda: self.db.close())
        self.queue = self.root / 'queue.json'
        self.write_queue(draft())
        self.controller = C.Controller(self.db, 'synthetic-token', OWNER, CHANNEL, self.queue)
        self.client = self.enterContext(patch.object(C, 'api', side_effect=response))
        self.enterContext(patch.object(C.time, 'time', return_value=NOW))

    def write_queue(self, *items):
        self.queue.write_text(json.dumps(items), encoding='utf-8')

    def press(self, action, *, author=OWNER, message=None):
        self.controller.handle({
            'callback_query': {
                'id': 'callback',
                'from': sender(author),
                'message': private_message() if message is None else message,
                'data': action,
            },
        })

    def preview(self):
        if self.db.execute('SELECT COUNT(*) FROM menu').fetchone()[0] == 0:
            self.controller.handle({'message': {**private_message(), 'text': '/start', 'from': sender()}})
            self.client.reset_mock()
        self.press(C.MENU)
        method = next(call for call in reversed(self.client.call_args_list)
                      if call.args[1] == 'editMessageText')
        return json.loads(method.kwargs['reply_markup'])['inline_keyboard'][0][0]['callback_data']

    def sends(self):
        return [call.kwargs for call in self.client.call_args_list if call.args[1] == 'sendMessage']

    def test_only_fresh_private_owner_start_opens_menu(self):
        for fields in [{'text': '/post'}, {'text': '/next'}, {'from': sender(OWNER + 1)},
                       {'date': NOW - 9990}, {'forward_origin': {'type': 'user'}},
                       {'forward_from': sender(OWNER + 1)}, {'is_automatic_forward': True}]:
            self.controller.handle({'message': {**private_message(), 'text': '/start',
                                                'from': sender(), **fields}})
        self.client.assert_not_called()
        self.controller.handle({'message': {**private_message(), 'text': '/start', 'from': sender()}})
        self.assertEqual(len(self.sends()), 1)
        message, = self.sends()
        self.assertEqual(message['chat_id'], OWNER)
        self.assertEqual(json.loads(message['reply_markup'])['inline_keyboard'][0][0]['callback_data'], C.MENU)
        self.assertEqual(self.db.execute('SELECT * FROM menu').fetchone(), (BOT_ID, OWNER, MESSAGE_ID))

    def test_button_shows_exact_text_then_publishes_once_even_after_reopen(self):
        content = 'Kompletter Vorschautext\n\n' + ('ä' * 1200)
        self.write_queue(draft(text=content), draft('two', 'Unveröffentlichter Text'))
        token = self.preview()
        self.assertTrue(token.startswith(C.PUBLISH))
        self.assertEqual(self.client.call_args.kwargs['text'], 'Vorschau\n\n' + content)
        self.assertEqual(self.sends(), [])
        self.press(token)
        post, = self.sends()
        self.assertEqual((post['chat_id'], post['text']), (CHANNEL, content))
        self.db.close()
        self.db = C.open_state(self.state)
        self.controller.db = self.db
        self.press(token)
        self.assertEqual(len(self.sends()), 1)
        self.assertEqual(self.db.execute('SELECT status, telegram_message_id FROM delivery').fetchone(),
                         ('posted', 501))
        self.assertNotEqual(self.preview(), token)
        self.assertEqual(self.client.call_args.kwargs['text'], 'Vorschau\n\nUnveröffentlichter Text')

    def test_rejects_nonowner_nonprivate_expired_wrong_message_and_changed_content(self):
        action = self.preview()
        for foreign in [
            {'author': OWNER + 1},
            {'message': private_message(OWNER + 1)},
            {'message': private_message(kind='group')},
            {'message': private_message(message_id=MESSAGE_ID + 1)},
            {'message': {**private_message(), 'date': 0}},
            {'message': {**private_message(), 'from': {'id': BOT_ID + 1, 'is_bot': True}}},
            {'message': {**private_message(), 'from': sender()}},
        ]:
            self.press(action, **foreign)
        self.assertEqual(self.sends(), [])
        with patch.object(C.time, 'time', return_value=NOW + C.PREVIEW_LIFETIME):
            self.press(action)
        self.write_queue(draft(text='Geänderter Text'))
        self.press(action)
        self.assertEqual(self.sends(), [])

    def test_uncertain_delivery_stays_blocked_after_restart(self):
        action = self.preview()

        def timeout(_token, method, **_parameters):
            if method == 'getMe':
                return BOT
            if method == 'sendMessage':
                check = C.open_state(self.state)
                try:
                    self.assertEqual(check.execute('SELECT status FROM delivery').fetchone(), ('pending',))
                finally:
                    check.close()
                raise C.TelegramError()
            return True

        self.client.side_effect = timeout
        self.press(action)
        self.db.close()
        self.db = C.open_state(self.state)
        self.controller.db = self.db
        self.press(action)
        self.press(C.MENU)
        self.assertEqual(len(self.sends()), 1)
        self.assertEqual(self.client.call_args.kwargs['text'], 'Kein fälliger Beitrag.')

    def test_existing_preview_cannot_approve_a_different_destination(self):
        action = self.preview()
        self.controller.channel = 'different-fixture-channel'
        self.press(action)
        self.assertEqual(self.sends(), [])
        self.press(self.preview())
        self.assertEqual(self.sends()[0]['chat_id'], 'different-fixture-channel')

    def test_actions_entry_point_and_direct_publisher_do_not_contact_network(self):
        with (patch.dict(os.environ, {'GITHUB_ACTIONS': 'true'}),
              patch.object(C, 'open_state', side_effect=AssertionError('Keine Datenbank öffnen.')),
              redirect_stdout(io.StringIO())):
            self.assertEqual(C.main(['--poll']), 0)
            self.assertEqual(P.main([]), 0)
        self.client.assert_not_called()

    def test_poll_requests_only_needed_updates_and_deduplicates_ids(self):
        update = {'update_id': 100, 'message': {**private_message(), 'text': '/start', 'from': sender()}}
        self.client.side_effect = lambda token, method, **params: (
            [update, update] if method == 'getUpdates' else response(token, method, **params))
        self.assertEqual(self.controller.receive(25), 0)
        self.assertEqual(self.controller.receive(25), 0)
        self.assertEqual(len(self.sends()), 1)
        receives = [call.kwargs for call in self.client.call_args_list if call.args[1] == 'getUpdates']
        self.assertEqual([call['offset'] for call in receives], [0, 101])
        self.assertTrue(all(json.loads(call['allowed_updates']) == ['message', 'callback_query'] for call in receives))

    def test_old_callback_fails_closed_without_a_successful_telegram_acknowledgment(self):
        action = self.preview()
        for rejected in (False, None, {'ok': True}, C.TelegramError()):
            def fail_ack(token, method, **params):
                if method == 'answerCallbackQuery':
                    if isinstance(rejected, Exception):
                        raise rejected
                    return rejected
                return response(token, method, **params)

            self.client.side_effect = fail_ack
            self.press(action)
            self.assertEqual(self.sends(), [])
            self.assertEqual(self.db.execute('SELECT COUNT(*) FROM delivery').fetchone(), (0,))
        self.client.side_effect = response
        self.client.reset_mock()
        self.press(action)
        self.assertEqual([call.args[1] for call in self.client.call_args_list],
                         ['answerCallbackQuery', 'sendMessage', 'editMessageText'])
        self.assertEqual(self.client.call_args.kwargs['text'], 'Veröffentlicht.')
        self.assertEqual(self.client.call_args.kwargs['message_id'], MESSAGE_ID)

    def test_shop_report_is_owner_only_on_demand_even_without_a_channel(self):
        self.controller.channel = ''
        with patch.object(C, 'scheduled_run', return_value=None) as latest:
            self.press(C.REPORTS)
            self.controller.handle({'message': {**private_message(), 'text': '/start', 'from': sender()}})
            self.press(C.REPORTS, author=OWNER + 1)
            latest.assert_not_called()
            self.client.reset_mock()
            self.press(C.REPORTS)
            self.assertEqual(latest.call_count, len(C.REPORT_WORKFLOWS))
        self.assertEqual(self.sends(), [])
        self.assertEqual(self.client.call_args.args[1], 'editMessageText')
        self.assertIn('Geplanter Lauf nicht verfügbar.', self.client.call_args.kwargs['text'])
        self.assertNotIn('Erfolgreich', self.client.call_args.kwargs['text'])


class PublicReportTests(unittest.TestCase):
    def setUp(self):
        self.path = 'silber-waechter.yml'
        self.now = datetime(2026, 12, 21, 16, tzinfo=timezone.utc).timestamp()
        self.run = {'id': 98, 'event': 'schedule', 'head_branch': 'main',
                    'path': f'.github/workflows/{self.path}', 'status': 'completed',
                    'conclusion': 'success', 'created_at': '2026-12-21T09:00:00Z'}

    def test_report_query_is_public_bounded_and_does_not_follow_redirects(self):
        reply = Mock()
        reply.__enter__ = Mock(return_value=reply)
        reply.__exit__ = Mock(return_value=False)
        reply.read.return_value = json.dumps({'workflow_runs': [self.run]}).encode()
        opener = Mock()
        opener.open.return_value = reply
        with patch.object(C.urllib.request, 'build_opener', return_value=opener) as build:
            self.assertEqual(C.scheduled_run(self.path), self.run)
        request = opener.open.call_args.args[0]
        self.assertEqual(request.get_method(), 'GET')
        self.assertIn(f'https://api.github.com/repos/{C.GITHUB_REPO}/actions/workflows/', request.full_url)
        self.assertIn('event=schedule&branch=main&per_page=1', request.full_url)
        self.assertIsNone(request.get_header('Authorization'))
        self.assertEqual(len(build.call_args.args), 1)
        self.assertIsInstance(build.call_args.args[0], C.NoRedirect)
        self.assertEqual(opener.open.call_args.kwargs['timeout'], 5)

    def test_private_telegram_api_never_uses_system_proxy_or_redirects(self):
        opener = Mock()
        opener.open.side_effect = OSError()
        with patch.object(C.urllib.request, 'build_opener', return_value=opener) as build:
            with self.assertRaises(C.TelegramError):
                C.api('fixture', 'getMe')
        self.assertEqual(build.call_args.args[0].proxies, {})
        self.assertIsInstance(build.call_args.args[1], C.NoRedirect)

    def test_report_shows_fresh_report_and_never_claims_success_on_stale_or_invalid(self):
        line = C.run_line(self.run, self.now)
        self.assertIn('Erfolgreich', line)
        self.assertIn('21.12.2026 10:00', line)
        self.assertTrue(line.endswith(f'https://github.com/{C.GITHUB_REPO}/actions/runs/98'))
        old = C.run_line({**self.run, 'created_at': '2026-12-18T09:00:00Z'}, self.now)
        self.assertIn('Letzter Lauf veraltet', old)
        self.assertNotIn('Erfolgreich', old)
        for invalid in (None, {**self.run, 'created_at': 'not-a-dateZ'},
                        {**self.run, 'created_at': '2026-12-22T09:00:00Z'}):
            self.assertEqual(C.run_line(invalid, self.now), 'Geplanter Lauf nicht verfügbar.')


if __name__ == '__main__':
    unittest.main()
