(() => {
  const root = document.querySelector('.lx-home');
  if (!root || root.dataset.enhanced) return;
  root.dataset.enhanced = 'true';

  const heroMedia = root.querySelector('[data-hero-media]');
  if (heroMedia) {
    const video = heroMedia.querySelector('[data-hero-video]');
    const toggle = heroMedia.querySelector('[data-hero-toggle]');
    const motion = matchMedia('(prefers-reduced-motion:reduce)');
    let inView = false;
    let choice = null;
    let failed = false;
    let pending = false;
    const allowed = () => inView && !document.hidden && !failed &&
      (choice === 'play' || (choice !== 'pause' && !motion.matches && !navigator.connection?.saveData));
    const label = () => { toggle.textContent = video.paused ? toggle.dataset.playLabel : toggle.dataset.pauseLabel; };
    const sync = () => {
      if (!allowed()) { video.pause(); label(); return; }
      if (pending || !video.paused) return;
      if (!video.hasAttribute('src')) { video.src = video.dataset.src; video.load(); }
      video.muted = true;
      pending = true;
      video.play().catch(() => { label(); }).finally(() => { pending = false; });
    };
    toggle.hidden = false;
    toggle.addEventListener('click', () => { choice = video.paused ? 'play' : 'pause'; sync(); });
    video.addEventListener('playing', () => {
      if (!allowed()) { video.pause(); return; }
      heroMedia.classList.add('has-frame'); label();
    });
    video.addEventListener('pause', label);
    video.addEventListener('error', () => {
      failed = true; video.pause(); heroMedia.classList.remove('has-frame'); toggle.hidden = true;
    });
    motion.addEventListener('change', () => { if (motion.matches && choice === 'play') choice = null; sync(); });
    document.addEventListener('visibilitychange', sync);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([entry]) => { inView = entry.isIntersecting && entry.intersectionRatio >= 0.2; sync(); }, {threshold:0.2}).observe(heroMedia);
    } else {
      const box = heroMedia.getBoundingClientRect();
      inView = box.bottom > 0 && box.top < innerHeight;
    }
    sync();
  }
  const triggers = new Map();
  root.querySelectorAll('[data-open]').forEach(button => {
    button.addEventListener('click', () => {
      const dialog = document.getElementById(button.dataset.open);
      if (!dialog || typeof dialog.showModal !== 'function') return;
      triggers.set(dialog, button);
      dialog.showModal();
      if (dialog.id === 'lx-search') dialog.querySelector('input[type="search"]').focus();
    });
  });
  root.querySelectorAll('dialog').forEach(dialog => {
    dialog.querySelectorAll('[data-close]').forEach(button => button.addEventListener('click', () => dialog.close()));
    dialog.addEventListener('click', event => {
      const box = dialog.getBoundingClientRect();
      if (event.target === dialog && (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom)) dialog.close();
    });
    dialog.addEventListener('close', () => triggers.get(dialog)?.focus());
  });
})();
