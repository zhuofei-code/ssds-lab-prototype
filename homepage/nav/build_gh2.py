"""Three more section pages in the GitHub style (12-17): Data, People, Machine room.
Same top bar and painted header as gh-events.html; the body follows GitHub's light theme (see gh.css).
Writes gh-data.html, gh-people.html, gh-machine.html next to this file; screenshot with
    node shot_nav.cjs "" gh-data gh-people gh-machine
All text, names and numbers are placeholders. Every chart says "Placeholder data" on the page.
Chart colours: GitHub's own chart colours (--data-blue/orange/purple-color-emphasis, read from github.com 12-17),
GitHub's contribution greens, and GitHub Linguist language colours; all checked with the dataviz validator (light, on white)."""
import os, hashlib, colorsys, datetime as dt
from build_gh import oc, caret, FOOT, page, unav
from build_nav import bar, hero, R

# ------------------------------------------------------------------ shared bits
def identicon(seed, size):
    """A GitHub-like default avatar: 5x5 mirrored blocks on light grey, colour taken from the name."""
    h = hashlib.md5(seed.encode()).digest()
    hue = int.from_bytes(h[12:14], 'big') / 65535
    r, g, b = colorsys.hls_to_rgb(hue, 0.56 + h[15] / 255 * 0.08, 0.48 + h[14] / 255 * 0.18)
    col = '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))
    bits, k, cells = int.from_bytes(h[:4], 'big'), 0, []
    for x in range(3):
        for y in range(5):
            if (bits >> k) & 1:
                for xx in sorted({x, 4 - x}):
                    cells.append(f'<rect x="{1 + 2 * xx}" y="{1 + 2 * y}" width="2" height="2"/>')
            k += 1
    return (f'<span class="av" style="width:{size}px;height:{size}px"><svg viewBox="0 0 12 12" shape-rendering="crispEdges">'
            f'<rect width="12" height="12" fill="#f0f0f0"/><g fill="{col}">{"".join(cells)}</g></svg></span>')

LANG = {'Python': '#3572A5', 'Jupyter Notebook': '#DA5B0B', 'R': '#198CE7', 'HTML': '#e34c26', 'CSS': '#663399'}   # GitHub Linguist
BLUE, ORANGE, PURPLE = '#006edb', '#eb670f', '#894ceb'      # GitHub chart colours, validated as a set
INK, INK2, GRID, BASE = '#1f2328', '#59636e', '#d1d9e0b3', '#d1d9e0'

def ldot(lang):
    return f'<span><span class="dot" style="background:{LANG[lang]}"></span>{lang}</span>'

def fmt(v):
    return f'{v:,}'

# ------------------------------------------------------------------ charts (placeholder numbers)
def bar_end(x0, x1, y, h, r=4):
    """Horizontal bar from baseline x0 to x1: square at the baseline, 4px rounded data end."""
    r = min(r, (x1 - x0) / 2, h / 2)
    return (f'M{x0:.1f},{y:.1f} H{x1 - r:.1f} Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f} V{y + h - r:.1f} '
            f'Q{x1:.1f},{y + h:.1f} {x1 - r:.1f},{y + h:.1f} H{x0:.1f} Z')

def col_end(x, w, y0, y1, r=4):
    """Vertical column from baseline y0 up to y1: square at the baseline, 4px rounded top."""
    r = min(r, (y0 - y1) / 2, w / 2)
    return (f'M{x:.1f},{y0:.1f} V{y1 + r:.1f} Q{x:.1f},{y1:.1f} {x + r:.1f},{y1:.1f} H{x + w - r:.1f} '
            f'Q{x + w:.1f},{y1:.1f} {x + w:.1f},{y1 + r:.1f} V{y0:.1f} Z')

def featured_chart():
    W, H, L, RM, T, B = 820, 330, 48, 200, 14, 34
    pw, ph, ymax = W - L - RM, H - T - B, 1500
    series = [('Delivery and driving', BLUE, [820, 860, 900, 940, 990, 1010, 1060, 1100, 1120, 1180, 1210, 1240]),
              ('Care work', ORANGE, [610, 640, 630, 660, 700, 690, 720, 760, 780, 800, 830, 850]),
              ('Office and admin', PURPLE, [480, 470, 450, 460, 430, 420, 410, 400, 380, 370, 360, 340])]
    x = lambda i: L + i * pw / 11
    y = lambda v: T + ph - v / ymax * ph
    s = []
    for v in (0, 500, 1000, 1500):
        s.append(f'<line x1="{L}" x2="{L + pw}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{BASE if v == 0 else GRID}" stroke-width="1"/>')
        s.append(f'<text x="{L - 10}" y="{y(v) + 4:.1f}" text-anchor="end" class="tk">{fmt(v)}</text>')
    for i, lab in ((0, 'Week 1'), (3, '4'), (7, '8'), (11, '12')):
        s.append(f'<text x="{x(i):.1f}" y="{H - 10}" text-anchor="{"start" if i == 0 else "middle"}" class="tk">{lab}</text>')
    for name, c, vals in series:
        pts = ' '.join(f'{x(i):.1f},{y(v):.1f}' for i, v in enumerate(vals))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    for name, c, vals in series:      # end dots with a 2px surface ring, then the direct label
        ex, ey = x(11), y(vals[-1])
        s.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4" fill="{c}" stroke="#fff" stroke-width="2"/>')
        s.append(f'<text x="{ex + 12:.1f}" y="{ey + 4:.1f}" class="lb">{name}<tspan class="lv" dx="6">{fmt(vals[-1])}</tspan></text>')
    return (f'<svg viewBox="0 0 {W} {H}" width="100%" style="font-family:var(--font)"><style>.tk{{font-size:12px;fill:{INK2}}}'
            f'.lb{{font-size:12px;font-weight:600;fill:{INK}}}.lv{{font-weight:400;fill:{INK2}}}</style>{"".join(s)}</svg>')

TW, TH = 408, 122      # thumbnail plot size

def th_hbars():
    vals = [7.6, 4.2, 2.3, 1.5, 1.1]
    s, x0, bh, gap = [], 2, 16, 8
    for i, v in enumerate(vals):
        yy = 6 + i * (bh + gap)
        s.append(f'<path d="{bar_end(x0, x0 + v / 8 * (TW - 10), yy, bh)}" fill="{BLUE}"/>')
    s.append(f'<line x1="{x0}" x2="{x0}" y1="0" y2="{TH}" stroke="{BASE}"/>')
    return s

def th_dumbbell():
    rows = [(0.22, 0.61), (0.35, 0.72), (0.48, 0.40), (0.30, 0.83), (0.58, 0.66)]
    s = []
    for i, (a, b2) in enumerate(rows):
        yy = 14 + i * 23
        s.append(f'<line x1="0" x2="{TW}" y1="{yy}" y2="{yy}" stroke="{GRID}"/>')
        s.append(f'<line x1="{a * TW:.1f}" x2="{b2 * TW:.1f}" y1="{yy}" y2="{yy}" stroke="{INK2}" stroke-width="1.5"/>')
        s.append(f'<circle cx="{a * TW:.1f}" cy="{yy}" r="5" fill="{ORANGE}" stroke="#fff" stroke-width="2"/>')
        s.append(f'<circle cx="{b2 * TW:.1f}" cy="{yy}" r="5" fill="{BLUE}" stroke="#fff" stroke-width="2"/>')
    return s

def th_hist():
    vals = [3, 9, 14, 11, 7, 5, 3, 2, 1, 1]
    s, n = [], len(vals)
    w = (TW - (n - 1) * 2) / n
    for i, v in enumerate(vals):
        xx = i * (w + 2)
        s.append(f'<path d="{col_end(xx, w, TH - 1, TH - 1 - v / 15 * (TH - 6))}" fill="{BLUE}"/>')
    s.append(f'<line x1="0" x2="{TW}" y1="{TH - 0.5}" y2="{TH - 0.5}" stroke="{BASE}"/>')
    return s

def th_heat():
    ramp = ['#ddf4ff', '#b6e3ff', '#54aeff', '#0969da', '#033d8b']     # GitHub blue scale, light to dark
    s, cw, ch = [], (TW - 23 * 2) / 24, (TH - 6 * 2) / 7
    for d in range(7):
        for hr in range(24):
            k = (d * 7 + hr * 13 + d * hr) % 11
            lvl = 0 if hr < 8 or hr > 21 else (1 + k % 4 if d < 5 and 9 <= hr <= 17 else k % 3)
            if d >= 5 and lvl > 1: lvl -= 1
            s.append(f'<rect x="{hr * (cw + 2):.1f}" y="{d * (ch + 2):.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="2" fill="{ramp[lvl]}"/>')
    return s

def th_cols():
    vals = [118, 104, 96, 91, 74, 22, 15]
    s, n, w = [], 7, 22
    step = (TW - 20) / n
    for i, v in enumerate(vals):
        xx = 10 + i * step + (step - w) / 2
        s.append(f'<path d="{col_end(xx, w, TH - 1, TH - 1 - v / 125 * (TH - 6))}" fill="{BLUE}"/>')
    s.append(f'<line x1="0" x2="{TW}" y1="{TH - 0.5}" y2="{TH - 0.5}" stroke="{BASE}"/>')
    return s

def th_diverging():
    cols = ['#eb670f', '#ffc49b', '#d1d9e0', '#80ccff', '#006edb']     # unsure ... sure, grey midpoint
    rows = [[30, 30, 20, 15, 5], [20, 30, 20, 20, 10], [10, 20, 25, 30, 15], [5, 15, 20, 35, 25]]
    s, bh = [], 18
    mid = TW / 2
    for i, r in enumerate(rows):
        yy = 8 + i * 29
        left = mid - (r[0] + r[1] + r[2] / 2) / 100 * TW * 0.9
        xx = left
        for j, v in enumerate(r):
            w = v / 100 * TW * 0.9
            s.append(f'<rect x="{xx + 1:.1f}" y="{yy}" width="{max(w - 2, 0):.1f}" height="{bh}" rx="{4 if j in (0, 4) else 0}" fill="{cols[j]}"/>')
            xx += w
    s.append(f'<line x1="{mid}" x2="{mid}" y1="0" y2="{TH}" stroke="{INK2}" stroke-width="1"/>')
    return s

def thumb(parts):
    return f'<svg viewBox="0 0 {TW} {TH}" preserveAspectRatio="none">{"".join(parts)}</svg>'

# ------------------------------------------------------------------ Data
def data_page():
    cards = [
        (th_hbars, 'A weekday in hours', 'How twenty first-years split a teaching day: sleep, study, paid work, travel.', 'Python', 'Year 1 survey team', '1 Dec'),
        (th_dumbbell, 'Words next to “care” in the news', 'The nearest words in 1990 and in 2020, from a word-embedding model.', 'R', 'Seminar group', '26 Nov'),
        (th_hist, 'How far students travel to campus', 'Minutes from home to the Social Sciences building.', 'Python', 'Year 1 survey team', '24 Nov'),
        (th_heat, 'One week of a time-use diary', 'One volunteer’s week, hour by hour, shaded by minutes of study.', 'Python', 'Class notes, week 7', '19 Nov'),
        (th_cols, 'Job ads by day of the week', 'When the tracked sites post new ads. Mondays are busiest.', 'Python', 'Year 1 data team', '14 Dec'),
        (th_diverging, 'How sure are you about Python?', 'The same survey question, asked four times this term.', 'R', 'Year 1 survey team', '10 Dec'),
    ]
    gal = ''.join(f'''<div class="Box gcard"><div class="th">{thumb(f())}</div><div class="bd"><a>{t}</a><p>{d}</p>
<div class="meta">{ldot(lang)}<span>{oc('person')}{who}</span><span>Updated {when}</span></div></div></div>''' for f, t, d, lang, who, when in cards)
    sets = [
        ('tracker-snapshot-2026-12.csv', 'CSV', 'Weekly job-ad counts by type of work, October to December', '1.8 MB', '5 Dec 2026'),
        ('first-cohort-survey.csv', 'CSV', 'Answers from twenty students, with names removed', '46 KB', '1 Dec 2026'),
        ('news-embeddings-care.parquet', 'Parquet', 'Nearest words to “care”, 1990 and 2020', '3.4 MB', '26 Nov 2026'),
        ('time-use-diary-sample.csv', 'CSV', 'One volunteer’s week in ten-minute slots', '12 KB', '19 Nov 2026'),
    ]
    rows = ''.join(f'''<div class="arow">{oc('table')}<div><a class="nm">{n}</a><span class="Label">{k}</span><span class="d">{d}</span></div>
<span class="sz">{sz}</span><span class="dt">{when}</span><a class="btn sm">{oc('book')}Data note</a></div>''' for n, k, d, sz, when in sets)
    tabs = unav([('graph', 'Charts', 6), ('table', 'Datasets', 4), ('code', 'Notebooks', 5)],
                f'<span class="input" style="width:260px">{oc("search")}Search charts</span><a class="btn">{oc("plus")}Add a chart</a>')
    inner = bar('data') + hero(f'{R}/nav/hdr-data.png', 'Data',
        'Charts and datasets made by students. Each chart links to the notebook that drew it.', 'Data') + f'''
<main class="ghm">{tabs}
<div class="featc"><div class="Box chartbox"><div class="Box-header"><span>Job ads collected each week, by type of work</span><span class="Label">Placeholder data</span></div>
<div class="cb">{featured_chart()}</div>
<div class="src">Source: placeholder numbers for this concept image. The real chart will read the scraper’s weekly counts.</div></div>
<div class="txt"><div class="top"><span class="Label success">Updated weekly</span><span class="Label">Dashboard</span></div>
<h3>Platform tracker</h3>
<div class="meta" style="font-size:14px"><span>{oc('person')}Year 1 data team</span><span>{oc('clock')}Updated Mon 14 Dec</span>{ldot('Python')}</div>
<p>The job-ads scraper runs every Monday. This chart counts the new ads it found each week, split by the kind of work.</p>
<div class="topics"><span class="topic">job-ads</span><span class="topic">scraping</span><span class="topic">time-series</span></div>
<div class="acts"><a class="btn primary">{oc('code')}Open the notebook</a><a class="btn">{oc('table')}Get the data</a></div>
<div class="made"><b>Made by</b><div class="agrid">{identicon('amara-o', 32)}{identicon('dev-p', 32)}{identicon('chloe-w', 32)}</div>
<div class="note">Notebook last run Mon 14 Dec, 07:00 · <code style="font-size:12px">tracker_weekly.ipynb</code></div></div></div></div>
<h2 class="sh">All charts</h2><p class="sd">Every chart here comes with its notebook and data. All charts on this page use placeholder data.</p>
<div class="gal">{gal}</div>
<h2 class="sh">Datasets</h2><p class="sd">Snapshots you can download. Each has a data note: what was collected, when, and what was left out.</p>
<div class="Box"><div class="Box-header"><span class="st on">{oc('table')}4 datasets</span>
<span class="end"><a class="btn invisible">Licence {caret()}</a><a class="btn invisible">{oc('sort-desc')}Newest {caret()}</a></span></div>{rows}</div>
</main>''' + FOOT
    page('gh-data.html', 'Data · SSDS Lab', inner)

# ------------------------------------------------------------------ People
def contrib():
    """GitHub-style contribution graph for the whole lab, 53 weeks to Thu 17 Dec 2026. Placeholder counts;
    nothing before 12 Oct 2026 because the lab opened then."""
    end = dt.date(2026, 12, 17)
    last_sun = end - dt.timedelta(days=(end.weekday() + 1) % 7)
    first_sun = last_sun - dt.timedelta(weeks=52)
    green = ['#eff2f5', '#aceebb', '#4ac26b', '#2da44e', '#116329']
    LBL, TOP, P = 30, 18, 13
    s, total, prev_month, last_lab = [], 0, None, -9
    seed = 7
    for c in range(53):
        sun = first_sun + dt.timedelta(weeks=c)
        if sun.month != prev_month:
            if c - last_lab >= 3 and c < 51:
                s.append(f'<text x="{LBL + c * P}" y="11" class="cl">{sun.strftime("%b")}</text>'); last_lab = c
            prev_month = sun.month
        for r in range(7):
            d = sun + dt.timedelta(days=r)
            if d > end: continue
            n = 0
            if d >= dt.date(2026, 10, 12):
                seed = (seed * 1103515245 + 12345) % 2 ** 31
                u = seed / 2 ** 31
                n = int(u * 9) if 1 <= r <= 5 else int(u * 3)
            total += n
            lvl = 0 if n == 0 else 1 if n <= 2 else 2 if n <= 4 else 3 if n <= 6 else 4
            s.append(f'<rect x="{LBL + c * P}" y="{TOP + r * P}" width="10" height="10" rx="2" fill="{green[lvl]}" stroke="#1f23280d"/>')
    for r, t in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')):
        s.append(f'<text x="0" y="{TOP + r * P + 9}" class="cl">{t}</text>')
    W, H = LBL + 53 * P, TOP + 7 * P
    svg = (f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="font-family:var(--font)"><style>.cl{{font-size:12px;fill:{INK}}}</style>'
           f'{"".join(s)}</svg>')
    return svg, total, green

PEOPLE = [
    ('Amara O.', 'amara-o', 'Year 1', 'Wrote the notes for the job-ads scraper. Draws the weekly tracker chart.', '4 posts · 3 charts'),
    ('Ben L.', 'ben-l', 'Year 1', 'Building floor 2 of Decipher Tower: loops and lists.', '2 posts · 1 game'),
    ('Chloe W.', 'chloe-w', 'Year 1', 'Ran the first-cohort survey with four classmates.', '3 posts · 2 charts'),
    ('Dev P.', 'dev-p', 'Year 1', 'Keeps the cleaning pipeline tidy. Likes regular expressions.', '1 post · 12 code changes'),
    ('Elif K.', 'elif-k', 'Staff · Course lead', 'Reviews changes to the site every Friday.', '6 posts · 2 talks'),
    ('Finn R.', 'finn-r', 'Year 1', 'Kept a week-long time-use diary for the class.', '2 posts · 1 chart'),
    ('Hana T.', 'hana-t', 'Staff · Seminar tutor', 'Runs the Thursday study group.', '3 posts · 4 talks'),
]
STAFF = [('Elif K.', 'Course lead'), ('Hana T.', 'Seminar tutor'), ('Jonah M.', 'Personal tutor'), ('Marta S.', 'Teaching fellow'), ('Omar H.', 'Data steward'), ('Priya N.', 'Technician')]

def people_page():
    svg, total, green = contrib()
    kinds = [('code', 'Code changes', round(total * .62)), ('note', 'Posts', round(total * .17)), ('graph', 'Charts', round(total * .12))]
    kinds.append(('megaphone', 'Talks and events', total - sum(k[2] for k in kinds)))
    brk = ''.join(f'<div class="srow">{oc(i)}<b>{n}</b><span class="r" style="font-size:14px;color:var(--fg)">{fmt(v)}</span></div>' for i, n, v in kinds)
    rows = ''.join(f'''<div class="prow">{identicon(h, 48)}<div><span class="nm">{n}</span><span class="hd">{h}</span><span class="Label" style="margin-left:8px">{role}</span>
<p>{bio}</p><div class="meta"><span>{oc('stack')}{out}</span><span>{oc('calendar')}Joined {'Sep' if role.startswith('Staff') else 'Oct'} 2026</span></div></div><a class="btn sm">Follow</a></div>''' for n, h, role, bio, out in PEOPLE)
    staff = ''.join(f'<div class="srow">{identicon(n.lower().replace(" ", "-").replace(".", ""), 20)}<b>{n}</b><span class="r">{r}</span></div>' for n, r in STAFF)
    agrid = ''.join(identicon(f'student-{i}', 32) for i in range(20))
    tabs = unav([('people', 'Everyone', 26), ('person', 'Students', 20), ('organization', 'Staff', 6)],
                f'<span class="input" style="width:260px">{oc("search")}Find a person</span><a class="btn">{oc("person")}Edit your profile</a>')
    inner = bar('people') + hero(f'{R}/nav/hdr-people2.png', 'People',
        'Students and staff who build the city. Each profile lists what that person has added.', 'People') + f'''
<main class="ghm">{tabs}
<div class="split"><div>
<div class="calh">{fmt(total)} contributions in the last year<span class="Label">Placeholder data</span></div>
<div class="Box cal" style="display:flex;gap:40px;align-items:flex-start"><div>{svg}
<div class="calf"><span>The lab opened in October 2026. Posts, charts, code and talks all count.</span>
<span class="lg"><span>Less</span>{''.join(f'<i style="background:{c}"></i>' for c in green)}<span>More</span></span></div></div>
<div style="flex:1;padding-top:12px"><div style="font-weight:600">What was added</div>{brk}</div></div>
<h2 class="sh">Students and staff</h2><p class="sd">Students choose what goes on their profile. Names and photos are optional.</p>
<div class="Box"><div class="Box-header"><span class="st on">{oc('people')}26 people</span>
<span class="end"><a class="btn invisible">Year {caret()}</a><a class="btn invisible">Role {caret()}</a></span></div>{rows}
<div class="Box-footer"><a>Show all 26 people</a></div></div>
</div>
<aside class="side"><div class="sec"><h2>About this page</h2><p class="about">Everyone on the course can have a profile. It lists their posts, charts, code and talks.</p>
<div class="li">{oc('people')}<b>20</b> students in Year 1</div><div class="li">{oc('organization')}<b>6</b> staff</div></div>
<div class="sec"><h2>Students <span class="Counter">20</span></h2><div class="agrid">{agrid}</div></div>
<div class="sec"><h2>Staff <span class="Counter">6</span></h2>{staff}</div>
<div class="sec"><h2>Most used topics</h2><div class="topics" style="margin:0"><span class="topic">python</span><span class="topic">scraping</span><span class="topic">surveys</span><span class="topic">time-use</span><span class="topic">games</span><span class="topic">word-embeddings</span></div></div>
<div class="Box joinbox"><h3>Make your profile</h3><p>Add a photo if you like, a line about yourself, and pick what is public.</p><a class="btn primary">{oc('person')}Make your profile</a></div>
</aside></div>
</main>''' + FOOT
    page('gh-people.html', 'People · SSDS Lab', inner)

# ------------------------------------------------------------------ Machine room
def machine_page():
    files = [
        ('d', 'datasets', 'Add December tracker snapshot with its data note', '2 weeks ago'),
        ('d', 'games', 'Decipher Tower: floor 1 puzzles', '2 days ago'),
        ('d', 'pipelines', 'Clean tracker pages into tidy tables', 'last week'),
        ('d', 'scrapers', 'Job-ads scraper: one request every 5 seconds', 'last week'),
        ('d', 'site', 'Events page: add past talks', 'yesterday'),
        ('d', 'toolkit', 'Set-up guide for Windows and Mac', 'last month'),
        ('f', 'CONTRIBUTING.md', 'How to add your work', 'last month'),
        ('f', 'LICENSE', 'MIT licence', 'last month'),
        ('f', 'README.md', 'Explain what each folder holds', '2 days ago'),
        ('f', 'requirements.txt', 'Pin pandas and requests', 'last week'),
    ]
    frows = ''.join(f'''<div class="frow">{oc('file-directory-fill', 'dir') if k == 'd' else oc('file', 'fl')}<a style="color:var(--fg)">{n}</a>
<span class="msg">{m}</span><span class="tm">{t}</span></div>''' for k, n, m, t in files)
    langs = [('Python', 58.6), ('Jupyter Notebook', 21.4), ('R', 9.2), ('HTML', 7.1), ('CSS', 3.7)]
    lbar = ''.join(f'<i style="flex:{p} 1 0;background:{LANG[n]}"></i>' for n, p in langs)
    lleg = ''.join(f'<span><span class="dot" style="background:{LANG[n]}"></span><b>{n}</b>{p}%</span>' for n, p in langs)
    contributors = ''.join(identicon(f'contrib-{i}', 32) for i in range(14))
    md = f'''<div class="md"><h1>Machine room</h1>
<p>The code and data behind SSDS Lab. Students write most of it. A member of staff reviews every change before it goes on the site.</p>
<h2>What is in each folder</h2>
<table><tr><th>Folder</th><th>What it holds</th><th>Looked after by</th></tr>
<tr><td><code>scrapers/</code></td><td>Programs that collect public web pages, one per source. Each one says what it is allowed to collect.</td><td>Year 1 data team</td></tr>
<tr><td><code>pipelines/</code></td><td>Steps that turn raw pages into tidy tables.</td><td>Year 1 data team</td></tr>
<tr><td><code>datasets/</code></td><td>Snapshots you can download, each with a data note.</td><td>Staff</td></tr>
<tr><td><code>games/</code></td><td>The code games, such as Decipher Tower.</td><td>Game team</td></tr>
<tr><td><code>site/</code></td><td>This website.</td><td>Everyone</td></tr></table>
<h2>Add your work</h2>
<ol><li>Read <code>CONTRIBUTING.md</code>.</li><li>Pick an open task, or open a new one.</li><li>Send a pull request. A tutor reviews it within a week.</li></ol>
<pre>pip install -r requirements.txt</pre></div>'''
    tabs = unav([('code', 'Code', None), ('issue-opened', 'Open tasks', 7), ('git-pull-request', 'In review', 2), ('book', 'Guides', 4)])
    inner = bar('hatch') + hero(f'{R}/nav/hdr-machine.png', 'Machine room',
        'The code and data that run the city. Read it, run it, or add to it.', 'Machine room') + f'''
<main class="ghm">{tabs}
<div class="repohd">{oc('repo')}<span class="own">ssds-lab /</span><span class="nm">machine-room</span><span class="Label">Public</span>
<span class="end"><a class="btn sm">{oc('eye')}Watch<span class="Counter">12</span></a><a class="btn sm">{oc('repo-forked')}Fork<span class="Counter">4</span></a><a class="btn sm">{oc('star')}Star<span class="Counter">31</span></a></span></div>
<div class="split"><div>
<div class="ftools"><a class="btn">{oc('git-branch')}main {caret()}</a><span class="cnt">{oc('git-branch')}<b>3</b> branches</span><span class="cnt">{oc('tag')}<b>2</b> tags</span>
<span class="input">{oc('search')}Go to file</span><a class="btn primary">{oc('code')}Code {caret()}</a></div>
<div class="Box"><div class="fhead">{identicon('amara-o', 20)}<b>amara-o</b><span class="msg">Add week 12 tracker counts</span>
<span class="end"><span>a3f9c21 · 3 hours ago</span><span style="display:inline-flex;gap:6px;align-items:center">{oc('history')}<b>128</b> commits</span></span></div>{frows}</div>
<div class="Box readme"><div class="Box-header"><span class="tb on">{oc('book')}README</span><span class="tb">{oc('code-of-conduct')}Code of conduct</span><span class="tb">{oc('law')}MIT licence</span></div>{md}</div>
</div>
<aside class="side"><div class="sec"><h2>About</h2><p class="about">The code and data behind SSDS Lab: scrapers, pipelines, datasets and the games.</p>
<a class="lk">{oc('link')}Open on GitHub</a>
<div class="topics" style="margin:12px 0 4px"><span class="topic">python</span><span class="topic">scraping</span><span class="topic">research-ethics</span><span class="topic">open-data</span></div>
<div class="li">{oc('book')}Readme</div><div class="li">{oc('law')}MIT licence</div><div class="li">{oc('code-of-conduct')}Code of conduct</div><div class="li">{oc('pulse')}Activity</div>
<div class="li">{oc('star')}<b>31</b> stars</div><div class="li">{oc('eye')}<b>12</b> watching</div><div class="li">{oc('repo-forked')}<b>4</b> forks</div></div>
<div class="sec"><h2>Releases <span class="Counter">2</span></h2><div class="li" style="color:var(--fg)">{oc('tag', '')}<b>Term 1 build</b><span class="Label success">Latest</span></div>
<div class="note" style="margin-left:24px;margin-top:2px">11 Dec 2026</div></div>
<div class="sec"><h2>Contributors <span class="Counter">23</span></h2><div class="agrid">{contributors}</div><div class="note"><a style="color:var(--link)">+ 9 contributors</a></div></div>
<div class="sec"><h2>Languages</h2><div class="lbar">{lbar}</div><div class="lleg">{lleg}</div><div class="note">Placeholder figures.</div></div>
</aside></div>
</main>''' + FOOT
    page('gh-machine.html', 'Machine room · SSDS Lab', inner)

if __name__ == '__main__':
    data_page(); people_page(); machine_page()
