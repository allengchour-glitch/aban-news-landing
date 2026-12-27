import { SpaceView } from "./space-view.mjs?v=7fa29d836ef4";
import { fleet } from "./fleet.mjs?v=f3c3dd3f92d1";
import { FastFlightView } from "./fast-view.mjs?v=dc134e55ad67";
import { FlightView as WebGLFlightView } from "./view.mjs?v=eb91e80742ef";
export class FlightView {
  constructor(container) {
    this.container = container;
    this.fast = new FastFlightView(container);
    this.high = null;
    this.active = this.fast;
    this.reduced = false;
    this.warning = "";
  }
  get renderer() {
    return this.active.renderer;
  }
  get backend() {
    return this.active === this.fast ? this.fast.backend : null;
  }
  quality(mode) {
    this.mode = mode;
    this.warning = "";
    {
      try {
        if (!this.high) this.high = new WebGLFlightView(this.container);
        this.active = this.high;
        this.high.quality(mode);
      } catch {
        this.active = this.fast;
        this.fast.quality("auto");
        this.warning =
          "3D ist hier nicht verfügbar. Der Schnellmodus bleibt aktiv.";
      }
    }
    this.fast.canvas.hidden = this.active !== this.fast;
    if (this.high)
      this.high.renderer.domElement.hidden = this.active !== this.high;
  }
  update(...args) {
    const free = args[0]?.mode === "orbit" && args[0]?.space;
    if (this.freeMode !== !!free) {
      this.freeMode = !!free;
      if (this.orbit) this.orbit.overlay.hidden = !free;
      if (!free) this.quality(this.mode);
    }
    if (free) {
      if (!this.high) {
        const q = this.mode;
        this.quality("high");
        this.mode = q;
        if (!this.high) {
          document.getElementById("fatalText").textContent =
            "Für den freien Flug brauchst du WebGL. Wähle einen Streckenmodus im Hangar.";
          document.getElementById("fatal").hidden = false;
          return;
        }
      }
      const r = this.high.renderer;
      this.active = this.high;
      this.fast.canvas.hidden = true;
      r.domElement.hidden = false;
      if (!this.orbit) this.orbit = new SpaceView(r);
      this.orbit.overlay.hidden = false;
      const cap = this.mode === "high" ? 1.4 : this.mode === "low" ? 0.65 : 1;
      const ratio = Math.min(
        cap,
        devicePixelRatio,
        Math.sqrt(1380000 / (innerWidth * innerHeight)),
      );
      if (r.getPixelRatio() !== ratio) r.setPixelRatio(ratio);
      this.orbit.update(args[0], args[1], args[3], this.reduced);
      return;
    }
    this.active.reduced = this.reduced;
    const [state, local] = args;
    const space =
      this.active === this.high &&
      state?.mode === "assault" &&
      state.phase !== "briefing";
    const v = this.fast;
    v.canvas.hidden = this.active !== v && !space;
    if (space) {
      v.reduced = this.reduced;
      v.w = innerWidth;
      v.h = innerHeight;
      v.ctx.setTransform(v.ratio, 0, 0, v.ratio, 0, 0);
      v.cameraX = state.players[local]?.x * 0.12 || 0;
      fleet(v, state);
    }
    this.active.update(...args);
  }
  burst(...args) {
    if (!this.freeMode) this.active.burst(...args);
  }
}
