/* Menus, and the panel a menu becomes on a phone. Needs base.css and navigation.css.
   <button data-menu aria-expanded="false" aria-label="…">, then <ul class="menu" hidden> right after it or after
   the box that holds it (or name it: data-menu="its-id"). Write the menu once; under 900 wide the same items are
   shown inside .app as a panel growing out of the button, and pressing one there presses yours. In that panel
   <li role="separator"> draws a divider, class="danger" on an item makes it red, and an item with data-menu
   followed by its own <ul class="menu" hidden> opens that in the panel's place, with a row back (phone only).
   <li class="wide-only"> and "narrow-only" keep an item to a laptop or a phone. */
(() => {
  'use strict';
  let open = null; /* { button, menu, settled } on a laptop, { button, menu, app, pop, scrim, still, path, up, right } on a phone */

  const menuFor = (button) => {
    if (button.dataset.menu) return document.getElementById(button.dataset.menu);
    for (let at = button; at && !at.matches('.app, body'); at = at.parentElement) {
      if (at.nextElementSibling?.matches('.menu')) return at.nextElementSibling;
    }
    return null;
  };

  const make = (tag, cls, ...inside) => {
    const el = document.createElement(tag);
    el.className = cls;
    el.append(...inside);
    return el;
  };

  /* Runs `done` once the element has finished moving: at once where nothing moves. */
  const leave = (el, done) => {
    el.classList.add('leaving');
    Promise.allSettled(el.getAnimations().map((a) => a.finished)).then(() => { if (el.classList.contains('leaving')) done(); });
  };

  /* Lays the menu over the page under its button with their left edges lined up: above where there is no room
     below, and ending where the button ends where there is no room to the right. */
  function place(button, menu) {
    const gap = 4, edge = 4;
    Object.assign(menu.style, { position: 'fixed', inset: 'auto', left: '0px', top: '0px', maxHeight: 'none' });
    /* Where 0, 0 lands is not the window's corner inside a box that holds its own fixed things, as .app can. */
    const zero = menu.getBoundingClientRect(), at = button.getBoundingClientRect(), tall = zero.height;
    const below = window.innerHeight - edge - at.bottom - gap, above = at.top - gap - edge;
    const up = tall > below && above > below;
    const height = Math.min(tall, up ? above : below);
    const fits = at.left + zero.width <= window.innerWidth - edge;
    const left = Math.max(edge, fits ? at.left : at.right - zero.width);
    const top = up ? at.top - gap - height : at.bottom + gap;
    Object.assign(menu.style, { left: `${left - zero.left}px`, top: `${top - zero.top}px`, maxHeight: `${height}px` });
  }

  /* The panel moves between real shapes, not by being scaled, so its words and corners are never stretched. */
  const time = (el, name) => {
    const css = getComputedStyle(el);
    return { duration: parseFloat(css.getPropertyValue(name)) || 0, easing: css.getPropertyValue(name === '--t-out' ? '--ease-in' : '--ease-sheet').trim() };
  };
  const frame = (g) => ({ left: `${g.x}px`, top: `${g.y}px`, width: `${g.w}px`, height: `${g.h}px`, borderRadius: g.r });
  /* An element's shape now, measured as the panel is placed: from inside its app. */
  const shape = (el, app) => {
    const box = app.getBoundingClientRect(), at = el.getBoundingClientRect(), radius = getComputedStyle(el).borderTopLeftRadius;
    return { x: at.left - box.left - app.clientLeft, y: at.top - box.top - app.clientTop, w: at.width, h: at.height, r: radius.endsWith('%') ? `${Math.min(at.width, at.height) / 2}px` : radius };
  };
  function morph(pop, from, to, token, fade, after) {
    const timing = { ...time(pop, token), fill: after };
    for (const a of pop.getAnimations({ subtree: true })) a.cancel();
    if (!timing.duration) return;
    pop.classList.add('moving');
    const moved = pop.animate([frame(from), frame(to)], timing);
    for (const row of pop.children) row.animate({ opacity: fade }, timing);
    if (!after) moved.finished.then(() => pop.classList.remove('moving'), () => {});
  }

  function close({ focus = false, now = false } = {}) {
    if (!open) return;
    const { button, menu, app, pop, scrim, still } = open;
    open = null;
    button.setAttribute('aria-expanded', 'false');
    if (pop) {
      for (const el of still) el.inert = false;
      button.style.opacity = '';
      scrim.remove();
      if (now || !button.offsetWidth) pop.remove();
      else {
        /* From wherever it has got to, back into the button. */
        const from = shape(pop, app), seen = Number(getComputedStyle(pop.firstElementChild).opacity);
        morph(pop, from, shape(button, app), '--t-out', [seen, 0], 'forwards');
        leave(pop, () => pop.remove());
      }
    } else if (now) menu.hidden = true;
    else leave(menu, () => { menu.hidden = true; menu.classList.remove('leaving'); });
    if (focus) button.focus({ preventScroll: true });
  }

  const chevron = (cls, mark) => {
    const el = make('span', cls, mark);
    el.setAttribute('aria-hidden', 'true');
    return el;
  };

  /* The menu's own items and dividers, copied for the panel. */
  const rows = (menu) => [...menu.children].filter((li) => !li.matches('.wide-only')).map((li) => {
    if (li.getAttribute('role') === 'separator') return make('hr', '');
    const from = li.querySelector(':scope > button, :scope > a');
    const name = (from.querySelector('.name') ?? from).textContent.trim();
    const item = make('button', from.classList.contains('danger') ? 'danger' : '');
    item.type = 'button';
    item.dataset.name = name;
    item.dataset.f = `menu:${name}`;
    item.disabled = Boolean(from.disabled);
    const icon = from.querySelector('.ico');
    if (icon) item.append(icon.cloneNode(true));
    const label = make('span', 'name', name);
    item.append(label);
    /* A dot stays on the side of the name it was on. */
    const own = from.querySelector('.name') ?? [...from.childNodes].find((node) => node.nodeType === 3 && node.textContent.trim());
    for (const dot of from.querySelectorAll('.dot, .dot-ink, .dot-unsaved')) {
      if (own && own.compareDocumentPosition(dot) & Node.DOCUMENT_POSITION_FOLLOWING) item.append(dot.cloneNode(true));
      else label.before(dot.cloneNode(true));
    }
    const current = from.getAttribute('aria-current');
    if (current && current !== 'false') item.setAttribute('aria-current', current);
    const tail = from.querySelector('.tail');
    if (tail) item.append(make('small', '', tail.textContent.trim()));
    const more = from.matches('[data-menu]') && menuFor(from);
    if (more) {
      item.append(chevron('fwd', '›'));
      item.setAttribute('aria-haspopup', 'menu');
      item.onclick = (e) => { e.stopPropagation(); open.path.push({ menu: more, name }); turn(); };
    } else item.onclick = (e) => { e.stopPropagation(); close({ focus: true }); from.click(); };
    return item;
  });

  /* The rows of the level the panel is on, under a row back where it isn't the first. */
  const level = (path) => {
    const at = path[path.length - 1];
    if (path.length === 1) return rows(at.menu);
    const back = make('button', 'back-row', chevron('fwd', '‹'), make('span', 'name', at.name));
    back.type = 'button';
    back.dataset.back = '';
    back.setAttribute('aria-label', `Back from ${at.name}`);
    back.onclick = (e) => { e.stopPropagation(); up(); };
    return [back, make('hr', ''), ...rows(at.menu)];
  };

  /* Another level in the same panel: the same edge stays put while the height moves. */
  function turn(focus) {
    const { pop, app, path } = open;
    const from = shape(pop, app);
    for (const a of pop.getAnimations({ subtree: true })) a.cancel();
    pop.replaceChildren(...level(path));
    morph(pop, from, lay(), '--t-regular', [0, 1]);
    (pop.querySelector(focus ? `button[data-name="${CSS.escape(focus)}"]` : 'button:not(:disabled)'))?.focus({ preventScroll: true });
  }
  const up = () => turn(open.path.pop().name);

  /* Lays the panel over its button, growing down from its top or, where there is more room, up from its foot,
     and towards the middle of the screen from whichever side it is on. It keeps both choices while open. */
  function lay() {
    const edge = 8;
    const { button, app, pop } = open;
    const box = app.getBoundingClientRect(), at = button.getBoundingClientRect();
    const head = Math.max(box.top, 0), foot = Math.min(box.bottom, window.visualViewport?.height ?? window.innerHeight);
    Object.assign(pop.style, { width: '', height: '', maxHeight: 'none' });
    for (const row of pop.children) row.style.width = '';
    const tall = pop.offsetHeight, wide = pop.offsetWidth;
    const below = foot - edge - at.top, above = at.bottom - head - edge;
    open.up ??= tall > below && above > below;
    open.right ??= at.left + at.width / 2 > box.left + box.width / 2;
    const h = Math.min(tall, open.up ? above : below);
    const x = Math.max(0, Math.min((open.right ? at.right - wide : at.left) - box.left - app.clientLeft, app.clientWidth - wide));
    const y = (open.up ? at.bottom - h : at.top) - box.top - app.clientTop;
    /* Rows keep their full width while the panel is narrower, so no word wraps on the way. */
    for (const row of pop.children) if (row.matches('button')) row.style.width = `${pop.clientWidth}px`;
    Object.assign(pop.style, { left: `${x}px`, top: `${y}px`, width: `${wide}px`, height: `${h}px` });
    return { x, y, w: wide, h, r: getComputedStyle(pop).getPropertyValue('--r-pop').trim() };
  }

  /* Says what a laptop's menu is to someone who can't see it. */
  function name(menu) {
    menu.setAttribute('role', 'menu');
    for (const li of menu.children) {
      if (li.getAttribute('role') === 'separator') continue;
      li.setAttribute('role', 'none');
      li.querySelector(':scope > button, :scope > a')?.setAttribute('role', 'menuitem');
    }
  }
  const items = (menu) => [...menu.querySelectorAll(':scope > li > button:not(:disabled), :scope > li > a')].filter((el) => el.getClientRects().length);

  function show(button, menu) {
    const app = button.closest('.app');
    button.setAttribute('aria-expanded', 'true');
    if (!app || app.clientWidth >= 900) {
      name(menu);
      menu.classList.remove('leaving');
      menu.hidden = false;
      place(button, menu);
      open = { button, menu, settled: false };
      /* A scroll from just before the press is told only now, and isn't one to close on. */
      const here = open;
      requestAnimationFrame(() => { here.settled = true; });
      return;
    }
    for (const old of app.querySelectorAll(':scope > .pop.leaving')) old.remove();
    const pop = make('div', 'pop', ...rows(menu));
    pop.setAttribute('role', 'dialog');
    pop.setAttribute('aria-modal', 'true');
    pop.setAttribute('aria-label', button.getAttribute('aria-label') || button.textContent.trim());
    /* Nothing is dimmed: this only takes the press outside, so that it does nothing but close. */
    const scrim = make('button', 'scrim clear');
    pop.dataset.kept = scrim.dataset.kept = ''; /* not the app's: an update of the app leaves them */
    scrim.type = 'button';
    scrim.setAttribute('aria-label', 'Close');
    scrim.onclick = (e) => { e.stopPropagation(); close({ focus: true }); };
    const still = [...app.children].filter((el) => !el.inert);
    for (const el of still) el.inert = true;
    app.append(scrim, pop);
    open = { button, menu, app, pop, scrim, still, path: [{ menu }] };
    const to = lay();
    morph(pop, shape(button, app), to, '--t-sheet', [0, 1]);
    button.style.opacity = '0'; /* covered: its ring would peek past the panel's corner */
    pop.querySelector('button:not(:disabled)')?.focus({ preventScroll: true });
  }

  /* After redraw.js has updated the page, what is open is laid again by its button, with what its menu holds now.
     It goes if its button has. */
  document.addEventListener('redraw:done', (e) => {
    say();
    if (!open || e.target === open.pop) return;
    const { button, menu, pop } = open;
    if (!button.isConnected || !button.getClientRects().length || menuFor(button) !== menu) return close({ now: true });
    const at = (pop ?? menu).scrollTop;
    if (pop) {
      const gone = open.path.findIndex((step) => !step.menu.isConnected);
      if (gone > 0) open.path.length = gone;
      /* Still opening, it would be measured half grown. */
      for (const a of pop.getAnimations({ subtree: true })) a.cancel();
      pop.classList.remove('moving');
      redraw(pop, level(open.path));
      lay();
    } else {
      name(menu);
      place(button, menu);
      /* What the update scrolled is not a reason to close. */
      const here = open;
      here.settled = false;
      requestAnimationFrame(() => { here.settled = true; });
    }
    (pop ?? menu).scrollTop = at;
  });

  const say = () => { for (const b of document.querySelectorAll('[data-menu]:not([aria-haspopup])')) b.setAttribute('aria-haspopup', 'menu'); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', say); else say();
  /* Without a touch listener an iPhone never shows a row as pressed. */
  document.addEventListener('touchstart', () => {}, { passive: true });
  document.addEventListener('click', (e) => {
    const button = e.target.closest('[data-menu]');
    const menu = button && menuFor(button);
    if (menu) {
      const was = button.getAttribute('aria-expanded') === 'true';
      if (open?.button === button) close();
      else {
        close();
        if (was) { button.setAttribute('aria-expanded', 'false'); menu.hidden = true; } /* it started open */
        else {
          show(button, menu);
          if (open && !open.pop && e.detail === 0) items(menu)[0]?.focus({ preventScroll: true }); /* by keyboard */
        }
      }
    } else if (open && !open.pop) {
      if (!open.menu.contains(e.target)) close();
      else if (e.target.closest('a, button')) close({ focus: true });
    }
  });
  document.addEventListener('keydown', (e) => {
    if (!open) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      if (open.path?.length > 1) up(); else close({ focus: true });
    } else if (!open.pop) {
      /* Back to the button at once, so that Tab goes on from there. */
      if (e.key === 'Tab') return close({ focus: true, now: true });
      const all = items(open.menu), at = all.indexOf(document.activeElement);
      const next = { ArrowDown: at + 1, ArrowUp: at < 0 ? -1 : at - 1, Home: 0, End: -1 }[e.key];
      if (next === undefined) return;
      e.preventDefault(); /* or the page scrolls, and that shuts the menu */
      all.at(next % all.length)?.focus({ preventScroll: true });
    }
  });
  /* A menu stays where it was laid, so scrolling anything else puts it away. */
  window.addEventListener('scroll', (e) => {
    if (open?.settled && !open.menu.contains(e.target)) close({ now: true });
  }, { capture: true, passive: true });
  /* A panel belongs to a phone and a menu to a laptop, so a change of width puts either away. A menu also goes
     when only the height changes; a phone's panel stays, as its address bar changes the height. */
  let width = window.innerWidth;
  window.addEventListener('resize', () => {
    if (window.innerWidth !== width || (open && !open.pop)) close({ now: true });
    width = window.innerWidth;
  });
})();
