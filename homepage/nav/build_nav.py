"""Concept pages behind the homepage (painted night-city theme): section pages, index, phone.
Writes HTML next to this file; nav/shot_nav.cjs screenshots them into ../renders/nav/.
All text on these pages is placeholder: titles, dates and bylines are examples, not real events or posts.
These are the first drafts (dark body, then a plain white body). The current pages are built by build_gh.py (GitHub-style body)."""
import os
H = os.path.dirname(os.path.abspath(__file__))
R = '../renders'                      # renders folder, relative to this folder

SECTIONS = [('games', 'Games'), ('data', 'Data'), ('people', 'People'), ('next', '?'), ('hatch', 'Machine room'), ('events', 'Events'), ('blogs', 'Blogs')]

def plates(on=None):
    out = []
    for k, t in SECTIONS:
        cls = 'pl' + (' q' if k == 'next' else '') + (' on' if k == on else '')
        out.append(f'<a class="{cls}">{t}</a>')
    return '<div class="plates">' + ''.join(out) + '</div>'

def bar(on, cur=None):
    lk = ''.join(f'<a class="{c}{" cur" if t == cur else ""}">{t}</a>' for t, c in [('About', ''), ('Index', ''), ('Add to the city', 'add')])
    return f'''<div class="bar"><a class="home"><b>SSDS Lab</b><span>back to the city</span></a>{plates(on)}
<div class="links">{lk}</div></div>'''

def hero(img, title, text, crumb, h=420, pos='center'):
    return f'''<div class="hero" style="height:{h}px;background-image:url({img});background-size:1440px {h if h == 420 else 900}px;background-position:{pos}">
<div class="t"><div class="crumb">The city &nbsp;›&nbsp; <b>{crumb}</b></div><h1>{title}</h1><p>{text}</p></div><div class="lamps"></div></div>'''

FOOT = f'''<div class="foot"><div class="m">SSDS Lab<small>Social Sciences with Data Science · University of Warwick</small></div>{plates()}
<div class="add"><b>Add to the city</b>Write a post, run a talk or build a game</div></div>'''

def crop(img, x0, y0, w, box_w, box_h=None, iw=1440, ih=900):
    """CSS background for a box of width box_w showing the region starting at (x0, y0), w wide, of an iw x ih image."""
    s = box_w / w
    return f'background-image:url({img});background-size:{iw*s:.0f}px {ih*s:.0f}px;background-position:{-x0*s:.0f}px {-y0*s:.0f}px'

def page(name, body_cls, title, inner):
    html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<link rel="stylesheet" href="nav.css"></head><body class="{body_cls}">{inner}</body></html>'''
    open(os.path.join(H, name), 'w').write(html)
    print('wrote', name)

# ------------------------------------------------------------------ Events (dark and light bodies, same content)
def events(cls):
    cards = [
        ('21', 'Jan', 'Study group', 'Regression in Python, week&nbsp;2', 'Thu 21 Jan · 17:00', 'Bring a laptop. We work through the week 2 exercises together.'),
        ('28', 'Jan', 'Round table', 'Alumni round table: first jobs in data', 'Thu 28 Jan · 17:00', 'Three graduates on what the work looks like day to day.'),
        ('04', 'Feb', 'Game night', 'Decipher Tower and drinks', 'Thu 4 Feb · 18:30', 'Play the first floors of the code game. Teams of three.'),
        ('11', 'Feb', 'Seminar', 'Measuring culture with word embeddings', 'Thu 11 Feb · 17:00', 'A staff seminar, open to all years. Notebook on this page afterwards.'),
    ]
    past = [
        ('3 Dec', 'How we built the platform tracker', ['Slides', 'Code']),
        ('26 Nov', 'Git for social scientists', ['Slides', 'Code']),
        ('19 Nov', 'Reading a regression table out loud', ['Slides']),
        ('12 Nov', 'What is a scraper allowed to collect?', ['Slides', 'Reading list']),
        ('11 Nov', 'Welcome night for the first cohort', ['Photos']),
        ('29 Oct', 'Python set-up clinic', ['Notes']),
    ]
    c = ''.join(f'''<div class="card"><div class="date"><b>{d}</b><span>{m}</span></div><span class="kind">{k}</span><h5>{t}</h5>
<div class="when">{w}</div><p>{p}</p></div>''' for d, m, k, t, w, p in cards)
    ps = ''.join(f'''<div class="row"><span class="d">{d}</span><b>{t}</b><span class="k">{''.join(f'<a>{x}</a>' for x in ks)}</span></div>''' for d, t, ks in past)
    inner = bar('events') + hero(f'{R}/nav/hdr-events.png', 'Events',
        'Talks, seminars and game nights, run by students and staff. Each one keeps its slides and code on its page afterwards.', 'Events') + f'''
<div class="wrap">
<div class="tabs"><span class="tab on">Upcoming<span class="n">5</span></span><span class="tab">Past<span class="n">6</span></span><span class="tab">All<span class="n">11</span></span><span class="r"><a>Propose a talk</a></span></div>
<div class="feat"><div class="img" style="{crop(R + '/under-paint.png', 400, 380, 600, 620)}"></div>
<div class="txt"><span class="kind">Talk · next Thursday</span><h4>Scraping job ads without getting blocked</h4>
<div class="when">Thu 14 Jan · 17:00–18:00 · Social Sciences building</div>
<p>Two second-year students show the scraper they wrote for the platform tracker: what it collects, how often it runs, and what the ethics approval allows.</p>
<a class="btn">Add to calendar</a><a class="btn ghost">Read the abstract</a></div></div>
<h3 class="sec">This term <small>Talks every Thursday, 17:00</small></h3>
<div class="cards">{c}</div>
<h3 class="sec">Past events <small>Slides and code stay on each page</small></h3>
<div class="past">{ps}</div>
</div>''' + FOOT
    page(f'events-{cls}.html', cls, 'Events · SSDS Lab', inner)

if __name__ == '__main__':
    events('dark'); events('light')

# ------------------------------------------------------------------ Blogs (dark)
HOME, UNDER = f'{R}/home-paint.png', f'{R}/under-paint.png'
posts = [
    ('10 Dec', 'Our first scraper broke in week 3. Here is why.', 'Year 1 study group · 6 min read',
     'Rate limits, a changed page layout and a missing User-Agent. Three fixes, with the code.', crop(UNDER, 430, 420, 330, 220)),
    ('3 Dec', 'Reading a regression table out loud', 'Year 2 student · 5 min read',
     'A line-by-line walk through one table, written for people who skipped the maths.', crop(HOME, 285, 215, 175, 220)),
    ('26 Nov', 'Ethics forms are not the boring part', 'Year 2 project team · 7 min read',
     'What the approval form made us decide before we wrote a line of code.', crop(HOME, 640, 118, 185, 220)),
    ('19 Nov', 'From survey question to Python dataframe', 'Class notes, week 7 · 8 min read',
     'Turning a Qualtrics export into tidy columns, one step at a time.', crop(HOME, 1110, 410, 200, 220)),
    ('12 Nov', 'Decipher Tower, floor 1: how print() opens a door', 'Guest post: the game team · 4 min read',
     'Why the first puzzle is a single line of Python, and what the next floors teach.', crop(HOME, 105, 395, 250, 220)),
]
def blogs(cls):
  pl = ''.join(f'''<div class="post"><span class="d">{d}</span><div><h4>{t}</h4><div class="by">{b}</div><p>{p}</p></div>
<div class="thumb" style="{st}"></div></div>''' for d, t, b, p, st in posts)
  inner = bar('blogs') + hero(f'{R}/nav/hdr-blogs.png', 'Blogs',
    'Students write up what they found: the method, what went wrong, and the code.', 'Blogs') + f'''
<div class="wrap">
<div class="tabs"><span class="tab on">All</span><span class="tab">Methods</span><span class="tab">Projects</span><span class="tab">Class notes</span><span class="tab">Interviews</span>
<span class="r"><span class="search">Search the posts…</span></span></div>
<div class="feat-post"><div class="txt"><span class="kind">Project · new</span><h4>Tracking the platforms: how we chose what to collect</h4>
<div class="by">Year 1 data team · 9 min read</div>
<p>We started with a list of forty things we could scrape and ended with six. This post explains the cuts, and links to the scraper in the machine room.</p>
<a class="btn">Read the post</a><a class="btn ghost">See the scraper</a></div>
<div class="img" style="{crop(UNDER, 380, 360, 700, 560)}"></div></div>
<h3 class="sec">Latest <small>New posts every week in term</small></h3>
<div class="posts">{pl}</div>
</div>''' + FOOT
  page(f'blogs-{cls}.html', cls, 'Blogs · SSDS Lab', inner)

if __name__ == '__main__':
    blogs('dark'); blogs('light')

# ------------------------------------------------------------------ Index
rows = [
    ('games', 'Games', 'Decipher Tower, floor 1', 'Learn Python by opening doors', 'Game', '15 Dec 2026'),
    ('games', 'Games', 'Decipher Tower, NLP floor', 'Draft: how a machine reads a sentence', 'Game (draft)', '16 Dec 2026'),
    ('data', 'Data', 'Platform tracker dashboard', 'Weekly counts from the scrapers', 'Chart', '14 Dec 2026'),
    ('data', 'Data', 'First-cohort survey', 'Charts drawn by the students who ran it', 'Chart', '1 Dec 2026'),
    ('people', 'People', 'Students, staff and alumni', 'Who is in the city, and what they work on', 'Directory', '10 Dec 2026'),
    ('next', '?', 'The next game', 'Vote on what we build next', 'Poll', '12 Dec 2026'),
    ('hatch', 'Machine room', 'Scrapers: job-ads scraper', 'What it collects and how often it runs', 'Code', '9 Dec 2026'),
    ('hatch', 'Machine room', 'Pipelines: cleaning the tracker data', 'From raw pages to tidy tables', 'Code', '7 Dec 2026'),
    ('hatch', 'Machine room', 'Datasets: tracker snapshot, December', 'Download with a data note', 'Dataset', '5 Dec 2026'),
    ('hatch', 'Machine room', 'Toolkit: Python set-up guide', 'Install once, use for three years', 'Guide', '29 Oct 2026'),
    ('events', 'Events', 'Scraping job ads without getting blocked', 'Talk, Thursday 14 January', 'Talk', '14 Jan 2027'),
    ('events', 'Events', 'Alumni round table: first jobs in data', 'Round table, Thursday 28 January', 'Round table', '28 Jan 2027'),
    ('blogs', 'Blogs', 'Our first scraper broke in week 3', 'Year 1 study group', 'Post', '10 Dec 2026'),
    ('blogs', 'Blogs', 'Reading a regression table out loud', 'Year 2 student', 'Post', '3 Dec 2026'),
]
def plate_html(k, t): return f'<span class="pl{" q" if k == "next" else ""}">{t}</span>'
rs = ''.join(f'''<div class="irow">{plate_html(k, s)}<b>{t}<small>{sub}</small></b><span class="ty">{ty}</span><span class="dt">{dt}</span><span class="go">→</span></div>'''
             for k, s, t, sub, ty, dt in rows)
filt = '<span class="pl on">All</span>' + ''.join(plate_html(k, t) for k, t in SECTIONS)
def index(cls):
  inner = bar(None, 'Index') + hero(HOME, 'Index', 'Everything in the city on one page. Search it, or pick a section.', 'Index', h=330, pos='0 -470px') + f'''
<div class="wrap">
<div class="tools"><span class="search" style="width:380px">Search titles, people, code…</span>
<span style="margin-left:18px;display:flex;gap:7px">{filt}</span><span class="r">Newest first ▾</span></div>
<div class="ibox"><div class="ihead"><span>Section</span><span>Title</span><span>Type</span><span>Updated</span><span></span></div>
<div class="idx">{rs}</div></div>
</div>''' + FOOT
  page(f'index-{cls}.html', cls, 'Index · SSDS Lab', inner)

if __name__ == '__main__':
    index('dark'); index('light')
