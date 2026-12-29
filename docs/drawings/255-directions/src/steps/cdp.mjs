// A headless Chrome of its own, driven over its debugging pipe. Only this process is stopped at the end.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

export async function chrome() {
  const dir = mkdtempSync(join(tmpdir(), 'ae-267-'));
  const proc = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run', '--hide-scrollbars', '--disable-gpu', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const url = await new Promise((ok, no) => {
    let all = '';
    proc.stderr.on('data', (d) => { all += d; const m = all.match(/DevTools listening on (ws:\S+)/); if (m) ok(m[1]); });
    setTimeout(() => no(new Error('Chrome did not start: ' + all)), 20000);
  });
  const ws = new WebSocket(url);
  await new Promise((ok) => { ws.onopen = ok; });
  let next = 0;
  const waiting = new Map(), errors = [];
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id) { const w = waiting.get(m.id); waiting.delete(m.id); m.error ? w.no(new Error(JSON.stringify(m.error))) : w.ok(m.result); }
    else if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, no) => { waiting.set(++next, { ok, no }); ws.send(JSON.stringify({ id: next, method, params, sessionId })); });
  async function page() {
    const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
    const s = (m, p) => send(m, p, sessionId);
    await s('Page.enable'); await s('Runtime.enable');
    const js = async (expression) => { const r = await s('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
    const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
    return {
      js, sleep, s,
      size: (width, height, mobile = false, scale = 1) => s('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: scale, mobile }),
      dark: (on) => s('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: on ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: 'reduce' }] }),
      async go(url, wait = 700) { await s('Page.navigate', { url: 'about:blank' }); await s('Page.navigate', { url }); await sleep(wait); },
      async shot(clip) { const r = await s('Page.captureScreenshot', { format: 'png', ...(clip ? { clip: { ...clip, scale: 1 }, captureBeyondViewport: false } : {}) }); return Buffer.from(r.data, 'base64'); },
    };
  }
  const close = async () => { ws.close(); proc.kill(); await new Promise((ok) => proc.on('exit', ok)); rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); };
  return { page, close, errors };
}
