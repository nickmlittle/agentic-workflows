// What a build of a page with these parts needs from esbuild. Spread `settings` into `esbuild.build({...})`.
//
// A page with a strict policy (trusted types) may make no HTML from text. React DOM has three places that do, for the
// `dangerouslySetInnerHTML` prop and for `<script>` elements, so each is made to refuse: neither can be used then.
// The counts are React's: a new version that has another stops the build.

import { readFileSync } from 'node:fs';

const REFUSE = '(() => { throw Error("This page makes no HTML from text."); })()';
const WRITES = [
  [/\(domElement\.innerHTML = key\)/g, REFUSE, 2],
  [/^ *case "innerHTML":\n/gm, '', 2],
  [/nextResource\.innerHTML = "<script>\\x3c\/script>";\s*nextResource = nextResource\.removeChild\(\s*nextResource\.firstChild\s*\);/g, `${REFUSE};`, 1],
];

const noHtml = {
  name: 'no-html',
  setup: (build) => {
    let patched = false;
    build.onStart(() => { patched = false; });
    build.onLoad({ filter: /react-dom-client\.production\.js$/ }, ({ path }) => {
      let code = readFileSync(path, 'utf8');
      for (const [found, instead, times] of WRITES) {
        if (code.match(found)?.length !== times) throw Error(`React DOM has changed: look again at where it writes HTML (${found}).`);
        code = code.replace(found, () => instead);
      }
      if (/innerHTML|outerHTML|insertAdjacentHTML|document\.write/.test(code)) throw Error('React DOM writes HTML in a new place.');
      patched = true;
      return { contents: code, loader: 'js' };
    });
    build.onEnd(({ errors }) => (errors.length || patched ? null : { errors: [{ text: 'React DOM was not where it was looked for, so it was not patched.' }] }));
  },
};

export const settings = {
  bundle: true,
  jsx: 'automatic',
  define: { 'process.env.NODE_ENV': '"production"' },
  plugins: [noHtml],
};
