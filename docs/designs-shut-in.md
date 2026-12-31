# How a design is shut in

A design to try is one HTML file that an agent wrote, with scripts of its own. `ae` takes it to be hostile: it may do what it likes inside its frame, and should get at nothing outside of it. The browser is what holds it, by what `ae` tells it. Its scripts run at once, in every browser. This says what each part is for, and what isn't held. The largest of those are two ways to the internet: see below.

**What was tried, and what wasn't.** The tests check what `ae` sends, whom it sends it to and what its page takes from a design. No browser starts in `ae`'s sandbox, so no test shows what a real one does with it. On 28 December 2026 it was tried by hand, outside the sandbox, on a Mac: in Chromium 148 without a window, both the full one and the smaller one made for that, and in the WebKit of macOS that Safari 26.6 uses. Two ways out are open: in each of them WebRTC could have connected to another computer, and the full Chromium asked for a page that was to be got ready ahead. Both are below. Safari and Chrome themselves weren't opened, and neither was Firefox or anything on Windows. To see it in your own browser:

```sh
uv run python scripts/try_page.py hostile
```

Open recipe-box there. The design in it tries each way out, and shows for each how it went. "Refused" is only there where the browser itself said no. Where nothing came of it and the browser doesn't say why, it's "can't tell". A line about WebRTC may say "GOT OUT", or "can't tell". That's known, and no other line should say "GOT OUT". A design can't see how having a page got ready ahead went, so that's always "can't tell". Whether it was stopped on its way to another address, `ae` says in its place. Do it again in each browser you use, and after changing anything named here.

## What holds it

There are two frames. `ae`'s page shows a small page of `ae`'s own, and that one shows the design in a frame within. The design can't reach into either.

| What | What it's for | Where |
| --- | --- | --- |
| `sandbox="allow-scripts"` on the frame, and `sandbox allow-scripts` in what's sent with the design | Its origin is nobody's. So it can't read `ae`'s page, what's stored, or cookies, and it doesn't hear `ae`'s pages pass on their key. Windows, downloads, forms, dialogs and leading the whole page away need a word that isn't there. It's sent with the design too, so it also holds without the frame | `page/frame.js`, `around_a_design.js`, `shut_in.py` |
| `default-src 'none'` and the rules after it | No request to anywhere, `ae` included. It has only its own scripts and styles, and pictures, sound and fonts that are in its file | `shut_in.py` |
| `frame-src 'none'` in the rules of the page right around it | It holds for where a design leads its own frame: nowhere, also not to an address of `ae`'s. The browser stops it before it asks, and tells that page so. Then `ae` closes the design and says that it was stopped. The design itself is there as text (`srcdoc`), so it needs no address | `shut_in.py`, `around_a_design.js` |
| `frame-src` in the rules of `ae`'s page, with only the place of designs | The page can show nothing else in a frame | `web.py` |
| That page is only sent if the browser says it's for a frame, and that `ae`'s own page asks (`Sec-Fetch-Dest: iframe`, `Sec-Fetch-Site: same-origin`). With anything behind its address it isn't there | In a tab of its own, nothing would keep a design from leading that tab to another address. So there it isn't sent at all, only a line that says so, under the same rules. And a design that asks for its own address again gets nothing, before anything is looked up | `web.py` |
| `frame-ancestors` with `ae`'s address | No other site can show it | `shut_in.py` |
| An address with a long random word | Nobody can guess it. It isn't `ae`'s key and says nothing about it, and it's another one each time `ae` starts | `web.py` |
| `Permissions-Policy` | No camera, microphone, place, clipboard and so on, and no question to you about them | `shut_in.py` |
| A design in the talk that takes the keyboard is stopped there | Its script can do that, though the card can't be used, and would get what you type to the lead. The page takes that frame away at once and gives the keyboard back. The design doesn't run in the talk again until the page is loaded anew, and can still be tried by itself. A key pressed in that very moment can go to the design | `page/designs.js` |
| The second time a frame loads, it's closed | It was led somewhere, or began again. This is a second lock behind `frame-src`. If the browser didn't say that it stopped it, `ae` says that too | `around_a_design.js`, `page/designs.js`, `page/new/design.js` |

The page's own scripts are held as before: only `ae`'s files, no HTML from text, and requests to `ae` alone. One thing was added to its rules: that `frame-src`.

**What the page takes from a design** is one of two words, `opened` or `failed`, once, and only from the frame it's about. The page right around it passes only those on, and says itself if the design left or was stopped on its way. Text that comes with `failed` is shortened and shown as text, as what the design said. A design can lie about itself, so the words change only what's shown for that design. The page never sends a design anything.

**A prototype from before** is only in the project's git, and `ae` didn't check it when it was made. It's sent in the same way, with all of the above. The page can only ask for one that's in the list `ae` makes. It gets exactly the file and the commit that the list said, also if it was changed since. The list only has pages right in a folder of `docs/drawings` or `drawings`, as a commit has them. A link isn't in it, and neither is what's only in a folder. If a clone left a file out, `ae` says that it can't read it, and has git fetch nothing. How it went is not kept.

## What a browser can't be made to stop

A design has nothing of `ae`'s, and nothing of yours but what you type or do in it. So that, and what the design itself holds, is all it could carry out by any of these. **Don't type anything secret in a design.**

- **WebRTC,** which connects to another computer without asking those rules. **So a design that's made to do harm can reach the internet**, or a computer on your own network. It can send out what it holds, what you type in it and the laptop's address there. That was chosen knowingly, so that designs work in every browser. There's a rule against it, `webrtc 'block'`. `ae` sends it with a design, but Chromium says that it doesn't know it, and WebKit, which Safari is made of, doesn't hold to it either. `ae` also takes WebRTC away before a design begins, and removes any page within the design, as that would have it again. That stops a design that isn't made to get round it. One that is can hide such a page, in a shadow root that the browser's parser makes. WebRTC gives a design nothing of `ae`'s: not its key, its data or the page around it.
- **Having a page got ready ahead.** With `<link rel="prerender">` a design can name an address that the browser may ask for before anyone goes there. The full Chromium does, whatever those rules say, and the address can carry what you typed. No rule is known that stops it. It gives a design no more than WebRTC does.
- **Looking up names.** To look up `something.example.com` a browser asks other computers, and the name itself can carry a few letters. A page can ask for that ahead of time. `ae` sends `X-DNS-Prefetch-Control: off`, which some browsers go by. A browser may also connect ahead to a site it's told about, without asking it for anything. The design can't see whether either was done, and neither can `ae`.
- **Being busy.** A design that never stops counting can hold up its frame, and in some browsers `ae`'s page with it. Close the tab then. `ae` itself goes on, and the talk is kept. It can begin again as soon as its card is on the screen, unless `ae` has kept that it didn't open.
- **Lying.** It can say it opened when it's empty, look like something of `ae`'s, or ask for a password. All that's inside the light frame is the design, never `ae`.
- **Guessing about the laptop.** Any page can tell the size of its window, the language, the clock and what kind of browser it is.
- **A fault in the browser,** or an old one. All of this holds only as far as the browser does what it's told. If it doesn't say what it wants a design for, the design isn't sent, and it counts as not opened.

## What that means for who makes a design

One HTML file of up to 5 MB, with everything in it. It can't use `eval`, a page within it, a worker, a module from elsewhere, `alert`, a form that's really sent, storage, "back", or loading itself again. A link to a place within it (`#there`) works, and any other link closes it. If any of its scripts throws an error before it has opened, it counts as failed.
