# How a design is shut in

A design to try is one HTML file that an agent wrote, with scripts of its own. `ae` takes it to be hostile: it may do what it likes inside its frame, and nothing outside of it. The browser is what holds it, by what `ae` tells it. This says what each part is for, and what no browser can be made to stop.

**What was tried, and what wasn't.** The tests check what `ae` sends, whom it sends it to and what its page takes from a design. No browser starts in `ae`'s sandbox, so what a real one does with it was only read about, not tried. To see that in your own browser:

```sh
uv run python scripts/try_page.py hostile
```

Open recipe-box there. The design in it tries each way out, and shows for each how it went. Do it again in each browser you use, and after changing anything named here.

## What holds it

| What | What it's for | Where |
| --- | --- | --- |
| `sandbox="allow-scripts"` on the frame, and `sandbox allow-scripts` in what's sent with the design | Its origin is nobody's. So it can't read `ae`'s page, what's stored, or cookies, and it doesn't hear `ae`'s pages pass on their key. Windows, downloads, forms, dialogs and leading the whole page away need a word that isn't there. It's sent with the design too, so it also holds without the frame | `page/designs.js`, `shut_in.py` |
| `default-src 'none'` and the rules after it | No request to anywhere, `ae` included. It has only its own scripts and styles, and pictures, sound and fonts that are in its file | `shut_in.py` |
| `frame-src` in the page's own rules, with only the place of designs | It also holds for where a design leads its own frame. Another address would carry something out | `web.py` |
| A design is only sent if the browser says it's for a frame (`Sec-Fetch-Dest: iframe`) | In a tab of its own, nothing would keep a design from leading that tab to another address. So there it isn't sent at all, only a line that says so, under the same rules | `web.py` |
| `frame-ancestors` with `ae`'s address | No other site can show it | `shut_in.py` |
| An address with a long random word | Nobody can guess it. It isn't `ae`'s key and says nothing about it, and it's another one each time `ae` starts | `web.py` |
| `Permissions-Policy` | No camera, microphone, place, clipboard and so on, and no question to you about them | `shut_in.py` |
| The second time a frame loads, the page closes it | It was led somewhere, or began again. This is a second lock behind `frame-src` | `page/designs.js` |

The page's own scripts are held as before: only `ae`'s files, no HTML from text, and requests to `ae` alone. The one thing that was added to its rules is that `frame-src`.

**What the page takes from a design** is one of two words, `opened` or `failed`, once, and only from the frame it's about. Text that comes with `failed` is shortened and shown as text, as what the design said. A design can lie about itself, so the words change only what's shown for that design. The page never sends a design anything.

## What a browser can't be made to stop

A design has nothing of `ae`'s, and nothing of yours but what you type or do in it. So that, and what the design itself holds, is all it could carry out by any of these. **Don't type anything secret in a design.**

- **WebRTC,** which connects to another computer without asking those rules. There's a rule for it, `webrtc 'block'`, but not every browser knows it. So `ae` also takes WebRTC away before the design begins, and removes any page within the design, as that would have it again. The design runs in the same place as the script that does this. So a design made for it can find a way round, such as a page within it that's hidden from that script.
- **Looking up names.** To look up `something.example.com` a browser asks other computers, and the name itself can carry a few letters. A page can ask for that ahead of time. `ae` sends `X-DNS-Prefetch-Control: off`, which some browsers go by. A browser may also connect ahead to a site it's told about, without asking it for anything. The design can't see whether either was done, and neither can `ae`.
- **Being busy.** A design that never stops counting can hold up its frame, and in some browsers `ae`'s page with it. Close the tab then. `ae` itself goes on, and the talk is kept. It can begin again as soon as its card is on the screen, unless `ae` has kept that it didn't open.
- **Lying.** It can say it opened when it's empty, look like something of `ae`'s, or ask for a password. All that's inside the light frame is the design, never `ae`.
- **Guessing about the laptop.** Any page can tell the size of its window, the language, the clock and what kind of browser it is.
- **A fault in the browser,** or an old one. All of this holds only as far as the browser does what it's told. If it doesn't say what it wants a design for, the design isn't sent, and it counts as not opened.

## What that means for who makes a design

One HTML file of up to 5 MB, with everything in it. It can't use `eval`, a page within it, a worker, a module from elsewhere, `alert`, a form that's really sent, storage, "back", or loading itself again. If any of its scripts throws an error before it has opened, it counts as failed.
