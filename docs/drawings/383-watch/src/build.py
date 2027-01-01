# Puts the app's own style sheets and this folder's sources into v1.html, and the list of states into index.html.
# Once a version is handed over it's never built again: a later one gets a name of its own here.
import pathlib
h = pathlib.Path(__file__).parent; app = h.parents[3] / 'src/ae/service/page/new'
css = ''.join((app / f).read_text() for f in ('tokens.css', 'inter.css', 'look.css')) + (h / 'extra.css').read_text()
code = (h / 'app.js').read_text()
(h.parent / 'v1.html').write_text(f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>ae, one line to start, v1</title>
<style>
{css}</style>
<body data-view="now">
<nav class="side" id="side" aria-label="All work"></nav>
<main id="main" tabindex="-1"></main>
<section id="chat" class="chat" aria-label="Chat"><header class="chathead"></header><div class="steps"></div><div class="talk"><div class="column"></div></div><div class="below"><div class="column"><div class="foot2"></div><form class="box"><textarea rows="2" aria-label="Message"></textarea><div class="boxline"><span class="to"></span><button type="submit" class="send" aria-label="Send">&#8593;</button></div></form></div></div></section>
<nav id="tabs" class="tabs" aria-label="Places"></nav>
<p id="tell" class="unseen" role="status"></p>
<script>
{code}</script>
</body>
</html>
''')
cases = code[code.index('const CASES = ['):code.index('/* end of cases */')]
(h.parent / 'index.html').write_text((h / 'index.in.html').read_text().replace('/*CASES*/', cases))
