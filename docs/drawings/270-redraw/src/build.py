# Puts the sources in this folder together into v1.html, beside it or in the folder named.
import pathlib, sys
h = pathlib.Path(__file__).parent; out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else h.parent; out.mkdir(exist_ok=True); R = lambda f: (h/f).read_text()
M='// ---- What has happened in it, kept in this browser ----'; D=R('data.js'); assert M in D; DATA=D.replace(M,R('bdata.js')+'\n'+M)
(out/"v1.html").write_text(f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, interactive-widget=resizes-content">
<title>ae</title>
<style>
{R("tokens.css")}{R("inter.css")}{R("common.css")}{R("screen.css")}{R("chat.css")}{R("now.css")}{R("back.css")}{R("v3.css")}</style>
<div id="app"></div>
<script>
const DIRECTION = 'v1';
{R("head.js")}{DATA}{R("parts.js")}{R("screen.js")}{R("back.js")}begin();
</script>
</html>
''')
