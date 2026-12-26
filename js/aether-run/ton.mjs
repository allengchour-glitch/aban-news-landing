// Aether Run 3D – Ton: alles synthetisiert (WebAudio), keine Dateien.
// Wind steigt mit dem Tempo, Ring-Klänge steigen in einer Tonleiter-Kette,
// Sturz ist tief und kurz. Musik des Alt-Spiels («Nachthimmel») wird hier
// nicht nachgebaut – der Wind + die Klänge tragen den Lauf.

export class Ton {
  constructor() {
    this.ctx = null;
    this.an = true;
    this._kette = 0;
    this._kettenZeit = 0;
  }

  // Muss aus einer Nutzer-Geste heraus aufgerufen werden.
  bereit() {
    if (this.ctx) {
      if (this.ctx.state === 'suspended') this.ctx.resume();
      return;
    }
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      this.ctx = new AC();
      this.master = this.ctx.createGain();
      this.master.gain.value = this.an ? 0.5 : 0;
      this.master.connect(this.ctx.destination);
      // Wind: gelooptes Rauschen durch einen Bandpass.
      const laenge = this.ctx.sampleRate * 2;
      const puffer = this.ctx.createBuffer(1, laenge, this.ctx.sampleRate);
      const daten = puffer.getChannelData(0);
      let letztes = 0;
      for (let i = 0; i < laenge; i++) {
        const weiss = Math.random() * 2 - 1;
        letztes = (letztes + 0.02 * weiss) / 1.02; // rosa-artig
        daten[i] = letztes * 3;
      }
      this.windQuelle = this.ctx.createBufferSource();
      this.windQuelle.buffer = puffer;
      this.windQuelle.loop = true;
      this.windFilter = this.ctx.createBiquadFilter();
      this.windFilter.type = 'bandpass';
      this.windFilter.frequency.value = 400;
      this.windFilter.Q.value = 0.6;
      this.windGain = this.ctx.createGain();
      this.windGain.gain.value = 0;
      this.windQuelle.connect(this.windFilter).connect(this.windGain).connect(this.master);
      this.windQuelle.start();
    } catch {
      this.ctx = null;
    }
  }

  setzeAn(an) {
    this.an = an;
    if (this.master) this.master.gain.setTargetAtTime(an ? 0.5 : 0, this.ctx.currentTime, 0.05);
  }

  // Pro Frame: Wind ans Tempo koppeln (0 = Menü/Stille).
  wind(tempo, laeuft) {
    if (!this.ctx || !this.windGain) return;
    const t = this.ctx.currentTime;
    const ziel = laeuft ? Math.min(0.30, 0.04 + tempo * 0.008) : 0;
    this.windGain.gain.setTargetAtTime(ziel, t, 0.15);
    this.windFilter.frequency.setTargetAtTime(300 + tempo * 28, t, 0.2);
  }

  _klang(freq, dauer, typ = 'sine', laut = 0.18, gleitNach = null) {
    if (!this.ctx || !this.an) return;
    const t = this.ctx.currentTime;
    const o = this.ctx.createOscillator();
    const g = this.ctx.createGain();
    o.type = typ;
    o.frequency.setValueAtTime(freq, t);
    if (gleitNach) o.frequency.exponentialRampToValueAtTime(gleitNach, t + dauer);
    g.gain.setValueAtTime(laut, t);
    g.gain.exponentialRampToValueAtTime(0.001, t + dauer);
    o.connect(g).connect(this.master);
    o.start(t);
    o.stop(t + dauer + 0.02);
  }

  ereignis(art) {
    if (!this.ctx || !this.an) return;
    const jetzt = performance.now();
    switch (art) {
      case 'ring': {
        if (jetzt - this._kettenZeit > 1600) this._kette = 0;
        this._kettenZeit = jetzt;
        const toene = [523.25, 587.33, 659.25, 783.99, 880, 1046.5, 1174.7, 1318.5];
        this._klang(toene[Math.min(this._kette, toene.length - 1)], 0.22, 'sine', 0.16);
        this._kette++;
        break;
      }
      case 'nah': this._klang(220, 0.09, 'triangle', 0.10, 330); break;
      case 'dash': this._klang(180, 0.25, 'sawtooth', 0.06, 720); break;
      case 'gleitflug-an': this._klang(392, 0.3, 'sine', 0.10, 784); break;
      case 'overdrive-an': this._klang(261.6, 0.4, 'sawtooth', 0.08, 1046.5); break;
      case 'schild-verbraucht': this._klang(740, 0.2, 'square', 0.08, 370); break;
      case 'portal': this._klang(196, 0.6, 'sine', 0.14, 1568); break;
      case 'sturz':
        this._klang(110, 0.5, 'sawtooth', 0.20, 38);
        this._klang(55, 0.7, 'sine', 0.22, 30);
        break;
      case 'leben-verloren': this._klang(330, 0.35, 'triangle', 0.14, 165); break;
      case 'klick': this._klang(660, 0.06, 'sine', 0.08); break;
    }
  }
}
