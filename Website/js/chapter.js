/**
 * Chapters and country models of the theory section, on phones:
 * a menu behind one button, and programme code that opens on request.
 * The looks are in css/chapter.css. Loaded in the head, so that nothing jumps.
 */
document.documentElement.classList.add('has-chapter-js');

document.addEventListener('DOMContentLoaded', () => {
  const nav = document.querySelector('.site-nav');
  if (nav) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'site-nav-button';
    button.setAttribute('aria-label', 'Toggle navigation');
    button.innerHTML = '<span></span><span></span><span></span>';
    nav.append(button);
    const setOpen = (open) => {
      nav.classList.toggle('is-open', open);
      button.setAttribute('aria-expanded', String(open));
    };
    setOpen(false);
    button.addEventListener('click', () => setOpen(!nav.classList.contains('is-open')));
    document.addEventListener('pointerdown', (event) => { if (!nav.contains(event.target)) setOpen(false); });
    document.addEventListener('keydown', (event) => { if (event.key === 'Escape') setOpen(false); });
  }

  document.querySelectorAll('.jp-CodeCell > .jp-Cell-inputWrapper').forEach(code => {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'code-button';
    button.textContent = 'Code';
    button.setAttribute('aria-expanded', 'false');
    code.before(button);
    button.addEventListener('click', () => button.setAttribute('aria-expanded', String(button.getAttribute('aria-expanded') !== 'true')));
  });

  // Results in columns are shown whole where letters of at least 12 pixels allow it. Of the wider
  // ones, a list of names with one value each closes up its gaps, and a table of several columns
  // moves sideways in its frame. Ordinary sentences may break.
  const results = Array.from(document.querySelectorAll('.jp-OutputArea-output > pre'), result => {
    const gaps = (line) => line.trim().split(/ {2,}/).length - 1;
    const rows = result.textContent.split('\n').filter(line => gaps(line));
    return {
      box: result.parentElement,
      letters: Math.max(0, ...rows.map(line => line.trimEnd().length)),
      wide: rows.some(line => gaps(line) > 1) ? 'has-columns' : 'is-list',
    };
  });
  const arrange = () => results.forEach(({ box, letters, wide }) => {
    const size = Math.min(13, (document.documentElement.clientWidth - 40) / (letters * .604));
    box.classList.toggle(wide, size < 12);
    box.style.setProperty('--result-size', `${size < 12 ? 13 : size.toFixed(2)}px`);
  });
  arrange();
  window.addEventListener('resize', arrange);
});
