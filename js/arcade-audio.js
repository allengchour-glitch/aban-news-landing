// Ein Audiokontext pro Spiel. Die Musik läuft unabhängig von der Bildrate.
(function () {
  "use strict";
  class ArcadeMixer {
    constructor(track, enabled = true) {
      this.track = track;
      this.enabled = enabled;
      this.music = 0.45;
      this.effects = 0.65;
      this.playing = false;
      this.rate = 1;
      document.addEventListener("visibilitychange", () => {
        if (document.hidden) this.suspend();
        else if (this.enabled && this.playing) this.unlock();
      });
      window.addEventListener("pagehide", () => this.suspend());
      window.addEventListener("pageshow", () => {
        if (this.playing && this.enabled) this.unlock();
      });
    }
    unlock() {
      if (!this.enabled || document.hidden) return;
      const Audio = window.AudioContext || window.webkitAudioContext;
      if (!Audio) return;
      try {
        if (!this.ctx) {
          const c = this.ctx = new Audio();
          this.score = c.createGain();
          this.fx = c.createGain();
          const limiter = c.createDynamicsCompressor();
          limiter.threshold.value = -12;
          limiter.ratio.value = 6;
          this.score.connect(limiter);
          this.fx.connect(limiter);
          limiter.connect(c.destination);
          this.noise = c.createBuffer(1, c.sampleRate * 2, c.sampleRate);
          const samples = this.noise.getChannelData(0);
          for (let i=0;i<samples.length;i++) samples[i] = Math.random()*2-1;
          this.score.gain.value = 0;
          this.fx.gain.value = this.effects;
        }
        if (this.ctx.state !== "running") this.ctx.resume().catch(() => {});
        this.mix();
        if (!this.loading && !this.source) this.load();
      } catch (_) { /* Das Spiel bleibt auch ohne Audio bedienbar. */ }
    }
    async load() {
      const track = this.track;
      this.loading = true;
      try {
        const r = await fetch("/audio/arcade/"+track+".mp3");
        if (!r.ok) throw Error("Musik fehlt");
        const c = this.ctx;
        const buffer = await c.decodeAudioData(await r.arrayBuffer());
        if (track !== this.track) return;
        const s = this.source = c.createBufferSource();
        s.buffer = buffer;
        s.loop = true;
        s.playbackRate.value = this.rate;
        s.connect(this.score);
        const offset = this.origin == null ? 0 : (c.currentTime-this.origin) % buffer.duration;
        s.start(0,Math.max(0,offset));
        this.mix();
      } catch (_) { /* Nächster Start versucht den Abruf erneut. */ }
      finally {
        this.loading = false;
        if (track !== this.track && this.enabled) this.load();
      }
    }
    select(track) {
      if (track === this.track) return;
      this.track = track;
      this.origin = null;
      if (this.source) { this.source.stop(); this.source.disconnect(); this.source = null; }
      if (this.ctx && this.enabled && !this.loading) this.load();
    }
    align(offset) {
      if (!this.ctx) return;
      this.origin = this.ctx.currentTime-offset;
      if (!this.source) return;
      const buffer=this.source.buffer;
      this.source.stop();
      this.source.disconnect();
      const s=this.source=this.ctx.createBufferSource();
      s.buffer=buffer;
      s.loop=true;
      s.connect(this.score);
      s.start(0,offset);
    }
    mix() {
      if (!this.ctx) return;
      const t = this.ctx.currentTime;
      this.score.gain.setTargetAtTime(this.playing && this.enabled ? this.music : 0,t,.08);
      this.fx.gain.setTargetAtTime(this.enabled ? this.effects : 0,t,.018);
      this.source?.playbackRate.setTargetAtTime(this.rate,t,.35);
    }
    suspend() {
      if (this.ctx && this.ctx.state !== "closed") this.ctx.suspend().catch(() => {});
    }
    setEnabled(value) {
      this.enabled = value;
      if (value) this.unlock();
      else { this.mix(); this.suspend(); }
    }
    play(value) {
      if (value === this.playing) return;
      this.playing = value;
      this.mix();
    }
    note(from,to,duration,gain,type="sine",delay=0) {
      if (!this.ctx || !this.enabled || document.hidden) return;
      const c = this.ctx, start = c.currentTime + delay;
      const env = c.createGain();
      const noisy = type === "noise";
      const src = noisy ? c.createBufferSource() : c.createOscillator();
      const voice = noisy ? c.createBiquadFilter() : src;
      if (noisy) {
        src.buffer=this.noise;
        voice.type="bandpass";
        voice.Q.value=.7;
        src.connect(voice);
      } else src.type=type;
      voice.frequency.setValueAtTime(from,start);
      voice.frequency.exponentialRampToValueAtTime(to,start+duration);
      env.gain.setValueAtTime(0,start);
      env.gain.linearRampToValueAtTime(gain,start+.008);
      env.gain.exponentialRampToValueAtTime(.0001,start+duration);
      voice.connect(env);
      env.connect(this.fx);
      src.start(start);
      src.stop(start+duration+.01);
    }
  }
  window.ArcadeMixer = ArcadeMixer;
})();
