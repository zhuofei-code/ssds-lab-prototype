#!/usr/bin/env python3
"""Build the website in docs/ from the sources in homepage/ and games/. GitHub Pages serves docs/ as
https://zhuofei-code.github.io/ssds-lab-prototype/

    python3 build_site.py

Only Python 3 is needed, unless one of the painted renders in homepage/renders/ has changed since the last build:
turning a new render into JPEG needs macOS (sips, built in) or Pillow (pip install pillow).

What it does:
1. runs the page builders: homepage/nav/build_gh.py and build_gh2.py (the six section pages), then
   homepage/proto/build_proto.py (the homepage for computers and phones; it also copies the section pages next to it);
2. copies the pages, their CSS and JS, the shared CSS and both Decipher Tower games into docs/, flattening the paths;
3. turns the nine painted renders from PNG into JPEG (about 1 MB each instead of 4-10 MB); a render whose PNG has not
   changed keeps the JPEG from the last build (docs/renders/sources.json remembers which PNG each JPEG came from);
4. copies the turning city's frames (homepage/renders/rot/, already JPEG);
5. adds <meta name="robots" content="noindex"> to every page (the content is placeholder) and an empty .nojekyll;
6. checks every local link with exact letter case (GitHub Pages is case-sensitive, macOS and Windows are not).

The same sources always give the same docs/, so docs/ only changes where a source changed.
Commit docs/ together with the source change.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
HP = os.path.join(ROOT, 'homepage')
PROTO = os.path.join(HP, 'proto')
DOCS = os.path.join(ROOT, 'docs')
sys.path.insert(0, HP)
from imgtools import to_jpeg  # noqa: E402

GAMES = {  # built single-file games (see games/decipher-tower/README.md) -> where they go on the site
    'games/decipher-tower/dist/decipher-tower-3d.html': 'games/decipher-tower.html',
    'games/decipher-tower/dist/decipher-tower-2d.html': 'games/decipher-tower-2d.html',
}
IMAGES = ['home-paint', 'under-paint'] + ['nav/' + n for n in (
    'hdr-events', 'hdr-blogs', 'hdr-data', 'hdr-people2', 'hdr-machine', 'mobile-home', 'mobile-under')]
JPEG_QUALITY = 85
NOINDEX = '<meta name="robots" content="noindex">'
ROT = json.load(open(os.path.join(HP, 'renders', 'rot', 'frames.json')))     # the turning city's frames


def run_builders():
    for script in ('nav/build_gh.py', 'nav/build_gh2.py', 'proto/build_proto.py'):
        path = os.path.join(HP, script)
        r = subprocess.run([sys.executable, path], cwd=os.path.dirname(path), capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'{script} failed:\n{r.stdout}{r.stderr}')


def sha1(path):
    return hashlib.sha1(open(path, 'rb').read()).hexdigest()


def copy(src, rel):
    dst = os.path.join(DOCS, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def build():
    # keep last build's JPEGs aside, so unchanged renders need no conversion
    manifest_path = os.path.join(DOCS, 'renders', 'sources.json')
    old = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}
    stash = tempfile.mkdtemp()
    for n in IMAGES:
        p = os.path.join(DOCS, 'renders', n + '.jpg')
        if os.path.exists(p):
            os.makedirs(os.path.dirname(os.path.join(stash, n)), exist_ok=True)
            shutil.copy2(p, os.path.join(stash, n + '.jpg'))

    if os.path.isdir(DOCS):
        shutil.rmtree(DOCS)
    os.makedirs(DOCS)
    root_files = []
    for name in sorted(os.listdir(PROTO)):
        if name.endswith(('.html', '.js', '.css')):
            copy(os.path.join(PROTO, name), name)
            root_files.append(name)
    for rel in ('ui/cyber.css', 'nav/nav.css', 'nav/gh.css'):
        copy(os.path.join(HP, rel), rel)

    manifest, converted = {}, []
    for n in IMAGES:
        src = os.path.join(HP, 'renders', n + '.png')
        dst = os.path.join(DOCS, 'renders', n + '.jpg')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        h = sha1(src)
        cached = os.path.join(stash, n + '.jpg')
        if old.get(n) == h and os.path.exists(cached):
            shutil.copy2(cached, dst)
        else:
            to_jpeg(src, dst, JPEG_QUALITY)
            converted.append(n)
        manifest[n] = h
    with open(manifest_path, 'w') as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write('\n')
    shutil.rmtree(stash)

    for d in ('drag', 'full'):
        for i in range(ROT['n']):
            copy(os.path.join(HP, 'renders', 'rot', d, f'f{i:02d}.jpg'), f'renders/rot/{d}/f{i:02d}.jpg')
    for src, dst in GAMES.items():
        copy(os.path.join(ROOT, src), dst)

    # the pages were written for homepage/proto/; on the site everything sits one level up from renders/, ui/, nav/
    subs = [('../../games/decipher-tower/dist/decipher-tower-3d.html', 'games/decipher-tower.html'),
            ('../ui/', 'ui/'), ('../nav/', 'nav/'), ('../renders/', 'renders/')]
    subs += [(f'renders/{n}.png', f'renders/{n}.jpg') for n in IMAGES]
    for name in root_files:
        p = os.path.join(DOCS, name)
        s = open(p, encoding='utf-8').read()
        for a, b in subs:
            s = s.replace(a, b)
        open(p, 'w', encoding='utf-8').write(s)

    for dirpath, _, files in os.walk(DOCS):
        for f in files:
            if f.endswith('.html'):
                p = os.path.join(dirpath, f)
                s = open(p, encoding='utf-8').read()
                if 'name="robots"' not in s:
                    s, k = re.subn(r'(<head(?:\s[^>]*)?>)', r'\1\n' + NOINDEX, s, count=1, flags=re.I)
                    assert k == 1, f'no <head> in {p}'
                open(p, 'w', encoding='utf-8').write(s)
    open(os.path.join(DOCS, '.nojekyll'), 'w').close()
    return root_files, converted


def exists_exact(path):
    """True only if every part of the path exists with exactly this letter case."""
    path = os.path.normpath(path)
    if not path.startswith(DOCS + os.sep):
        return False
    cur = DOCS
    for part in os.path.relpath(path, DOCS).split(os.sep):
        if not os.path.isdir(cur) or part not in os.listdir(cur):
            return False
        cur = os.path.join(cur, part)
    return True


ATTR = re.compile(r'''(?:src|href)\s*=\s*["']([^"']+)["']''')
CSSURL = re.compile(r'''url\(\s*["']?([^"')]+?)["']?\s*\)''')
JSSTR = re.compile(r'''["'`]([A-Za-z0-9_./-]+\.(?:html|png|jpe?g|css|js))(?:[?#][^"'`]*)?["'`]''')


def check(root_files):
    problems, n = [], 0
    for dirpath, _, files in os.walk(DOCS):
        for f in files:
            if not f.endswith(('.html', '.css', '.js')):
                continue
            p = os.path.join(dirpath, f)
            s = open(p, encoding='utf-8').read()
            rel = os.path.relpath(p, DOCS)
            if '/Users/' in s or 'C:\\Users' in s:
                problems.append(f'{rel}: contains a local path')
            refs = set(ATTR.findall(s)) | set(CSSURL.findall(s))
            if os.path.dirname(rel) == '':          # our own pages and scripts; the games are big single files
                refs |= set(JSSTR.findall(s))
            for r in refs:
                if re.match(r'^(?:[a-z]+:|//|#|%23|\$\{)', r) or '${' in r or '+' in r or r.strip() == '':
                    continue
                target = re.split(r'[?#]', r)[0]
                if not target:
                    continue
                n += 1
                if not exists_exact(os.path.join(dirpath, target)):
                    problems.append(f'{rel}: missing {r}')
    for d in ('drag', 'full'):                   # the frames are named in code, so the link scan cannot see them
        for i in range(ROT['n']):
            n += 1
            if not exists_exact(os.path.join(DOCS, 'renders', 'rot', d, f'f{i:02d}.jpg')):
                problems.append(f'missing renders/rot/{d}/f{i:02d}.jpg')
    if '"base": "renders/rot/"' not in open(os.path.join(DOCS, 'index.html'), encoding='utf-8').read():
        problems.append('index.html: the frames are not looked for in renders/rot/')
    for name in root_files:
        s = open(os.path.join(DOCS, name), encoding='utf-8').read()
        if '../' in s:
            problems.append(f'{name}: still has a ../ path')
        if re.search(r'renders/[A-Za-z0-9/_-]+\.png', s):
            problems.append(f'{name}: still points at a .png render')
    return n, problems


if __name__ == '__main__':
    run_builders()
    root_files, converted = build()
    n, problems = check(root_files)
    total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(DOCS) for f in fs)
    print(f'docs/ built: {len(root_files)} page files, {total / 1e6:.1f} MB, {n} local links checked'
          + (f'; converted {", ".join(converted)}' if converted else ''))
    for p in problems:
        print('PROBLEM', p)
    sys.exit(1 if problems else 0)
