"""Made-up designs, and the real page with stand-ins for its frames: see `test_page_copy` for the rest of it."""

import test_page_copy
from test_page_rules import entry


def a_design(key="A", file=None, **more):
    return {"key": key, "name": f"Way {key}", "line": f"What {key} is.", "good": "Quick.", "bad": "Small.",
            "look": ["Is it readable?", "Press it."], "file": file or f"{key.lower()}.html", **more}


def a_set(id="s1", version=1, keys="ABC", name="The list", failed=None, pick="", says=""):
    """As the service tells of it."""
    return {"id": id, "rev": 1, "conversation": "talk", "name": name, "version": version, "repo": "/ours/shop", "sha": "0" * 40,
            "designs": [a_design(key) for key in keys], "pick": pick, "says": says, "failed": failed or {}, "made": "2026-03-01T10:00:00Z"}


FRAMES = r"""
const heard = {}, sent = [], posts = [], asks = [];
globalThis.addEventListener = (name, run) => { (heard[name] ||= []).push(run); };
// A browser that says it stopped WebRTC. `holds` is false for one that doesn't, whatever comes of it there
globalThis.window = globalThis;
globalThis.RTCPeerConnection = class { createDataChannel() {} async createOffer() { return {}; } async setLocalDescription() { if (holds) for (const run of heard.securitypolicyviolation) run({ effectiveDirective: 'webrtc' }); } close() {} };
let room = false; // whether there's any for them side by side
globalThis.matchMedia = (what) => ({ get matches() { return what.includes('1200') && room; }, addEventListener() {} });
Object.defineProperty(El.prototype, 'contentWindow', { get() { if (this.tagName !== 'IFRAME' || !root.contains(this)) return null; return this.inside ||= { postMessage: (...what) => sent.push(what) }; } });
answers.state = ((was) => () => ({ ...was(), design_sets: sets }))(answers.state);
answers.conversation = () => ({ entries, decisions: [], earlier: 0, more: false });
entries = sets.map((one, i) => ({ conversation: 'talk', id: `e${i}`, place: i + 1, kind: 'note', by: 'lead', text: '', state: 'done', decision: null, session: null, data: {}, made: '2026-03-01T10:00:00Z', design_set: one.id }));
let told = (set, key) => ({ problem: '', address: `/design/${set}-${key}-word` });
answers.design = (path) => { const q = new URL(path, 'http://ae').searchParams; asks.push(q.get('key')); return told(q.get('set'), q.get('key')); };
const really = fetch;
globalThis.fetch = async (path, how) => { if (how.method === 'POST') posts.push([path, JSON.parse(how.body)]); return really(path, how); };
const el = (id) => document.getElementById(id), stage = () => el('stage'), frames = (where = stage()) => where.querySelectorAll('iframe');
const names = (where) => frames(where).map((one) => one.attrs.src.split('-')[1]);
const says_ = async (frame, data, more = {}) => { for (const run of heard.message) run({ source: frame.contentWindow ?? frame, origin: 'null', data, ...more }); await settle(); };
const word = async (frame, ae, words = '') => { frame.onload(); await says_(frame, { ae, words }); };
const click = async (words, where = root) => { const one = where.querySelectorAll('button').find((each) => each.textContent.startsWith(words)); if (!one) throw new Error(`No button "${words}" in: ${where.textContent}`); one.focus(); one.onclick(); await settle(); };
const pressed = async (key) => { for (const run of keys) run({ key, preventDefault() {} }); await settle(); };
const keys = [];
document.addEventListener = (name, run) => { if (name === 'keydown') keys.push(run); };
const over = () => stage().querySelectorAll('.shutdown').filter((one) => !one.hidden).map((one) => one.textContent);
const failures = () => posts.filter(([path]) => path.endsWith('design_opened')).map(([, given]) => given);
"""


def played(scenario, sets, holds=True, **given):
    """What `out` has after this was played on a page with these sets in its talk. `holds` is whether the browser says
    that it stops WebRTC."""
    return test_page_copy.page(scenario, setup=f"globalThis.holds = {str(holds).lower()};\n{FRAMES}", sets=sets, **given)


__all__ = ["a_design", "a_set", "entry", "played"]
