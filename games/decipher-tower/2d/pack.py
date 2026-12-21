# Inline renders, fonts, CSS and JS into one offline HTML page (Python still loads from the CDN).
import base64, json, sys
from pathlib import Path
B = Path(__file__).resolve().parent; G = B / 'game'
html = (G / 'page.html').read_text(); css = (G / 'style.css').read_text(); js = (G / 'game.js').read_text()
js = js.replace('__HOT__', json.dumps(json.loads((B / 'out' / 'hotspots.json').read_text()), separators=(',', ':')))
for k in ('00', '10', '01', '11'):
    js = js.replace(f'__IMG_{k}__', 'data:image/webp;base64,' + base64.b64encode((B / 'out' / f'L1-{k}.webp').read_bytes()).decode())
def pkg_dir(name):   # a package's folder in the nearest node_modules above this folder (npm install at the top of the repo)
    for d in [B, *B.parents]:
        if (d / 'node_modules' / name / 'package.json').exists():
            return d / 'node_modules' / name
    sys.exit(f'cannot find {name}: run npm install at the top of the repo')
F = pkg_dir('@fontsource/jetbrains-mono') / 'files'
for w in ('400', '500'):
    html = html.replace(f'__FONT{w}__', 'data:font/woff2;base64,' + base64.b64encode((F / f'jetbrains-mono-latin-{w}-normal.woff2').read_bytes()).decode())
assert '</script' not in js.lower()
html = html.replace('/*CSS*/', css).replace('/*JS*/', js)
out = B.parent / 'dist' / 'decipher-tower-2d.html'
out.parent.mkdir(exist_ok=True)
out.write_text(html); print(out, len(html) // 1024, 'KB')
