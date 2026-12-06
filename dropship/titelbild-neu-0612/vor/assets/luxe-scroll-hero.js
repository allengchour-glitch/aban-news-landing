import { Component } from '@theme/component';

/**
 * Play the homepage film while it is visible. The browser advances the video
 * on its own timeline, including during scrolling.
 */
export function mountScrollHero(root, options = {}) {
  const stage = root?.querySelector('[data-scroll-stage]');
  const video = stage?.querySelector('[data-scroll-video]');
  const controls = stage?.querySelector('[data-scroll-controls]');
  const button = controls?.querySelector('[data-scroll-hold]');
  const labels = root?.dataset;
  if (!video?.dataset.src || !button || !labels.holdLabel || !labels.resumeLabel ||
      !window.IntersectionObserver || !window.matchMedia) return () => {};

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const forcedColors = matchMedia('(forced-colors: active)');
  const mobile = matchMedia('(max-width: 760px), (max-width: 1000px) and (hover: none) and (pointer: coarse)');
  const connection = navigator.connection;
  const controller = new AbortController();
  const { signal } = controller;
  let inView = false;
  let userPaused = false;
  let autoplayBlocked = false;
  let loadingPlayback = false;
  let syncAfterPlay = false;
  let mediaFailed = false;
  let bufferingTimer;

  const canPlay = () => !signal.aborted && !mediaFailed && !options.forcePoster &&
    !reduced.matches && !forcedColors.matches && !connection?.saveData &&
    !/^(slow-)?2g$/.test(connection?.effectiveType || '') &&
    !(Number.isFinite(navigator.deviceMemory) && navigator.deviceMemory <= 2);

  function reflectPlayback() {
    button.textContent = video.paused ? labels.resumeLabel : labels.holdLabel;
    controls.hidden = !canPlay() || !inView || document.hidden;
  }

  function usePoster() {
    clearTimeout(bufferingTimer);
    if (controls.contains(document.activeElement) && !document.hidden) root.focus({ preventScroll: true });
    delete root.dataset.hasFrame;
    video.pause();
    if (video.hasAttribute('src')) {
      video.removeAttribute('src');
      video.preload = 'none';
      video.load();
    }
  }

  async function syncPlayback() {
    if (!canPlay()) {
      usePoster();
      reflectPlayback();
      return;
    }
    if (!inView || document.hidden) {
      video.pause();
      reflectPlayback();
      return;
    }
    reflectPlayback();
    if (loadingPlayback) {
      syncAfterPlay = true;
      return;
    }

    const url = mobile.matches && video.dataset.srcMobile ? video.dataset.srcMobile : video.dataset.src;
    if (video.getAttribute('src') !== url) {
      delete root.dataset.hasFrame;
      video.preload = 'auto';
      video.setAttribute('src', url);
      autoplayBlocked = false;
    }

    if (userPaused || autoplayBlocked || !video.paused) return;
    loadingPlayback = true;
    try {
      await video.play();
    } catch (error) {
      if (error?.name !== 'AbortError') autoplayBlocked = true;
    } finally {
      loadingPlayback = false;
      if (!canPlay() || !inView || document.hidden || userPaused) video.pause();
      reflectPlayback();
      if (syncAfterPlay) {
        syncAfterPlay = false;
        if (!signal.aborted) queueMicrotask(syncPlayback);
      }
    }
  }

  video.muted = true;
  video.playsInline = true;
  video.loop = true;
  video.autoplay = false;
  video.addEventListener('playing', () => {
    clearTimeout(bufferingTimer);
    if (canPlay() && inView && !document.hidden) root.dataset.hasFrame = 'true';
    reflectPlayback();
  }, { signal });
  video.addEventListener('waiting', () => {
    if (!mobile.matches || !root.dataset.hasFrame) return;
    clearTimeout(bufferingTimer);
    bufferingTimer = setTimeout(() => {
      if (!video.paused && video.readyState < HTMLMediaElement.HAVE_FUTURE_DATA) {
        delete root.dataset.hasFrame;
      }
    }, 700);
  }, { signal });
  video.addEventListener('pause', () => {
    clearTimeout(bufferingTimer);
    reflectPlayback();
  }, { signal });
  video.addEventListener('error', () => {
    if (!video.hasAttribute('src')) return;
    mediaFailed = true;
    usePoster();
    reflectPlayback();
  }, { signal });

  button.addEventListener('click', () => {
    userPaused = !video.paused;
    if (userPaused) {
      video.pause();
      return;
    }
    autoplayBlocked = false;
    syncPlayback();
  }, { signal });
  document.addEventListener('visibilitychange', syncPlayback, { signal });
  for (const query of [reduced, forcedColors, mobile]) query.addEventListener('change', syncPlayback, { signal });
  connection?.addEventListener?.('change', syncPlayback, { signal });

  const intersection = new IntersectionObserver(([entry]) => {
    inView = entry.intersectionRatio >= 0.05;
    syncPlayback();
  }, { threshold: 0.05 });
  intersection.observe(stage);
  reflectPlayback();

  return () => {
    controller.abort();
    intersection.disconnect();
    usePoster();
    controls.hidden = true;
  };
}

class LuxeScrollHero extends Component {
  #cleanup = null;
  #mountQueued = false;

  connectedCallback() {
    super.connectedCallback();
    this.#queueMount();
  }

  updatedCallback() {
    super.updatedCallback();
    this.#queueMount();
  }

  disconnectedCallback() {
    this.#cleanup?.();
    this.#cleanup = null;
    super.disconnectedCallback();
  }

  #queueMount() {
    this.#cleanup?.();
    this.#cleanup = null;
    if (this.#mountQueued) return;
    this.#mountQueued = true;
    queueMicrotask(() => {
      this.#mountQueued = false;
      if (this.isConnected) this.#cleanup = mountScrollHero(this);
    });
  }
}

if (!customElements.get('luxe-scroll-hero')) customElements.define('luxe-scroll-hero', LuxeScrollHero);
