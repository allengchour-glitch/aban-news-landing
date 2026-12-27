/* Live-Agent (API) – Daniel als echter KI-Agent (NEU, von Muse, 26.12.2026)
 * Besitzer-Vorgabe 13:28: «KI Live Agent, der auch richtig redet, mit API».
 *
 * ARCHITEKTUR (ehrlich + sicher):
 *  - Weg: ElevenLabs Conversational AI (bei Muse verbunden). Einbettung über
 *    das offizielle Widget mit der ÖFFENTLICHEN Agent-ID.
 *  - KEIN API-Key im Frontend: Diese Seite ist statisch und öffentlich – ein
 *    Key im Code wäre für jeden Besucher lesbar und missbrauchbar. Die
 *    Agent-ID ist dagegen genau für die öffentliche Einbettung gedacht.
 *  - Die Agent-Erstellung im ElevenLabs-Konto des Besitzers (verbraucht
 *    dessen Credits) ist ein separater Schritt mit Besitzer-Ja und hier
 *    NICHT ausgeführt. Solange AGENT_ID leer ist, zeigt der Modus ehrlich
 *    «noch nicht eingerichtet» – kein Fake-Chat.
 *  - Fallback: Ohne Agent/Internet/Mikro läuft das bisherige Gespräch
 *    (live-gespraech.js: TTS + Intents + Satz-Varianten) unverändert weiter.
 *  - Datenschutz: Das Mikro-Audio geht an die ElevenLabs-API. Der Hinweis
 *    steht VOR dem Start im Dialog; «Beenden» entfernt das Widget wirklich.
 */
'use strict';

/* EINZIGE Konfig-Stelle: öffentliche ElevenLabs-Agent-ID hier eintragen,
 * sobald der Agent im Konto des Besitzers erstellt ist. Leer = nicht eingerichtet. */
const LIVE_AGENT_ID = 'agent_3401mas5ah6feky9a0ysz19e4zd8';
const LIVE_AGENT_WIDGET_SRC = 'https://unpkg.com/@elevenlabs/convai-widget-embed';

/** Zustand aus der Konfiguration ableiten (testbar, ohne DOM). */
function agentZustand() {
  return LIVE_AGENT_ID && LIVE_AGENT_ID.trim()
    ? { bereit: true, text: 'Live-Agent bereit.' }
    : { bereit: false, text: 'Live-Agent noch nicht eingerichtet: Es fehlt die Agent-ID. Der Agent wird im ElevenLabs-Konto erstellt (separater Schritt mit Besitzer-Ja) – bis dahin läuft das bisherige Gespräch mit Daniels Stimme und Antworten aus dem Studio.' };
}

/** Widget-Script genau einmal laden; Fehler werden gemeldet, nicht versteckt. */
function ladeWidget(doc, src = LIVE_AGENT_WIDGET_SRC) {
  return new Promise((resolve, reject) => {
    if (doc.querySelector('script[data-live-agent]')) return resolve(true);
    const s = doc.createElement('script');
    s.src = src; s.async = true; s.dataset.liveAgent = '1';
    s.onload = () => resolve(true);
    s.onerror = () => reject(new Error('Widget konnte nicht geladen werden (Netzwerk?)'));
    doc.head.appendChild(s);
  });
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { LIVE_AGENT_ID, LIVE_AGENT_WIDGET_SRC, agentZustand, ladeWidget };
}

/* ---------- Browser-Klebe-Schicht ---------- */
if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => {
    const $ = id => document.getElementById(id);
    try {
      const zustand = agentZustand();
      const d = document.createElement('dialog');
      d.id = 'agentDialog'; d.setAttribute('aria-labelledby', 'agentTitel');
      d.innerHTML = '<div class="row"><h2 id="agentTitel">Live-Agent Daniel (echte KI, per API)</h2>' +
        '<button class="dismiss" id="agentZu" aria-label="Schliessen">×</button></div>' +
        '<p><strong>Daniel ist eine KI.</strong> In diesem Modus sprichst du frei mit einem ' +
        'KI-Agenten (ElevenLabs Conversational AI) statt mit festen Antworten.</p>' +
        '<p><strong>Datenschutz, bevor das Mikro angeht:</strong> Deine Sprache wird zur ' +
        'Beantwortung an die ElevenLabs-API übertragen und dort verarbeitet. Es wird nichts ' +
        'im Studio gespeichert. «Beenden» trennt die Verbindung wirklich.</p>' +
        '<p id="agentStatus" role="status"></p>' +
        '<div id="agentFläche"></div>' +
        '<div class="row"><button type="button" id="agentStart">Live-Agent starten</button>' +
        '<button type="button" id="agentStopp" class="warn" disabled>Beenden</button>' +
        '<button type="button" id="agentFallback">Zum bisherigen Gespräch</button></div>';
      document.body.appendChild(d);
      const status = d.querySelector('#agentStatus');
      const flaeche = d.querySelector('#agentFläche');
      const startKnopf = d.querySelector('#agentStart');
      const stoppKnopf = d.querySelector('#agentStopp');
      status.textContent = zustand.text;
      if (!zustand.bereit) startKnopf.disabled = true;

      startKnopf.onclick = async () => {
        status.textContent = 'Live-Agent lädt …';
        try {
          await ladeWidget(document);
          flaeche.replaceChildren();
          const w = document.createElement('elevenlabs-convai');
          w.setAttribute('agent-id', LIVE_AGENT_ID);
          flaeche.appendChild(w);
          status.textContent = 'Live-Agent läuft – Mikro-Freigabe im Widget bestätigen. Daniel hört zu.';
          startKnopf.disabled = true; stoppKnopf.disabled = false;
        } catch (e) {
          status.textContent = 'Der Live-Agent konnte nicht laden (' + e.message + '). Das bisherige Gespräch unten funktioniert weiter.';
        }
      };
      const beenden = () => {
        flaeche.replaceChildren();           // Widget entfernen = Verbindung beenden
        status.textContent = 'Live-Agent beendet.';
        startKnopf.disabled = !zustand.bereit; stoppKnopf.disabled = true;
      };
      stoppKnopf.onclick = beenden;
      d.querySelector('#agentZu').onclick = () => { beenden(); d.close(); };
      d.querySelector('#agentFallback').onclick = () => {
        beenden(); d.close();
        const lg = $('lgDialog'); if (lg && typeof lg.showModal === 'function') lg.showModal();
      };

      /* Einstieg: Knopf im Live-Gespräch-Dialog (wird von premium.js erzeugt) */
      const beobachter = new MutationObserver(() => {
        const lg = $('lgDialog');
        if (lg && !$('agentOeffnen')) {
          const b = document.createElement('button');
          b.id = 'agentOeffnen'; b.type = 'button';
          b.textContent = zustand.bereit ? 'Live-Agent (echte KI) starten' : 'Live-Agent (echte KI) – noch nicht eingerichtet';
          b.onclick = () => { if (typeof d.showModal === 'function') d.showModal(); };
          const fuss = lg.querySelector('.row');
          (fuss || lg).appendChild(b);
        }
      });
      beobachter.observe(document.body, { childList: true, subtree: true });
    } catch (_) { /* Live-Agent bleibt optional, Fallback-Gespräch läuft weiter */ }
  });
}
