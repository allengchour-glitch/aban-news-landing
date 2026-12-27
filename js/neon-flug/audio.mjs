import { diff, right, len } from "./space.mjs?v=34595cdd9764";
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
  spatial(state, p) {
    const c = this.ctx,
      t = c.currentTime,
      a = state.space;
    const pan = (source, pos) => {
      const d = diff(pos, p),
        project = (u) => d.x * u.x + d.y * u.y + d.z * u.z;
      const node = c.createPanner();
      node.panningModel = "HRTF";
      node.refDistance = 28;
      node.setPosition(project(right(p)), project(p.up), -project(p.f));
      source.connect(node).connect(this.fx);
      return node;
    };
    for (const e of a.fx) {
      if (e.id <= this.lastFX || state.t - e.t > 0.35 || e.kind === "gate")
        continue;
      const spark = e.kind === "spark",
        dur = spark ? 0.15 : 1.15;
      const src = c.createBufferSource(),
        filter = c.createBiquadFilter(),
        vol = c.createGain();
      src.buffer = this.noise;
      src.loop = true;
      filter.frequency.value = spark ? 4200 : 2150;
      filter.frequency.exponentialRampToValueAtTime(spark ? 180 : 62, t + dur);
      vol.gain.value = spark ? 0.19 : 0.96;
      vol.gain.exponentialRampToValueAtTime(0.001, t + dur);
      src.connect(filter).connect(vol);
      pan(vol, e);
      src.start();
      src.stop(t + dur);
    }
    this.lastFX = a.serial;
    if (t < (this.nextPass || 0)) return;
    for (const e of a.foes) {
      if (!e.hp || len(diff(e, p)) > 32) continue;
      const tone = c.createOscillator(),
        vol = c.createGain();
      tone.type = "triangle";
      tone.frequency.value = 315;
      tone.frequency.exponentialRampToValueAtTime(52, t + 0.68);
      vol.gain.value = 0.0001;
      vol.gain.linearRampToValueAtTime(0.15, t + 0.13);
      vol.gain.exponentialRampToValueAtTime(0.001, t + 0.7);
      tone.connect(vol);
      pan(vol, e);
      tone.start();
      tone.stop(t + 0.71);
      this.nextPass = t + 0.88;
      break;
    }
  }
  update(active, state, local) {
    this.select(
      ["assault", "orbit"].includes(state.mode)
        ? "perihelion-v1"
        : "nachthimmel",
    );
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
      if (!state.space && state.kills > this.kills) this.effect("kill");
      if (p.dash > 0 && !this.dashing) this.effect("dash");
    }
    if (state.space) {
      if (this.run !== state.runId) this.lastFX = 0;
      this.spatial(state, p);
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
      boost
        ? 1750
        : state.space
          ? 130 + p.speed * 18
          : 340 + Math.abs(p.x) * 22,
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
