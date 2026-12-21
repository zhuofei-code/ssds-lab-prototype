# 30_street.py: street-level clutter on the block (STYLE=paint only).
# Utility poles with crossarms, transformer cans and sagging wire bundles; traffic signals at the two crossings;
# stacked light-box signs in the alley and standing signs on the walkways; awnings, shutters, posters and bills;
# a small road-works corner; bicycles and scooters (own design), crates, bins, bags; puddles that mirror the lights;
# more pedestrians; strings of bulbs. Everything sits on the block, so every z gets LIFT (0 at home, 11 under).
# Keeps off the traffic lanes (y .3-4.7), off the facilities' main signs and away from the UI plate spots.
# All of it lives inside one function so none of its names leak into the namespace the other modules share.
group('Street clutter')

def _street_module():
    ZL = LIFT
    RS = random.Random(3030)
    WZ = .12                                                                  # walkway top

    # -------------------------------------------------------------- merged geometry, one mesh per material
    ACC = {}
    def acc(m, smooth=False):
        k = (m.name, smooth)
        if k not in ACC: ACC[k] = (m, smooth, [], [])
        return ACC[k][2], ACC[k][3]

    def abox(m, c, s, rz=0.0, rx=0.0, ry=0.0):
        """box of size s centred at c (deck z), rotated by Euler (rx, ry, rz)"""
        vs, fs = acc(m); k = len(vs)
        R_ = Euler((rx, ry, rz)).to_matrix()
        for dz in (-s[2]/2, s[2]/2):
            for dx, dy in ((-s[0]/2, -s[1]/2), (s[0]/2, -s[1]/2), (s[0]/2, s[1]/2), (-s[0]/2, s[1]/2)):
                p = R_ @ Vector((dx, dy, dz)); vs.append((c[0] + p.x, c[1] + p.y, c[2] + p.z + ZL))
        fs += [(k+3, k+2, k+1, k), (k+4, k+5, k+6, k+7), (k, k+1, k+5, k+4), (k+1, k+2, k+6, k+5), (k+2, k+3, k+7, k+6), (k+3, k, k+4, k+7)]

    def atube(m, p1, p2, r, n=8, r2=None, smooth=False):
        """closed cylinder (or frustum r -> r2) from p1 to p2"""
        a = Vector(p1); b = Vector(p2); d = b - a
        if d.length < 1e-6: return
        vs, fs = acc(m, smooth); k = len(vs)
        q = d.normalized().to_track_quat('Z', 'Y'); r2 = r if r2 is None else r2
        for rr, base in ((r, a), (r2, b)):
            for i in range(n):
                t = i*tau/n; p = q @ Vector((rr*cos(t), rr*sin(t), 0)); vs.append((base.x + p.x, base.y + p.y, base.z + p.z + ZL))
        fs += [(k+i, k+(i+1) % n, k+n+(i+1) % n, k+n+i) for i in range(n)]
        fs.append(tuple(k + n - 1 - i for i in range(n))); fs.append(tuple(k + n + i for i in range(n)))

    def atorus(m, c, rz, R, r, nu=18, nv=6):
        """a wheel: torus standing upright in the vertical plane of heading rz"""
        vs, fs = acc(m, True); k = len(vs)
        ux = Vector((cos(rz), sin(rz), 0)); uz = Vector((0, 0, 1)); nn = ux.cross(uz); C = Vector(c)
        for i in range(nu):
            a = i*tau/nu; d = ux*cos(a) + uz*sin(a)
            for j in range(nv):
                b = j*tau/nv; p = C + d*(R + r*cos(b)) + nn*(r*sin(b)); vs.append((p.x, p.y, p.z + ZL))
        for i in range(nu):
            for j in range(nv):
                fs.append((k + i*nv + j, k + ((i+1) % nu)*nv + j, k + ((i+1) % nu)*nv + (j+1) % nv, k + i*nv + (j+1) % nv))

    def aball(m, c, s, n=8):
        """low-poly ellipsoid (bags, globes, bulbs)"""
        vs, fs = acc(m, True); k = len(vs); rx, ry, rz = s; mm = max(3, n//2)
        vs.append((c[0], c[1], c[2] - rz + ZL))
        for j in range(1, mm):
            zz = -cos(j*pi/mm); rr = sin(j*pi/mm)
            for i in range(n): vs.append((c[0] + rx*rr*cos(i*tau/n), c[1] + ry*rr*sin(i*tau/n), c[2] + rz*zz + ZL))
        vs.append((c[0], c[1], c[2] + rz + ZL)); top = len(vs) - 1
        fs += [(k, k + 1 + (i+1) % n, k + 1 + i) for i in range(n)]
        for j in range(mm - 2):
            b = k + 1 + j*n
            for i in range(n): fs.append((b + i, b + (i+1) % n, b + (i+1) % n + n, b + i + n))
        b = k + 1 + (mm - 2)*n
        fs += [(b + i, b + (i+1) % n, top) for i in range(n)]

    def ablob(m, c, rx, ry, z, rot=0.0, n=16, jit=.32):
        """flat irregular puddle lying at height z"""
        vs, fs = acc(m); k = len(vs); ph = [RS.uniform(0, tau) for _ in range(3)]
        vs.append((c[0], c[1], z + ZL))
        for i in range(n):
            t = i*tau/n; f = 1 + jit*(.5*sin(2*t + ph[0]) + .3*sin(3*t + ph[1]) + .2*sin(5*t + ph[2]))
            x = rx*f*cos(t); y = ry*f*sin(t)
            vs.append((c[0] + x*cos(rot) - y*sin(rot), c[1] + x*sin(rot) + y*cos(rot), z + ZL))
        fs += [(k, k + 1 + i, k + 1 + (i+1) % n) for i in range(n)]

    WIRES = {}
    def wire(a, b, sag, r=.016, m=None, n=14):
        """a sagging wire from a to b (deck z); wires of one radius share one curve object"""
        m = m or WIRE_M; a = Vector(a); b = Vector(b); pts = []; r = round(r*1.8, 4)     # heavier than real: they must read from 50 m as ink strokes
        for i in range(n + 1):
            t = i/n; p = a.lerp(b, t); p.z -= sag*4*t*(1 - t); pts.append((p.x, p.y, p.z + ZL))
        WIRES.setdefault((m.name, round(r, 4)), (m, r, []))[2].append(pts)

    def bundle(a, b, sag, k=4, spread=.12, r=.016):
        """a loose bundle: k wires between nearly the same points, each with its own sag"""
        for i in range(k):
            o = Vector((RS.uniform(-spread, spread), RS.uniform(-spread, spread), RS.uniform(-spread, spread)))
            wire(Vector(a) + o, Vector(b) + o*.6, sag*RS.uniform(.75, 1.3), round(r*RS.choice((1.0, 1.3, 1.6)), 4))

    def text(txt, pos, size, m, face='-y', spacing=.9):
        rot = {'-y': (pi/2, 0, 0), '+y': (pi/2, 0, pi), '+x': (pi/2, 0, pi/2), '-x': (pi/2, 0, -pi/2)}[face]
        return label('Street sign text', txt, (pos[0], pos[1], pos[2] + ZL), size, m, rot, extrude=.004, spacing=spacing)

    # -------------------------------------------------------------- materials (P = keeps its colour)
    def pmatte(c, rough=.85):
        """a P surface with no specular: flat tops near the camera mirror the 1400 W road lamps straight into the lens otherwise"""
        k = 'P matte %s %s' % (c, rough)
        m = bpy.data.materials.get(k)
        if m is None:
            m = psolid(c, 0, rough).copy(); m.name = k
            ip = m.node_tree.nodes['Principled BSDF'].inputs
            for nm in ('Specular IOR Level', 'Specular'):
                if nm in ip: ip[nm].default_value = 0.0
        return m
    POLE_M = psolid('#5E6284', 0, .75); STEEL_P = psolid('#434A66', .5, .45); DARK = pmatte('#161A2C', .7)
    WIRE_M = psolid('#0B0D18', 0, .5); TRANS_M = psolid('#6E7896', .4, .45); INSUL_M = psolid('#D8D0C0', 0, .35)
    SLEEVE_Y = psolid('#D9B23A', 0, .5); SLEEVE_K = psolid('#1A1A22', 0, .5)
    PUD = psolid('#4E5468', 1.0, .08)                                       # a dark wet mirror: only the hot lights show in it
    BAR_R = psolid('#D8301E', 0, .45); BAR_W = psolid('#EDE6DA', 0, .45); CONE_M = psolid('#FF5A24', 0, .45)
    BAG_B = pmatte('#2A2F4A', .6); BAG_K = pmatte('#1C1F33', .6); BAG_W = pmatte('#3A3F5E', .6)        # no sheen: a 1400 W road lamp sits in every highlight
    BINS = [psolid(c, .2, .5) for c in ('#22384A', '#2C3658', '#243A3A')]
    CRATES = [psolid(c, 0, .6) for c in ('#7A5E26', '#2A4A3E', '#26406A', '#6E2C24', '#4E4636')]
    PAPERS = [pmatte(c, .8) for c in ('#B8B2A6', '#8E8A80', '#6E7280', '#8A2E2A', '#2E4A6A', '#A8862E', '#4E3E6E', '#A86A5A', '#9A9282')]
    FRAMES = [psolid(c, .4, .45) for c in ('#2E4A6A', '#6A6458', '#4E4270', '#7A2A2A', '#3A4A6A', '#5A6070')]
    BODIES = [psolid(c, .3, .35) for c in ('#A89E88', '#3E5A6A', '#5A6E8A', '#5A4E78', '#7A2E2A')]
    TYRE = psolid('#101218', 0, .6)
    LAMP_G = pneon('#FFB54A', 11)
    SIG_R = pneon('#FF3A24', 26); SIG_G = pneon('#3FE0B8', 18); SIG_A = pneon('#FFB54A', 22); SIG_OFF = psolid('#262838', .1, .3)
    BULBS = [pneon('#FFB54A', 12), pneon('#FF3A24', 10), pneon('#FFE7BE', 9), pneon('#FF9A2E', 11)]
    INK_D = psolid('#1B1622', 0, .5); INK_L = pneon('#FFF1DA', 3.5)
    INK_R = psolid('#C8281A', 0, .5)
    BOXCOL = [  # light-box colour, ink: warm only (amber, red, warm white, sodium); teal at most 1 in 8
        ('#FFF1DA', INK_R), ('#FFB54A', INK_D), ('#FF3A24', INK_L), ('#FF9A2E', INK_D),
        ('#FFB54A', INK_D), ('#FF3A24', INK_L), ('#FFF1DA', INK_D), ('#3FE0B8', psolid('#0E2A2A', 0, .5)),
    ]
    INKOF = dict(BOXCOL); INKOF['#FFE7BE'] = psolid('#1F3FA0', 0, .5)
    WORDS_ = ['BAR', 'TEA', 'INN', 'JAZZ', 'SNACK', 'CAFE', 'PAWN', 'CLINIC', 'HOTEL', 'BATHS', 'NOODLES', 'CURRY', 'DINER', 'GRILL',
              'COPY', 'POOL', 'DARTS', 'KARAOKE', 'VIDEO', 'RADIO', 'PARTS', 'TAPES', 'BOOKS', 'DELI', 'BEER', 'COFFEE',
              'SOUP', 'RICE', 'LAUNDRY', 'KEYS', 'SHOES', 'TAILOR', 'OPTICS', 'PHOTO', 'CLUB', 'LOUNGE', 'DISCO', 'BLUES', 'SOUL',
              'VINYL', 'CHIPS', 'DUMPLING', 'MARKET', 'OPEN', '24H', 'NIGHT', 'MOTEL', 'DATA', 'CODE', 'SURVEY', 'ARCHIVE', 'CORPUS',
              'STATS', 'LAB', 'MODEL', 'GAMES', 'REPAIR', 'TAXI', 'METRO', 'BAKERY', 'FISH', 'PHARMACY', 'DOCTOR', 'BILLIARDS']
    SHORT = [w_ for w_ in WORDS_ if 3 <= len(w_) <= 6]

    # -------------------------------------------------------------- light boxes
    def lightbox(x, y, z, w, h, d, col=None, word=None, face='-y', two=False, s=2.4, vertical=False):
        """one sign box centred at (x, y, z): dark frame, glowing panel and a word on the face(s); w = width along the face"""
        if col is None: col, ink = RS.choice(BOXCOL)
        else: ink = INKOF.get(col, INK_D)
        pm = pneon(col, s)
        faces = [face] + ([{'-y': '+y', '+y': '-y', '+x': '-x', '-x': '+x'}[face]] if two else [])
        if face in ('-y', '+y'): abox(DARK, (x, y, z), (w + .06, d, h + .06))
        else: abox(DARK, (x, y, z), (d, w + .06, h + .06))
        for f in faces:
            sg = -1 if f[0] == '-' else 1
            if f[1] == 'y':
                abox(pm, (x, y + sg*(d/2 + .006), z), (w, .012, h)); tp = (x, y + sg*(d/2 + .016), z)
            else:
                abox(pm, (x + sg*(d/2 + .006), y, z), (.012, w, h)); tp = (x + sg*(d/2 + .016), y, z)
            if word:
                if vertical:
                    ts = min(w*.72, h/(len(word)*.98)); text('\n'.join(word), tp, ts, ink, f, .88)
                else:
                    ts = min(h*.6, w/(max(len(word), 2)*.5)); text(word, tp, ts, ink, f)

    def blade_stack(xw, y, z0, n, out=1, w=.62, h=.42, d=.12, gap=.05, vertical_top=False):
        """a vertical stack of small light boxes hanging off a wall at x = xw, sticking out along +x (out=1) or -x; faces -y"""
        xc = xw + out*(w/2 + .14)
        for i in range(n):
            z = z0 + i*(h + gap) + h/2
            lightbox(xc, y, z, w, h, d, word=RS.choice(WORDS_), face='-y', two=True, s=RS.uniform(2.0, 2.8))
        zt = z0 + n*(h + gap)
        atube(STEEL_P, (xw, y, zt), (xc + out*w/2, y, zt), .022, 6)
        atube(STEEL_P, (xw, y, z0 - .03), (xc - out*w/2 + out*.02, y, z0 - .03), .018, 6)
        if vertical_top:                                   # a tall narrow box on top with the letters stacked
            wd = RS.choice(SHORT); hh = len(wd)*.34 + .2
            lightbox(xc, y, zt + .06 + hh/2, .36, hh, d, word=wd, face='-y', two=True, s=2.6, vertical=True)

    # -------------------------------------------------------------- utility poles
    FRONT_Y, BACK_Y = -2.32, 6.15
    POLES = {   # name: (x, y, height)
        'F1': (-11.0, FRONT_Y, 9.0), 'F2': (0.6, FRONT_Y, 9.0), 'F3': (12.6, FRONT_Y, 9.2), 'F4': (26.4, FRONT_Y, 9.0), 'F5': (38.6, FRONT_Y, 9.0),
        'B1': (-11.4, BACK_Y, 9.4), 'B2': (3.3, BACK_Y, 9.6), 'B3': (12.7, BACK_Y, 7.0), 'B4': (28.6, BACK_Y, 9.2), 'B5': (39.4, BACK_Y, 9.4),
    }
    ARM_X, ARM_Y = {}, {}      # insulator points: on the crossarms along x (wires across the street), on the short arm along y
    for nm, (x, y, H_) in POLES.items():
        atube(POLE_M, (x, y, .1), (x, y, H_), .17, 10, .115)
        atube(POLE_M, (x, y, H_), (x, y, H_ + .08), .115, 10, .06)
        atube(SLEEVE_Y, (x, y, .1), (x, y, 1.7), .185, 10)                    # yellow and black guard sleeve at the foot
        for zz in (.45, 1.0, 1.5): atube(SLEEVE_K, (x, y, zz), (x, y, zz + .14), .19, 10)
        pts = []
        for za, L in ((H_ - .35, 1.9), (H_ - 1.05, 1.5)):                     # crossarms along x read as a T from the camera
            abox(STEEL_P, (x, y, za), (L, .1, .1))
            for k in range(4):
                xi = x - L/2 + .15 + k*(L - .3)/3
                atube(INSUL_M, (xi, y, za + .05), (xi, y, za + .2), .035, 6); pts.append((xi, y, za + .2))
            atube(STEEL_P, (x - L/2 + .2, y, za - .02), (x, y, za - .5), .018, 4)
            atube(STEEL_P, (x + L/2 - .2, y, za - .02), (x, y, za - .5), .018, 4)
        ARM_X[nm] = pts
        zy = H_ - 1.75
        abox(STEEL_P, (x, y, zy), (.1, 1.2, .1))
        ARM_Y[nm] = [(x, y - .5, zy + .15), (x, y + .5, zy + .15), (x, y, zy + .1)]
        for yy in (y - .5, y + .5): atube(INSUL_M, (x, yy, zy + .05), (x, yy, zy + .18), .03, 6)
        for k in range(9):                                                    # step bolts
            zz = 2.2 + k*.55
            if zz > H_ - 2.0: break
            atube(STEEL_P, (x, y, zz), (x + (1 if k % 2 else -1)*.32, y, zz), .016, 4)
        abox(psolid('#2E6A9A', 0, .5), (x, y - .19, 2.05), (.22, .02, .3))   # address plate
        for k in range(RS.randint(1, 3)):                                     # bills round the pole
            a = RS.uniform(-pi, pi)
            abox(RS.choice(PAPERS), (x + .19*sin(a), y - .19*cos(a), RS.uniform(1.85, 2.1)), (.2, .015, .26), a, RS.uniform(-.1, .1))

    for nm in ('F2', 'B2', 'F4', 'B4'):                                       # transformer cans
        x, y, H_ = POLES[nm]; zt = H_ - 2.9
        abox(STEEL_P, (x, y - .05, zt - .45), (1.1, .1, .08))
        for sx_ in (-.32, .32):
            atube(TRANS_M, (x + sx_, y - .3, zt - .4), (x + sx_, y - .3, zt + .32), .21, 12, smooth=True)
            atube(DARK, (x + sx_, y - .3, zt + .32), (x + sx_, y - .3, zt + .38), .22, 12)
            for bx in (-.08, .08):
                atube(INSUL_M, (x + sx_ + bx, y - .3, zt + .38), (x + sx_ + bx, y - .3, zt + .55), .025, 6)
            wire((x + sx_, y - .3, zt + .55), (x + sx_*1.6, y, H_ - 1.05 + .2), .05, .01)
            wire((x + sx_, y - .3, zt - .1), (x, y - .17, zt - 1.1), .15, .012)

    for nm in ('F1', 'F3', 'F5', 'B2', 'B4', 'B1'):                           # round warm lamps on brackets, with a pool of light
        x, y, H_ = POLES[nm]; zl = 4.7; yo = .9 if y < 0 else -.9
        atube(STEEL_P, (x, y, zl + .2), (x, y + yo, zl + .45), .03, 6)
        atube(STEEL_P, (x, y + yo, zl + .45), (x, y + yo, zl + .3), .02, 6)
        aball(DARK, (x, y + yo, zl + .36), (.17, .17, .06), 10)
        aball(LAMP_G, (x, y + yo, zl + .2), (.15, .15, .15), 10)
        lamp('Street pole lamp', (x, y + yo, zl - .05 + ZL), lin('#FFB060'), 70, .15)

    for nm in POLES:                                                          # a narrow vertical light box on each pole
        x, y, H_ = POLES[nm]
        wd = RS.choice(SHORT); hh = len(wd)*.27 + .2; sx_ = .26 if RS.random() < .5 else -.26
        lightbox(x + sx_, y, 2.9 + hh/2, .3, hh, .08, RS.choice(['#FFB54A', '#FF3A24', '#FF9A2E']), wd, '-y', True, 2.0, True)
        atube(STEEL_P, (x, y, 2.8 + hh), (x + sx_, y, 2.8 + hh), .015, 4)
        if nm in ('F2', 'B1', 'B5'):                                          # and a flat one on the other side
            wd2 = RS.choice(SHORT); w2 = len(wd2)*.13 + .25
            lightbox(x - sx_*(.5 + w2)/.52, y, 2.55, w2, .34, .08, RS.choice(['#FFB54A', '#FF3A24']), wd2, '-y', True, 2.0)
            atube(STEEL_P, (x, y, 2.74), (x - sx_*(.5 + w2)/.26, y, 2.74), .015, 4)

    def pylon(x, y, n, z0=.5, w=.9, h=.62):
        """a free-standing sign tower: a steel post with a stack of light boxes, lit both sides, each a different shop"""
        abox(DARK, (x, y, WZ + .1), (.5, .5, .2))
        atube(STEEL_P, (x, y, WZ), (x, y, z0 + n*(h + .07) + .5), .07, 8)
        for i in range(n):
            z = z0 + i*(h + .07) + h/2 + .3; ww = w*RS.choice((1.0, .85, 1.15))
            lightbox(x, y - .12, z, ww, h, .16, word=RS.choice([w_ for w_ in WORDS_ if len(w_) <= 8]), face='-y', two=True, s=RS.uniform(2.1, 2.8))
        wd = RS.choice(SHORT)
        lightbox(x, y - .12, z0 + n*(h + .07) + .3 + len(wd)*.2 + .2, .42, len(wd)*.4 + .2, .16, word=wd, face='-y', two=True, s=2.6, vertical=True)

    # -------------------------------------------------------------- the wires
    def PX(nm, i): return Vector(ARM_X[nm][i])
    def PY(nm, i): return Vector(ARM_Y[nm][i])
    # in front of the arcade only one low cable runs along the street: higher wires would cross the PLAY sign in the 'under' view
    # (F2 stands right of the ARCADE blade for the same reason)
    bundle((POLES['F1'][0], FRONT_Y - .2, 5.6), (POLES['F2'][0], FRONT_Y - .2, 5.6), .6, 2, .06, .03)
    for nm in ('F1', 'F2'): abox(STEEL_P, (POLES[nm][0], FRONT_Y - .12, 5.6), (.12, .3, .1))
    for a, b in (('F2', 'F3'), ('F3', 'F4'), ('F4', 'F5'), ('B2', 'B3')):                    # along the street
        L = (PY(a, 0) - PY(b, 0)).length
        wire(PY(a, 0), PY(b, 0), .015*L + .25, .018); wire(PY(a, 1), PY(b, 1), .015*L + .3, .018)
        bundle(PY(a, 2) + Vector((0, 0, -.5)), PY(b, 2) + Vector((0, 0, -.5)), .03*L + .3, 3, .08, .03)
        wire(PX(a, 1), PX(b, 2), .012*L + .2, .014); wire(PX(a, 5), PX(b, 6), .014*L + .25, .014)
    for a, b in (('F1', 'B1'), ('F2', 'B2'), ('F3', 'B3'), ('F4', 'B4'), ('F5', 'B5'), ('F3', 'B2')):      # across the street
        for i in range(4): wire(PX(a, i), PX(b, i), RS.uniform(.4, .7), .015)
        wire(PX(a, 5), PX(b, 6), .9, .02); wire(PX(a, 4), PX(b, 7), 1.2, .016)
        wire(PY(a, 1), PX(b, 3), .8, .016); wire(PX(a, 7), PY(b, 0), 1.0, .016)       # a few that cross the others: the web
        bundle(PY(a, 2), PY(b, 2), 1.1, 2, .1, .026)
    for i, (ex, ez) in enumerate(((-0.2, 7.6), (0.6, 7.9), (1.4, 7.3))):                     # down the alley to the data hub
        wire(PX('B2', i), (ex, 17.75, ez), RS.uniform(.6, 1.0), .016)
    bundle(PY('B2', 2), (-1.75, 13.6, 6.0), .7, 3, .1, .02)
    bundle(PY('B2', 2), (-1.75, 9.8, 5.2), .5, 2, .1, .018)
    wire(PX('B2', 4), (2.0, 15.0, 8.6), .5, .014)
    wire(PX('B4', 2), (31.9, 9.0, 2.6), .3, .012); wire(PX('B5', 1), (38.7, 9.2, 2.6), .3, .012)       # service drops
    wire(PX('B4', 1), (25.2, 9.0, 3.5), .5, .012); wire(PX('B3', 3), (11.4, 8.4, 3.2), .25, .012)

    # -------------------------------------------------------------- traffic signals at the two crossings
    SIGP = psolid('#7A7F95', .4, .45)
    def signal(x, y, arm_to, lit, ped_face, ped_lit):
        """steel pole, an arm out to the lane edge, a horizontal three-lamp head lit on both sides, a pedestrian head"""
        H_ = 5.6
        atube(SIGP, (x, y, .1), (x, y, H_), .09, 8)
        atube(SIGP, (x, y, H_ - .3), (x, arm_to, H_ - .3), .06, 6)
        atube(SIGP, (x, y, H_ - 1.0), (x, y + (arm_to - y)*.5, H_ - .32), .03, 4)
        hy = arm_to
        abox(DARK, (x, hy, H_ - .7), (.34, 1.3, .38))
        abox(psolid('#20243A', .1, .5), (x, hy, H_ - .7), (.06, 1.6, .62))                # backplate
        for sx_ in (-1, 1):
            for k, c_ in enumerate(('G', 'A', 'R')):
                yy = hy - .4 + k*.4
                m_ = {'G': SIG_G, 'A': SIG_A, 'R': SIG_R}[c_] if lit == c_ else SIG_OFF
                aball(m_, (x + sx_*.17, yy, H_ - .7), (.05, .15, .15), 10)
                abox(DARK, (x + sx_*.25, yy, H_ - .53), (.16, .34, .03))                  # visors
        atube(SIGP, (x, hy, H_ - .55), (x, hy, H_ - .3), .02, 4)
        sg = -1 if ped_face == '-y' else 1
        abox(DARK, (x, y + sg*.2, 3.0), (.36, .26, .74))
        for k, c_ in enumerate(('G', 'R')):
            m_ = (SIG_G if c_ == 'G' else SIG_R) if ped_lit == c_ else SIG_OFF
            abox(m_, (x, y + sg*.34, 2.82 + k*.36), (.26, .02, .28))
        abox(psolid('#D9B23A', 0, .5), (x, y + sg*.12, 1.15), (.16, .12, .24))
    BLUE_S = psolid('#24489A', 0, .5); WHITE_S = pneon('#FFF1DA', 2.0)
    def street_name(x, y, z, w1, w2):
        """two blue street-name blades on a signal pole, one along each street"""
        abox(BLUE_S, (x + .62, y, z), (1.05, .04, .22)); text(w1, (x + .62, y - .03, z - .005), .12, WHITE_S, '-y')
        abox(BLUE_S, (x, y + .62*(1 if y < 3 else -1), z + .26), (.04, 1.05, .22))
        text(w2, (x - .03, y + .62*(1 if y < 3 else -1), z + .255), .12, WHITE_S, '-x')
    street_name(-1.7, -0.85, 4.25, 'KILN ST', 'ALDER WAY'); street_name(2.4, 5.95, 4.25, 'KILN ST', 'ALDER WAY')
    street_name(25.2, -0.85, 4.25, 'KILN ST', 'QUAY ROW'); street_name(29.6, 5.95, 4.25, 'KILN ST', 'QUAY ROW')
    signal(-1.7, -0.85, 0.15, 'G', '+y', 'R')
    signal(2.4, 5.95, 4.85, 'G', '-y', 'R')
    signal(25.2, -0.85, 0.15, 'R', '+y', 'G')
    signal(29.6, 5.95, 4.85, 'R', '-y', 'G')
    ORANGE = psolid('#E2702A', 0, .5)                                         # a round traffic mirror at the alley mouth
    atube(ORANGE, (-1.55, 7.35, .1), (-1.55, 7.35, 3.2), .05, 8)
    atube(DARK, (-1.55, 7.35, 3.25), (-1.33, 7.1, 3.25), .03, 4)
    atube(ORANGE, (-1.25, 7.0, 3.35), (-1.21, 6.96, 3.35), .36, 16)
    atube(psolid('#C8D0E8', 1.0, .05), (-1.27, 6.98, 3.35), (-1.29, 7.0, 3.35), .32, 16)

    # -------------------------------------------------------------- the alley: blade signs, shopfronts, shutters, bills
    blade_stack(-1.8, 8.05, 1.0, 3, 1)                  # off the arcade's side wall (the wall the camera sees)
    blade_stack(-1.8, 10.35, 1.2, 2, 1, vertical_top=True)
    blade_stack(-1.8, 12.75, 4.6, 3, 1)
    blade_stack(2.6, 9.25, 1.1, 3, -1)                  # off the capsule lobby wall
    blade_stack(2.6, 11.75, .9, 3, -1)
    blade_stack(2.6, 13.8, 1.0, 2, -1, vertical_top=True)

    # a big painted gantry sign hung across the alley, under the wires: one bold warm word instead of more small boxes
    GY, GZ_ = 10.7, 5.05
    lightbox(.4, GY, GZ_, 3.6, .8, .16, '#FF3A24', 'NIGHT MARKET', '-y', True, 2.2)
    for xx in (-1.8, 2.6):
        atube(STEEL_P, (xx, GY, GZ_ + .5), (.4 + (1.55 if xx > 0 else -1.55), GY, GZ_ + .5), .035, 6)          # arms out of the two walls
        atube(STEEL_P, (xx, GY, GZ_ - .15), (.4 + (1.2 if xx > 0 else -1.2), GY, GZ_ + .48), .02, 4)            # struts
    for xx in (-1.05, 1.85): atube(DARK, (xx, GY, GZ_ + .33), (xx, GY, GZ_ + .5), .012, 4)
    abox(DARK, (.4, GY, GZ_ - .38), (3.7, .18, .06))                                                       # a lip with a row of bulbs
    for k in range(13): aball(BULBS[k % 2 * 3], (-1.35 + k*.29, GY - .1, GZ_ - .45), (.045, .045, .05), 6)

    def shutter(x, y0, y1, z0, z1, sg):
        """closed roller shutter on a wall facing +x (sg=1) or -x (sg=-1)"""
        for k in range(int((z1 - z0)/.11)):
            abox(psolid('#707A96', .5, .45) if k % 2 else psolid('#545C78', .5, .5), (x + sg*.03, (y0 + y1)/2, z0 + .055 + k*.11), (.03, y1 - y0, .1))
        abox(DARK, (x + sg*.13, (y0 + y1)/2, z1 + .16), (.26, y1 - y0 + .12, .32))
        for yy in (y0, y1): abox(DARK, (x + sg*.05, yy, (z0 + z1)/2), (.08, .07, z1 - z0))
        for k in range(RS.randint(1, 3)):
            abox(RS.choice(PAPERS), (x + sg*.05, RS.uniform(y0 + .3, y1 - .3), RS.uniform(z0 + .5, z1 - .4)), (.01, RS.uniform(.25, .4), RS.uniform(.3, .5)), 0, RS.uniform(-.1, .1))

    def awning(x, y0, y1, z, depth, sg, c1, c2):
        """striped canvas awning on a wall facing +x (sg=1) or -x (sg=-1)"""
        ang = radians(24); n = max(2, int((y1 - y0)/.3))
        for k in range(n):
            yy = y0 + (k + .5)*(y1 - y0)/n; m_ = c1 if k % 2 == 0 else c2
            abox(m_, (x + sg*depth/2*cos(ang), yy, z - depth/2*sin(ang)), (depth, (y1 - y0)/n, .04), 0, 0, sg*ang)
            abox(m_, (x + sg*depth*cos(ang), yy, z - depth*sin(ang) - .1), (.02, (y1 - y0)/n, .2))

    def shopfront(x, y0, y1, sg, glow, word, c1, c2):
        """a lit shop window with an awning and a small light box above, on a wall facing +x or -x"""
        abox(pneon(glow, 1.4), (x + sg*.02, (y0 + y1)/2, 1.25), (.02, y1 - y0 - .2, 1.9))
        for yy in (y0 + .1, (y0 + y1)/2, y1 - .1): abox(DARK, (x + sg*.04, yy, 1.25), (.05, .06, 1.9))
        abox(DARK, (x + sg*.04, (y0 + y1)/2, 2.24), (.05, y1 - y0, .08))
        awning(x, y0, y1, 2.75, .85, sg, c1, c2)
        col = RS.choice(['#FFF1DA', '#FFB54A', '#FF9A2E'])
        lightbox(x + sg*.1, (y0 + y1)/2, 3.08, y1 - y0 - .3, .38, .12, col, word, '+x' if sg > 0 else '-x', False, 2.2)

    AWN = [(psolid('#A82A1E', 0, .6), psolid('#C8BCA8', 0, .6)), (psolid('#24463E', 0, .6), psolid('#B8AE98', 0, .6)),
           (psolid('#2E3C7A', 0, .6), psolid('#B8A880', 0, .6)), (psolid('#6A1E2A', 0, .6), psolid('#C0B09A', 0, .6))]
    shutter(-1.8, 8.55, 9.95, .12, 2.3, 1)
    shopfront(-1.8, 10.9, 12.5, 1, '#FFC27A', 'CURRY', *AWN[0])
    shutter(-1.8, 13.0, 13.9, .12, 2.2, 1)
    shopfront(-2.8, 14.6, 16.4, 1, '#FFE2B8', 'DUMPLING', *AWN[1])
    abox(pneon('#FFD9A0', 1.4), (2.58, 10.4, 1.25), (.02, 1.3, 1.9))       # a lit window on the far wall, for its light

    def bills(face, plane, u0, u1, z0, z1, n):
        """layered posters and bills on a wall: face '+x', '-x' or '-y'"""
        for k in range(n):
            u = RS.uniform(u0, u1); z = RS.uniform(z0, z1); w_ = RS.uniform(.25, .6); h_ = w_*RS.uniform(1.1, 1.5)
            m_ = RS.choice(PAPERS); off = .012 + k*.0015; tl = RS.uniform(-.12, .12)
            if face == '-y': abox(m_, (u, plane - off, z), (w_, .008, h_), 0, 0, tl)
            else:
                sg = 1 if face == '+x' else -1
                abox(m_, (plane + sg*off, u, z), (.008, w_, h_), 0, tl, 0)
    bills('+x', -1.8, 7.8, 8.45, .6, 2.4, 6)
    bills('+x', -2.8, 16.5, 16.7, .7, 2.2, 3)

    for k, yy in enumerate((16.95, 17.6)):                                    # vending machines facing into the alley
        abox(DARK, (-2.45, yy, 1.0), (.7, .6, 1.9))
        abox(pneon('#FFF1DA', 2.4), (-2.09, yy, 1.25), (.02, .5, 1.0))
        for j in range(4): abox(pneon(RS.choice(['#FF3A24', '#FFB54A', '#FFF1DA']), 3.0), (-2.08, yy - .18 + j*.12, 1.62), (.02, .08, .14))
        abox(pneon('#FF3A24' if k else '#FFB54A', 4), (-2.09, yy, 1.9), (.02, .5, .12))

    # -------------------------------------------------------------- standing sidewalk signs (lit both sides)
    for (x, y, f) in ((-9.95, 7.05, '-y'), (-0.95, 7.0, '-y'), (8.35, 7.25, '-y'),
                      (25.75, 7.0, '-y'), (31.1, 7.25, '-y'), (1.9, 16.6, '-y'),
                      (-6.3, -2.45, '+x'), (19.6, -2.45, '-x'), (28.1, -2.5, '-x')):
        abox(DARK, (x, y, .18), (.5, .34, .12))
        wd = RS.choice([w_ for w_ in WORDS_ if len(w_) <= 7])
        lightbox(x, y, .78, .44, 1.0, .26, word=wd, face=f, two=True, s=2.3, vertical=len(wd) <= 4)

    pylon(-11.55, 7.1, 5)                               # a sign tower at the left end of the back walkway
    pylon(35.7, -2.55, 4, .3, .8, .56)                  # and one in the foreground, on the front walkway

    def hanging(x, y, ztop, w, h, word, col=None):
        """a light box hung on two rods under an awning or an overhang, lit both sides"""
        lightbox(x, y, ztop - .12 - h/2, w, h, .1, col, word, '-y', True, 2.3)
        for dx in (-w*.38, w*.38): atube(DARK, (x + dx, y, ztop), (x + dx, y, ztop - .14), .012, 4)
    for x, w, word, c_ in ((-9.7, 1.3, 'TOKENS', '#FFB54A'), (-6.9, 1.5, 'HI SCORE', '#FF3A24'), (-4.2, 1.25, 'PRIZES', '#FFF1DA')):   # under the arcade awning
        hanging(x, 6.66, 3.62, w, .4, word, c_)
    for x, w, word, c_ in ((4.1, 1.2, 'LOBBY', '#FFF1DA'), (6.7, 1.3, 'LAUNDRY', '#FF9A2E')):                                  # under the capsules
        hanging(x, 7.47, 3.35, w, .36, word, c_)

    # -------------------------------------------------------------- road works round pole F3 on the front walkway
    def barrier(c, rz, L=1.3):
        """a red and white striped barrier on two A-frame legs, with an amber lamp on top"""
        x, y = c; ca, sa = cos(rz), sin(rz); n = 6
        for k in range(n):
            t = -L/2 + (k + .5)*L/n
            for zz in (.62, .98):
                abox(BAR_R if (k + (zz > .8)) % 2 == 0 else BAR_W, (x + ca*t, y + sa*t, zz), (L/n, .05, .2), rz)
        for t in (-L/2 + .08, L/2 - .08):
            for sd in (-1, 1):
                atube(DARK, (x + ca*t, y + sa*t, 1.08), (x + ca*t - sa*sd*.28, y + sa*t + ca*sd*.28, .13), .02, 4)
        aball(pneon('#FFB54A', 18), (x + ca*(L/2 - .1), y + sa*(L/2 - .1), 1.2), (.07, .07, .09), 8)
    barrier((11.6, -0.95), 0.0); barrier((13.0, -0.95), 0.0); barrier((14.4, -0.95), 0.0)
    barrier((10.85, -1.75), pi/2); barrier((15.15, -1.75), pi/2)
    abox(psolid('#0A0B12', 0, .9), (12.6, -1.5, .125), (1.5, .8, .01))                    # the open pit
    abox(psolid('#3A3448', 0, .9), (12.6, -1.9, .14), (1.7, .06, .05)); abox(psolid('#3A3448', 0, .9), (12.6, -1.1, .14), (1.7, .06, .05))
    aball(psolid('#4A3E3A', 0, .95), (11.4, -1.6, .2), (.4, .3, .18), 8)                 # spoil heap
    abox(psolid('#C9A43A', .2, .5), (14.4, -2.2, .42), (.8, .5, .55))                    # generator
    abox(DARK, (14.4, -2.2, .74), (.6, .3, .08))
    for x in (10.3, 15.75, 16.4, 9.75):                                                     # cones along the kerb
        abox(DARK, (x, -0.82, .14), (.34, .34, .04))
        atube(CONE_M, (x, -0.82, .16), (x, -0.82, .82), .14, 10, .03)
        atube(BAR_W, (x, -0.82, .45), (x, -0.82, .56), .1, 10, .085)
    atube(DARK, (14.9, -1.4, .13), (14.9, -1.4, 2.0), .025, 4)                             # a work light on a stand
    abox(pneon('#FFF1DA', 12), (14.75, -1.4, 2.0), (.08, .3, .2), 0, 0, radians(-40))
    lamp('Works light', (14.6, -1.4, 1.9 + ZL), lin('#FFE6C0'), 60, .1)
    abox(BAR_W, (16.0, -1.85, .95), (.06, .7, .6)); abox(BAR_R, (16.0, -1.85, .95), (.065, .62, .08))   # the WORKS board
    text('WORKS', (16.04, -1.85, 1.12), .17, BAR_R, '+x')
    atube(DARK, (16.0, -2.1, .13), (16.0, -2.1, .65), .02, 4); atube(DARK, (16.0, -1.6, .13), (16.0, -1.6, .65), .02, 4)
    YEL = psolid('#E8B830', 0, .5); AX_, AY_ = 17.95, -1.0                                # a lit arrow board on a stand
    for xx in (AX_ - .4, AX_ + .4): atube(DARK, (xx, AY_, WZ), (xx, AY_, 1.0), .025, 4)
    abox(DARK, (AX_, AY_, 1.25), (1.05, .05, .52))
    abox(YEL, (AX_, AY_ + .03, 1.25), (.98, .02, .45))                                     # yellow on the street side
    CHEV = pneon('#FFB54A', 7)
    for k in range(3):                                                                      # three lit chevrons pointing left, both sides
        xx = AX_ - .3 + k*.27
        for yy in (AY_ - .035, AY_ + .045):
            abox(CHEV, (xx + .04, yy, 1.33), (.06, .012, .2), 0, -.7, 0); abox(CHEV, (xx + .04, yy, 1.17), (.06, .012, .2), 0, .7, 0)
    for xx in (AX_ - .47, AX_ + .47): aball(pneon('#FFB54A', 18), (xx, AY_, 1.58), (.06, .06, .07), 6)
    figure(13.9, -1.55, -0.5, '#2B2F36', 1.74, None, '#FFB54A', z=ZL + .12)
    figure(12.0, -1.95, 0.9, '#33302B', 1.7, None, '#FFB54A', z=ZL + .12)

    # -------------------------------------------------------------- bicycles and scooters (own designs)
    def bike(x, y, rz, fm=None, z0=0.0):
        """a plain city bike with a front basket (numbers are for the walkway top; z0 shifts it)"""
        fm = fm or RS.choice(FRAMES); ca, sa = cos(rz), sin(rz)
        def at(u, z): return (x + ca*u, y + sa*u, z + z0)
        R_ = .32
        for u in (-.52, .52): atorus(TYRE, at(u, R_ + .13), rz, R_, .028, 16, 5)
        bb, seat, head = at(-.05, .43), at(-.2, .95), at(.38, .92)
        atube(fm, at(-.52, R_ + .13), bb, .022, 5); atube(fm, at(-.52, R_ + .13), seat, .02, 5)
        atube(fm, bb, seat, .025, 5); atube(fm, bb, head, .026, 5)
        atube(fm, head, at(.52, R_ + .13), .02, 5)
        atube(DARK, head, at(.35, 1.08), .018, 4)
        hb = at(.35, 1.1)
        atube(DARK, (hb[0] - sa*.25, hb[1] + ca*.25, hb[2]), (hb[0] + sa*.25, hb[1] - ca*.25, hb[2]), .016, 4)
        abox(DARK, at(-.2, 1.0), (.24, .1, .05), rz)
        abox(STEEL_P, at(.62, .98), (.3, .3, .2), rz)                                      # basket
        abox(fm, at(-.6, .78), (.36, .12, .025), rz)                                       # rear rack

    def scooter(x, y, rz, bm=None, z0=.13):
        """a small step-through scooter: rounded body, leg shield, small wheels, round lamp"""
        bm = bm or RS.choice(BODIES); ca, sa = cos(rz), sin(rz)
        def at(u, z): return (x + ca*u, y + sa*u, z + z0)
        for u in (-.55, .58): atorus(TYRE, at(u, .22), rz, .16, .07, 14, 6)
        aball(bm, at(-.35, .55), (.42, .22, .26), 10)
        abox(bm, at(.05, .3), (.6, .3, .07), rz)
        abox(bm, at(.42, .62), (.12, .36, .7), rz, 0, radians(-14))
        abox(DARK, at(-.32, .84), (.6, .26, .1), rz)
        hb = at(.6, 1.05)
        atube(STEEL_P, at(.5, .3), hb, .03, 5)
        atube(DARK, (hb[0] - sa*.3, hb[1] + ca*.3, hb[2]), (hb[0] + sa*.3, hb[1] - ca*.3, hb[2]), .02, 4)
        aball(bm, at(.62, .98), (.14, .18, .1), 8)
        abox(pneon('#FFF1DA', 6), at(.74, .98), (.03, .12, .08), rz)
        abox(pneon('#FF3A24', 6), at(-.78, .55), (.03, .14, .05), rz)
    for x in (-8.95, -8.4, -6.65, -6.1, -5.55):
        bike(x, -2.35, pi/2 + .55 + RS.uniform(-.08, .08))
    for x in (21.2, 22.25, 23.3):
        scooter(x, -2.25, pi/2 + .7 + RS.uniform(-.1, .1))
    for x in (29.4, 29.95, 30.5, 31.05):
        bike(x, -2.35, pi/2 + .6 + RS.uniform(-.08, .08))
    for x in (5.75, 6.3, 6.85):
        bike(x, 7.05, -pi/2 + .6 + RS.uniform(-.08, .08))
    scooter(1.9, 7.6, pi/2 + .3, None, .02)
    scooter(-1.0, 16.6, pi/2 - .2, None, .02)
    bike(1.9, 12.6, pi/2 + .1, None, -.09); bike(-1.1, 11.3, -pi/2 + .15, None, -.09)

    def trike(x, y, rz, z0=WZ):
        """a cargo tricycle: one wheel in front, two behind under a closed box with a faded word"""
        ca, sa = cos(rz), sin(rz)
        def at(u, v, z): return (x + ca*u - sa*v, y + sa*u + ca*v, z + z0)
        atorus(TYRE, at(.75, 0, .3), rz, .26, .03, 14, 5)
        for v in (-.38, .38): atorus(TYRE, at(-.55, v, .3), rz, .26, .03, 14, 5)
        abox(psolid('#3A4C6A', .2, .55), at(-.5, 0, .82), (.95, .9, .75), rz)
        abox(psolid('#C9C2B0', 0, .7), at(-.5, -.455, .86), (.7, .01, .22), rz)
        text('PARCELS', at(-.5, -.465, .86), .09, INK_D, '-y')
        atube(psolid('#3A4C6A', .2, .55), at(-.02, 0, .55), at(.6, 0, 1.0), .03, 5)
        atube(DARK, at(.6, 0, 1.0), at(.72, 0, .3), .022, 4)
        atube(DARK, at(.62, -.28, 1.08), at(.62, .28, 1.08), .016, 4)
        abox(DARK, at(.05, 0, .95), (.24, .12, .05), rz)
    trike(14.5, 7.05, 0.0)

    # -------------------------------------------------------------- crates, bins, bags
    def bin_(x, y, m_=None, z0=WZ):
        m_ = m_ or RS.choice(BINS)
        atube(m_, (x, y, z0), (x, y, z0 + .83), .3, 12, .33, smooth=True)
        atube(DARK, (x, y, z0 + .83), (x, y, z0 + .9), .35, 12)
    def bags(x, y, n, spread=.5, z0=WZ):
        for k in range(n):
            m_ = RS.choice([BAG_B, BAG_B, BAG_W, BAG_K]); s_ = RS.uniform(.2, .32)
            aball(m_, (x + RS.uniform(-spread, spread), y + RS.uniform(-spread*.6, spread*.6), z0 + s_*.8 + (k > n*.6)*.25), (s_, s_*.9, s_*.85), 8)
    def crates(x, y, n, rz=0.0, z0=WZ):
        for k in range(n):
            abox(RS.choice(CRATES), (x + RS.uniform(-.04, .04), y + RS.uniform(-.04, .04), z0 + .17 + k*.34), (.5, .36, .32), rz + RS.uniform(-.1, .1))
    bin_(-3.75, -2.4); bin_(-3.1, -2.45, BINS[1]); bags(-4.6, -1.9, 7, .45)               # a rubbish point by the bike rack
    bags(-10.6, -1.95, 4, .35)
    crates(7.95, -2.45, 3); crates(8.5, -2.5, 2, .3); bin_(4.4, -2.5)                     # by the noodle cart
    crates(11.95, 7.25, 4); crates(12.15, 6.8, 2, .4); bin_(-11.0, 7.15)
    bags(-1.3, 14.6, 6, .35, .01); bin_(2.1, 16.6, None, .01); bin_(2.15, 17.25, BINS[2], .01)
    crates(-1.35, 9.95, 3, .2, .01); crates(2.15, 8.6, 2, 0, .01)
    bags(39.0, 7.3, 4, .3); bin_(38.0, -2.45); bags(25.7, -2.1, 3, .3)

    # -------------------------------------------------------------- wear and tear: a bin on its side, a fallen cone, a leaning sign
    atube(BINS[0], (38.0, 7.25, WZ + .3), (37.4, 6.85, WZ + .3), .3, 12, .33, smooth=True)
    bags(37.0, 6.35, 3, .25)
    for k in range(5): abox(RS.choice(PAPERS[:3]), (37.0 + RS.uniform(-.5, .4), 6.4 + RS.uniform(-.2, .25), WZ + .005), (.2, .14, .006), RS.uniform(0, pi))
    atube(CONE_M, (18.7, -1.45, WZ + .14), (19.3, -1.2, WZ + .1), .14, 10, .03)          # a cone knocked over
    atube(SIGP, (-10.2, -0.85, WZ), (-10.05, -0.6, 2.4), .03, 6)                          # a post leaning out over the kerb
    abox(psolid('#E8E0D0', 0, .5), (-10.03, -0.57, 2.5), (.5, .03, .5), 0, .12, .1)
    abox(BAR_R, (-10.03, -0.59, 2.5), (.36, .03, .06), 0, .12, .1)

    # -------------------------------------------------------------- puddles that mirror the lights
    WALK_Z, ROAD_Z, PLAZA_Z = .126, .011, .066
    for (x, y, rx, ry, z) in ((-9.8, -1.3, .9, .35, WALK_Z), (-1.0, -2.0, .7, .3, WALK_Z), (-3.0, -1.55, .9, .3, WALK_Z), (-0.2, -1.7, .7, .28, WALK_Z),
                              (5.3, -2.0, .8, .3, WALK_Z), (25.9, -2.0, .7, .3, WALK_Z), (27.0, 5.15, 1.3, .25, ROAD_Z), (3.6, -1.1, 1.1, .32, WALK_Z), (17.6, -1.2, .9, .4, WALK_Z),
                              (23.8, -1.0, .8, .3, WALK_Z), (35.6, -1.5, 1.0, .38, WALK_Z),
                              (-7.6, 6.35, 1.5, .42, WALK_Z), (-4.0, 6.5, 1.1, .38, WALK_Z), (4.3, 6.45, 1.2, .4, WALK_Z), (9.6, 6.3, 1.3, .42, WALK_Z),
                              (16.8, 6.3, 1.1, .35, WALK_Z), (24.0, 6.45, 1.2, .4, WALK_Z), (34.8, 6.4, 1.4, .42, WALK_Z),
                              (-6.0, -0.25, 1.3, .2, ROAD_Z), (8.0, -0.2, 1.6, .22, ROAD_Z), (19.0, -0.25, 1.2, .2, ROAD_Z), (33.0, -0.2, 1.4, .22, ROAD_Z),
                              (-3.0, 5.15, 1.5, .25, ROAD_Z), (11.0, 5.1, 1.2, .25, ROAD_Z), (22.0, 5.15, 1.4, .22, ROAD_Z), (36.5, 5.1, 1.1, .22, ROAD_Z),
                              (0.3, 8.4, .8, .5, ROAD_Z), (0.6, 11.6, .6, .9, ROAD_Z), (0.0, 14.2, .7, .5, ROAD_Z), (0.8, 16.4, .5, .6, ROAD_Z),
                              (26.8, 8.6, 1.2, .5, PLAZA_Z), (21.0, 14.6, .9, .6, PLAZA_Z), (37.0, 13.6, .8, .5, PLAZA_Z)):
        ablob(PUD, (x, y), rx, ry, z, RS.uniform(-.25, .25))

    # -------------------------------------------------------------- strings of bulbs
    def bulbs(a, b, sag, n, cols=(0, 2)):
        a = Vector(a); b = Vector(b)
        wire(a, b, sag, .008)
        for i in range(1, n):
            t = i/n; p = a.lerp(b, t); p.z -= sag*4*t*(1 - t)
            aball(BULBS[cols[i % len(cols)]], (p.x, p.y, p.z - .07), (.06, .06, .07), 6)
    bulbs((-1.8, 7.55, 4.75), (2.55, 7.45, 4.95), .35, 12, (0, 1))
    bulbs((-1.8, 9.9, 3.5), (2.55, 10.6, 3.7), .3, 11, (2, 0))
    bulbs((-1.8, 14.3, 3.6), (2.55, 13.9, 3.4), .3, 11, (3, 2))
    xf2, yf2, _ = POLES['F2']; xf3, yf3, _ = POLES['F3']; xf4, yf4, _ = POLES['F4']
    bulbs((xf2, yf2, 3.3), (6.5, -1.3, 3.1), .45, 30, (0, 2))              # low over the walkway, under the trails in the picture
    bulbs((6.5, -1.3, 3.1), (xf3, yf3, 3.2), .4, 18, (2, 0))
    bulbs((28.5, 6.45, 2.45), (33.4, 5.74, 2.95), .35, 14, (0, 1))       # from the food stall to the next globe post

    # -------------------------------------------------------------- low coloured light on the walkway and the lower walls
    lamp('Street glow', (17.0, 6.7, 1.8 + ZL), lin('#FF5A3A'), 110, .4)

    # -------------------------------------------------------------- a night food stall in the plaza between the lift and the kiosk
    def stall(cx, cy, word):
        """a hand cart turned into a food stall: wooden body on two cart wheels, a counter to the street, a striped canopy,
        a cloth valance, paper lanterns along the front, a pot with steam, stools and a light box on the roof"""
        WOOD = psolid('#7A4632', 0, .7); WOOD2 = psolid('#5A3426', 0, .75); BOARD = psolid('#D8C8A0', 0, .6)
        z0 = WZ
        abox(WOOD, (cx, cy + .15, z0 + .5), (2.1, .85, .8))                               # body
        for k in range(5): abox(WOOD2, (cx - .84 + k*.42, cy - .275, z0 + .5), (.05, .02, .76))   # planks
        abox(BOARD, (cx, cy - .12, z0 + .93), (2.4, .62, .06))                            # counter
        abox(pneon('#FFB54A', 3.2), (cx, cy - .42, z0 + .87), (2.3, .02, .05))           # warm strip under the counter edge
        for sx_ in (-1.12, 1.12): atorus(WOOD2, (cx + sx_, cy + .2, z0 + .42), pi/2, .4, .04, 16, 5)   # cart wheels
        for sx_ in (-1.12, 1.12):
            for sy_ in (-.36, .5): atube(DARK, (cx + sx_, cy + sy_, z0 + .96), (cx + sx_, cy + sy_, z0 + 2.45), .035, 6)
        c1, c2 = AWN[0]
        for k in range(9):                                                                # striped canopy, low edge to the street
            abox(c1 if k % 2 == 0 else c2, (cx - 1.2 + (k + .5)*2.7/9 - .15, cy + .05, z0 + 2.55), (2.7/9, 1.45, .05), 0, -.16, 0)
        IND = psolid('#2A2F6A', 0, .7)
        for k in range(6):                                                                # cloth valance in short strips
            abox(IND if k % 2 == 0 else psolid('#33397A', 0, .7), (cx - 1.1 + (k + .5)*2.2/6, cy - .67, z0 + 2.22), (2.2/6 - .03, .02, .42))
        for k in range(6):                                                                # paper lanterns along the front
            col = ('#FFB54A', '#FF3A24', '#FFE7BE')[k % 3]
            aball(pneon(col, 9), (cx - 1.2 + k*.48, cy - .78, z0 + 1.82), (.13, .13, .17), 8)
            atube(DARK, (cx - 1.2 + k*.48, cy - .78, z0 + 1.99), (cx - 1.2 + k*.48, cy - .78, z0 + 2.12), .008, 4)
        atube(STEEL_P, (cx + .55, cy + .1, z0 + .96), (cx + .55, cy + .1, z0 + 1.3), .24, 12, smooth=True)   # the pot
        atube(STEEL_P, (cx - .3, cy + .12, z0 + .96), (cx - .3, cy + .12, z0 + 1.12), .18, 10)
        for k in range(3): abox(BOARD if k % 2 else psolid('#C9A43A', 0, .6), (cx - .75 + k*.18, cy + .15, z0 + 1.0), (.14, .2, .08))
        for sx_ in (-.75, 0.0, .75):                                                      # stools on the street side
            atube(DARK, (cx + sx_, cy - .75, z0), (cx + sx_, cy - .75, z0 + .5), .025, 4)
            atube(psolid('#C8381E', 0, .5), (cx + sx_, cy - .75, z0 + .5), (cx + sx_, cy - .75, z0 + .56), .16, 10)
        lightbox(cx, cy + .2, z0 + 3.0, 1.7, .44, .14, '#FFE7BE', word, '-y', True, 2.6)  # roof sign
        for sx_ in (-.6, .6): atube(DARK, (cx + sx_, cy + .2, z0 + 2.6), (cx + sx_, cy + .2, z0 + 2.78), .02, 4)
        lamp('Stall light', (cx, cy - .2, z0 + 1.75 + ZL), lin('#FFB060'), 90, .3)
        figure(cx - .45, cy - 1.05, pi + .15, COATS[2], 1.74, None, None, z=ZL + WZ)
        figure(cx + .65, cy - 1.1, pi - .2, COATS[5], 1.66, None, '#FF3A24', z=ZL + WZ)
    stall(27.2, 7.35, 'SKEWERS')

    # -------------------------------------------------------------- black bags piled at the pole feet, litter everywhere
    for (x, y, n) in ((POLES['F1'][0] - .4, POLES['F1'][1] + .3, 5), (POLES['F2'][0] - .5, POLES['F2'][1] + .25, 6),
                      (POLES['F4'][0] + .5, POLES['F4'][1] + .3, 5), (POLES['F5'][0] + .45, POLES['F5'][1] + .3, 4),
                      (POLES['B1'][0] + .5, POLES['B1'][1] + .5, 4), (POLES['B5'][0] - .5, POLES['B5'][1] + .45, 5),
                      (25.75, -1.25, 4), (-2.2, -0.95, 3)):
        for k in range(n):
            m_ = RS.choice([BAG_K, BAG_K, BAG_K, BAG_B, BAG_W]); s_ = RS.uniform(.2, .3)
            aball(m_, (x + RS.uniform(-.35, .35), y + RS.uniform(-.22, .22), WZ + s_*.8 + (k >= n - 2)*.24), (s_, s_*.9, s_*.85), 8)
    LITTER = PAPERS[:3]*2 + [pmatte(c, .85) for c in ('#5A5E6E', '#44485A', '#6A6458', '#34384A')]*3 + PAPERS[3:5]
    def litter(x0, x1, y0, y1, z, n):
        for _ in range(n):
            w_ = RS.uniform(.1, .3)
            abox(RS.choice(LITTER), (RS.uniform(x0, x1), RS.uniform(y0, y1), z), (w_, w_*RS.uniform(.6, 1.3), .006), RS.uniform(0, pi))
    litter(-11.6, 39.6, -2.6, -.75, WZ + .004, 40)          # front walkway (kept sparse: the plane nearest the camera reads dark)
    litter(-11.6, 39.6, 5.7, 7.5, WZ + .004, 30)             # back walkway
    litter(-11.8, 39.8, -.48, .22, .014, 22)                 # gutters, kept off the lanes
    litter(-11.8, 39.8, 4.82, 5.45, .014, 25)
    litter(-1.6, 2.4, 7.7, 17.5, .014, 30)                   # the alley

    # -------------------------------------------------------------- globe lamps along the back kerb, and a bus shelter
    GLOBE = pneon('#FF9A2E', 8)
    BANNERS = [(psolid('#9A2A1E', 0, .65), 'NIGHT\nFAIR'), (psolid('#24463E', 0, .65), 'KILN\nST'), (psolid('#2E3C7A', 0, .65), 'OPEN\nLATE'),
               (psolid('#6A1E2A', 0, .65), 'LIVE\nMUSIC'), (psolid('#9A2A1E', 0, .65), 'NIGHT\nFAIR'), (psolid('#24463E', 0, .65), 'KILN\nST'),
               (psolid('#2E3C7A', 0, .65), 'FOOD\nWEEK')]
    BAN_I = [0]; BAN_INK = psolid('#F2EADA', 0, .6)
    for x in (-8.3, -4.6, 0.3, 7.4, 20.4, 33.4, 36.8):        # none in front of the lot: the '?' stays the brightest thing there
        y = 5.74
        atube(DARK, (x, y, WZ), (x, y, .5), .1, 8, .07)                                 # foot
        atube(DARK, (x, y, .5), (x, y, 3.05), .045, 6)
        for zz in (1.2, 2.2): atube(DARK, (x, y, zz), (x, y, zz + .06), .07, 8)          # collars
        atube(DARK, (x, y, 3.05), (x, y, 3.12), .1, 8, .13)                              # cup
        aball(GLOBE, (x, y, 3.32), (.21, .21, .21), 10)
        aball(DARK, (x, y, 3.55), (.06, .06, .04), 6)                                    # finial
        bc, bw = BANNERS[BAN_I[0] % len(BANNERS)]; BAN_I[0] += 1                           # a cloth banner on two arms
        sd = 1 if x < 14 else -1
        for zz in (1.55, 2.85): atube(STEEL_P, (x, y, zz), (x + sd*.62, y, zz), .015, 4)
        abox(bc, (x + sd*.36, y, 2.2), (.5, .025, 1.25))
        abox(SLEEVE_K, (x + sd*.36, y, 1.6), (.5, .03, .08))
        text(bw, (x + sd*.36, y - .02, 2.3), .15, BAN_INK, '-y', .85)
    sx0, sx1, sy0, sy1 = 31.55, 34.05, -2.62, -1.72                                     # the shelter
    for xx in (sx0, sx1):
        for yy in (sy0, sy1): atube(DARK, (xx, yy, WZ), (xx, yy, 2.45), .035, 6)
    abox(psolid('#0C0E1A', .1, .85), ((sx0 + sx1)/2, (sy0 + sy1)/2 - .05, 2.5), (sx1 - sx0 + .2, sy1 - sy0 + .3, .08))
    lightbox((sx0 + sx1)/2 - .2, (sy0 + sy1)/2, 2.78, 1.3, .36, .12, '#FFB54A', 'LINE 9', '-y', True, 2.4)
    abox(pneon('#FFF1DA', 4), ((sx0 + sx1)/2, sy1 + .1, 2.45), (sx1 - sx0, .04, .04))
    abox(psolid('#2A3046', .2, .2), (sx0 + .85, sy0 + .02, 1.35), (1.6, .03, 1.9))      # back panel
    abox(pneon('#FF3A24', 2.0), (sx1 - .42, sy0 + .02, 1.3), (.74, .04, 1.6))           # lit ad, both sides
    text('NIGHT\nLINE', (sx1 - .42, sy0 - .01, 1.45), .2, INK_L, '-y', .85)
    text('NIGHT\nLINE', (sx1 - .42, sy0 + .05, 1.45), .2, INK_L, '+y', .85)
    abox(psolid('#7A4632', 0, .7), ((sx0 + sx1)/2 - .3, sy0 + .3, .55), (1.5, .36, .06))   # bench
    for xx in (sx0 + .3, sx0 + 1.5): abox(DARK, (xx, sy0 + .3, .33), (.06, .3, .42))
    atube(SIGP, (sx0 - .3, -1.0, WZ), (sx0 - .3, -1.0, 2.6), .03, 6)                    # stop sign
    atube(pneon('#FFF1DA', 2.2), (sx0 - .3, -1.04, 2.75), (sx0 - .3, -.96, 2.75), .22, 14)
    text('STOP', (sx0 - .3, -1.06, 2.78), .1, INK_R, '-y')
    figure(32.6, -2.25, .1, COATS[4], 1.7, None, None, z=ZL + WZ)
    figure(33.2, -2.15, -.2, COATS[1], 1.62, None, None, z=ZL + WZ)

    # -------------------------------------------------------------- a telephone booth on the front walkway
    bx, by = 2.6, -2.15
    for sx_ in (-.42, .42):
        for sy_ in (-.42, .42): abox(DARK, (bx + sx_, by + sy_, 1.2), (.06, .06, 2.2))
    for (c_, s_) in (((bx, by - .44), (.84, .02)), ((bx, by + .44), (.84, .02)), ((bx - .44, by), (.02, .84)), ((bx + .44, by), (.02, .84))):
        abox(pneon('#FF9A2E', .16), (c_[0], c_[1], 1.15), (s_[0], s_[1], 1.85))
    abox(DARK, (bx, by, 2.35), (.96, .96, .14)); abox(pneon('#3FE0B8', 4), (bx, by - .49, 2.2), (.7, .02, .14))
    text('PHONE', (bx, by - .51, 2.2), .11, psolid('#0E2A2A', 0, .5))
    abox(pneon('#FFF1DA', 6), (bx, by, 2.26), (.6, .6, .02))
    abox(DARK, (bx, by + .3, 1.3), (.3, .16, .45))
    lamp('Booth light', (bx, by, 1.9 + ZL), lin('#FFB070'), 22, .2)

    # -------------------------------------------------------------- more people: walkways, crossings, alley
    MORE = [(-1.0, -1.25, pi, None, None), (-0.4, -1.05, pi + .2, '#FF3A24', None), (24.7, -1.2, pi - .2, None, None),
            (25.5, -1.35, pi, None, None), (9.2, -1.55, 1.5, '#FFB54A', None), (19.2, -2.0, -1.6, None, None),
            (34.2, -1.35, 1.6, '#FF9A2E', None), (-5.9, -1.3, -1.5, None, None), (1.2, 6.25, 0.0, None, None),
            (1.85, 6.5, .2, None, None), (29.0, 6.5, 0.1, None, None), (-2.6, 6.45, 1.6, None, '#FF3A24'),
            (-0.6, 9.0, 2.8, None, None), (1.2, 12.9, 3.3, None, None), (0.3, 15.4, .4, '#FFB54A', None),
            (18.6, 6.6, -1.4, None, '#FFB54A'), (37.0, -1.3, 1.4, None, None),
            (-7.8, 6.45, 1.55, '#FF3A24', None), (3.2, 6.7, -1.6, None, None), (10.5, 6.35, 1.5, '#FFB54A', None),
            (22.4, 6.5, -1.5, None, None), (31.8, 6.7, 1.6, '#FF9A2E', None), (35.6, 6.35, -1.4, None, None),
            (0.9, 10.2, 3.0, '#FFB54A', None), (-0.3, 13.6, .2, None, None), (16.8, -1.7, 1.6, None, None), (-7.5, -1.3, -1.6, '#FF3A24', None)]
    UMB = [psolid(c, 0, .45) for c in ('#1E2236', '#5A1A22', '#232A44', '#3A1E30')]   # opaque dark umbrellas, not pale film
    for i, (x, y, r_, umb, gl) in enumerate(MORE):
        onw = y < -.6 or 5.6 < y < 7.6
        e_ = figure(x, y, r_, COATS[(i*3) % len(COATS)], RS.uniform(1.62, 1.84), umb, gl, z=ZL + (WZ if onw else 0))
        if umb and e_:
            for ch in e_.children:
                if ch.name.startswith('Umbrella') and not ch.name.startswith(('Umbrella stick', 'Umbrella shaft')) and ch.type == 'MESH':
                    ch.data.materials.clear(); ch.data.materials.append(UMB[i % len(UMB)])

    # -------------------------------------------------------------- painted light pools on the pavement: broad soft light, no lamps
    def ppool(c, s):
        """additive glow decal: colour falls off from the centre of each pool (vertex attribute 'pool'), the ground shows through"""
        k = 'P pool %s %s' % (c, s)
        m = bpy.data.materials.get(k)
        if m is None:
            m, nt_, out = _blank(k)
            N = nt_.nodes; Lk = nt_.links.new
            at = N.new('ShaderNodeAttribute'); at.attribute_name = 'pool'
            pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; Lk(at.outputs['Fac'], pw.inputs[0])
            mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = s*1.3; Lk(pw.outputs[0], mu.inputs[0])
            e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(c), 1); Lk(mu.outputs[0], e.inputs['Strength'])
            tr = N.new('ShaderNodeBsdfTransparent')
            ad = N.new('ShaderNodeAddShader'); Lk(tr.outputs[0], ad.inputs[0]); Lk(e.outputs[0], ad.inputs[1])
            Lk(ad.outputs[0], out.inputs['Surface'])
            try: m.cycles.emission_sampling = 'NONE'
            except Exception: pass
        return m
    POOLS = {}
    def pool(c, s, x, y, rx, ry, z, rot=0.0, n=20):
        vs, fs, vals = POOLS.setdefault((c, s), ([], [], [])); rx *= 1.3; ry *= 1.2
        k = len(vs); vs.append((x, y, z + ZL)); vals.append(1.0)
        for i in range(n):
            t = i*tau/n; f = 1 + .12*sin(3*t + x)
            px, py = rx*f*cos(t), ry*f*sin(t)
            vs.append((x + px*cos(rot) - py*sin(rot), y + px*sin(rot) + py*cos(rot), z + ZL)); vals.append(0.0)
        fs += [(k, k + 1 + i, k + 1 + (i+1) % n) for i in range(n)]
    PZ = WZ + .012
    for (x, y, rx, ry, c, s_) in ((-11.0, -1.5, 1.7, .85, '#FFB54A', .7), (12.6, -1.5, 1.5, .8, '#FFB54A', .6), (14.4, -1.45, 1.3, .7, '#FFF1DA', .7),
                                  (38.4, -1.5, 1.6, .8, '#FFB54A', .7), (6.2, -2.75, 1.5, .45, '#FF9A2E', .9), (2.6, -1.55, .8, .45, '#FFD9A8', .45),
                                  (32.8, -1.5, 1.5, .5, '#FFB54A', .55)):
        pool(c, s_, x, y, rx, ry, PZ)
    for (x, y, rx, ry, c, s_) in ((-9.6, 6.55, 1.9, .75, '#FF3A24', .75), (-6.4, 6.6, 1.7, .7, '#FFB54A', .8), (-3.1, 6.55, 1.5, .7, '#FF9A2E', .8),
                                  (4.4, 6.65, 1.6, .7, '#FFB54A', .85), (7.6, 6.6, 1.5, .65, '#FF9A2E', .7), (11.6, 6.6, 1.4, .6, '#FFB54A', .6),
                                  (17.0, 6.6, 1.8, .7, '#FF3A24', .6), (23.6, 6.6, 1.6, .7, '#FF9A2E', .75), (27.2, 6.4, 2.0, .8, '#FFB54A', 1.0),
                                  (33.2, 6.6, 1.6, .7, '#FF9A2E', .75), (37.2, 6.6, 1.5, .65, '#FFB54A', .7)):
        pool(c, s_, x, y, rx, ry, PZ)
    for (x, y, rx, ry, c, s_) in ((-0.95, 11.7, .95, 1.0, '#FFB54A', .9), (-1.9, 15.5, .95, 1.0, '#FFD9A8', .8), (-1.5, 17.3, .8, .7, '#FFF1DA', .6),
                                  (1.7, 10.4, .8, .8, '#FF9A2E', .6)):
        pool(c, s_, x, y, rx, ry, .03)
    for (c, s_), (vs, fs, vals) in POOLS.items():
        ob_ = mesh('Street light pools', vs, fs, ppool(c, s_))
        at_ = ob_.data.attributes.new('pool', 'FLOAT', 'POINT'); at_.data.foreach_set('value', vals)
        ob_.visible_shadow = False

    # -------------------------------------------------------------- the noodle cart's canopy (city.py): deep red with a few pale stripes
    CAN = pmatte('#5A1A22', .7); CANS = pmatte('#A89C88', .7)
    for ob_ in list(bpy.data.objects):
        if ob_.name.split('.')[0] == 'Cart canopy' and ob_.type == 'MESH':
            ob_.data.materials.clear(); ob_.data.materials.append(CAN)
            cz = ob_.matrix_world.translation.z - ZL; ccx, ccy = ob_.matrix_world.translation.x, ob_.matrix_world.translation.y
            for sx_ in (-.8, 0.0, .8):
                abox(CANS, (ccx + sx_, ccy, cz + .045), (.3, 1.42, .02))
            abox(CAN, (ccx, ccy - .72, cz - .1), (2.62, .025, .2))                      # a short valance on the street side
            for sx_ in (-.8, 0.0, .8): abox(CANS, (ccx + sx_, ccy - .735, cz - .1), (.3, .01, .2))
    for ob_ in list(bpy.data.objects):                                                     # its body: dark lacquered wood, not a cream slab
        nm_ = ob_.name.split('.')[0]
        if nm_ in ('Cart body', 'Cart counter') and ob_.type == 'MESH':
            ob_.data.materials.clear(); ob_.data.materials.append(pmatte('#3A2228' if nm_ == 'Cart body' else '#4A2E22', .7))
        elif nm_ == 'Cart light' and ob_.type == 'LIGHT':
            ob_.data.energy = min(ob_.data.energy, 90)
        elif nm_ in ('Walkway front', 'Walkway back') and ob_.type == 'MESH':                  # the pavement: coloured dark, matte
            ob_.data.materials.clear(); ob_.data.materials.append(pmatte('#2E3046' if nm_ == 'Walkway front' else '#383A56', .9))
    for ob_ in list(bpy.data.objects):                                                     # its LED edge: a warm line, not a glare bar
        if ob_.name.split('.')[0] == 'Cart canopy LED' and ob_.type == 'MESH':
            ob_.data.materials.clear(); ob_.data.materials.append(pneon('#FF9A2E', 4))

    # -------------------------------------------------------------- build the merged meshes
    for (mn, sm), (m_, smooth, vs, fs) in ACC.items():
        if not fs: continue
        ob = mesh('Street clutter', vs, fs, m_)
        if smooth: ob.data.shade_smooth()
    for (mn, r), (m_, r_, splines) in WIRES.items():
        cu = bpy.data.curves.new('Street wires', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r_; cu.bevel_resolution = 0
        for pts in splines:
            sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
            for p, t in zip(sp.points, pts): p.co = (*t, 1)
        addob('Street wires', cu, m_)

    # keep the triangle count down: sign letters flat and coarse (they are a few pixels tall), figures' smooth parts untouched
    col_ = bpy.data.collections.get('Street clutter')
    if col_:
        for ob_ in col_.all_objects:
            if ob_.type == 'FONT':
                ob_.data.resolution_u = 3; ob_.data.extrude = 0.0; ob_.data.bevel_depth = 0.0

_street_module()
del _street_module
