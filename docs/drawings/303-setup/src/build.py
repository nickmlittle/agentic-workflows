# Puts the app's own style sheets and this folder's sources into v1.html, and the list of states into index.html.
# Once a version is handed over it's never built again: a later one gets a name of its own here.
import pathlib
h = pathlib.Path(__file__).parent; app = h.parents[3] / 'src/ae/service/page/new'
css = ''.join((app / f).read_text() for f in ('tokens.css', 'inter.css', 'look.css')) + (h / 'extra.css').read_text()
data, code = (h / 'data.js').read_text(), (h / 'app.js').read_text()
(h.parent / 'v1.html').write_text(f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ae project setup, v1</title>
<style>
{css}</style>
<nav class="side" id="side" aria-label="All work"></nav>
<main id="main" tabindex="-1"></main>
<section id="chat" class="chat" aria-label="Chat"></section>
<section id="settings" class="settings" aria-label="Settings"></section>
<aside id="plan" class="plan" aria-label="The plan"></aside>
<nav id="tabs" class="tabs" aria-label="Places"></nav>
<p id="tell" class="unseen" role="status"></p>
<script>
{data}{code}</script>
</html>
''')
page = (h / 'index.in.html').read_text().replace('/*CASES*/', data[data.index('const CASES = ['):])
(h.parent / 'index.html').write_text(page)
