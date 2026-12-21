# Design rules

The site has two layers, and each has its own rules:

1. **The painted city**: the homepage, and the header picture at the top of every section page.
2. **The white pages** below the headers: they look and work like GitHub.

The aim is a site that doesn't look like a template. The city carries the character; everything you click and read
is plain and familiar.

## 1. The painted city

**The look:** a hand-painted night city, like the painted backgrounds of classic animated films: deep blue and
violet towers, warm window lights, a teal-green haze, red light trails on the roads, film grain. It is rendered in
3D and then post-processed to look painted (see [homepage/README.md](homepage/README.md)).

**Borrow the feeling, never the content.** Do not use any film's or game's characters, vehicles, logos, titles or
title lettering, famous buildings or landmarks, or any real brand. Every sign is an invented, ordinary English word:
site words (DATA, ROOMS, WRITE IT UP, SCRAPE TRACK SHARE) or shop words (NOODLES, 24H, HOTEL, TAXI). No text in other
writing systems on the signs.

**Palette** (the `PAL` table in `homepage/paint.py`):

| Use | Colours |
|---|---|
| Lights | amber `#FFB54A`, pale `#FFE7BE`, warm white `#FFF1DA`, sodium `#FF9A2E` |
| Accents | signal red `#FF3A24`, rose `#FF7A9A`, teal `#3FE0B8`, acid green `#9BEA4F`, violet `#8A5CFF` |
| Walls | blue, violet and slate, such as `#2C3FA0`, `#4A3AA6`, `#1F5C8C`, `#3A4C86` |
| Sky | `#070B1C` at the top to `#1D2C3F` low down; fog `#7F90C4` |

Don't use cyan with magenta (that was an earlier neon look), and don't let a cream or yellow cast spread over the
whole picture.

**Signs and cards over the city** (`homepage/ui/cyber.css`, the `body.paint` style): dark navy panels (`#0E1336`)
with grain, warm white text (`#FFF1DA`), signal red (`#FF3A24`) for the active sign and for links. Signs, titles and
buttons use **DIN Condensed** in capitals; running text uses **Avenir Next**. Both fonts come with macOS and iOS;
other systems fall back to a plain sans-serif (choosing open fonts with the same feel is an open task).

**Keep the signs readable:** don't put very bright or busy things right behind a sign's position, and don't move
buildings without updating the sign positions (see the anchors note in [homepage/README.md](homepage/README.md)).

## 2. The white pages

Below the painted header, every section page follows **GitHub's light theme and its design system, Primer**.
Buttons, tabs, lists, labels and icons are done the GitHub way, so they look familiar and plain. Don't invent
new button or card styles; if GitHub has a part for it, copy how GitHub does it.

**Colours** (read from github.com's CSS in December 2026, set in `homepage/nav/gh.css`):

| Use | Colour |
|---|---|
| Page background | white `#ffffff`. **Never cream, beige or off-white.** |
| Grey blocks (table headers, secondary buttons) | `#f6f8fa` |
| Borders | `#d1d9e0` |
| Text / secondary text | `#1f2328` / `#59636e` |
| Links | `#0969da` |
| Main button | green `#1f883d` |
| Selected tab underline | `#fd8c73` |
| Topic labels | text `#0969da` on `#ddf4ff` |
| Red text / red button | `#d1242f` / `#cf222e` |

**Sizes:** buttons 32 px high, corners 6 px.

**Parts:** tabs = GitHub's underline tabs (icon + count); upcoming items = pinned-repository cards; lists of past
events, the Index, and posts = issue and repository lists (grey header, thin lines between rows); the footer = one
line of small grey links.

**Fonts:** the body uses the system font stack (`-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans",
Helvetica, Arial, sans-serif`). The top bar and the painted header keep DIN Condensed and Avenir Next.

**Icons:** [GitHub Octicons](https://github.com/primer/octicons) (MIT licence), stored in
`homepage/nav/octicons.json`. Three are our own: calendar, plus, check-circle.

**Charts:** lines in GitHub's own chart colours (blue, orange, purple), languages in GitHub's language colours,
contributions in GitHub's five greens. Every chart with made-up numbers says **Placeholder data** on it.

**Avatars:** generated 5 × 5 squares, like GitHub's default avatars. No photos of real people without their consent.

Don't use orange with grey-blue as the main colour scheme anywhere on the site.

## Writing on the site

- English, short and plain: say what a thing is and what you can do there.
- Placeholder text must look like an example and, where it could be mistaken for real (numbers, charts, names),
  say so.
- Made-up names only. Don't use the names of real students or staff unless they have agreed.
