// Private Telegram-Tasten für die V3-Papierbots. Ein Empfänger je Bot.
import { randomBytes } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { setTimeout as warten } from 'node:timers/promises';
import { antwort, BOTS, FRIST_MS, lies, NAMEN, schreibe, sichereLedger } from './steuerung.mjs';

const positiv = n => Number.isSafeInteger(n) && n > 0;
const pfad = dir => dir + '/tg_offset.json';
const nonce = () => randomBytes(12).toString('hex');
const muster = /^ab3:([a-f0-9]{24}):([a-z-]{1,16})$/;
const modell = x => BOTS.includes(x) || x === 'alle';

function registriert(m) {
  return positiv(m?.nachricht) && /^[a-f0-9]{24}$/.test(m.knopf || '');
}

export function stand(dir) {
  const s = lies(pfad(dir), { offset: 0 });
  const a = s?.aktion;
  if (!Number.isSafeInteger(s?.offset) || s.offset < 0 ||
      (s.offen !== undefined && typeof s.offen !== 'boolean') ||
      (s.menue !== undefined && !registriert(s.menue)) ||
      (a !== undefined && (!registriert(a) || !modell(a.ziel) || !positiv(a.ab) || a.bis !== a.ab + FRIST_MS ||
        !['steuerung', 'reset'].includes(a.art) || (a.art === 'reset' && a.ziel === 'alle')))) {
    throw new Error('Empfangsstand beschädigt');
  }
  return s;
}

function privaterChat(chat, id) {
  return /^[1-9]\d*$/.test(id) && chat?.type === 'private' && String(chat.id) === id;
}

function eigentuemer(von, id) {
  return String(von?.id) === id && von.is_bot === false;
}

function original(m) {
  return !m.forward_origin && !m.forward_date && !m.via_bot && !m.sender_chat && !m.is_automatic_forward;
}

function start(m, id, bot, jetzt) {
  return privaterChat(m?.chat, id) && eigentuemer(m.from, id) && original(m) &&
    positiv(m.message_id) && positiv(m.date) && m.date * 1000 <= jetzt &&
    jetzt - m.date * 1000 < FRIST_MS &&
    ['/start', '/start@' + bot.username.toLowerCase()].includes(String(m.text).trim().toLowerCase());
}

function erlaubterKlick(q, id, bot, s, jetzt) {
  const m = q?.message;
  if (!privaterChat(m?.chat, id) || !eigentuemer(q.from, id) || !original(m) ||
      m.from?.id !== bot.id || m.from.is_bot !== true || !positiv(m.date) ||
      typeof q.id !== 'string' || q.id.length < 1 || q.id.length > 128 ||
      typeof q.data !== 'string') return null;
  const u = muster.exec(q.data);
  if (!u) return null;
  const [, knopf, befehl] = u;
  if (s.menue?.nachricht === m.message_id && s.menue.knopf === knopf && modell(befehl)) {
    return { art: 'status', ziel: befehl };
  }
  const a = s.aktion;
  if (!a || a.nachricht !== m.message_id || a.knopf !== knopf || jetzt < a.ab || jetzt >= a.bis) return null;
  if (a.art === 'reset' && ['bestaetigen', 'abbrechen'].includes(befehl)) {
    return { art: befehl, ziel: a.ziel };
  }
  if (a.art === 'steuerung' && (['pause', 'weiter'].includes(befehl) || (befehl === 'reset' && a.ziel !== 'alle'))) {
    return { art: befehl, ziel: a.ziel };
  }
  return null;
}

function reihe(knopf, eintraege) {
  return eintraege.map(([befehl, text]) => ({ text, callback_data: 'ab3:' + knopf + ':' + befehl }));
}

function hauptmenue(knopf) {
  const labels = BOTS.map(k => [k, NAMEN[k]]);
  return [reihe(knopf, [['alle', 'Status aller Modelle']]), reihe(knopf, labels.slice(0, 2)),
    reihe(knopf, labels.slice(2, 4)), reihe(knopf, labels.slice(4))];
}

function steuerung(knopf, ziel) {
  const beschriftung = ziel === 'alle' ? 'Alle' : NAMEN[ziel];
  const tasten = [reihe(knopf, [['pause', beschriftung + ' pausieren'], ['weiter', 'Weiter']])];
  if (ziel !== 'alle') tasten.push(reihe(knopf, [['reset', 'Papierkonto zurücksetzen …']]));
  return tasten;
}

function nachricht(klick, knopf, dir, zeit) {
  if (klick.art === 'start') return { text: 'ABAN Papier-Bots\nWähle ein Modell oder die Gesamtübersicht.',
    tasten: hauptmenue(knopf) };
  if (klick.art === 'status') return { text: antwort('/bstatus ' + klick.ziel, dir, zeit), tasten: steuerung(knopf, klick.ziel),
    art: 'steuerung' };
  if (klick.art === 'reset') return {
    text: NAMEN[klick.ziel] + ' mit 1’000 Papier-USDT neu starten?\nEin vorhandenes Ledger wird gesichert.\n' +
      'Innerhalb von fünf Minuten bestätigen oder abbrechen.',
    tasten: [reihe(knopf, [['bestaetigen', 'Reset bestätigen'], ['abbrechen', 'Abbrechen']])], art: 'reset'
  };
  if (klick.art === 'bestaetigen') return { text: sichereLedger(dir, klick.ziel, zeit) };
  if (klick.art === 'abbrechen') return { text: 'Abgebrochen.' };
  return { text: antwort('/b' + klick.art + ' ' + klick.ziel, dir, zeit) };
}

export async function verarbeite(updates, chat, dir, api, jetzt = Date.now, bot) {
  if (!Array.isArray(updates) || updates.some(u => !Number.isSafeInteger(u?.update_id) ||
      u.update_id < 0 || !Number.isSafeInteger(u.update_id + 1))) throw new Error('Ungültiges Update');
  if (!updates.length) return null;
  const s = stand(dir);
  const id = String(chat);
  for (const u of [...updates].sort((a, b) => a.update_id - b.update_id)) {
    if (u.update_id < s.offset) continue;
    let zeit = typeof jetzt === 'function' ? jetzt() : jetzt;
    const klick = positiv(zeit) ? (start(u.message, id, bot, zeit) ? { art: 'start' }
      : erlaubterKlick(u.callback_query, id, bot, s, zeit)) : null;
    s.offset = u.update_id + 1;
    if (!klick) {
      schreibe(pfad(dir), s);
      continue;
    }

    if (u.callback_query) {
      // Telegram weist abgelaufene Callback-IDs ab. Vor der Bestätigung bleibt die Aktion offen.
      schreibe(pfad(dir), s);
      if (await api('answerCallbackQuery', { callback_query_id: u.callback_query.id }) !== true) {
        throw new Error('Tastenklick unbestätigt');
      }
      zeit = typeof jetzt === 'function' ? jetzt() : jetzt;
      if (!positiv(zeit) || !erlaubterKlick(u.callback_query, id, bot, s, zeit)) continue;
    }

    const warnung = s.offen ? 'Vorige Aktion unbestätigt. Prüfe den Status im Menü.\n\n' : '';
    if (klick.art === 'start') delete s.menue;
    delete s.aktion;
    delete s.frage; // Textbestätigungen früherer Versionen werden nicht übernommen.
    s.offen = true;
    // Eine durch Absturz unterbrochene Aktion wird nicht wiederholt.
    schreibe(pfad(dir), s);
    const knopf = nonce();
    let ergebnis;
    try {
      ergebnis = nachricht(klick, knopf, dir, zeit);
    } catch {
      ergebnis = { text: 'Aktion unbestätigt. Prüfe den Status im Menü.' };
    }
    const daten = { chat_id: id, text: warnung + ergebnis.text, link_preview_options: { is_disabled: true } };
    if (ergebnis.tasten) daten.reply_markup = { inline_keyboard: ergebnis.tasten };
    const r = await api('sendMessage', daten);
    if (!privaterChat(r?.chat, id) || !positiv(r.message_id) || r.from?.id !== bot.id || r.from.is_bot !== true) {
      throw new Error('Antwort unbestätigt');
    }
    if (klick.art === 'start' && ergebnis.tasten) s.menue = { knopf, nachricht: r.message_id };
    if (ergebnis.art) s.aktion = { knopf, nachricht: r.message_id, ziel: klick.ziel, art: ergebnis.art,
      ab: zeit, bis: zeit + FRIST_MS };
    s.offen = false;
    schreibe(pfad(dir), s);
  }
  return s.offset;
}

export class Dienstfehler extends Error {
  constructor(code, sekunden) {
    super('Telegram nicht bestätigt');
    this.code = Number.isInteger(code) ? code : 0;
    this.sekunden = positiv(sekunden) ? sekunden : 0;
  }
}

export async function aufruf(token, methode, daten, anfrage = fetch) {
  const res = await anfrage('https://api.telegram.org/bot' + token + '/' + methode, {
    method: 'POST', headers: { 'content-type': 'application/json' },
    redirect: 'error', signal: AbortSignal.timeout(methode === 'getUpdates' ? 40000 : 15000),
    body: JSON.stringify(daten)
  });
  const body = await res.json().catch(() => null);
  if (!res.ok || body?.ok !== true || body.result == null) {
    throw new Dienstfehler(body?.error_code ?? res.status, body?.parameters?.retry_after ||
      Number(res.headers?.get('retry-after')));
  }
  return body.result;
}

export async function dienst(dir, chat, api, pause = warten, runden = Infinity) {
  let bot, fehler = 0;
  for (let i = 0; i < runden; i++) {
    try {
      const { offset } = stand(dir);
      if (!bot) {
        const ich = await api('getMe', {});
        if (!ich?.is_bot || !positiv(ich.id) || !/^[a-z0-9_]+$/i.test(ich.username || '')) throw new Dienstfehler(401);
        bot = ich;
      }
      const updates = await api('getUpdates', { offset, timeout: 25, allowed_updates: ['message', 'callback_query'] });
      await verarbeite(updates, chat, dir, api, Date.now, bot);
      fehler = 0;
    } catch (e) {
      const code = e instanceof Dienstfehler ? e.code : 0;
      const grund = code === 409 ? 'Konflikt. Andere Telegram-Empfänger prüfen.'
        : [401, 403].includes(code) ? 'Bot-Zugriff prüfen.'
        : code === 429 ? 'Telegram-Wartefrist.' : 'Telegram oder lokaler Stand unbestätigt.';
      const sekunden = Math.max(e instanceof Dienstfehler ? e.sekunden : 0,
        [401, 403, 409].includes(code) ? 60 : Math.min(60, 5 * 2 ** Math.min(fehler, 4)));
      if (fehler++ === 0) console.error(grund, 'Nächster Abruf frühestens in', sekunden, 's.');
      for (let rest = sekunden; rest > 0; rest -= 86400) await pause(Math.min(86400, rest) * 1000);
    }
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const dir = process.argv[2], token = process.env.TG_TOKEN?.trim(), chat = process.env.TG_CHAT?.trim();
  if (!dir || !token || !/^[1-9]\d*$/.test(chat || '')) {
    console.error('Datenordner, TG_TOKEN und private TG_CHAT erforderlich.');
    process.exitCode = 1;
  } else {
    await dienst(dir, chat, (m, b) => aufruf(token, m, b));
  }
}
