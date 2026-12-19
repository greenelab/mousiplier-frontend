// One local walkthrough. Without JavaScript the complete gene network stays visible.
(() => {
  const demo = document.getElementById('demo');
  const controls = demo.querySelector('.toolbar');
  const buttons = [...controls.querySelectorAll('[data-step]')];
  const play = document.getElementById('play');
  const caption = document.getElementById('caption');
  const messages = [
    'Start with LV41. Among the gene sets associated with this pattern, the strongest signal comes from markers of the striatum.',
    'Select the seven genes shown in the paper. Gpr6 has the highest weight for LV41, followed by Gpr88 and Pde10a.',
    caption.textContent
  ];
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let step = 3;
  let timer;
  let remaining;
  let deadline;

  function show(next) {
    clearTimeout(timer);
    timer = undefined;
    step = next;
    demo.classList.remove('paused');
    demo.classList.add('played');
    demo.dataset.stage = step;
    for (const button of buttons) {
      button.setAttribute('aria-pressed', Number(button.dataset.step) === step);
    }
    document.getElementById('table-title').textContent = step === 1 ? 'Participating genes' : 'Selected genes';
    document.getElementById('sets').hidden = step !== 1;
    document.getElementById('network').hidden = step === 1;
    document.getElementById('other-key').hidden = step !== 3;
    document.getElementById('graph-desc').textContent = step === 2
      ? 'Seven selected genes linked by similarities in their model weights.'
      : 'Seven green selected genes and 13 additional genes with similar profiles. Download the example data for every link and correlation.';
    caption.textContent = messages[step - 1];
    play.dataset.playing = 'false';
    play.textContent = step === 3 ? 'Replay example' : 'Continue example';
  }

  function advanceAfter(delay) {
    play.textContent = 'Pause example';
    play.dataset.playing = 'true';
    deadline = performance.now() + delay;
    timer = setTimeout(() => {
      show(step + 1);
      if (step < 3) advanceAfter(5000);
    }, delay);
  }

  function pause() {
    clearTimeout(timer);
    timer = undefined;
    remaining = Math.max(0, deadline - performance.now());
    demo.classList.add('paused');
    play.dataset.playing = 'false';
    play.textContent = 'Resume example';
  }

  for (const button of buttons) {
    button.addEventListener('click', () => show(Number(button.dataset.step)));
  }
  play.addEventListener('click', () => {
    if (timer !== undefined) {
      pause();
    } else if (demo.classList.contains('paused')) {
      demo.classList.remove('paused');
      advanceAfter(remaining);
    } else {
      show(step === 3 ? 1 : step + 1);
      if (step < 3 && !reduced.matches) advanceAfter(5000);
    }
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && timer !== undefined) pause();
  });
  reduced.addEventListener('change', () => show(step));
  controls.hidden = false;
})();
