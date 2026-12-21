# SSDS Lab

A website prototype for **Social Sciences with Data Science** at the University of Warwick, built together by
students and staff.

The homepage is a painted night city. Each building is a section of the site: the arcade is Games, the stage
is Events, the poster kiosk is Blogs, and so on. Lift the block and you find the machine room underneath, where
the code and data live. The section pages below the painted headers are plain white pages styled like GitHub.

**Live site:** https://zhuofei-code.github.io/ssds-lab-prototype/ (phones get their own version automatically).

> **Everything on the site is placeholder.** Events, posts, names, dates, numbers and charts are made-up examples.
> They show what each page is for. They are not real events, people or data.

![The homepage](concepts/home-city.jpg)

## What is here

| Folder | What it holds |
|---|---|
| [`docs/`](docs/) | The finished website that GitHub Pages serves. **Built by `build_site.py`, so don't edit it by hand.** |
| [`homepage/`](homepage/) | The painted city (a Blender scene in Python), its renders, and the scripts that write the homepage and the section pages. See [homepage/README.md](homepage/README.md). |
| [`games/decipher-tower/`](games/decipher-tower/) | Decipher Tower, a puzzle game for learning Python. Floor 1 is playable in 3D and 2D. There is also a design draft for an NLP floor. See [games/decipher-tower/README.md](games/decipher-tower/README.md). |
| [`concepts/`](concepts/) | Concept images: the chosen look, and the directions we explored and dropped. See [concepts/README.md](concepts/README.md). |
| [`build_site.py`](build_site.py) | Rebuilds `docs/` from the sources and checks every link. |
| [`DESIGN.md`](DESIGN.md) | Colours, fonts and the rules the look follows. |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to add your work, and what still needs doing. |

## Quick start

**Look at the site on your own computer.** Download or clone the repository, then double-click `docs/index.html`.
It opens in your browser without a server. Make the window narrower than 600 px to see the phone version.

**Change a page.** The pages are written by Python scripts in `homepage/nav/` and `homepage/proto/`.
Edit those scripts (or their CSS and JavaScript files), then run this at the top of the repository:

```bash
python3 build_site.py
```

It rebuilds `docs/` and checks every link. Open `docs/index.html` again to see your change. You only need Python 3.
Python's standard library is enough, unless you change one of the painted renders; see `build_site.py` for that case.

**Change the game.** You need [Node.js](https://nodejs.org/) for this:

```bash
npm install
npm run game:3d
python3 build_site.py
```

**Change the city itself.** You need [Blender 4.5](https://www.blender.org/download/). A quick, low-quality render takes
about half a minute:

```bash
cd homepage
BLENDER=/path/to/Blender ./render.sh home 960 600 24 tests/look.png
```

[homepage/README.md](homepage/README.md) explains the rest.

## Status

This is a prototype. Some parts are not built yet: the Games page, the "?" page (vote on the next game), About,
Add to the city, blog post pages, and most links inside the pages. Clicking one of them shows a short note instead
of opening a page. [CONTRIBUTING.md](CONTRIBUTING.md) lists the open tasks.

We have tested the site in Chromium only. We have not tried it in Safari, Firefox or on real phones yet.

## Credits

- Icons: [GitHub Octicons](https://github.com/primer/octicons), MIT licence, © GitHub, Inc. (copied into
  `homepage/nav/octicons.json`; the calendar, plus and check-circle icons are our own).
- 3D in the game: [three.js](https://threejs.org/), MIT licence (its licence text is inside the built game file).
- Game font: [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), SIL Open Font License 1.1 (embedded in the game files).
- Python in the browser: [Pyodide](https://pyodide.org/), Mozilla Public License 2.0, loaded from the jsDelivr CDN while you play.
- The city's fonts, DIN Condensed and Avenir Next, come with macOS and iOS. They are not included here. Other systems show
  a plain sans-serif.

The repository has no licence yet.
