export class FlightAudio extends window.ArcadeMixer {
  constructor(settings) {
    super("perihelion-v1", settings.sound !== false);
    this.settings = settings;
    this.volumes();
  }
  volumes() {
    this.music = this.settings.music / 100;
    this.effects = this.settings.effects / 100;
    this.mix();
  }
  unlock() {
    super.unlock();
    if (!this.ctx || this.engine) return;
    const c = this.ctx;
    this.engine = c.createGain();
    this.engine.gain.value = 0;
    this.air = c.createBiquadFilter();
    this.air.type = "bandpass";
    this.air.Q.value = 0.8;
    const wind = c.createBufferSource();
    wind.buffer = this.noise;
    wind.loop = true;
    wind.connect(this.air).connect(this.engine).connect(this.fx);
    wind.start();
  }
  effect(kind) {
    if (!this.enabled || !this.ctx) return;
    const n = this.note.bind(this);
    if (kind === "warning") {
      n(560, 880, 0.13, 0.14, "sine");
      n(560, 880, 0.13, 0.14, "sine", 0.19);
    } else if (kind === "ring") {
      for (const [i, f] of [880, 1320, 1760].entries())
        n(f, f, 0.38, 0.21 / (i + 1), "sine", 0.054 * i);
    } else if (kind === "hit" || kind === "kill") {
      if (kind === "kill") {
        n(145, 34, 0.58, 0.68, "sine");
        n(2000, 130, 0.44, 0.38, "noise", 0.09);
        n(850, 78, 0.38, 0.27, "noise", 0.17);
      }
      n(210, 38, 0.4, 0.58, "triangle");
      n(3200, 130, 0.52, 0.79, "noise");
      n(650, 80, 0.28, 0.3, "noise", 0.08);
    } else if (kind === "shoot") {
      n(1390, 83, 0.16, 0.13, "triangle");
      n(510, 92, 0.12, 0.08, "sawtooth", 0.016);
      n(210, 64, 0.105, 0.22, "sine");
      n(5400, 720, 0.105, 0.28, "noise");
    } else if (kind === "dash" || kind === "launch") {
      n(140, 4900, 0.68, 0.85, "noise");
      n(95, kind === "launch" ? 310 : 750, 0.55, 0.28, "triangle");
      n(3400, 220, 0.7, 0.58, "noise", 0.14);
    } else if (kind === "rescue" || kind === "win") {
      [370, 440, 554, 740, 1109].forEach((f, i) =>
        n(f, f, 0.9, 0.2, "sine", i * 0.1),
      );
    }
  }
  update(active, state, local) {
    this.select(state.mode === "assault" ? "perihelion-v1" : "nachthimmel");
    if (!this.enabled || !this.ctx || !this.engine) return;
    if (active !== this.playing) {
      this.play(active);
      if (active) this.effect("launch");
      else this.engine.gain.setTargetAtTime(0, this.ctx.currentTime, 0.06);
    }
    if (!active || document.hidden) return;
    const p = state.players[local],
      t = this.ctx.currentTime;
    const boost = p.dash > 0 || state.overdrive > 0;
    if (this.run === state.runId) {
      if (state.shotSerial > this.shots) this.effect("shoot");
      if (state.kills > this.kills) this.effect("kill");
      if (p.dash > 0 && !this.dashing) this.effect("dash");
    }
    this.dashing = p.dash > 0;
    if (active && state.mode === "assault" && !this.settings.reduced) {
      const pass = Math.floor((state.t + 0.06) / 8);
      if (pass !== this.flyby) {
        this.flyby = pass;
        this.note(1450, 112, 0.85, 0.4, "noise");
        this.note(260, 65, 0.75, 0.17, "sawtooth");
      }
    }
    this.shots = state.shotSerial;
    this.kills = state.kills;
    this.run = state.runId;
    if (t < this.next) return;
    this.next = t + 0.08;
    this.air.frequency.setTargetAtTime(
      boost ? 1750 : 340 + Math.abs(p.x) * 22,
      t,
      0.12,
    );
    this.engine.gain.setTargetAtTime(!p.hp ? 0 : boost ? 0.34 : 0.13, t, 0.1);
    const rate = 1 + state.level * 0.025 + (state.overdrive > 0 ? 0.055 : 0);
    if (rate !== this.rate) {
      this.rate = rate;
      this.mix();
    }
  }
  silence() {
    this.play(false);
    if (this.engine) this.engine.gain.value = 0;
    this.suspend();
  }
}
