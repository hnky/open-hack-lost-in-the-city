// Runs while the page is parsed, right inside #player-content, so the saved
// sidebar state is in place before the first paint and the menu doesn't animate on load.
(() => {
  const layout = document.currentScript?.parentElement;
  const slug = document.currentScript?.dataset.gameSlug;
  try {
    if (layout && slug && localStorage.getItem(`lost-in-the-city:${slug}:nav-collapsed`) === 'false') {
      layout.classList.remove('workshop-nav-collapsed');
    }
  } catch {
    // Storage can be blocked; the menu then starts closed.
  }
})();
