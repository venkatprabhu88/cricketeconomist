// Category filtering for the Articles grid and archive page.
(() => {
  const buttons = Array.from(document.querySelectorAll('.filter-btn'));
  const cards = Array.from(document.querySelectorAll('.article-grid .card'));
  if (!buttons.length || !cards.length) return;

  function applyFilter(cat) {
    buttons.forEach(btn => {
      btn.setAttribute('aria-pressed', String(btn.dataset.filter === cat));
    });
    cards.forEach(card => {
      const match = cat === 'all' || card.dataset.category === cat;
      card.hidden = !match;
    });
  }

  buttons.forEach(btn => {
    btn.addEventListener('click', () => applyFilter(btn.dataset.filter));
  });
})();
