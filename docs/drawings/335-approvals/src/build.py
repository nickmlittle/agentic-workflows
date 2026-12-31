# Puts the app's own style sheets and this folder's sources into v2.html, beside it. v1a.html and v1b.html were handed
# over, so they're never built again.
import pathlib
h = pathlib.Path(__file__).parent; app = h.parents[3] / 'src/ae/service/page/new'
css = ''.join((app / f).read_text() for f in ('tokens.css', 'inter.css', 'look.css')) + (h / 'extra.css').read_text()
(h.parent / 'v2.html').write_text(f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ae, v2</title>
<style>
{css}</style>
<nav class="side" id="side"></nav>
<main id="main" tabindex="-1"></main>
<section id="chat" class="chat"></section>
<section id="beside" class="beside" aria-label="What was opened"></section>
<div id="tabs" class="tabs"></div>
<div id="tell" class="unseen" role="status"></div>
<script>
{(h / "data.js").read_text()}{(h / "app.js").read_text()}</script>
</html>
''')
