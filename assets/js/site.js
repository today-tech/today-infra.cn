(() => {
  const root = document.documentElement;
  const systemTheme = window.matchMedia('(prefers-color-scheme: dark)');
  try {
    const theme = localStorage.getItem('theme'); // Shared with the Antora UI.
    if (theme === 'dark' || theme === 'light') root.dataset.theme = theme;
  } catch {
    // Storage may be disabled; use the system preference instead.
  }

  document.addEventListener('DOMContentLoaded', () => {
    const themeToggle = document.querySelector('.theme-toggle');
    if (themeToggle) {
      const darkMode = () => (root.dataset.theme ?? (systemTheme.matches ? 'dark' : 'light')) === 'dark';
      const updateThemeToggle = () => themeToggle.setAttribute('aria-pressed', String(darkMode()));
      updateThemeToggle();
      themeToggle.hidden = false;
      systemTheme.addEventListener('change', updateThemeToggle);
      themeToggle.addEventListener('click', () => {
        const theme = darkMode() ? 'light' : 'dark';
        root.dataset.theme = theme;
        updateThemeToggle();
        try {
          localStorage.setItem('theme', theme);
        } catch {
          // The theme still applies to this page.
        }
      });
    }

    const toggle = document.querySelector('.menu-toggle');
    const nav = document.querySelector('#primary-nav');
    if (toggle && nav) {
      const setMenu = (open) => {
        toggle.setAttribute('aria-expanded', String(open));
        nav.classList.toggle('is-open', open);
      };
      toggle.addEventListener('click', () => setMenu(toggle.getAttribute('aria-expanded') !== 'true'));
      nav.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => setMenu(false)));
    }
    document.querySelectorAll('[data-current-year]').forEach((node) => {
      node.textContent = String(new Date().getFullYear());
    });
  });
})();
