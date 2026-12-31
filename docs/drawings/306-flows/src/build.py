# Puts the sources in this folder together into v1.html, beside it.
import pathlib
h = pathlib.Path(__file__).parent; R = lambda f: (h / f).read_text(); kit = h.parents[2] / 'design-kits' / 'dashboard'
(h.parent / 'v1.html').write_text(f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, interactive-widget=resizes-content">
<title>ae</title>
<style>
{(kit / "tokens.css").read_text()}{(kit / "inter.css").read_text()}{R("app.css")}</style>
<div id="app"></div>
<script>
{R("app.js")}</script>
</html>
''')
