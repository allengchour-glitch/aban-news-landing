// Dieselbe Audio-Instanz behält Lautstärke, Pause und Sprachchat-Absenkung.
window.arcadeRotation = function (audio, original) {
  const key = 'aban:rotation:' + original;
  const titles = [original.replace('.mp3', '-1.mp3'), original.replace('.mp3', '-2.mp3'), original];
  let index = 0;
  try { index = Number(localStorage.getItem(key)) % 3 || 0; } catch {}
  audio.loop = false;
  audio.src = titles[index];
  audio.addEventListener('playing', () => {
    try { localStorage.setItem(key, String((index + 1) % 3)); } catch {}
  });
  audio.addEventListener('ended', () => {
    if (!audio.ended) return;
    index = (index + 1) % 3;
    audio.src = titles[index];
    if (!document.hidden) audio.play().catch(() => {});
  });
  audio.addEventListener('error', () => {
    if (index === 2) return;
    index = 2;
    const resume = !audio.paused;
    audio.src = original;
    if (resume && !document.hidden) audio.play().catch(() => {});
  });
};
