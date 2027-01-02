/* An update never moves your place. redraw(box, ...parts) makes what is in `box` match freshly built elements,
   strings or arrays of them, changing only what differs. Needs no other file.
   An element that is still wanted stays the same element, so what is scrolled, focused, typed, unfolded or open
   in it stays. Elements are told apart by data-f, or id; one with neither, by the data-f and ids inside it.
   Only what the build changed since the last time is written, so what you or another script did is left alone.
   Handlers set as properties (el.onclick = ...) move to the element that stays: they find it in the event, or
   with redraw.live(built), never by holding on to what was built. README.md says the rest.
   An element marked data-kept that a script added by itself is left where it is.
   Where something else draws, such as React, redraw.around(box, change) only holds your place. */
(() => {
  'use strict';
  const built = new WeakMap(); /* element on screen → what was built for it the last time */
  const lives = new WeakMap(); /* built element that was thrown away → the one on screen */

  const isElement = (node) => node.nodeType === 1;
  /* A choice with no name of its own is the one that stands for the same thing, wherever it has got to. */
  const choice = (el) => {
    if (el.localName === 'option') return `=${el.value}`;
    return ticks(el) && el.hasAttribute('value') ? `${el.name}=${el.value}` : null;
  };
  const key = (el) => el.getAttribute('data-f') || el.id || choice(el);
  const inner = (el) => new Set([...el.querySelectorAll('[data-f], [id], option, input[value]')].map(key).filter(Boolean));
  const kind = (node) => (isElement(node) ? `${node.namespaceURI} ${node.localName}${node.localName === 'input' ? ` ${node.type}` : ''}` : node.nodeName);
  const chosen = (select) => JSON.stringify([...select.options].filter((one) => one.selected).map((one) => one.value));
  const ticks = (el) => el.localName === 'input' && (el.type === 'checkbox' || el.type === 'radio');
  const typed = (el) => el.localName === 'textarea' || (el.localName === 'input' && !['checkbox', 'radio', 'file', 'button', 'submit', 'reset', 'image', 'hidden'].includes(el.type));

  const styles = (el) => new Map([...(el.style ?? [])].map((name) => [name, [el.style.getPropertyValue(name), el.style.getPropertyPriority(name)]]));
  const snapshot = (el) => ({
    attributes: new Map([...el.attributes].filter((a) => a.name !== 'style').map((a) => [a.name, a.value])),
    style: styles(el),
    value: typed(el) ? el.defaultValue : null,
    checked: ticks(el) ? el.defaultChecked : null,
    chosen: el.localName === 'select' ? chosen(el) : null,
    marked: el.localName === 'select' ? JSON.stringify([...el.options].filter((one) => one.defaultSelected).map((one) => one.value)) : null,
    choices: el.localName === 'select' ? JSON.stringify([...el.options].map((one) => one.value)) : null,
  });
  /* Notes what a new element was built as, before anyone has touched it. */
  const note = (node) => {
    if (!isElement(node) || built.has(node)) return;
    built.set(node, snapshot(node));
    for (const child of node.children) note(child);
  };

  /* Whether the app said what a field holds by setting the property: only then does a new default leave it be. */
  const PROBES = { number: ['1', '2'], range: ['1', '2'], date: ['2000-01-01', '2000-01-02'], time: ['01:01', '01:02'], month: ['2000-01', '2000-02'], week: ['2000-W01', '2000-W02'], 'datetime-local': ['2000-01-01T01:01', '2000-01-01T01:02'], color: ['#010101', '#020202'] };
  const saidValue = (el) => {
    const was = el.defaultValue, now = el.value, attribute = el.getAttribute('value');
    /* A slider takes nothing beyond its ends, so it is tried with those. */
    const probes = el.type === 'range' ? [el.min || '0', el.max || '100'] : PROBES[el.type] ?? ['~', '~~'];
    const probe = probes.find((one) => one !== now);
    el.defaultValue = probe;
    const said = el.value !== probe;
    if (el.localName === 'input' && attribute === null) el.removeAttribute('value'); else el.defaultValue = was;
    return said;
  };
  const saidChecked = (el) => {
    const was = el.defaultChecked, now = el.checked, group = el.getAttribute('name');
    el.removeAttribute('name'); /* or trying it would untick the others of a radio's group */
    el.defaultChecked = !now;
    const said = el.checked === now;
    el.defaultChecked = was;
    if (group !== null) el.setAttribute('name', group);
    return said;
  };

  let handlers;
  const handlerNames = (el) => {
    handlers ??= new Map();
    let names = handlers.get(el.constructor);
    if (!names) {
      names = [];
      for (const name in el) if (name.startsWith('on')) names.push(name);
      handlers.set(el.constructor, names);
    }
    return names;
  };

  /* Makes `live` what `fresh` is, writing only what the build changed. */
  function morph(live, fresh, moved) {
    if (!isElement(live)) {
      if (live.data === fresh.data) return;
      if (fresh.data.startsWith(live.data)) live.appendData(fresh.data.slice(live.data.length)); /* a selection in it stays */
      else live.data = fresh.data;
      return;
    }
    const now = snapshot(fresh);
    /* Not seen before: what is on screen stands for what was built, but what you unfolded is not undone. */
    let was = built.get(live);
    if (!was) {
      was = snapshot(live);
      if (now.attributes.has('open')) was.attributes.set('open', now.attributes.get('open')); else was.attributes.delete('open');
    }
    const value = now.value !== null && saidValue(fresh), checked = now.checked !== null && saidChecked(fresh);
    const picked = now.chosen !== null && now.chosen !== JSON.stringify(defaults(fresh)); /* read before its options are taken over */

    for (const name of was.attributes.keys()) if (!now.attributes.has(name) && name !== 'class') live.removeAttribute(name);
    for (const [name, text] of now.attributes) {
      if (name !== 'class' && was.attributes.get(name) !== text && live.getAttribute(name) !== text) live.setAttribute(name, text);
    }
    const classes = (snap) => new Set(snap.attributes.get('class')?.split(/\s+/).filter(Boolean));
    const had = classes(was), has = classes(now);
    for (const one of had) if (!has.has(one) && live.classList.contains(one)) live.classList.remove(one);
    for (const one of has) if (!had.has(one) && !live.classList.contains(one)) live.classList.add(one);
    for (const name of was.style.keys()) if (!now.style.has(name)) live.style.removeProperty(name);
    for (const [name, [text, priority]] of now.style) {
      if (was.style.get(name)?.join() !== [text, priority].join()) live.style.setProperty(name, text, priority);
    }

    for (const name of handlerNames(live)) if (live[name] !== fresh[name]) live[name] = fresh[name];
    const mine = now.chosen === null ? null : chosen(live); /* before a new option can take its place */

    if (now.value === null) children(live, fresh, moved);
    else if (live.localName === 'textarea' && live.defaultValue !== fresh.defaultValue) live.defaultValue = fresh.defaultValue;
    if (now.value !== null) {
      const next = value ? fresh.value : was.value !== now.value ? now.value : null;
      if (next !== null && live.value !== next) live.value = next;
    }
    if (now.checked !== null && (checked || was.checked !== now.checked)) {
      const next = checked ? fresh.checked : now.checked;
      if (live.checked !== next) live.checked = next;
    }
    /* With nothing marked, the first is chosen only for want of another: a new first one is not the app's choice. */
    if (now.chosen !== null) {
      const follows = picked || was.marked !== now.marked || (was.chosen !== now.chosen && was.choices === now.choices);
      const wanted = new Set(JSON.parse(follows ? now.chosen : mine));
      /* What you chose is gone from the list: then it is as the list has it. */
      if (follows || [...live.options].some((one) => wanted.has(one.value))) {
        for (const one of live.options) if (one.selected !== wanted.has(one.value)) one.selected = wanted.has(one.value);
      }
    }
    built.set(live, now);
    lives.set(fresh, live);
  }
  /* What a select would show if no script had said anything. */
  const defaults = (select) => {
    const set = [...select.options].filter((one) => one.defaultSelected);
    const shown = set.length || select.multiple ? set : [...select.options].slice(0, 1);
    return shown.map((one) => one.value);
  };

  /* Which element on screen each new one is. */
  function pair(old, fresh) {
    const partner = new Array(fresh.length), free = new Set(old);
    const take = (i, node) => { partner[i] = node; free.delete(node); };
    fresh.forEach((node, i) => { if (free.has(node)) take(i, node); });
    /* An element from elsewhere on the page, or one that has been on screen before, is itself: no other stands for it. */
    const own = fresh.map((node, i) => !partner[i] && !node.isConnected && !built.has(node));
    const keyed = new Map();
    for (const node of free) {
      if (!isElement(node) || !key(node)) continue;
      const name = `${kind(node)} ${key(node)}`;
      if (!keyed.has(name)) keyed.set(name, []);
      keyed.get(name).push(node);
    }
    fresh.forEach((node, i) => {
      if (!own[i] || !isElement(node) || !key(node)) return;
      const match = keyed.get(`${kind(node)} ${key(node)}`)?.shift();
      if (match) take(i, match);
    });

    const holds = new Map();
    const inside = (node) => { if (!holds.has(node)) holds.set(node, inner(node)); return holds.get(node); };
    const owners = new Map();
    for (const node of free) {
      if (!isElement(node) || key(node)) continue;
      for (const name of inside(node)) {
        if (!owners.has(name)) owners.set(name, []);
        owners.get(name).push(node);
      }
    }
    fresh.forEach((node, i) => {
      if (!own[i] || partner[i] || !isElement(node) || key(node)) return;
      const shared = new Map();
      for (const name of inside(node)) {
        for (const one of owners.get(name) ?? []) if (free.has(one) && kind(one) === kind(node)) shared.set(one, (shared.get(one) ?? 0) + 1);
      }
      const best = [...shared].sort((a, b) => b[1] - a[1])[0];
      if (best) take(i, best[0]);
    });

    /* The rest by what they are, in order: first those with the same classes. */
    for (const sameClass of [true, false]) {
      const left = new Map();
      for (const node of free) {
        if (isElement(node) && key(node)) continue;
        const name = `${kind(node)}${sameClass ? ` ${node.className ?? ''}` : ''}`;
        if (!left.has(name)) left.set(name, []);
        left.get(name).push(node);
      }
      fresh.forEach((node, i) => {
        if (!own[i] || partner[i] || (isElement(node) && key(node))) return;
        const match = left.get(`${kind(node)}${sameClass ? ` ${node.className ?? ''}` : ''}`)?.shift();
        if (match) take(i, match);
      });
    }
    return partner;
  }

  /* The most of the kept ones that are already in order: they stay put and the rest move round them. The one with
     the keyboard weighs more than all the others, so that it is never the one to move. */
  function staying(places, weights) {
    const best = [], from = [];
    let end = -1;
    places.forEach((at, i) => {
      if (at < 0) return;
      best[i] = weights[i];
      from[i] = -1;
      for (let j = 0; j < i; j++) if (places[j] >= 0 && places[j] < at && best[j] + weights[i] > best[i]) { best[i] = best[j] + weights[i]; from[i] = j; }
      if (end < 0 || best[i] > best[end]) end = i;
    });
    const stay = new Set();
    for (let i = end; i >= 0; i = from[i]) stay.add(i);
    return stay;
  }

  const listed = (parts) => parts.flat(9).filter((one) => one || one === 0).flatMap((one) => {
    if (one instanceof DocumentFragment) return [...one.childNodes];
    return one instanceof Node ? [one] : [document.createTextNode(String(one))];
  });

  function children(live, fresh, moved) {
    place(live, [...fresh.childNodes], moved);
  }

  /* What a script added by itself, and marked to be left. */
  const foreign = (node) => isElement(node) && node.hasAttribute('data-kept') && !built.has(node);

  function place(box, wanted, moved) {
    wanted = wanted.map((node) => lives.get(node) ?? node); /* built, and passed before: it is the one on screen */
    const old = [...box.childNodes].filter((node) => wanted.includes(node) || !foreign(node)), partner = pair(old, wanted);
    const kept = new Set(partner);
    /* What the build no longer has goes first, so that less has to move. */
    for (const node of old) if (!kept.has(node)) node.remove();
    const now = [...box.childNodes];
    const result = wanted.map((node, i) => {
      if (!partner[i]) { note(node); return node; }
      if (partner[i] !== node) morph(partner[i], node, moved);
      return partner[i];
    });
    const places = result.map((node) => now.indexOf(node));
    const weights = result.map((node) => (node.contains(document.activeElement) ? result.length + 1 : 1));
    const stay = staying(places, weights);
    /* Which ones changed their order, to you: those aren't followed, whichever were moved on the page. */
    const ordered = staying(places, places.map(() => 1));
    result.forEach((node, i) => { if (places[i] >= 0 && !ordered.has(i)) moved.add(node); });
    const added = new Set(result);
    let next = now.find((node, i) => !added.has(node) && now.slice(i).every((one) => !added.has(one))) ?? null;
    for (let i = result.length - 1; i >= 0; i--) {
      const node = result[i];
      if (!stay.has(i)) {
        if (box.moveBefore && node.parentNode === box && box.isConnected) box.moveBefore(node, next);
        else box.insertBefore(node, next);
      }
      next = node;
    }
  }

  /* Where you are: what is scrolled, and what you can see at the top of it. */
  const scrolled = (el) => el.scrollTop !== 0 || el.scrollLeft !== 0;
  const edge = (el) => (el === document.scrollingElement ? 0 : el.getBoundingClientRect().top + el.clientTop);
  function seen(scroller) {
    const line = edge(scroller), foot = line + scroller.clientHeight, found = [], across = [];
    const look = (parent) => {
      for (const el of parent.children) {
        if (found.length >= 8) return;
        const at = el.getBoundingClientRect();
        if (!at.height || at.bottom <= line || at.top >= foot) continue; /* what is out of sight holds nothing */
        if (['fixed', 'sticky'].includes(getComputedStyle(el).position)) continue;
        if (at.top >= line) found.push([el, at.top - line]);
        if (!scrolled(el)) look(el);
        if (at.top < line) across.push([el, at.top - line]); /* begun above what you see: the innermost first */
      }
    };
    look(scroller);
    return [...found, ...across]; /* what begins in view; with none, what you are in the middle of */
  }
  function places(box) {
    const all = [];
    for (let el = box.parentElement; el; el = el.parentElement) if (scrolled(el)) all.unshift(el);
    for (const el of [box, ...box.querySelectorAll('*')]) if (isElement(el) && scrolled(el)) all.push(el);
    return all.map((el) => ({ el, top: el.scrollTop, left: el.scrollLeft, seen: el.scrollTop ? seen(el) : [] }));
  }
  function goBack(all, moved) {
    const followed = (el, scroller) => {
      for (let at = el; at && at !== scroller; at = at.parentNode) if (moved.has(at)) return false;
      return true;
    };
    for (const { el, top, left, seen: marks } of all) {
      if (!el.isConnected) continue;
      if (el.scrollTop !== top) el.scrollTop = top; /* only if it differs: writing it stops a flick under way */
      if (el.scrollLeft !== left) el.scrollLeft = left;
      const mark = marks.find(([one]) => one.isConnected && el.contains(one) && one.getClientRects().length && followed(one, el));
      if (!mark) continue;
      const by = mark[0].getBoundingClientRect().top - edge(el) - mark[1];
      if (Math.abs(by) >= 1) el.scrollTop += by;
    }
  }

  /* What a part shows, where it is one thing and has a name. */
  const shows = (box) => (box.children.length === 1 ? box.firstElementChild.getAttribute('data-f') : null);
  /* Another named thing in the same spot starts at its top, wherever the scroll is: in the part, or around it. */
  function startAtTop(box) {
    box.scrollTop = box.scrollLeft = 0;
    for (let el = box.parentElement; el; el = el.parentElement) {
      if (!el.scrollTop) continue;
      const at = box.getBoundingClientRect(), line = edge(el);
      if (at.top < line && at.bottom > line) el.scrollTop += at.top - line; /* only if you are reading in it */
    }
  }

  /* Where you are in `box`, and who in it has the keyboard. Called before it changes, and gives what puts that back
     afterwards; that is told which elements changed their order. */
  function hold(box) {
    const showed = shows(box);
    const held = box.contains(document.activeElement) && document.activeElement !== box ? document.activeElement : null;
    const name = held?.getAttribute('data-f'), from = held?.selectionStart, to = held?.selectionEnd;
    const were = places(box);
    return (moved) => {
      goBack(were, moved);
      if (showed && shows(box) && shows(box) !== showed) startAtTop(box);
      if (held && document.activeElement !== held) {
        /* It was moved, or built anew: the keyboard goes back to it, or to the one with its name. */
        const again = held.isConnected ? held : name && box.querySelector(`[data-f="${CSS.escape(name)}"]`);
        if (again) {
          again.focus({ preventScroll: true });
          if (from != null && again.selectionStart != null) again.setSelectionRange(from, to);
        }
      }
      box.dispatchEvent(new CustomEvent('redraw:done', { bubbles: true }));
    };
  }

  function redraw(box, ...parts) {
    const restore = hold(box), moved = new Set();
    place(box, listed(parts), moved);
    restore(moved);
  }

  /* The same holding of your place where something else does the drawing, such as React: `change` draws in `box`,
     and must have done so when it returns. */
  redraw.around = (box, change) => {
    const had = [box, ...box.querySelectorAll('*')].map((el) => [el, [...el.children]]);
    const restore = hold(box), result = change(), moved = new Set();
    for (const [el, old] of had) {
      const now = [...el.children], at = now.map((node) => old.indexOf(node)), stay = staying(at, at.map(() => 1));
      now.forEach((node, i) => { if (at[i] >= 0 && !stay.has(i)) moved.add(node); });
    }
    restore(moved);
    return result;
  };
  /* The element on screen that stands for one that was built. */
  redraw.live = (el) => lives.get(el) ?? el;
  window.redraw = redraw;
})();
