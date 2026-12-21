# 05_deck.py: the block's own buildings and edge lights in the painted style (STYLE=paint only).
# Swaps the old neon-version window skins for painted facades and turns the continuous LED edge lines into dotted lamps.
DECK_SKINS = {
    'Back block skin':   pfacade('deck back',   '#3B3A94', .46, (.8, 1.05), (.22, .3), 3.6, ('#FFD9A0', '#FFF1D0', '#FFC070', '#FFE7BE'), '#3A7F8E', 0, 5, 11.),
    'Back block 2 skin': pfacade('deck back 2', '#2B4892', .42, (.7, 1.0), (.24, .3), 3.6, ('#FFE6B0', '#FFFFFF', '#FFD38A', '#BFD8FF'), '#3A7F8E', 0, 6, 12.),
    'Back row skin':     pfacade('deck back row', '#4C3C8E', .40, (2.2, 1.0), (.05, .34), 3.8, ('#FFB870', '#FFE2B8', '#FFD08A'), '#3A7F8E', 0, 0, 13.),
    'Back right skin':   pfacade('deck back right', '#33498A', .40, (.8, 1.2), (.22, .3), 3.6, ('#FFD9A0', '#FF8F8F', '#FFF1D0'), '#3A7F8E', 0, 4, 14.),
}
for o in bpy.data.objects:
    if o.type == 'MESH':
        for i, m in enumerate(o.data.materials):
            if m and m.name in DECK_SKINS: o.data.materials[i] = DECK_SKINS[m.name]

# one row of lamps along the front of the deck (the orange fascia, wider spacing); the white rail dashes go
DOTS = {'Deck LED': pribbon('#FFB54A', 7, 1.4, .4), 'Stage edge LED': pribbon('#FFB54A', 6, 1.2, .45)}
for o in bpy.data.objects:
    for k, m in DOTS.items():
        if o.name.startswith(k) and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(m)
    if o.name.startswith('Rail LED'): o.hide_render = True

# long-exposure light trails along the street on the block: red tail lights going left, warm head lights coming right.
# Four lanes, each a thin core that fades in and out at its ends inside a broad soft glow sleeve; lanes wobble a little.
group('Trails')
rt = random.Random(4242)
for (y0, z0, c, s_, ln) in [(.85, .62, '#FF2A1A', 10, (-11.6, 39.6)), (1.6, .72, '#FF4A22', 8, (-11.6, 30.0)),
                            (3.6, .6, '#FFF1DA', 6, (-8.0, 39.6)), (4.3, .7, '#FFD9A0', 5, (6.0, 39.6))]:
    x0, x1 = ln
    y0 += rt.uniform(-.12, .12)
    z0 += LIFT                                         # LIFT is 0 at home, 11 when the block is lifted
    nk = 7; pts = []
    for i in range(nk):
        t = i/(nk - 1)
        pts.append((x0 + (x1 - x0)*t, y0 + (rt.uniform(-.07, .07) if 0 < i < nk - 1 else 0), z0 + (rt.uniform(-.03, .03) if 0 < i < nk - 1 else 0)))
    soft_trail('Street trail', pts, c, .06, s_, .16, 1.2 if c in ('#FF2A1A', '#FF4A22') else .8, .15, 'X', 8)

# no parked cars: in this version the street is long-exposure light
CAR_PARTS = {'Car', 'Car body', 'Car cabin', 'Car wheel', 'Car tail', 'Car head', 'Car underglow'}
for o in list(bpy.data.objects):
    if o.name.split('.')[0] in CAR_PARTS: bpy.data.objects.remove(o, do_unlink=True)

# signs become 1980s light boxes: one flat colour, lit from inside, bold letters (no LED screens, no scan lines)
def shade(c, k):
    r, g, b = lin(c); return '#%02X%02X%02X' % tuple(int(255*min(1, max(0, (v*k)))**(1/2.2)) for v in (r, g, b))
def lightbox(c, s=2.2):
    return pgrad(shade(c, .7), c, s, 'Z')
INK = psolid('#1B1622', .0, .5)
AMB3 = pneon('#FFB54A', 2.6)
SWAP = {
    'Arcade screen': lightbox('#E23A22', 2.4), 'Arcade PLAY': pneon('#FFF4DA', 8),
    'Stage screen': lightbox('#127A5E', 2.0), 'Stage screen text': pneon('#FFF4DA', 8), 'Stage screen sub': pneon('#FFB54A', 8),
    'Back screen': lightbox('#F2A93A', 2.2), 'Back screen text': INK,
    'Back screen 2': lightbox('#F2F2EE', 1.5), 'Back screen 2 text': pneon('#E02A1A', 1.1),     # deep red letters read on the white box
    'Arcade blade back': lightbox('#F6C445', 2.2), 'Arcade ARCADE': INK, 'Arcade blade tube': pneon('#FFE7BE', 5),
    'Capsule banner': lightbox('#F2F2EE', 1.6), 'Capsule banner text': pneon('#E02A1A', 1.2), 'Capsule banner tube': pneon('#FFE7BE', 4),
    # the floating chart over the data hub: amber light-box bars, red line, warm-white points (no mint / rose hologram)
    'Chart bar': lightbox('#FFB54A', 1.4), 'Chart bar edge': pneon('#FFE7BE', 2), 'Chart line': pneon('#FF3A24', 5), 'Chart point': pneon('#FFF1DA', 6),
    # leftover teal / rose tubes of the neon version -> quiet amber
    'Arcade roof tube': AMB3, 'Arcade awning LED': AMB3, 'Data hub band': AMB3, 'Lamp ring': AMB3, 'Capsule LED trim': AMB3,
    'Vending top': AMB3, 'Lectern LED': AMB3,
    'Back right strip': pdots('#FFB54A', 2.5, .6, .3, 'Z'),
    'Holo projector eye': pneon('#FF3A24', 3),
}
HIDE = {'Chart grid', 'Chart label', 'Capsule corner strip', 'Lift sign sub', 'Arcade sub'}
for o in bpy.data.objects:
    k = o.name.split('.')[0]
    if k in HIDE: o.hide_render = True; continue
    if k in SWAP and o.type in ('MESH', 'FONT', 'CURVE'):
        o.data.materials.clear(); o.data.materials.append(SWAP[k])

# capsule shells in lighter painted colours (blue-grey, lilac, slate) instead of dark metal
SHELLS = [psolid(c, 0, .7) for c in ('#5A6A8C', '#6C7A99', '#4E5F80', '#7A6E96', '#557489', '#8A8098')]
rs = random.Random(77)
for o in bpy.data.objects:
    if o.name.split('.')[0] == 'Capsule' and o.type == 'MESH':
        o.data.materials.clear(); o.data.materials.append(rs.choice(SHELLS))

# people standing in the trail lanes step onto the pavement (they read as people standing in traffic)
for o in bpy.data.objects:
    if o.type == 'EMPTY' and o.name.split('.')[0] == 'Person' and o.parent is None:
        x, y, z = o.location
        if -12 < x < 40 and .6 < y < 4.5 and abs(z - LIFT) < .6:
            o.location.y = -1.1 if y < 2.5 else 6.1

# umbrellas: opaque painted canopies in dark hues (the clear film read as ghost discs), at most three lit shafts
UMB = [psolid(c, 0, .35) for c in ('#1E2A5A', '#A8302A', '#2E5C5A', '#3A2E6A')]
SHAFT_OFF = psolid('#2A2A33', .3, .5); SHAFT_ON = [pneon(c, 3) for c in ('#FF3A24', '#FFB54A', '#FFE7BE')]
ru = random.Random(9)
umbs = sorted([o for o in bpy.data.objects if o.name.split('.')[0] == 'Umbrella' and o.type == 'MESH'], key=lambda o: o.name)
for o in umbs:
    o.data.materials.clear(); o.data.materials.append(ru.choice(UMB)); o.scale = tuple(v*.85 for v in o.scale)
shafts = sorted([o for o in bpy.data.objects if o.name.split('.')[0] == 'Umbrella shaft' and o.type in ('MESH', 'CURVE')], key=lambda o: o.name)
for i, o in enumerate(shafts):
    o.data.materials.clear(); o.data.materials.append(SHAFT_ON[i] if i < 3 else SHAFT_OFF)

# street steam on the trail lanes read as grey smudges: drop the two manholes in the lanes (keep the one at the back)
for o in bpy.data.objects:
    if o.name.split('.')[0] in ('Steam', 'Manhole'):
        x, y = o.location.x, o.location.y
        if any(hypot(x - px, y - py) < 1.5 for (px, py) in ((-5.6, 3.2), (31.0, 3.0))): o.hide_render = True

# the bulb string from the stage to the kiosk hangs over the TALKS screen: its bulbs float on the screen, so it goes
# (new objects have no evaluated matrix_world yet: use location + the local bounding-box centre)
try:
    A_ = Vector((SX0 - .6, SY0 + 1.0)); B_ = Vector((KX0 + .6, KY1 - .4)); AB = B_ - A_
    for o in bpy.data.objects:
        if o.name.split('.')[0] not in ('Bulb', 'Light string wire'): continue
        p = Vector((o.location.x + sum(c_[0] for c_ in o.bound_box)/8, o.location.y + sum(c_[1] for c_ in o.bound_box)/8))
        t = (p - A_).dot(AB)/max(AB.length_squared, 1e-6)
        if .02 < t < .98 and (A_ + AB*t - p).length < .45: o.hide_render = True
except NameError:
    pass
