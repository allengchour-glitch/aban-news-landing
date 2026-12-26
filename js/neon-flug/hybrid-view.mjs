import { fleet } from "./fleet.mjs?v=4d8b2dca8f4b";
import { FastFlightView } from "./fast-view.mjs?v=e6c165c79795";
import { FlightView as WebGLFlightView } from "./view.mjs?v=290514cfff9f";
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
    this.warning = "";
    if (mode === "high") {
      try {
        if (!this.high) this.high = new WebGLFlightView(this.container);
        this.active = this.high;
        this.high.quality("high");
      } catch {
        this.active = this.fast;
        this.fast.quality("auto");
        this.warning =
          "3D ist hier nicht verfügbar. Der Schnellmodus bleibt aktiv.";
      }
    } else {
      this.active = this.fast;
      this.fast.quality(mode);
    }
    this.fast.canvas.hidden = this.active !== this.fast;
    if (this.high)
      this.high.renderer.domElement.hidden = this.active !== this.high;
  }
  update(...args) {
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
    this.active.burst(...args);
  }
}
