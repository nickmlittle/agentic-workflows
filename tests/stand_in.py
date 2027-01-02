"""The stand-ins for the browser with which the real page runs in Node: the document, the service and the clock."""

BROWSER = r"""
const wait = setImmediate, settle = async () => { for (let i = 0; i < 30; i++) await new Promise((then) => wait(then)); };
let now = 0, timers = [];
globalThis.setTimeout = (run, ms = 0) => { const one = { run, at: now + ms }; timers.push(one); return one; };
globalThis.clearTimeout = (one) => { timers = timers.filter((each) => each !== one); };
globalThis.setInterval = () => 0;
const passes = async (ms) => {
  const end = now + ms;
  for (let next; (next = timers.filter((one) => one.at <= end).sort((a, b) => a.at - b.at)[0]);) { clearTimeout(next); now = next.at; next.run(); await settle(); }
  now = end;
};

class El {
  constructor(tag) { this.tagName = tag.toUpperCase(); this.attrs = {}; this.childNodes = []; this.parent = null; this.style = {}; this.own = ''; this.value = ''; this.scrollHeight = this.scrollTop = this.clientHeight = this.offsetTop = this.offsetHeight = 0;
    // A `select`'s value is the chosen option's, which is how React chooses one.
    if (this.tagName === 'OPTION') Object.defineProperties(this, { value: { get: () => this.attrs.value ?? this.textContent, set: (v) => { this.attrs.value = String(v); } },
      selected: { get: () => Boolean(this.chosen), set: (on) => { if (on) for (const other of this.parent?.children || []) other.chosen = false; this.chosen = on; } } });
    if (this.tagName === 'SELECT') Object.defineProperty(this, 'value', { get: () => (this.options.find((one) => one.selected) || this.options[0])?.value ?? '',
      set: (v) => { for (const one of this.options) one.selected = one.value === String(v); } });
  }
  get options() { return this.querySelectorAll('option'); }
  setAttribute(name, value) { this.attrs[name] = String(value); }
  getAttribute(name) { return this.attrs[name] ?? null; }
  removeAttribute(name) { delete this.attrs[name]; }
  get className() { return this.attrs.class || ''; } set className(value) { this.attrs.class = value; }
  get id() { return this.attrs.id; }
  get hidden() { return 'hidden' in this.attrs; } set hidden(on) { if (on) this.attrs.hidden = ''; else delete this.attrs.hidden; }
  get dataset() { const { attrs } = this; return new Proxy({}, { get: (_, name) => attrs[`data-${name}`], set: (_, name, value) => { attrs[`data-${name}`] = value; return true; } }); }
  get classList() { return { toggle() {}, add() {}, remove() {}, contains: (name) => this.className.split(' ').includes(name) }; }
  get children() { return this.childNodes.filter((one) => one instanceof El); }
  get isConnected() { return root.contains(this); }
  get firstChild() { return this.childNodes[0] || null; }
  get firstElementChild() { return this.children[0] || null; }
  beside(by) { const all = this.parent?.childNodes || []; return all[all.indexOf(this) + by] || null; }
  get nextSibling() { return this.beside(1); }
  get nextElementSibling() { return this.beside(1); }
  get textContent() { return this.childNodes.map((one) => one.textContent).join(''); }
  set textContent(text) { this.replaceChildren(text); }
  put(at, all) { for (const one of all) { const el = one instanceof El || one.nodeType ? one : { textContent: String(one) }; el.remove?.(); el.parent = this; this.childNodes.splice(at++, 0, el); } }
  append(...all) { this.put(this.childNodes.length, all); }
  prepend(...all) { this.put(0, all); }
  after(...all) { this.parent.put(this.parent.childNodes.indexOf(this) + 1, all); }
  replaceWith(el) { this.after(el); this.remove(); }
  replaceChildren(...all) { for (const one of [...this.childNodes]) if (one instanceof El) one.remove(); this.childNodes = []; this.append(...all); }
  // What React needs besides, as it draws Plan and backlog.
  get nodeType() { return 1; }
  get nodeName() { return this.tagName; }
  get ownerDocument() { return document; }
  get namespaceURI() { return this.space || 'http://www.w3.org/1999/xhtml'; }
  get parentNode() { return this.parent; } get parentElement() { return this.parent; }
  get lastChild() { return this.childNodes[this.childNodes.length - 1] || null; }
  appendChild(one) { this.append(one); return one; }
  insertBefore(one, before) { one.remove(); this.put(before ? this.childNodes.indexOf(before) : this.childNodes.length, [one]); return one; }
  removeChild(one) { one.remove(); return one; }
  // React hears what happens at the element it draws into, and its elements have no handler of their own: at most an
  // empty `onclick`. So a test that calls one of those presses it as a browser would: down to it and back up.
  get onclick() { return this.pressed('click', 'onclick'); } set onclick(run) { this.set_onclick = run; }
  get oninput() { return this.pressed('input', 'oninput'); } set oninput(run) { this.set_oninput = run; }
  get onchange() { return this.pressed(['checkbox', 'radio'].includes(this.type) ? 'click' : 'change', 'onchange'); } set onchange(run) { this.set_onchange = run; }
  get onsubmit() { return this.pressed('submit', 'onsubmit'); } set onsubmit(run) { this.set_onsubmit = run; }
  get type() { return this.attrs.type; } set type(value) { this.attrs.type = value; }
  // As a browser has them, also where React sets the attribute.
  get placeholder() { return this.attrs.placeholder; } set placeholder(value) { this.attrs.placeholder = value; }
  get disabled() { return 'disabled' in this.attrs; } set disabled(value) { if (value) this.attrs.disabled = ''; else delete this.attrs.disabled; }
  pressed(type, own) {
    const reacts = Object.keys(this).some((key) => key.startsWith('__reactFiber'));
    return reacts ? (given = {}) => this.happen(type, given) : this[`set_${own}`];
  }
  happen(type, given = {}) {
    const path = [];
    for (let el = this; el; el = el.parent) path.push(el);
    let stopped = false;
    const event = { type, target: this, bubbles: true, cancelable: true, defaultPrevented: false, timeStamp: 0, detail: 1, button: 0, ...given,
      composedPath: () => path, preventDefault() { event.defaultPrevented = true; given.preventDefault?.(); }, stopPropagation() { stopped = true; given.stopPropagation?.(); } };
    for (const [capture, order] of [[true, [...path].reverse()], [false, path]]) {
      for (const el of order) for (const one of el.heard?.[type] || []) if (one.capture === capture && !stopped) { event.currentTarget = el; one.run(event); }
    }
  }
  remove() { if (this.contains(document.activeElement)) document.activeElement = document.body; if (this.parent) this.parent.childNodes = this.parent.childNodes.filter((one) => one !== this); this.parent = null; }
  contains(el) { for (; el; el = el.parent) if (el === this) return true; return false; }
  like() { return JSON.stringify([this.tagName, this.attrs, this.childNodes.map((one) => (one instanceof El ? one.like() : one.textContent))]); }
  isEqualNode(el) { return this.like() === el.like(); }
  all() { return this.children.flatMap((one) => [one, ...one.all()]); }
  is(one) { const [, tag, id, cls, name, value] = one.match(/^(\w+)?(?:#(\w+))?(?:\.([\w-]+))?(?:\[([\w-]+)(?:="(.*)")?\])?$/); return (!tag || this.tagName === tag.toUpperCase()) && (!id || this.id === id) && (!cls || this.className.split(' ').includes(cls)) && (!name || (value === undefined ? name in this.attrs : this.attrs[name] === value)); }
  matches(what) { const words = what.split(' '); if (!this.is(words.pop())) return false; let up = this.parent; for (const word of words.reverse()) { while (up && !up.is(word)) up = up.parent; if (!up) return false; up = up.parent; } return true; }
  closest(what) { for (let el = this; el; el = el.parent) if (el.matches(what)) return el; return null; }
  querySelectorAll(what) { return this.all().filter((el) => what.split(', ').some((one) => { try { return el.matches(one); } catch { return false; } })); }
  // `:scope > x`, as the design system's layouts ask for their own pane.
  querySelector(what) { const own = what.match(/^:scope > ([^ ]+)/); if (own) return what === own[0] ? this.children.find((el) => el.matches(own[1])) || null : null; return this.querySelectorAll(what)[0] || null; }
  getBoundingClientRect() { return { top: 0, bottom: 0 }; }
  getClientRects() { return []; }
  addEventListener(name, run, how) { this[`hears_${name}`] = run; ((this.heard ||= {})[name] ||= []).push({ run, capture: how === true || Boolean(how?.capture) }); }
  removeEventListener() {} setSelectionRange(from, to) { this.selectionStart = from; this.selectionEnd = to; } scrollIntoView() {}
  focus() { document.activeElement = this; }
  click() { this.onclick?.(); }
}
const root = new El('html');
globalThis.document = { body: new El('body'), hidden: false, createElement: (tag) => new El(tag), addEventListener() {}, querySelector: (what) => root.querySelector(what), getElementById(id) { let el = root.querySelector(`#${id}`); if (!el) { el = new El('div'); el.setAttribute('id', id); root.append(el); } return el; } };
document.activeElement = document.body; document.documentElement = root;
class Words { constructor(text) { this.nodeValue = String(text); } get textContent() { return this.nodeValue; } set textContent(text) { this.nodeValue = String(text); } get nodeType() { return 3; } get ownerDocument() { return document; } get parentNode() { return this.parent; } remove() { if (this.parent) this.parent.childNodes = this.parent.childNodes.filter((one) => one !== this); this.parent = null; } get nextSibling() { const all = this.parent?.childNodes || []; return all[all.indexOf(this) + 1] || null; } }
// `oninput` is how React asks whether typing is told of.
Object.assign(document, { oninput: null, nodeType: 9, createTextNode: (text) => new Words(text), createElementNS: (space, tag) => Object.assign(new El(tag), { space }) });
Object.assign(root, { parent: null });
globalThis.window = globalThis;
globalThis.HTMLIFrameElement = class {};
{ const meta = new El('meta'); meta.setAttribute('name', 'color-scheme'); root.append(meta); }
const kept = {};
globalThis.localStorage = globalThis.sessionStorage = { getItem: (one) => kept[one] ?? null, setItem: (one, text) => { kept[one] = text; } };
globalThis.matchMedia = () => ({ matches: false, addEventListener() {} });
globalThis.CSS = { escape: (text) => text };
globalThis.ResizeObserver = class { observe() {} disconnect() {} };
// What the design system's layouts use besides: nothing here has a size or moves.
globalThis.MutationObserver = class { observe() {} disconnect() {} };
globalThis.requestAnimationFrame = () => 0; globalThis.cancelAnimationFrame = () => {};
globalThis.innerWidth = 1280;
globalThis.BroadcastChannel = class { postMessage() {} };
globalThis.location = { hash: '#talk', pathname: '/' };
// Enough history for what's open beside a list: its address replaces the last, and back leads to the list again.
globalThis.history = { kept: null, at: '', pushState() {},
  get state() { return this.at === location.hash ? this.kept : null; },
  replaceState(state, unused, url) { if (url?.startsWith?.('#')) location.hash = url; this.kept = state; this.at = location.hash; },
  back() { const had = this.state; if (!had?.list) return; const oldURL = `http://ae/new/index.html${location.hash}`; this.kept = null; location.hash = had.list;
    for (const run of globalThis.heard?.hashchange || []) run({ oldURL }); } };
globalThis.addEventListener = () => {};
// The page's `redraw.js` has its own test, in a real browser. Here a box is filled anew, and what was built is what's on screen.
globalThis.redraw = (box, ...parts) => {
  const held = box.contains(document.activeElement) && document.activeElement, name = held && held.getAttribute('data-f'), from = held && held.selectionStart, to = held && held.selectionEnd;
  box.replaceChildren(...parts.flat(9).filter((one) => one || one === 0));
  const again = name && box.querySelector(`[data-f="${name}"]`);
  if (again) { again.focus(); if (again.tagName === 'TEXTAREA' || again.getAttribute('type') === 'text') again.setSelectionRange(from, to); }
};
globalThis.redraw.live = (el) => el;
globalThis.redraw.around = (box, change) => change();
const clips = [], clipboard = { writeText: async (text) => { clips.push(text); } };
Object.defineProperty(globalThis, 'navigator', { configurable: true, value: { clipboard } });

// The service, with one project and what its lead says
const none = () => Object.fromEntries(['projects', 'conversations', 'sessions', 'decisions', 'tasks', 'attempts', 'worker_conversations', 'entries', 'worker_entries', 'stages', 'evidence', 'findings'].map((name) => [name, []]));
let rev = 1, entries = [], hears = null;
const answers = {
  state: () => ({ ...none(), rev, problem: '', projects: [{ id: 'p', rev: 1, name: 'shop', folders: [], settings: '' }], conversations: [{ id: 'talk', rev: 1, project: 'p', seen: 99 }] }),
  conversation: () => ({ entries, decisions: [], earlier: 0, more: false }),
  tools: () => ({ tools: [] }), folders: () => ({ folders: [] }),
  changes: () => new Promise((then, fail) => { hears = { then, fail }; }),
};
globalThis.fetch = async (path) => { const said = await (answers[path.match(/^\/api\/(\w+)/)[1]] || (() => ({})))(path); return { ok: true, status: 200, json: async () => said }; };
const says = async (...all) => { entries = all.map((one) => ({ conversation: 'talk', ...one })); hears.then({ ...none(), rev: ++rev, entries }); await settle(); };
const stops = async () => { hears.fail(new Error('gone')); await settle(); };

const log = document.getElementById('log'), tell = document.getElementById('tell');
const copies = () => log.querySelectorAll('.block button');
const press = async (n = 0) => { copies()[n].focus(); copies()[n].onclick(); await settle(); };
const shown = () => log.querySelectorAll('.block').map((el) => ({ text: el.querySelector('pre').textContent, button: el.querySelector('button')?.textContent ?? null, wrong: el.querySelector('p') && !el.querySelector('p').hidden ? el.querySelector('p').textContent : '' }));
"""
