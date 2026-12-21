#!/usr/bin/env python3
"""Warteschlange der Telegram-Posts anzeigen und für die Freigabe prüfen."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
from zoneinfo import ZoneInfo


QUEUE = Path(__file__).resolve().parent.parent / 'social' / 'telegram_queue.json'
ZURICH = ZoneInfo('Europe/Zurich')
MAX_TEXT_UNITS = 4000


def load_queue(path=QUEUE):
    try:
        with path.open(encoding='utf-8') as source:
            items = json.load(source)
    except FileNotFoundError:
        return []
    if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
        raise ValueError('Telegram-Warteschlange unbestätigt.')
    return items


def next_due(items, *, excluded=(), selected_id=None, today=None):
    """Vorschau und Freigabe verlangen denselben eindeutigen, fälligen Entwurf."""
    today = today or datetime.now(ZURICH).date()
    counts = Counter(item.get('id') for item in items if type(item.get('id')) is str)
    for item in items:
        item_id = item.get('id')
        if (type(item_id) is not str or not 0 < len(item_id) <= 200
                or counts[item_id] != 1 or item_id in excluded or item.get('status') != 'ready'
                or (selected_id is not None and item_id != selected_id)):
            continue
        due = item.get('date')
        if due is not None:
            try:
                day = date.fromisoformat(due)
            except (ValueError, TypeError):
                continue
            if due != day.isoformat() or day > today:
                continue
        message = item.get('text')
        if type(message) is not str or not message.strip():
            continue
        try:
            if len(message.encode('utf-16-le')) // 2 > MAX_TEXT_UNITS:
                continue
        except UnicodeError:
            continue
        return item
    return None


def fingerprint(item, owner, channel):
    raw = json.dumps([item['id'], item.get('date'), item['text'], owner, channel],
                     ensure_ascii=False).encode('utf-8')
    return sha256(raw).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true', help='Nur prüfen, ob ein Entwurf fällig ist.')
    args = parser.parse_args(argv)
    if args.dry_run:
        item = next_due(load_queue())
        print('Ein Entwurf ist zur Prüfung bereit.' if item else 'Kein fälliger Entwurf.')
    else:
        print('Telegram veröffentlicht nach Freigabe im privaten Bot-Menü.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
