// Aether Run 3D – Eingabe: Tastatur, Wischen, Tipp-Zonen, Neigung (optional).
// Meldet Aktionen ('links'|'rechts'|'sprung'|'gleiten'|'dash'|'pause')
// an den übergebenen Callback. Keine Spiellogik hier.

export class Eingabe {
  constructor(ziel, callback, optionen = {}) {
    this.ziel = ziel;
    this.callback = callback;
    this.tippzonen = optionen.tippzonen !== false;
    this.neigung = !!optionen.neigung;
    this._start = null;
    this._wischSperreBis = 0;
    this._gammaBasis = null;
    this._spurNeigung = 0;
    this._aktiv = false;
    this._onKey = e => this._taste(e);
    this._onTouchStart = e => this._beruehrStart(e);
    this._onTouchEnd = e => this._beruehrEnde(e);
    this._onOrient = e => this._neigen(e);
  }

  start() {
    if (this._aktiv) return;
    this._aktiv = true;
    window.addEventListener('keydown', this._onKey);
    this.ziel.addEventListener('touchstart', this._onTouchStart, { passive: true });
    this.ziel.addEventListener('touchend', this._onTouchEnd, { passive: true });
    if (this.neigung) this.neigungSetzen(true);
  }

  stop() {
    this._aktiv = false;
    window.removeEventListener('keydown', this._onKey);
    this.ziel.removeEventListener('touchstart', this._onTouchStart);
    this.ziel.removeEventListener('touchend', this._onTouchEnd);
    this.neigungSetzen(false);
  }

  neigungSetzen(an) {
    this.neigung = an;
    if (an) {
      this._gammaBasis = null;
      window.addEventListener('deviceorientation', this._onOrient);
    } else {
      window.removeEventListener('deviceorientation', this._onOrient);
      this._spurNeigung = 0;
    }
  }

  _taste(e) {
    if (e.repeat) return;
    switch (e.code) {
      case 'ArrowLeft': case 'KeyA': this.callback('links'); e.preventDefault(); break;
      case 'ArrowRight': case 'KeyD': this.callback('rechts'); e.preventDefault(); break;
      case 'ArrowUp': case 'KeyW': case 'Space': this.callback('sprung'); e.preventDefault(); break;
      case 'ArrowDown': case 'KeyS': this.callback('gleiten'); e.preventDefault(); break;
      case 'ShiftLeft': case 'ShiftRight': this.callback('dash'); break;
      case 'KeyP': case 'Escape': this.callback('pause'); break;
      case 'Enter': this.callback('ok'); break;
    }
  }

  _beruehrStart(e) {
    const t = e.changedTouches[0];
    this._start = { x: t.clientX, y: t.clientY, zeit: performance.now(), id: t.identifier };
    this._wischSperreBis = performance.now() + 150;
  }

  _beruehrEnde(e) {
    if (!this._start) return;
    const t = [...e.changedTouches].find(c => c.identifier === this._start.id) || e.changedTouches[0];
    const dx = t.clientX - this._start.x;
    const dy = t.clientY - this._start.y;
    const start = this._start;
    this._start = null;
    const adx = Math.abs(dx), ady = Math.abs(dy);
    if (Math.max(adx, ady) >= 24) {
      // Wisch: dominante Richtung gewinnt, Diagonale wird toleriert.
      if (adx > ady) this.callback(dx < 0 ? 'links' : 'rechts');
      else this.callback(dy < 0 ? 'sprung' : 'gleiten');
      return;
    }
    // Tipp: nur als Tipp-Zone werten, wenn es ein kurzer Tipp war und die
    // Wisch-Sperre nicht mehr gilt (Touch darf nie beides auslösen).
    if (!this.tippzonen) return;
    if (performance.now() - start.zeit > 300) return;
    if (performance.now() < this._wischSperreBis) return;
    const breite = window.innerWidth;
    const hoehe = window.innerHeight;
    if (t.clientY < hoehe * 0.55) return; // obere Hälfte bleibt frei (HUD/Pause)
    this.callback(t.clientX >= breite / 2 ? 'sprung' : 'gleiten');
  }

  _neigen(e) {
    if (e.gamma === null || e.gamma === undefined) return;
    if (this._gammaBasis === null) { this._gammaBasis = e.gamma; return; }
    const ab = e.gamma - this._gammaBasis;
    const zone = ab < -14 ? -1 : (ab > 14 ? 1 : 0);
    if (zone !== 0 && zone !== this._spurNeigung) {
      this.callback(zone < 0 ? 'links' : 'rechts');
    }
    this._spurNeigung = zone;
  }
}
