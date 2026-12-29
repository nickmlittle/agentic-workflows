'use strict';
// Everything here is made up: the projects, the people, the tickets and the figures. Nothing leaves this page.
const KEEP = 'ae-267-' + DIRECTION;
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const rich = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
const many = (n, one, more) => `${n} ${n === 1 ? one : more}`;
const line = (d) => `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const ICON = {
  send: line('<path d="M8 13V3M3.5 7.5 8 3l4.5 4.5"/>'), plus: line('<path d="M8 3v10M3 8h10"/>'), close: line('<path d="m4 4 8 8M12 4l-8 8"/>'),
  beside: line('<rect x="2" y="3" width="12" height="10" rx="1.5"/><path d="M8 3v10"/>'), list: line('<path d="M3 4.5h10M3 8h10M3 11.5h10"/>'), back: line('<path d="M10 3 5 8l5 5"/>'),
};
const MARKS = {
  work: ['working', '<path d="M6 1a5 5 0 1 1-5 5"/>'], needs: ['needs you', '<circle cx="6" cy="6" r="4.6" fill="currentColor" stroke="none"/>'],
  new: ['something new', '<circle cx="6" cy="6" r="3" fill="currentColor" stroke="none"/>'], stuck: ['blocked', '<path d="M6 1.2v5.6M6 10.6v.1" stroke-width="2.4"/>'],
  done: ['done', '<path d="m1.5 6.5 3 3 6-7"/>'], wait: ['not started', '<circle cx="6" cy="6" r="3.6"/>'], stopped: ['stopped', '<path d="M4 2v8M8 2v8" stroke-width="2"/>'], none: ['', ''],
};
const mark = (state) => `<span class="mark ${state}"><svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${MARKS[state][1]}</svg><span class="unseen">${MARKS[state][0]}</span></span>`;

