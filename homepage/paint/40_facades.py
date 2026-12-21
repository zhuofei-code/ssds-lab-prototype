# 40_facades.py: the block's own buildings get the density of a painted night city (STYLE=paint only).
# Balconies (now and then a neon tube on the parapet), AC units, drain pipes, vents, ladders, fire escapes, water tanks,
# antennas, small invented light-box signs (GYM, COMICS, HOTEL, COIN, TEA ...), billboard frames with catwalks and lamps,
# dotted floor lights and light edges, lit shop windows, wall lamps; on the capsules: shading, seams, blinds, curtains,
# plants, AC units, dishes and laundry; site clutter in the lot, speakers on the stage, a keeper's booth at the lift;
# bulb frames round the facility signs (the signs themselves stay the most readable thing on each building).
# Everything here sits on the block, so every new z gets + LIFT (0 at home, 11 in the 'under' view);
# positions read back from existing block objects already include LIFT.
# Bright or busy things stay away from the UI plate spots (checked by projecting with the home camera).
# All of it lives inside one function so none of its names leak into the namespace the other modules share.
group('Facades')

def _facades_module():
    FR = random.Random(4040)

    # ------------------------------------------------ materials (P helpers keep their colours)
    FSLAB = psolid('#4B4C86', .1, .6)          # balcony slabs and parapets: lighter blue-violet, they catch the light
    FPAR = psolid('#5A5896', .1, .62)
    FTRIM = psolid('#3C4178', .15, .55)        # cornices, frames, huts
    FROOF = psolid('#1E2238', .1, .75)
    FDK = psolid('#1D2040', .35, .5)           # railings, brackets, posts
    FPIPE = psolid('#59618F', .55, .35)        # pipes with a highlight
    ACM = [psolid('#7D86AA', .2, .45), psolid('#8E86AE', .2, .5), psolid('#6F7FA0', .25, .45)]   # AC units: pale painted metal
    FFAN = psolid('#14162A', .3, .4)
    FVENT = psolid('#2E3358', .3, .5)
    FTANK = psolid('#4E5A88', .3, .5); FTANK2 = psolid('#3A4270', .3, .5); FHOOP = psolid('#8C94C0', .5, .35)
    FESC = psolid('#2A2D52', .5, .4)           # fire escape steel
    BLIND = psolid('#4A3A48', 0, .6)
    HILITE = pneon('#B8B0EA', .7)              # painted light edges on the tops of things
    HILITE2 = pneon('#C9C0F2', 1.1)
    HILITE_D = pneon('#8C86BE', .3)            # dimmer lids for the bigger flat roofs near the street
    BEACON = pneon('#FF2A1A', 30)
    BULB = pneon('#FFE7BE', 7); BULB_A = pneon('#FFB54A', 8)
    DOT_A = pribbon('#FFB54A', 6, .34, .42); DOT_P = pribbon('#FFE7BE', 5, .3, .45)
    EDGE = pneon('#FFE7BE', 3.5)
    HAZ_Y = psolid('#E8B830', 0, .5); HAZ_K = psolid('#17161E', 0, .5)
    INKM = psolid('#1B1622', 0, .5)
    DOOR = [pneon('#FFD9A0', 2.6), pneon('#FFC070', 2.8), pneon('#FFE7BE', 2.3)]

    def fshade(c, k):
        r, g, b = lin(c); return '#%02X%02X%02X' % tuple(int(255*min(1, max(0, (v*k)))**(1/2.2)) for v in (r, g, b))
    def flight(c, s=2.0):
        """a 1980s light box: one flat colour lit from inside, a little darker at the bottom"""
        return pgrad(fshade(c, .62), c, s, 'Z')

    # ------------------------------------------------ keep-clear: project a block point with the home camera (CSS px, 1440 x 900)
    _E = radians(34); _C = (14.0, 12.0 - 56*cos(_E), 5.0 + 56*sin(_E))
    def scr(x, y, z):
        vx, vy, vz = x - _C[0], y - _C[1], z - _C[2]
        zc = vy*cos(_E) - vz*sin(_E); yc = vy*sin(_E) + vz*cos(_E)
        return (vx/(zc*.6) + 1)*720, (1 - yc/(zc*.375))*450
    PLATES = [(232, 388), (358, 212), (535, 272), (760, 411), (928, 482), (991, 195), (1216, 425)]
    CALM = [(0, 360, 0, 125), (1000, 1440, 0, 60), (1150, 1440, 790, 900)]       # wordmark, links, lever
    CARD = (1070, 1396, 112, 372)                                                # the home card: nothing bright behind it either
    def busy_ok(x, y, z, rx=82, up=68, dn=16):
        """False if a block point (z without LIFT) lands right behind a plate in the home view"""
        px, py = scr(x, y, z)
        return not any(abs(px - ax) < rx and ay - up < py < ay + dn for ax, ay in PLATES)
    def bright_ok(x, y, z, card=True):
        if not busy_ok(x, y, z, 92, 84, 26): return False
        px, py = scr(x, y, z)
        return not any(a < px < b and c < py < d for a, b, c, d in CALM + ([CARD] if card else []))

    # ------------------------------------------------ accumulators: many small parts become a few meshes
    ACC, CYL, SEG = {}, {}, {}
    def put(m, p, s, rz=0.0, lift=True):
        ACC.setdefault(m.name, [m, []])[1].append(((p[0], p[1], p[2] + (LIFT if lift else 0)), s, rz))
    def putc(m, p, r, h, axis='z', n=12, lift=True):
        CYL.setdefault(m.name, [m, []])[1].append(((p[0], p[1], p[2] + (LIFT if lift else 0)), r, h, axis, n))
    def seg(m, pts, r=.025, lift=True):
        L_ = LIFT if lift else 0
        SEG.setdefault((m.name, r), [m, []])[1].append([(p[0], p[1], p[2] + L_) for p in pts])
    def cyls_mesh(name, items, m):
        vs, fs = [], []
        for (cx, cy, cz), r, h, axis, n in items:
            k = len(vs)
            for dz in (-h/2, h/2):
                for i in range(n):
                    a = tau*i/n; u, v = r*cos(a), r*sin(a)
                    vs.append((cx + u, cy + v, cz + dz) if axis == 'z' else ((cx + u, cy + dz, cz + v) if axis == 'y' else (cx + dz, cy + u, cz + v)))
            for i in range(n):
                j = (i + 1) % n; fs.append((k + i, k + j, k + n + j, k + n + i))
            fs.append(tuple(k + i for i in reversed(range(n)))); fs.append(tuple(k + n + i for i in range(n)))
        return mesh(name, vs, fs, m)
    def segs_curve(name, polys, r, m):
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 0; cu.use_fill_caps = True
        for pts in polys:
            sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
            for q, p in zip(sp.points, pts): q.co = (*p, 1)
        return addob(name, cu, m)

    # ------------------------------------------------ faces: ('y', y0, -1) = wall at y = y0 facing -y; ('x', x0, +1) = wall at x = x0 facing +x
    def fp(f, u, d, z):
        ax, pl, out = f
        return (u, pl + out*d, z) if ax == 'y' else (pl + out*d, u, z)
    def fsz(f, su, sd, sz):
        return (su, sd, sz) if f[0] == 'y' else (sd, su, sz)
    def ok_at(f, u, z, bright=False):
        p = fp(f, u, 0, z)
        return bright_ok(*p) if bright else busy_ok(*p)

    def ac(f, u, z, w=.66, h=.48, d=.42):
        put(FR.choice(ACM), fp(f, u, d/2 + .02, z), fsz(f, w, d, h))
        put(HILITE_D, fp(f, u, d/2 + .02, z + h/2 + .008), fsz(f, w, d, .012))        # a dim lid: small things do not all sparkle
        putc(FFAN, fp(f, u - w*.16, d + .035, z), h*.34, .03, f[0], 12)
        put(FDK, fp(f, u, d/2, z - h/2 - .03), fsz(f, w*.86, d*.8, .05))

    def pipe(f, u, z0, z1, r=.055, d=.1, m=None):
        putc(m or FPIPE, fp(f, u, d, (z0 + z1)/2), r, z1 - z0, 'z', 8)
        z = z0 + .5
        while z < z1 - .2:
            put(FDK, fp(f, u, d*.6, z), fsz(f, r*2.8, d*1.2, .06)); z += 1.4

    def vent(f, u, z, w=.7, h=.5):
        put(FDK, fp(f, u, .03, z), fsz(f, w, .06, h))
        for k in range(4): put(FVENT, fp(f, u, .075, z - h/2 + .1 + k*h/4.4), fsz(f, w*.84, .04, .045))

    def balcony(f, u0, u1, z, depth=.72, ph=.5, solid=True, door=True):
        uc, L_ = (u0 + u1)/2, u1 - u0
        put(FSLAB, fp(f, uc, depth/2, z), fsz(f, L_, depth, .12))
        if door and FR.random() < .32:                                  # a lit door behind some balconies (not most: restraint)
            ud = uc + FR.uniform(-L_*.22, L_*.22)
            put(FR.choice(DOOR), fp(f, ud, .015, z + .62), fsz(f, .52, .02, .86))
            put(FDK, fp(f, ud, .03, z + .62), fsz(f, .03, .02, .86)); put(FDK, fp(f, ud, .03, z + 1.07), fsz(f, .62, .03, .05))
        if solid:
            put(FPAR, fp(f, uc, depth - .04, z + ph/2), fsz(f, L_, .08, ph))
            if FR.random() < .1 and ok_at(f, uc, z + ph, True):            # now and then a neon tube along the parapet
                put(pneon(FR.choice(['#FF3A24', '#FFB54A', '#FF9A2E']), 5), fp(f, uc, depth + .005, z + ph - .06), fsz(f, L_ - .1, .03, .035))
            put(HILITE, fp(f, uc, depth - .04, z + ph + .01), fsz(f, L_, .09, .02))
            for uu in (u0 + .04, u1 - .04): put(FPAR, fp(f, uu, depth/2, z + ph/2), fsz(f, .08, depth, ph))
        else:
            put(FDK, fp(f, uc, depth - .03, z + .82), fsz(f, L_, .05, .045)); put(FDK, fp(f, uc, depth - .03, z + .42), fsz(f, L_, .03, .03))
            u = u0 + .03
            while u <= u1:
                put(FDK, fp(f, u, depth - .03, z + .42), fsz(f, .03, .03, .82)); u += .42
            for uu in (u0 + .02, u1 - .02): put(FDK, fp(f, uu, depth/2, z + .82), fsz(f, .04, depth, .04))
        put(HILITE, fp(f, uc, depth + .005, z + .055), fsz(f, L_, .012, .02))

    def ladder(f, u, z0, z1, w=.42, d=.18):
        for s_ in (-1, 1): put(FDK, fp(f, u + s_*w/2, d, (z0 + z1)/2), fsz(f, .045, .045, z1 - z0))
        z = z0 + .2
        while z < z1: put(FDK, fp(f, u, d, z), fsz(f, w, .03, .03)); z += .3

    def fire_escape(f, u0, u1, zs, depth=.95):
        """platforms with rails at the heights in zs, stairs zig-zagging between them"""
        for i, z in enumerate(zs):
            balcony(f, u0, u1, z, depth, solid=False, door=False)
            if i + 1 < len(zs):
                z2 = zs[i + 1]; ua, ub = (u0 + .35, u1 - .5) if i % 2 == 0 else (u1 - .35, u0 + .5)
                n = int((z2 - z)/.22)
                for k in range(n):
                    t = (k + .5)/n
                    put(FESC, fp(f, ua + (ub - ua)*t, depth*.62, z + (z2 - z)*t), fsz(f, abs(ub - ua)/n + .03, depth*.42, .04))
                seg(FESC, [fp(f, ua, depth*.84, z + .9), fp(f, ub, depth*.84, z2 + .9)], .022)
                seg(FESC, [fp(f, ua, depth*.4, z + .05), fp(f, ub, depth*.4, z2 + .05)], .03)

    def band(f, u0, u1, z, m=None, d=.05, t=.1):
        n = max(1, int(round((u1 - u0)/.8))); L_ = (u1 - u0)/n
        for k in range(n):
            uc = u0 + (k + .5)*L_
            if bright_ok(*fp(f, uc, 0, z)): put(m or DOT_A, fp(f, uc, d, z), fsz(f, L_, .05, t))
    def edge(x, y, z0, z1, w=.06):
        n = max(1, int(round((z1 - z0)/.8))); L_ = (z1 - z0)/n
        for k in range(n):
            zc_ = z0 + (k + .5)*L_
            if bright_ok(x, y, zc_): put(EDGE, (x, y, zc_), (w, w, L_))

    def vdots(x, y, z0, z1, step=.42, s=.09, m=None):
        z = z0
        while z < z1: put(m or BULB_A, (x, y, z), (s, s, s*.8)); z += step

    def tank_round(x, y, z, r=.75, h=1.5):
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): put(FDK, (x + dx*r*.6, y + dy*r*.6, z + .35), (.09, .09, .7))
        put(FDK, (x, y, z + .72), (r*1.75, r*1.75, .06))
        putc(FTANK, (x, y, z + .75 + h/2), r, h, 'z', 16)
        putc(FTANK2, (x, y, z + .75 + h + .08), r*.8, .16, 'z', 16)
        putc(FTANK2, (x, y, z + .75 + h + .2), r*.35, .1, 'z', 12)
        for k in range(3): putc(FHOOP, (x, y, z + .75 + h*(k + 1)/4), r + .025, .05, 'z', 16)

    def tank_panel(x, y, z, w=1.8, d=1.4, h=1.4, face=-1):
        """the square panel water tank on a steel stand (a Tokyo roof staple)"""
        for dx in (-w/2 + .1, w/2 - .1):
            for dy in (-d/2 + .1, d/2 - .1): put(FDK, (x + dx, y + dy, z + .3), (.1, .1, .6))
        put(FDK, (x, y, z + .62), (w + .16, d + .16, .08))
        put(FTANK, (x, y, z + .66 + h/2), (w, d, h))
        put(HILITE if bright_ok(x, y, z + h) else HILITE_D, (x, y, z + .66 + h + .01), (w, d, .02))    # dim under the wordmark
        k = 1
        while k*.45 < w - .1:                                         # panel joints on the face the camera sees
            put(FHOOP, (x - w/2 + k*.45, y - d/2 - .012, z + .66 + h/2), (.03, .02, h)); k += 1
        put(FHOOP, (x, y - d/2 - .012, z + .66 + h/2), (w, .02, .03))
        k = 1
        while k*.45 < d - .1:
            put(FHOOP, (x + face*(w/2 + .012), y - d/2 + k*.45, z + .66 + h/2), (.02, .03, h)); k += 1
        ladder(('x', x + face*w/2, face), y + d/4, z + .66, z + .66 + h + .3, .3, .12)

    def antenna(x, y, z, h=3.5, bars=3, beacon=True):
        putc(FDK, (x, y, z + h/2), .045, h, 'z', 6)
        for k in range(bars):
            put(FDK, (x, y, z + h*(.55 + .14*k)), (.95 - .2*k, .035, .035), FR.uniform(-.5, .5))
        if beacon and bright_ok(x, y, z + h): put(BEACON, (x, y, z + h + .07), (.15, .15, .15))

    def lightbox_sign(x, y, z, w, h, text, bg, ink, s=1.8, size=None, d=.18, rot=0.0, spacing=.9, frame=True):
        """a light box facing -y (rot = 0) centred at (x, y, z), with its own lit material, a dark frame and letters"""
        o = box('Facade light box', (x, y, z + LIFT), (w, d, h), flight(bg, s), 0, (0, 0, rot))
        ca, sa = cos(rot), sin(rot)
        if frame:
            for dz in (h/2 + .04, -h/2 - .04): put(FDK, (x, y, z + dz), (w + .14, d + .04, .08), rot)
            for du in (-w/2 - .04, w/2 + .04): put(FDK, (x + du*ca, y + du*sa, z), (.08, d + .04, h + .16), rot)
        label('Facade light box text', text, (x + (d/2 + .02)*sa, y - (d/2 + .02)*ca, z + LIFT), size or h*.6, ink, (pi/2, 0, rot), .02, spacing)
        return o

    def shop(f, u0, u1, z0=.15, h=2.2, col='#FFD9A0', s=2.4, awn=None):
        """a small lit shop window: glowing glass, mullions, a few dark shelves, an optional awning"""
        uc, L_ = (u0 + u1)/2, u1 - u0
        put(pneon(col, s), fp(f, uc, .02, z0 + h/2), fsz(f, L_, .03, h))
        n = max(1, int(L_/.9))
        for k in range(n + 1): put(FDK, fp(f, u0 + k*L_/n, .05, z0 + h/2), fsz(f, .07, .05, h + .05))
        put(FDK, fp(f, uc, .05, z0 + h - .32), fsz(f, L_, .05, .06))
        for zz in (z0 + .55, z0 + 1.1):
            put(FDK, fp(f, uc, .12, zz), fsz(f, L_*.86, .2, .05))
        put(FTRIM, fp(f, uc, .08, z0 + h + .1), fsz(f, L_ + .2, .16, .2))
        if awn:
            put(psolid(awn, 0, .7), fp(f, uc, .55, z0 + h + .32), fsz(f, L_ + .1, 1.0, .07))
            put(pneon(awn, 1.2), fp(f, uc, 1.05, z0 + h + .24), fsz(f, L_ + .1, .03, .16))

    def bay(f, u, z, w=.9, h=1.0, d=.32, lit=True):
        """a small bay window boxed out from the wall: lit or dark glass, a mullion, a pale lid"""
        put(FTRIM, fp(f, u, d/2, z), fsz(f, w + .12, d, h + .12))
        put(FR.choice(DOOR) if lit else psolid('#151933', .2, .25), fp(f, u, d + .005, z), fsz(f, w*.84, .01, h*.78))
        put(FDK, fp(f, u, d + .012, z), fsz(f, .03, .01, h*.78))
        put(HILITE, fp(f, u, d/2, z + h/2 + .065), fsz(f, w + .12, d, .012))

    def board_frame(x0, x1, z0, z1, yf, lamps=3):
        """a dark frame round a flat billboard facing -y at y = yf, gooseneck lamps over it, a service catwalk under it"""
        for zz in (z0 - .09, z1 + .09): put(FDK, ((x0 + x1)/2, yf - .05, zz), (x1 - x0 + .36, .14, .18))
        for xx in (x0 - .09, x1 + .09): put(FDK, (xx, yf - .05, (z0 + z1)/2), (.18, .14, z1 - z0 + .36))
        put(HILITE, ((x0 + x1)/2, yf - .05, z1 + .19), (x1 - x0 + .36, .14, .012))
        zc_ = z0 - .42; L_ = x1 - x0 + .6                                   # the catwalk
        put(FESC, ((x0 + x1)/2, yf - .38, zc_), (L_, .7, .05)); put(HILITE_D, ((x0 + x1)/2, yf - .72, zc_ + .03), (L_, .03, .02))
        for k in range(int(L_/.75) + 1):
            xx = x0 - .3 + k*L_/int(L_/.75)
            put(FDK, (xx, yf - .7, zc_ + .27), (.03, .03, .5))
        seg(FDK, [(x0 - .3, yf - .7, zc_ + .52), (x1 + .3, yf - .7, zc_ + .52)], .022)
        seg(FDK, [(x0 - .3, yf - .7, zc_ + .27), (x1 + .3, yf - .7, zc_ + .27)], .015)
        for xx in (x0 + .4, (x0 + x1)/2, x1 - .4):
            seg(FDK, [(xx, yf - .68, zc_ - .02), (xx, yf - .02, zc_ - .75)], .03)
        for k in range(lamps):
            x = x0 + (k + .5)*(x1 - x0)/lamps
            put(FDK, (x, yf - .01, z1 + .25), (.05, .05, .45)); put(FDK, (x, yf - .3, z1 + .45), (.04, .6, .04))
            put(pneon('#FFF1DA', 6), (x, yf - .58, z1 + .38), (.26, .14, .08))

    def wall_lamp(f, u, z, c='#FFD9A0', s=6.0, r=.13):
        """a round lamp on a bracket, the kind painted along old facades"""
        put(FDK, fp(f, u, .14, z + .1), fsz(f, .05, .28, .05))
        put(FDK, fp(f, u, .02, z + .1), fsz(f, .14, .04, .22))
        lx, ly, lz = fp(f, u, .3, z - .05)
        ball('Facade wall lamp', (lx, ly, lz + LIFT), r, pneon(c, s), 10)

    # ================================================= the back block (x -11..-1, y 19..25, z 0..18), seen above the arcade
    f1 = ('y', 19.0, -1); f1s = ('x', -1.0, 1)
    for z in (14.25, 16.35):                                            # balconies above the SCRAPE screen
        for (u0, u1) in ((-10.7, -8.4), (-8.0, -5.7)):
            if ok_at(f1, (u0 + u1)/2, z): balcony(f1, u0, u1, z, .7, .5, solid=(z < 15))
    for z in (6.95, 9.05, 11.15):                                       # and on the right, below the data plate
        for (u0, u1) in ((-4.7, -2.9), (-2.6, -1.25)):
            if ok_at(f1, (u0 + u1)/2, z): balcony(f1, u0, u1, z, .66, .5, solid=FR.random() < .6)
    for (u, z) in ((-9.6, 14.0), (-6.4, 16.1), (-7.0, 14.0), (-10.2, 16.1), (-3.6, 8.75), (-1.9, 10.9), (-4.1, 12.9), (-10.6, 9.0), (-5.0, 9.6)):
        if ok_at(f1, u, z): ac(f1, u, z)
    for (u, z) in ((-5.0, 7.4), (-1.6, 12.9)):
        if ok_at(f1, u, z): vent(f1, u, z)
    pipe(f1, -5.25, 6.0, 18.3); pipe(f1, -10.88, 6.0, 18.3, .045)
    for (u, z, lit) in ((-10.55, 15.3, True), (-4.4, 14.6, True), (-2.2, 15.6, False), (-4.0, 16.9, True), (-1.9, 13.6, True)):
        if ok_at(f1, u, z): bay(f1, u, z, .7, .9, .3, lit)
    board_frame(-10.3, -5.3, 9.8, 13.4, 18.925, 3)
    put(FTRIM, (-6.0, 18.85, 18.22), (10.3, .4, .44))                  # roof cornice, catches the back light
    put(HILITE2, (-6.0, 18.64, 18.45), (10.3, .03, .03))
    for (u0, u1) in ((-11.0, -7.6), (-7.2, -4.2), (-3.8, -1.0)):
        band(f1, u0, u1, 17.35, DOT_A, .05, .09)
    edge(-0.97, 18.97, 6.4, 18.0)                                       # light edges on the corners
    edge(-10.97, 18.97, 9.5, 17.0, .05)
    if bright_ok(-11.3, 18.7, 16.8) and bright_ok(-11.3, 18.7, 12.4):   # a narrow vertical light box hung off the left corner
        lightbox_sign(-11.35, 18.72, 14.6, 1.0, 3.0, 'G\nY\nM', '#9BEA4F', INKM, .75, .82, .16, 0, .95)   # a quieter green: PLAY leads
        for z in (13.6, 15.6): put(FDK, (-11.0, 18.86, z), (.8, .08, .08))
    fire_escape(f1s, 19.5, 22.6, [6.6, 9.2, 11.8], .9)
    ladder(f1s, 23.6, 9.0, 18.4)
    ac(f1s, 21.0, 13.4); ac(f1s, 23.9, 15.3); pipe(f1s, 24.6, 6.0, 18.3)
    # roof: panel tank, round tank, a stair hut, antennas, all dark against the city
    tank_panel(-9.0, 22.6, 18.4, 2.0, 1.5, 1.4, 1)
    tank_round(-2.6, 23.7, 18.4, .7, 1.3)
    put(FTANK2, (-5.6, 23.3, 19.5), (2.2, 2.0, 2.2))
    put(pneon('#FFC070', 1.6) if bright_ok(-5.0, 22.28, 19.3) else FDK, (-5.0, 22.28, 19.3), (.7, .04, 1.4))
    put(HILITE_D, (-5.6, 23.3, 20.61), (2.2, 2.0, .02))
    antenna(-1.9, 20.3, 18.4, 3.2, 3); antenna(-7.4, 24.3, 20.6, 2.6, 2, False)
    for (x, y) in ((-4.0, 21.0), (-8.0, 20.4), (-3.2, 20.2)):
        put(FR.choice(ACM), (x, y, 18.75), (1.0, .8, .7)); putc(FFAN, (x, y, 19.12), .26, .04, 'z', 12)

    # ================================================= back block 2 (x 6..18, y 20..28, z 0..24): the strip right of the capsule tower
    f2 = ('y', 20.0, -1)
    for z in (18.3, 20.4, 22.5):
        if ok_at(f2, 16.35, z): balcony(f2, 15.0, 17.7, z, .72, .5, solid=FR.random() < .55)
    fire_escape(f2, 11.8, 14.5, [18.1, 20.2, 22.3, 24.4], .9)
    for (u, z) in ((15.2, 19.4), (15.2, 21.5), (17.3, 8.4), (12.6, 10.4)):
        if ok_at(f2, u, z): ac(f2, u, z)
    pipe(f2, 17.82, 9.0, 24.3); pipe(f2, 14.76, 17.4, 24.3, .045)
    band(f2, 11.6, 18.0, 23.55, DOT_P, .06, .08)                       # one dotted floor line under the roof (restraint: not on every floor)
    edge(18.03, 19.97, 18.0, 24.0)
    board_frame(11.0, 17.0, 12.8, 17.2, 19.925, 4)
    if ok_at(f2, 17.2, 9.6): bay(f2, 17.2, 9.6, .8, .9, .3, True)
    for (u, z) in ((13.4, 7.3), (15.9, 7.0), (16.6, 11.9)):             # dark units and a drain on the lit grid below the board
        if ok_at(f2, u, z): ac(f2, u, z, .62, .44, .4)
    if ok_at(f2, 14.9, 8.3): vent(f2, 14.9, 8.3, .6, .42)
    pipe(f2, 12.25, 6.6, 12.5, .045)
    # a vertical light box on the corner, hung off brackets (faces the camera)
    lightbox_sign(18.75, 19.55, 13.6, 1.15, 6.6, 'H\nO\nT\nE\nL', '#7048C8', pneon('#FFF4DA', 6), 1.5, .95, .2)
    for z in (10.6, 16.6): put(FDK, (18.3, 19.75, z), (.9, .1, .1))
    if bright_ok(14.0, 19.8, 10.5) and bright_ok(16.4, 19.8, 10.5):   # a shop sign between the lit floors, below the board
        lightbox_sign(15.2, 19.78, 10.5, 2.5, .9, 'COMICS', '#D8342A', pneon('#FFF1DA', 4), 1.3, .62, .16)
    # ================================================= back row (x 20..36, y 25.6..30, z 0..9): roof things peeking past the stage screen
    tank_panel(21.3, 27.6, 9.0, 1.8, 1.4, 1.3, 1)
    antenna(34.9, 28.4, 9.0, 3.6, 3)
    tank_round(35.0, 26.8, 9.0, .6, 1.1)

    # ================================================= back right (x 36..40, y 14..30, z 0..16): the face towards the plaza (-x)
    f4 = ('x', 36.0, -1)
    SHOPS = [((15.2, 17.4), '#FFD9A0', '#B0303A', 'TEA'), ((18.0, 20.4), '#FFE7BE', None, None), ((21.1, 23.3), '#FFC070', '#2F6F8E', '24H'),
             ((24.9, 26.9), '#FFD9A0', None, None), ((27.4, 29.6), '#FFB0A0', '#7A3A8E', 'BATHS')]
    for (u0, u1), col, awn, word in SHOPS:
        shop(f4, u0, u1, .15, 2.1, col, 2.3, awn)
        if word and ok_at(f4, (u0 + u1)/2, 3.2, True):
            x, y, _ = fp(f4, (u0 + u1)/2, .2, 0)
            lightbox_sign(x, y, 3.1, (u1 - u0)*.8, .62, word, FR.choice(['#F2A93A', '#F1ECE0', '#E23A22']), INKM, 1.6, .44, .16, -pi/2)
    for z in (4.4, 6.8, 9.2, 11.6, 14.0):
        for (u0, u1) in ((15.0, 17.6), (19.0, 21.6), (23.0, 25.6), (27.0, 29.4)):
            if FR.random() < .55 and ok_at(f4, (u0 + u1)/2, z):
                balcony(f4, u0, u1, z, .6, .45, FR.random() < .5, door=ok_at(f4, (u0 + u1)/2, z + .6, True))
            elif FR.random() < .5 and ok_at(f4, (u0 + u1)/2, z): ac(f4, (u0 + u1)/2 + FR.uniform(-.6, .6), z + .3)
    pipe(f4, 18.6, 0, 16.2); pipe(f4, 26.3, 0, 16.2, .045)
    band(f4, 14.2, 29.8, 15.75, DOT_A, .06, .09)
    edge(35.97, 14.03, .2, 15.8)
    put(FROOF, (38.0, 22.0, 16.12), (4.06, 16.06, .26))                # roof slab (hides the window pattern on the roof)
    put(FTRIM, (38.0, 14.12, 16.45), (4.2, .3, .4)); put(FTRIM, (36.12, 22.0, 16.45), (.3, 16.2, .4))
    put(HILITE2, (38.0, 13.96, 16.66), (4.2, .03, .03)); put(HILITE2, (35.96, 22.0, 16.66), (.03, 16.2, .03))
    for (x, y) in ((37.2, 16.0), (38.8, 19.5), (37.4, 24.0), (38.6, 27.5)):
        put(FR.choice(ACM), (x, y, 16.6), (1.0, .8, .7)); putc(FFAN, (x, y, 16.97), .26, .04, 'z', 12)
    tank_panel(38.2, 21.6, 16.25, 1.8, 1.4, 1.3, -1)

    # ================================================= the arcade (Games)
    fa = ('x', -1.8, 1)                                                 # the side facing the alley
    ladder(fa, 13.55, 3.7, 9.9)
    for (u, z) in ((10.1, 8.6), (12.1, 8.7), (8.4, 6.2)):
        ac(fa, u, z, .6, .44, .38)
    vent(fa, 10.1, 4.5, .6, .45)
    for y in (9.0, 11.2, 13.0):                                         # sills under the side windows
        for z in (4.8, 7.4): put(FTRIM, fp(fa, y, .07, z - .72), fsz(fa, 1.25, .14, .07))
    # roof: a stair hut with a lit door, a duct, more units, a corner light box
    put(FTANK2, (-2.9, 12.4, 10.2), (1.6, 1.8, 2.0)); put(pneon('#FFD9A0', 1.6), (-2.9, 11.48, 10.0), (.6, .04, 1.3))
    put(HILITE, (-2.9, 12.4, 11.21), (1.6, 1.8, .02))
    put(FDK, (-6.0, 13.3, 9.55), (5.5, .5, .5)); put(FDK, (-8.6, 11.0, 9.55), (.5, 4.0, .5))
    for (x, y) in ((-10.3, 9.0), (-4.3, 9.4)):
        if busy_ok(x, y, 9.6): put(FR.choice(ACM), (x, y, 9.6), (.9, .7, .7))
    lightbox_sign(-10.5, 8.05, 11.1, 1.0, 2.6, 'C\nO\nI\nN', '#F2A93A', INKM, 1.7, .56, .16, 0, .84)
    for (x, y) in ((-3.9, 8.6), (-3.2, 8.6), (-2.5, 8.6), (-4.4, 10.4), (-10.6, 10.6), (-10.6, 11.4), (-9.9, 12.2)):   # mushroom vents
        if busy_ok(x, y, 9.5, 70, 64, 14):
            putc(FVENT, (x, y, 9.45), .09, .5, 'z', 8); putc(FTANK2, (x, y, 9.75), .2, .1, 'z', 10)
    for (x, y, w, d) in ((-3.6, 10.2, 1.0, .8), (-10.3, 12.9, .9, .9)):                                           # roof hatches
        if busy_ok(x, y, 9.4, 70, 64, 14):
            put(FTRIM, (x, y, 9.4), (w, d, .36)); put(HILITE_D, (x, y, 9.59), (w, d, .02)); put(HILITE, (x, y - d/2, 9.59), (w, .03, .03))
    if busy_ok(-2.4, 11.0, 9.4): putc(FPIPE, (-2.15, 10.6, 9.5), .07, 5.4, 'y', 8)                                # a pipe run along the alley edge
    for z in (9.95, 12.05): put(FDK, (-10.55, 8.3, z), (.12, .5, .1))
    # dotted lights on the parapet front and the left corner
    for (x0, x1) in ((-11.0, -9.2), (-9.0, -7.2), (-7.0, -5.2), (-5.0, -3.4), (-3.4, -1.8)):
        if bright_ok((x0 + x1)/2, AY0, AH + .1): put(DOT_A, ((x0 + x1)/2, AY0 + .08, AH + .1), (x1 - x0, .05, .09))
    vdots(AX0 - .04, AY0 - .04, GF + .3, AH, .4, .09)
    # bulb frame round the PLAY screen (the screen stays the brightest thing on the arcade)
    for k in range(21):
        x = -10.35 + k*6.3/20
        put(BULB, (x, AY0 - .17, 8.47), (.1, .05, .1)); put(BULB, (x, AY0 - .17, 4.23), (.1, .05, .1))
    for k in range(1, 13):
        z = 4.23 + k*4.24/13
        put(BULB, (-10.37, AY0 - .17, z), (.1, .05, .1)); put(BULB, (-4.03, AY0 - .17, z), (.1, .05, .1))

    # ================================================= capsule flats (People): blinds, panel seams, light edges, small lamps
    GRADS = {}
    SOD_L = lin('#FF9A2E')
    UG0, UGH = CG + LIFT, 3*2.7                                         # warm under-glow from the street: bottom three rows, fading upward
    def capgrad(m):
        """the capsule's own colour (1.5x saturation, same hue), dark at the bottom and light at the top (generated z),
        like a painted plane; the bottom three rows pick up a sodium glow from the street that fades upward"""
        if m is None or not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: return m
        bc0 = tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]
        k = 'P capgrad2 %.3f %.3f %.3f' % bc0
        if k not in GRADS:
            sr = [max(0.0, v)**(1/2.2) for v in bc0]                     # saturation in display space, so the hue stays put
            h_, s_, v_ = colorsys.rgb_to_hsv(*sr)
            bc = tuple(c**2.2 for c in colorsys.hsv_to_rgb(h_, min(1.0, s_*1.5), v_))
            g, nt_, out = _blank(k)
            tc = nt_.nodes.new('ShaderNodeTexCoord'); sp = nt_.nodes.new('ShaderNodeSeparateXYZ'); nt_.links.new(tc.outputs['Generated'], sp.inputs[0])
            rp = nt_.nodes.new('ShaderNodeValToRGB')
            rp.color_ramp.elements[0].position = .05; rp.color_ramp.elements[0].color = tuple(v*.35 for v in bc) + (1,)
            rp.color_ramp.elements[1].position = .95; rp.color_ramp.elements[1].color = tuple(min(1, v*1.35) for v in bc) + (1,)
            nt_.links.new(sp.outputs['Z'], rp.inputs['Fac'])
            nz_ = nt_.nodes.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 2.6; nz_.inputs['Detail'].default_value = 2.0
            nt_.links.new(tc.outputs['Object'], nz_.inputs['Vector'])                  # soft patches, so the paint filter has something to brush
            k_ = nt_.nodes.new('ShaderNodeMath'); k_.operation = 'MULTIPLY_ADD'
            nt_.links.new(nz_.outputs['Fac'], k_.inputs[0]); k_.inputs[1].default_value = .34; k_.inputs[2].default_value = .83
            sc_ = nt_.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'
            nt_.links.new(rp.outputs['Color'], sc_.inputs[0]); nt_.links.new(k_.outputs[0], sc_.inputs['Scale'])
            P_ = nt_.nodes.new('ShaderNodeBsdfPrincipled'); nt_.links.new(sc_.outputs['Vector'], P_.inputs['Base Color'])
            P_.inputs['Roughness'].default_value = .72; nt_.links.new(P_.outputs[0], out.inputs['Surface'])
            geo = nt_.nodes.new('ShaderNodeNewGeometry'); sw = nt_.nodes.new('ShaderNodeSeparateXYZ'); nt_.links.new(geo.outputs['Position'], sw.inputs[0])
            mr = nt_.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = UG0; mr.inputs['From Max'].default_value = UG0 + UGH
            mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0; mr.clamp = True
            nt_.links.new(sw.outputs['Z'], mr.inputs['Value'])
            pw = nt_.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; nt_.links.new(mr.outputs[0], pw.inputs[0])
            ms = nt_.nodes.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; ms.inputs[1].default_value = UGLOW; nt_.links.new(pw.outputs[0], ms.inputs[0])
            P_.inputs['Emission Color'].default_value = (*SOD_L, 1); nt_.links.new(ms.outputs[0], P_.inputs['Emission Strength'])
            g.diffuse_color = bc + (1,); GRADS[k] = g
        return GRADS[k]
    UGLOW = float(os.environ.get('UGLOW', .4))
    for o in [o for o in bpy.data.objects if o.name.split('.')[0] == 'Capsule' and o.type == 'MESH']:
        if o.data.materials: o.data.materials[0] = capgrad(o.data.materials[0])
    for o in [o for o in bpy.data.objects if o.name.split('.')[0] == 'Capsule' and o.type == 'MESH']:
        x, y, z = o.location; dx, dy, dz = o.dimensions
        zb = z - LIFT                                                    # capsule centre without LIFT; put() adds it back
        if dx > 2.0 and dy < 2.0:                                         # front capsules
            fy_ = y - dy/2
            if FR.random() < .34:                                         # a lit lid on about one capsule in three
                put(HILITE, (x, fy_ - .01, zb + 1.235), (2.44, .03, .03))
                put(HILITE, (x, y, zb + 1.255), (2.44, dy - .06, .01))
            if not busy_ok(x, fy_, zb, 84, 60, 20): continue
            if FR.random() < .35: put(FDK, (x, fy_ - .012, zb - .62), (2.44, .02, .025))
            if FR.random() < .5: put(FDK, (x + .52, fy_ - .012, zb), (.025, .02, 2.4))
            if FR.random() < .3: vent(('y', fy_, -1), x + .85, zb + .7, .42, .34)
            if FR.random() < .2: put(pneon(FR.choice(['#FFB54A', '#FF3A24', '#FF9A2E']), 4), (x + .85, fy_ - .02, zb - .2), (.22, .03, .09))
        elif dy > 2.0 and dx < 2.0:                                       # side capsules: a light edge on the top outer edge, now and then
            sx_ = 1 if x > (CX0 + CX1)/2 else -1
            if FR.random() < .34: put(HILITE, (x + sx_*(dx/2 - .01), y, zb + 1.235), (.03, 2.44, .03))
    # windows: four kinds (round, square, shuttered, dark), about 40 % dark; warm or pale glass only (no teal, no rose)
    LITW = [pneon(c, s) for c, s in (('#FFC27A', 2.2), ('#FFDDB0', 2.0), ('#FFE7BE', 2.4), ('#FFB54A', 1.9), ('#FFC27A', 2.8), ('#FFDDB0', 1.6),
                                      ('#FF9A2E', 1.7), ('#FFE7BE', 1.8))]
    DARKW = [psolid('#161A3A', .25, .3), psolid('#1C1838', .25, .3), psolid('#121A30', .25, .3)]
    SHUT = [psolid('#4A4A6E', .35, .45), psolid('#55506E', .35, .45), psolid('#3E4A68', .35, .45)]
    SLIT = pneon('#FFC070', 2.4)
    shuttered = set()
    for o in [o for o in bpy.data.objects if o.name.split('.')[0] == 'Capsule window' and o.type == 'MESH']:
        if not o.data.materials: continue
        x, y, z = o.location; dx, dy, dz = o.dimensions; zb = z - LIFT
        roundw = len(o.data.vertices) > 8                               # round windows are cylinders turned to face the street
        front = roundw or (.5 < dx < 1.5 and dy < .2 and dz <= 1.0)
        side = not roundw and .5 < dy < 1.5 and dx < .2 and dz <= 1.0
        if not (front or side): continue
        r = FR.random()
        calm = not busy_ok(x, y, zb, 84, 60, 20)                         # near the PEOPLE plate: colour changes only
        if r < (.62 if calm else .40):                                  # darker still right behind the PEOPLE plate
            o.data.materials[0] = FR.choice(DARKW)
        elif r < .58 and front and not roundw and not calm:            # a roller shutter pulled down, light leaking under some
            o.data.materials[0] = FR.choice(DARKW); shuttered.add(o.name)
            sm = FR.choice(SHUT); drop = FR.uniform(.55, 1.0)
            hh = dz*drop
            put(sm, (x, y - .03, zb + dz/2 - hh/2), (dx + .08, .03, hh))
            for kk in range(int(hh/.12)):
                put(FDK, (x, y - .05, zb + dz/2 - .08 - kk*.12), (dx + .08, .012, .018))
            put(FTRIM, (x, y - .09, zb + dz/2 + .1), (dx + .2, .16, .16)); put(HILITE_D, (x, y - .09, zb + dz/2 + .185), (dx + .2, .16, .012))
            if drop < .9 and FR.random() < .7:
                put(SLIT, (x, y - .02, zb + dz/2 - hh - .03), (dx*.96, .012, .05))
        else:
            o.data.materials[0] = FR.choice(LITW)
    TV = pneon('#CFE6EE', .7)
    for o in [o for o in bpy.data.objects if o.name.split('.')[0] == 'Capsule window' and o.type == 'MESH']:
        if not o.data.materials or o.name in shuttered: continue
        if o.data.materials[0].name.startswith('P solid'):            # a dark room with a screen on: a faint cool glow low in the window
            x, y, z = o.location; dx, dy, dz = o.dimensions
            if .5 < dx < 1.5 and dz <= 1.0 and len(o.data.vertices) <= 8 and FR.random() < .18 and busy_ok(x, y, z - LIFT, 84, 60, 20):
                put(TV, (x + FR.uniform(-.15, .15)*dx, y - .015, z - LIFT - dz*.18), (dx*.5, .01, dz*.42))
            continue
        x, y, z = o.location; dx, dy, dz = o.dimensions; zb = z - LIFT
        if dx < .5 or dx > 1.5 or dz > 1.0: continue                    # square front windows: blinds, a glowing curtain, a plant
        if not busy_ok(x, y, zb, 84, 60, 20): continue
        r = FR.random()
        if r < .45:
            nb = FR.randint(2, 5)
            for k in range(nb): put(BLIND, (x, y - .02, zb + dz/2 - .06 - k*.11), (dx, .012, .045))
        elif len(o.data.vertices) > 8: continue                        # round windows get blinds or nothing
        elif r < .7:                                                    # a coloured curtain drawn to one side, lit from the room
            cw = dx*FR.uniform(.32, .5); sd = FR.choice((-1, 1))
            put(pneon(FR.choice(['#FF3A24', '#FF9A2E', '#FFB54A', '#C9C0F2']), 1.6), (x + sd*(dx/2 - cw/2), y - .02, zb), (cw, .012, dz*.96))
        elif r < .85:                                                   # a plant on the sill, a dark shape against the light
            sd = FR.choice((-1, 1)); px_ = x + sd*dx*.28
            put(INKM, (px_, y - .03, zb - dz/2 + .1), (.2, .02, .2)); put(INKM, (px_, y - .03, zb - dz/2 + .3), (.34, .02, .26))
    # the tower's own old neon bits in palette colours: the lobby ROOMS word pale, the spill lamps warm (05_deck does the LED trims)
    for o in bpy.data.objects:
        nm_ = o.name.split('.')[0]
        if nm_ == 'Capsule ROOMS' and o.type in ('FONT', 'MESH', 'CURVE'):
            o.data.materials.clear(); o.data.materials.append(pneon('#FFE7BE', 8))
        elif nm_ == 'Capsule spill' and o.type == 'LIGHT':
            zz = o.location.z - LIFT
            o.data.color = lin('#FF9A2E') if zz < 12 else (lin('#FFB54A') if zz < 18 else lin('#C9C0F2'))
            o.data.name = 'P capsule spill'
    for xx in (CX0 + .6 + 1.35 + 2.7*.5 + .02, CX0 + .6 + 1.35 + 2.7*1.5 + .02):     # service pipes in the gaps between the columns
        putc(FPIPE, (xx, CY0 + .2, (CG + CH)/2), .05, CH - CG, 'z', 8)
    # small dish antennas and laundry poles on a few capsule ledges (a lived-in tower)
    fronts = [o for o in bpy.data.objects if o.name.split('.')[0] == 'Capsule' and o.type == 'MESH' and o.dimensions.x > 2.0 and o.dimensions.y < 2.0]
    fronts.sort(key=lambda o: (round(o.location.z, 1), o.location.x))
    CLOTH = [psolid(c, 0, .7) for c in ('#E6E1D6', '#B5463A', '#3A5C9A', '#C9B23A', '#D8D2C4', '#7E5BA6')]
    for i, o in enumerate(fronts):
        x, y, z = o.location; zb = z - LIFT; fy_ = y - o.dimensions.y/2
        if not busy_ok(x, fy_, zb, 84, 66, 20): continue
        r = FR.random()
        if r < .12:                                                     # a dish on a short arm at the upper left corner
            d_ = cyl('Facade dish', (x - 1.0, fy_ - .32, z + .95), .26, .05, FR.choice(ACM), 14, (radians(70), 0, radians(FR.uniform(-25, 25))))
            put(FDK, (x - 1.0, fy_ - .16, zb + .95), (.04, .32, .04))
        elif r < .24:                                                   # a laundry pole with a few things drying
            zl = zb - .2
            put(FDK, (x, fy_ - .45, zl + .55), (2.2, .03, .03))
            for k in range(FR.randint(2, 4)):
                cw = FR.uniform(.22, .4); ch = FR.uniform(.3, .55)
                put(FR.choice(CLOTH), (x - .9 + k*.5 + FR.uniform(-.05, .05), fy_ - .45, zl + .55 - ch/2 - .02), (cw, .02, ch))
        elif r < .42:                                                   # an AC unit hung under the window, its drain pipe running down
            ua = x + FR.choice((-.72, .72))
            ac(('y', fy_, -1), ua, zb - .8, .56, .4, .34)
            putc(FDK, (ua + .2, fy_ - .08, zb - 1.15), .025, .5, 'z', 6)
    capf = ('y', CY0, -1)
    for u in (CX0 + 1.0, (CX0 + CX1)/2, CX1 - 1.0):                    # round lamps over the lobby, under the capsules
        wall_lamp(capf, u, CG - .35, '#FFD9A0', 5.0, .12)

    # ================================================= the lift gate (B2)
    for x in (LX0, LX1):                                               # hazard stripes on the front posts
        for k in range(7):
            put(HAZ_Y if k % 2 == 0 else HAZ_K, (x, LY0, .45 + k*.26), (.23, .23, .26))
    BOOTH = psolid('#2C2E4A', .2, .6)                                  # the lift keeper's booth: dark body, wide lit windows
    put(BOOTH, (26.4, 9.9, .55), (1.3, 1.4, 1.1)); put(BOOTH, (26.4, 10.4, 1.75), (1.3, .4, 1.3))
    for (x0, x1) in ((25.75, 25.82), (26.98, 27.05)): put(BOOTH, ((x0 + x1)/2, 9.9, 1.75), (x1 - x0, 1.4, 1.3))
    put(pneon('#FFE2B0', 2.0), (26.4, 9.9, 1.72), (1.16, 1.0, 1.1))
    put(FDK, (26.4, 9.2, 1.72), (.05, .03, 1.1)); put(FDK, (26.4, 9.2, 1.15), (1.3, .06, .08))
    put(FDK, (26.4, 9.75, 2.5), (1.7, 1.9, .14)); put(HILITE_D, (26.4, 9.75, 2.58), (1.7, 1.9, .02))
    put(HILITE, (26.4, 8.8, 2.58), (1.7, .03, .03))
    put(BULB_A, (26.4, 9.9, 2.68), (.16, .16, .16))
    for k in range(9):
        x = LX0 + .25 + k*(LX1 - LX0 - .5)/8
        put(BULB_A, (x, LY0 - .08, 3.32), (.1, .05, .08))
    for k in range(9):                                                 # bottom of a bulb frame round the B2 sign
        x = LX0 + .15 + k*(LX1 - LX0 - .3)/8
        if bright_ok(x, LY0 - .2, 3.75): put(BULB, (x, LY0 - .2, 3.75), (.09, .04, .09))

    # the lift pit glowed teal next to the rose "?" (the old cyan/magenta pair): warm amber, like the B2 sign above it
    for o in bpy.data.objects:
        nm_ = o.name.split('.')[0]
        if nm_ == 'Lift pit glow' and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(pneon('#FFB54A', 1.1))
        elif nm_ in ('Lift up-light', 'Lift beam') and o.type == 'LIGHT':     # the pit's up-light and beam lit the gate teal
            o.data.color = lin('#FFB54A') if nm_ == 'Lift up-light' else lin('#FFC98A'); o.data.name = 'P ' + nm_.lower()

    # ================================================= the empty lot (next game): posters on the fence, a site hut, a work light
    for x in (12.9, 13.5, 14.1, 17.4, 18.0, 18.6):
        c = FR.choice(['#9A948A', '#7E7A72', '#8A2E2A', '#2E4A6A', '#8A6E2E', '#A89C86'])
        put(psolid(c, 0, .65), (x, NY0 - .05, FR.uniform(.9, 1.5)), (.48, .01, .66), 0)
    put(psolid('#2A2C44', .1, .7), (18.2, 13.9, 1.25), (1.6, 2.0, 2.5)); put(FDK, (18.2, 13.9, 2.55), (1.8, 2.2, .1))
    put(HILITE_D, (18.2, 13.9, 2.61), (1.8, 2.2, .02)); put(HILITE, (18.2, 12.8, 2.61), (1.8, .03, .03))
    put(pneon('#FFD9A0', 1.6), (18.2, 12.88, 1.5), (.6, .04, .42)); put(FDK, (17.75, 12.88, 1.05), (.5, .03, 1.9))
    putc(FDK, (19.0, 8.4, 2.9), .06, 5.8, 'z', 8)
    for dx in (-.25, .25): put(pneon('#FFF1DA', 5), (19.0 + dx, 8.55, 5.75), (.36, .1, .24))
    spot('P facade work light', (19.0, 8.75, 5.5 + LIFT), (16.4, 11.8, LIFT), lin('#FFE6C0'), 2200, 70, .7, .15)   # its pool on the site floor
    CRATE = [psolid('#3A3F66', .1, .7), psolid('#45406C', .1, .7), psolid('#33485E', .1, .7)]   # site clutter: dark, so the "?" stays the brightest thing
    for (x, y, z, w, d, h) in ((13.1, 14.2, .35, .9, .9, .7), (14.05, 14.3, .35, .9, .9, .7), (13.55, 14.25, 1.05, .9, .9, .7),
                               (13.2, 13.2, .3, .8, .8, .6), (17.3, 9.0, .3, .9, .7, .6)):
        put(FR.choice(CRATE), (x, y, z), (w, d, h)); put(HILITE_D, (x, y - d/2, z + h/2 + .01), (w, .03, .03))
        put(FDK, (x, y - d/2 - .005, z), (w, .01, .06))
    for (x, y) in ((14.1, 9.1), (14.75, 9.35), (14.35, 9.85)):                                     # drums, a hazard band round each
        putc(psolid('#3B4F7A', .3, .5), (x, y, .45), .3, .9, 'z', 12); putc(HAZ_Y, (x, y, .62), .305, .12, 'z', 12)
        putc(HILITE_D, (x, y, .91), .29, .02, 'z', 12)
    putc(psolid('#3A2E44', .2, .6), (13.15, 10.4, .55), .55, .45, 'x', 16)                        # a cable drum on its side
    putc(FDK, (13.15, 10.4, .55), .2, .5, 'x', 10)
    put(psolid('#4A5070', .3, .5), (17.55, 10.2, .45), (1.1, .65, .8))                            # a generator with two small lamps
    put(HILITE, (17.55, 9.875, .86), (1.1, .03, .03)); put(FVENT, (17.55, 9.86, .45), (.8, .02, .45))
    put(pneon('#9BEA4F', 6), (17.15, 9.86, .74), (.07, .02, .07)); put(BULB_A, (17.3, 9.86, .74), (.07, .02, .07))
    seg(FDK, [(17.0, 10.2, .2), (16.4, 10.6, .02), (16.0, 12.0, .02), (15.9, 11.7, .02)], .03)     # its cable runs to the "?"

    # ================================================= the stage (Events): a bulb frame round the screen
    for k in range(41):
        x = SX0 + .45 + k*(SX1 - SX0 - .9)/40
        put(BULB, (x, SY1 + .06, 3.18), (.11, .05, .11))
        if bright_ok(x, SY1, 10.82, False): put(BULB, (x, SY1 + .06, 10.82), (.11, .05, .11))
    for k in range(1, 24):
        z = 3.18 + k*7.64/24
        for x in (SX0 + .45, SX1 - .45): put(BULB, (x, SY1 + .06, z), (.11, .05, .11))
    SPK = psolid('#1A1C30', .2, .6); CONE = psolid('#3A3F66', .3, .45)                     # speaker stacks below the screen corners
    for x in (SX0 + 1.0, SX1 - 1.0):
        for k, (h, w) in enumerate(((.9, 1.2), (.8, 1.1))):
            z = SZ + .45 + k*.85
            put(SPK, (x, SY1 - .9, z), (w, .9, h)); put(HILITE, (x, SY1 - 1.35, z + h/2 + .01), (w, .03, .03))
            putc(CONE, (x - w*.22, SY1 - 1.36, z), .2, .04, 'y', 12); putc(CONE, (x + w*.22, SY1 - 1.36, z), .2, .04, 'y', 12)
    for x in (SX0 + 3.2, SX0 + 6.0, SX1 - 6.0, SX1 - 3.2):                                  # floor monitors at the stage edge
        put(SPK, (x, SY0 + .6, SZ + .22), (.8, .5, .36), .0); put(HILITE, (x, SY0 + .35, SZ + .41), (.8, .03, .03))

    # ================================================= the kiosk (Blogs): a stack of small light boxes on a pole, lanterns under the roof
    putc(FDK, (KX0 - .25, KY0 - .3, 3.3), .05, 6.6, 'z', 8)
    for z, word, c in ((3.5, 'NEWS', '#F1ECE0'), (4.4, 'ZINES', '#E23A22'), (5.3, 'PRINT', '#F2A93A')):
        if bright_ok(KX0 - .8, KY0 - .3, z):
            lightbox_sign(KX0 - .8, KY0 - .3, z, 1.0, .7, word, c, INKM, 1.6, .38, .14)
    for k in range(12):
        x = KX0 - .1 + k*(KX1 - KX0 + .2)/11
        put(pneon(['#FFB54A', '#FF3A24', '#FFE7BE'][k % 3], 7), (x, KY0 - .78, 2.5), (.13, .13, .17))
    ac(('x', KX0 + .2, -1), 11.6, 5.6, .6, .42, .36); pipe(('x', KX0 + .2, -1), 12.2, 2.9, 6.7, .045)
    # the poster wall: printed paper in a few painted colours, lit only by the wash (it read as confetti light boxes, teal and rose)
    PAPER_K = [psolid(c, 0, .7) for c in ('#5E6278', '#4A4E6A', '#3A3A5A', '#2E4A6A', '#4E3E6E', '#6A3236', '#9A948A', '#5A5E78', '#34405E')]
    LITP = pneon('#FFE7BE', 1.1); nlit = 0
    pw_ = bpy.data.objects.get('Poster wash')
    if pw_ is not None and pw_.type == 'LIGHT': pw_.data.energy *= .7          # a softer wash: the bills stop shouting under the plate
    for o in sorted([o for o in bpy.data.objects if o.name.split('.')[0] in ('Poster', 'Zine') and o.type == 'MESH'], key=lambda o: o.name):
        x, y, z = o.location
        if not (KX0 - .5 < x < KX1 + .5 and KY0 - 1 < y < KY1 + .5): continue
        o.data.materials.clear()
        if nlit < 3 and o.name.split('.')[0] == 'Poster' and FR.random() < .12: o.data.materials.append(LITP); nlit += 1
        else: o.data.materials.append(FR.choice(PAPER_K))
        if o.name.split('.')[0] == 'Poster':
            if min(o.dimensions.x, o.dimensions.y) < .02 and max(o.dimensions.x, o.dimensions.y) < .56 and FR.random() < .7:
                o.hide_render = True                                    # fewer, bigger bills: the small ones made the confetti
            elif FR.random() < .6: o.rotation_euler = (0, 0, 0)

    # ================================================= red lights on roof corners (the little red dots of a painted skyline)
    for (x, y, z) in ((-10.8, 19.25, 18.55), (-1.2, 19.25, 18.55), (-10.8, 24.8, 18.55),
                      (36.2, 14.2, 16.75), (39.8, 14.2, 16.75), (36.2, 29.8, 16.75),
                      (AX0 + .15, AY0 + .15, AH + .62), (AX1 - .15, AY0 + .15, AH + .62), (AX0 + .15, AY1 - .15, AH + .2),
                      (20.3, 25.8, 9.2), (35.8, 25.8, 9.2)):
        if bright_ok(x, y, z): put(BEACON, (x, y, z), (.16, .16, .16))
    band(f2, 11.6, 18.0, 11.65, DOT_A, .06, .08)                       # one floor-line light per wall, the painted skyline's rhythm
    band(f4, 14.2, 29.8, 8.95, DOT_P, .06, .08)

    # ------------------------------------------------ build the merged meshes
    for nm_, (m, items) in ACC.items():
        if items: boxes_mesh('Facade parts', items, m)
    for nm_, (m, items) in CYL.items():
        if items: cyls_mesh('Facade round parts', items, m)
    for (nm_, r), (m, polys) in SEG.items():
        if polys: segs_curve('Facade rods', polys, r, m)

_facades_module()
del _facades_module
