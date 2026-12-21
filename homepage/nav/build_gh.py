"""Current concept pages (12-17): painted header + top bar as before, white body built from GitHub's light theme and Primer parts
(UnderlineNav with counters, Box, Label, topic tags, green primary button, Octicons, issue-list and repo-list rows, plain footer).
Writes gh-events.html, gh-blogs.html, gh-index.html next to this file; shot_nav.cjs screenshots them.
All text is placeholder: titles, dates, places and bylines are examples, not real events or posts."""
import os, json
from build_nav import bar, hero, crop, R, HOME, UNDER, posts as NAV_POSTS
H = os.path.dirname(os.path.abspath(__file__))
OCT = json.load(open(os.path.join(H, 'octicons.json')))

def oc(name, cls=''):
    return f'<svg class="oct {cls}" viewBox="0 0 16 16" aria-hidden="true">{OCT[name]}</svg>'

def caret():
    return oc('triangle-down')

FOOT = '''<footer class="ghf"><span class="mk">SSDS Lab</span><span>Social Sciences with Data Science · University of Warwick</span>
<nav><a>About</a><a>Index</a><a>Games</a><a>Data</a><a>People</a><a>Machine room</a><a>Events</a><a>Blogs</a><a>Add to the city</a><a>Accessibility</a></nav></footer>'''

def page(name, title, inner):
    html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<link rel="stylesheet" href="nav.css"><link rel="stylesheet" href="gh.css"></head><body class="gh">{inner}</body></html>'''
    open(os.path.join(H, name), 'w').write(html)
    print('wrote', name)

def unav(items, end=''):
    out = []
    for i, (icon, text, n) in enumerate(items):
        cnt = f'<span class="Counter">{n}</span>' if n is not None else ''
        out.append(f'<a class="it{" on" if i == 0 else ""}">{oc(icon)}{text}{cnt}</a>')
    return f'<nav class="unav">{"".join(out)}<div class="end">{end}</div></nav>'

# ------------------------------------------------------------------ Events
def events():
    cards = [
        ('Regression in Python, week&nbsp;2', 'Study group', 'Bring a laptop. We work through the week 2 exercises together.', 'Thu 21 Jan, 17:00', 'Social Sciences building'),
        ('Alumni round table: first jobs in data', 'Round table', 'Three graduates on what the work looks like day to day.', 'Thu 28 Jan, 17:00', 'Social Sciences building'),
        ('Decipher Tower and drinks', 'Game night', 'Play the first floors of the code game. Teams of three.', 'Thu 4 Feb, 18:30', 'Student union'),
        ('Measuring culture with word embeddings', 'Seminar', 'A staff seminar, open to all years. The notebook goes on this page afterwards.', 'Thu 11 Feb, 17:00', 'Social Sciences building'),
    ]
    pins = ''.join(f'''<div class="Box pin"><div class="ph">{oc('calendar')}<a>{t}</a><span class="Label">{k}</span></div><p>{d}</p>
<div class="meta"><span>{oc('clock')}{w}</span><span>{oc('location')}{loc}</span></div></div>''' for t, k, d, w, loc in cards)
    past = [
        ('How we built the platform tracker', 'Talk', '3 Dec 2026', [('file', 'Slides'), ('code', 'Code')]),
        ('Git for social scientists', 'Workshop', '26 Nov 2026', [('file', 'Slides'), ('code', 'Code')]),
        ('Reading a regression table out loud', 'Study group', '19 Nov 2026', [('file', 'Slides')]),
        ('What is a scraper allowed to collect?', 'Seminar', '12 Nov 2026', [('file', 'Slides'), ('book', 'Reading list')]),
        ('Welcome night for the first cohort', 'Social', '11 Nov 2026', [('file', 'Photos')]),
        ('Python set-up clinic', 'Workshop', '29 Oct 2026', [('note', 'Notes')]),
    ]
    rows = ''.join(f'''<div class="Box-row ir">{oc('check-circle', 'done')}<div><span class="t">{t}</span><span class="Label">{k}</span>
<div class="m">Held on {d} · Social Sciences building</div></div><div class="r">{''.join(f'<a>{oc(i)}{x}</a>' for i, x in ks)}</div></div>''' for t, k, d, ks in past)
    tabs = unav([('clock', 'Upcoming', 5), ('history', 'Past', 6), ('list-unordered', 'All', 11)],
                f'<span class="input" style="width:260px">{oc("search")}Search events</span><a class="btn">{oc("plus")}Propose a talk</a>')
    inner = bar('events') + hero(f'{R}/nav/hdr-events.png', 'Events',
        'Talks, seminars and game nights, run by students and staff. Each one keeps its slides and code on its page afterwards.', 'Events') + f'''
<main class="ghm">{tabs}
<div class="Box feat2"><div class="img" style="{crop(UNDER, 400, 380, 600, 560)}"></div>
<div class="bd"><div class="top"><span class="State">{oc('megaphone')}Next talk</span><span class="muted">Thursday 14 January</span></div>
<h3>Scraping job ads without getting blocked</h3>
<div class="meta"><span>{oc('clock')}Thu 14 Jan, 17:00–18:00</span><span>{oc('location')}Social Sciences building</span><span>{oc('people')}Two second-year students</span></div>
<p>Two second-year students show the scraper they wrote for the platform tracker: what it collects, how often it runs, and what the ethics approval allows.</p>
<div class="topics"><span class="topic">scraping</span><span class="topic">python</span><span class="topic">research-ethics</span></div>
<div class="acts"><a class="btn primary">{oc('calendar')}Add to calendar</a><a class="btn">{oc('book')}Read the abstract</a></div></div></div>
<h2 class="sh">This term</h2><p class="sd">Talks every Thursday at 17:00, open to all years.</p>
<div class="pins">{pins}</div>
<h2 class="sh">Past events</h2><p class="sd">Slides and code stay on each event's page.</p>
<div class="Box"><div class="Box-header"><span class="st on">{oc('check-circle')}6 past events</span>
<span class="end"><a class="btn invisible">Term {caret()}</a><a class="btn invisible">Type {caret()}</a></span></div>{rows}</div>
</main>''' + FOOT
    page('gh-events.html', 'Events · SSDS Lab', inner)

# ------------------------------------------------------------------ Blogs
def blogs():
    cats = ['Methods', 'Methods', 'Projects', 'Class notes', 'Projects']
    tags = [['scraping', 'python'], ['regression', 'statistics'], ['research-ethics'], ['surveys', 'pandas'], ['python', 'games']]
    rows = ''
    for (d, t, b, p, st), c, tg in zip(NAV_POSTS, cats, tags):
        who, mins = b.split(' · ')
        rows += f'''<div class="rrow"><div><h3><a>{t}</a><span class="Label">{c}</span></h3><p>{p}</p>
<div class="topics" style="margin:0 0 10px">{''.join(f'<span class="topic">{x}</span>' for x in tg)}</div>
<div class="meta"><span>{oc('person')}{who}</span><span>{oc('clock')}{mins}</span><span>Posted {d} 2026</span></div></div>
<div class="thumb2" style="{st}"></div></div>'''
    tabs = unav([('note', 'All', 6), ('graph', 'Methods', 2), ('stack', 'Projects', 3), ('book', 'Class notes', 1)],
                f'<span class="input" style="width:260px">{oc("search")}Search posts</span><a class="btn">{oc("plus")}Write a post</a>')
    inner = bar('blogs') + hero(f'{R}/nav/hdr-blogs.png', 'Blogs',
        'Students write up what they found: the method, what went wrong, and the code.', 'Blogs') + f'''
<main class="ghm">{tabs}
<div class="Box feat2 rev"><div class="bd"><div class="top"><span class="Label success">New</span><span class="Label">Projects</span></div>
<h3>Tracking the platforms: how we chose what to collect</h3>
<div class="meta"><span>{oc('person')}Year 1 data team</span><span>{oc('clock')}9 min read</span><span>Posted 14 Dec 2026</span></div>
<p>We started with a list of forty things we could scrape and ended with six. This post explains the cuts, and links to the scraper in the machine room.</p>
<div class="topics"><span class="topic">platform-data</span><span class="topic">scraping</span><span class="topic">research-design</span></div>
<div class="acts"><a class="btn primary">{oc('book')}Read the post</a><a class="btn">{oc('stack')}See the scraper</a></div></div>
<div class="img" style="{crop(UNDER, 380, 360, 700, 560)}"></div></div>
<h2 class="sh">Latest</h2><p class="sd">New posts every week in term.</p>
<div class="rlist">{rows}</div>
</main>''' + FOOT
    page('gh-blogs.html', 'Blogs · SSDS Lab', inner)

# ------------------------------------------------------------------ Index
def index():
    SEC = {'games': ('play', 'Games'), 'data': ('graph', 'Data'), 'people': ('people', 'People'), 'next': ('light-bulb', 'Next game'),
           'hatch': ('stack', 'Machine room'), 'events': ('megaphone', 'Events'), 'blogs': ('note', 'Blogs')}
    items = [   # newest first, as the sort button says
        ('games', 'Decipher Tower, NLP floor', 'How a machine reads a sentence', 'Game, draft', '16 Dec 2026'),
        ('games', 'Decipher Tower, floor 1', 'Learn Python by opening doors', 'Game', '15 Dec 2026'),
        ('events', 'Scraping job ads without getting blocked', 'Thursday 14 January, 17:00', 'Talk', '15 Dec 2026'),
        ('data', 'Platform tracker dashboard', 'Weekly counts from the scrapers', 'Chart', '14 Dec 2026'),
        ('next', 'The next game', 'Vote on what we build next', 'Poll', '12 Dec 2026'),
        ('events', 'Alumni round table: first jobs in data', 'Thursday 28 January, 17:00', 'Round table', '11 Dec 2026'),
        ('people', 'Students, staff and alumni', 'Who is in the city, and what they work on', 'Directory', '10 Dec 2026'),
        ('blogs', 'Our first scraper broke in week 3', 'Year 1 study group', 'Post', '10 Dec 2026'),
        ('hatch', 'Scrapers: job-ads scraper', 'What it collects and how often it runs', 'Code', '9 Dec 2026'),
        ('hatch', 'Pipelines: cleaning the tracker data', 'From raw pages to tidy tables', 'Code', '7 Dec 2026'),
        ('hatch', 'Datasets: tracker snapshot, December', 'Download with a data note', 'Dataset', '5 Dec 2026'),
        ('blogs', 'Reading a regression table out loud', 'Year 2 student', 'Post', '3 Dec 2026'),
        ('data', 'First-cohort survey', 'Charts drawn by the students who ran it', 'Chart', '1 Dec 2026'),
        ('hatch', 'Toolkit: Python set-up guide', 'Install once, use for three years', 'Guide', '29 Oct 2026'),
    ]
    count = {k: sum(1 for it in items if it[0] == k) for k in SEC}
    head = f'<span class="st on">All <span class="Counter">{len(items)}</span></span>' + ''.join(
        f'<span class="st">{SEC[k][1]} <span class="Counter">{count[k]}</span></span>' for k in ['games', 'data', 'people', 'next', 'hatch', 'events', 'blogs'])
    rows = ''.join(f'''<div class="Box-row ir">{oc(SEC[k][0])}<div><span class="t">{t}</span><span class="Label">{SEC[k][1]}</span>
<div class="m">{ty} · {sub} · updated {dt}</div></div><div class="r"></div></div>''' for k, t, sub, ty, dt in items)
    inner = bar(None, 'Index') + hero(HOME, 'Index', 'Everything in the city on one page. Search it, or pick a section.', 'Index', h=330, pos='0 -470px') + f'''
<main class="ghm"><div class="tools2"><span class="input">{oc('search')}Search titles, people, code</span>
<a class="btn">{oc('tag')}Type {caret()}</a><a class="btn primary">{oc('plus')}Add to the city</a></div>
<div class="Box"><div class="Box-header">{head}<span class="end"><a class="btn invisible">{oc('sort-desc')}Newest {caret()}</a></span></div>{rows}</div>
</main>''' + FOOT
    page('gh-index.html', 'Index · SSDS Lab', inner)

if __name__ == '__main__':
    events(); blogs(); index()
