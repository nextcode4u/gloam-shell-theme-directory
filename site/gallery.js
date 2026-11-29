// SPDX-License-Identifier: GPL-3.0-or-later
(() => {
  'use strict';
  const filters = document.querySelector('.filters');
  const grid = document.querySelector('.theme-grid');
  const storageKey = 'gloam-community-themes-search';
  if (filters && grid) {
    const cards = Array.from(grid.children);
    const collator = new Intl.Collator(undefined, {sensitivity: 'base', numeric: true});
    const query = filters.elements.q;
    const sort = filters.elements.sort;
    const normalize = value => value.normalize('NFKD').replace(/\p{M}/gu, '').toLocaleLowerCase();
    const params = new URLSearchParams(location.search);
    query.value = params.get('q') || '';
    sort.value = ['name', 'creator', 'updated'].includes(params.get('sort')) ? params.get('sort') : 'name';
    const render = () => {
      const terms = normalize(query.value.trim()).split(/\s+/).filter(Boolean);
      let count = 0;
      cards.sort((a, b) => {
        let order = 0;
        if (sort.value === 'updated') order = collator.compare(b.dataset.updated, a.dataset.updated);
        if (sort.value === 'creator') order = collator.compare(a.dataset.author, b.dataset.author);
        return order || collator.compare(a.dataset.name, b.dataset.name);
      });
      for (const card of cards) {
        const text = normalize(`${card.dataset.name} ${card.dataset.author} ${card.dataset.description}`);
        card.hidden = !terms.every(term => text.includes(term));
        if (!card.hidden) count++;
        grid.append(card);
      }
      document.querySelector('#theme-count').textContent = `${count} ${count === 1 ? 'theme' : 'themes'}`;
      document.querySelector('#empty').hidden = count !== 0;
      const search = new URLSearchParams();
      if (query.value) search.set('q', query.value);
      if (sort.value !== 'name') search.set('sort', sort.value);
      const suffix = search.size ? `?${search}` : '';
      history.replaceState(null, '', location.pathname + suffix + location.hash);
      try { sessionStorage.setItem(storageKey, suffix); } catch (_) { /* Storage is optional. */ }
    };
    filters.hidden = false;
    filters.addEventListener('submit', event => { event.preventDefault(); render(); });
    query.addEventListener('input', render);
    // A search-field blur also fires change. Reattaching cards during that
    // event can swallow the first click on a theme or its download link.
    sort.addEventListener('change', render);
    filters.addEventListener('reset', event => {
      event.preventDefault();
      query.value = '';
      sort.value = 'name';
      render();
      query.focus();
    });
    render();
  } else {
    try {
      const search = sessionStorage.getItem(storageKey) || '';
      const params = new URLSearchParams(search);
      const safe = new URLSearchParams();
      if (params.has('q')) safe.set('q', params.get('q'));
      if (['creator', 'updated'].includes(params.get('sort'))) safe.set('sort', params.get('sort'));
      for (const link of document.querySelectorAll('[data-gallery-return]')) {
        if (safe.size) link.href += `?${safe}`;
      }
    } catch (_) { /* Plain gallery links remain available. */ }
  }
  const dialog = document.querySelector('#preview-dialog');
  if (dialog && typeof dialog.showModal === 'function') {
    for (const link of document.querySelectorAll('[data-zoom]')) {
      link.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        const image = dialog.querySelector('img');
        image.src = link.href;
        image.alt = link.querySelector('img').alt;
        dialog.showModal();
      });
    }
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const box = dialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
    });
  }
})();
