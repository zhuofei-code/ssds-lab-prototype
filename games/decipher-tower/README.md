# Decipher Tower

A puzzle game for learning Python by reading it. Each floor of the tower is written in a "language" you don't
know yet. You work out what it means from examples, check your guesses, then use it to open the door to the next
floor. Floor 1 is built. Floor 2 (comparing things: `True` and `False`) is not.

Play it on the site: https://zhuofei-code.github.io/ssds-lab-prototype/games/decipher-tower.html
(the 2D version is at `games/decipher-tower-2d.html` on the same site).

## Floor 1: the Hall of First Words

- **Five tablets** each show a few lines of Python. Before you read what the code did, you type what you think it
  will print. For example, tablet 3 shows `x = "moon"` and `print(x)`; tablet 4 shows the same with `print("x")`.
- **The notebook** collects every sign you have seen. On its check page you match five signs (`print( )`, text in
  quotes, numbers, names, `=`) with five small pictures. All five must be right before the signs count as confirmed.
- **The speaking stone** runs any Python you write, in the browser, and explains errors in plain words
  (for example a curly quote, or a name that was never given a value).
- **The lamp** next to tablet 2 lights up when the stone hears `lamp = "on"`.
- **The door** reads `print(door)`. It opens when that prints `sun`, so the answer is `door = "sun"`.
  Spelling and case matter: `"Sun"` does not open it.

Progress is saved in the browser (`ssds.decipher3d.floor1` for 3D, `ssds.decipher.floor1` for 2D). ↺ in the top
bar starts again.

## Two versions

| | 3D (`3d/`) | 2D (`2d/`) |
|---|---|---|
| What you see | A white and lavender tower on terraces, seen from high above; a small character walks to each thing you click | One painted front view of the hall; you click the things in it |
| Built file | `dist/decipher-tower-3d.html` (about 1.5 MB) | `dist/decipher-tower-2d.html` (about 0.5 MB) |
| Made with | three.js; the scene is built in Blender and exported as `3d/build/floor1.glb` | Four Blender renders (`2d/out/`) with clickable spots |

Both versions have the same puzzles and almost the same text (a few lines about where things stand differ). The website links to the 3D version. A computer without
WebGL gets a simple 2D list of the objects instead, and the game can still be finished.

Each built file works offline, except the speaking stone: Python ([Pyodide](https://pyodide.org/), about 10 MB) is
downloaded from the jsDelivr CDN the first time. Without internet the stone says so and offers to try again;
everything else still works.

## Controls (3D)

- **Computer:** click the ground to walk. Click a tablet, the stone, the lamp or the door: the character walks
  there, a panel opens and the camera moves in. Drag to turn the view, scroll to zoom, ⌖ to recentre, Esc to close
  the panel.
- **Keyboard only:** Tab moves through the eight objects, Enter walks there. In the stone's editor, ⌘+Enter
  (Ctrl+Enter on Windows) runs the code.
- **Phone:** tap to walk, tap an object to open its panel at the bottom; drag with one finger to turn, pinch to zoom.

## Build

Run these at the top of the repository. You need Node.js for the 3D game, Python 3 for the 2D one.

```bash
npm install            # once: esbuild, three.js, the JetBrains Mono font, Playwright
npm run game:3d        # -> games/decipher-tower/dist/decipher-tower-3d.html
npm run game:2d        # -> games/decipher-tower/dist/decipher-tower-2d.html
python3 build_site.py  # copies both into docs/games/
```

The same sources always give the same file.

**Changing the 3D scene** (terraces, tablets, door) needs [Blender 4.5](https://www.blender.org/download/). Run in `3d/`:

```bash
blender -b --factory-startup --python-exit-code 1 -P scene/build.py -- export   # writes build/floor1.glb
node scene/check_glb.cjs build/floor1.glb       # checks the file against CONTRACT.md
node scene/load_three.mjs build/floor1.glb      # checks that three.js can load it
```

`scene/build.py -- preview` renders still images to `3d/shots/` instead. Read [3d/CONTRACT.md](3d/CONTRACT.md)
before changing object names: the game finds the tablets, the stone, the door and the walkable floor by name.
[3d/STYLE.md](3d/STYLE.md) is the art brief.

**Changing the 2D pictures:** `blender -b --factory-startup -P main.py -- final` in `2d/`, then `npm run game:2d`.

## Test

The playtests open the built game in a headless browser and play floor 1 to the end. They need internet (for Python).

```bash
npx playwright install chromium   # once
npm run test:3d                   # 106 checks, about 2–3 minutes; screenshots in 3d/shots/
npm run test:2d                   # plays the 2D version; screenshots in 2d/shots/
```

## Files

```
3d/web/            the game: game.js (rules, text, panels), main.js, page.html, style.css,
                   world3d/ (three.js scene, camera, character, walking), world-stub.js (the no-WebGL version)
3d/web/build.cjs   bundles everything into one HTML file
3d/scene/          Blender script that builds the 3D floor (build.py, lib.py, toon.py) and two checks
3d/build/          floor1.glb (the exported scene) and floor1-points.json
3d/test/           playtest.cjs, walkcheck.cjs
2d/game/           the 2D game: game.js, page.html, style.css
2d/main.py ...     Blender scripts for the four 2D renders; pack.py builds the HTML file
dist/              the two built games
nlp-floor1.md      design draft for an NLP version (not built)
```

## Not tested yet

- Safari, Firefox, and real iPhones, iPads and Android phones. Only Chromium has been tried, with simulated touch.
  The 3D version needs Safari 16.4 or later; older Safari should fall back to the 2D list (not tried either).
- Speed on real graphics cards: the test machine draws with the CPU, so it only shows that the game runs.
- Screen readers.
- Dragging signs in the notebook with a finger. Tapping a sign and then a picture works.

## Known small problems

- In the close-up of the door, the two shaded walls each show a very faint vertical dotted line.
- The far clouds still look a little angular when zoomed in.
- On a phone held upright, the number markers of tablets 1 and 2 sit very close together (they don't overlap).
- The writing on the door's plaque is smaller than on the tablets, but readable.
