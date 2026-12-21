# Cyberpunk materials and props for the SSDS Lab homepage scenes (copied out of look.py so city.py can share them).
# exec() this after kit.py, with LINE already set (True = black-line drawing, False = neon night).
if LINE:
    def bev(ob, b): return ob                              # no bevels in the line drawing: one clean line per corner

def lin(c):
    v = c.lstrip('#'); return tuple(srgb(int(v[j:j+2], 16)/255) for j in (0, 2, 4))

def _blank(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    return m, nt, nt.nodes.new('ShaderNodeOutputMaterial')

def neon(c, s=8.0):
    k = ('neon', c, s)
    if k not in materials:
        m, nt, out = _blank(f'neon {c} {s}')
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(c), 1); e.inputs['Strength'].default_value = s
        nt.links.new(e.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin(c), 1)
        materials[k] = m
    return materials[k]

def holo(c, s=2.5, a=.4, lines=26.0):
    """see-through light: emission mixed with transparency, with faint scan lines"""
    k = ('holo', c, s, a)
    if k not in materials:
        m, nt, out = _blank(f'holo {c}')
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = lines
        nt.links.new(sep.outputs['Z'], mul.inputs[0])
        sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(mul.outputs[0], sn.inputs[0])
        rng = nt.nodes.new('ShaderNodeMapRange'); rng.inputs['From Min'].default_value = -1; rng.inputs['To Min'].default_value = .55; rng.inputs['To Max'].default_value = 1.0
        nt.links.new(sn.outputs[0], rng.inputs['Value'])
        st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = s
        nt.links.new(rng.outputs['Result'], st.inputs[0])
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(c), 1); nt.links.new(st.outputs[0], e.inputs['Strength'])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = a
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
        m.diffuse_color = (*lin(c), .4); materials[k] = m
    return materials[k]

def glass(c='#9FB4C0', rough=.05):
    k = ('glass', c, rough)
    if k not in materials:
        m = bpy.data.materials.new('glass ' + c); m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF'].inputs
        p['Base Color'].default_value = (*lin(c), 1); p['Roughness'].default_value = rough
        p['Transmission Weight'].default_value = 1.0; p['IOR'].default_value = 1.45
        m.diffuse_color = (*lin(c), .3); materials[k] = m
    return materials[k]

def wet(name, c1, c2, dry=.42, wetness=.46, scale=.22):
    """wet ground: puddles (mirror-like) in a noise pattern, rougher and slightly bumpy elsewhere"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 5; n1.inputs['Roughness'].default_value = .62
    nt.links.new(geo.outputs['Position'], n1.inputs['Vector'])
    r1 = nt.nodes.new('ShaderNodeValToRGB')
    r1.color_ramp.elements[0].position = wetness - .03; r1.color_ramp.elements[0].color = (.025, .025, .025, 1)
    r1.color_ramp.elements[1].position = wetness + .05; r1.color_ramp.elements[1].color = (dry, dry, dry, 1)
    nt.links.new(n1.outputs['Fac'], r1.inputs['Fac']); nt.links.new(r1.outputs['Color'], P.inputs['Roughness'])
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 3.5; n2.inputs['Detail'].default_value = 6
    nt.links.new(geo.outputs['Position'], n2.inputs['Vector'])
    r2 = nt.nodes.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].color = (*lin(c1), 1); r2.color_ramp.elements[1].color = (*lin(c2), 1)
    nt.links.new(n2.outputs['Fac'], r2.inputs['Fac']); nt.links.new(r2.outputs['Color'], P.inputs['Base Color'])
    n3 = nt.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 38; n3.inputs['Detail'].default_value = 3
    nt.links.new(geo.outputs['Position'], n3.inputs['Vector'])
    bs = nt.nodes.new('ShaderNodeMath'); bs.operation = 'MULTIPLY'; bs.inputs[1].default_value = .5
    nt.links.new(r1.outputs['Color'], bs.inputs[0])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .02
    nt.links.new(bs.outputs[0], bp.inputs['Strength']); nt.links.new(n3.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Specular IOR Level'].default_value = .55
    return m

def towers(name, base='#12151A', lit=.26, win=(1.5, 2.0), mortar=.55, s=1.8, cols=('#FFC98A', '#FFE2B8', '#CFE3FF', '#FFC98A', '#9FE8FF', '#FFE2B8', '#FF8FC8', '#CFE3FF')):
    """megabuilding skin: a grid of windows on every vertical face, about `lit` of them lit in one of `cols`"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sp.inputs[0])
    sn = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sn.inputs[0])
    def op(o, a, b=None, v=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = o
        nt.links.new(a, n.inputs[0])
        if b is not None: nt.links.new(b, n.inputs[1])
        elif v is not None: n.inputs[1].default_value = v
        return n.outputs[0]
    ax = op('ROUND', op('ABSOLUTE', sn.outputs['X']))
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; nt.links.new(ax, inv.inputs[1])
    u = op('ADD', op('MULTIPLY', sp.outputs['X'], inv.outputs[0]), op('MULTIPLY', sp.outputs['Y'], ax))
    cv = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(u, cv.inputs['X']); nt.links.new(sp.outputs['Z'], cv.inputs['Y'])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
    br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1); br.inputs['Mortar'].default_value = (0, 0, 0, 1)
    br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = mortar; br.inputs['Bias'].default_value = 0
    br.inputs['Brick Width'].default_value = win[0]; br.inputs['Row Height'].default_value = win[1]
    nt.links.new(cv.outputs[0], br.inputs['Vector'])
    rl = nt.nodes.new('ShaderNodeValToRGB'); rl.color_ramp.interpolation = 'CONSTANT'
    rl.color_ramp.elements[0].position = 0; rl.color_ramp.elements[0].color = (0, 0, 0, 1)
    rl.color_ramp.elements[1].position = 1 - lit; rl.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(br.outputs['Color'], rl.inputs['Fac'])
    rc = nt.nodes.new('ShaderNodeValToRGB'); rc.color_ramp.interpolation = 'CONSTANT'
    rc.color_ramp.elements[0].position = 0; rc.color_ramp.elements[0].color = (*lin(cols[0]), 1)
    for i, c in enumerate(cols[1:], 1):
        e = rc.color_ramp.elements.new(i/len(cols)); e.color = (*lin(c), 1)
    hsv = nt.nodes.new('ShaderNodeMath'); hsv.operation = 'FRACT'
    m10 = op('MULTIPLY', br.outputs['Color'], v=7.31); nt.links.new(m10, hsv.inputs[0])
    nt.links.new(hsv.outputs[0], rc.inputs['Fac'])
    st = op('MULTIPLY', rl.outputs['Color'], v=s)
    nt.links.new(rc.outputs['Color'], P.inputs['Emission Color']); nt.links.new(st, P.inputs['Emission Strength'])
    P.inputs['Base Color'].default_value = (*lin(base), 1); P.inputs['Metallic'].default_value = .35
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .5; rr.inputs['To Max'].default_value = .12
    nt.links.new(br.outputs['Fac'], rr.inputs['Value'])
    inv2 = nt.nodes.new('ShaderNodeMath'); inv2.operation = 'SUBTRACT'; inv2.inputs[0].default_value = 1; nt.links.new(br.outputs['Fac'], inv2.inputs[1])
    nt.links.new(inv2.outputs[0], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], P.inputs['Roughness'])
    return m

def screen(name, c1, c2, s=3.0, lines=90, circle=None, stripes=None):
    """an advertising screen: vertical gradient c1 -> c2, scan lines, optional disc (cx, cz, r, colour) and band stripes"""
    m, nt, out = _blank(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    g = nt.nodes.new('ShaderNodeValToRGB'); g.color_ramp.elements[0].color = (*lin(c1), 1); g.color_ramp.elements[1].color = (*lin(c2), 1)
    nt.links.new(sp.outputs['Z'], g.inputs['Fac'])
    col = g.outputs['Color']
    if circle:
        cx, cz, r, cc = circle
        cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sp.outputs['X'], cb.inputs['X']); nt.links.new(sp.outputs['Z'], cb.inputs['Y'])
        d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = (cx, cz, 0)
        nt.links.new(cb.outputs[0], d.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = r
        nt.links.new(d.outputs['Value'], lt.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = (*lin(cc), 1)
        nt.links.new(lt.outputs[0], mx.inputs['Factor']); nt.links.new(col, mx.inputs['A']); col = mx.outputs['Result']
    if stripes:
        n, cc = stripes
        w = nt.nodes.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = n
        nt.links.new(sp.outputs['X'], w.inputs[0])
        f = nt.nodes.new('ShaderNodeMath'); f.operation = 'FRACT'; nt.links.new(w.outputs[0], f.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .22; nt.links.new(f.outputs[0], lt.inputs[0])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['B'].default_value = (*lin(cc), 1)
        nt.links.new(lt.outputs[0], mx.inputs['Factor']); nt.links.new(col, mx.inputs['A']); col = mx.outputs['Result']
    w = nt.nodes.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = lines*tau; nt.links.new(sp.outputs['Z'], w.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(w.outputs[0], sn.inputs[0])
    rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['From Min'].default_value = -1; rg.inputs['To Min'].default_value = .62*s; rg.inputs['To Max'].default_value = s
    nt.links.new(sn.outputs[0], rg.inputs['Value'])
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(col, e.inputs['Color']); nt.links.new(rg.outputs['Result'], e.inputs['Strength'])
    nt.links.new(e.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (*lin(c1), 1)
    return m

# surfaces: dark, slightly glossy so neon shows in them
PANEL = mat('#1A1E24', .45, .32)
PANEL2 = mat('#252B33', .35, .4)
CONC = mat('#2C3035', 0, .72)
CONC_D = mat('#1E2126', 0, .8)
STEEL = mat('#3C434B', .8, .32)
BLACK = mat('#0D0F12', 0, .45)
PAINT_Y = mat('#B9A53A', 0, .55)
PAINT_W = mat('#6B7077', 0, .55)
ASPHALT = wet('Wet asphalt', '#111317', '#191C20', dry=.24, wetness=.6)
PAVE = wet('Wet paving', '#23262B', '#2C3035', dry=.42, wetness=.46, scale=.3)
CYAN, MAGENTA, YELLOW, RED, WHITE = '#19E3FF', '#FF2E9A', '#FFE14A', '#FF3B3B', '#EAF4FF'
FONT = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf')

def label(name, txt, pos, size, m, rot=(pi/2, 0, 0), extrude=.025, spacing=1.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.font = FONT; cu.size = size; cu.extrude = 0 if LINE else extrude
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_line = spacing
    return addob(name, cu, m, pos, rot)

def boxes_mesh(name, items, c):
    vs, fs = [], []
    for (cx, cy, cz), (sx, sy, sz), rz in items:
        k = len(vs); ca, sa = cos(rz), sin(rz)
        for dz in (-sz/2, sz/2):
            for dx, dy in ((-sx/2, -sy/2), (sx/2, -sy/2), (sx/2, sy/2), (-sx/2, sy/2)):
                vs.append((cx + dx*ca - dy*sa, cy + dx*sa + dy*ca, cz + dz))
        fs += [(k+3, k+2, k+1, k), (k+4, k+5, k+6, k+7), (k, k+1, k+5, k+4), (k+1, k+2, k+6, k+5), (k+2, k+3, k+7, k+6), (k+3, k, k+4, k+7)]
    return mesh(name, vs, fs, c)

def lathe(name, prof, pos, c, n=32, rot=None, smooth=True):
    """surface of revolution around local z; prof = [(radius, z), ...] bottom to top; radius 0 closes an end"""
    vs, fs, rows = [], [], []
    for r, z in prof:
        if r < 1e-6: rows.append([len(vs)]); vs.append((0, 0, z))
        else:
            row = list(range(len(vs), len(vs) + n)); rows.append(row)
            vs.extend((r*cos(i*tau/n), r*sin(i*tau/n), z) for i in range(n))
    for a, b in zip(rows, rows[1:]):
        if len(a) == 1 and len(b) == 1: continue
        if len(a) == 1: fs.extend((a[0], b[(i+1) % n], b[i]) for i in range(n)); continue
        if len(b) == 1: fs.extend((a[i], a[(i+1) % n], b[0]) for i in range(n)); continue
        fs.extend((a[i], a[(i+1) % n], b[(i+1) % n], b[i]) for i in range(n))
    if len(rows[0]) > 1: fs.append(list(reversed(rows[0])))
    if len(rows[-1]) > 1: fs.append(list(rows[-1]))
    ob = mesh(name, vs, fs, c)
    if smooth: ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=radians(38))
    ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    return ob

def tube(name, pts, r, m):
    return path(name, pts, r, m, 8)

def area(name, pos, rot, size, color, watts, shape='RECTANGLE', size_y=None):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = watts; d.color = color; d.shape = shape; d.size = size
    if size_y: d.size_y = size_y
    ob = bpy.data.objects.new(name, d); curr.objects.link(ob); ob.location = pos; ob.rotation_euler = rot
    return ob

def spot(name, pos, target, color, watts, angle=30, blend=.4, radius=.1):
    d = bpy.data.lights.new(name, 'SPOT'); d.energy = watts; d.color = color; d.spot_size = radians(angle); d.spot_blend = blend; d.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, d); curr.objects.link(ob); ob.location = pos
    ob.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    return ob

def rgb(c): return lin(c)

def cable(a, b, sag=.6, r=.018):
    a, b = Vector(a), Vector(b); pts = []
    for i in range(13):
        t = i/12; p = a.lerp(b, t); p.z -= sag*4*t*(1 - t); pts.append(tuple(p))
    return path('Cable', pts, r, BLACK, 6)

def light_string(a, b, sag, n, c='#FFC67A'):
    a, b = Vector(a), Vector(b); pts = []
    for i in range(n + 1):
        t = i/n; p = a.lerp(b, t); p.z -= sag*4*t*(1 - t); pts.append(p)
    path('Light string wire', [tuple(p) for p in pts], .008, BLACK, 4)
    for p in pts[1:-1]: ball('Bulb', tuple(p - Vector((0, 0, .06))), .05, neon(c, 14), 8)

def car(x, y, rot, body):
    e = bpy.data.objects.new('Car', None); curr.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, rot)
    P_ = [rounded('Car body', 0, 0, .55, 4.4, 1.85, .6, .35, body, 6, .05),
          rounded('Car cabin', -.25, 0, 1.05, 2.3, 1.6, .5, .3, mat('#0B0E12', .6, .08), 6, .04)]
    for sx_ in (-1.4, 1.4):
        for sy_ in (-.86, .86):
            P_.append(cyl('Car wheel', (sx_, sy_, .33), .33, .26, BLACK, 18, (pi/2, 0, 0)))
    P_.append(box('Car tail', (-2.21, 0, .66), (.03, 1.6, .07), neon(RED, 12), 0))
    P_.append(box('Car head', (2.21, 0, .62), (.03, 1.5, .06), neon(WHITE, 10), 0))
    P_.append(box('Car underglow', (0, 0, .2), (3.6, 1.5, .02), neon(CYAN, 3), 0))
    for p in P_: p.parent = e

SKIN = ['#C99A7A', '#8D5B3E', '#E2B79A', '#6B4330', '#B98563']
HAIR = ['#1B1714', '#2B211C', '#5A3B27', '#C9C2BA', '#2E2A26', '#7A2E5A']
COATS = ['#1E2228', '#2B2F36', '#3A2F3A', '#22303A', '#33302B', '#4A1F2E', '#1F3A3A']
def figure(x, y, rot, coat, h=1.72, umbrella=None, glow=None, z=0.0):
    e = bpy.data.objects.new('Person', None); curr.objects.link(e); e.location = (x, y, z); e.rotation_euler = (0, 0, rot)
    s = h/1.72; P_ = []
    legs = mat('#16181B', 0, .6); skin = mat(random.choice(SKIN), 0, .55); hair = mat(random.choice(HAIR), 0, .6); cm = mat(coat, .1, .45)
    for sd in (-1, 1):
        P_.append(ball('Shoe', (sd*.085*s, -.03*s, .035*s), (.05*s, .1*s, .04*s), mat('#0E0E0E', 0, .4), 10))
        P_.append(rod('Leg', (sd*.085*s, 0, .05*s), (sd*.09*s, 0, .9*s), .055*s, legs, 8))
    P_.append(lathe('Coat', [(.15*s, .6*s), (.2*s, .65*s), (.18*s, .95*s), (.21*s, 1.28*s), (.17*s, 1.4*s), (.07*s, 1.46*s), (0, 1.46*s)], (0, 0, 0), cm, 14))
    for sd in (-1, 1):
        P_.append(rod('Arm', (sd*.21*s, 0, 1.36*s), (sd*.25*s, -.02*s, .9*s), .05*s, cm, 8))
        P_.append(ball('Hand', (sd*.255*s, -.02*s, .86*s), .04*s, skin, 8))
    P_.append(rod('Neck', (0, 0, 1.44*s), (0, 0, 1.52*s), .04*s, skin, 8))
    P_.append(ball('Head', (0, 0, 1.6*s), (.095*s, .1*s, .11*s), skin, 14))
    P_.append(ball('Hair', (0, .015*s, 1.635*s), (.102*s, .1*s, .09*s), hair, 14))
    if glow:
        P_.append(rod('Coat trim', (-.2*s, -.17*s, 1.1*s), (.2*s, -.17*s, 1.1*s), .012, neon(glow, 8), 6))
    if umbrella:
        P_.append(rod('Umbrella stick', (.22*s, -.05*s, .9*s), (.0, 0, 2.05*s), .012, STEEL, 6))
        P_.append(cone('Umbrella', (0, 0, 2.1*s), .55*s, .04, .28*s, mat('#DCE4EC', 0, .3, 0, .38), 20))   # clear plastic film, no refraction
        P_.append(rod('Umbrella shaft', (0, 0, 1.3*s), (0, 0, 2.08*s), .016, neon(umbrella, 9), 6))
    for p in P_: p.parent = e
    return e

def facade_grid(name, face, u0, u1, z0, z1, plane, skip=(), cw=1.3, ch=1.5, pu=2.3, pz=2.9, m=None):
    """window frames on one vertical face, as geometry (the neon version draws windows with a texture instead).
    face 'y': wall at y=plane facing -y, u runs along x; face 'x': wall at x=plane facing -x; '+x': facing +x"""
    items = []
    u = u0 + pu/2
    while u < u1 - pu/2 + 1e-6:
        z = z0 + pz/2
        while z < z1 - pz/2 + 1e-6:
            if not any(a_ <= u <= b_ and c_ <= z <= d_ for a_, b_, c_, d_ in skip):
                if face == 'y': items.append(((u, plane - .04, z), (cw, .08, ch), 0))
                elif face == 'x': items.append(((plane - .04, u, z), (.08, cw, ch), 0))
                else: items.append(((plane + .04, u, z), (.08, cw, ch), 0))
            z += pz
        u += pu
    return boxes_mesh(name, items, m or PANEL) if items else None
