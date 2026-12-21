"""Clickable prototype of the homepage and the section pages (12-17).
Writes proto/index.html (desktop: the painted city with working plates, cards, camera push and the lever that lifts the block;
since 12-17 evening the city also turns, -30 to +20 degrees, from the frames in ../renders/rot/ (see ../rot/render_rot.py)),
proto/m.html (phone, up to 600 px wide: the tall city you drag sideways, tap-a-plate cards, list view, machine room),
and copies ../nav/gh-*.html into proto/ with their paths fixed and pages.js / pages.css / pages-m.css added,
so the top bar, footer and Index work and the pages fold into one column on a phone.
index.html and m.html send the visitor to the other one when the window width says so.
Run:  python3 homepage/proto/build_proto.py   then open proto/index.html (double-click works; a local server too).
(python3 build_site.py at the top of the repo runs this for you and then builds the website in docs/.)
The section pages in ../nav/ (gh-*.html, written by ../nav/build_gh.py and build_gh2.py) are not changed."""
import hashlib, json, os, re
H = os.path.dirname(os.path.abspath(__file__))
NAV = os.path.join(H, '..', 'nav')
RN = os.path.join(H, '..', 'renders', 'nav')
def _vtag():
    h = hashlib.sha1()
    for n in sorted(os.listdir(H)):
        if n.endswith(('.css', '.js')):
            h.update(n.encode()); h.update(open(os.path.join(H, n), 'rb').read())
    return h.hexdigest()[:10]
# version tag on the prototype's own css/js (a hash of their contents), so a browser never shows a stale copy
# and building twice from the same files gives the same pages
V = _vtag()
PHONE = '(max-width: 600px)'
OCT = json.load(open(os.path.join(NAV, 'octicons.json')))

def oc(name):
    return f'<svg class="oct" viewBox="0 0 16 16" aria-hidden="true">{OCT[name]}</svg>'

# default-camera anchors of the painted renders (the same numbers city.py writes to ../ui/anchors-home-paint.json and -under-paint.json)
A = {'games': [232.0, 388.4], 'events': [991.2, 194.7], 'data': [358.1, 212.4], 'blogs': [1216.0, 424.7],
     'people': [535.1, 272.0], 'hatch': [927.5, 481.6], 'nextgame': [759.8, 411.0]}
U = {'games': [445.6, 51.6], 'events': [1034.1, -10.2], 'data': [551.7, -82.0], 'blogs': [1231.4, 90.3],
     'people': [699.7, -75.1], 'hatch': [999.4, 147.4], 'nextgame': [859.8, 102.4],
     'scrapers': [502.9, 517.5], 'pipelines': [708.6, 421.7], 'datasets': [1021.2, 484.1], 'toolkit': [1110.4, 482.0]}
HOME_SIGNS = [('games', 'Games', 22), ('events', 'Events', 20), ('data', 'Data', 18), ('blogs', 'Blogs', 22), ('people', 'People', 18), ('hatch', 'Machine room', 22)]
UNDER_SIGNS = [('scrapers', 'Scrapers', 26), ('pipelines', 'Pipelines', 22), ('datasets', 'Datasets', 22), ('toolkit', 'Toolkit', 48)]
SPOT = (737, 418, 42, 66)     # the painted "?" sign (the next game), a hidden button

# the turnable city (12-17 evening): frames rendered from -30 to +20 degrees around the block (../rot/, ../renders/rot/)
ROT = json.load(open(os.path.join(H, '..', 'renders', 'rot', 'frames.json')))
ROT['base'] = '../renders/rot/'
assert ROT['anchors'][round(-ROT['az0'] / ROT['step'])] == A, 'the 0-degree frame must match the approved anchors'

# the tall phone renders (1560 x 1688): anchors written by the renders, in a 1440 x 900 frame
AM = json.load(open(os.path.join(RN, 'anchors-mobile.json')))
UM = {k: v for k, v in json.load(open(os.path.join(RN, 'anchors-mobile-under.json'))).items() if k in [u[0] for u in UNDER_SIGNS]}

def sign(k, name, h, layer):
    gone = ' gone' if layer == 'under' else ''
    return (f'  <div class="sign{gone}" data-k="{k}" data-h="{h}" data-layer="{layer}" tabindex="0" role="button" aria-label="{name}">'
            f'<div class="plate">{name}</div><div class="stem"></div><div class="dot"></div></div>')

def home():
    signs = '\n'.join([sign(k, n, h, 'home') for k, n, h in HOME_SIGNS] + [sign(k, n, h, 'under') for k, n, h in UNDER_SIGNS])
    x, y, w, h = SPOT
    azmax = ROT['az0'] + (ROT['n'] - 1) * ROT['step']
    front = f"{100 * azmax / (azmax - ROT['az0']):.1f}"      # where 0 degrees sits on the dial (left end = azmax)
    cw, ch = ROT['size']
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SSDS Lab</title>
<script>if (matchMedia('{PHONE}').matches) location.replace('m.html' + location.search);</script>
<link rel="stylesheet" href="../ui/cyber.css">
<link rel="stylesheet" href="proto.css?v={V}">
</head>
<body class="paint proto">
<div class="viewport"><div class="stage" id="stage">
  <div class="bg home" id="bgHome" style="background-image:url('../renders/home-paint.png')"><canvas id="cityCanvas" width="{max(cw, 2880)}" height="{max(ch, 1800)}" aria-hidden="true"></canvas></div>
  <div class="bg under" id="bgUnder" style="background-image:url('../renders/under-paint.png')"></div>
  <div class="calm ui-fade"></div>
  <div class="turn ui-fade" id="turn">
    <div class="track" id="track" role="slider" tabindex="0" aria-label="Turn the city" aria-orientation="horizontal"
      aria-valuemin="{-azmax:g}" aria-valuemax="{-ROT['az0']:g}" aria-valuenow="0" aria-valuetext="front view">
      <div class="slot"></div><div class="rail" id="rail"><div class="tick" style="left:{front}%"></div><div class="knob" id="tknob" style="left:{front}%"></div></div>
    </div>
    <div class="txt"><b>Turn the city</b><span>drag it left or right</span></div>
  </div>
  <div class="mark ui-fade"><h1>SSDS Lab</h1><p>Social Sciences with Data Science<br>University of Warwick</p></div>
  <nav class="links ui-fade"><a data-go="about" tabindex="0">About</a><a data-go="index" tabindex="0">Index</a><a class="add" data-go="add" tabindex="0">Add to the city</a></nav>
{signs}
  <button class="spot" id="spot" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" aria-label="The next game"></button>
  <div class="card" id="card"><h2></h2><p></p><div class="acts"></div></div>
  <div class="leader" id="leader"></div>
  <div class="lever up ui-fade" id="lever" role="button" tabindex="0" aria-label="Lift the block to see the machine room">
    <div class="txt"><b>Lift the block</b><span>to see the machine room underneath</span></div>
    <div class="box"><div class="slot"></div><div class="arm"></div><div class="knob"></div></div>
  </div>
  <div class="toast" id="toast" role="status"></div>
  <div class="fade" id="fade"></div>
</div></div>
<script>const A = {json.dumps(A)}; const U = {json.dumps(U)};
const ROT = {json.dumps(ROT)};</script>
<script src="info.js?v={V}"></script>
<script src="home.js?v={V}"></script>
</body>
</html>
'''
    open(os.path.join(H, 'index.html'), 'w').write(html)
    print('wrote index.html')

# ---- phone homepage. List rows and thumbnails as in the approved phone concept (../nav/build_boards.py)
NAMES = {'games': 'Games', 'data': 'Data', 'people': 'People', 'nextgame': 'Next game', 'hatch': 'Machine room', 'events': 'Events', 'blogs': 'Blogs'}
DESC = {'games': 'Web games made in seminars', 'data': 'Charts drawn from the data we collect', 'people': 'Students, staff and alumni',
        'nextgame': 'Vote on what we build next', 'hatch': 'Scrapers, pipelines, datasets, toolkit', 'events': 'Talks every Thursday, 17:00', 'blogs': 'Posts written by students'}
ORDER = ['games', 'data', 'people', 'nextgame', 'hatch', 'events', 'blogs']
ICON = {'games': 'play', 'data': 'graph', 'people': 'people', 'nextgame': 'light-bulb', 'hatch': 'stack', 'events': 'megaphone', 'blogs': 'note'}
YOFF = {'games': 50, 'events': 50, 'data': 25}       # the plate anchor sits above the building: look a little lower

def thumb(k, s=1.1, iw=780, ih=844):
    x, y = AM[k][0] / 1440 * iw, AM[k][1] / 900 * ih + YOFF.get(k, 0)
    return f'background-image:url(../renders/nav/mobile-home.png);background-size:{iw*s:.0f}px {ih*s:.0f}px;background-position:{-(x*s - 36):.0f}px {-(y*s - 10):.0f}px'

MSTEM = {'datasets': 46}   # on a phone Datasets and Toolkit are only ~50 px apart: Datasets gets a longer stem so its plate sits above

def msign(k, name, layer):
    gone = ' gone' if layer == 'under' else ''
    stem = f' style="height:{MSTEM[k]}px"' if k in MSTEM else ''
    return (f'    <div class="sign{gone}" data-k="{k}" data-layer="{layer}" tabindex="0" role="button" aria-label="{name}">'
            f'<span class="pl">{name}</span><div class="stem"{stem}></div><div class="dot"></div></div>')

def mobile():
    signs = '\n'.join([msign(k, n, 'home') for k, n, _ in HOME_SIGNS] + [msign(k, n, 'under') for k, n, _ in UNDER_SIGNS])
    rows = '\n'.join(f'''    <a class="li" data-k="{k}"><div class="th" style="{thumb(k)}"></div><div><b>{oc(ICON[k])}{NAMES[k]}</b><p>{DESC[k]}</p></div>{oc('chevron-right')}</a>''' for k in ORDER)
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0A0D28">
<title>SSDS Lab</title>
<script>if (!matchMedia('{PHONE}').matches) location.replace('index.html' + location.search);</script>
<link rel="stylesheet" href="m.css?v={V}">
</head>
<body>
<div class="app" id="app">
  <div class="city" id="city">
    <div class="img home" id="imgHome" style="background-image:url('../renders/nav/mobile-home.png')"></div>
    <div class="img under" id="imgUnder" style="background-image:url('../renders/nav/mobile-under.png')"></div>
{signs}
    <button class="spot" id="spot" aria-label="The next game"></button>
  </div>
  <div class="calm"></div><div class="calmb"></div>
  <header class="top"><a class="mk"><b>SSDS Lab</b><i></i></a>
    <button class="menu" id="menuBtn" aria-label="Menu" aria-expanded="false" aria-controls="mpanel"><i></i><i></i><i></i></button></header>
  <nav class="mpanel" id="mpanel"><a data-go="about">About</a><a data-go="index">Index</a><a class="add" data-go="add">Add to the city</a></nav>
  <div class="hint">← drag to see the whole block →<div class="dots"><button class="on" aria-label="Left half"></button><button aria-label="Right half"></button></div></div>
  <div class="btns"><button class="b" id="listBtn">List view</button><button class="b" id="liftBtn">Lift the block</button></div>
  <div class="dim" id="dim"></div>
  <div class="cityfx" id="cityfx"></div>
  <div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-labelledby="sheetTitle"><div class="grab"></div><h2 id="sheetTitle"></h2><p></p><div class="nx"></div><div class="acts"></div></div>
  <div class="list" id="list">
    <div class="ltop"><a class="mk"><b>SSDS Lab</b><i></i></a>
      <div class="tog" role="tablist"><button data-v="city" role="tab">City</button><button class="on" data-v="list" role="tab">List</button></div></div>
    <label class="srch">{oc('search')}<input id="lsearch" type="search" placeholder="Search the city" aria-label="Search the city"></label>
    <div class="rows">
{rows}
    </div>
    <div class="lempty" id="lempty" style="display:none">Nothing matches. Try another word.</div>
    <div class="lfoot"><a data-go="about">About</a><a data-go="index">Index</a><a data-go="add">Add to the city</a><span>Social Sciences with Data Science · University of Warwick</span></div>
  </div>
  <div class="toast" id="toast" role="status"></div>
  <div class="fade" id="fade"></div>
</div>
<script>const A = {json.dumps(AM)}; const U = {json.dumps(UM)};</script>
<script src="info.js?v={V}"></script>
<script src="m.js?v={V}"></script>
</body>
</html>
'''
    open(os.path.join(H, 'm.html'), 'w').write(html)
    print('wrote m.html')

def phone_chart():
    """Phone version of the featured Data chart (nav/build_gh2.py featured_chart): the same placeholder numbers,
    drawn at phone width so the text stays 12 px. Names move to a legend above; values sit at the line ends."""
    BLUE, ORANGE, PURPLE = '#006edb', '#eb670f', '#894ceb'          # same GitHub chart colours as the desktop chart
    INK, INK2, GRID, BASE = '#1f2328', '#59636e', '#d1d9e0b3', '#d1d9e0'
    series = [('Delivery and driving', BLUE, [820, 860, 900, 940, 990, 1010, 1060, 1100, 1120, 1180, 1210, 1240]),
              ('Care work', ORANGE, [610, 640, 630, 660, 700, 690, 720, 760, 780, 800, 830, 850]),
              ('Office and admin', PURPLE, [480, 470, 450, 460, 430, 420, 410, 400, 380, 370, 360, 340])]
    W, H, L, RM, T, B = 320, 216, 40, 44, 8, 26
    pw, ph, ymax = W - L - RM, H - T - B, 1500
    x = lambda i: L + i * pw / 11
    y = lambda v: T + ph - v / ymax * ph
    s = []
    for v in (0, 500, 1000, 1500):
        s.append(f'<line x1="{L}" x2="{L + pw}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{BASE if v == 0 else GRID}" stroke-width="1"/>')
        s.append(f'<text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end" class="tk">{v:,}</text>')
    for i, lab in ((0, 'Week 1'), (3, '4'), (7, '8'), (11, '12')):
        s.append(f'<text x="{x(i):.1f}" y="{H - 6}" text-anchor="{"start" if i == 0 else "middle"}" class="tk">{lab}</text>')
    for name, c, vals in series:
        pts = ' '.join(f'{x(i):.1f},{y(v):.1f}' for i, v in enumerate(vals))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    for name, c, vals in series:
        ex, ey = x(11), y(vals[-1])
        s.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4" fill="{c}" stroke="#fff" stroke-width="2"/>')
        s.append(f'<text x="{ex + 10:.1f}" y="{ey + 4:.1f}" class="lv">{vals[-1]:,}</text>')
    legend = ''.join(f'<span><i style="background:{c}"></i>{name}</span>' for name, c, _ in series)
    svg = (f'<svg class="mob" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Line chart, placeholder data: '
           f'job ads per week by type of work, weeks 1 to 12" style="font-family:var(--font)">'
           f'<style>.tk{{font-size:12px;fill:{INK2}}}.lv{{font-size:12px;font-weight:600;fill:{INK}}}</style>{"".join(s)}</svg>')
    return f'<div class="lgd mob">{legend}</div>', svg

def pages():
    info = OCT['info']
    icon = f'<svg viewBox="0 0 16 16" aria-hidden="true">{info}</svg>'
    for n in ['gh-events', 'gh-blogs', 'gh-index', 'gh-data', 'gh-people', 'gh-machine']:
        s = open(os.path.join(NAV, n + '.html')).read()
        s = s.replace('href="nav.css"', 'href="../nav/nav.css"').replace('href="gh.css"', 'href="../nav/gh.css"')
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">', 1)
        s = s.replace('</head>', f'<link rel="stylesheet" href="pages.css?v={V}"><link rel="stylesheet" href="pages-m.css?v={V}" media="{PHONE}"></head>', 1)
        s = s.replace('</body>', f'<script>window.OCT_INFO = {json.dumps(icon)};</script><script src="pages.js?v={V}"></script></body>', 1)
        if n == 'gh-data':      # featured chart: add the phone-size version next to the desktop one (CSS shows one)
            a = '<div class="cb"><svg viewBox="0 0 820 330"'
            assert s.count(a) == 1
            i = s.index(a); j = s.index('</svg>', i) + len('</svg>')
            lg, svg = phone_chart()
            s = s[:i] + '<div class="cb">' + lg + '<svg class="dsk" viewBox="0 0 820 330"' + s[i + len(a):j] + svg + s[j:]
        assert '../renders/' in s and 'pages.js' in s and 'name="viewport"' in s
        open(os.path.join(H, n + '.html'), 'w').write(s)
        print('copied', n + '.html')

if __name__ == '__main__':
    home(); mobile(); pages()
