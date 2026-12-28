# How a design is shut in

A design to try is one HTML file that an agent wrote, with scripts of its own. `ae` takes it to be hostile: it may do what it likes inside its frame, and nothing outside of it. The browser is what holds it, by what `ae` tells it. This says what each part is for, and what no browser can be made to stop.

**What was tried, and what wasn't.** The tests check what `ae` sends, whom it sends it to and what its page takes from a design. No browser starts in `ae`'s sandbox, so what a real one does with it was only read about, not tried. To see that in your own browser:

```sh
uv run python scripts/try_page.py hostile
```

Open recipe-box there. The design in it tries each way out, and shows for each how it went. "Refused" is only there where the browser itself said no. Where nothing came of it and the browser doesn't say why, it's "can't tell". Whether it was stopped on its way to another address, `ae` says in its place. If its scripts are off, that browser doesn't say that it stops WebRTC. Then nothing of a design runs in it, and this one can't try anything. Do it again in each browser you use, and after changing anything named here.

## What holds it

There are two frames. `ae`'s page shows a small page of `ae`'s own, and that one shows the design in a frame within. The design can't reach into either.

| What | What it's for | Where |
| --- | --- | --- |
| Its scripts are off, unless your browser itself says that it stops WebRTC | No rule stops WebRTC in every browser: see below. `ae`'s page tries it under the same rule, and only the browser's own word counts. The frame within has no `allow-scripts` then, so nothing in the design runs. Nothing on the page switches them on. The design is only shown, and that says nothing about whether it opens: a failure that `ae` kept stays until the design ran and said that it opened | `page/designs.js`, `around_a_design.js` |
| `sandbox="allow-scripts"` on the frame, and `sandbox allow-scripts` in what's sent with the design | Its origin is nobody's. So it can't read `ae`'s page, what's stored, or cookies, and it doesn't hear `ae`'s pages pass on their key. Windows, downloads, forms, dialogs and leading the whole page away need a word that isn't there. It's sent with the design too, so it also holds without the frame | `page/designs.js`, `around_a_design.js`, `shut_in.py` |
| `default-src 'none'` and the rules after it | No request to anywhere, `ae` included. It has only its own scripts and styles, and pictures, sound and fonts that are in its file | `shut_in.py` |
| `frame-src 'none'` in the rules of the page right around it | It holds for where a design leads its own frame: nowhere, also not to an address of `ae`'s. The browser stops it before it asks, and tells that page so. Then `ae` closes the design and says that it was stopped. The design itself is there as text (`srcdoc`), so it needs no address | `shut_in.py`, `around_a_design.js` |
| `frame-src` in the rules of `ae`'s page, with only the place of designs | The page can show nothing else in a frame | `web.py` |
| That page is only sent if the browser says it's for a frame, and that `ae`'s own page asks (`Sec-Fetch-Dest: iframe`, `Sec-Fetch-Site: same-origin`). With anything behind its address it isn't there | In a tab of its own, nothing would keep a design from leading that tab to another address. So there it isn't sent at all, only a line that says so, under the same rules. And a design that asks for its own address again gets nothing, before anything is looked up | `web.py` |
| `frame-ancestors` with `ae`'s address | No other site can show it | `shut_in.py` |
| An address with a long random word | Nobody can guess it. It isn't `ae`'s key and says nothing about it, and it's another one each time `ae` starts | `web.py` |
| `Permissions-Policy` | No camera, microphone, place, clipboard and so on, and no question to you about them | `shut_in.py` |
| The second time a frame loads, it's closed | It was led somewhere, or began again. This is a second lock behind `frame-src`. If the browser didn't say that it stopped it, `ae` says that too | `around_a_design.js`, `page/designs.js` |

The page's own scripts are held as before: only `ae`'s files, no HTML from text, and requests to `ae` alone. Two things were added to its rules: that `frame-src`, and `webrtc 'block'`, which only takes something away.

**What the page takes from a design** is one of two words, `opened` or `failed`, once, and only from the frame it's about. The page right around it passes only those on, and says itself if the design is shown without its scripts, left, or was stopped on its way. Text that comes with `failed` is shortened and shown as text, as what the design said. A design can lie about itself, so the words change only what's shown for that design. The page never sends a design anything.

## What a browser can't be made to stop

A design has nothing of `ae`'s, and nothing of yours but what you type or do in it. So that, and what the design itself holds, is all it could carry out by any of these. **Don't type anything secret in a design.**

- **WebRTC,** which connects to another computer without asking those rules. There's a rule for it, `webrtc 'block'`, but not every browser knows it, and Chrome doesn't seem to. Without it, only a design whose scripts are off is held. **So in such a browser the scripts stay off, and you only see how a design looks.** Where they run, `ae` also takes WebRTC away before the design begins, and removes any page within the design, as that would have it again. That stops a design that isn't made to get round it. One that is can hide such a page, in a shadow root that the browser's parser makes, so this alone never counts.
- **Looking up names.** To look up `something.example.com` a browser asks other computers, and the name itself can carry a few letters. A page can ask for that ahead of time. `ae` sends `X-DNS-Prefetch-Control: off`, which some browsers go by. A browser may also connect ahead to a site it's told about, without asking it for anything. The design can't see whether either was done, and neither can `ae`.
- **Being busy.** A design that never stops counting can hold up its frame, and in some browsers `ae`'s page with it. Close the tab then. `ae` itself goes on, and the talk is kept. It can begin again as soon as its card is on the screen, unless `ae` has kept that it didn't open.
- **Lying.** It can say it opened when it's empty, look like something of `ae`'s, or ask for a password. All that's inside the light frame is the design, never `ae`.
- **Guessing about the laptop.** Any page can tell the size of its window, the language, the clock and what kind of browser it is.
- **A fault in the browser,** or an old one. All of this holds only as far as the browser does what it's told. If it doesn't say what it wants a design for, the design isn't sent, and it counts as not opened.

## What that means for who makes a design

One HTML file of up to 5 MB, with everything in it. It can't use `eval`, a page within it, a worker, a module from elsewhere, `alert`, a form that's really sent, storage, "back", or loading itself again. A link to a place within it (`#there`) works, and any other link closes it. If any of its scripts throws an error before it has opened, it counts as failed. It should also show something without its scripts, as that may be all the owner sees.
