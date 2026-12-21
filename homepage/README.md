# The homepage: the painted city

The homepage is a picture of one city block, raised above a much larger night city. Each building on the block is
a section of the site. Lift the block (the lever at the bottom right) and the machine room appears underneath.

The pictures are rendered in [Blender 4.5](https://www.blender.org/download/) from Python scripts: nothing is
painted by hand, so every building can be changed in code. HTML signs ("plates") and cards are laid over the
pictures in the browser. The section pages reuse the same scene for their header pictures.

![The machine room](../concepts/home-machine-room.jpg)

## Buildings and sections

| Section | Building | Where |
|---|---|---|
| Games | arcade with a big PLAY screen and an ARCADE sign | front left |
| People | capsule flats with a tall ROOMS sign (27 m) | front middle |
| Data | a glowing bar chart over the alley, a data hub behind it | the alley |
| Next game | a fenced empty lot with a glowing "?" (no plate) | middle |
| Machine room | the freight lift gate, sign B2 | the square |
| Events | a stage with the big screen TALKS EVERY THURSDAY | back right |
| Blogs | a kiosk and a poster wall, sign WRITE IT UP | right |

**The machine room** is under the block. When the block is lifted 11 m on four hydraulic columns, the room is cut
open at the front. From left to right: Scrapers (cables coming in through the left wall, six cabinets) → Pipelines
(three tanks, four coloured pipes on the floor) → Datasets (three rows of cabinets, one light colour per row) →
Toolkit (two workbenches, terminals, a robot arm, a tool wall). The lift shaft runs from the room up into the block.

Every word on a sign is an invented, ordinary English word. See [DESIGN.md](../DESIGN.md) for the rules.

## Files

| File | What it does |
|---|---|
| `city.py` | Builds the whole scene (block, buildings, city around it, camera), writes where each sign sits, and renders |
| `room.py` | The machine room; `city.py` reads it in the `under` view only |
| `ckit.py`, `kit.py` | Materials and small props (neon, glass, wet road, windows, screens, cars, people, wires); shared modelling helpers |
| `paint.py` | The painted look: palette, colour remap, fog, and the post-processing (brush smoothing, bloom, glow, grain, grade) |
| `paint/NN_*.py` | Detail modules that `paint.py` runs in name order (table below) |
| `render.sh` | The usual way to render (sets `STYLE=paint` and keeps the output short) |
| `rot/` | Renders and packs the 21 pictures of the turning city |
| `ui/cyber.css` | Style of the plates, cards and lever over the city |
| `ui/anchors-*-paint.json` | Where each sign sits in the picture, in CSS pixels of a 1440 × 900 frame |
| `nav/` | The six section pages (Events, Blogs, Index, Data, People, Machine room) |
| `proto/` | The homepage for computers (`index.html`) and phones (`m.html`), and the scripts and styles of all pages |
| `renders/` | The rendered pictures the site uses |
| `imgtools.py` | Picture size and PNG → JPEG, for the build scripts |

| Detail module | What it adds |
|---|---|
| `05_deck.py` | The block's new skin: window grids, light-box signs, light trails on the street, the amber chart |
| `10_skyline.py` | The city around the block: towers, setbacks and spires, roof tanks and aerials |
| `20_roads.py` | Raised expressways with light trails and road signs (invented place names) |
| `30_street.py` | Poles and wires, traffic lights, light boxes, street stalls, a building site, people with umbrellas |
| `40_facades.py` | Balconies, air-conditioners, pipes, fire escapes, curtains, washing, small signs |
| `60_room.py` | Machine room details (`under` only): pipes, steam, work lights, floor markings, a forklift, workers |

## Rendering

Install Blender 4.5. If `blender` is not on your PATH, set `BLENDER` to the program inside Blender.app, for example
`export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender`. Then, in this folder:

```bash
./render.sh home 960 600 24 tests/home.png      # quick look, about 10-30 s
./render.sh under 960 600 24 tests/under.png    # the machine room view
./render.sh top 960 600 16 tests/top.png        # a plan from straight above, to check the layout
```

The site's pictures are rendered at full quality (about 5 minutes each on a recent Mac):

```bash
./render.sh home 2880 1800 160 renders/home-paint.png
./render.sh under 2880 1800 160 renders/under-paint.png
```

Settings go in front of the command as environment variables:

- **camera:** `AZ` (degrees; positive moves the camera to the right), `EL` (degrees down), `DIST` (metres),
  `LENS` (mm), `TGT` (the point it looks at, `x,y,z`);
- **scene:** `MODS=05,10` runs only those detail modules, `MODS=none` runs none; `LIFT` (how far the block is
  raised, 11 m under); `EXPO` (exposure); `SAVE=1` also saves the `.blend` file;
- **look:** `KUWA SHARP SAT CONTRAST BRIGHT BLOOM HALATION GRAIN VIG FOG FOGGLOW PHAZE` and a few more. Their
  defaults are in `paint.py`, where each one is read with `os.environ.get`.

Write test pictures to `tests/` (it is not committed). Look at your render, compare, change, repeat.

**Every render rewrites `ui/anchors-home-paint.json`** (or `-under-`), the sign positions for the view you just
rendered. After rendering with another camera or another picture size, put the file back:

```bash
git checkout homepage/ui/
```

If you move a building on purpose, keep the new file and also update the copies at the top of
`proto/build_proto.py` (`A` for the city, `U` for the machine room).

The scene's coordinates: the block spans x −12…40 and y −3…30, with its deck at z 0; the street far below is at
z −78. The default home camera sits at about (14, −34, 36), looking toward +y, 34° down; the machine-room camera
at about (8, −57, 28), 24° down.

### Section page headers and the phone pictures

The header pictures are the same scene seen from other cameras:

```bash
AZ=0 EL=18 TGT=19,22,5.5 DIST=44 LENS=32 ./render.sh home 2880 840 128 renders/nav/hdr-events.png
AZ=0 EL=13 TGT=29,10,4.0 DIST=30 LENS=32 ./render.sh home 2880 840 128 renders/nav/hdr-blogs.png
AZ=0 EL=10 TGT=-5.5,12,13 DIST=26 LENS=32 ./render.sh home 2880 840 128 renders/nav/hdr-data.png
AZ=12 EL=4 TGT=10.2,8,13 DIST=30 LENS=55 ./render.sh home 2880 840 128 renders/nav/hdr-people2.png
AZ=0 EL=22 TGT=2,13,-5 DIST=30 LENS=30 ./render.sh under 2880 840 128 renders/nav/hdr-machine.png
```

Don't move the People header further left: the Data building's SCRAPE sign gets cut in half.
The Index header is a crop of the homepage picture (`renders/home-paint.png`).

The phone homepage uses taller pictures from the default cameras. The phone shows half the width at a time and the
visitor drags sideways:

```bash
./render.sh home 1560 1688 128 renders/nav/mobile-home.png
./render.sh under 1560 1688 128 renders/nav/mobile-under.png
```

After each one, copy the anchors file it wrote to `renders/nav/anchors-mobile.json` (or
`anchors-mobile-under.json`), then run `git checkout homepage/ui/`.

### The turning city

On a computer you can drag the city to turn it, up to 30° to the left and 20° to the right. These are 21
pre-rendered pictures, one every 2.5°; the page swaps them as you drag. The phone version does not turn
(sideways dragging already moves the picture there).

```bash
python3 rot/render_rot.py 1440 900 24 renders/rot/dev        # quick test frames, about 17 s each
python3 rot/render_rot.py 2880 1800 160 renders/rot/png      # final frames, about 5 minutes each (21 frames)
python3 rot/make_frames.py renders/rot/png                   # -> renders/rot/drag/, renders/rot/full/, frames.json
```

`rot/pre.py` sends each frame's sign positions to its own JSON file instead of `ui/`, and `rot/post.py` finds the
TALKS screen in each frame so the Events card can avoid it. `renders/rot/drag/` (at most 1920 px wide) is shown
while turning, `renders/rot/full/` once it stops. The PNG frames are not committed: they are 199 MB.

## The pages

The pages are written by Python scripts, not by hand:

1. `nav/build_gh.py` writes Events, Blogs and Index; `nav/build_gh2.py` writes Data, People and Machine room.
   Both use the shared parts in `nav/build_nav.py` (top bar, painted header, crops). `nav/nav.css` styles the top
   bar and header; `nav/gh.css` the white body.
2. `proto/build_proto.py` writes the homepage, `index.html` for computers and `m.html` for phones (used when the
   window is narrower than 600 px), and copies the section pages next to them with `pages.css`, `pages-m.css`
   and `pages.js` added.
3. `python3 build_site.py` at the top of the repository runs both steps and builds the site in `docs/`.

| File in `proto/` | What it does |
|---|---|
| `home.js`, `proto.css` | The computer homepage: plates, cards, the lever, the move into a building, turning |
| `m.js`, `m.css` | The phone homepage: dragging, the bottom card, the list view, the menu |
| `info.js` | The card text, shared by both homepages |
| `pages.js`, `pages.css`, `pages-m.css` | Section pages: back to the city, links between pages, notes for pages not built yet, the phone layout (`FOCUS` sets which part of a header a phone shows) |

The generated HTML files in `nav/` and `proto/` are not committed; `docs/` has the built site. Open
`proto/index.html` after a build to see the same pages straight from the sources.

All text on the pages is placeholder: events, posts, people, numbers and charts are examples.
