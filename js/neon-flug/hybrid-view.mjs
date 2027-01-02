import { AdaptiveScale } from "./timing.mjs?v=ee99b5d9a1ea";
import { SpaceView } from "./space-view.mjs?v=a3722870b530";
import { fleet } from "./fleet.mjs?v=4adeebcf4442";
import { FastFlightView } from "./fast-view.mjs?v=71f0b51f292c";
import { FlightView as WebGLFlightView } from "./view.mjs?v=506140f8b914";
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
    this.scale = new AdaptiveScale();
    if (mode === "auto" && navigator.maxTouchPoints) this.scale.scale = 0.85;
    this.mode = mode;
    this.warning = "";
    {
      try {
        if (!this.high) this.high = new WebGLFlightView(this.container, mode);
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
      if (!this.fast.canvas.hidden) this.fast.canvas.hidden = true;
      if (r.domElement.hidden) r.domElement.hidden = false;
      if (!this.orbit) this.orbit = new SpaceView(r);
      if (this.orbit.overlay.hidden) this.orbit.overlay.hidden = false;
      this.orbit.full = this.mode === "high";
      this.orbit.low =
        this.mode === "low" ||
        (this.mode === "auto" && this.scale.scale <= 0.7);
      if (this.mode === "auto" && args[2] === "game")
        this.scale.sample(args[3]);
      const cap =
        this.mode === "high"
          ? 2
          : this.mode === "low"
            ? 0.55
            : this.scale.scale;
      const ratio = Math.min(
        cap,
        devicePixelRatio,
        Math.sqrt(
          (this.mode === "high" ? 3686400 : 1600000) /
            (innerWidth * innerHeight),
        ),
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
