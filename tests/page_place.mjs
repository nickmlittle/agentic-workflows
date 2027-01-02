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
  // Leaving a page with something typed asks whether to: leave.
  if (said.method === 'Page.javascriptDialogOpening') send('Page.handleJavaScriptDialog', { accept: true })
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
/* Counts what ae has answered, from before the page's first request: a wait for changes may be out already. */
const COUNTING = `(() => {
  const ask = window.fetch
  window.__now = 0; window.__changes = 0
  window.fetch = async (path, given) => {
    const said = await ask(path, given)
    if (String(path).startsWith('/api/now')) window.__now += 1
    if (String(path).startsWith('/api/changes')) window.__changes += 1
    return said
  }
})()`
/* Coming back to the page asks ae how things are and draws it again, as news and the timers do. */
const update = async () => {
  const had = await run(`(() => { const had = window.__now; document.dispatchEvent(new Event('visibilitychange')); return had })()`)
  await until(`window.__now > ${had}`, 'an update')
  await sleep(150)
}
/* Something that's said is news: ae writes it down, and the page hears of it and draws again. */
const news = async () => {
  const had = await run(`(async () => {
    const chat = (location.hash.startsWith('#chat/') ? location.hash : document.querySelector('#side a[href^="#chat/"]').getAttribute('href')).slice(6).split(/[/?]/)[0]
    const had = window.__changes
    const said = await fetch('/api/say', { method: 'POST', headers: { 'X-AE-Key': sessionStorage.getItem('ae-key'), 'Content-Type': 'application/json' }, body: JSON.stringify({ conversation: chat, text: 'Noted.', once: crypto.randomUUID() }) })
    return said.ok ? had : null
  })()`)
  if (had === null) return false
  await until(`window.__changes > ${had}`, 'news')
  await sleep(300)
  return true
}
const go = async (view) => {
  await run(`location.hash = ${JSON.stringify(view)}`)
  await sleep(300)
}

await send('Runtime.enable')
await send('Page.enable')
await send('Page.addScriptToEvaluateOnNewDocument', { source: COUNTING })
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

const out = { lost: [], kept: [], typed: [], panels: [], refused: [], moved: [], news: 0 }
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
    // The same again with news, a few times: each one said stays in its chat.
    if (out.news < 8 && /^#(chat|now\/|plan)/.test(view) && await news()) out.news += 1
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
      list.dispatchEvent(new Event('change', { bubbles: true })) // as a real choice does, which React listens by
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
// What a chat has to press is on the window, and on a phone is big enough to press. Only on the busy day.
const size = (width, height) => send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false })
const chatWith = async (selector) => {
  for (const view of few.filter((one) => one.startsWith('#chat/'))) { await go(view); if (await run(`!!document.querySelector(${JSON.stringify(selector)})`)) return view }
  return null
}
const press = async (selector) => { await run(`document.querySelector(${JSON.stringify(selector)}).click()`); await sleep(600) }
const inWindow = (selector) => run(`(() => { const all = [...document.querySelectorAll(${JSON.stringify(selector)})].filter((e) => e.getClientRects().length); return all.length > 0 && all.every((e) => { const r = e.getBoundingClientRect(); return r.top >= 0 && r.left >= 0 && r.right <= innerWidth + 1 && r.bottom <= innerHeight + 1 }) })()`)
const small = (selector) => run(`[...document.querySelectorAll(${JSON.stringify(selector)})].filter((e) => e.getClientRects().length).map((e) => [e.dataset.f, Math.round(e.getBoundingClientRect().width), Math.round(e.getBoundingClientRect().height)]).filter(([, w, h]) => w < 44 || h < 44)`)
out.fits = {}
await size(1280, 800)
if (await chatWith('#chat [data-f="slash"]')) {
  await press('#chat [data-f="slash"]')
  out.fits.commands = await inWindow('#chat .commands li') && await run(`document.querySelector('#chat .commands').getBoundingClientRect().bottom <= document.querySelector('#chat textarea').getBoundingClientRect().top`)
  await press('#chat [data-f="slash"]')
}
for (const [width, height] of [[1280, 800], [390, 700]]) {
  await size(width, height)
  if (!await chatWith('#chat [data-f^="read:"]')) break
  await press('#chat [data-f^="read:"]')
  await sleep(600)
  out.fits[`answers ${width}`] = await inWindow('#chat .pane .foot .acts button')
}
await size(390, 700)
if (await chatWith('#chat [data-brief]')) out.fits.framed = await run(`parseFloat(getComputedStyle(document.querySelector('#chat [data-brief]')).borderTopWidth) >= 1`)
if (await chatWith('#chat [data-f="plus"]')) {
  out.fits.small = await small('#chat [data-f="plus"], #chat [data-f="planopen"], #chat [data-f="slash"], #chat [data-f="waiting"]')
  out.fits.dot = await run(`document.querySelector('#chat [data-f="waiting"] .reddot')?.getBoundingClientRect().width === 8`)
  for (let i = 0; i < 4; i += 1) { await press('#chat [data-f="plus"]'); await sleep(600) }
  for (const [width, height] of [[390, 700], [1280, 800]]) {
    await size(width, height)
    await sleep(300)
    out.fits[`header ${width}`] = await inWindow('#chat header.head [data-f]:not(.tabs *)')
  }
}
await size(390, 700)
await go('#chats')
out.fits.bold = await run(`Number(getComputedStyle(document.querySelector('#screens li.needs .name') || document.body).fontWeight) >= 600`)

// A phone's New project, from More, opens on Chats with the keyboard in its name.
await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 600, deviceScaleFactor: 1, mobile: false })
await go('#now')
await run(`[...document.querySelectorAll('#tabs button')].find((b) => b.textContent.includes('More')).click()`)
await sleep(200)
await run(`document.querySelector('#more [data-f="moreproject"]').click()`)
await sleep(600)
out.added = await run(`[location.hash, !!document.querySelector('#screens form.newproject'), document.activeElement?.dataset.f]`)

// Words that are still arriving are added to, and what's selected in them stays selected.
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 480, deviceScaleFactor: 1, mobile: false })
out.arriving = null
for (const view of few.filter((one) => one.startsWith('#chat/'))) {
  await go(view)
  const found = await run(`(async () => {
    const part = await (await fetch('/api/conversation?id=${view.slice(6).split(/[/?]/)[0]}&most=100', { headers: { 'X-AE-Key': sessionStorage.getItem('ae-key') } })).json()
    const bare = (one) => one.text.replace(/[*_\`#]/g, '').trim().slice(0, 4)
    const shown = [...document.querySelectorAll('#chat .talk *')].filter((el) => el.firstChild?.nodeType === 3)
    const entry = part.entries.findLast((one) => one.kind === 'message' && one.by !== 'user' && one.by !== 'owner' && shown.some((el) => el.firstChild.textContent.startsWith(bare(one))))
    if (!entry) return false
    const start = bare(entry)
    const words = shown.findLast((el) => el.firstChild.textContent.startsWith(start))
    window.__words = words.firstChild
    const range = document.createRange()
    range.setStart(window.__words, 0); range.setEnd(window.__words, 4)
    getSelection().removeAllRanges(); getSelection().addRange(range)
    const ask = window.fetch
    window.fetch = async (path, given) => {
      const said = await ask(path, given)
      if (!String(path).startsWith('/api/changes')) return said
      const body = await said.json()
      body.entries = [...(body.entries || []), { ...entry, text: entry.text + ' And one more thing.' }]
      window.fetch = ask
      return new Response(JSON.stringify(body), { status: 200 })
    }
    return start
  })()`)
  if (!found) continue
  await news()
  out.arriving = { grew: await run(`document.querySelector('#chat .talk').textContent.includes('And one more thing.')`), selected: await run('String(getSelection())') === found }
  break
}
// A row that's added above another doesn't take its place on screen, and a code block stays where it was scrolled.
out.drawn = await run(`(async () => {
  const { h, prose, redraw } = await import('/kit.js')
  const { plan } = await import('/new/covered.js')
  const box = document.body.appendChild(h('div', { style: 'width: 300px' }))
  const rows = (...ids) => h('div', {}, plan({ id: 'p1', content: { agreed: ids.map((id) => ({ id, what: 'Row ' + id })), tickets: [], open: [], new: [] } }, { kept: { conversations: new Map() } }))
  redraw(box, rows('b'))
  const row = box.querySelector('li')
  redraw(box, rows('a', 'b'))
  const kept = row.isConnected && row.textContent.includes('Row b')
  const code = () => h('pre', {}, 'a line\\n'.repeat(100))
  redraw(box, h('div', {}, code()))
  const pre = box.querySelector('pre')
  pre.scrollTop = 50
  redraw(box, h('div', {}, h('p', {}, 'New above it.'), code()))
  const code_kept = pre.isConnected && pre.scrollTop === 50
  // What something else draws inside a part, as React does, keeps your place the same way, with no help from the browser.
  Object.assign(box.style, { height: '100px', overflow: 'auto', overflowAnchor: 'none' })
  const tall = (words) => { const li = h('li', {}, words); li.style.height = '50px'; return li }
  const rowsIn = h('ul', {}, ['a', 'b', 'c', 'd', 'e'].map(tall))
  box.replaceChildren(rowsIn)
  box.scrollTop = 100
  redraw.around(box, () => rowsIn.prepend(tall('New')))
  const above = box.scrollTop === 150
  // The row at the top is moved to the end: it isn't followed, and the one below it stays where it was on screen.
  redraw.around(box, () => rowsIn.append(rowsIn.children[3]))
  const moved = box.scrollTop === 100
  box.remove()
  return { row: kept, code: code_kept, above, moved }
})()`)

// A piece of work with no builder's chat opens at its top, and its own name can be read behind its stream's.
out.work = null
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 480, deviceScaleFactor: 1, mobile: false })
for (const id of await run(`(async () => (await (await fetch('/api/state', { headers: { 'X-AE-Key': sessionStorage.getItem('ae-key') } })).json()).tasks.map((t) => t.id))()`)) {
  await go(`#work/${id}`)
  if (!await run(`location.hash === '#work/${id}' && !!document.querySelector('#chat .talk [data-ask]')`)) continue
  out.work = await run(`(() => {
    const talk = document.querySelector('#chat .talk'), title = document.querySelector('#chat header h1'), own = title.lastElementChild.getBoundingClientRect()
    return { long: talk.scrollHeight - talk.clientHeight > 40, top: talk.scrollTop, title: own.width > 60 && own.right <= title.getBoundingClientRect().right + 1 }
  })()`)
  // And one that only gets too long for its window later, as when its files arrive, is still read from the top.
  // Loaded anew, as what was read before is remembered.
  await go('#now')
  await send('Page.reload')
  await sleep(300)
  await until(`!!document.querySelector('#side a[href^="#chat"]')`, 'the page again')
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 3000, deviceScaleFactor: 1, mobile: false })
  await go(`#work/${id}`)
  await sleep(500)
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 480, deviceScaleFactor: 1, mobile: false })
  await sleep(300)
  out.work.later = await run(`document.querySelector('#chat .talk').scrollTop`)
  break
}

// What's said of a piece of work stands in blocks that are apart, and its headings are headings, at each one of them.
out.said = { close: [], plain: [], underlined: [], cut: [], loud: [] }
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
for (const id of await run(`(async () => (await (await fetch('/api/state', { headers: { 'X-AE-Key': sessionStorage.getItem('ae-key') } })).json()).tasks.map((t) => t.id))()`)) {
  await go(`#work/${id}`)
  if (!await run(`location.hash === '#work/${id}' && !!document.querySelector('#chat .talk .ae-look')`)) continue
  const found = await run(`(() => {
    const seen = (el) => getComputedStyle(el).display === 'contents' ? [...el.children].flatMap(seen) : el.getClientRects().length && el.getBoundingClientRect().height ? [el] : []
    const blocks = [...document.querySelector('#chat .talk .ae-look').parentElement.children].flatMap(seen)
    const inner = blocks.length === 1 && blocks[0].classList.contains('ae-look') ? [...blocks[0].children].flatMap(seen) : blocks
    const close = inner.slice(1).map((el, i) => [el.tagName + '.' + el.className, Math.round(el.getBoundingClientRect().top - inner[i].getBoundingClientRect().bottom)]).filter(([, gap]) => gap < 8)
    const underlined = [...document.querySelectorAll('#chat .btn')].filter((el) => getComputedStyle(el).textDecorationLine !== 'none').map((el) => el.textContent)
    // A long stream's name is cut only once there's no room left before the buttons.
    const name = document.querySelector('#chat header h1 > .sep.in'), tools = name && document.querySelector('#chat header .tools, #chat header .end-of-row > *')
    const cut = name && tools && name.scrollWidth > name.clientWidth + 1 && tools.getBoundingClientRect().left - name.parentElement.getBoundingClientRect().right > 60 ? [name.textContent] : []
    // What a card says in parts is headed as quietly as it's always been, and so are the steps not reached.
    const loud = [...document.querySelectorAll('#chat .talk .covered h3')].filter((el) => Number(getComputedStyle(el).fontWeight) >= 600).map((el) => el.textContent)
    const grey = getComputedStyle(document.querySelector('#chat .steps li')).color
    loud.push(...[...document.querySelectorAll('#chat .steps li.waiting .label b')].filter((el) => getComputedStyle(el).color !== grey).map((el) => el.textContent))
    return { close, underlined, cut, loud, plain: inner.filter((el) => el.tagName === 'H2' && Number(getComputedStyle(el).fontWeight) < 600).map((el) => el.textContent) }
  })()`)
  out.said.close.push(...found.close)
  out.said.plain.push(...found.plain)
  out.said.underlined.push(...found.underlined)
  out.said.cut.push(...found.cut)
  out.said.loud.push(...found.loud)
}

// The phone's page draws with the same script. With a phone that ae doesn't know, it asks for the code, and what's typed
// after it has been drawn again is what's sent.
await send('Page.addScriptToEvaluateOnNewDocument', { source: `if (location.pathname.startsWith('/phone/')) {
  window.fetch = async (path, given) => {
    const pairing = String(path).endsWith('/pair')
    if (pairing) window.__code = JSON.parse(given.body).code
    return new Response(JSON.stringify({ error: 'Not that code.' }), { status: pairing ? 400 : 401 })
  }
}` })
await send('Page.navigate', { url: new URL('/phone/index.html', address).href })
await until(`!!document.getElementById('code')`, 'the phone asking for the code')
for (const code of ['ABAB', 'CDCD']) {
  await run(`(() => { const box = document.getElementById('code'); box.value = '${code}'; box.dispatchEvent(new Event('input')); document.querySelector('[data-f="pair"]').click() })()`)
  await until(`window.__code !== undefined && !document.querySelector('[data-f="pair"]').disabled`, 'an answer about the code')
  await sleep(100)
}
out.phone = await run('window.__code')
out.threw = threw
console.log(JSON.stringify(out))
chrome.kill()
process.exit(0)
