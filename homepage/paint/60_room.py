# 60_room.py: the machine room under the lifted block as a painted underground works (STYLE=paint, 'under' view only).
# Recolours room.py's parts onto the palette (no cyan/magenta), warm sodium work lamps in cages over a cool fill,
# steam plumes (camera-only volumes, cheap), painted light beams and floor glows, a wet glossy floor with puddles,
# pipes with flanges and valves, cable trays, hazard stripes, stencilled English labels, light-box and blade signs,
# railings, a stair, a footbridge, crates, drums, a forklift, a tug with cable reels, a welder with sparks, more
# workers with hard hats, globe lamps and cables hanging from the lifted block, and detail on the front rams.
# Things right behind the four under plates are dimmed (see behind_plate); nothing bright sits behind the under card.
# Env knobs for tests: ROOMFILL, ROOMLAMP, ROOMBLEND, ROOMSTEAM, ROOMSTEAMGLOW, ROOMSTEP, ROOMHAZE, ROOMBEAM, ROOMBEAM3, ROOMRIM, ROOMFLOORR, ROOMWET,
# ROOMSPOTC, ROOMRACKS, ROOMHL (painted pipe/tank highlights), ROOMSTREAK (floor reflections), ROOMWALLGLOW, ROOMGOODS.
# Station names appear only on the UI plates (no SCRAPERS/PIPELINES/DATASETS/TOOLKIT text in the scene); quiet zones round the plates.
# Everything lives in one function so its names never leak into the shared namespace of the other modules.
if UNDER:
  def _room_paint():
    rs = random.Random(6060)
    RZ0, RZ1 = -11.0, -2.8                       # room floor top, wall tops (room.py)
    IX0, IX1, IY1 = DX0 + 1.0, DX1 - 1.0, DY1 - 1.0
    SLAB = LIFT - 2.8
    SOD, AMB, PALE, WW, RED, ROSE, TEAL, GRN = '#FF9A2E', '#FFB54A', '#FFE7BE', '#FFF1DA', '#FF3A24', '#FF7A9A', '#3FE0B8', '#9BEA4F'
    ROOMCOLS = [c for c in ('Room', 'Underside') if c in colmap]
    room_obs = [o for c in ROOMCOLS for o in colmap[c].all_objects]
    group('Room paint')

    # ------------------------------------------------------------ materials
    def base(o): return o.name.split('.')[0]
    def setm(o, m):
        if o.type in ('MESH', 'CURVE', 'FONT'):
            o.data.materials.clear(); o.data.materials.append(m)

    def pemit(c, base_c, s):
        """painted surface that glows a little (stencils, labels): lit by the room and readable in the dark"""
        k = 'P room paint %s %s %s' % (c, base_c, s)
        m = bpy.data.materials.get(k)
        if m: return m
        m = bpy.data.materials.new(k); m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF'].inputs
        p['Base Color'].default_value = (*lin(base_c), 1); p['Roughness'].default_value = .7
        p['Emission Color'].default_value = (*lin(c), 1); p['Emission Strength'].default_value = s
        m.diffuse_color = (*lin(base_c), 1)
        return m

    def wallmat(name, c1, c2, seam, pw=3.2, ph=1.6, dado='#24425A', dz=RZ0 + 1.3):
        """painted concrete wall panels (world space), darker grime low down, a painted dado band"""
        m, N, out = _blank('P room ' + name); Lk = N.links.new
        def op(o, a, b=None, v=None):
            n = N.nodes.new('ShaderNodeMath'); n.operation = o
            Lk(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a)
            if b is not None: Lk(b, n.inputs[1])
            elif v is not None: n.inputs[1].default_value = v
            return n.outputs[0]
        geo = N.nodes.new('ShaderNodeNewGeometry')
        sp = N.nodes.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'], sp.inputs[0])
        sn = N.nodes.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Normal'], sn.inputs[0])
        ax = op('ROUND', op('ABSOLUTE', sn.outputs['X']))
        u = op('ADD', op('MULTIPLY', sp.outputs['X'], op('SUBTRACT', 1.0, ax)), op('MULTIPLY', sp.outputs['Y'], ax))
        cb = N.nodes.new('ShaderNodeCombineXYZ'); Lk(u, cb.inputs['X']); Lk(sp.outputs['Z'], cb.inputs['Y'])
        br = N.nodes.new('ShaderNodeTexBrick'); br.offset = .5; br.squash = 1.0
        br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = pw; br.inputs['Row Height'].default_value = ph
        br.inputs['Mortar Size'].default_value = .035; br.inputs['Mortar Smooth'].default_value = 0.0
        br.inputs['Color1'].default_value = (*lin(c1), 1); br.inputs['Color2'].default_value = (*lin(c2), 1); br.inputs['Mortar'].default_value = (*lin(seam), 1)
        br.inputs['Bias'].default_value = 0
        Lk(cb.outputs[0], br.inputs['Vector'])
        nz = N.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .35; nz.inputs['Detail'].default_value = 3
        Lk(geo.outputs['Position'], nz.inputs['Vector'])
        stain = op('ADD', op('MULTIPLY', nz.outputs['Fac'], v=.5), v=.72)          # soft painted stains
        low = op('MINIMUM', op('ADD', op('MULTIPLY', op('SUBTRACT', sp.outputs['Z'], v=RZ0), v=.16), v=.55), v=1.0)   # grime near the floor
        k = op('MULTIPLY', stain, low)
        mul = N.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
        Lk(br.outputs['Color'], mul.inputs['A'])
        gk = N.nodes.new('ShaderNodeCombineColor'); Lk(k, gk.inputs[0]); Lk(k, gk.inputs[1]); Lk(k, gk.inputs[2])
        Lk(gk.outputs[0], mul.inputs['B'])
        dd = op('LESS_THAN', sp.outputs['Z'], v=dz)                              # painted dado band low on the wall
        dmx = N.nodes.new('ShaderNodeMix'); dmx.data_type = 'RGBA'; Lk(dd, dmx.inputs['Factor'])
        Lk(mul.outputs['Result'], dmx.inputs['A']); dmx.inputs['B'].default_value = (*lin(dado), 1)
        P = N.nodes.new('ShaderNodeBsdfPrincipled'); Lk(dmx.outputs['Result'], P.inputs['Base Color'])
        P.inputs['Roughness'].default_value = .78
        Lk(P.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin(c1), 1)
        return m

    def floormat(name):
        """painted concrete floor in big slabs, with wet patches that mirror the lamps"""
        m, N, out = _blank('P room ' + name); Lk = N.links.new
        geo = N.nodes.new('ShaderNodeNewGeometry')
        br = N.nodes.new('ShaderNodeTexBrick'); br.offset = .0; br.squash = 1.0
        br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = 4.0; br.inputs['Row Height'].default_value = 4.0
        br.inputs['Mortar Size'].default_value = .03; br.inputs['Mortar Smooth'].default_value = 0.0; br.inputs['Bias'].default_value = 0
        br.inputs['Color1'].default_value = (*lin(os.environ.get('ROOMFL1', '#282A5E')), 1); br.inputs['Color2'].default_value = (*lin(os.environ.get('ROOMFL2', '#2F3268')), 1); br.inputs['Mortar'].default_value = (*lin('#181A3C'), 1)
        Lk(geo.outputs['Position'], br.inputs['Vector'])
        n1 = N.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .16; n1.inputs['Detail'].default_value = 4; n1.inputs['Roughness'].default_value = .6
        Lk(geo.outputs['Position'], n1.inputs['Vector'])
        wet_ = N.nodes.new('ShaderNodeValToRGB')                                   # 1 = puddle
        wet_.color_ramp.elements[0].position = float(os.environ.get('ROOMWET', .57)); wet_.color_ramp.elements[0].color = (0, 0, 0, 1)
        wet_.color_ramp.elements[1].position = float(os.environ.get('ROOMWET', .57)) + .03; wet_.color_ramp.elements[1].color = (1, 1, 1, 1)
        Lk(n1.outputs['Fac'], wet_.inputs['Fac'])
        n2 = N.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.4; n2.inputs['Detail'].default_value = 5
        Lk(geo.outputs['Position'], n2.inputs['Vector'])
        dirt = N.nodes.new('ShaderNodeValToRGB'); dirt.color_ramp.elements[0].color = (.72, .72, .72, 1); dirt.color_ramp.elements[1].color = (1.08, 1.08, 1.08, 1)
        Lk(n2.outputs['Fac'], dirt.inputs['Fac'])
        mul = N.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
        Lk(br.outputs['Color'], mul.inputs['A']); Lk(dirt.outputs['Color'], mul.inputs['B'])
        wc = N.nodes.new('ShaderNodeMix'); wc.data_type = 'RGBA'; Lk(wet_.outputs['Color'], wc.inputs['Factor'])
        Lk(mul.outputs['Result'], wc.inputs['A']); wc.inputs['B'].default_value = (*lin('#22265A'), 1)
        rr = N.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = float(os.environ.get('ROOMFLOORR', .4)); rr.inputs['To Max'].default_value = .04
        Lk(wet_.outputs['Color'], rr.inputs['Value'])
        P = N.nodes.new('ShaderNodeBsdfPrincipled'); Lk(wc.outputs['Result'], P.inputs['Base Color']); Lk(rr.outputs['Result'], P.inputs['Roughness'])
        P.inputs['Specular IOR Level'].default_value = .6
        Lk(P.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin('#2E3152'), 1)
        return m

    def hazard(c1='#E2A72E', c2='#1C1A26', period=.5, s=0.0):
        """diagonal hazard stripes in world space"""
        k = 'P room hazard %s %s %s %s' % (c1, c2, period, s)
        m = bpy.data.materials.get(k)
        if m: return m
        m, N, out = _blank(k); Lk = N.links.new
        geo = N.nodes.new('ShaderNodeNewGeometry'); sp = N.nodes.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'], sp.inputs[0])
        a1 = N.nodes.new('ShaderNodeMath'); a1.operation = 'ADD'; Lk(sp.outputs['X'], a1.inputs[0]); Lk(sp.outputs['Y'], a1.inputs[1])
        a2 = N.nodes.new('ShaderNodeMath'); a2.operation = 'ADD'; Lk(a1.outputs[0], a2.inputs[0]); Lk(sp.outputs['Z'], a2.inputs[1])
        dv = N.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = period; Lk(a2.outputs[0], dv.inputs[0])
        fr = N.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; Lk(dv.outputs[0], fr.inputs[0])
        lt = N.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .5; Lk(fr.outputs[0], lt.inputs[0])
        mx = N.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; Lk(lt.outputs[0], mx.inputs['Factor'])
        mx.inputs['A'].default_value = (*lin(c2), 1); mx.inputs['B'].default_value = (*lin(c1), 1)
        P = N.nodes.new('ShaderNodeBsdfPrincipled'); Lk(mx.outputs['Result'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = .6
        if s:
            Lk(mx.outputs['Result'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = s
        Lk(P.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin(c1), 1)
        return m

    def dots(name, base_c, lit=.4, cell=(.16, .11), gap=(.3, .3), s=3.0, cols=(AMB, PALE, GRN, '#FFD08A')):
        """a face full of tiny indicator lamps (rack fronts): the painted window grid at small scale"""
        return pfacade('room ' + name, base_c, lit, cell, gap, s, cols, '#000000', 0.0, 0, rs.uniform(0, 50))

    WALL = wallmat('wall', '#33388A', '#2E3380', '#18194A', dado='#1E4A66')
    WALL_SIDE = wallmat('wall side', '#3B3484', '#362F7C', '#1C1848', dado='#24406A')
    FLOOR = floormat('floor')
    CUTF = psolid('#1E1A36', 0, .8)                       # the section faces
    INKL = psolid('#120F22', 0, .6)
    STEEL_P = psolid('#56608A', .75, .35); STEEL_D = psolid('#3A4068', .6, .45); CHROME = psolid('#B8C2E0', .95, .16)
    DARK = psolid('#1E2038', .2, .55); DARK2 = psolid('#2A2D4E', .3, .5); RACKM = psolid('#202240', .3, .45)
    PIPE = {'blue': psolid('#4A5C98', .15, .5), 'red': psolid('#A4483E', .15, .5), 'yellow': psolid('#B8924A', .15, .5), 'green': psolid('#4D7F66', .15, .5)}
    PIPE_F = {'blue': psolid('#7A5A34', .15, .6), 'red': psolid('#6E6C74', .15, .6), 'yellow': psolid('#7A5A34', .15, .6), 'green': psolid('#6E6C74', .15, .6)}
    FLANGE = {k: psolid(c, .3, .45) for k, c in (('blue', '#3B5698'), ('red', '#963A33'), ('yellow', '#A9823A'), ('green', '#3D7A58'))}
    HAZ = hazard(); HAZ_S = hazard(period=.36)
    TANKM = psolid('#4F8078', .3, .45); TANK_BAND = psolid('#2E4A52', .4, .45)
    CRATE = [psolid(c, 0, .75) for c in ('#5A4A3A', '#6B5236', '#4E5A6E', '#3F4C66', '#6E3E36')]
    DRUM = [psolid(c, .3, .45) for c in ('#3D5AA8', '#B2402F', '#D19A38', '#3F8A63', '#4A4F7A')]

    # ------------------------------------------------------------ recolour room.py's parts
    def pcol(o):
        for c in ('blue', 'red', 'yellow', 'green'):
            if o.name.split('.')[0].endswith(' ' + c): return c
        return None
    PORT_P = [AMB, SOD, PALE, AMB, SOD, PALE]
    port_i = {}
    NAME_SWAP = {
        'Room wall back': WALL, 'Room wall right': WALL_SIDE, 'Room wall left': WALL_SIDE, 'Room floor': FLOOR,
        'Cut floor': CUTF, 'Cut wall right': CUTF, 'Cut wall left': CUTF, 'Cut line': INKL, 'Cut hazard': psolid('#D69A30', 0, .6),
        'Room rib': psolid('#2C2D55', 0, .8),
        'Ram ring': STEEL_D, 'Ram foot': psolid('#2D3156', .3, .5), 'Ram head': psolid('#2D3156', .3, .5),
        'Ram hazard': None,
        'Intake rack': dots('intake', '#1F2140', .32, (.2, .14), (.28, .3), 2.6, (AMB, PALE, SOD, AMB, GRN)),
        'Intake LED': pneon(PALE, 3), 'Intake screen': pgrad('#3A1E06', '#7A4A10', 1.6, 'Z'),
        'Scraper screen': pgrad('#2A1404', '#5E3608', 1.3, 'Z'), 'Scraper log': pneon(AMB, 5),
        'Tank': TANKM, 'Tank cap': TANK_BAND, 'Tank band': TANK_BAND, 'Tank base': DARK2, 'Tank window frame': DARK,
        'Tank gauge': pneon(PALE, 2.5),
        'Pipeline desk': DARK2, 'Pipeline screen': DARK, 'Pipeline screen face': pgrad('#06200E', '#0F4A22', 1.5, 'Z'),
        'Pipeline screen text': pneon('#BFF2A0', 4),
        'Pipe saddle': STEEL_D, 'Pipe clamp': STEEL_D,
        'Rack': dots('rack', '#1D1F3C', .2, (.16, .12), (.32, .34), 2.0, (AMB, PALE, '#FFD08A', AMB)),
        'Rack top tray': STEEL_D, 'Zone sign': DARK, 'Zone sign rod': STEEL_D,
        'Rack cable': DARK, 'Intake cable': DARK,
        'Header box': DARK2, 'Header lamp': pneon(AMB, 6),
        'Shaft post': psolid('#C9962E', .3, .45), 'Shaft ring': psolid('#C9962E', .3, .45), 'Shaft brace': psolid('#A87C2A', .3, .5),
        'Lift car floor': DARK2, 'Lift car glow': pneon(SOD, .8), 'Lift car rail': psolid('#D6A445', .1, .5),
        'Shaft B2 back': DARK, 'Shaft B2': pneon(AMB, 7), 'Shaft band': pneon(AMB, 2.2),
        'Bench top': psolid('#4A3A30', .1, .5), 'Bench leg': STEEL_D, 'Bench shelf': STEEL_D,
        'Terminal': DARK, 'Terminal stand': STEEL_D, 'Keyboard': DARK2, 'Terminal text': pneon('#CFF7B0', 4),
        'Bench lamp': psolid('#3A5A4A', .3, .5), 'Bench lamp glow': pneon(WW, 6), 'Bench lamp wire': DARK,
        'Arm base': DARK2, 'Arm link': psolid('#D69A30', .2, .5), 'Arm joint': DARK2, 'Arm grip': STEEL_D,
        'Tool wall': psolid('#2E4A44', .1, .7), 'Tool': STEEL_P, 'Stool': STEEL_D, 'Parts cart': psolid('#3A5A8A', .2, .5),
        'Catwalk': STEEL_D, 'Catwalk rail': psolid('#C9962E', .2, .5), 'Catwalk post': psolid('#C9962E', .2, .5), 'Catwalk light': pneon(SOD, 8),
        'Crate': CRATE[0], 'Pallet truck': psolid('#D69A30', .1, .5), 'Pallet handle': DARK,
        'Reel': psolid('#6B5236', 0, .7), 'Reel core': DARK, 'Slab beam': DARK2, 'Slab light': pneon(PALE, 2),
        'Floor line': psolid('#C99B3C', 0, .6),
    }
    # where the four under plates sit on screen (1440x900 px): things right behind them are dimmed
    def scr(p):
        EL_ = radians(24); C_ = Vector((8, 12, -3)) + Vector((0, -cos(EL_), sin(EL_)))*76
        f_ = Vector((0, cos(EL_), -sin(EL_))); u_ = Vector((0, sin(EL_), cos(EL_)))
        v_ = Vector(p) - C_; df = v_.dot(f_); F_ = 30/36*1440
        return (720 + F_*v_.x/df, 450 - F_*v_.dot(u_)/df)
    PLATES = ((453, 553, 463, 518), (659, 759, 367, 422), (971, 1071, 429, 484), (1060, 1160, 427, 482))
    def behind_plate(o, m=10):
        p = o.matrix_world.translation if o.parent else o.location
        x, y = scr(p)
        return any(a - m <= x <= b + m and c - m <= y <= d + m for (a, b, c, d) in PLATES)
    DSBOX = (1021 - 120, 1021 + 120, 484 - 90, 484 + 30)               # a wider quiet zone round the DATASETS plate (busy rack faces)
    SCBOX = (503 - 90, 503 + 90, 518 - 80, 518 + 40)                   # and round the SCRAPERS plate (the intake racks)
    def in_box(o, B):
        p = o.matrix_world.translation if o.parent else o.location
        x, y = scr(p); a, b, c, d = B
        return a <= x <= b and c <= y <= d
    def in_ds(o): return in_box(o, DSBOX)
    for o in room_obs:
        b = base(o)
        if b == 'Ram hazard':
            if behind_plate(o): setm(o, DARK2)
            continue
        if b == 'Bench lamp glow' and behind_plate(o):
            setm(o, pneon(WW, 2.5)); continue
        if b in ('Port glow', 'Cable band'):
            continue
        if b == 'Intake rack' and in_box(o, SCBOX):
            setm(o, dots('intake q', '#1C1E3A', .2, (.2, .14), (.28, .3), 1.3, (AMB, PALE, SOD, AMB))); continue
        if b == 'Rack' and in_ds(o):
            setm(o, dots('rack q', '#1B1D38', .14, (.16, .12), (.32, .34), 1.1, (AMB, PALE, '#FFD08A', AMB))); continue
        if b == 'Intake strip':
            setm(o, pneon(PORT_P[rs.randrange(6)], 1.4 if behind_plate(o) else 3)); continue
        if b == 'Rack strip':
            y = o.location.y
            c = AMB if y < 18 else SOD
            RSK = float(os.environ.get('ROOMRACKS', 1.0))
            setm(o, pneon(c, RSK*(.3 if in_ds(o) else (.6 if behind_plate(o) else 1.1)))); continue
        if b == 'Rack LED':
            setm(o, pneon(rs.choice([AMB, PALE, GRN, RED]), 1.0 if in_ds(o) else (1.8 if behind_plate(o) else 4))); continue
        if b == 'Intake LED' and behind_plate(o):
            setm(o, pneon(PALE, 1.4)); continue
        if b == 'Zone name':
            setm(o, pneon(AMB, 5)); continue
        if b == 'Aisle glow':
            setm(o, pneon(SOD, .35)); continue
        if b == 'Tank window':
            i = int(round((o.location.x - 3.0)/4.2))
            setm(o, pgrad('#7A3A08', [AMB, GRN, TEAL][max(0, min(2, i))], 2.4, 'Z')); continue
        if b == 'Terminal screen':
            setm(o, pgrad('#06200E', '#13552A', 1.4, 'Z') if o.location.x < 35 else pgrad('#2A1404', '#6A3E0A', 1.4, 'Z')); continue
        if b == 'Parts bin':
            setm(o, pneon(rs.choice([AMB, SOD, GRN]), 1.5)); continue
        if b == 'Coat trim':
            setm(o, pneon(AMB, 5)); continue
        c = pcol(o)
        if c and o.type in ('MESH', 'CURVE'):
            setm(o, PIPE_F[c] if (b.split(' ')[0] in ('Floor', 'Feed', 'Elbow') or b.startswith('Tank feed')) else PIPE[c]); continue
        if b in NAME_SWAP and NAME_SWAP[b] is not None:
            setm(o, NAME_SWAP[b]); continue
        if b == 'Ram':
            r = o.dimensions.x/2
            setm(o, CHROME if r < .7 else psolid('#3A3F70', .4, .4)); continue
    # scraper ports and the glowing bands on their cables: one palette colour per port, front to back
    ports = sorted([o for o in room_obs if base(o) == 'Port glow'], key=lambda o: o.location.y)
    for i, o in enumerate(ports): setm(o, pneon(PORT_P[i % 6], 7))
    bands = sorted([o for o in room_obs if base(o) == 'Cable band'], key=lambda o: o.location.y)
    for o in bands:
        i = min(range(len(ports)), key=lambda j: abs(ports[j].location.y - o.location.y)) if ports else 0
        setm(o, pneon(PORT_P[i % 6], 5))
    # crates: varied painted colours
    for o in room_obs:
        if base(o) == 'Crate': setm(o, rs.choice(CRATE))

    # ------------------------------------------------------------ lights: the cool white ceiling panels become a dim blue fill
    for o in room_obs:
        if o.type != 'LIGHT': continue
        b = base(o); L = o.data
        if b == 'Slab light':   L.color = lin('#6E7EFF'); L.energy = float(os.environ.get('ROOMFILL', 170))
        elif b == 'Scraper light': L.color = lin('#FFC27A'); L.energy = 520
        elif b == 'Pipeline light': L.color = lin('#FFB070'); L.energy = 900
        elif b == 'Aisle light':  L.color = lin('#FFB86A' if o.location.y < 18 else ('#FFE2B8' if o.location.y < 23 else '#FFC890')); L.energy = 700
        elif b == 'Bench light':  L.color = lin('#FFD7A0'); L.energy = 450
        L.name = 'P room ' + b                                   # keep these colours out of paint.py's remap

    # ------------------------------------------------------------ geometry accumulators (one object per material)
    ACC = {}
    def acc(m):
        if m.name not in ACC: ACC[m.name] = (m, [], [])
        return ACC[m.name]
    def a_box(m, c, s, rz=0.0):
        _, V, F = acc(m); k = len(V); ca, sa = cos(rz), sin(rz)
        for dz in (-s[2]/2, s[2]/2):
            for dx, dy in ((-s[0]/2, -s[1]/2), (s[0]/2, -s[1]/2), (s[0]/2, s[1]/2), (-s[0]/2, s[1]/2)):
                V.append((c[0] + dx*ca - dy*sa, c[1] + dx*sa + dy*ca, c[2] + dz))
        F.extend([(k+3, k+2, k+1, k), (k+4, k+5, k+6, k+7), (k, k+1, k+5, k+4), (k+1, k+2, k+6, k+5), (k+2, k+3, k+7, k+6), (k+3, k, k+4, k+7)])
    def frame(d):
        d = Vector(d).normalized()
        t = Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))
        a = d.cross(t).normalized(); b = d.cross(a).normalized()
        return a, b, d
    def a_cyl(m, p1, p2, r, n=12, caps=True):
        _, V, F = acc(m); p1 = Vector(p1); p2 = Vector(p2)
        a, b, d = frame(p2 - p1); k = len(V)
        for p in (p1, p2):
            for i in range(n):
                t = i*tau/n; V.append(tuple(p + (a*cos(t) + b*sin(t))*r))
        F.extend([(k + i, k + (i+1) % n, k + n + (i+1) % n, k + n + i) for i in range(n)])
        if caps: F.append(tuple(k + i for i in reversed(range(n)))); F.append(tuple(k + n + i for i in range(n)))
    def a_torus(m, c, axis, R, r, n=16, nr=6):
        _, V, F = acc(m); c = Vector(c); a, b, d = frame(axis); k = len(V)
        for i in range(n):
            t = i*tau/n; cc = c + (a*cos(t) + b*sin(t))*R; rd = (a*cos(t) + b*sin(t))
            for j in range(nr):
                s = j*tau/nr; V.append(tuple(cc + rd*cos(s)*r + d*sin(s)*r))
        for i in range(n):
            for j in range(nr):
                i2, j2 = (i+1) % n, (j+1) % nr
                F.append((k + i*nr + j, k + i2*nr + j, k + i2*nr + j2, k + i*nr + j2))
    def a_ball(m, c, r, n=10):
        _, V, F = acc(m); k = len(V); mm = max(3, n//2)
        V.append((c[0], c[1], c[2] - r))
        for j in range(1, mm):
            z = -cos(j*pi/mm); rr = sin(j*pi/mm)
            V.extend((c[0] + r*rr*cos(i*tau/n), c[1] + r*rr*sin(i*tau/n), c[2] + r*z) for i in range(n))
        V.append((c[0], c[1], c[2] + r))
        F.extend([(k, k + 1 + (i+1) % n, k + 1 + i) for i in range(n)])
        for j in range(mm - 2):
            q = k + 1 + j*n
            for i in range(n): F.append((q + i, q + (i+1) % n, q + (i+1) % n + n, q + i + n))
        q = k + 1 + n*(mm - 2); top = len(V) - 1
        F.extend([(q + i, q + (i+1) % n, top) for i in range(n)])
    def a_path(m, pts, r, n=8):
        for p, q in zip(pts, pts[1:]): a_cyl(m, p, q, r, n, False)
    def sag(a, b, s, k=10):
        a, b = Vector(a), Vector(b); out = []
        for i in range(k + 1):
            t = i/k; p = a.lerp(b, t); p.z -= s*4*t*(1 - t); out.append(tuple(p))
        return out

    # ------------------------------------------------------------ warm sodium work lamps in wire cages
    BULB = pneon('#FFB060', 45); CAGE = psolid('#2A2C48', .6, .4); HOUSE = psolid('#2F3354', .4, .45)
    LK = float(os.environ.get('ROOMLAMP', 1.2))
    def spot(name, pos, tgt, col, watts, ang=30, blend=.4, rad=.1):
        return globals()['spot'](name, pos, tgt, col, watts*LK, ang, blend, rad)
    NL = [0]; WALL_LAMPS = []
    def cage_lamp(p, out_dir, r=.22, arm=.6, light=False, tgt=None, watts=4000, ang=100):
        """a bulb in a wire cage under a little hood, on a short arm from a wall; out_dir points away from the wall"""
        p = Vector(p); od = Vector(out_dir).normalized()
        c = p + od*arm
        WALL_LAMPS.append((p.copy(), od.copy(), light))
        a_cyl(HOUSE, p, p + od*.08, .16, 10)                              # wall plate
        a_cyl(CAGE, p + od*.04, c + Vector((0, 0, r*1.3)), .035, 6, False)  # arm
        a_cyl(HOUSE, c + Vector((0, 0, r*1.0)), c + Vector((0, 0, r*1.6)), r*1.35, 12)   # hood
        a_ball(BULB, c, r*.72, 10)
        for i in range(5):                                                # the cage
            t = i*tau/5 + .3; q = Vector((cos(t), sin(t), 0))*r
            a_cyl(CAGE, c + q + Vector((0, 0, r*1.0)), c + q*.7 - Vector((0, 0, r*1.0)), .014, 4, False)
        a_torus(CAGE, c - Vector((0, 0, r*.1)), (0, 0, 1), r*.95, .014, 12, 4)
        if light and NL[0] < 13:
            NL[0] += 1
            s = spot('P room lamp', tuple(c - Vector((0, 0, .12))), tgt or tuple(c + od*2 - Vector((0, 0, 4))), lin(os.environ.get('ROOMSPOTC', '#FF9A42')), watts, ang, float(os.environ.get('ROOMBLEND', .35)), .15)
            s.data.name = 'P room lamp'; s.data.use_shadow = True
        return c
    # back wall: lamps above the stations, clear of the Pipelines plate (wall x 3..11)
    for x in (-9.6, -0.6, 14.0, 20.5, 27.0, 33.6):
        cage_lamp((x, IY1, -6.5), (0, -1, 0), arm=.95, light=x in (-0.6, 14.0), tgt=(x, IY1 - 7, RZ0), watts=6000 if x < 5 else 4400)
    for (x, y, tx_, ty_, w_) in ((-6.0, 9.0, -6.0, 9.5, 5000), (26.0, 13.6, 26.5, 14.2, 4500), (35.4, 15.6, 35.4, 15.6, 3000)):
        s_ = spot('P room pool', (x, y, RZ1 - .2), (tx_, ty_, RZ0), lin('#FF9A3C'), w_, 62, .3, .1)   # pools on the station fronts, from lamps hung off the wall tops
        s_.data.name = 'P room pool'
    # left and right walls
    for y in (1.0, 7.0, 13.0, 19.0, 25.0):
        cage_lamp((IX0, y, -4.0), (1, 0, 0), light=y == 7.0, tgt=(IX0 + 6, y, RZ0), watts=6000)
        cage_lamp((IX1, y, -4.0), (-1, 0, 0), light=y == 19.0, tgt=(IX1 - 6, y, RZ0), watts=6000)

    # ------------------------------------------------------------ pipes: flanges, valves, brackets, new runs
    def flanges(m, p1, p2, r, step, off=.6):
        p1, p2 = Vector(p1), Vector(p2); d = p2 - p1; L = d.length; d.normalize()
        t = off
        while t < L - .3:
            c = p1 + d*t
            a_cyl(m, c - d*.07, c + d*.07, r*1.45, 12)
            t += step
    def wheel(m, c, axis, R=.32):
        """a valve hand wheel: rim, four spokes, hub, and the stem down to the pipe"""
        c = Vector(c); a, b, d = frame(axis)
        a_torus(m, c, axis, R, .035, 16, 5)
        for i in range(4):
            t = i*tau/4 + .4; q = (a*cos(t) + b*sin(t))*R
            a_cyl(m, c - q, c + q, .022, 4, False)
        a_cyl(m, c - d*.06, c + d*.06, .07, 8)
    VALVE = psolid('#B23A30', .2, .45); VBODY = psolid('#3A3F6A', .5, .4)
    # the four floor pipes (room.py: y 5.4..7.2, x -3..15.4, z RZ0 + .42, r .2)
    MYs = [5.4, 6.0, 6.6, 7.2]; CN = ['blue', 'red', 'yellow', 'green']
    FLANGE_F = psolid('#3E3A4E', .4, .45)
    for c, y in zip(CN, MYs):
        flanges(FLANGE_F, (-3.0, y, RZ0 + .42), (15.4, y, RZ0 + .42), .2, 2.6, 1.1)
    for x, k in ((1.6, 1), (10.4, 2), (-1.4, 3)):                       # gate valves with hand wheels on top
        y = MYs[k]
        a_box(VBODY, (x, y, RZ0 + .42), (.5, .5, .55))
        a_cyl(VBODY, (x, y, RZ0 + .7), (x, y, RZ0 + 1.15), .05, 6)
        wheel(VALVE, (x, y, RZ0 + 1.18), (0, 0, 1), .3)
    # back wall pipes (room.py: z RZ0 + 6.9 - k*.55, y IY1 - .5): flanges, and wall brackets
    for k, c in enumerate(CN):
        z = RZ0 + 6.9 - k*.55
        flanges(FLANGE[c], (IX0 + .3, IY1 - .5, z), (IX1 - .3, IY1 - .5, z), .2, 4.2, 1.6 + k*.5)
    for x in (-8.0, 16.5, 23.0, 29.5, 36.0):
        wheel(VALVE, (x, IY1 - 1.05, RZ0 + 6.9 - .55), (0, -1, 0), .26)
        a_cyl(VBODY, (x, IY1 - .5, RZ0 + 6.35), (x, IY1 - 1.0, RZ0 + 6.35), .05, 6)
    # a bundle of thick risers in the front-right corner, from the floor up through the gap into the block
    for i, (c, x, y) in enumerate((('red', IX1 - .5, -1.0), ('yellow', IX1 - 1.3, -1.6), ('blue', IX1 - .6, .1))):
        r = .3 if i == 0 else .24
        a_cyl(PIPE[c], (x, y, RZ0), (x, y, SLAB), r, 14)
        flanges(FLANGE[c], (x, y, RZ0), (x, y, SLAB), r, 2.4, .9 + i*.4)
        a_cyl(STEEL_D, (x, y, RZ0 + .02), (x, y, RZ0 + .35), r*1.8, 14)
    wheel(VALVE, (IX1 - 1.3, -2.15, RZ0 + 1.6), (0, -1, 0), .32)
    a_cyl(VBODY, (IX1 - 1.3, -1.6, RZ0 + 1.6), (IX1 - 1.3, -2.1, RZ0 + 1.6), .05, 6)
    for z in (RZ0 + 2.5, RZ0 + 5.5, RZ1 - .4):
        a_box(STEEL_D, (IX1 - .9, -.8, z), (1.6, 2.4, .12))
    # front-left corner: two risers and a pressure gauge
    for i, (c, x, y) in enumerate((('green', IX0 + .5, -.4), ('red', IX0 + 1.2, -1.4))):
        a_cyl(PIPE[c], (x, y, RZ0), (x, y, RZ1 + 1.6), .22, 14)
        flanges(FLANGE[c], (x, y, RZ0), (x, y, RZ1 + 1.6), .22, 2.2, .8 + i*.5)
    for x, y in ((IX0 + .5, -.4), (IX0 + 1.2, -1.4)):                   # elbows into the wall
        a_ball(FLANGE['green' if x < IX0 + 1 else 'red'], (x, y, RZ1 + 1.6), .26, 10)
        a_cyl(PIPE['green' if x < IX0 + 1 else 'red'], (x, y, RZ1 + 1.6), (IX0 - .2, y, RZ1 + 1.6), .22, 12)
    wheel(VALVE, (IX0 + 1.2, -1.95, RZ0 + 2.2), (0, -1, 0), .28)
    # pipes along the left and right walls, low down
    for x, sgn in ((IX0 + .35, 1), (IX1 - .35, -1)):
        for j, (c, z) in enumerate((('blue', RZ0 + .9), ('yellow', RZ0 + 1.4))):
            a_cyl(PIPE[c], (x + sgn*j*.05, -2.6, z), (x + sgn*j*.05, IY1 - .3, z), .16, 12)
            flanges(FLANGE[c], (x, -2.6, z), (x, IY1 - .3, z), .16, 3.0, .8 + j)
        for y in range(-2, int(IY1), 3):
            a_box(STEEL_D, (x - sgn*.05, y + .5, RZ0 + 1.15), (.5, .12, 1.0))

    # ------------------------------------------------------------ cable trays with cable bundles along the walls
    TRAY = psolid('#3C4270', .5, .45); CBL = [psolid(c, 0, .55) for c in ('#1B1C2E', '#26283E', '#3A2430', '#1E3038')]
    def tray(p1, p2, w=.6, ncab=5, side=(0, 0, 0)):
        p1, p2 = Vector(p1), Vector(p2); d = (p2 - p1); L = d.length; d.normalize()
        n = Vector((-d.y, d.x, 0))
        mid = (p1 + p2)/2
        a_box(TRAY, tuple(mid), (L if abs(d.x) > .5 else w, w if abs(d.x) > .5 else L, .05))
        for s_ in (-1, 1):
            e = mid + n*s_*w/2 + Vector((0, 0, .09))
            a_box(TRAY, tuple(e), (L if abs(d.x) > .5 else .04, .04 if abs(d.x) > .5 else L, .18))
        for i in range(ncab):
            o = n*((i - (ncab - 1)/2)*w/(ncab + .5)) + Vector((0, 0, .08 + (i % 2)*.05))
            a_cyl(CBL[i % 4], p1 + o, p2 + o, .055, 6, False)
        t = 1.0
        while t < L:                                                   # hanger rods up to the wall top / slab
            q = p1 + d*t
            a_cyl(STEEL_D, q, q + Vector((0, 0, .9)), .02, 4, False)
            t += 2.5
    tray((IX0 + .55, -2.8, -4.7), (IX0 + .55, IY1 - .4, -4.7), .55, 5)
    tray((IX1 - .55, -2.8, -4.7), (IX1 - .55, IY1 - .4, -4.7), .55, 5)
    tray((IX0 + .6, IY1 - .45, -3.75), (IX1 - .6, IY1 - .45, -3.75), .5, 4)
    # cable drops from the left tray down to the scraper ports, and festoons from the back tray to the racks
    for y, z in zip([8.0, 11.0, 14.0, 17.0, 20.0, 23.0], [RZ0 + 5.4, RZ0 + 4.6, RZ0 + 5.8, RZ0 + 4.8, RZ0 + 5.6, RZ0 + 4.4]):
        for j in range(3):
            a_path(CBL[j], [(IX0 + .35 + j*.09, y - .15 + j*.15, -4.65), (IX0 + .3 + j*.09, y - .1 + j*.12, z + .55)], .045, 6)
    for x0, x1, zz in ((16.2, 19.5, RZ0 + 3.2), (22.5, 25.8, RZ0 + 3.6), (27.0, 30.2, RZ0 + 3.9)):
        for j in range(3):
            a_path(CBL[j], sag((x0 + j*.3, IY1 - .5, -3.8), (x1 - j*.2, 25.4 + .2, RZ0 + 3.85), .8 + j*.2, 10), .05, 6)
    # sagging festoon cables slung between the rams and the walls up in the open gap under the block
    for (a, b, s_) in (((DX0 + 1.6, DY0 + 1.6, 6.5), (IX0 + .3, 10.0, RZ1 + .2), 2.2), ((DX1 - 1.6, DY0 + 1.6, 6.5), (IX1 - .3, 10.0, RZ1 + .2), 2.2),
                       ):
        a_path(CBL[0], sag(a, b, s_, 18), .06, 6)

    # ------------------------------------------------------------ umbilicals: thick cable loops from under the lifted block down to the wall tops
    for (x, ys) in ((IX1 + .5, (3.0, 9.0, 15.0)), (IX0 - .5, (9.0,))):      # (none at the left front: the under card sits there)
        for y in ys:
            for j in range(3):
                a_path(CBL[j], sag((x + (j - 1)*.22, y + j*.15, SLAB - .2), (x + (j - 1)*.22, y + 3.2 + j*.2, RZ1 + .25), 2.2 + j*.35, 14), .085, 6)
            a_box(HAZ, (x, y + 2.9, RZ1 + .45), (.9, .5, .4))                       # the clamp box on the wall top
    def txt_(s_, pos, size, m, rot=(pi/2, 0, 0)): return label('Room stencil', s_, pos, size, m, rot, 0.0, 1.0)
    # ------------------------------------------------------------ the four rams: hazard sleeves, collars, hoses, pumps, lamps, beacons
    HOSE = psolid('#16172A', .1, .5); PUMP = psolid('#3A3F72', .3, .45); BEAC = pneon(RED, 30); LAMPG = pneon('#FFB060', 30)
    for (x, y) in ((DX0 + 1.6, DY0 + 1.6), (DX1 - 1.6, DY0 + 1.6), (DX0 + 1.6, DY1 - 1.6), (DX1 - 1.6, DY1 - 1.6)):
        z1 = RZ1 + 1.0; z2 = z1 + (SLAB - z1)*.55
        a_cyl(HAZ if (x < 14 or y < 14) else STEEL_D, (x, y, RZ0 + .45), (x, y, RZ0 + 1.6), .79, 24)   # striped sleeve at the foot (plain behind the Toolkit plate)
        for zc, r in ((z1, .86), (z2, .68), (SLAB - .3, .55)):
            a_cyl(STEEL_D, (x, y, zc - .16), (x, y, zc + .16), r, 24)
            for i in range(10):
                t = i*tau/10; a_ball(STEEL_P, (x + cos(t)*r, y + sin(t)*r, zc), .045, 6)
        sx = 1 if x < 14 else -1; sy = 1 if y < 14 else -1
        px, py = x + sx*1.7, y + sy*.4
        a_box(PUMP, (px, py, RZ0 + .5), (1.1, .9, 1.0))
        a_box(DARK, (px, py, RZ0 + 1.04), (.9, .7, .08))
        a_ball(pneon(RED, 12), (px - sx*.3, py - .46*sy, RZ0 + .82), .06, 8)
        a_ball(pneon(GRN, 8), (px - sx*.1, py - .46*sy, RZ0 + .82), .06, 8)
        for j, hz in enumerate((z1 - .4, z2 - .5)):                         # two hoses up the ram
            q0 = Vector((px - sx*.3, py + (j - .5)*.3, RZ0 + 1.0)); q3 = Vector((x + sx*.64, y + (j - .5)*.35, hz))
            pts = [q0, q0 + Vector((-sx*.2, 0, .8)), Vector((x + sx*.92, y + (j - .5)*.35, RZ0 + 2.6)), Vector((x + sx*.85, y + (j - .5)*.35, (RZ0 + 2.6 + hz)/2)), q3]
            a_path(HOSE, [tuple(p) for p in smooth_path(pts, 6)], .07, 6)
        if y < 14:                                                         # front rams: a work lamp and a beacon
            cage_lamp((x + sx*.6, y - .1, -.6), (sx, .4, 0), .24, .5, light=True, tgt=(x + sx*9, y + 9, RZ0), watts=9000, ang=80)
            if x > 14:                                                     # (the left one would sit behind the under card)
                a_ball(BEAC, (x, y - .45, 6.4), .14, 10)
                a_cyl(HOUSE, (x, y - .3, 6.4), (x, y - .43, 6.4), .2, 10)
        else:
            a_ball(BEAC, (x, y - .8, RZ1 - .4), .12, 10)
        if x > 14 and y < 14:                                              # the front right ram (the left one is behind the under card)
            zs2 = RZ1 + 1.0 + (SLAB - RZ1 - 1.0)*.55
            a_cyl(HAZ, (x, y, .3), (x, y, .75), .6, 24)                     # a striped band on the middle stage
            for zz in (-1.1, -.4, 1.4, 2.1, 2.8):                           # height marks: small amber lamps up the front
                a_ball(pneon(AMB, 9), (x - .12, y - .6, zz), .045, 6)
            for zz in (zs2 + .8, zs2 + 1.6, zs2 + 2.4):
                a_ball(pneon(AMB, 9), (x - .1, y - .44, zz), .04, 6)
            box('Room ram plate', (x, y - .6, 1.85 - .55), (.78, .05, .34), DARK, .01)
            txt_('RAM 2', (x, y - .63, 1.85 - .62), .22, pemit('#E8B040', '#D69A30', .5), (pi/2, 0, 0))

    # ------------------------------------------------------------ hazard stripes on the floor: lift pit, ram feet, a keep-clear box
    def haz_frame(x0, x1, y0, y1, w=.35, m=None):
        m = m or HAZ_S
        a_box(m, ((x0 + x1)/2, y0 + w/2, RZ0 + .012), (x1 - x0, w, .02)); a_box(m, ((x0 + x1)/2, y1 - w/2, RZ0 + .012), (x1 - x0, w, .02))
        a_box(m, (x0 + w/2, (y0 + y1)/2, RZ0 + .012), (w, y1 - y0 - 2*w, .02)); a_box(m, (x1 - w/2, (y0 + y1)/2, RZ0 + .012), (w, y1 - y0 - 2*w, .02))
    haz_frame(LX0 - .8, LX1 + .8, LY0 - .9, LY1 + .6, .4)
    for (x, y) in ((DX0 + 1.6, DY0 + 1.6), (DX1 - 1.6, DY0 + 1.6), (DX0 + 1.6, DY1 - 1.6)):     # (not the back right ram: behind the Toolkit plate)
        haz_frame(x - 1.7, x + 1.7, y - 1.7, y + 1.7, .3)
    haz_frame(31.2, 38.8, 8.6, 21.2, .25, psolid('#C99B3C', 0, .6))        # the toolkit bay, a plain yellow box
    PAINTY = psolid('#C99B3C', 0, .62); PAINTW = psolid('#B9B6C8', 0, .65)
    for y in (9.4, 23.3):                                               # walkway lines across the floor
        a_box(PAINTY, ((IX0 + IX1)/2, y, RZ0 + .01), (IX1 - IX0 - 1.0, .1, .02))
    for x in range(-8, 38, 3):                                          # dashed centre line of the front aisle
        a_box(PAINTW, (x, 3.7, RZ0 + .01), (1.4, .1, .02))

    # ------------------------------------------------------------ stencils and labels
    STEN = pemit('#F2E3B8', '#D9C9A0', .35); STEN_Y = pemit('#E8B040', '#D69A30', .3); STEN_D = psolid('#1A1830', 0, .7)
    def txt(s, pos, size, m, rot=(pi/2, 0, 0), sp=1.0):
        o = label('Room stencil', s, pos, size, m, rot, 0.0, sp); return o
    FLOOR_R = (0, 0, 0)
    txt('B2', (16.4, .2, RZ0 + .02), 4.2, STEN_Y, FLOOR_R)
    txt('KEEP CLEAR', (LCX, LY0 - 1.5, RZ0 + .02), .6, STEN_Y, FLOOR_R)
    for x in (-3.5, 30.0):                                              # arrows on the floor
        txt('>>', (x, 3.05, RZ0 + .02), .9, STEN, FLOOR_R)
    # back wall: a big painted level mark, tank numbers, rack numbers
    for i, x in enumerate((3.0, 7.2, 11.4)):
        txt('T%d' % (i + 1), (x - .95, 20.0 - 1.16, RZ0 + 5.3), .55, STEN_D, (pi/2, 0, 0))
    txt('PUMP ROOM  >', (34.0, IY1 - .03, RZ0 + 6.0), .5, STEN, (pi/2, 0, 0))
    # ram numbers on their feet
    for i, (x, y) in enumerate(((DX0 + 1.6, DY0 + 1.6), (DX1 - 1.6, DY0 + 1.6))):
        txt('R%d' % (i + 1), (x, y - 1.12, RZ0 + 2.2), .5, STEN_Y, (pi/2, 0, 0))
        a_box(DARK, (x, y - 1.0, RZ0 + 2.2), (.75, .2, .6))

    # ------------------------------------------------------------ light-box signs (lit from inside, one flat colour, bold letters)
    def lbox(word, c, pos, w, h, ink='#1B1622', face='-y', s=2.2, rod_to=None):
        x, y, z = pos
        if face == '-y':
            box('Room lightbox', (x, y, z), (w, .26, h), pgrad(c, c, s, 'Z'), .01)
            box('Room lightbox rim', (x, y + .02, z), (w + .12, .22, h + .12), DARK, .01)
            label('Room lightbox text', word, (x, y - .135, z - h*.04), h*.92, psolid(ink, 0, .5), (pi/2, 0, 0), .0)
        elif face == '+x':
            box('Room lightbox', (x, y, z), (.26, w, h), pgrad(c, c, s, 'Z'), .01)
            box('Room lightbox rim', (x - .02, y, z), (.22, w + .12, h + .12), DARK, .01)
            label('Room lightbox text', word, (x + .135, y, z - h*.04), h*.62, psolid(ink, 0, .5), (pi/2, 0, pi/2), .0)
        if rod_to is not None:
            for dx in (-w*.35, w*.35):
                rod('Room lightbox rod', (x + dx, y, z + h/2), (x + dx, y, rod_to), .02, STEEL_D, 4)
    lbox('EXIT', '#3FBF6E', (IX0 + .2, 26.8, -6.6), 1.4, .5, '#0E2A18', '+x')
    lbox('24H', '#FF3A24', (IX0 + .2, 3.0, -6.0), 1.2, .5, '#FFF1DA', '+x', 1.8)
    # an exit door under the green box
    box('Room door', (IX0 + .05, 26.8, RZ0 + 1.3), (.12, 1.4, 2.6), psolid('#2E4A44', .2, .55), .01)
    box('Room door frame', (IX0 + .03, 26.8, RZ0 + 1.35), (.1, 1.7, 2.8), HAZ_S, .0)

    # ------------------------------------------------------------ catwalk railings and a gallery
    RAIL = psolid('#C9962E', .25, .5)
    for z in (RZ1 - .4, RZ1 + .1):
        a_cyl(RAIL, (IX0 + .2, IY1 - 1.4, z), (IX1 - .2, IY1 - 1.4, z), .03, 6, False)
    # railings round the lift pit
    for (a, b) in (((LX0 - .6, LY0 - .7), (LX0 + .9, LY0 - .7)), ((LX1 - .9, LY0 - .7), (LX1 + .6, LY0 - .7)),
                   ((LX0 - .6, LY0 - .7), (LX0 - .6, LY1 + .5)), ((LX1 + .6, LY0 - .7), (LX1 + .6, LY1 + .5))):
        for z in (RZ0 + .55, RZ0 + 1.05):
            a_cyl(RAIL, (a[0], a[1], z), (b[0], b[1], z), .03, 6, False)
        n_ = max(1, int(Vector((b[0] - a[0], b[1] - a[1])).length/1.2))
        for i in range(n_ + 1):
            t = i/n_; q = (a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*t)
            a_cyl(RAIL, (q[0], q[1], RZ0), (q[0], q[1], RZ0 + 1.08), .028, 6, False)

    # ------------------------------------------------------------ crates, drums, gas bottles, pallets, toolboxes
    PALLET = psolid('#5C4A36', 0, .8)
    def crate(x, y, z, s, rz=0.0):
        m = rs.choice(CRATE)
        a_box(m, (x, y, z + s[2]/2), s, rz)
        a_box(STEEN, (x, y, z + s[2]/2), (s[0]*1.02, s[1]*1.02, .08), rz)
    STEEN = psolid('#2A2438', .2, .6)
    def drum(x, y, z=RZ0, m=None):
        m = m or rs.choice(DRUM)
        a_cyl(m, (x, y, z), (x, y, z + .9), .3, 14)
        for zz in (.3, .6): a_cyl(STEEN, (x, y, z + zz - .02), (x, y, z + zz + .02), .31, 14)
    def pallet(x, y, rz=0.0):
        a_box(PALLET, (x, y, RZ0 + .07), (1.2, 1.0, .14), rz)
    # front-left corner
    pallet(-7.6, -.6); crate(-7.6, -.6, RZ0 + .14, (1.1, .9, .8)); crate(-7.5, -.6, RZ0 + .94, (.9, .8, .6), .1)
    pallet(-6.2, .9, .2); crate(-6.2, .9, RZ0 + .14, (1.0, .9, .9), .2)
    for (x, y) in ((-9.2, 3.0), (-8.5, 3.4), (-9.0, 3.9), (-8.3, 4.3), (-9.4, 4.8)): drum(x, y)
    # back wall, between the scraper screen and the tanks
    for (x, y) in ((-1.4, 27.6), (-.7, 27.9), (-1.1, 27.0)): drum(x, y, m=DRUM[1])
    for i, x in enumerate((1.4, 1.75, 2.1)):                          # gas bottles chained to the wall
        a_cyl(psolid(['#3F8A63', '#C9C2D8', '#3D5AA8'][i], .3, .4), (x, IY1 - .35, RZ0), (x, IY1 - .35, RZ0 + 1.5), .14, 10)
        a_ball(psolid(['#3F8A63', '#C9C2D8', '#3D5AA8'][i], .3, .4), (x, IY1 - .35, RZ0 + 1.5), .14, 8)
    a_cyl(STEEL_D, (1.2, IY1 - .5, RZ0 + 1.0), (2.3, IY1 - .5, RZ0 + 1.0), .02, 4, False)
    # right front: pallets of crates, a drum cluster, near the reels
    pallet(34.4, .2); crate(34.4, .2, RZ0 + .14, (1.1, .95, .75)); crate(34.5, .2, RZ0 + .89, (1.0, .9, .7), -.1)
    pallet(35.9, 2.2, .3); crate(35.9, 2.2, RZ0 + .14, (1.0, 1.0, .9), .3)
    for (x, y) in ((28.4, .6), (29.0, 1.1), (28.5, 1.6)): drum(x, y, m=DRUM[2])
    # between the rack walls and the toolkit
    for i in range(4): crate(32.3, 23.0 + i*1.15, RZ0, (1.0, 1.0, .8 + (i % 2)*.3), .05*i)
    for (x, y) in ((32.2, 27.8), (32.9, 27.6)): drum(x, y)
    # toolboxes and a parts trolley by the benches
    for (x, y, c) in ((33.0, 10.0, '#B2402F'), (37.9, 10.4, '#3D5AA8'), (33.2, 20.4, '#B2402F')):
        a_box(psolid(c, .3, .45), (x, y, RZ0 + .45), (.9, .55, .9)); a_box(STEEN, (x, y - .28, RZ0 + .55), (.8, .02, .04))
    # the scraper racks get a fan of patch cables between them
    for (x, y) in ((-8.4, 12.0), (-6.1, 12.0), (-3.8, 12.0)):
        for j in range(3):
            a_path(CBL[j], sag((x - .6 + j*.5, y + .6, RZ0 + 2.5), (x - .4 + j*.45, y + 5.5 - .6, RZ0 + 2.5), .6 + .2*j, 8), .035, 5)

    # ------------------------------------------------------------ the front aisle: a forklift with a load, barriers, cones
    def a_cone(m, p1, p2, r1, r2, n=12):
        _, V, F = acc(m); p1 = Vector(p1); p2 = Vector(p2)
        a, b, d = frame(p2 - p1); k = len(V)
        for p, r in ((p1, r1), (p2, r2)):
            for i in range(n):
                t = i*tau/n; V.append(tuple(p + (a*cos(t) + b*sin(t))*r))
        F.extend([(k + i, k + (i+1) % n, k + n + (i+1) % n, k + n + i) for i in range(n)])
        F.append(tuple(k + i for i in reversed(range(n)))); F.append(tuple(k + n + i for i in range(n)))
    FK = psolid('#E0962E', .2, .45); FKD = psolid('#262840', .3, .5); TYRE = psolid('#15151F', 0, .7)
    fx, fy = 11.8, .3
    a_box(FK, (fx, fy, RZ0 + .75), (2.2, 1.2, .8))
    a_box(FKD, (fx + 1.2, fy, RZ0 + .8), (.5, 1.25, .95))
    a_box(FKD, (fx + .25, fy, RZ0 + 1.3), (.55, .6, .3)); a_box(FKD, (fx + .5, fy, RZ0 + 1.65), (.12, .6, .6))
    for dx in (-.75, .85):
        for dy in (-.55, .55):
            a_cyl(FKD, (fx + dx, fy + dy, RZ0 + 1.15), (fx + dx, fy + dy, RZ0 + 2.6), .045, 6, False)
    a_box(FKD, (fx + .05, fy, RZ0 + 2.62), (1.75, 1.25, .07))
    a_ball(pneon(AMB, 24), (fx + .6, fy, RZ0 + 2.74), .1, 8)
    for dy in (-.42, .42): a_box(FKD, (fx - 1.2, fy + dy, RZ0 + 1.65), (.12, .14, 2.9))
    a_box(FKD, (fx - 1.2, fy, RZ0 + 3.05), (.12, .98, .12)); a_box(FKD, (fx - 1.27, fy, RZ0 + 1.0), (.1, 1.0, .5))
    for dy in (-.3, .3): a_box(STEEL_D, (fx - 1.9, fy + dy, RZ0 + .74), (1.25, .12, .05))
    a_box(PALLET, (fx - 1.95, fy, RZ0 + .84), (1.2, 1.0, .12))
    a_box(CRATE[3], (fx - 1.95, fy, RZ0 + 1.3), (1.1, .9, .8)); a_box(STEEN, (fx - 1.95, fy, RZ0 + 1.3), (1.12, .92, .07))
    for (dx, r) in ((-.7, .3), (.85, .28)):
        for dy in (-.64, .64): a_cyl(TYRE, (fx + dx, fy + dy - .1, RZ0 + r), (fx + dx, fy + dy + .1, RZ0 + r), r, 12)
    HAZ_RW = hazard('#ECE6D8', '#C8302A', .32)
    def barrier(x, y, rz, L=1.7):
        d = Vector((cos(rz), sin(rz), 0)); n = Vector((-d.y, d.x, 0)); c = Vector((x, y, RZ0))
        a_box(HAZ_RW, (x, y, RZ0 + .88), (L, .06, .26), rz)
        for sd in (-1, 1):
            e = c + d*sd*L*.4
            for sn_ in (-1, 1): a_cyl(STEEL_D, tuple(e + n*sn_*.28), tuple(e + Vector((0, 0, 1.0))), .025, 4, False)
    for (x, y, rz) in ((12.4, 8.3, .35), (15.3, 8.5, -.3), (35.0, -1.9, 0.0), (-3.4, 9.4, 1.4)):
        barrier(x, y, rz)
    CONE = psolid('#E2662A', 0, .5); CONEW = psolid('#ECE6D8', 0, .5)
    for (x, y) in ((13.9, 7.7), (17.6, 2.9), (-3.7, 4.7), (33.4, -1.7), (36.6, -2.3), (19.9, 7.4), (26.7, 7.4)):
        a_box(FKD, (x, y, RZ0 + .02), (.42, .42, .04)); a_cone(CONE, (x, y, RZ0 + .04), (x, y, RZ0 + .7), .17, .03, 10)
        a_cone(CONEW, (x, y, RZ0 + .34), (x, y, RZ0 + .46), .11, .085, 10)

    # ------------------------------------------------------------ globe work lamps hung on long cables from under the lifted block
    GLOBE = pneon('#FFC27A', 30)
    for x in (-7.8, -0.6, 13.6, 17.6, 34.8):
        a_cyl(CBL[0], (x, .6, SLAB - .05), (x, .6, 4.3), .025, 4, False)
        a_cone(HOUSE, (x, .6, 4.3), (x, .6, 3.92), .06, .36, 12)
        a_ball(GLOBE, (x, .6, 3.86), .2, 10)
    # ------------------------------------------------------------ a steel footbridge over the floor pipes, with railings
    bx, by0, by1, bz = 4.8, 4.2, 8.4, RZ0 + 1.05
    a_box(STEEL_D, (bx, (by0 + by1)/2, bz), (1.1, 1.8, .06))
    for (ya, yb, za, zb) in ((by0 - .9, by0 + .3, RZ0, bz), (by1 - .3, by1 + .9, bz, RZ0)):
        for i in range(5):
            t = (i + .5)/5; a_box(STEEL_D, (bx, ya + (yb - ya)*t, za + (zb - za)*t), (1.1, .26, .05))
    for sd in (-1, 1):
        x = bx + sd*.55
        pts = [(x, by0 - .9, RZ0 + 1.0), (x, by0 + .3, bz + 1.0), (x, by1 - .3, bz + 1.0), (x, by1 + .9, RZ0 + 1.0)]
        a_path(RAIL, pts, .03, 5)
        for q in pts: a_cyl(RAIL, (q[0], q[1], q[2] - 1.0), q, .022, 4, False)
    # ------------------------------------------------------------ painted bays at the front edge, small wall stencils
    def bay(x0, x1, y0, y1, num, w=.09):
        for (cx, cy, sx_, sy_) in (((x0 + x1)/2, y0, x1 - x0, w), ((x0 + x1)/2, y1, x1 - x0, w), (x0, (y0 + y1)/2, w, y1 - y0), (x1, (y0 + y1)/2, w, y1 - y0)):
            a_box(PAINTW, (cx, cy, RZ0 + .011), (sx_, sy_, .02))
        if num: txt(num, (x0 + .55, y1 - .45, RZ0 + .02), .5, STEN, FLOOR_R)
    bay(-5.5, -.1, -2.35, -.75, '07')
    bay(20.4, 26.6, -2.3, -.1, '08')
    a_box(HAZ, (8.9, -1.55, RZ0 + .011), (2.6, 1.4, .02))                     # a hatched no-parking box
    txt('HIGH VOLTAGE', (IX1 - .03, 7.2, RZ0 + 3.05), .3, STEN_Y, (pi/2, 0, -pi/2))
    txt('NO SMOKING', (IX0 + .03, 15.6, RZ0 + 2.7), .34, STEN, (pi/2, 0, pi/2))
    txt('AUTHORISED STAFF ONLY', (13.95, IY1 - .035, RZ0 + 3.05), .22, STEN, (pi/2, 0, 0))
    txt('MIND THE STEP', (4.8, 4.1, RZ0 + .02), .3, STEN_Y, FLOOR_R)
    # ------------------------------------------------------------ the tanks: bands, ladders, top rails
    for (x, y) in ((3.0, 20.0), (7.2, 20.0), (11.4, 20.0)):
        for z in (RZ0 + 2.6, RZ0 + 4.7):
            a_cyl(TANK_BAND, (x, y, z - .08), (x, y, z + .08), 1.53, 32)
        a_ = radians(-128); cx, cy = x + cos(a_)*1.62, y + sin(a_)*1.62; tx, ty = -sin(a_), cos(a_)
        for sd in (-1, 1):
            a_cyl(STEEL_P, (cx + tx*sd*.2, cy + ty*sd*.2, RZ0), (cx + tx*sd*.2, cy + ty*sd*.2, RZ0 + 6.6), .03, 5, False)
        z = RZ0 + .4
        while z < RZ0 + 6.4:
            a_cyl(STEEL_P, (cx - tx*.2, cy - ty*.2, z), (cx + tx*.2, cy + ty*.2, z), .022, 4, False); z += .34
        TRAIL = psolid('#6A5A3A', .3, .55)                               # dull: the tank tops sit behind the Pipelines plate
        a_torus(TRAIL, (x, y, RZ0 + 6.75), (0, 0, 1), 1.25, .03, 24, 4)
        for i in range(6):
            t = i*tau/6 + .3; a_cyl(TRAIL, (x + cos(t)*1.25, y + sin(t)*1.25, RZ0 + 6.1), (x + cos(t)*1.25, y + sin(t)*1.25, RZ0 + 6.78), .022, 4, False)

    # ------------------------------------------------------------ the back wall over the rack walls: louvres, fuse panels, a stencil
    LOUV = psolid('#1C1E44', .2, .6); LOUV2 = psolid('#3A3F86', .2, .55)
    for x in (17.4, 30.2):
        a_box(LOUV, (x, IY1 - .06, -6.6), (2.1, .1, .95))
        for j in range(5): a_box(LOUV2, (x, IY1 - .13, -6.98 + j*.19), (1.96, .06, .05))
    for x in (15.9, 20.6, 27.0, 33.2):
        a_box(psolid('#4A4F8C', .3, .5), (x, IY1 - .12, -6.55), (.7, .2, .9))
        a_ball(pneon(rs.choice([RED, GRN, AMB]), 10), (x - .15, IY1 - .23, -6.3), .05, 6)
        a_ball(pneon(rs.choice([GRN, AMB]), 10), (x + .1, IY1 - .23, -6.3), .05, 6)
    txt('DATA HALL  D1 - D3', (23.8, IY1 - .03, -6.62), .5, STEN, (pi/2, 0, 0))

    # ------------------------------------------------------------ blade signs off the side walls, stacked letters facing the camera
    def shade_(c, k):
        r, g, b = lin(c); return '#%02X%02X%02X' % tuple(int(255*min(1, max(0, v*k))**(1/2.2)) for v in (r, g, b))
    def blade(word, c, x, y, z, size=.5, ink='#1B1622', wall_x=None, ink_m=None, gs=.75):
        letters = '\n'.join(word.replace(' ', ''))
        n = len(word.replace(' ', '')); hh = n*size*.93 + .55; ww = size*1.55
        box('Room blade', (x, y, z), (ww, .24, hh), pgrad(shade_(c, .6), c, gs, 'Z'), .01)
        for zz in (z + hh/2 + .05, z - hh/2 - .05): box('Room blade rim', (x, y, zz), (ww + .1, .28, .1), DARK, .01)
        label('Room blade text', letters, (x, y - .135, z - size*.05), size, ink_m or psolid(ink, 0, .5), (pi/2, 0, 0), .0, .93)
        if wall_x is not None:
            for zz in (z + hh/2 - .3, z - hh/2 + .3): a_cyl(STEEL_D, (wall_x, y, zz), (x, y, zz), .04, 6, False)
    blade('INTAKE', '#E8861E', IX0 + 1.25, 8.0, -6.0, .64, wall_x=IX0, gs=.5)
    blade('BENCH', '#C8301E', IX1 - 1.25, 8.0, -6.0, .68, wall_x=IX1, ink_m=pneon('#FFF1DA', 7))

    # ------------------------------------------------------------ the front aisle, more clutter: a tug with a trailer of cable reels, a pipe stack, bollards
    TUG = psolid('#C9622A', .2, .45); REELW = psolid('#8A5A34', 0, .7); REELC = psolid('#22243A', .1, .5)
    tx0, ty0 = 25.0, -1.25
    a_box(TUG, (tx0, ty0, RZ0 + .55), (2.0, 1.2, .62))
    a_box(TUG, (tx0 + .62, ty0, RZ0 + 1.05), (.56, 1.12, .42))
    a_box(FKD, (tx0 - .5, ty0, RZ0 + 1.12), (.16, .8, .55)); a_box(FKD, (tx0 - .3, ty0, RZ0 + .9), (.5, .8, .1))
    a_cyl(FKD, (tx0 + .32, ty0, RZ0 + 1.2), (tx0 + .14, ty0, RZ0 + 1.5), .03, 5, False)
    a_torus(FKD, (tx0 + .12, ty0, RZ0 + 1.52), (.5, 0, 1), .17, .02, 10, 4)
    for dx in (-.85, .85):
        for dy in (-.55, .55): a_cyl(FKD, (tx0 + dx*.9, ty0 + dy, RZ0 + .85), (tx0 + dx*.9, ty0 + dy, RZ0 + 2.15), .035, 5, False)
    a_box(FKD, (tx0, ty0, RZ0 + 2.17), (1.75, 1.22, .06))
    a_ball(pneon(AMB, 24), (tx0 + .55, ty0, RZ0 + 2.3), .09, 8)
    a_box(pneon('#FFE6B0', 18), (tx0 + 1.01, ty0 - .38, RZ0 + .75), (.04, .2, .12)); a_box(pneon('#FFE6B0', 18), (tx0 + 1.01, ty0 + .38, RZ0 + .75), (.04, .2, .12))
    for dx in (-.62, .62):
        for dy in (-.66, .66): a_cyl(TYRE, (tx0 + dx, ty0 + dy - .09, RZ0 + .27), (tx0 + dx, ty0 + dy + .09, RZ0 + .27), .27, 12)
    a_box(FKD, (tx0 - 1.25, ty0, RZ0 + .34), (.55, .12, .08))
    trx = tx0 - 2.75
    a_box(STEEL_D, (trx, ty0, RZ0 + .48), (2.4, 1.3, .1))
    for dy in (-.66, .66): a_cyl(TYRE, (trx, ty0 + dy - .08, RZ0 + .24), (trx, ty0 + dy + .08, RZ0 + .24), .24, 12)
    for rx in (trx - .6, trx + .6):                                    # two cable reels, discs facing the aisle
        for dy in (-.47, .47): a_cyl(REELW, (rx, ty0 + dy - .04, RZ0 + 1.12), (rx, ty0 + dy + .04, RZ0 + 1.12), .58, 18)
        a_cyl(REELC, (rx, ty0 - .44, RZ0 + 1.12), (rx, ty0 + .44, RZ0 + 1.12), .44, 16)
        a_cyl(STEEL_P, (rx, ty0 - .55, RZ0 + 1.12), (rx, ty0 + .55, RZ0 + 1.12), .07, 8)
    PSTK = psolid('#7E86AE', .6, .38)
    for (sx_, sy_) in ((-4.3, -1.6), (-1.3, -1.6)):                     # the pipe stack on two trestles
        for dy in (-.75, .75): a_cyl(STEEL_D, (sx_, sy_ + dy, RZ0), (sx_, sy_ + dy*.6, RZ0 + .45), .05, 5, False)
        a_box(STEEL_D, (sx_, sy_, RZ0 + .46), (.14, 1.7, .1))
    for (lay, n_) in ((0, 4), (1, 3), (2, 2)):
        for i in range(n_):
            y_ = -1.6 + (i - (n_ - 1)/2)*.4; z_ = RZ0 + .69 + lay*.34
            a_cyl(PSTK, (-4.8, y_, z_), (-.8, y_, z_), .19, 12)
            cc = rs.choice(list(FLANGE.values()))
            for ex in (-4.82, -.78): a_cyl(cc, (ex - .02, y_, z_), (ex + .02, y_, z_), .2, 12)
    BOL = psolid('#D6A445', .1, .5)
    for x in (-6.5, 1.0, 7.0, 9.0, 20.0, 29.5, 34.0):                    # bollards along the front edge
        a_cyl(BOL, (x, -2.55, RZ0), (x, -2.55, RZ0 + .95), .13, 10)
        for zb in (.55, .78): a_cyl(STEN_D, (x, -2.55, RZ0 + zb), (x, -2.55, RZ0 + zb + .08), .135, 10)
        a_ball(pneon(AMB, 6), (x, -2.55, RZ0 + 1.0), .06, 6)
    # ------------------------------------------------------------ tripod floodlights on the front aisle, aimed into the stations
    FLD = psolid('#2C2E4C', .4, .45); FLG = pneon('#FFC27A', 22)
    for (x, y, tx_, ty_) in ((3.6, -1.6, -5.5, 13.5), (27.6, -1.4, 26.0, 16.0)):
        top = Vector((x, y, RZ0 + 2.3))
        for i in range(3):
            t = i*tau/3 + .5; a_cyl(FLD, (x + cos(t)*.6, y + sin(t)*.6, RZ0), tuple(top), .025, 4, False)
        a_cyl(FLD, tuple(top), tuple(top + Vector((0, 0, .35))), .03, 4, False)
        d = (Vector((tx_, ty_, RZ0)) - (top + Vector((0, 0, .5)))).normalized()
        c = top + Vector((0, 0, .5))
        a_cyl(FLD, tuple(c - d*.25), tuple(c + d*.12), .34, 12)          # the lamp head, a short square-ish drum
        a_cyl(FLG, tuple(c + d*.12), tuple(c + d*.14), .29, 12)
        if NL[0] < 13:
            NL[0] += 1
            s_ = spot('P room flood', tuple(c + d*.3), (tx_, ty_, RZ0), lin('#FFA850'), 3500, 42, .6, .2); s_.data.name = 'P room flood'
        a_path(CBL[0], sag(tuple(c - d*.25), (x + .4, y + 1.6, RZ0 + .03), .6, 6), .03, 5)

    # ------------------------------------------------------------ a stair up the left wall to the back catwalk, with railings
    sx0, sx1 = IX0 + .1, IX0 + 1.2; y0s, y1s = 18.2, IY1 - 1.4; z0s, z1s = RZ0, RZ1 - .9
    n_ = 22
    for i in range(n_):
        t = (i + .5)/n_; y = y0s + (y1s - y0s)*t; z = z0s + (z1s - z0s)*t
        a_box(STEEL_D, ((sx0 + sx1)/2, y, z), (sx1 - sx0, (y1s - y0s)/n_*1.05, .06))
    for x in (sx0 + .02, sx1):
        a_cyl(STEEL_D, (x, y0s, z0s), (x, y1s, z1s), .05, 5, False)                         # stringers
        a_cyl(RAIL, (x, y0s, z0s + 1.0), (x, y1s, z1s + 1.0), .03, 5, False)                 # handrails
        for i in range(0, n_ + 1, 4):
            t = i/n_; y = y0s + (y1s - y0s)*t; z = z0s + (z1s - z0s)*t
            a_cyl(RAIL, (x, y, z), (x, y, z + 1.0), .022, 4, False)
    a_box(STEEL_D, ((sx0 + sx1)/2 + .6, y1s + .7, z1s), (2.3, 1.4, .08))                    # landing joins the catwalk

    # ------------------------------------------------------------ an operator's desk between the scrapers and the tanks
    DESK = psolid('#3A3460', .2, .5)
    a_box(DESK, (-.2, 15.2, RZ0 + .5), (2.6, .9, 1.0)); a_box(DARK, (-.2, 15.2, RZ0 + 1.02), (2.7, 1.0, .05))
    for i, (x, c1, c2) in enumerate(((-1.0, '#2A1404', '#6A3E0A'), (.6, '#06200E', '#13552A'))):
        a_box(DARK2, (x, 15.45, RZ0 + 1.42), (.75, .65, .7))                                # a CRT terminal
        box('Room desk screen', (x, 15.11, RZ0 + 1.44), (.56, .02, .44), pgrad(c1, c2, 1.8, 'Z'), 0)
    a_box(DARK, (-.2, 14.4, RZ0 + .45), (.5, .5, .08)); a_cyl(STEEL_D, (-.2, 14.4, RZ0), (-.2, 14.4, RZ0 + .45), .03, 4, False)
    cage_lamp((-.2, 15.6, RZ0 + 1.05), (0, -1, .01), .14, .01)
    for j in range(3):
        a_path(CBL[j], sag((-.2 + j*.2, 15.7, RZ0 + .9), (-2.2 + j*.1, 16.6, RZ0 + .03), .3, 6), .03, 5)

    # ------------------------------------------------------------ switchboards with rows of small lamps on the side walls, near the front
    SWB = dots('switch', '#2A2E5E', .22, (.2, .16), (.34, .36), 2.0, (AMB, RED, AMB, PALE))
    a_box(SWB, (IX0 + .3, 9.6, RZ0 + 1.3), (.6, 2.6, 2.6)); a_box(DARK, (IX0 + .3, 9.6, RZ0 + 2.66), (.7, 2.8, .12))
    a_box(SWB, (IX1 - .3, 7.2, RZ0 + 1.3), (.6, 2.8, 2.6)); a_box(DARK, (IX1 - .3, 7.2, RZ0 + 2.66), (.7, 3.0, .12))
    a_box(DARK2, (IX1 - .3, 24.6, RZ0 + 1.2), (.6, 3.4, 2.4))              # plain: it sits behind the Toolkit plate

    # ------------------------------------------------------------ floor detail: a drain channel with a grate, manhole covers, oil stains
    GRATE = psolid('#141530', .3, .5); GRB = psolid('#4A4F8A', .5, .4)
    a_box(GRATE, ((IX0 + IX1)/2, 9.0, RZ0 + .006), (IX1 - IX0 - 1.0, .45, .012))
    x = IX0 + 1.0
    while x < IX1 - 1.0:
        a_box(GRB, (x, 9.0, RZ0 + .016), (.05, .42, .012)); x += .32
    for (x, y) in ((-4.0, 1.2), (20.2, 1.6), (31.5, 12.4)):
        a_cyl(GRB, (x, y, RZ0 + .004), (x, y, RZ0 + .02), .55, 20); a_cyl(GRATE, (x, y, RZ0 + .02), (x, y, RZ0 + .024), .42, 20)
    STAIN = psolid('#1C1E4A', 0, .2)
    for (x, y, sx_, sy_, r_) in ((9.0, 12.5, 2.6, 1.4, .3), (17.6, 6.0, 1.8, 1.0, -.2), (-1.5, 6.2, 1.6, 1.2, .5), (33.0, 4.0, 2.0, 1.1, .1), (24.0, 18.6, 2.4, .9, 0)):
        a_box(STAIN, (x, y, RZ0 + .003), (sx_, sy_, .006), r_)

    # ------------------------------------------------------------ dotted lights set in the floor along the aisle edges and the wall bases
    DOT_A = pneon(AMB, 9); DOT_P = pneon(PALE, 7); DOT_R = pneon(RED, 9)
    x = IX0 + .6
    while x < IX1 - .4:
        a_box(DOT_A, (x, 2.75, RZ0 + .015), (.16, .16, .03))
        a_box(DOT_R, (x + .25, IY1 - .25, RZ0 + .015), (.16, .16, .03))
        x += 1.6
    y = DY0 + .6
    while y < IY1 - .4:
        a_box(DOT_A, (IX0 + .25, y, RZ0 + .015), (.16, .16, .03)); a_box(DOT_A, (IX1 - .25, y, RZ0 + .015), (.16, .16, .03))
        y += 2.4
    # ------------------------------------------------------------ a painted crossing over the front aisle, arrows on the floor
    ZEB = psolid('#D8D4E4', 0, .6)
    for xc in (20.6, -2.8):
        for i in range(6): a_box(ZEB, (xc - 1.5 + i*.6, 3.7, RZ0 + .008), (.32, 1.5, .014))
    for (x, y, rz) in ((9.0, 3.7, 0.0), (26.0, 3.7, 0.0), (-6.5, 3.7, pi)):
        a_box(PAINTW, (x, y, RZ0 + .008), (1.3, .16, .014), rz)
        for sd in (-1, 1): a_box(PAINTW, (x + cos(rz)*.5 - .2*cos(rz), y + sd*.22, RZ0 + .008), (.6, .14, .014), rz + sd*.6*(1 if rz == 0 else -1))
    # ------------------------------------------------------------ the scraper screen becomes a wall of monitors in dark bezels
    BEZ = psolid('#17182E', .3, .5)
    sx0_, sx1_, sz0_, sz1_ = -9.1, -2.1, RZ0 + 3.0, RZ0 + 6.2
    for i in range(6):
        for j in range(3):
            cx_ = sx0_ + (i + .5)*(sx1_ - sx0_)/6; cz_ = sz0_ + (j + .5)*(sz1_ - sz0_)/3
            w_, h_ = (sx1_ - sx0_)/6, (sz1_ - sz0_)/3
            for (dx, dz, ww_, hh_) in ((0, h_/2 - .05, w_, .1), (0, -h_/2 + .05, w_, .1), (w_/2 - .05, 0, .1, h_), (-w_/2 + .05, 0, .1, h_)):
                a_box(BEZ, (cx_ + dx, IY1 - .1, cz_ + dz), (ww_, .1, hh_))
            if rs.random() < .4:
                box('Room monitor', (cx_, IY1 - .09, cz_), (w_ - .2, .02, h_ - .2), pgrad(*rs.choice([('#06200E', '#1A5A30'), ('#2A1404', '#7A4A10'), ('#2A1404', '#6A3E0A')]), 1.1, 'Z'), 0)
    # ------------------------------------------------------------ dotted lamps along the side wall tops, red lights down the piers
    DOT_W = pneon('#FFB060', 10)
    y = DY0 + .5
    while y < IY1 - 1.0:
        a_box(DOT_W, (IX0 + .12, y, RZ1 + .06), (.18, .18, .1)); a_box(DOT_W, (IX1 - .12, y, RZ1 + .06), (.18, .18, .1))
        y += 1.8
    PIERL = pneon(RED, 25)
    for x in (-10.0, 0.0, 10.0, 20.0, 30.0, 38.0):
        z = RZ0 - 1.6 - 4.0; k = 0
        while z > -70:
            a_box(PIERL, (x, DY0 + .66, z), (.22, .1, .22)); z -= 7.0 + (k % 2)*2.0; k += 1
        a_box(HAZ, (x, DY0 + .68, RZ0 - 2.4), (1.62, .06, .8))
    # ------------------------------------------------------------ a cool rim light from the back wall top: thin bright edges on everything, painted-style
    RIMW = float(os.environ.get('ROOMRIM', 2600))
    if RIMW > 0:
        rl_ = area('P room rim', ((IX0 + IX1)/2, IY1 - .8, RZ1 - .3), (radians(-62), 0, 0), IX1 - IX0 - 2, lin('#86A4FF'), RIMW, 'RECTANGLE', .8)
        rl_.data.name = 'P room rim'; rl_.visible_camera = False; rl_.visible_glossy = False
    # ------------------------------------------------------------ a lit doorway in the back wall between the tanks and the racks: warm light from a corridor beyond
    dx0, dx1, dz1 = 13.25, 14.65, RZ0 + 2.7
    box('Room doorway light', ((dx0 + dx1)/2, IY1 - .03, (RZ0 + dz1)/2), (dx1 - dx0, .02, dz1 - RZ0), pgrad('#FF8A3C', '#FFD9A0', 3.2, 'Z'), 0)
    for (x, w_) in ((dx0 - .1, .2), (dx1 + .1, .2)): a_box(HAZ_S, (x, IY1 - .08, (RZ0 + dz1)/2), (w_, .12, dz1 - RZ0))
    a_box(HAZ_S, ((dx0 + dx1)/2, IY1 - .08, dz1 + .1), (dx1 - dx0 + .4, .12, .2))
    m_, N_, o_ = _blank('P room door spill')                                   # the light spill on the floor, painted: warm fading to nothing
    tc_ = N_.nodes.new('ShaderNodeTexCoord'); sp_ = N_.nodes.new('ShaderNodeSeparateXYZ'); N_.links.new(tc_.outputs['Generated'], sp_.inputs[0])
    pw_ = N_.nodes.new('ShaderNodeMath'); pw_.operation = 'POWER'; pw_.inputs[1].default_value = 2.0; N_.links.new(sp_.outputs['Y'], pw_.inputs[0])
    mu_ = N_.nodes.new('ShaderNodeMath'); mu_.operation = 'MULTIPLY'; mu_.inputs[1].default_value = .85; N_.links.new(pw_.outputs[0], mu_.inputs[0])
    em_ = N_.nodes.new('ShaderNodeEmission'); em_.inputs['Color'].default_value = (*lin('#FFB070'), 1); em_.inputs['Strength'].default_value = 1.4
    tr_ = N_.nodes.new('ShaderNodeBsdfTransparent'); mx_ = N_.nodes.new('ShaderNodeMixShader'); N_.links.new(mu_.outputs[0], mx_.inputs[0])
    N_.links.new(tr_.outputs[0], mx_.inputs[1]); N_.links.new(em_.outputs[0], mx_.inputs[2]); N_.links.new(mx_.outputs[0], o_.inputs['Surface'])
    sp_o = mesh('Room door spill', [(dx0 - .5, IY1 - 2.6, RZ0 + .012), (dx1 + .5, IY1 - 2.6, RZ0 + .012), (dx1 + .1, IY1 - .02, RZ0 + .012), (dx0 - .1, IY1 - .02, RZ0 + .012)], [(0, 1, 2, 3)], m_)
    sp_o.visible_shadow = False
    e_ = figure((dx0 + dx1)/2 + .15, IY1 - .35, pi + .2, '#1E2228', 1.76, None, None, z=RZ0)       # a worker in the doorway, a silhouette
    # ------------------------------------------------------------ notices on the back wall
    NOTE = [psolid(c, 0, .7) for c in ('#E8E2D0', '#E8C870', '#D86A50')]
    for (x, z) in ((-10.4, -7.4), (-10.4, -8.3), (1.6, -7.6), (12.3, -7.4), (12.9, -7.3), (32.0, -7.2), (32.6, -7.1)):
        a_box(rs.choice(NOTE), (x, IY1 - .04, z), (.42, .03, .58), rs.uniform(-.06, .06))
    # ------------------------------------------------------------ steam: soft plumes from vents and valves, lit by the lamps
    def steam_mat(name, dens):
        m, N, out = _blank('P room steam ' + name); Lk = N.links.new
        tc = N.nodes.new('ShaderNodeTexCoord'); sp = N.nodes.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Generated'], sp.inputs[0])
        def op(o, a, b=None, v=None):
            n = N.nodes.new('ShaderNodeMath'); n.operation = o
            Lk(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a)
            if b is not None: Lk(b, n.inputs[1])
            elif v is not None: n.inputs[1].default_value = v
            return n.outputs[0]
        dx = op('SUBTRACT', sp.outputs['X'], v=.5); dy = op('SUBTRACT', sp.outputs['Y'], v=.5)
        rr = op('SQRT', op('ADD', op('MULTIPLY', dx, dx), op('MULTIPLY', dy, dy)))
        zz = sp.outputs['Z']
        wid = op('ADD', op('MULTIPLY', zz, v=.38), v=.12)                 # the plume widens as it rises
        rad = op('MAXIMUM', op('SUBTRACT', 1.0, op('DIVIDE', rr, wid)), v=0.0)
        vert = op('MULTIPLY', op('POWER', op('MAXIMUM', op('SUBTRACT', 1.0, zz), v=0.0), v=1.6), op('MINIMUM', op('MULTIPLY', zz, v=8.0), v=1.0))
        nz = N.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = .55
        Lk(tc.outputs['Object'], nz.inputs['Vector'])
        nk = op('MAXIMUM', op('MULTIPLY', op('SUBTRACT', nz.outputs['Fac'], v=.38), v=3.0), v=0.0)
        dens_ = op('MULTIPLY', op('MULTIPLY', op('MULTIPLY', rad, vert), nk), v=dens)
        V_ = N.nodes.new('ShaderNodeVolumePrincipled'); V_.inputs['Color'].default_value = (*lin('#C9D6EE'), 1); V_.inputs['Anisotropy'].default_value = .2
        Lk(dens_, V_.inputs['Density']); Lk(V_.outputs[0], out.inputs['Volume'])
        V_.inputs['Emission Color'].default_value = (*lin('#9DB8E0'), 1)          # a faint cool self-glow: vapour, not smoke
        Lk(op('MULTIPLY', dens_, v=float(os.environ.get('ROOMSTEAMGLOW', .05))), V_.inputs['Emission Strength'])
        m.cycles.volume_step_rate = float(os.environ.get('ROOMSTEP', 4.0))      # coarser ray-march steps: much cheaper, still soft
        return m
    STEAM = steam_mat('a', float(os.environ.get('ROOMSTEAM', 6.0)))
    if float(os.environ.get('ROOMSTEAM', 6.0)) > 0:
        # steam leaking from flanges high on the corner risers (the floor corners stay dark), and a wisp off a valve
        STEAM_C = steam_mat('b', 2.0*float(os.environ.get('ROOMSTEAM', 6.0)))  # the corner plumes sit in the dark, away from the sodium lamps: denser, cool
        for (x, y, z0, h, r) in ((IX0 + 1.2, -1.0, RZ0 + 3.4, 8.0, 1.9), (10.4, 6.6, RZ0 + .9, 3.6, .9), (IX1 - 1.0, -1.2, RZ0 + 3.0, 8.0, 1.9)):
            o = cyl('Room steam', (x, y, z0 + h/2), r, h, STEAM_C if r > 1.5 else STEAM, 12)
            for a_ in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'): setattr(o, a_, False)

    # ------------------------------------------------------------ a thin warm haze in the room so the lamps throw light shafts
    HZD = float(os.environ.get('ROOMHAZE', 0))
    if HZD > 0:
        m, N, out = _blank('P room haze')
        V_ = N.nodes.new('ShaderNodeVolumePrincipled'); V_.inputs['Color'].default_value = (*lin('#C8CCE8'), 1)
        V_.inputs['Density'].default_value = HZD; V_.inputs['Anisotropy'].default_value = .45
        N.links.new(V_.outputs[0], out.inputs['Volume'])
        o = box('Room haze', ((IX0 + IX1)/2, (DY0 + IY1)/2 + .05, (RZ0 + RZ1)/2 + .6), (IX1 - IX0 - .1, IY1 - DY0 - .2, RZ1 - RZ0 + 1.0), m, 0)
        o.visible_shadow = False

    # ------------------------------------------------------------ painted light: faint additive beams and floor glows (camera-only, no real lights)
    def add_glow_mat(name, col, strength, kind):
        m, N, out = _blank('P room ' + name); Lk = N.links.new
        tc = N.nodes.new('ShaderNodeTexCoord'); sp = N.nodes.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Generated'], sp.inputs[0])
        def op(o, a, b=None, v=None):
            n = N.nodes.new('ShaderNodeMath'); n.operation = o
            Lk(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a)
            if b is not None: Lk(b, n.inputs[1])
            elif v is not None: n.inputs[1].default_value = v
            return n.outputs[0]
        if kind == 'beam':                                               # bright at the lamp, fading along the beam and to the beam's edges
            lw = N.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
            f = op('POWER', op('SUBTRACT', 1.0, lw.outputs['Facing']), v=2.2)
            k = op('MULTIPLY', op('POWER', sp.outputs['Z'], v=1.4), f)
        else:                                                            # a round pool, soft at the rim
            dx = op('SUBTRACT', sp.outputs['X'], v=.5); dy = op('SUBTRACT', sp.outputs['Y'], v=.5)
            rr = op('MULTIPLY', op('SQRT', op('ADD', op('MULTIPLY', dx, dx), op('MULTIPLY', dy, dy))), v=2.0)
            k = op('POWER', op('MAXIMUM', op('SUBTRACT', 1.0, rr), v=0.0), v=2.0)
        em = N.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*lin(col), 1); Lk(op('MULTIPLY', k, v=strength), em.inputs['Strength'])
        tr = N.nodes.new('ShaderNodeBsdfTransparent'); ad = N.nodes.new('ShaderNodeAddShader')
        Lk(tr.outputs[0], ad.inputs[0]); Lk(em.outputs[0], ad.inputs[1]); Lk(ad.outputs[0], out.inputs['Surface'])
        return m
    def cam_only(o):
        for a_ in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'): setattr(o, a_, False)
        return o
    BEAMW = float(os.environ.get('ROOMBEAM', .9))
    if BEAMW > 0:
        BEAM = add_glow_mat('beam', '#FFD9A6', BEAMW, 'beam')
        for x in (-0.6, 14.0):
            a = Vector((x, IY1 - .95, -6.72)); d = (Vector((x, IY1 - 5.4, RZ0)) - a); L = d.length + .4; R = L*.42; n = 24
            V = [(cos(i*tau/n)*r_, sin(i*tau/n)*r_, z_) for (r_, z_) in ((.1, 0.0), (R, -L)) for i in range(n)]
            F = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            o = cam_only(mesh('Room beam', V, F, BEAM)); o.location = a; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        if os.environ.get('ROOMBEAM3', '1') == '1':
            a = Vector((IX0 + .62, 7.0, -4.22)); d = (Vector((IX0 + 3.4, 6.6, RZ0)) - a); L = d.length + .2; R = L*.36; n = 24
            V = [(cos(i*tau/n)*r_, sin(i*tau/n)*r_, z_) for (r_, z_) in ((.1, 0.0), (R, -L)) for i in range(n)]
            F = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
            o = cam_only(mesh('Room beam', V, F, add_glow_mat('beam s', '#FFD9A6', BEAMW*.5, 'beam'))); o.location = a; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    def floor_glow(c, r, col, strength, z=RZ0 + .014):
        m = add_glow_mat('glow', col, strength, 'pool')
        cam_only(mesh('Room floor glow', [(c[0] - r, c[1] - r, z), (c[0] + r, c[1] - r, z), (c[0] + r, c[1] + r, z), (c[0] - r, c[1] + r, z)], [(0, 1, 2, 3)], m))
    # ------------------------------------------------------------ a welder at work on a riser stub at the front right: arc flash, falling sparks
    wx, wy = 31.5, .6
    a_cyl(PIPE['red'], (wx, wy, RZ0), (wx, wy, RZ0 + 1.9), .3, 14)
    a_cyl(FLANGE['red'], (wx, wy, RZ0 + 1.15), (wx, wy, RZ0 + 1.27), .42, 14)
    a_box(STEEL_D, (wx, wy, RZ0 + .06), (1.2, 1.2, .12))
    for (dx, dy) in ((-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5)): a_box(HAZ_S, (wx + dx, wy + dy, RZ0 + .15), (.14, .14, .3))
    ARC = pneon('#E4ECFF', 160); SPK = pneon('#FFB347', 32)
    ap = Vector((wx - .32, wy - .05, RZ0 + 1.21))
    a_ball(ARC, tuple(ap), .075, 10)
    e_ = figure(wx - 1.0, wy - .05, -pi/2, '#2A2E36', 1.74, None, None, z=RZ0)
    for ch in e_.children:
        if ch.name.startswith('Coat'): setm(ch, psolid('#3A4E8C', 0, .55))
    box('Room weld mask', (wx - .86, wy - .05, RZ0 + 1.62), (.1, .26, .3), psolid('#1A1C22', .3, .4), .01)
    for i in range(26):                                                # spark trajectories: short dashes along falling arcs
        th = rs.uniform(-2.6, 2.6) + pi; sp_ = rs.uniform(1.6, 4.2); vz = rs.uniform(-.5, 2.2)
        v = Vector((cos(th)*sp_ + .4, sin(th)*sp_*.8 - .6, vz)); p = ap.copy(); t = 0.0; pts = [p.copy()]
        while p.z > RZ0 + .02 and t < 1.4:
            t += .03; p = ap + v*t + Vector((0, 0, -4.9*t*t)); pts.append(p.copy())
        if len(pts) < 3: continue
        pts[-1].z = max(pts[-1].z, RZ0 + .02)
        k0 = rs.randint(0, max(0, len(pts) - 4)); seg = pts[k0:k0 + rs.randint(3, 6)]
        if len(seg) >= 2: a_path(SPK, [tuple(q) for q in seg], .012, 4)
        if rs.random() < .5:                                            # a spark skipping along the floor
            q = pts[-1]; a_path(SPK, [tuple(q), (q.x + v.x*.12, q.y + v.y*.12, RZ0 + .03)], .01, 4)
    WSET = psolid('#3A5A8A', .2, .5)
    a_box(WSET, (wx - 2.3, wy + 1.25, RZ0 + .45), (.8, .55, .7)); a_box(DARK, (wx - 2.3, wy + 1.25, RZ0 + .83), (.84, .6, .06))
    a_ball(pneon(AMB, 10), (wx - 2.1, wy + .96, RZ0 + .6), .05, 6); a_ball(pneon(GRN, 8), (wx - 2.4, wy + .96, RZ0 + .6), .04, 6)
    for (dy, hm) in ((-.1, PIPE['red']), (.12, CBL[0])):
        pts = [(wx - 1.95, wy + 1.1 + dy, RZ0 + .3), (wx - 1.7, wy + .4 + dy, RZ0 + .05), (wx - 1.35, wy - .4 + dy, RZ0 + .05),
               (wx - 1.0, wy - .2 + dy, RZ0 + .05), (wx - .8, wy + dy*.3, RZ0 + .6), (ap.x - .1, ap.y, ap.z - .05)]
        a_path(hm, [tuple(q) for q in smooth_path([Vector(q) for q in pts], 4)], .03, 5)
    floor_glow((ap.x + .2, ap.y - .3), 2.6, '#FFC890', .55)
    floor_glow((ap.x, ap.y), .9, '#FFF0D8', 1.1)
    box('Room weld screen', (wx + .35, wy + 1.15, RZ0 + .95), (2.0, .05, 1.7), psolid('#4A1C22', .1, .7), .01, (0, 0, .25))
    for dx in (-.95, .95): a_cyl(STEEL_D, (wx + .35 + dx*cos(.25), wy + 1.15 + dx*sin(.25), RZ0), (wx + .35 + dx*cos(.25), wy + 1.15 + dx*sin(.25), RZ0 + 1.85), .035, 6)
    # ------------------------------------------------------------ more people at work, with hard hats
    HATS = [psolid(c, .1, .4) for c in ('#E8B040', '#F0ECE0', '#E07A2E', '#E8B040')]
    VEST = [psolid(c, 0, .55) for c in ('#D9772E', '#C9C23A', '#3A4E8C', '#2E3A5C', '#4A3A6A')]
    def hat(e, s=1.0):
        h_ = ball('Hard hat', (0, -.01*s, 1.675*s), (.118*s, .124*s, .075*s), rs.choice(HATS), 10)
        b_ = cyl('Hard hat brim', (0, -.03*s, 1.64*s), .14*s, .015, rs.choice(HATS[:1]), 12)
        h_.parent = e; b_.parent = e
    for (x, y, r_, *zz_) in ((-4.6, 10.2, pi + .3), (-8.8, 9.8, pi - .2), (1.2, 8.6, .8), (5.4, 15.6, pi), (8.9, 15.5, pi + .2), (13.2, 8.8, -.5),
                       (18.9, 13.9, pi + .4), (25.9, 14.3, pi - .2), (27.4, 18.9, pi), (33.2, 15.4, pi/2), (37.6, 12.0, pi + .5),
                       (19.4, 6.6, 1.0), (-8.3, 1.6, .4), (36.6, 1.2, -.6), (31.0, 2.8, 2.0), (-2.6, 2.2, -.3),
                       (-10.35, 22.6, pi, RZ0 + (22.6 - 18.2)/(IY1 - 1.4 - 18.2)*(RZ1 - .9 - RZ0)), (-.4, -.7, pi/2 + .2), (22.6, .2, pi + .3), (23.4, .5, -.4), (7.2 - .997 - .616*.33, 20.0 - 1.277 - .788*.33, radians(-38), RZ0 + 2.45)):
        h_ = rs.uniform(1.68, 1.82); zz_ = zz_[0] if zz_ else RZ0
        e = figure(x, y, r_, rs.choice(['#2B2F36', '#22303A', '#33302B', '#3A2F3A']), h_, None, None, z=zz_)
        for ch in e.children:
            if ch.name.startswith('Coat') and rs.random() < .55: setm(ch, rs.choice(VEST))
        hat(e, h_/1.72)
    for (x, y, r_) in ((-.1, 21.3, pi + .5), (-1.3, 20.6, -.6), (13.3, 20.8, pi - .4)):   # dark figures standing in the lamp pools: silhouettes on the lit floor
        e = figure(x, y, r_, '#1A1C26', rs.uniform(1.7, 1.8), None, None, z=RZ0); hat(e, 1.02)
    for o in list(room_obs):                                            # hats for room.py's workers too
        if o.type == 'EMPTY' and base(o) == 'Person' and rs.random() < .8:
            hat(o, 1.0)

    # ------------------------------------------------------------ painted highlights: a crisp pale stripe along the lit side of pipes and tanks (cel-painted cylinders)
    HLW = float(os.environ.get('ROOMHL', 1.0))
    def clear_of_plates(p, m=14):
        x, y = scr(p)
        return not any(a - m <= x <= b + m and c - m <= y <= d + m for (a, b, c, d) in PLATES)
    if HLW > 0:
        HL = pneon('#FFD3A0', .38*HLW); HLC = pneon('#A8B8F0', .3*HLW)
        def stripe(m, p1, p2, r, up=(0, -.45, .89), step=1.0, rr=.011):
            p1, p2 = Vector(p1), Vector(p2); d = p2 - p1; L = d.length; d.normalize(); o = Vector(up).normalized()*r*1.02
            t = 0.0
            while t < L - 1e-6:
                a, b = p1 + d*t + o, p1 + d*min(L, t + step) + o
                if clear_of_plates(a) and clear_of_plates(b): a_cyl(m, tuple(a), tuple(b), rr, 4, False)
                t += step
        for k in range(4):                                                  # the back wall pipes
            stripe(HL, (IX0 + .4, IY1 - .5, RZ0 + 6.9 - k*.55), (IX1 - .4, IY1 - .5, RZ0 + 6.9 - k*.55), .2)
        for y in MYs:                                                       # the floor manifold
            stripe(HL, (-2.8, y, RZ0 + .42), (15.2, y, RZ0 + .42), .2, step=2.0)
        for (x, y) in ((3.0, 20.0), (7.2, 20.0), (11.4, 20.0)):             # the tanks: a warm stripe on the lamp side, a cool one on the rim side
            for (ang, m_) in ((radians(-118), HL), (radians(-52), HLC)):
                q = Vector((x + cos(ang)*1.53, y + sin(ang)*1.53, 0))
                a_cyl(m_, (q.x, q.y, RZ0 + .35), (q.x, q.y, RZ0 + 5.3), .022, 4, False)
        xr, yr = DX1 - 1.6, DY0 + 1.6                                       # the front right ram: polished stages get a warm and a cool painted edge
        for (z0, z1, r) in ((RZ1 + 1.0, RZ1 + 1.0 + (SLAB - RZ1 - 1.0)*.55, .58), (RZ1 + 1.0 + (SLAB - RZ1 - 1.0)*.55, SLAB - .6, .42)):
            for (ang, m_) in ((radians(-150), HL), (radians(-62), HLC)):
                q = Vector((xr + cos(ang)*(r + .012), yr + sin(ang)*(r + .012), 0))
                a_cyl(m_, (q.x, q.y, z0 + .25), (q.x, q.y, z1 - .2), .014, 4, False)
        for i, (c, x, y) in enumerate((('red', IX1 - .5, -1.0), ('yellow', IX1 - 1.3, -1.6))):   # the corner risers, a cool edge only
            a_cyl(HLC, (x - .2, y - .2, RZ0 + .4), (x - .2, y - .2, RZ1 - .6), .02, 4, False)
    # ------------------------------------------------------------ painted reflections: soft streaks in the wet floor under the tank windows
    def streak_mat(col, strength):
        k = 'P room streak %s %s' % (col, strength)
        m = bpy.data.materials.get(k)
        if m: return m
        m, N, out = _blank(k); Lk = N.links.new
        tc = N.nodes.new('ShaderNodeTexCoord'); sp = N.nodes.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Generated'], sp.inputs[0])
        def op(o, a, b=None, v=None):
            n = N.nodes.new('ShaderNodeMath'); n.operation = o
            Lk(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a)
            if b is not None: Lk(b, n.inputs[1])
            elif v is not None: n.inputs[1].default_value = v
            return n.outputs[0]
        across = op('POWER', op('MAXIMUM', op('SUBTRACT', 1.0, op('ABSOLUTE', op('MULTIPLY', op('SUBTRACT', sp.outputs['X'], v=.5), v=2.0))), v=0.0), v=1.6)
        along = op('POWER', sp.outputs['Y'], v=2.2)
        em = N.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*lin(col), 1); Lk(op('MULTIPLY', op('MULTIPLY', across, along), v=strength), em.inputs['Strength'])
        tr = N.nodes.new('ShaderNodeBsdfTransparent'); ad = N.nodes.new('ShaderNodeAddShader')
        Lk(tr.outputs[0], ad.inputs[0]); Lk(em.outputs[0], ad.inputs[1]); Lk(ad.outputs[0], out.inputs['Surface'])
        return m
    SKW = float(os.environ.get('ROOMSTREAK', .7))
    if SKW > 0:
        for i, (x, col) in enumerate(((3.0, AMB), (7.2, '#C8F08A'), (11.4, '#9FE8D0'))):
            y1_, y0_, w_ = 18.45, 15.4, .9
            cam_only(mesh('Room floor streak', [(x - w_/2, y0_, RZ0 + .016), (x + w_/2, y0_, RZ0 + .016), (x + w_/2, y1_, RZ0 + .016), (x - w_/2, y1_, RZ0 + .016)], [(0, 1, 2, 3)], streak_mat(col, SKW)))
        dxm = (13.25 + 14.65)/2                                             # and under the lit doorway
        cam_only(mesh('Room floor streak', [(dxm - .6, IY1 - 6.0, RZ0 + .018), (dxm + .6, IY1 - 6.0, RZ0 + .018), (dxm + .6, IY1 - 2.4, RZ0 + .018), (dxm - .6, IY1 - 2.4, RZ0 + .018)], [(0, 1, 2, 3)], streak_mat('#FFC890', SKW*.6)))

    # ------------------------------------------------------------ painted wall glows: each wall lamp washes the wall behind it (soft airbrushed halo, camera-only)
    WGW = float(os.environ.get('ROOMWALLGLOW', .5))
    if WGW > 0:
        WG = add_glow_mat('wall glow', '#FFA850', WGW, 'pool')
        for (p, od, lit) in WALL_LAMPS:
            if abs(od.z) > .5 or p.z < RZ0 + 3: continue                      # wall lamps only (not the desk lamp, not the rams)
            if not (IX0 - .1 <= p.x <= IX1 + .1 and p.y >= DY0 + .5): continue
            if not clear_of_plates(p, 40): continue
            R_ = 2.2 if lit else 1.6
            o = cam_only(mesh('Room wall glow', [(-R_, -R_, 0), (R_, -R_, 0), (R_, R_, 0), (-R_, R_, 0)], [(0, 1, 2, 3)], WG))
            o.location = tuple(p + od*.03 - Vector((0, 0, .5)))
            o.rotation_euler = (pi/2, 0, 0) if abs(od.y) > .5 else (pi/2, 0, pi/2)

    # ------------------------------------------------------------ headlight pools in the dark front aisle (forklift going left, tug going right), and a hung light box at the back
    for dy in (-.42, .42): a_box(pneon('#FFE6B0', 16), (fx - 1.3, fy + dy, RZ0 + 2.95), (.06, .16, .1))   # the forklift's two mast lamps
    floor_glow((8.4, .3), 1.5, '#FFCB8E', .4)
    floor_glow((27.6, -1.25), 1.2, '#FFCB8E', .34)
    if os.environ.get('ROOMGOODS', '1') == '1':
        lbox('GOODS LIFT', '#FFE7BE', (17.8, IY1 - 1.05, -5.75), 2.5, .5, '#3A1A10', s=1.3, rod_to=RZ1 + .2)

    # ------------------------------------------------------------ build the accumulated meshes
    for k, (m, V, F) in ACC.items():
        if V: mesh('Room paint ' + k[2:], V, F, m)

  _room_paint()
