(() => {
  const paper = document.querySelector('.paper-page');
  if (!paper) return;

  // Both series are readable without JavaScript.
  function switcher(container, selector, onChange) {
    const group = container.querySelector('.switch');
    if (!group) return;
    const buttons = [...group.querySelectorAll('button')];
    const panels = [...container.querySelectorAll(selector)];
    function select(index) {
      buttons.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
      panels.forEach((panel, i) => panel.hidden = i !== index);
      if (onChange) onChange();
    }
    buttons.forEach((button, i) => button.addEventListener('click', () => select(i)));
    select(0);
    group.hidden = false;
  }
  paper.querySelectorAll('[data-plot]').forEach(plot => switcher(plot, '[data-series]'));

  const links = [...paper.querySelectorAll('.paper-nav a')];
  const sections = links.map(link => document.getElementById(link.hash.slice(1)));
  function updateNav() {
    const last = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 4;
    let active = 0;
    sections.forEach((section, i) => {
      if (last || section.getBoundingClientRect().top <= window.innerHeight * 0.32) active = i;
    });
    links.forEach((link, i) => {
      if (i === active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  updateNav();
  window.addEventListener('scroll', updateNav, { passive: true });
  window.addEventListener('resize', updateNav);

  const dialog = paper.querySelector('dialog');
  const label = dialog.querySelector('#copyBtn span');
  const reset = () => { label.textContent = '复制引用'; };
  switcher(dialog, 'pre', reset);
  paper.querySelectorAll('[data-cite]').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => { reset(); dialog.showModal(); });
  });
  dialog.querySelector('#close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog && !dialog.matches(':hover')) dialog.close();
  });
  dialog.querySelector('#copyBtn').addEventListener('click', async () => {
    const reference = dialog.querySelector('pre:not([hidden])');
    try {
      await navigator.clipboard.writeText(reference.textContent);
      label.textContent = '已复制';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(reference);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      label.textContent = '请复制选中文字';
    }
  });
})();
