# Floor 1 of the tower: a stone hall with code tablets, a speaking stone, a lamp and a locked door.
# Units: metres, Z up, camera looks along +Y. Back wall face at y = 5.5.
HOT = {}  # hotspot faces: name -> list of 4 world-space corners (TL, TR, BR, BL as seen from the camera)

def prism(name, pts, y0, y1, c):
    """Extrude a simple polygon given in the XZ plane between y0 (front) and y1 (back)."""
    n = len(pts)
    vs = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    fs = [list(range(n))[::-1], list(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh(name, vs, fs, c)

def arc(cx, cz, r, a0, a1, k):
    return [(cx + r * cos(a0 + (a1 - a0) * i / k), cz + r * sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]

def voussoirs(name, cx, cz, r, R, y0, y1, n, c):
    for i in range(n):
        a0 = pi - pi * i / n - .006; a1 = pi - pi * (i + 1) / n + .006
        pts = [(cx + r * cos(a0), cz + r * sin(a0)), (cx + R * cos(a0), cz + R * sin(a0)),
               (cx + R * cos(a1), cz + R * sin(a1)), (cx + r * cos(a1), cz + r * sin(a1))]
        prism(name, pts, y0, y1, c)

def face(name, x, y, z0, w, h, c, depth=.03):
    """A flat panel facing the camera; records its corners as a hotspot."""
    box(name, (x, y - depth / 2, z0 + h / 2), (w, depth, h), c, .006)
    yy = y - depth - .001
    HOT[name] = [(x - w / 2, yy, z0 + h), (x + w / 2, yy, z0 + h), (x + w / 2, yy, z0), (x - w / 2, yy, z0)]

WALL, PLASTER, TRIM, STONE, DEEP = 'E7DDD6', 'F2EFEA', 'B9998F', 'CFC0B6', '7E6A6E'
INK, SLATE, TEAL, TERRA, SAFFRON, INDIGO = '2A2440', '3B3650', '1F6B70', 'C4583F', 'E3AE4C', '35457E'

def hall():
    group('Room')
    # floor: big slabs in two tones
    for i in range(-7, 8):
        for j in range(-4, 9):
            x, y = i * 1.5, 4.75 - j * 1.5 - 1.5
            box('Floor slab', (x, y, -.1), (1.48, 1.48, .2), STONE if (i + j) % 2 else 'C7B7AD', .02)
    # back wall pieces (y 5.5 .. 6.1) around a round-topped window and a round-topped door
    Y0, Y1 = 5.5, 6.1
    prism('Back wall', [(-11.5, 0), (-2.2, 0), (-2.2, 11), (-11.5, 11)], Y0, Y1, WALL)
    prism('Back wall', [(-2.2, 0), (2.2, 0), (2.2, 1.0), (-2.2, 1.0)], Y0, Y1, WALL)
    prism('Back wall', [(-2.2, 4.4), (-2.2, 11), (2.2, 11), (2.2, 4.4)] + arc(0, 4.4, 2.2, 0, pi, 24)[1:-1], Y0, Y1, WALL)
    prism('Back wall', [(2.2, 0), (5.2, 0), (5.2, 11), (2.2, 11)], Y0, Y1, WALL)
    prism('Back wall', [(5.2, 2.6), (5.2, 11), (7.2, 11), (7.2, 2.6)] + arc(6.2, 2.6, 1.0, 0, pi, 16)[1:-1], Y0, Y1, WALL)
    prism('Back wall', [(7.2, 0), (11.5, 0), (11.5, 11), (7.2, 11)], Y0, Y1, WALL)
    # window: deep reveal, sill and voussoir ring
    voussoirs('Window arch', 0, 4.4, 2.2, 2.62, Y0 - .08, Y0 + .02, 13, TRIM)
    for s in (-1, 1):
        box('Window jamb', (s * 2.41, Y0 - .03, 2.7), (.42, .1, 3.4), TRIM, .01)
        box('Window reveal', (s * 2.2 - s * .02, Y0 + .3, 2.7), (.04, .6, 3.4), 'D9CEC6', .0)
    box('Window sill', (0, Y0 - .1, .93), (5.3, .5, .16), TRIM, .02)
    # door: ring, jambs, threshold
    voussoirs('Door arch', 6.2, 2.6, 1.0, 1.36, Y0 - .08, Y0 + .02, 9, TRIM)
    for s in (-1, 1):
        box('Door jamb', (6.2 + s * 1.18, Y0 - .03, 1.3), (.36, .1, 2.6), TRIM, .01)
    box('Threshold', (6.2, Y0 - .12, .04), (2.6, .5, .08), TRIM, .01)
    # plinth course and cornice
    for x0, x1 in [(-11.5, -2.2), (2.2, 4.84), (7.56, 11.5)]:
        box('Plinth course', ((x0 + x1) / 2, Y0 - .06, .25), (x1 - x0, .12, .5), TRIM, .02)
    box('Cornice', (0, Y0 - .12, 9.2), (23, .24, .3), TRIM, .03)
    box('Cornice', (0, Y0 - .05, 9.5), (23, .12, .3), WALL, .02)
    # small high windows
    for x in (-8.2, -5.0):
        prism('High window', [(x - .45, 6.4), (x + .45, 6.4), (x + .45, 7.3)] + arc(x, 7.3, .45, 0, pi, 10)[1:-1] + [(x - .45, 7.3)], Y0 - .02, Y0 - .01, SLATE)
        box('High window sill', (x, Y0 - .08, 6.33), (1.2, .2, .1), TRIM, .01)
    # what lies behind the door: a lit stair going up (seen when the door opens)
    prism('Beyond wall', [(4.8, 0), (7.6, 0), (7.6, 4), (4.8, 4)], 9.2, 9.4, PLASTER)
    for k in range(7):
        box('Stair', (6.2 + .2, 6.6 + k * .38, .12 + k * .26), (2.2, .4, .26 + k * .52), PLASTER if k % 2 else 'E9E4DC', .01)
    box('Stair floor', (6.2, 7.5, -.05), (2.6, 3.2, .1), PLASTER, .0)
    for s in (-1, 1):
        box('Passage wall', (6.2 + s * 1.32, 7.6, 2), (.04, 3.6, 4), 'DCD2CA', .0)
    # foreground pillars and the beam the lamp hangs from
    for s in (-1, 1):
        box('Pillar', (s * 6.75, -2.6, 4.5), (1.3, 1.3, 9), WALL, .03)
        box('Pillar base', (s * 6.75, -2.6, .35), (1.6, 1.6, .7), TRIM, .03)
        box('Pillar capital', (s * 6.75, -2.6, 8.2), (1.6, 1.6, .4), TRIM, .03)
    box('Beam', (0, 2.8, 8.55), (23, .5, .55), '8A5A44', .03)
    # banners hanging from the cornice
    for x, cloth, mark in [(-3.62, INDIGO, SAFFRON), (3.62, TERRA, PLASTER)]:
        rod('Banner pole', (x - .62, Y0 - .2, 8.85), (x + .62, Y0 - .2, 8.85), .045, '8A5A44')
        prism('Banner', [(x - .45, 8.8), (x + .45, 8.8), (x + .45, 5.3), (x, 4.95), (x - .45, 5.3)], Y0 - .2, Y0 - .17, cloth)
        cyl('Banner mark', (x, Y0 - .22, 7.4), .23, .02, mark, 24, (pi / 2, 0, 0))
        prism('Banner mark', [(x - .17, 6.6), (x + .17, 6.6), (x, 6.95)], Y0 - .225, Y0 - .215, mark)
    # potted cypresses
    for x, y in [(-9.0, 3.6), (10.3, 3.9)]:
        cone('Pot', (x, y, .4), .42, .55, .8, TERRA, 18)
        cyl('Pot rim', (x, y, .84), .6, .1, TERRA, 18)
        for k, (r, h, z) in enumerate([(.62, 1.6, 1.6), (.5, 1.5, 2.6), (.34, 1.3, 3.5)]):
            cone('Cypress', (x, y, z), r, .08, h, ['3D6B57', '467A5A', '3D6B57'][k], 14)

    group('Tablets')
    def wall_tablet(name, x, w=1.6, h=1.15, z0=1.62):
        box(name + ' frame', (x, Y0 - .06, z0 + h / 2), (w + .32, .12, h + .32), TRIM, .02)
        box(name + ' ledge', (x, Y0 - .17, z0 - .22), (w + .5, .32, .11), TRIM, .02)
        box(name + ' cap', (x, Y0 - .14, z0 + h + .22), (w + .46, .26, .11), TRIM, .02)
        face(name, x, Y0 - .12, z0, w, h, PLASTER)
    for name, x in [('T1', -8.3), ('T2', -6.0), ('T3', -3.7), ('T4', 3.73), ('T5', 8.5)]:
        wall_tablet(name, x)
    # a runner leading up to the speaking stone
    box('Runner', (0, -3.75, .006), (2.5, 7.9, .012), INDIGO, .0)
    for s_ in (-1, 1):
        box('Runner border', (s_ * 1.08, -3.75, .014), (.16, 7.9, .012), SAFFRON, .0)

    group('Speaking stone')
    box('Speaking stone plinth', (0, .8, .32), (3.9, 1.0, .64), STONE, .04)
    box('Speaking stone', (0, .8, 1.52), (3.6, .5, 1.76), WALL, .05)
    box('Speaking stone cap', (0, .8, 2.48), (3.9, .7, .18), TRIM, .03)
    face('Output', 0, .55, .78, 3.2, 1.5, SLATE)

    group('Door')
    def leaf(name, hinge, sign, angle):
        # leaf outline in local coords from its hinge, rectangle + quarter arc
        pts = [(0, 0), (sign * 1.0, 0), (sign * 1.0, 3.6)] + [(sign * (1.0 + cos(t)), 2.6 + sin(t)) for t in [pi / 2 + pi / 2 * i / 10 for i in range(1, 10)]] + [(0, 2.6)]
        if sign < 0: pts = pts[::-1]
        ob = prism(name, pts, -.06, .06, TEAL)
        ob.location = (hinge, Y0 + .08, 0); ob.rotation_euler = (0, 0, sign * angle)
        for z in (.7, 2.3):
            b = box(name + ' band', (0, 0, 0), (.92, .14, .1), INK, .01); b.parent = ob; b.location = (sign * .5, 0, z)
        k = cyl(name + ' ring', (0, 0, 0), .11, .05, SAFFRON, 16, (pi / 2, 0, 0)); k.parent = ob; k.location = (sign * .82, -.09, 1.45)
        return ob
    shut = [leaf('Door shut', 5.2, 1, 0), leaf('Door shut', 7.2, -1, 0)]
    opened = [leaf('Door open', 5.2, 1, 1.25), leaf('Door open', 7.2, -1, 1.25)]
    face('Plaque', 6.2, Y0 - .1, 4.2, 2.3, 1.0, PLASTER)
    box('Plaque frame', (6.2, Y0 - .06, 4.7), (2.56, .06, 1.26), TRIM, .02)
    for s in (-1, 1):
        cyl('Plaque peg', (6.2 + s * 1.15, Y0 - .14, 5.3), .07, .08, '8A5A44', 12, (pi / 2, 0, 0))
    HOT['DoorWay'] = [(5.2, Y0, 3.6), (7.2, Y0, 3.6), (7.2, Y0, 0), (5.2, Y0, 0)]

    group('Lamp')
    LX = -6.0
    rod('Lamp chain', (LX, 2.8, 8.3), (LX, 2.8, 5.25), .03, INK, 8)
    cone('Lamp cap', (LX, 2.8, 5.1), .5, .12, .32, '4B4760', 6)
    glass = cyl('Lamp glass', (LX, 2.8, 4.62), .36, .7, 'A8D5D0', 6)
    for i in range(6):
        a = i * tau / 6
        rod('Lamp frame', (LX + .37 * cos(a), 2.8 + .37 * sin(a), 4.25), (LX + .37 * cos(a), 2.8 + .37 * sin(a), 4.98), .028, '4B4760', 6)
    cone('Lamp base', (LX, 2.8, 4.18), .2, .4, .14, '4B4760', 6)
    glow = cyl('Lamp glow', (LX, 2.6, 4.62), .82, .01, 'F1D493', 32, (pi / 2, 0, 0))
    pool = ball('Lamp pool', (LX, 2.4, .012), (2.3, 1.5, .004), 'F1D493', 32)
    for o in (glow, pool):
        o.data.materials[0] = mat('F1D493', alpha=.42)
    HOT['Lamp'] = [(LX - .5, 2.8, 5.3), (LX + .5, 2.8, 5.3), (LX + .5, 2.8, 4.1), (LX - .5, 2.8, 4.1)]
    for o in obs['Lamp'] + [o for o in obs['Room'] if o.name.startswith(('Pot', 'Cypress'))]:
        o.visible_shadow = False
    return dict(shut=shut, opened=opened, glass=glass, glow=glow, pool=pool)

def vista_far():
    group('Scenery')
    def flat(c):
        m = bpy.data.materials.new('Haze • ' + c); m.use_nodes = True
        rgb = tuple(srgb(int(c[j:j + 2], 16) / 255) for j in (0, 2, 4)); m.diffuse_color = (*rgb, 1)
        n = m.node_tree.nodes; e = n.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*rgb, 1)
        m.node_tree.links.new(e.outputs[0], n.get('Material Output').inputs[0]); m['settings'] = [0., 1., 0., 1.]
        return m
    # cloud floor, mesas, and one slender far tower, all far behind the window
    for i, (z, c) in enumerate([(-3, 'F7F8F6'), (-1.2, 'E4E2EE'), (.8, 'F7F8F6')]):
        for k in range(7):
            ball('Cloud bank', (-30 + k * 10 + i * 3, 60 + i * 6, z), (7.5, 3, 1.6 - .3 * i), flat(c), 20)
    for x, w, h, c in [(-22, 9, 9, 'C9C3DE'), (-9, 6, 12, 'BDB6D6'), (14, 10, 8, 'C9C3DE'), (26, 7, 11, 'BDB6D6')]:
        box('Mesa', (x, 75, h / 2 - 2), (w, 6, h), flat(c), .0)
        box('Mesa cap', (x, 74.9, h - 2), (w * .9, 6, .6), flat('D8D3E6'), .0)
    for k, (r, h) in enumerate([(3.2, 6), (2.6, 6), (2.1, 5), (1.6, 5), (1.15, 4), (.8, 3)]):
        z = sum(hh for _, hh in [(3.2, 6), (2.6, 6), (2.1, 5), (1.6, 5), (1.15, 4), (.8, 3)][:k])
        cyl('Far tower', (3.5, 90, z + h / 2 - 4), r, h, flat(['C2BEDA', 'CBC7E0', 'C2BEDA', 'CBC7E0', 'C2BEDA', 'CBC7E0'][k]), 24)
    for o in obs['Scenery']:
        o.visible_shadow = False
