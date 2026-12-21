#!/usr/bin/env python3
"""Telegram-Steuerbot für den privaten Rechner. /start öffnet das Menü."""
from __future__ import annotations

import argparse
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import fcntl
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import time
import urllib.error
import urllib.parse
import urllib.request

import telegram_post


STATE_HOME = Path.home() / '.local' / 'state' / 'aban-telegram-control'
POLL_TIMEOUT = 25
PREVIEW_LIFETIME = 1800
START_MAX_AGE = 900
MAX_RESPONSE = 2 * 1024 * 1024
MENU = 'aban:preview'
REPORTS = 'aban:reports'
PUBLISH = 'aban:publish:'
GITHUB_REPO = 'allengchour-glitch/aban-news-landing'
REPORT_MAX_AGE = 36 * 60 * 60
REPORT_WORKFLOWS = (
    ('Tages-Update', 'tages-update.yml'),
    ('Kaufweg-Wächter', 'kaufweg-waechter.yml'),
    ('Silber-Wächter', 'silber-waechter.yml'),
    ('CJ-Tracking', 'cj-tracking.yml'),
)
RUN_RESULTS = {
    'success': 'Erfolgreich', 'failure': 'Fehlgeschlagen', 'cancelled': 'Abgebrochen',
    'timed_out': 'Zeitlimit erreicht', 'action_required': 'Eingriff nötig',
    'startup_failure': 'Start fehlgeschlagen', 'skipped': 'Übersprungen',
    'neutral': 'Neutral', 'stale': 'Veraltet',
}
ACTIVE_RUNS = {
    'queued': 'In Warteschlange', 'requested': 'Angefordert', 'waiting': 'Wartet',
    'pending': 'Ausstehend', 'in_progress': 'Läuft',
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class TelegramError(RuntimeError):
    def __init__(self, retry_after=0):
        super().__init__('Telegram-Anfrage nicht bestätigt.')
        self.retry_after = retry_after


def retry_seconds(value):
    # Auf eine Anbieterfrist wartet nur der private Poller.
    if isinstance(value, str) and value.isascii() and value.isdecimal() and len(value) <= 10:
        value = int(value)
    return value if type(value) is int and 0 < value <= 2147483647 else 0


def api(token, method, **params):
    try:
        request = urllib.request.Request(
            f'https://api.telegram.org/bot{token}/{method}',
            data=urllib.parse.urlencode(params).encode('utf-8'),
        )
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
        with opener.open(request, timeout=40) as response:
            raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            raise TelegramError()
        value = json.loads(raw)
    except urllib.error.HTTPError as error:
        with closing(error):
            retry_after = retry_seconds(error.headers.get('Retry-After')) if error.headers is not None else 0
            if error.code == 429 and not retry_after:
                try:
                    detail = json.loads(error.read(4096))
                    fields = detail.get('parameters', {}) if isinstance(detail, dict) else {}
                    if isinstance(fields, dict):
                        retry_after = retry_seconds(fields.get('retry_after'))
                except (OSError, HTTPException, UnicodeError, ValueError):
                    pass
                retry_after = retry_after or 60
            raise TelegramError(retry_after) from None
    except (OSError, HTTPException, UnicodeError, ValueError):
        raise TelegramError() from None
    if not isinstance(value, dict) or value.get('ok') is not True:
        fields = value.get('parameters', {}) if isinstance(value, dict) else {}
        raise TelegramError(retry_seconds(fields.get('retry_after')) if isinstance(fields, dict) else 0)
    return value.get('result')


def scheduled_run(workflow):
    query = urllib.parse.urlencode({'event': 'schedule', 'branch': 'main', 'per_page': 1})
    request = urllib.request.Request(
        f'https://api.github.com/repos/{GITHUB_REPO}/actions/workflows/{workflow}/runs?{query}',
        headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'ABAN-Telegram-Reports'},
    )
    # Der öffentliche GitHub-Abruf darf den Systemproxy verwenden. Er enthält keine Bot-Daten.
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(request, timeout=5) as response:
            raw = response.read(256 * 1024 + 1)
        if len(raw) > 256 * 1024:
            return None
        value = json.loads(raw)
    except (OSError, HTTPException, UnicodeError, ValueError):
        return None
    runs = value.get('workflow_runs') if isinstance(value, dict) else None
    if not isinstance(runs, list) or len(runs) != 1 or not isinstance(runs[0], dict):
        return None
    run = runs[0]
    if (run.get('event') != 'schedule' or run.get('head_branch') != 'main'
            or run.get('path') != f'.github/workflows/{workflow}'):
        return None
    return run


def run_line(run, now):
    unavailable = 'Geplanter Lauf nicht verfügbar.'
    if not isinstance(run, dict):
        return unavailable
    run_id, stamp = run.get('id'), run.get('created_at')
    if (type(run_id) is not int or run_id <= 0 or not isinstance(stamp, str)
            or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', stamp)):
        return unavailable
    try:
        created = datetime.fromisoformat(stamp[:-1] + '+00:00')
        age = now - created.timestamp()
        shown = created.astimezone(telegram_post.ZURICH).strftime('%d.%m.%Y %H:%M %Z')
    except (OverflowError, OSError, ValueError):
        return unavailable
    if age < 0:
        return unavailable
    if age > REPORT_MAX_AGE:
        label = 'Letzter Lauf veraltet'
    elif run.get('status') == 'completed' and isinstance(run.get('conclusion'), str):
        label = RUN_RESULTS.get(run['conclusion'], 'Ergebnis unbestätigt')
    elif isinstance(run.get('status'), str):
        label = ACTIVE_RUNS.get(run['status'], 'Status unbestätigt')
    else:
        label = 'Status unbestätigt'
    return f'{label} · {shown}\nhttps://github.com/{GITHUB_REPO}/actions/runs/{run_id}'


def report_text(now):
    with ThreadPoolExecutor(max_workers=len(REPORT_WORKFLOWS)) as pool:
        results = pool.map(scheduled_run, (workflow for _, workflow in REPORT_WORKFLOWS))
        blocks = [f'{label}\n{run_line(run, now)}' for (label, _), run in zip(REPORT_WORKFLOWS, results)]
    return 'Shop & Fehlerberichte\n\n' + '\n\n'.join(blocks)


def private_type(path, kind):
    meta = path.lstat()
    return (meta.st_uid == os.getuid() and not meta.st_mode & 0o077 and
            kind(meta.st_mode))


def open_state(folder):
    folder = folder.absolute()
    if folder.resolve() != folder:
        raise ValueError('Der Zustandsordner muss ein direkter privater Pfad sein.')
    folder.mkdir(parents=True, mode=0o700, exist_ok=True)
    if not private_type(folder, stat.S_ISDIR):
        raise ValueError('Der Zustandsordner muss privat sein.')
    database = folder / 'telegram.sqlite3'
    try:
        fd = os.open(database, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    if not private_type(database, stat.S_ISREG):
        raise ValueError('Die Zustandsdatei muss regulär und privat sein.')
    db = sqlite3.connect(database, timeout=1, isolation_level=None)
    try:
        db.execute('PRAGMA synchronous=FULL')
        db.executescript("""
            CREATE TABLE IF NOT EXISTS reception (id INTEGER PRIMARY KEY CHECK (id = 1), offset INTEGER NOT NULL);
            INSERT OR IGNORE INTO reception VALUES (1, 0);
            CREATE TABLE IF NOT EXISTS menu (
                bot_id INTEGER NOT NULL, owner_id INTEGER NOT NULL, message_id INTEGER NOT NULL,
                PRIMARY KEY (bot_id, owner_id, message_id)
            );
            CREATE TABLE IF NOT EXISTS preview (
                ticket TEXT PRIMARY KEY, message_id INTEGER NOT NULL,
                item_id TEXT NOT NULL, fingerprint TEXT NOT NULL, expires INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS delivery (
                item_id TEXT PRIMARY KEY, status TEXT NOT NULL,
                telegram_message_id INTEGER
            );
        """)
    except sqlite3.Error:
        db.close()
        raise
    return db


def from_owner(message, sender, owner):
    chat = message.get('chat') if isinstance(message, dict) else None
    return (isinstance(chat, dict) and chat.get('type') == 'private'
            and type(chat.get('id')) is int and chat['id'] == owner
            and isinstance(sender, dict) and type(sender.get('id')) is int
            and sender['id'] == owner and sender.get('is_bot') is False)


def menu_markup(ticket=None):
    rows = [[{'text': 'Vorschau laden', 'callback_data': MENU}],
            [{'text': 'Shop & Fehlerberichte', 'callback_data': REPORTS}]]
    if ticket is not None:
        rows.insert(0, [{'text': 'Diesen Beitrag veröffentlichen', 'callback_data': PUBLISH + ticket}])
    return json.dumps({'inline_keyboard': rows})


class Controller:
    def __init__(self, db, token, owner, channel, queue):
        self.db = db
        self.token = token
        self.owner = owner
        self.channel = channel
        self.queue = queue
        self.retry_after = 0
        self.bot_id = None

    def answer(self, query_id):
        try:
            return api(self.token, 'answerCallbackQuery', callback_query_id=query_id) is True
        except TelegramError as error:
            self.retry_after = max(self.retry_after, error.retry_after)
            return False

    def get_bot_id(self):
        if self.bot_id is None:
            info = api(self.token, 'getMe')
            if (not isinstance(info, dict) or info.get('is_bot') is not True
                    or type(info.get('id')) is not int or info['id'] <= 0):
                raise TelegramError()
            self.bot_id = info['id']
        return self.bot_id

    def bot_message_id(self, message):
        if not isinstance(message, dict):
            return None
        msg_id, author, chat = (message.get(field) for field in ('message_id', 'from', 'chat'))
        if (type(msg_id) is int and msg_id > 0 and isinstance(author, dict)
                and author.get('is_bot') is True and type(author.get('id')) is int
                and author['id'] == self.get_bot_id() and isinstance(chat, dict)
                and chat.get('type') == 'private' and type(chat.get('id')) is int and chat['id'] == self.owner):
            return msg_id
        return None

    def open_menu(self):
        bot_id = self.get_bot_id()
        message = api(self.token, 'sendMessage', chat_id=self.owner, text='Telegram-Beiträge und Berichte',
                      reply_markup=menu_markup())
        message_id = self.bot_message_id(message)
        if message_id is not None:
            self.db.execute('INSERT OR IGNORE INTO menu VALUES (?, ?, ?)', (bot_id, self.owner, message_id))

    def edit_menu(self, message_id, text, ticket=None):
        api(self.token, 'editMessageText', chat_id=self.owner, message_id=message_id, text=text,
            disable_web_page_preview='true', reply_markup=menu_markup(ticket))

    def due(self, selected_id=None):
        excluded = {row[0] for row in self.db.execute('SELECT item_id FROM delivery')}
        return telegram_post.next_due(telegram_post.load_queue(self.queue),
                                      excluded=excluded, selected_id=selected_id)

    def show_preview(self, message_id, now):
        item = self.due()
        self.db.execute('DELETE FROM preview WHERE expires <= ? OR message_id = ?', (now, message_id))
        ticket = None
        if item is not None:
            ticket = secrets.token_hex(16)
            self.db.execute('INSERT INTO preview VALUES (?, ?, ?, ?, ?)',
                            (ticket, message_id, item['id'], telegram_post.fingerprint(item, self.owner, self.channel),
                             now + PREVIEW_LIFETIME))
        content = 'Vorschau\n\n' + item['text'] if item is not None else 'Kein fälliger Beitrag.'
        self.edit_menu(message_id, content, ticket)

    def publish(self, ticket, message_id, now):
        row = self.db.execute(
            'SELECT item_id, fingerprint FROM preview WHERE ticket = ? AND message_id = ? AND expires > ?',
            (ticket, message_id, now),
        ).fetchone()
        if row is None:
            return 'Freigabe abgelaufen. Lade die Vorschau erneut.'
        item = self.due(selected_id=row[0])
        if item is None or telegram_post.fingerprint(item, self.owner, self.channel) != row[1]:
            return 'Beitrag wurde geändert oder ist bereits verarbeitet. Lade die Vorschau erneut.'
        if not self.channel:
            return 'Telegram-Kanal fehlt in der privaten Einrichtung.'

        # Commit vor dem Netzwerkaufruf. Unklarer Versand bleibt zur manuellen Prüfung gesperrt.
        claim = self.db.execute("INSERT OR IGNORE INTO delivery (item_id, status) VALUES (?, 'pending')",
                                (item['id'],))
        if claim.rowcount != 1:
            return 'Beitrag wurde bereits verarbeitet.'
        try:
            result = api(self.token, 'sendMessage', chat_id=self.channel, text=item['text'])
        except TelegramError as error:
            self.retry_after = max(self.retry_after, error.retry_after)
            return 'Versand unbestätigt. Prüfe den Kanal. Der Beitrag bleibt gesperrt.'
        post_id = result.get('message_id') if isinstance(result, dict) else None
        if type(post_id) is not int or post_id <= 0:
            return 'Versand unbestätigt. Prüfe den Kanal. Der Beitrag bleibt gesperrt.'
        self.db.execute("UPDATE delivery SET status = 'posted', telegram_message_id = ? WHERE item_id = ?",
                        (post_id, item['id']))
        return 'Veröffentlicht.'

    def callback(self, query, now):
        message = query.get('message')
        if not from_owner(message, query.get('from'), self.owner):
            return
        message_id, stamp = message.get('message_id'), message.get('date')
        query_id, action = query.get('id'), query.get('data')
        if (type(message_id) is not int or message_id <= 0 or type(stamp) is not int or stamp <= 0
                or not isinstance(query_id, str) or not 0 < len(query_id) <= 128
                or not isinstance(action, str)):
            return
        ticket = action[len(PUBLISH):] if action.startswith(PUBLISH) else ''
        if action not in (MENU, REPORTS) and not re.fullmatch(r'[0-9a-f]{32}', ticket):
            return
        if self.bot_message_id(message) != message_id or self.db.execute(
                'SELECT 1 FROM menu WHERE bot_id = ? AND owner_id = ? AND message_id = ?',
                (self.bot_id, self.owner, message_id)).fetchone() is None:
            return
        if not self.answer(query_id):
            return
        if action == MENU:
            self.show_preview(message_id, now)
        elif action == REPORTS:
            self.db.execute('DELETE FROM preview WHERE message_id = ?', (message_id,))
            self.edit_menu(message_id, report_text(now))
        else:
            result = self.publish(ticket, message_id, now)
            if not self.retry_after:
                self.edit_menu(message_id, result)

    def handle(self, update):
        now = int(time.time())
        query = update.get('callback_query')
        if isinstance(query, dict):
            self.callback(query, now)
            return
        message = update.get('message')
        if not isinstance(message, dict) or not from_owner(message, message.get('from'), self.owner):
            return
        if any(name.startswith('forward_') or name in ('sender_chat', 'via_bot', 'is_automatic_forward')
               for name in message):
            return
        text, stamp = message.get('text'), message.get('date')
        if (type(text) is str and text.strip() == '/start' and type(stamp) is int
                and 0 <= now - stamp <= START_MAX_AGE):
            self.open_menu()

    def receive(self, timeout):
        self.retry_after = 0
        offset = self.db.execute('SELECT offset FROM reception WHERE id = 1').fetchone()[0]
        updates = api(self.token, 'getUpdates', offset=offset, timeout=timeout,
                      allowed_updates=json.dumps(['message', 'callback_query']))
        if not isinstance(updates, list):
            raise TelegramError()
        for update in updates:
            update_id = update.get('update_id') if isinstance(update, dict) else None
            if type(update_id) is not int or not offset <= update_id < 2**63 - 1:
                continue
            offset = update_id + 1
            self.db.execute('UPDATE reception SET offset = ? WHERE id = 1', (offset,))
            self.handle(update)
            if self.retry_after:
                break
        return self.retry_after


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir', type=Path, default=STATE_HOME)
    parser.add_argument('--poll', action='store_true', help='Fortlaufend im privaten Dienst empfangen.')
    args = parser.parse_args(argv)
    if os.environ.get('GITHUB_ACTIONS', '').lower() == 'true':
        print('Telegram-Empfang startet auf dem privaten Rechner.')
        return 0
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    owner = os.environ.get('TELEGRAM_OWNER_ID', '').strip()
    channel = os.environ.get('TELEGRAM_CHANNEL', '').strip()
    if not token or not re.fullmatch(r'[1-9][0-9]{0,18}', owner):
        print('Private Bot-Einrichtung fehlt.')
        return 0
    os.umask(0o077)
    try:
        with closing(open_state(args.state_dir)) as db:
            lock_file = args.state_dir / 'telegram.lock'
            fd = os.open(lock_file, os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
            with os.fdopen(fd, 'w') as lock:
                meta = os.fstat(lock.fileno())
                if not stat.S_ISREG(meta.st_mode) or meta.st_uid != os.getuid() or meta.st_mode & 0o077:
                    raise ValueError('Empfangssperre unbestätigt.')
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                controller = Controller(db, token, int(owner), channel, telegram_post.QUEUE)
                if not args.poll:
                    controller.receive(0)
                    return 0
                while True:
                    try:
                        delay = controller.receive(POLL_TIMEOUT)
                    except TelegramError as error:
                        delay = error.retry_after or 5
                    if delay:
                        time.sleep(delay)
    except KeyboardInterrupt:
        return 0
    except (OSError, sqlite3.Error, ValueError, TelegramError):
        print('Privater Telegram-Empfang unbestätigt.')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
