# Makes index.html from the list of cases in data.js, so that there's one list of them.
import pathlib, re
h = pathlib.Path(__file__).parent; data = (h / 'data.js').read_text()
cases = data[data.index('const CASES = ['):]
page = (h / 'index.in.html').read_text().replace('/*CASES*/', cases)
(h.parent / 'index.html').write_text(page)
