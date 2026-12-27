import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { verarbeite, stand, aufruf, dienst, Dienstfehler } from './telegram_steuerung.mjs';

const uhr = Date.parse('2026-12-21T10:00:00Z');
const bot = { id: 7, username: 'mein_bot', is_bot: true };
const inhaber = { id: 42, is_bot: false };
const chat = { id: 42, type: 'private' };
const frei = (id, text, extra = {}) => ({ update_id: id,
  message: { message_id: id, chat, from: inhaber, text, date: uhr / 1000, ...extra } });

function testfall(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'aban-knopf-'));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const aus = [], quitterungen = [];
  let n = 100;
  const api = async (m, daten) => {
    if (m === 'answerCallbackQuery') { quitterungen.push(daten.callback_query_id); return true; }
    assert.equal(m, 'sendMessage');
    const nachricht = { message_id: ++n, chat, from: bot, date: uhr / 1000 };
    assert.equal(daten.chat_id, '42');
    aus.push({ ...daten, nachricht });
    return nachricht;
  };
  const senden = (updates, zeit = uhr, fn = api) => verarbeite(updates, 42, dir, fn, zeit, bot);
  const klick = (id, zustellung, text, extras = {}) => {
    const knopf = zustellung.reply_markup.inline_keyboard.flat().find(x => x.text === text);
    assert.ok(knopf);
    return { update_id: id, callback_query: { id: String(id), from: inhaber, message: zustellung.nachricht,
      data: knopf.callback_data, ...extras } };
  };
  return { dir, aus, quitterungen, senden, klick, api,
    konto: dir + '/ledger-korb.json', standDatei: dir + '/tg_offset.json', trading: dir + '/steuerung.json' };
}

test('Nur frischer expliziter Start baut ein privates Menü auf', async t => {
  const { senden, dir, aus } = testfall(t);
  await senden([frei(1, 'Hallo'), frei(2, '/bstatus'), frei(3, '/bpause alle'), frei(4, '/start@fremder_bot'),
    frei(5, '/start', { from: bot }), frei(6, '/start', { chat: { ...chat, type: 'group' } }),
    frei(7, '/start', { forward_origin: {} }), frei(8, '/start', { date: uhr / 1000 - 300 }),
    frei(9, '/start', { date: uhr / 1000 + 1 }), frei(10, '/start artikel')]);
  assert.equal(aus.length, 0);
  assert.equal(stand(dir).offset, 11);
  await senden([frei(11, '/start@Mein_Bot')]);
  assert.equal(aus.length, 1);
  assert.equal(aus[0].reply_markup.inline_keyboard.flat().length, 6);
  assert.equal(stand(dir).menue.nachricht, aus[0].nachricht.message_id);
});

test('Fremde, kopierte, gefälschte und abgelöste Tasten bleiben still', async t => {
  const { senden, klick, aus, quitterungen } = testfall(t);
  await senden([frei(1, '/start')]);
  const menu = aus[0];
  await senden([klick(2, menu, 'Korb', { from: { ...inhaber, id: 17 } }),
    klick(3, menu, 'Korb', { message: { ...menu.nachricht, message_id: 5 } }),
    klick(4, menu, 'Korb', { message: { ...menu.nachricht, from: { ...bot, id: 8 } } }),
    klick(5, menu, 'Korb', { message: { ...menu.nachricht, forward_origin: {} } }),
    klick(6, menu, 'Korb', { message: { ...menu.nachricht, date: 0 } }),
    klick(7, menu, 'Korb', { inline_message_id: 'xyz', message: undefined }),
    klick(8, menu, 'Korb', { data: 'ab3:' + '0'.repeat(24) + ':korb' })]);
  assert.equal(aus.length, 1);
  await senden([frei(9, '/start'), klick(10, menu, 'Korb')]);
  assert.equal(aus.length, 2);
  assert.deepEqual(quitterungen, []);
});

test('Tasten schalten Papiermodelle nur einmal und laufen nach fünf Minuten ab', async t => {
  const { senden, klick, aus, quitterungen, trading } = testfall(t);
  await senden([frei(1, '/start')]);
  await senden([klick(2, aus[0], 'Status aller Modelle')], uhr + 86_400_000);
  assert.match(aus[1].text, /Papier-USDT/);
  await senden([klick(3, aus[1], 'Alle pausieren')], uhr + 86_400_001);
  const daten = fs.readFileSync(trading, 'utf8');
  assert.deepEqual(JSON.parse(daten).pausiert, ['btc-trend', 'korb', 'donchian', 'momentum', 'rueckkehr']);
  assert.deepEqual(quitterungen, ['2', '3']);
  await senden([klick(3, aus[1], 'Alle pausieren'), klick(4, aus[1], 'Weiter')], uhr + 86_400_002);
  assert.equal(aus.length, 3);
  await senden([klick(5, aus[0], 'Korb')], uhr + 86_400_100);
  await senden([klick(6, aus[3], 'Weiter')], uhr + 86_700_100);
  assert.equal(aus.length, 4);
  assert.equal(fs.readFileSync(trading, 'utf8'), daten);
  await senden([klick(7, aus[0], 'Korb')], uhr + 86_700_101);
  await senden([klick(8, aus[4], 'Weiter')], uhr + 86_700_102);
  assert.ok(!JSON.parse(fs.readFileSync(trading, 'utf8')).pausiert.includes('korb'));
});

test('Reset bestätigt genau die registrierte Frage oder lässt sich abbrechen', async t => {
  const { senden, klick, aus, konto, trading, dir } = testfall(t);
  const original = '{"pausiert":["korb"]}\n';
  fs.writeFileSync(trading, original);
  fs.writeFileSync(konto, '{}');
  await senden([frei(1, '/start')]);
  await senden([klick(2, aus[0], 'Korb')]);
  await senden([klick(3, aus[1], 'Papierkonto zurücksetzen …')]);
  assert.equal(fs.readFileSync(trading, 'utf8'), original);
  await senden([frei(4, '/bja'), klick(5, aus[2], 'Abbrechen'), klick(6, aus[2], 'Reset bestätigen')]);
  assert.ok(fs.existsSync(konto));
  assert.match(aus[3].text, /Abgebrochen/);
  await senden([klick(7, aus[0], 'Korb')]);
  await senden([klick(8, aus[4], 'Papierkonto zurücksetzen …')]);
  await senden([klick(9, aus[5], 'Reset bestätigen')], uhr + 300_000);
  assert.ok(fs.existsSync(konto));
  assert.equal(aus.length, 6);
  await senden([klick(10, aus[0], 'Korb')], uhr + 300_001);
  await senden([klick(11, aus[6], 'Papierkonto zurücksetzen …')], uhr + 300_002);
  await senden([klick(12, aus[7], 'Reset bestätigen')], uhr + 300_003);
  assert.ok(!fs.existsSync(konto));
  assert.equal(fs.readFileSync(trading, 'utf8'), original);
  assert.match(aus[8].text, /Ledger gesichert/);
  fs.writeFileSync(konto, 'neu');
  await senden([klick(13, aus[7], 'Reset bestätigen')], uhr + 300_004);
  assert.equal(fs.readFileSync(konto, 'utf8'), 'neu');
  assert.equal(fs.readdirSync(dir).filter(x => x.startsWith('ledger-korb.json.alt-')).length, 1);
});

test('Abgebrochener Versand wiederholt keine Aktion und lässt spätere Updates offen', async t => {
  const { senden, klick, aus, trading, dir, api } = testfall(t);
  await senden([frei(1, '/start')]);
  await senden([klick(2, aus[0], 'Korb')]);
  const erste = klick(3, aus[1], 'Korb pausieren');
  const spaetere = klick(4, aus[0], 'Korb');
  await assert.rejects(senden([spaetere, erste], uhr, async (m, daten) => {
    if (m === 'answerCallbackQuery') return api(m, daten);
    throw Error('Abbruch');
  }));
  assert.equal(stand(dir).offset, 4);
  assert.equal(stand(dir).offen, true);
  assert.deepEqual(JSON.parse(fs.readFileSync(trading, 'utf8')).pausiert, ['korb']);
  await senden([erste, spaetere]);
  assert.equal(aus.length, 3);
  assert.match(aus[2].text, /unbestätigt/);
  assert.equal(stand(dir).offen, false);
});

test('Telegram muss jeden Klick vor Ausführung und Antwort bestätigen', async t => {
  const { senden, klick, aus, trading, dir, api } = testfall(t);
  await senden([frei(1, '/start')]);
  const status = klick(2, aus[0], 'Korb');
  await assert.rejects(senden([status], uhr, async methode => {
    assert.equal(methode, 'answerCallbackQuery');
    return false;
  }), /unbestätigt/);
  assert.equal(aus.length, 1);
  assert.equal(stand(dir).offset, 3);
  await senden([klick(3, aus[0], 'Korb')]);

  const menue = aus[1];
  const abgelaufen = new Dienstfehler(400);
  for (const [update, ergebnis] of [[4, null], [5, { ok: true }], [6, abgelaufen]]) {
    await assert.rejects(senden([klick(update, menue, 'Korb pausieren')], uhr, async methode => {
      assert.equal(methode, 'answerCallbackQuery');
      assert.ok(!fs.existsSync(trading));
      if (ergebnis instanceof Error) throw ergebnis;
      return ergebnis;
    }));
    assert.ok(!fs.existsSync(trading));
    assert.equal(aus.length, 2);
  }

  const reihenfolge = [];
  await senden([klick(7, menue, 'Korb pausieren')], uhr, async (methode, daten) => {
    reihenfolge.push(methode);
    assert.equal(fs.existsSync(trading), methode === 'sendMessage');
    return api(methode, daten);
  });
  assert.deepEqual(reihenfolge, ['answerCallbackQuery', 'sendMessage']);
  assert.deepEqual(JSON.parse(fs.readFileSync(trading, 'utf8')).pausiert, ['korb']);
});

test('Ein während Telegram-Bestätigung abgelaufener Knopf bleibt wirkungslos', async t => {
  const { senden, klick, aus, trading } = testfall(t);
  await senden([frei(1, '/start')]);
  await senden([klick(2, aus[0], 'Korb')]);
  let zeit = uhr + 299_999;
  await senden([klick(3, aus[1], 'Korb pausieren')], () => zeit, async methode => {
    assert.equal(methode, 'answerCallbackQuery');
    zeit = uhr + 300_000;
    return true;
  });
  assert.ok(!fs.existsSync(trading));
  assert.equal(aus.length, 2);
});

test('Nur bestätigtes Menü ist benutzbar und alter Offset bleibt lesbar', async t => {
  const { senden, klick, aus, api, standDatei, dir } = testfall(t);
  fs.writeFileSync(standDatei, '{"offset":5,"frage":{"anfrage":1,"antwort":2}}');
  await senden([frei(4, '/start')]);
  assert.equal(aus.length, 0);
  await assert.rejects(senden([frei(5, '/start')], uhr, async (...args) => {
    const r = await api(...args);
    return { ...r, chat: { id: 10, type: 'private' } };
  }));
  await senden([klick(6, aus[0], 'Korb')]);
  assert.equal(aus.length, 1);
  assert.equal(stand(dir).offset, 7);
  for (const kaputt of ['{}', '{', '{"offset":-1}', '{"offset":9,"menue":null}']) {
    fs.writeFileSync(standDatei, kaputt);
    await assert.rejects(senden([frei(9, '/start')]));
    assert.equal(fs.readFileSync(standDatei, 'utf8'), kaputt);
  }
});

test('Dienststart, Fehlermeldung und Drosselung versenden keine Nachricht', async t => {
  const { dir } = testfall(t);
  const zeiten = [];
  let n = 0;
  const api = async (methode, daten) => {
    if (methode === 'getMe') return bot;
    assert.equal(methode, 'getUpdates');
    assert.deepEqual(daten.allowed_updates, ['message', 'callback_query']);
    if (++n === 1) return [frei(1, '/bstatus')];
    if (n === 2) throw new Dienstfehler(429, 123);
    throw new Dienstfehler(409);
  };
  await dienst(dir, '42', api, async ms => zeiten.push(ms), 3);
  assert.deepEqual(zeiten, [123000, 60000]);
});

test('Telegram-Fehler trotz HTTP 200 hält den Fehlertext privat', async () => {
  await assert.rejects(aufruf('dummy', 'getUpdates', {}, async () => ({
    ok: true, status: 200, json: async () => ({ ok: false, error_code: 429, description: 'privat',
      parameters: { retry_after: 87 } })
  })), e => e instanceof Dienstfehler && e.code === 429 && e.sekunden === 87 && !e.message.includes('privat'));
});
