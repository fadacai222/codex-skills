// Each [data-fx] scene can drive CSS, tsParticles and a scene-specific renderer.
(() => {
  const root = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const toggle = document.querySelector('[data-motion-toggle]');
  const scenes = [...document.querySelectorAll('[data-fx]')];
  let paused = false;
  try { paused = localStorage.getItem('ambient-paused') === '1'; } catch {}
  function update() {
    const stopped = paused || reduce.matches || document.hidden;
    root.toggleAttribute('data-motion-paused', stopped);
    if (toggle) {
      toggle.hidden = reduce.matches;
      toggle.setAttribute('aria-pressed', String(paused));
    }
    for (const scene of scenes) {
      const active = !stopped && !scene.hasAttribute('data-fx-idle');
      if (active === scene.hasAttribute('data-fx-playing')) continue;
      scene.toggleAttribute('data-fx-playing', active);
      scene.dispatchEvent(new CustomEvent('fxplay', { detail: active }));
    }
  }
  toggle?.addEventListener('click', () => {
    paused = !paused;
    try { localStorage.setItem('ambient-paused', paused ? '1' : '0'); } catch {}
    update();
  });
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) entry.target.toggleAttribute('data-fx-idle', !entry.isIntersecting);
    update();
  });
  for (const scene of scenes) {
    scene.setAttribute('data-fx-idle', '');
    observer.observe(scene);
  }
  document.addEventListener('visibilitychange', update);
  reduce.addEventListener('change', update);
  window.addEventListener('pageshow', update);
  update();

  const fields = document.querySelectorAll('.fx-sparks');
  if (!fields.length || !window.tsParticles) return;
  const loaded = window.loadBasic(tsParticles);
  for (const field of fields) {
    const scene = field.closest('[data-fx]');
    let renderer;
    async function sync() {
      if (!renderer && scene.hasAttribute('data-fx-playing')) {
        const narrow = field.clientWidth < 560;
        renderer = loaded.then(() => tsParticles.load({
          element: field,
          options: {
            fullScreen: false, fpsLimit: 36, detectRetina: true,
            pauseOnBlur: false, pauseOnOutsideViewport: false,
            particles: {
              number: { value: narrow ? 34 : 72, density: { enable: false } },
              paint: { color: { value: (field.dataset.colors || '#ffc058 #ffe197 #fff9dc').split(' ') } },
              size: { value: { min: .6, max: narrow ? 1.6 : 2.2 } },
              opacity: { value: { min: .25, max: 1 }, animation: { enable: true, speed: .75 } },
              move: { enable: true, direction: 'top', speed: { min: .4, max: 1.65 }, outModes: { default: 'out' } }
            }
          }
        }));
      }
      if (!renderer) return;
      const particles = await renderer;
      if (scene.hasAttribute('data-fx-playing')) particles.play();
      else particles.pause();
    }
    scene.addEventListener('fxplay', sync);
    sync();
  }
})();
