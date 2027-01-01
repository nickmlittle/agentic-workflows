# Puts the app's tokens and font, and this folder's sources, into v2.html. Once a version is handed over it's never built
# again (v1.html was made by this before v2): a later one gets a name of its own here.
import pathlib

h = pathlib.Path(__file__).parent
app = h.parents[3] / "src/ae/service/page/new"
css = "".join((app / f).read_text() for f in ("tokens.css", "inter.css")) + (h / "app.css").read_text()
code = (h / "data.js").read_text() + (h / "app.js").read_text().replace("'use strict';\n", "")
(h.parent / "v2.html").write_text(f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ae: a plan that can change, v2</title>
<style>
{css}</style>
<body>
<div class="proto" id="proto"></div>
<nav class="side" aria-label="All work"><p>+ New</p><p>Now</p><p class="proj">harbor-shop</p><p class="on">Plan and backlog</p></nav>
<main id="main"></main>
<section class="chat" id="chat" aria-label="Chat with the lead"></section>
<script>
{code}</script>
</body>
</html>
""")
