export class FlightAudio extends window.ArcadeMixer {
  constructor(settings) {
    super("nachthimmel", settings.sound !== false);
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
    this.air.Q.value = .8;
    const wind = c.createBufferSource();
    wind.buffer = this.noise;
    wind.loop = true;
    wind.connect(this.air).connect(this.engine).connect(this.fx);
    wind.start();
  }
  effect(kind) {
    if (!this.enabled || !this.ctx) return;
    const n = this.note.bind(this);
    if(kind==="warning"){
      n(560,880,.13,.14,"sine");
      n(560,880,.13,.14,"sine",.19);
    } else if (kind === "ring") {
      for (const [i,f] of [880,1320,1760].entries()) n(f,f,.38,.21/(i+1),"sine",.054*i);
    } else if (kind === "hit" || kind === "kill") {
      if(kind==="kill"){
        n(145,34,.58,.68,"sine");
        n(2000,130,.44,.38,"noise",.09);
        n(850,78,.38,.27,"noise",.17);
      }
      n(210,38,.4,.58,"triangle");
      n(3200,130,.52,.79,"noise");
      n(650,80,.28,.3,"noise",.08);
    } else if (kind === "shoot") {
      n(880,105,.145,.135,"triangle");
      n(210,64,.105,.22,"sine");
      n(5400,720,.105,.28,"noise");
    } else if (kind === "dash" || kind === "launch") {
      n(140,4900,.68,.85,"noise");
      n(95,kind === "launch" ? 310 : 750,.55,.28,"triangle");
      n(3400,220,.7,.58,"noise",.14);
    } else if (kind === "rescue" || kind === "win") {
      [370,440,554,740,1109].forEach((f,i)=>n(f,f,.9,.2,"sine",i*.1));
    }
  }
  update(active, state, local) {
    if (!this.enabled || !this.ctx || !this.engine) return;
    if (active !== this.playing) {
      this.play(active);
      if (active) this.effect("launch");
      else this.engine.gain.setTargetAtTime(0,this.ctx.currentTime,.06);
    }
    if (!active || document.hidden) return;
    const p = state.players[local], t = this.ctx.currentTime;
    const boost = p.dash > 0 || state.overdrive > 0;
    if (this.run === state.runId) {
      if (state.shotSerial > this.shots) this.effect("shoot");
      if (state.kills > this.kills) this.effect("kill");
      if (p.dash > 0 && !this.dashing) this.effect("dash");
    }
    this.dashing = p.dash > 0;
    this.shots = state.shotSerial;
    this.kills = state.kills;
    this.run = state.runId;
    if (t < this.next) return;
    this.next=t+.08;
    this.air.frequency.setTargetAtTime(boost ? 1750 : 340+Math.abs(p.x)*22,t,.12);
    this.engine.gain.setTargetAtTime(!p.hp ? 0 : boost ? .34 : .13,t,.1);
    const rate = 1+state.level*.025+(state.overdrive > 0 ? .055 : 0);
    if (rate !== this.rate) { this.rate=rate; this.mix(); }
  }
  silence() {
    this.play(false);
    if (this.engine) this.engine.gain.value=0;
    this.suspend();
  }
}
