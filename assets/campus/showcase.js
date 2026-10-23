(() => {
  'use strict';
  document.querySelectorAll('[data-study-interactive]').forEach(study => {
    const steps = JSON.parse(study.querySelector('[data-step-content]').textContent);
    const buttons = [...study.querySelectorAll('[data-step]')];
    buttons.forEach(button => button.addEventListener('click', () => {
      const index = Number(button.dataset.step);
      buttons.forEach(other => other.setAttribute('aria-pressed', String(other === button)));
      study.querySelector('[data-explanation-title]').textContent = steps[index].title;
      study.querySelector('[data-explanation-body]').textContent = steps[index].body;
      study.querySelectorAll('[data-figure-step]').forEach(node => node.classList.toggle('is-muted', Number(node.dataset.figureStep) !== index));
    }));
  });
})();
