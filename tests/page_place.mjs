// For `test_page_place`: a headless Chrome on the real page of a running ae, with updates coming in. It scrolls, types
// and opens, brings the page up to date, and says what didn't stay. `node page_place.mjs CHROME ADDRESS PROFILE`
import { spawn } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'

const [chromePath, address, profile] = process.argv.slice(2)
const chrome = spawn(chromePath, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--no-first-run', '--no-sandbox', '--use-mock-keychain', '--password-store=basic', 'about:blank'], { stdio: 'ignore' })
process.on('exit', () => chrome.kill())
const portFile = join(profile, 'DevToolsActivePort')
for (let i = 0; i < 400 && !(existsSync(portFile) && readFileSync(portFile, 'utf8').includes('\n')); i++) await sleep(50)
const port = readFileSync(portFile, 'utf8').split('\n')[0]
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((one) => one.type === 'page')
const socket = new WebSocket(target.webSocketDebuggerUrl)
await new Promise((then) => { socket.onopen = then })
let next = 0
const waiting = new Map(), threw = []
socket.onmessage = ({ data }) => {
  const said = JSON.parse(data)
  if (said.method === 'Runtime.exceptionThrown') threw.push(said.params.exceptionDetails.exception?.description)
  waiting.get(said.id)?.(said)
}
const send = (method, params = {}) => new Promise((then, fail) => {
  waiting.set(++next, (said) => (said.error ? fail(new Error(said.error.message)) : then(said.result)))
  socket.send(JSON.stringify({ id: next, method, params }))
})
const run = async (expression) => {
  const { result, exceptionDetails } = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
  if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? exceptionDetails.text)
  return result.value
}
const until = async (expression, what) => {
  for (let i = 0; i < 200; i++) { if (await run(expression)) return; await sleep(25) }
  throw new Error(`Never: ${what ?? expression}`)
}
const named = (f) => `document.querySelector('[data-f="' + CSS.escape(${JSON.stringify(f)}) + '"]')`
/* Coming back to the page asks ae how things are and draws it again, as news and the timers do. */
const update = async () => {
  await run(`(() => {
    const ask = window.__ask ??= window.fetch
    window.__answered = false
    window.fetch = async (path, given) => { const said = await ask(path, given); if (String(path).startsWith('/api/now')) window.__answered = true; return said }
    document.dispatchEvent(new Event('visibilitychange'))
  })()`)
  await until('window.__answered', 'an update')
  await sleep(150)
}
const go = async (view) => {
  await run(`location.hash = ${JSON.stringify(view)}`)
  await sleep(300)
}

await send('Runtime.enable')
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 480, deviceScaleFactor: 1, mobile: false })
await send('Page.navigate', { url: address })
await until(`!!document.querySelector('#side a[href^="#chat"]')`, 'the page')
const views = await run(`[...new Set([...document.querySelectorAll('a[href^="#"]')].map((a) => a.getAttribute('href')))]`)
for (const href of await run(`[...document.querySelectorAll('a[data-f^="name:"]')].map((a) => a.getAttribute('href'))`)) {
  views.push(href.replace('#plan', '#health'), href.replace('#plan', '#settings/projects'))
}
views.push('#now', '#settings')
// A few of each kind of screen show it, as each chat and each project is drawn by the same code. Chats differ more, by
// whether a plan or a write-up stands beside them.
const alike = new Map()
const few = views.filter((view) => { const kind = view.replace(/[0-9a-f]{32}/g, '*'); alike.set(kind, (alike.get(kind) ?? 0) + 1); return alike.get(kind) <= (kind === '#chat/*' ? 14 : 2) })

const out = { lost: [], kept: [], typed: [], panels: [], refused: [], moved: [] }
for (const [width, height] of [[1280, 480], [390, 600]]) {
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false })
  for (const view of few) {
    await go(view)
    await run(`(() => {
      window.__places = []
      for (const el of [document.scrollingElement, ...document.querySelectorAll('body *')]) {
        const style = getComputedStyle(el), page = el === document.scrollingElement
        const down = el.scrollHeight - el.clientHeight, across = el.scrollWidth - el.clientWidth
        const y = down > 8 && (page || /auto|scroll/.test(style.overflowY)), x = across > 8 && /auto|scroll/.test(style.overflowX)
        if (!(x || y) || !el.clientHeight) continue
        // A talk that's read near its end follows what comes in, as it's meant to.
        if (el.classList.contains('talk') && down < 90) continue
        if (y) el.scrollTop = Math.min(40, down)
        if (x) el.scrollLeft = Math.min(40, across)
        window.__places.push([el, el.scrollTop, el.scrollLeft, page ? 'page' : el.classList[0] || el.id])
      }
    })()`)
    await update()
    for (const [name, ok] of await run(`window.__places.map(([el, top, left, name]) => [name, el.isConnected && Math.abs(el.scrollTop - top) < 2 && Math.abs(el.scrollLeft - left) < 2])`)) {
      if (ok) out.kept.push(name); else out.lost.push(`${width} ${view} ${name}`)
    }

    // What's typed, where the cursor is, and which box has the keyboard.
    const fields = await run(`[...document.querySelectorAll('textarea[data-f], input[type="text"][data-f]')].filter((e) => e.getClientRects().length && !e.disabled && !e.readOnly).map((e) => e.dataset.f)`)
    for (const f of fields.slice(0, 2)) {
      await run(`(() => { const box = ${named(f)}; box.focus(); box.select() })()`)
      await send('Input.insertText', { text: 'netting' })
      await run(`${named(f)}.setSelectionRange(1, 3)`)
      await update()
      const got = await run(`(() => { const e = document.activeElement; return [e.dataset.f, e.value, e.selectionStart, e.selectionEnd] })()`)
      out.typed.push(got[0] === f && got[1] === 'netting' && got[2] === 1 && got[3] === 3 ? 'kept' : `${width} ${view} ${f} ${JSON.stringify(got)}`)
      await run(`${named(f)}.select()`)
      await send('Input.insertText', { text: '' })
    }

    // A choice that ae won't take goes back to what is in effect.
    const picked = await run(`(() => {
      const list = [...document.querySelectorAll('select[data-f*=":who:"]')].find((one) => one.getClientRects().length && !one.disabled && [...one.options].some((o) => !o.selected && !o.disabled))
      if (!list) return null
      const ask = window.__ask ??= window.fetch
      window.fetch = async (path, given) => (String(path) === '/api/use' ? new Response(JSON.stringify({ error: 'Not that one.' }), { status: 400 }) : ask(path, given))
      const was = list.value
      list.value = [...list.options].find((o) => o.value !== was && !o.disabled).value
      list.dispatchEvent(new Event('change'))
      return [list.dataset.f, was]
    })()`)
    if (picked) {
      await sleep(600)
      const is = await run(`${named(picked[0])}.value`)
      out.refused.push(is === picked[1] ? 'back' : `${width} ${view} ${is}`)
    }

    // A count of a builder's chat that's opened stays open.
    for (const f of await run(`[...document.querySelectorAll('#chat button.count')].filter((b) => b.getClientRects().length).map((b) => b.dataset.f)`)) {
      await run(`${named(f)}.click()`)
      await sleep(200)
      // With what's folded in it open, it may be long enough to scroll, and then it stays where it's read.
      await run(`document.querySelectorAll('.writeup .fold > button[aria-expanded="false"]').forEach((b) => b.click())`)
      await sleep(200)
      const read = await run(`(() => { const el = document.querySelector('.writeup'); if (el.scrollHeight - el.clientHeight < 40) return false; el.scrollTop = 40; return true })()`)
      await update()
      out.panels.push(await run(`${named(f)}?.getAttribute('aria-expanded') === 'true' && !!document.querySelector('.writeup .panel')`) ? 'open' : `${width} ${view} ${f}`)
      if (read) (await run(`document.querySelector('.writeup').scrollTop === 40`) ? out.kept : out.lost).push(width === 1280 ? 'writeup' : `writeup ${width}`)
      await run(`${named(f)}?.click()`)
    }

    // What turns goes on turning: the mark that stays on screen isn't told anew where it is.
    const marks = await run(`(() => { window.__mark = document.querySelector('.mark.work'); return !!window.__mark && window.__mark.getClientRects().length > 0 })()`)
    if (marks) {
      const was = await run('window.__mark.style.animationDelay')
      await update()
      const now = await run('[window.__mark.isConnected, window.__mark.style.animationDelay]')
      out.moved.push(was.startsWith('-') && now[0] && now[1] === was ? 'on' : `${width} ${view} ${was} ${now}`)
    }
  }
}
out.threw = threw
console.log(JSON.stringify(out))
chrome.kill()
process.exit(0)
