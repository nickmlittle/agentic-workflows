// Builds the screens that are on the design system's layouts into the page's own folder, where ae serves it from. What
// it builds is committed, so that installing and updating ae need no Node. Run `npm run build` after a change here.
//
// `node build.mjs --out DIR` builds somewhere else, to compare with what's committed.

import { readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import * as esbuild from 'esbuild';
import { settings } from './design/react/esbuild.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const at = process.argv.indexOf('--out');
const out = at > 0 ? resolve(process.argv[at + 1]) : join(here, '../src/ae/service/page/new/built');

// ae's own modules stay outside: the page has loaded them, and they keep what it knows. The paths are as the browser
// follows them from the built file.
const AE = {
  'ae:api': '../../api.js', 'ae:kit': '../../kit.js', 'ae:plain': '../../rules.js', 'ae:design': '../design.js',
  'ae:ask': '../ask.js', 'ae:sheet': '../sheet.js', 'ae:moves': '../moves.js', 'ae:work': '../work.js',
  'ae:rules': '../live-rules.js', 'ae:lead': '../lead-chat.js', 'ae:now': '../now-rules.js', 'ae:chat-rules': '../chat-rules.js',
  'ae:health': '../health.js', 'ae:health-rules': '../../health-rules.js',
  'ae:settings': '../settings.js', 'ae:work-settings': '../work-settings.js', 'ae:phone-settings': '../phone-settings.js',
  'ae:alerts': '../alerts.js', 'ae:setup': '../setup.js',
};
const ae = { name: 'ae', setup: (b) => b.onResolve({ filter: /^ae:/ }, ({ path }) => ({ path: AE[path], external: true })) };

// The design system's rules are for a whole app. Here they hold only inside an element with the class `ds`, so that the
// screens that aren't rebuilt keep their look (`look.css` stops at `.ds` for its part). `:where` adds nothing to how
// strongly a rule holds. Its animations are renamed, as ae has some by the same names.
const DESIGN = ['base', 'controls', 'navigation', 'lists', 'cards', 'chat', 'layout'];
const read = (name) => readFileSync(join(here, name), 'utf8');
function scoped(sheets) {
  const frames = [];
  let css = sheets.join('\n').replace(/^@keyframes [^\n{]*\{(?:[^{}\n]*\{[^{}]*\})*[^{}\n]*\}\n|^@keyframes [^\n{]*\{\n[\s\S]*?^\}\n/gm, (block) => { frames.push(block); return ''; });
  const names = frames.map((block) => block.match(/^@keyframes ([\w-]+)/)[1]);
  const renamed = new RegExp(`(animation(?:-name)?:[^;}]*?)(?<![\\w-])(${names.join('|')})(?![\\w-])`, 'g');
  for (let before = ''; before !== css;) { before = css; css = css.replace(renamed, '$1ds-$2'); }
  return `:where(.ds) {\n${css}\n}\n${frames.join('').replace(/^@keyframes /gm, '@keyframes ds-')}`;
}
// The tokens only add names to ae's own, with the same values, so they hold everywhere.
const styles = [read('design/tokens.css'), scoped(DESIGN.map((name) => read(`design/${name}.css`))), read('screens/screens.css')].join('\n');

const shared = { target: ['chrome120', 'safari17.4', 'firefox146'], legalComments: 'eof', logLevel: 'warning' };
await esbuild.build({
  ...shared,
  ...settings,
  outdir: out,
  entryPoints: { screens: join(here, 'screens/index.jsx') },
  format: 'esm',
  // Names and syntax are made short, lines are kept: a test reads what each of the page's files exports.
  minifyIdentifiers: true,
  minifySyntax: true,
  plugins: [...settings.plugins, ae],
  // The design system's parts find React from here.
  nodePaths: [join(here, 'node_modules')],
  // Without `MessageChannel`, React's scheduler uses a timer. The page sends messages only for its own key.
  define: { ...settings.define, MessageChannel: 'undefined' },
});
await esbuild.build({ ...shared, stdin: { contents: styles, loader: 'css', resolveDir: here }, outfile: join(out, 'screens.css') });
