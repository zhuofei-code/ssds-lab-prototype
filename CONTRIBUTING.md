# Contributing

SSDS Lab is built by the students and staff of the course. You can add a page, a chart, a game floor, a building
in the city, or fix something that is broken.

## How to send a change

1. **Fork** the repository on GitHub (or make a branch, if you have write access).
2. **Change the sources**, not the website: pages are written by the scripts in `homepage/nav/` and
   `homepage/proto/`, the games live in `games/`, the city in `homepage/`.
3. **Rebuild and look:**
   ```bash
   python3 build_site.py
   ```
   It must end without any `PROBLEM` lines. Open `docs/index.html` in your browser and check your change, on a
   narrow window too (the phone version).
4. **Commit the sources and `docs/` together**, so the live site matches the code. Don't edit files in `docs/` by
   hand: the next build overwrites them.
5. **Open a pull request.** Say what you changed and why, and add a screenshot if it changes how something looks.
   Someone with write access to the repository reviews it and merges it.

The live site updates about a minute after a change is merged into `main`.

## Rules

- **English only**, in the code, the comments and on the site.
- **Placeholder text is labelled.** Until real content replaces them, events, posts, people and numbers are examples;
  charts with made-up numbers say **Placeholder data**.
- **No real names or photos without consent.** Use invented names in examples.
- **No copyrighted pictures or brands.** No screenshots from films or games, no logos, no real brand names, no
  characters or landmarks from other works, in the site or in the repository. Take inspiration from a look; build
  everything yourself.
- **Follow [DESIGN.md](DESIGN.md):** white GitHub-style pages, the city's own palette, no cream or beige backgrounds.
- **Keep the pages working when opened as files** (double-clicking `docs/index.html`, with no server).
- **Keep the site light.** The build turns renders into JPEG; think twice before adding big files.
- **Don't commit** `.blend` files, test renders, `node_modules/` or the generated HTML in `homepage/nav/` and
  `homepage/proto/` (`.gitignore` already leaves them out).
- **If you change a game,** rebuild it and run its playtest (see [games/decipher-tower/README.md](games/decipher-tower/README.md)).
- **If you render the city,** put the sign positions back afterwards (`git checkout homepage/ui/`), unless you moved
  a building on purpose (see [homepage/README.md](homepage/README.md)).

## What still needs doing

Pages and links that are not built yet (clicking them shows a short note):

- the **Games** page, which would list the games;
- the **"?" page**: vote on what game to build next;
- **About** and **Add to the city** (how to contribute, for visitors);
- **blog post** pages and **event** pages, and the tabs and most links inside the section pages.

Content:

- real events, posts, charts, datasets and profiles to replace the placeholders.

Games:

- Decipher Tower **floor 2** (comparing things: `True` and `False`);
- the **NLP version**, floor 1, from the draft in [games/decipher-tower/nlp-floor1.md](games/decipher-tower/nlp-floor1.md).

Testing and fixes:

- try the site in **Safari, Firefox and on real phones** (so far only Chromium has been used);
- pick **open fonts** with the feel of DIN Condensed and Avenir Next, for systems without them;
- when the window is not 16:10, the homepage shows dark bars at the top and bottom or at the sides;
- while the city turns, the fade between two pictures shows a brief double image;
- the phone version does not turn (sideways dragging already moves the picture);
- the People picture in the phone list view is a little dark;
- the icons are copied from GitHub's pages; for a real site, use the `@primer/octicons` npm package with its licence.
