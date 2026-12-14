// Elcho's Pizza - Shared UI System (Material You 4-Theme Switcher + Sonner + cmdk + NumberFlow)
(function () {
  const THEME_KEY = 'elchos_m3_theme';
  const VALID_THEMES = ['obsidian', 'cyber', 'porcelain', 'sage'];
  const THEME_LABELS = {
    obsidian: 'Тема: Obsidian Ember',
    cyber: 'Тема: Titanium Cyber',
    porcelain: 'Тема: Porcelain Light',
    sage: 'Тема: Sage Light'
  };

  function normalizeTheme(theme) {
    if (VALID_THEMES.includes(theme)) return theme;
    if (theme === 'dark') return 'obsidian';
    if (theme === 'gray') return 'porcelain';
    return 'obsidian';
  }

  function applyTheme(theme) {
    const t = normalizeTheme(theme);
    document.documentElement.setAttribute('data-theme', t);
    document.body.setAttribute('data-theme', t);
    document.body.classList.add('ui-themed');
    localStorage.setItem(THEME_KEY, t);
    document.querySelectorAll('.ui-m3-swatch').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.themeBtn === t);
    });
  }

  window.setElchosTheme = function (theme) {
    const t = normalizeTheme(theme);
    applyTheme(t);
    window.showToast(THEME_LABELS[t] || 'Тема обновлена', 'success');
  };

  window.showToast = function (message, type = 'success') {
    let container = document.getElementById('ui-sonner-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'ui-sonner-container';
      document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    toast.className = 'ui-sonner-toast';
    const dotColor = type === 'error' ? '#EF4444' : '#10B981';
    toast.innerHTML = `<span style="width:8px;height:8px;border-radius:50%;background:${dotColor};flex-shrink:0;"></span><span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
  };

  window.animateNumber = function (el, target, suffix = '') {
    if (!el) return;
    const start = parseFloat(el.dataset.val || '0') || 0;
    const duration = 350;
    const startTime = performance.now();
    function step(now) {
      const p = Math.min(1, (now - startTime) / duration);
      const val = Math.round(start + (target - start) * p);
      el.textContent = val.toLocaleString('ru-RU') + suffix;
      if (p < 1) requestAnimationFrame(step);
      else el.dataset.val = target;
    }
    requestAnimationFrame(step);
  };

  function initCmdk() {
    if (document.getElementById('ui-cmdk-modal')) return;
    const modal = document.createElement('div');
    modal.id = 'ui-cmdk-modal';
    modal.innerHTML = `
      <div class="ui-cmdk-box">
        <div style="display:flex;align-items:center;padding:12px 16px;border-bottom:1px solid var(--ui-border);">
          <span style="margin-right:10px;opacity:0.6;">🔍</span>
          <input id="ui-cmdk-input" type="text" placeholder="Быстрый переход (Витрина, Касса, Кухня, Табло, Склад)..." style="width:100%;background:transparent;border:none;outline:none;color:var(--ui-fg);font-size:14px;" />
          <kbd style="font-size:11px;padding:2px 6px;border-radius:4px;border:1px solid var(--ui-border);opacity:0.7;">ESC</kbd>
        </div>
        <div id="ui-cmdk-list" style="padding:8px;max-height:280px;overflow-y:auto;"></div>
      </div>
    `;
    modal.addEventListener('click', e => {
      if (e.target === modal) modal.classList.remove('open');
    });
    document.body.appendChild(modal);

    const routes = [
      { label: '🍕 Витрина (Сайт заказов)', url: '/' },
      { label: '💳 Касса POS', url: '/pos' },
      { label: '👨‍🍳 Кухня KDS', url: '/kitchen' },
      { label: '📺 Табло очереди', url: '/board' },
      { label: '🖥️ Киоск самообслуживания', url: '/kiosk' },
      { label: '🛵 Курьерская доставка', url: '/courier' },
      { label: '📦 Админ-панель и Склад WMS', url: '/admin' }
    ];

    const input = document.getElementById('ui-cmdk-input');
    const list = document.getElementById('ui-cmdk-list');

    function render(q = '') {
      const items = routes.filter(r => r.label.toLowerCase().includes(q.toLowerCase()));
      list.innerHTML = items.map(r => `
        <a href="${r.url}" style="display:block;padding:9px 12px;border-radius:8px;text-decoration:none;color:var(--ui-fg);font-size:13px;font-weight:500;" onmouseover="this.style.background='var(--ui-muted)'" onmouseout="this.style.background='transparent'">
          ${r.label}
        </a>
      `).join('');
    }

    input.addEventListener('input', () => render(input.value));
    render();

    document.addEventListener('keydown', e => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        modal.classList.add('open');
        input.value = '';
        render();
        setTimeout(() => input.focus(), 30);
      } else if (e.key === 'Escape') {
        modal.classList.remove('open');
      }
    });
  }

  function injectThemeSwitcher() {
    if (document.getElementById('ui-floating-switcher')) return;
    const wrap = document.createElement('div');
    wrap.id = 'ui-floating-switcher';
    wrap.style.cssText = 'position:fixed;bottom:16px;left:16px;z-index:9990;display:flex;align-items:center;gap:8px;';
    wrap.innerHTML = `
      <div class="ui-m3-swatches" role="group" aria-label="Тема Material You">
        <button class="ui-m3-swatch" data-theme-btn="obsidian" onclick="setElchosTheme('obsidian')" title="Obsidian Ember" style="background:linear-gradient(135deg,#14171F 50%,#FF7849 50%);"></button>
        <button class="ui-m3-swatch" data-theme-btn="cyber" onclick="setElchosTheme('cyber')" title="Titanium Cyber" style="background:linear-gradient(135deg,#0D1322 50%,#4DE8E0 50%);"></button>
        <button class="ui-m3-swatch" data-theme-btn="porcelain" onclick="setElchosTheme('porcelain')" title="Porcelain Light" style="background:linear-gradient(135deg,#FAF8F5 50%,#D4451A 50%);"></button>
        <button class="ui-m3-swatch" data-theme-btn="sage" onclick="setElchosTheme('sage')" title="Sage Light" style="background:linear-gradient(135deg,#F1F5F2 50%,#1B6B50 50%);"></button>
      </div>
    `;
    document.body.appendChild(wrap);
  }

  document.addEventListener('DOMContentLoaded', () => {
    injectThemeSwitcher();
    initCmdk();
    const saved = localStorage.getItem(THEME_KEY) || localStorage.getItem('elchos_ui_theme') || 'obsidian';
    applyTheme(saved);
  });
})();
