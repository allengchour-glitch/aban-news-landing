// Der Raum bleibt offen. Je zwei Plätze erhalten einen eigenen Spielkanal.
export function wechsel(istHost, ich, netz, stop) {
  let aktiv,
    rahmen,
    bereit = false,
    partnerDa = false,
    an = false,
    rolle,
    empfänger,
    status,
    stand;
  const zurück = document.createElement("button");
  zurück.id = "zurueck";
  zurück.textContent = "‹ Platz";
  zurück.hidden = true;
  document.body.append(zurück);
  function schliessen() {
    aktiv = null;
    zurück.hidden = true;
    rahmen?.remove();
    rahmen = null;
    empfänger = status = null;
    an = bereit = partnerDa = false;
  }
  function ende() {
    if (istHost()) stop();
    else netz()?.senden({ ende: aktiv });
  }
  zurück.onclick = ende;
  window.addEventListener("message", (e) => {
    if (!aktiv || e.source !== rahmen?.contentWindow || e.origin !== location.origin) return;
    if (e.data === "mini-back" || e.data === "nochmal") ende();
  });
  function weiter(von, m) {
    const i = stand?.paar.indexOf(von) ?? -1;
    if (i < 0 || m?.spiel !== aktiv) return;
    const an = stand.paar[i ^ 1];
    if (an === "host" || !istHost()) lesen(m);
    else netz()?.an(an, m);
  }
  function senden(d) {
    const m = { spiel: aktiv, d };
    if (istHost()) weiter("host", m);
    else netz()?.senden(m);
  }
  function lesen(m) {
    if (m.spiel !== aktiv || !m.d) return;
    if (m.d.t === "geladen") {
      partnerDa = true;
      if (bereit && !an) starten();
    } else if (bereit) empfänger?.(m.d);
  }
  function starten() {
    an = true;
    senden({ t: "geladen" });
    status?.("connected");
  }
  function anzeigen(w) {
    if (!w) {
      if (aktiv) schliessen();
      return;
    }
    if (w.id === aktiv) {
      if (bereit && !an) senden({ t: "geladen" });
      return;
    }
    const eintrag = window.MixCatalog.find((e) => e.s === w.key);
    if (!eintrag || !Array.isArray(w.paar) || !Number.isSafeInteger(w.id)) return;
    schliessen();
    stand = w;
    const i = w.paar.indexOf(ich());
    if (i < 0) return;
    aktiv = w.id;
    rolle = i % 2 ? "join" : "host";
    zurück.hidden = false;
    rahmen = document.createElement("iframe");
    rahmen.title = eintrag.n;
    rahmen.src = "/minispiele/" + eintrag.s + "?duo=1&seed=" + w.id;
    rahmen.onload = () => {
      if (aktiv !== w.id) return;
      const win = rahmen.contentWindow;
      if (!win.KoopStart) {
        ende();
        return;
      }
      win.KoopStart(
        {
          role: rolle,
          onMessage: (f) => (empfänger = f),
          onStatus: (f) => (status = f),
          send: (d) => senden(structuredClone(d)),
        },
        w.id,
      );
      bereit = true;
      senden({ t: "geladen" });
      if (partnerDa) starten();
    };
    document.body.append(rahmen);
  }
  return {
    anzeigen,
    weiter,
    lesen,
    get aktiv() {
      return aktiv;
    },
  };
}
