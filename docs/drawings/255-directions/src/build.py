# Puts the sources in this folder together into backlog2a.html, beside it or in the folder named.
import pathlib, sys
h = pathlib.Path(__file__).parent; out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else h.parent; out.mkdir(exist_ok=True); R = lambda f: (h/f).read_text()
M='// ---- What has happened in it, kept in this browser ----'; D=R('data.js'); assert M in D; DATA=D.replace(M,R('bdata.js')+'\n'+M)
(out/"backlog2a.html").write_text(f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, interactive-widget=resizes-content">
<title>ae</title>
<style>
{R("common.css")}{R("screen.css")}{R("chat.css")}{R("now.css")}{R("back.css")}</style>
<div id="app"></div>
<script>
const DIRECTION = 'backlog2a';
{R("head.js")}{DATA}{R("parts.js")}{R("screen.js")}{R("back.js")}begin();
</script>
</html>
''')
