# 10_skyline.py: the city around and below the block (STYLE=paint only).
# Packed towers in many forms (setback blocks, slabs, stepped tops, pointed tops, rounded and round towers, twins with sky bridges),
# painted skins with fine window grids (ptower: windows start and end cleanly on each face, light edges on corners and roof lines,
# up-glow from the street, far towers dissolving into teal / violet glow), roof clutter, dotted floor-line lights,
# red warning lights, vertical signs, and the street grid at the bottom with dotted car lights.
# Runs inside paint.py (helpers: ptower, boxes_mesh_uv, pneon, psolid, pribbon, pgrad, near_deck, in_front, on_road, boxes_mesh, label, ...).
group('Skyline')
GZ = -78.0                                   # street level of the city below (the 'City lights' plane)
CELL, STREET = 26.0, 6.0

TSKINS = [  # name, wall, lit share, window pitch (w, h) m, window size (share of pitch), strength, window colours, edge colour, floor band every n, band colour
    # dark masses with sparse lit floors (whole floors and clusters, not static); walls ~35% darker, the fog lifts the far ones again
    ('navy',   '#18225C', .22, (.46, .42), (.66, .44), 2.5, ('#FFE7BE', '#FFF1DA', '#FFC070', '#CFE6EE'), '#FFE7BE', 7, '#FFB54A'),
    ('violet', '#30256C', .20, (.50, .44), (.72, .40), 2.5, ('#FFE6B0', '#FFC98A', '#FFF1DA', '#FFB870'), '#FFB8A0', 0, '#FFB54A'),
    ('teal',   '#143A5A', .22, (.50, .44), (.70, .42), 2.4, ('#FFF0C8', '#CFE6EE', '#FFD08A', '#FFE7BE'), '#CFE6EE', 5, '#FFB54A'),
    ('ribbon', '#37295C', .20, (1.7, .50), (.94, .34), 2.6, ('#FFB870', '#FFE2B8', '#FFD08A'), '#FFE7BE', 0, '#FFB54A'),
    ('fine',   '#1A2266', .24, (.55, .62), (.60, .50), 2.3, ('#FFE9B5', '#FFF1DA', '#FFD38A', '#A8C8FF'), '#BFD8FF', 9, '#FFE7BE'),
    ('slate',  '#263157', .18, (.50, .50), (.60, .46), 2.5, ('#FFD9A0', '#FF8F6F', '#FFF1D0', '#FFE7BE'), '#FFE7BE', 4, '#FF3A24'),
    ('green',  '#134142', .20, (.52, .42), (.78, .36), 2.2, ('#FFE7BE', '#FF9A2E', '#CFE6EE'), '#3A5A6E', 0, '#FFB54A'),
    ('cool',   '#15305F', .22, (.34, .62), (.50, .72), 2.4, ('#CFE6FF', '#FFF1D0', '#FFD9A0'), '#CFE6EE', 0, '#FFE7BE'),
    ('dark',   '#141734', .15, (.42, .40), (.62, .45), 2.6, ('#FFC070', '#FFE7BE', '#FF9A2E'), '#8A9DD8', 0, '#FF3A24'),
]
UPC = dict(upc=('#FF9A2E', '#FF5A2A'), upc3='#FFB54A', near=(40.0, 170.0, .22), farlit=(110.0, 260.0, 2.8), fog=(50.0, 250.0, .92), glass=(.62, .12))
if UNDER:            # the under view sees the left towers from 80-110 m, right behind its card: calmer glow, fewer pale-tint windows
    UPC.update(near=(40.0, 170.0, .16), fog=(75.0, 300.0, .9), tint=(80.0, 220.0, .2, .6))
WK = .78 if UNDER else 1.0                         # the under view: the left towers sit right behind its card, so their windows glow less
SKIN_M = [ptower(n, b, lit, c, wn, s_*WK, cols, ec, .3, band, bc, seed=float(i), **UPC) for i, (n, b, lit, c, wn, s_, cols, ec, band, bc) in enumerate(TSKINS)]
# hero skins (index 9, 10): the two tall landmarks in the middle distance keep full light edges on their corners
SKIN_M.append(ptower('hero navy', '#1C2868', .26, (.46, .42), (.66, .44), 2.6, ('#FFE7BE', '#FFF1DA', '#FFC070'), '#FFE7BE', 1.0, 7, '#FFB54A', seed=21.0, **UPC))
SKIN_M.append(ptower('hero violet', '#33286E', .24, (.50, .44), (.72, .40), 2.6, ('#FFE6B0', '#FFC98A', '#FFF1DA'), '#FFC9A0', 1.0, 0, '#FFB54A', seed=22.0, **UPC))
NSK = len(TSKINS)                                 # random picks only from the ordinary skins
ROOF = psolid('#1B1F2E', .1, .7); ROOF2 = psolid('#262B40', .2, .55); CLUT = psolid('#2C3142', .3, .5); CLUT2 = psolid('#3A3550', .2, .6)
CAPM = psolid('#2A2F52', .3, .45)
RIB = [pribbon('#FF9A2E', 4, 1.0, .5), pribbon('#FFE7BE', 4.5, .8, .5), pribbon('#FFF1DA', 3.5, 1.4, .4),
       pribbon('#FF3A24', 5, .9, .45), pribbon('#FFB54A', 4.5, 1.2, .5)]     # five entries (keeps the random layout stable)
CROWN = [pneon('#FFE7BE', 3), pneon('#FFB54A', 4), pneon('#FF3A24', 4), pneon('#FFF1DA', 3)]
WARN = pneon('#FF2A1A', 30)
PADM = pribbon('#FFB54A', 7, .5, .5)
SIGN_BACK = psolid('#11131C', .2, .5)
SIGN_COLS = ['#FF3A24', '#FFB54A', '#FF3A24', '#3FE0B8', '#FFE7BE', '#FF9A2E']
WORDS = ['OPEN DATA', 'CODE CLUB', 'ARCHIVE', 'NIGHT MARKET', 'CORPUS', 'SURVEY', 'FIELDWORK', 'RAMEN', '24H', 'HOTEL',
         'PRINT', 'TAXI', 'NOODLES', 'KARAOKE', 'METRO', 'CINEMA', 'MODEL', 'LAB', 'BATHS', 'TEA']

bodies = {i: [] for i in range(len(SKIN_M))}; bseeds = {i: [] for i in range(len(SKIN_M))}
PR = {}                                       # skin -> [vs, fs, uv, fsz, sd, smooth flags] for round / rounded towers
CAPS = [([], []), ([], [])]                             # pyramid caps and spires: verts, faces
roofs, roofs2, clutter, clutter2 = [], [], [], []
ribs = {i: [] for i in range(len(RIB))}
crowns = {i: [] for i in range(len(CROWN))}
warns, pads = [], []
towers_made = []

def rrect(w, d, r, n=5):
    """rounded rectangle outline (counter-clockwise), corner radius r"""
    r = min(r, w/2 - .05, d/2 - .05); pts = []
    for sx, sy, a in ((1, 1, 0), (-1, 1, pi/2), (-1, -1, pi), (1, -1, 1.5*pi)):
        for i in range(n + 1):
            t = a + .5*pi*i/n
            pts.append((sx*(w/2 - r) + r*cos(t), sy*(d/2 - r) + r*sin(t)))
    return pts

def circle(r, n=28):
    return [(r*cos(i*tau/n), r*sin(i*tau/n)) for i in range(n)]

def octo(w, d, c):
    """rectangle with cut corners (chamfer c)"""
    return [(w/2, -d/2 + c), (w/2, d/2 - c), (w/2 - c, d/2), (-w/2 + c, d/2), (-w/2, d/2 - c), (-w/2, -d/2 + c), (-w/2 + c, -d/2), (w/2 - c, -d/2)]

def prism(skin, cx, cy, pts, z0, z1, seed, smooth=True):
    """an extruded outline with the ptower face coordinates; smooth = windows wrap round (no corner edges)"""
    A = PR.setdefault(skin, [[], [], [], [], [], []])
    vs, fs, uv, fsz, sd, sm = A
    n = len(pts); k = len(vs)
    for z in (z0, z1):
        for (px, py) in pts: vs.append((cx + px, cy + py, z))
    h = z1 - z0; BIG = 4000.0; acc = 0.0
    for i in range(n):
        j = (i + 1) % n
        a, b = pts[i], pts[j]; L = hypot(b[0] - a[0], b[1] - a[1])
        fs.append((k + i, k + j, k + n + j, k + n + i))
        if smooth:
            uv += [(BIG + acc, 0), (BIG + acc + L, 0), (BIG + acc + L, h), (BIG + acc, h)]; fsz += [(2*BIG, h)]*4
        else:
            uv += [(0, 0), (L, 0), (L, h), (0, h)]; fsz += [(L, h)]*4
        sd += [(seed, 0)]*4; sm.append(smooth); acc += L
    fs.append(tuple(k + n + i for i in range(n))); uv += [(0, 0)]*n; fsz += [(0, 0)]*n; sd += [(seed, 4)]*n; sm.append(False)

RB = {}                                       # rib material -> verts, faces: lit bands wrapped round the round towers
def ring_bands(cx, cy, pts, z0, z1, k, step):
    """dotted light bands every `step` metres around an outline (the striped round towers of the painted skyline)"""
    vs, fs = RB.setdefault(k, ([], []))
    n = len(pts); r_ = max(.5, min(max(abs(p[0]) for p in pts), max(abs(p[1]) for p in pts))); sc_ = (r_ + .09)/r_
    zb = z0 + 3.0
    while zb < z1 - 1.0:
        b = len(vs)
        for dz in (-.09, .09):
            for (px, py) in pts: vs.append((cx + px*sc_, cy + py*sc_, zb + dz))
        for i in range(n): fs.append((b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i))
        zb += step

def cap(cx, cy, pts, z0, z1, k=0):
    """pyramid / spire over an outline, apex at z1"""
    vs, fs = CAPS[k]; n = len(pts); b = len(vs)
    for (px, py) in pts: vs.append((cx + px, cy + py, z0))
    vs.append((cx, cy, z1))
    for i in range(n): fs.append((b + i, b + (i + 1) % n, b + n))

def roof_kit(x, y, tw, td, z1, big=False):
    """roof slab with a lip, clutter, tanks, masts with red lights, corner warning lights, sometimes a lit helipad"""
    roofs.append(((x, y, z1 + .3), (tw + .5, td + .5, .6), 0))
    roofs2.append(((x, y, z1 + .65), (tw - .6, td - .6, .1), 0))
    zr = z1 + .6
    if big and min(tw, td) > 11 and random.random() < .35:        # helipad: dotted ring of lights on a raised deck
        r = min(tw, td)*.3
        cyl('Roof pad', (x, y, zr + .5), r, 1.0, CLUT2, 24)
        ring('Roof pad ring', (x, y, zr + 1.05), r*.86, .07, PADM, None, 32)
        return
    for _ in range(random.randint(3, 8)):
        cw, cd, ch = random.uniform(.8, 3.2), random.uniform(.8, 3.2), random.uniform(.5, 2.4)
        cx = x + random.uniform(-tw/2 + cw/2 + .4, tw/2 - cw/2 - .4) if tw > cw + 1 else x
        cy = y + random.uniform(-td/2 + cd/2 + .4, td/2 - cd/2 - .4) if td > cd + 1 else y
        (clutter if random.random() < .6 else clutter2).append(((cx, cy, zr + ch/2), (cw, cd, ch), random.choice([0, pi/2])))
    if random.random() < .35:
        cyl('Roof tank', (x + random.uniform(-tw/4, tw/4), y + random.uniform(-td/4, td/4), zr + 1.6), random.uniform(.9, 1.6), 3.2, CLUT2, 12)
    if random.random() < .5 and not NOMAST:
        for _ in range(random.choice([1, 1, 2, 3])):
            ax, ay = x + random.uniform(-tw/3, tw/3), y + random.uniform(-td/3, td/3); ah = random.uniform(4, 14)
            rod('Mast', (ax, ay, zr), (ax, ay, zr + ah), .1, CLUT, 5)
            warns.append(((ax, ay, zr + ah + .2), (.45, .45, .45), 0))
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            if random.random() < .4: warns.append(((x + sx_*(tw/2 - .3), y + sy_*(td/2 - .3), z1 + .9), (.32, .32, .32), 0))

def bands(x, y, tw, td, z0, z1):
    """dotted floor-line lights on the upper part of a tier, and now and then a lit crown line at the top"""
    if random.random() < .6:
        k = random.randrange(len(RIB)); nb = random.choice([1, 2, 2, 3, 4])
        step = random.uniform(2.2, 5.0)
        for j in range(nb):
            zb = z1 - 1.6 - j*step
            if zb > z0 + 2: ribs[k].append(((x, y, zb), (tw + .12, td + .12, .16), 0))
    if random.random() < .3:
        crowns[random.randrange(len(CROWN))].append(((x, y, z1 - .25), (tw + .1, td + .1, .12), 0))

def body(skin, x, y, w, d, z0, z1):
    bodies[skin].append(((x, y, (z0 + z1)/2), (w, d, z1 - z0), 0)); bseeds[skin].append(random.random())

def tower(x, y, w, d, top, skin=None, form=None):
    """one tower from street level to `top`; form = box | stepped | pointed | rounded | round | slab | octo"""
    skin = random.randrange(NSK) if skin is None else skin
    lim = view_top(x - w/2, x + w/2, y - d/2, y + d/2)      # keep the expressways the home view looks at in sight
    if lim is not None and lim < top + 16:
        if lim < GZ + 5: return
        top = min(top, lim - 3.0); form = form if form in ('box', 'stepped', 'slab', 'rounded', 'octo') else 'box'
        global NOMAST; NOMAST = True
    h = top - GZ
    if form is None:
        r_ = random.random()
        form = ('box' if r_ < .34 else 'stepped' if r_ < .5 else 'pointed' if r_ < .6 else 'rounded' if r_ < .74
                else 'octo' if r_ < .84 else 'round' if r_ < .9 else 'slab')
    sd_ = random.random()
    if form == 'slab':                                    # long thin block, long face to the camera
        d = max(5.0, d*random.uniform(.34, .5)); body(skin, x, y, w, d, GZ, top); bands(x, y, w, d, GZ, top); roof_kit(x, y, w, d, top)
    elif form in ('rounded', 'round', 'octo'):
        tiers = [(w, d, GZ, top)]
        if h > 60 and random.random() < .6:
            z1 = GZ + h*random.uniform(.6, .8); k_ = random.uniform(.7, .85); tiers = [(w, d, GZ, z1), (w*k_, d*k_, z1, top)]
        striped = random.random() < .4; kb = random.randrange(len(RIB)); stp = random.uniform(2.4, 4.2)
        for (tw, td, z0, z1) in tiers:
            if form == 'round':
                r = min(tw, td)/2; pts = circle(r, 28); prism(skin, x, y, pts, z0, z1, sd_, True)
            elif form == 'rounded':
                pts = rrect(tw, td, min(tw, td)*random.uniform(.25, .45), 5); prism(skin, x, y, pts, z0, z1, sd_, True)
            else:
                pts = octo(tw, td, min(tw, td)*random.uniform(.15, .28)); prism(skin, x, y, pts, z0, z1, sd_, False)
            if striped: ring_bands(x, y, pts, max(z0, z1 - random.uniform(30, 90)), z1, kb, stp)
            if random.random() < .5:                     # a lit band around the top of the tier
                crowns[random.randrange(len(CROWN))].append(((x, y, z1 - .3), (tw*.72, td*.72, .1), 0))
            roofs.append(((x, y, z1 + .2), (tw*.7, td*.7, .4), 0))
        tw, td, z0, z1 = tiers[-1]
        if form == 'round' and random.random() < .5:
            cap(x, y, circle(min(tw, td)/2*.9, 20), z1, z1 + random.uniform(4, 10), 0)
            warns.append(((x, y, z1 + 10.3), (.4, .4, .4), 0))
        else:
            roof_kit(x, y, tw*.68, td*.68, z1)
    else:
        tiers = [(w, d, GZ, top)]
        if form == 'stepped' and h > 40:                  # wedding-cake top: three to five steps
            ns = random.randint(3, 5); zs = GZ + h*random.uniform(.55, .72); tiers = [(w, d, GZ, zs)]
            tw, td = w, d; step = (top - zs)/ns
            for j in range(ns):
                tw *= random.uniform(.78, .88); td *= random.uniform(.78, .88)
                tiers.append((tw, td, zs + j*step, zs + (j + 1)*step))
        elif h > 70 and random.random() < .7:            # one or two setbacks
            z1 = GZ + h*random.uniform(.55, .78)
            w2, d2 = w*random.uniform(.6, .82), d*random.uniform(.6, .82)
            tiers = [(w, d, GZ, z1), (w2, d2, z1, top)]
            if h > 120 and random.random() < .5:
                z2 = z1 + (top - z1)*random.uniform(.5, .7)
                w3, d3 = w2*random.uniform(.55, .8), d2*random.uniform(.55, .8)
                tiers = [(w, d, GZ, z1), (w2, d2, z1, z2), (w3, d3, z2, top)]
        striped = random.random() < .1; kb = random.randrange(len(RIB)); stp = random.uniform(2.6, 4.4)
        for (tw, td, z0, z1) in tiers:
            body(skin, x, y, tw, td, z0, z1)
            roofs.append(((x, y, z1 + .3), (tw + .5, td + .5, .6), 0))
            bands(x, y, tw, td, z0, z1)
            if striped:
                zb = max(z0 + 3, z1 - random.uniform(25, 70))
                while zb < z1 - 1: ribs[kb].append(((x, y, zb), (tw + .14, td + .14, .16), 0)); zb += stp
        tw, td, z0, z1 = tiers[-1]
        if form == 'pointed':
            hc = random.uniform(.5, 1.1)*min(tw, td)
            cap(x, y, [(tw/2, -td/2), (tw/2, td/2), (-tw/2, td/2), (-tw/2, -td/2)], z1 + .6, z1 + .6 + hc, 0)
            rod('Mast', (x, y, z1 + .6 + hc*.8), (x, y, z1 + hc + 7), .12, CLUT, 5)
            warns.append(((x, y, z1 + hc + 7.2), (.45, .45, .45), 0))
        else:
            roof_kit(x, y, tw, td, z1, big=True)
    towers_made.append((x, y, w, d, top))
    NOMAST = False

NOMAST = False
def sign(x, y, z, word, face, h=None):
    """a vertical sign hung off a tower face; face = '-y' (towards the camera), '+x' or '-x'"""
    letters = '\n'.join(word.replace(' ', ''))
    n = len(word.replace(' ', ''))
    size = random.uniform(1.2, 2.2); hh = n*size*1.02 + 1.2; ww = size*1.35
    c = random.choice(SIGN_COLS); lit_back = random.random() < .35
    back = pneon(c, 3.2) if lit_back else SIGN_BACK
    txt = SIGN_BACK if lit_back else pneon(c, 9)
    if face == '-y':
        box('Tower sign', (x, y - .5, z), (ww, .3, hh), back, 0)
        label('Tower sign text', letters, (x, y - .67, z), size, txt, (pi/2, 0, 0), spacing=.92)
        box('Tower sign rim', (x, y - .5, z + hh/2 + .05), (ww + .1, .34, .1), pneon(c, 6), 0)
        box('Tower sign rim', (x, y - .5, z - hh/2 - .05), (ww + .1, .34, .1), pneon(c, 6), 0)
    else:
        sgn = 1 if face == '+x' else -1
        box('Tower sign', (x + sgn*.5, y, z), (.3, ww, hh), back, 0)
        label('Tower sign text', letters, (x + sgn*.67, y, z), size, txt, (pi/2, 0, sgn*pi/2), spacing=.92)

# landmark towers: the near frame left and right of the block, and tall ones that fill the top of the picture
LANDMARKS = [(-30, 21, 16, 12, -6, 2, 'box'), (-29, 44, 16, 14, 104, 1, 'rounded'), (60, 12, 18, 22, 86, 8, 'octo'),
             (64, 52, 20, 18, 76, 0, 'box'), (-4, 70, 22, 18, 64, 3, 'slab'), (36, 78, 18, 20, 96, 4, 'pointed'),
             (-58, 96, 24, 20, 140, 0, 'stepped'), (90, 110, 24, 22, 150, 10, 'round'),
             (14, 150, 30, 24, 170, 9, 'stepped'), (-110, 160, 28, 26, 120, 2, 'rounded'), (140, 170, 26, 24, 130, 5, 'pointed')]
LANDMARKS = [L_ for L_ in LANDMARKS if not on_road(L_[0] - L_[2]/2, L_[0] + L_[2]/2, L_[1] - L_[3]/2, L_[1] + L_[3]/2, 1.0)]
def on_landmark(x0, x1, y0, y1, pad=1.5):
    return any(x1 > x - w/2 - pad and x0 < x + w/2 + pad and y1 > y - d/2 - pad and y0 < y + d/2 + pad for (x, y, w, d, *_r) in LANDMARKS)

# ------------------------------------------------------------------ the grid of towers
xs = [-150 + i*CELL for i in range(14)]
ys = [-72 + j*CELL for j in range(15)]
for cx0 in xs:
    for cy0 in ys:
        bx0, bx1, by0, by1 = cx0 + STREET/2, cx0 + CELL - STREET/2, cy0 + STREET/2, cy0 + CELL - STREET/2
        if near_deck(bx0, bx1, by0, by1, 1.0) or in_front(bx0, bx1, by0, by1): continue
        road_cell = on_road(bx0, bx1, by0, by1, 0.0)
        dist = Vector(((bx0 + bx1)/2 - 14, (by0 + by1)/2 - 14, 0)).length
        side = (by0 < 60 and (bx1 < -16 or bx0 > 44))
        mode = random.random()
        parts = [(bx0, bx1, by0, by1)]
        if mode < .4:
            xm = random.uniform(bx0 + 7, bx1 - 7); parts = [(bx0, xm - .8, by0, by1), (xm + .8, bx1, by0, by1)]
        elif mode < .75:
            xm = random.uniform(bx0 + 7, bx1 - 7); ym = random.uniform(by0 + 7, by1 - 7)
            parts = [(bx0, xm - .8, by0, ym - .8), (xm + .8, bx1, by0, ym - .8), (bx0, xm - .8, ym + .8, by1), (xm + .8, bx1, ym + .8, by1)]
        elif mode < .82 and not road_cell and not on_landmark(bx0, bx1, by0, by1):   # twin towers on one plot, joined by sky bridges
            g = random.uniform(3.0, 5.0); xm = (bx0 + bx1)/2
            top = random.uniform(30, 90) if side else (random.uniform(-30, 25) if dist < 90 else random.uniform(10, 80))
            sk = random.randrange(NSK); w_ = (bx1 - bx0 - g)/2*.92; d_ = (by1 - by0)*random.uniform(.55, .8)
            n0_ = len(towers_made)
            for sx_ in (-1, 1): tower(xm + sx_*(g/2 + w_/2), (by0 + by1)/2, w_, d_, top, sk, random.choice(['box', 'octo', 'rounded']))
            if len(towers_made) - n0_ < 2: continue
            top = min(t[4] for t in towers_made[n0_:])
            for zb in random.sample([top - 8, top - 22, top - 40, top - 58], 2):
                if zb > GZ + 20: body(sk, xm, (by0 + by1)/2, g + 1.0, d_*.3, zb - 1.4, zb + 1.4)
            continue
        for (px0, px1, py0, py1) in parts:
            if random.random() < .07: continue                # a plaza or a gap now and then
            if on_landmark(px0, px1, py0, py1): continue
            if road_cell and on_road(px0, px1, py0, py1, 1.0):     # under an expressway: low blocks only, so the ground is never empty
                w, d = (px1 - px0)*random.uniform(.8, .96), (py1 - py0)*random.uniform(.8, .96)
                tower((px0 + px1)/2, (py0 + py1)/2, w, d, GZ + random.uniform(5, 21), None, 'box'); continue
            w, d = (px1 - px0)*random.uniform(.8, .96), (py1 - py0)*random.uniform(.8, .96)
            if side:   top = random.uniform(20, 95) if random.random() < .7 else random.uniform(-20, 20)
            elif dist < 90: top = random.uniform(-50, 30) if random.random() < .75 else random.uniform(30, 80)
            elif dist < 180: top = random.uniform(-30, 60) if random.random() < .7 else random.uniform(60, 120)
            else: top = random.uniform(0, 100)
            tower((px0 + px1)/2, (py0 + py1)/2, w, d, top)

for (x, y, w, d, top, sk, fm) in LANDMARKS: tower(x, y, w, d, top, sk, fm)

# sky bridges between neighbouring towers (over the street), below both roofs
tm = list(towers_made); random.shuffle(tm); nb_ = 0
for i, a in enumerate(tm):
    if nb_ > 26: break
    for b in tm[i + 1:]:
        if abs(a[1] - b[1]) < 3 and 4 < abs(a[0] - b[0]) - (a[2] + b[2])/2 < 14 and min(a[4], b[4]) > -20:
            x0_, x1_ = sorted((a[0] + copysign(a[2]/2, b[0] - a[0]), b[0] + copysign(b[2]/2, a[0] - b[0])))
            yb = (a[1] + b[1])/2
            if near_deck(x0_, x1_, yb - 2, yb + 2, 2) or on_road(x0_, x1_, yb - 2, yb + 2, 1): continue
            zb = min(a[4], b[4]) - random.uniform(6, 24)
            body(random.randrange(NSK), (x0_ + x1_)/2, yb, x1_ - x0_ + .6, random.uniform(2.6, 4.0), zb - 1.3, zb + 1.3)
            ribs[random.randrange(len(RIB))].append((((x0_ + x1_)/2, yb, zb - 1.45), (x1_ - x0_, 3.0, .12), 0))
            nb_ += 1; break

# ------------------------------------------------------------------ merge into a few meshes
for i, items in bodies.items():
    if items: boxes_mesh_uv('Tower body', items, SKIN_M[i], bseeds[i])
for i, (vs, fs, uv, fsz, sd, sm) in PR.items():
    me = bpy.data.meshes.new('Tower round'); me.from_pydata(vs, [], fs); me.update()
    for nm, data in (('UVMap', uv), ('FaceSize', fsz), ('Seed', sd)):
        L_ = me.uv_layers.new(name=nm); L_.data.foreach_set('uv', [v for p in data for v in p])
    me.polygons.foreach_set('use_smooth', sm)
    addob('Tower round', me, SKIN_M[i])
for k, (vs, fs) in RB.items():
    if fs: mesh('Tower stripes', vs, fs, RIB[k])
for k, (vs, fs) in enumerate(CAPS):
    if fs: mesh('Tower cap', vs, fs, CAPM)
boxes_mesh('Tower roof', roofs, ROOF); boxes_mesh('Tower roof top', roofs2, ROOF2)
if clutter: boxes_mesh('Roof clutter', clutter, CLUT)
if clutter2: boxes_mesh('Roof clutter', clutter2, CLUT2)
for i, items in ribs.items():
    if items: boxes_mesh('Floor lights', items, RIB[i])
for i, items in crowns.items():
    if items: boxes_mesh('Crown lights', items, CROWN[i])
if warns: boxes_mesh('Warning lights', warns, WARN)

# ------------------------------------------------------------------ vertical signs on towers that face the camera
cands = [t for t in towers_made if t[4] > -10 and t[1] < 120 and not near_deck(t[0] - t[2]/2, t[0] + t[2]/2, t[1] - t[3]/2, t[1] + t[3]/2, 4)]
random.shuffle(cands)
for (x, y, w, d, top) in cands[:26]:
    word = random.choice(WORDS)
    z = top - random.uniform(6, 16)
    if x < -16: sign(x + w/2, y - d/2 + random.uniform(2, d - 2), z, word, '+x')
    elif x > 44: sign(x - w/2, y - d/2 + random.uniform(2, d - 2), z, word, '-x')
    else: sign(x + random.uniform(-w/3, w/3), y - d/2, z, word, '-y')

# ------------------------------------------------------------------ the street grid far below: asphalt, dotted car lights, sodium lamps
ASPH = psolid('#14161E', .1, .35)
REDS, PALES, LAMPS = [], [], []
for cx0 in xs:
    REDS.append(((cx0 - .9, 104, GZ + .25), (.35, 360, .1), 0)); PALES.append(((cx0 + .9, 104, GZ + .25), (.35, 360, .1), 0))
    LAMPS.append(((cx0 + 2.6, 104, GZ + .3), (.3, 360, .1), 0))
for cy0 in ys:
    REDS.append(((10, cy0 - .9, GZ + .25), (420, .35, .1), 0)); PALES.append(((10, cy0 + .9, GZ + .25), (420, .35, .1), 0))
    LAMPS.append(((10, cy0 + 2.6, GZ + .3), (420, .3, .1), 0))
boxes_mesh('Street tail lights', REDS, pribbon('#FF3A24', 9, 7.0, .3))
boxes_mesh('Street head lights', PALES, pribbon('#FFE7BE', 7, 9.0, .25))
boxes_mesh('Street lamps', LAMPS, pribbon('#FF9A2E', 8, 12.0, .08))
def street_glow():
    """the ground between the towers: dark wet asphalt, the streets glowing sodium / rose from shop fronts and traffic,
    so the bottom of every canyon lights up the haze above it"""
    m, nt_, out = _blank('P street glow')
    N = nt_.nodes; Lk = nt_.links.new
    def op(o, a, v=None, b=None):
        n = N.new('ShaderNodeMath'); n.operation = o; Lk(a, n.inputs[0])
        if b is not None: Lk(b, n.inputs[1])
        elif v is not None: n.inputs[1].default_value = v
        return n.outputs[0]
    geo = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'], sp.inputs[0])
    def band(ax, off):
        f = op('FRACT', op('DIVIDE', op('ADD', sp.outputs[ax], v=off), v=CELL))
        d = op('MINIMUM', f, b=op('SUBTRACT', op('MULTIPLY', f, v=-1.0), v=-1.0))         # distance to the nearest street centre, in cells
        return op('POWER', op('MAXIMUM', op('SUBTRACT', op('MULTIPLY', d, v=-CELL/3.6), v=-1.0), v=0.0), v=1.6)
    st = op('MAXIMUM', band('X', 150.0), b=band('Y', 72.0))
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .02; nz.inputs['Detail'].default_value = 2.0; Lk(geo.outputs['Position'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = .4; ramp.color_ramp.elements[0].color = (*lin('#FF9A2E'), 1)
    e_ = ramp.color_ramp.elements.new(.52); e_.color = (*lin('#FF5A2A'), 1)
    ramp.color_ramp.elements[-1].position = .64; ramp.color_ramp.elements[-1].color = (*lin('#2F8C8A'), 1)
    e_ = ramp.color_ramp.elements.new(.58); e_.color = (*lin('#FFB54A'), 1)      # amber pools between the sodium and the deep teal
    Lk(nz.outputs['Fac'], ramp.inputs['Fac'])
    P = N.new('ShaderNodeBsdfPrincipled'); P.inputs['Base Color'].default_value = (*lin('#14161E'), 1); P.inputs['Roughness'].default_value = .35
    Lk(ramp.outputs['Color'], P.inputs['Emission Color']); Lk(op('MULTIPLY', st, v=float(os.environ.get('STREETGLOW', 2.6))), P.inputs['Emission Strength'])
    Lk(P.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin('#14161E'), 1)
    return m
box('Street level', (10, 104, GZ + .1), (420, 380, .2), street_glow(), 0)

# ------------------------------------------------------------------ glow columns: lit haze rising out of the canyons (2049 air, no volumes)
# open see-through tubes (no caps), bright where they face the camera, fading out upwards; camera rays only, so they cost little
def glow_column(x, y, r, hgt, c, s_):
    n = 20; vs, fs = [], []
    for z in (GZ - hgt, GZ + hgt):
        for i in range(n): vs.append((x + r*cos(i*tau/n), y + r*sin(i*tau/n), z))
    for i in range(n): fs.append((i, (i + 1) % n, n + (i + 1) % n, n + i))
    camera_only(mesh('Glow column', vs, fs, psleeve(c, s_, .5, 'Z', 1.6)))
if not os.environ.get('NOGLOW'):
    rg = random.Random(2049); spots = []
    for cx0 in xs:
        for cy0 in ys:
            far = cy0 > 100 and -40 < cx0 < 30          # centre only: none behind the wordmark (left) or the nav links and card (right)
            side = 0 < cy0 < 90 and (cx0 < -40 or cx0 > 68)
            if (far and rg.random() < .32) or (side and rg.random() < .3 and not UNDER): spots.append((cx0, cy0, far))   # under: no haze behind the card
    for (x, y, far) in spots:
        c, s_ = rg.choice([('#2F9C8E', .6), ('#5A6AD8', .5), ('#2F9C8E', .6), ('#FFB54A', .45)]) if far else rg.choice([('#FF9A2E', .3), ('#FF5A2A', .28)])
        glow_column(x + rg.uniform(-2, 2), y + rg.uniform(-2, 2), rg.uniform(10, 16) if far else rg.uniform(6, 9), rg.uniform(150, 200) if far else rg.uniform(80, 110), c, s_*float(os.environ.get('GLOWK', 1.0)))
