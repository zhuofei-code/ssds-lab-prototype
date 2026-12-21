# Painted night-city pass for city.py (STYLE=paint). exec()'d by city.py after the scene (and room.py) is built, before the camera.
#   1. helpers the detail modules use (materials named 'P ...' keep their colours; everything else is moved onto the palette)
#   2. runs the detail modules in paint/*.py in name order (env MODS=10,20 limits them by file-name prefix; MODS=none skips all)
#   3. moves the old neon colours onto this version's palette, tints grey surfaces blue-violet
#   4. cool glowing fog and sky, a cool back light for roof and edge highlights
# paint_comp() builds the painted finish in the compositor (called from city.py): Kuwahara on the darker parts,
# halos, warm halation, film grain and vignette, colour grade.
import glob, colorsys, hashlib
import numpy as np

# ---------------------------------------------------------------- palette (this version's own colours)
PAL = dict(
    sky_top='#070B1C', sky_low='#1D2C3F', fog='#7F90C4',
    amber='#FFB54A', pale='#FFE7BE', cool='#CFE6EE', green='#9BEA4F', teal='#3FE0B8',
    red='#FF3A24', sodium='#FF9A2E', violet='#8A5CFF', warm_white='#FFF1DA', pink='#FF7A9A',
)
PM = {}

def _pkey(*k):
    return 'P ' + ' '.join(str(v) for v in k)

def pneon(c, s=8.0):
    """plain emission that keeps its colour"""
    k = _pkey('neon', c, s)
    if k not in PM:
        m, nt_, out = _blank(k)
        e = nt_.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(c), 1); e.inputs['Strength'].default_value = s
        nt_.links.new(e.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin(c), 1); PM[k] = m
    return PM[k]

def psolid(c, metal=0.0, rough=.6):
    """plain surface that keeps its colour"""
    k = _pkey('solid', c, metal, rough)
    if k not in PM:
        m = bpy.data.materials.new(k); m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF'].inputs
        p['Base Color'].default_value = (*lin(c), 1); p['Metallic'].default_value = metal; p['Roughness'].default_value = rough
        m.diffuse_color = (*lin(c), 1); PM[k] = m
    return PM[k]

def pfacade(name, base, lit=.3, cell=(1.3, 1.7), gap=(.22, .26), s=3.0, cols=('#FFD9A0', '#FFF1D0', '#FFC070', '#BFD8FF'),
            glow='#3B6F8C', up=.35, band=0, seed=0.0):
    """tower wall: painted base colour, a grid of dark glass windows, lit ones in clusters (whole floors, columns),
    a faint up-glow near street level (the city lighting its own towers from below), optional lighter floor bands every `band` rows.
    World-space, so neighbouring towers never repeat."""
    m, nt_, out = _blank('P facade ' + name)
    N = nt_.nodes; Lk = nt_.links.new
    def op(o, a, b=None, v=None):
        n = N.new('ShaderNodeMath'); n.operation = o
        Lk(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a)
        if b is not None: Lk(b, n.inputs[1])
        elif v is not None: n.inputs[1].default_value = v
        return n.outputs[0]
    geo = N.new('ShaderNodeNewGeometry')
    sp = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'], sp.inputs[0])
    sn = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Normal'], sn.inputs[0])
    ax = op('ROUND', op('ABSOLUTE', sn.outputs['X']))
    u = op('ADD', op('MULTIPLY', sp.outputs['X'], op('SUBTRACT', 1.0, ax)), op('MULTIPLY', sp.outputs['Y'], ax))
    uc = op('DIVIDE', u, v=cell[0]); vc = op('DIVIDE', sp.outputs['Z'], v=cell[1])
    cu = op('FLOOR', uc); cv = op('FLOOR', vc); fu = op('FRACT', uc); fv = op('FRACT', vc)
    inu = op('MULTIPLY', op('GREATER_THAN', fu, v=gap[0]), op('LESS_THAN', fu, v=1 - gap[0]*.6))
    inv = op('MULTIPLY', op('GREATER_THAN', fv, v=gap[1]), op('LESS_THAN', fv, v=1 - gap[1]*.5))
    win = op('MULTIPLY', inu, inv)
    cid = N.new('ShaderNodeCombineXYZ'); Lk(cu, cid.inputs['X']); Lk(cv, cid.inputs['Y']); cid.inputs['Z'].default_value = seed
    wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; Lk(cid.outputs[0], wn.inputs['Vector'])
    # clusters: a coarse noise over the cell grid decides which floors and columns are busy tonight
    cs = N.new('ShaderNodeCombineXYZ'); Lk(op('MULTIPLY', cu, v=.09), cs.inputs['X']); Lk(op('MULTIPLY', cv, v=.33), cs.inputs['Y']); cs.inputs['Z'].default_value = seed*3.1
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '3D'; nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 1.0
    Lk(cs.outputs[0], nz.inputs['Vector'])
    prob = op('MULTIPLY', op('POWER', op('MULTIPLY', nz.outputs['Fac'], v=1.9), v=2.2), v=lit)
    on = op('MULTIPLY', op('LESS_THAN', wn.outputs['Value'], prob), win)
    pick = N.new('ShaderNodeValToRGB'); pick.color_ramp.interpolation = 'CONSTANT'
    pick.color_ramp.elements[0].color = (*lin(cols[0]), 1)
    for i, c in enumerate(cols[1:], 1):
        e = pick.color_ramp.elements.new(i/len(cols)); e.color = (*lin(c), 1)
    sepc = N.new('ShaderNodeSeparateColor'); Lk(wn.outputs['Color'], sepc.inputs[0]); Lk(sepc.outputs[0], pick.inputs['Fac'])
    # brightness varies a little window to window
    br = op('ADD', op('MULTIPLY', sepc.outputs[1], v=.8), v=.6)
    estr = op('MULTIPLY', op('MULTIPLY', on, br), v=s)
    # up-glow from the street: strongest at street level, gone 60 m up
    upg = op('MULTIPLY', op('POWER', op('MAXIMUM', op('SUBTRACT', 1.0, op('DIVIDE', op('SUBTRACT', sp.outputs['Z'], v=-78.0), v=70.0)), v=0.0), v=2.0), v=up)
    em_col = N.new('ShaderNodeMix'); em_col.data_type = 'RGBA'; em_col.inputs['A'].default_value = (*lin(glow), 1)
    Lk(on, em_col.inputs['Factor']); Lk(pick.outputs['Color'], em_col.inputs['B'])
    tot = op('ADD', estr, op('MULTIPLY', upg, op('SUBTRACT', 1.0, on)))
    P = N.new('ShaderNodeBsdfPrincipled')
    basec = N.new('ShaderNodeMix'); basec.data_type = 'RGBA'
    basec.inputs['A'].default_value = (*lin(base), 1)
    dk = tuple(v*.35 for v in lin(base))
    basec.inputs['B'].default_value = (*dk, 1); Lk(win, basec.inputs['Factor'])
    if band:
        bandm = op('LESS_THAN', op('FRACT', op('DIVIDE', cv, v=float(band))), v=1.0/band - 1e-3)
        bc2 = N.new('ShaderNodeMix'); bc2.data_type = 'RGBA'; Lk(basec.outputs['Result'], bc2.inputs['A'])
        lt_ = tuple(min(1, v*1.9 + .01) for v in lin(base)); bc2.inputs['B'].default_value = (*lt_, 1); Lk(bandm, bc2.inputs['Factor'])
        Lk(bc2.outputs['Result'], P.inputs['Base Color'])
    else:
        Lk(basec.outputs['Result'], P.inputs['Base Color'])
    rough = N.new('ShaderNodeMapRange'); rough.inputs['To Min'].default_value = .85; rough.inputs['To Max'].default_value = .28; Lk(win, rough.inputs['Value'])
    Lk(rough.outputs['Result'], P.inputs['Roughness']); P.inputs['Specular IOR Level'].default_value = .35
    Lk(em_col.outputs['Result'], P.inputs['Emission Color']); Lk(tot, P.inputs['Emission Strength'])
    Lk(P.outputs[0], out.inputs['Surface'])
    m.diffuse_color = (*lin(base), 1)
    return m

def boxes_mesh_uv(name, items, c, seeds=None):
    """like boxes_mesh, plus face coordinates for ptower(): uv 'UVMap' = (metres along the face, metres up from the box bottom),
    'FaceSize' = (face width, box height; 0 on top and bottom), 'Seed' = (random per box, side 0-3 / top 4 / bottom 5)"""
    vs, fs, uv, fsz, sd = [], [], [], [], []
    for n_, ((cx, cy, cz), (sx, sy, sz), rz) in enumerate(items):
        k = len(vs); ca, sa = cos(rz), sin(rz)
        for dz in (-sz/2, sz/2):
            for dx, dy in ((-sx/2, -sy/2), (sx/2, -sy/2), (sx/2, sy/2), (-sx/2, sy/2)):
                vs.append((cx + dx*ca - dy*sa, cy + dx*sa + dy*ca, cz + dz))
        s_ = seeds[n_] if seeds else random.random()
        fs.append((k+3, k+2, k+1, k)); uv += [(0, 0)]*4; fsz += [(0, 0)]*4; sd += [(s_, 5)]*4
        fs.append((k+4, k+5, k+6, k+7)); uv += [(0, 0)]*4; fsz += [(0, 0)]*4; sd += [(s_, 4)]*4
        for j, (a, b, w_) in enumerate(((0, 1, sx), (1, 2, sy), (2, 3, sx), (3, 0, sy))):
            fs.append((k+a, k+b, k+b+4, k+a+4)); uv += [(0, 0), (w_, 0), (w_, sz), (0, sz)]; fsz += [(w_, sz)]*4; sd += [(s_, j)]*4
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
    for nm, data in (('UVMap', uv), ('FaceSize', fsz), ('Seed', sd)):
        L = me.uv_layers.new(name=nm); L.data.foreach_set('uv', [v for p in data for v in p])
    return addob(name, me, c)

FOG_A, FOG_B = '#17A897', '#3F4FCC'           # far-tower glow: teal and blue-violet patches
def ptower(name, base, lit=.45, cell=(.55, .5), win=(.62, .46), s=3.2, cols=('#FFE7BE', '#FFF1DA', '#FFC070', '#CFE6EE'),
           edge='#FFE7BE', es=1.1, band=0, bandc='#FFB54A', fog=(60.0, 300.0, .88), up=.55, seed=0.0, upc=('#FF9A2E', '#FF7A9A'),
           wall_glow=.65, duo=(-.05, .045), near=(40.0, 130.0, .4), tint=(50.0, 170.0, .25, .75), upc3='#B4E04C', farlit=None, glass=None):
    """painted tower skin for meshes made by boxes_mesh_uv (or anything with the same three uv maps):
    fine window grid that starts and ends cleanly at each face, lit windows in floors and clusters, wall lighter higher up,
    thin light edges on the corners and the roof line, warm up-glow from the street at the bottom of the canyons,
    and depth: the further from the camera, the more the tower dissolves into glowing teal / violet fog."""
    m, nt_, out = _blank('P tower ' + name)
    N = nt_.nodes; Lk = nt_.links.new
    def op(o, a, b=None, v=None):
        n = N.new('ShaderNodeMath'); n.operation = o
        Lk(a, n.inputs[0]) if not isinstance(a, (int, float)) else setattr(n.inputs[0], 'default_value', a)
        if b is not None: Lk(b, n.inputs[1])
        elif v is not None: n.inputs[1].default_value = v
        return n.outputs[0]
    def sep(sock):
        n = N.new('ShaderNodeSeparateXYZ'); Lk(sock, n.inputs[0]); return n.outputs
    def uvm(nm):
        n = N.new('ShaderNodeUVMap'); n.uv_map = nm; return sep(n.outputs['UV'])
    def vmix(fac, a, b):                                   # colour mix, a/b are sockets or hex strings
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'
        if isinstance(fac, (int, float)): n.inputs['Factor'].default_value = fac
        else: Lk(fac, n.inputs['Factor'])
        for k_, c_ in (('A', a), ('B', b)):
            if isinstance(c_, str): n.inputs[k_].default_value = (*lin(c_), 1)
            elif isinstance(c_, tuple): n.inputs[k_].default_value = (*c_, 1)
            else: Lk(c_, n.inputs[k_])
        return n.outputs['Result']
    def vscale(col, f):
        n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; Lk(col, n.inputs[0])
        if isinstance(f, (int, float)): n.inputs['Scale'].default_value = f
        else: Lk(f, n.inputs['Scale'])
        return n.outputs['Vector']
    def vadd(a, b):
        n = N.new('ShaderNodeVectorMath'); n.operation = 'ADD'; Lk(a, n.inputs[0]); Lk(b, n.inputs[1]); return n.outputs['Vector']
    def clamp01(x): return op('MINIMUM', op('MAXIMUM', x, v=0.0), v=1.0)
    U = uvm('UVMap'); F = uvm('FaceSize'); S = uvm('Seed')
    u, z, fw, fh, sd = U['X'], U['Y'], F['X'], F['Y'], S['X']
    geo = N.new('ShaderNodeNewGeometry'); W = sep(geo.outputs['Position'])
    cw, ch = cell
    mg = max(.22, cw*.55)
    face = op('GREATER_THAN', fw, v=.5)
    ncol = op('FLOOR', op('DIVIDE', op('SUBTRACT', fw, v=2*mg), v=cw))
    off = op('MULTIPLY', op('SUBTRACT', fw, op('MULTIPLY', ncol, v=cw)), v=.5)
    uu = op('DIVIDE', op('SUBTRACT', u, off), v=cw); cu = op('FLOOR', uu); fu = op('FRACT', uu)
    gu = (1 - win[0])/2
    inu = op('MULTIPLY', op('MULTIPLY', op('GREATER_THAN', uu, v=0.0), op('LESS_THAN', uu, ncol)),
             op('MULTIPLY', op('GREATER_THAN', fu, v=gu), op('LESS_THAN', fu, v=1 - gu)))
    zoff = ch*1.6
    vv = op('DIVIDE', op('SUBTRACT', z, v=zoff), v=ch); cv = op('FLOOR', vv); fv = op('FRACT', vv)
    nrow = op('FLOOR', op('DIVIDE', op('SUBTRACT', fh, v=zoff + ch*.8), v=ch))
    gv = (1 - win[1])*.58
    inv = op('MULTIPLY', op('MULTIPLY', op('GREATER_THAN', vv, v=0.0), op('LESS_THAN', vv, nrow)),
             op('MULTIPLY', op('GREATER_THAN', fv, v=gv), op('LESS_THAN', fv, v=gv + win[1])))
    wmask = op('MULTIPLY', op('MULTIPLY', inu, inv), face)
    cid = N.new('ShaderNodeCombineXYZ'); Lk(cu, cid.inputs['X']); Lk(cv, cid.inputs['Y']); Lk(op('ADD', op('MULTIPLY', sd, v=977.0), v=seed), cid.inputs['Z'])
    wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; Lk(cid.outputs[0], wn.inputs['Vector'])
    cs = N.new('ShaderNodeCombineXYZ'); Lk(op('MULTIPLY', cu, v=.11), cs.inputs['X']); Lk(op('MULTIPLY', cv, v=.27), cs.inputs['Y'])
    Lk(op('ADD', op('MULTIPLY', sd, v=13.0), v=seed*3.1), cs.inputs['Z'])
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '3D'; nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 1.0
    Lk(cs.outputs[0], nz.inputs['Vector'])
    # lit windows: per tower a mix of whole floors, whole columns and single windows, so a facade reads as neat rows, not noise
    def wn2(a, b):
        c_ = N.new('ShaderNodeCombineXYZ'); Lk(a, c_.inputs['X']); Lk(b, c_.inputs['Y'])
        n_ = N.new('ShaderNodeTexWhiteNoise'); n_.noise_dimensions = '2D'; Lk(c_.outputs[0], n_.inputs['Vector']); return n_.outputs['Value']
    r1 = op('FRACT', op('MULTIPLY', sd, v=7.31)); r2 = op('FRACT', op('MULTIPLY', sd, v=13.7))
    r3 = op('FRACT', op('MULTIPLY', sd, v=3.17)); r4 = op('FRACT', op('MULTIPLY', sd, v=5.3))
    flv = wn2(cv, op('ADD', op('MULTIPLY', sd, v=31.0), v=seed)); clv = wn2(cu, op('ADD', op('MULTIPLY', sd, v=17.0), v=seed + .5))
    pf = op('MULTIPLY', op('ADD', op('MULTIPLY', r1, v=.62), v=.22), v=min(1.6, lit/.45)); pc = op('ADD', op('MULTIPLY', r2, v=.45), v=.55)
    if farlit:          # optional (d0, d1, k): towers further than d0 light up to k times more floors (dense far windows, sparse near ones)
        camf = N.new('ShaderNodeCameraData')
        nff = clamp01(op('DIVIDE', op('SUBTRACT', camf.outputs['View Distance'], v=farlit[0]), v=farlit[1] - farlit[0]))
        pf = op('MULTIPLY', pf, op('ADD', op('MULTIPLY', nff, v=farlit[2] - 1.0), v=1.0))
    pcell = op('MULTIPLY', op('ADD', op('MULTIPLY', r3, v=.25), v=.74), op('ADD', op('MULTIPLY', nz.outputs['Fac'], v=.36), v=.84))
    on = op('MULTIPLY', op('MULTIPLY', op('LESS_THAN', flv, pf), op('LESS_THAN', clv, pc)), op('MULTIPLY', op('LESS_THAN', wn.outputs['Value'], pcell), wmask))
    pick = N.new('ShaderNodeValToRGB'); pick.color_ramp.interpolation = 'CONSTANT'
    pick2 = N.new('ShaderNodeValToRGB'); pick2.color_ramp.interpolation = 'CONSTANT'
    for pk in (pick, pick2):
        pk.color_ramp.elements[0].color = (*lin(cols[0]), 1)
        for i, c in enumerate(cols[1:], 1):
            e = pk.color_ramp.elements.new(i/len(cols)); e.color = (*lin(c), 1)
    sepc = sep(wn.outputs['Color']); Lk(sepc[0], pick.inputs['Fac']); Lk(r4, pick2.inputs['Fac'])
    warmc = vmix(op('LESS_THAN', sepc[2], v=.22), pick2.outputs['Color'], pick.outputs['Color'])       # one main colour per tower
    br = op('ADD', op('MULTIPLY', sepc[1], v=.5), v=.75)
    # wall: lighter higher up, glass darker; flat painted planes: faces turned towards the block catch its glow
    k = clamp01(op('DIVIDE', op('ADD', W['Z'], v=78.0), v=170.0))
    bl = lin(base)
    wall = vmix(k, tuple(v*.45 for v in bl), tuple(min(1, v*1.35) for v in bl))
    if tint:          # near towers: mostly warm windows on dark walls; further out more windows are a pale tint of their wall
        camw = N.new('ShaderNodeCameraData')
        nfw = clamp01(op('DIVIDE', op('SUBTRACT', camw.outputs['View Distance'], v=tint[0]), v=tint[1] - tint[0]))
        tfrac = op('ADD', op('MULTIPLY', nfw, v=tint[3] - tint[2]), v=tint[2])
        ist = op('LESS_THAN', wn2(op('ADD', cu, v=.37), op('ADD', cv, op('MULTIPLY', sd, v=5.7))), tfrac)
        wc_ = vmix(ist, warmc, vmix(.38, vscale(wall, 3.2), '#FFFFFF'))
        wincol = vscale(wc_, op('MULTIPLY', op('MULTIPLY', on, br), op('SUBTRACT', float(s), op('MULTIPLY', ist, v=s*.35))))
    else:
        wincol = vscale(warmc, op('MULTIPLY', op('MULTIPLY', on, br), v=s))
    glass = tuple(v*.22 for v in bl)
    basec = vmix(wmask, wall, glass)
    NR = sep(geo.outputs['Normal'])
    bx_ = op('SUBTRACT', 14.0, W['X']); by_ = op('SUBTRACT', 14.0, W['Y'])
    bl_ = op('ADD', op('SQRT', op('ADD', op('MULTIPLY', bx_, bx_), op('MULTIPLY', by_, by_))), v=.001)
    ndl = op('DIVIDE', op('ADD', op('MULTIPLY', NR['X'], bx_), op('MULTIPLY', NR['Y'], by_)), bl_)
    tone = op('ADD', op('MULTIPLY', clamp01(ndl), v=.75), v=.25)
    wallp = wall
    if duo:                                                # two-tone painted faces: fronts lean teal, sides lean violet and darker
        def hsv(col, dh, sat, val):
            n = N.new('ShaderNodeHueSaturation'); Lk(col, n.inputs['Color'])
            n.inputs['Hue'].default_value = .5 + dh; n.inputs['Saturation'].default_value = sat; n.inputs['Value'].default_value = val
            n.inputs['Fac'].default_value = 1.0; return n.outputs['Color']
        sidef = clamp01(op('ADD', op('MULTIPLY', op('SUBTRACT', op('ABSOLUTE', NR['X']), op('ABSOLUTE', NR['Y'])), v=2.0), v=.5))
        wallp = vmix(sidef, hsv(wall, duo[0], 1.2, 1.12), hsv(wall, duo[1], 1.1, .7))
    wg = wall_glow
    if near:                                               # near towers stay dark (silhouettes with lit windows), far ones lighten
        camn = N.new('ShaderNodeCameraData')
        nf = clamp01(op('DIVIDE', op('SUBTRACT', camn.outputs['View Distance'], v=near[0]), v=near[1] - near[0]))
        wg = op('MULTIPLY', op('ADD', op('MULTIPLY', nf, v=1 - near[2]), v=near[2]), v=wall_glow)
    wt = op('MULTIPLY', tone, op('SUBTRACT', 1.0, wmask))
    wt = op('MULTIPLY', wt, v=float(wg)) if isinstance(wg, (int, float)) else op('MULTIPLY', wt, wg)
    emi = vadd(wincol, vscale(wallp, wt))
    if band:
        bandm = op('MULTIPLY', op('LESS_THAN', op('FRACT', op('DIVIDE', op('ADD', cv, op('FLOOR', op('MULTIPLY', sd, v=5.0))), v=float(band))), v=.5/band),
                   op('LESS_THAN', op('FRACT', op('DIVIDE', fv, v=1.0)), v=gv*.8))
        dash = op('LESS_THAN', op('FRACT', op('DIVIDE', u, v=.42)), v=.55)
        bandm = op('MULTIPLY', op('MULTIPLY', op('MULTIPLY', bandm, dash), face), op('MULTIPLY', op('GREATER_THAN', vv, v=0.0), op('LESS_THAN', vv, nrow)))
        bc = N.new('ShaderNodeRGB'); bc.outputs[0].default_value = (*lin(bandc), 1)
        emi = vadd(emi, vscale(bc.outputs[0], op('MULTIPLY', bandm, v=s*1.2)))
    if edge:
        ew = .14
        de = op('MINIMUM', u, op('SUBTRACT', fw, u))
        eg = clamp01(op('ADD', op('LESS_THAN', de, v=ew), op('LESS_THAN', op('SUBTRACT', fh, z), v=ew*1.4)))
        eg = op('MULTIPLY', eg, face)
        ec = N.new('ShaderNodeRGB'); ec.outputs[0].default_value = (*lin(edge), 1)
        emi = vadd(emi, vscale(ec.outputs[0], op('MULTIPLY', eg, op('MULTIPLY', op('ADD', k, v=.35), v=es))))
    # up-glow from the street below, coloured by district
    upg = op('MULTIPLY', op('POWER', op('MAXIMUM', op('SUBTRACT', 1.0, op('DIVIDE', op('ADD', W['Z'], v=78.0), v=62.0)), v=0.0), v=2.0), v=up)
    upg = op('MULTIPLY', upg, op('SUBTRACT', 1.0, on))
    dn = N.new('ShaderNodeTexNoise'); dn.noise_dimensions = '2D'; dn.inputs['Scale'].default_value = 1.0
    dc = N.new('ShaderNodeCombineXYZ'); Lk(op('MULTIPLY', W['X'], v=.012), dc.inputs['X']); Lk(op('MULTIPLY', W['Y'], v=.012), dc.inputs['Y']); Lk(dc.outputs[0], dn.inputs['Vector'])
    upcol = vmix(clamp01(op('MULTIPLY', op('SUBTRACT', dn.outputs['Fac'], v=.38), v=4.0)), upc[0], upc[1])
    if upc3:                                               # a third district colour: the yellow-green glow pooled in the canyons
        upcol = vmix(clamp01(op('MULTIPLY', op('SUBTRACT', dn.outputs['Fac'], v=.6), v=6.0)), upcol, upc3)
    emi = vadd(emi, vscale(upcol, upg))
    P = N.new('ShaderNodeBsdfPrincipled'); Lk(basec, P.inputs['Base Color'])
    rough = N.new('ShaderNodeMapRange'); rough.inputs['To Min'].default_value = .8; rough.inputs['To Max'].default_value = .3; Lk(wmask, rough.inputs['Value'])
    Lk(rough.outputs['Result'], P.inputs['Roughness']); P.inputs['Specular IOR Level'].default_value = .3
    if glass:           # optional (roughness, specular): matte glass, so unlit windows do not mirror the sky as pale specks at grazing angles
        rough.inputs['To Max'].default_value = glass[0]; P.inputs['Specular IOR Level'].default_value = glass[1]
    E = N.new('ShaderNodeEmission'); Lk(emi, E.inputs['Color']); E.inputs['Strength'].default_value = 1.0
    A = N.new('ShaderNodeAddShader'); Lk(P.outputs[0], A.inputs[0]); Lk(E.outputs[0], A.inputs[1])
    final = A.outputs[0]
    if fog:
        f0, f1, fmax = fog
        cam_ = N.new('ShaderNodeCameraData')
        ff = op('MULTIPLY', op('POWER', clamp01(op('DIVIDE', op('SUBTRACT', cam_.outputs['View Distance'], v=f0), v=f1 - f0)), v=.85), v=fmax)
        ff = op('MINIMUM', op('MULTIPLY', ff, op('ADD', op('MULTIPLY', op('SUBTRACT', 1.0, k), v=.9), v=.55)), v=.95)   # towers rise out of the low haze
        fn = N.new('ShaderNodeTexNoise'); fn.noise_dimensions = '2D'; fn.inputs['Scale'].default_value = 1.0; fn.inputs['Detail'].default_value = 2.0
        fc = N.new('ShaderNodeCombineXYZ'); Lk(op('MULTIPLY', W['X'], v=.007), fc.inputs['X']); Lk(op('MULTIPLY', W['Y'], v=.007), fc.inputs['Y']); Lk(fc.outputs[0], fn.inputs['Vector'])
        fogc = vmix(clamp01(op('MULTIPLY', op('SUBTRACT', fn.outputs['Fac'], v=.36), v=3.2)), FOG_A, FOG_B)
        canc = vmix(clamp01(op('MULTIPLY', op('SUBTRACT', dn.outputs['Fac'], v=.47), v=5.0)), '#FF9C48', '#A8DC56')
        fogc = vmix(op('MULTIPLY', op('POWER', op('SUBTRACT', 1.0, k), v=3.0), v=.4), fogc, canc)  # sodium / yellow-green glow pools in the canyons
        fstr = op('ADD', op('MULTIPLY', op('SUBTRACT', 1.0, k), v=.65), v=.42)         # the low haze glows more (but keeps its colour)
        FE = N.new('ShaderNodeEmission'); Lk(fogc, FE.inputs['Color']); Lk(fstr, FE.inputs['Strength'])
        # lit windows keep showing through the fog a little
        WE = N.new('ShaderNodeEmission'); Lk(wincol, WE.inputs['Color']); WE.inputs['Strength'].default_value = .8
        A2 = N.new('ShaderNodeAddShader'); Lk(FE.outputs[0], A2.inputs[0]); Lk(WE.outputs[0], A2.inputs[1])
        MS = N.new('ShaderNodeMixShader'); Lk(ff, MS.inputs['Fac']); Lk(final, MS.inputs[1]); Lk(A2.outputs[0], MS.inputs[2])
        final = MS.outputs[0]
    Lk(final, out.inputs['Surface'])
    m.diffuse_color = (*bl, 1)
    return m

def pwin(name, base, lit=.26, win=(1.4, 1.8), mortar=.5, s=2.2, cols=('#FFD9A0', '#FFF1D0', '#FFC070', '#BFD8FF')):
    """old window-grid skin (kept for modules that already use it)"""
    return towers('P ' + name, base, lit, win, mortar, s, cols)

def pribbon(c, s=6.0, period=1.1, duty=.5):
    """a dotted light band: dashes along the face, for floor-line lights on towers"""
    k = _pkey('ribbon', c, s, period, duty)
    if k not in PM:
        m, nt_, out = _blank(k)
        geo = nt_.nodes.new('ShaderNodeNewGeometry'); sp = nt_.nodes.new('ShaderNodeSeparateXYZ'); nt_.links.new(geo.outputs['Position'], sp.inputs[0])
        ad = nt_.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'; nt_.links.new(sp.outputs['X'], ad.inputs[0]); nt_.links.new(sp.outputs['Y'], ad.inputs[1])
        dv = nt_.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = period; nt_.links.new(ad.outputs[0], dv.inputs[0])
        fr = nt_.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt_.links.new(dv.outputs[0], fr.inputs[0])
        lt = nt_.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = duty; nt_.links.new(fr.outputs[0], lt.inputs[0])
        st = nt_.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = s; nt_.links.new(lt.outputs[0], st.inputs[0])
        e = nt_.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(c), 1); nt_.links.new(st.outputs[0], e.inputs['Strength'])
        nt_.links.new(e.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin(c), 1); PM[k] = m
    return PM[k]

def pgrad(c1, c2, s=4.0, axis='Z'):
    """emission that runs from c1 to c2 along the object's own generated axis (glowing signs, sky cards)"""
    k = _pkey('grad', c1, c2, s, axis)
    if k not in PM:
        m, nt_, out = _blank(k)
        tc = nt_.nodes.new('ShaderNodeTexCoord'); sp = nt_.nodes.new('ShaderNodeSeparateXYZ'); nt_.links.new(tc.outputs['Generated'], sp.inputs[0])
        g = nt_.nodes.new('ShaderNodeValToRGB'); g.color_ramp.elements[0].color = (*lin(c1), 1); g.color_ramp.elements[1].color = (*lin(c2), 1)
        nt_.links.new(sp.outputs[axis], g.inputs['Fac'])
        e = nt_.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = s; nt_.links.new(g.outputs['Color'], e.inputs['Color'])
        nt_.links.new(e.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin(c1), 1); PM[k] = m
    return PM[k]

def smooth_path(pts, n=12):
    """Catmull-Rom through pts, n points per span"""
    P_ = [Vector(p) for p in pts]
    if len(P_) < 3: return P_
    sm = []; ext = [P_[0]*2 - P_[1]] + P_ + [P_[-1]*2 - P_[-2]]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i-1], ext[i], ext[i+1], ext[i+2]
        for j in range(n):
            t = j/n
            sm.append(.5*((2*p1) + (-p0 + p2)*t + (2*p0 - 5*p1 + 4*p2 - p3)*t*t + (-p0 + 3*p1 - 3*p2 + p3)*t**3))
    sm.append(P_[-1]); return sm

def trail(name, pts, c, r=.07, s=10.0, n=12):
    """a long-exposure light trail along a smooth path through pts, as a thin glowing tube"""
    return path(name, [tuple(p) for p in smooth_path(pts, n)], r, pneon(c, s), 6)

def _fade_ramp(nt_, axis, fade):
    """0 -> 1 -> 1 -> 0 along the object's generated axis (a trail that starts and ends softly)"""
    tc = nt_.nodes.new('ShaderNodeTexCoord'); sp = nt_.nodes.new('ShaderNodeSeparateXYZ'); nt_.links.new(tc.outputs['Generated'], sp.inputs[0])
    g = nt_.nodes.new('ShaderNodeValToRGB'); el = g.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0, 0, 0, 1); el[1].position = fade; el[1].color = (1, 1, 1, 1)
    e2 = el.new(1 - fade); e2.color = (1, 1, 1, 1); e3 = el.new(1.0); e3.color = (0, 0, 0, 1)
    nt_.links.new(sp.outputs[axis], g.inputs['Fac'])
    return g.outputs['Color']

def ptrail(c, s=8.0, fade=.15, axis='X'):
    """a light-trail core: emission that fades to nothing over the first and last `fade` of the object's length"""
    k = _pkey('ptrail', c, s, fade, axis)
    if k not in PM:
        m, nt_, out = _blank(k)
        f = _fade_ramp(nt_, axis, fade)
        bw = nt_.nodes.new('ShaderNodeRGBToBW'); nt_.links.new(f, bw.inputs[0])
        mu = nt_.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = s; nt_.links.new(bw.outputs[0], mu.inputs[0])
        e = nt_.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(c), 1); nt_.links.new(mu.outputs[0], e.inputs['Strength'])
        nt_.links.new(e.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin(c), 1); PM[k] = m
    return PM[k]

def psleeve(c, s=1.2, fade=.15, axis='X', power=2.0):
    """a soft halo around a light trail: see-through, glowing most where it faces the camera, nothing at its rim,
    so a thin bright core sits inside a broad soft streak (long exposure, painted glow)"""
    k = _pkey('sleeve', c, s, fade, axis, power)
    if k not in PM:
        m, nt_, out = _blank(k)
        N = nt_.nodes; Lk = nt_.links.new
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk(lw.outputs['Facing'], inv.inputs[1])
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power; Lk(inv.outputs[0], pw.inputs[0])
        f = _fade_ramp(nt_, axis, fade) if fade else None
        st = pw.outputs[0]
        if f is not None:
            bw = N.new('ShaderNodeRGBToBW'); Lk(f, bw.inputs[0])
            mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; Lk(st, mm.inputs[0]); Lk(bw.outputs[0], mm.inputs[1]); st = mm.outputs[0]
        ms = N.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; ms.inputs[1].default_value = s; Lk(st, ms.inputs[0])
        e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(c), 1); Lk(ms.outputs[0], e.inputs['Strength'])
        tr = N.new('ShaderNodeBsdfTransparent')
        ad = N.new('ShaderNodeAddShader'); Lk(tr.outputs[0], ad.inputs[0]); Lk(e.outputs[0], ad.inputs[1])
        Lk(ad.outputs[0], out.inputs['Surface'])
        try: m.blend_method = 'BLEND'
        except Exception: pass
        m.diffuse_color = (*lin(c), .3); PM[k] = m
    return PM[k]

def pdots(c, s=3.0, period=.6, duty=.3, axis='Z'):
    """dotted lamps along one world axis (pribbon dashes along x + y, so it cannot dot a vertical strip)"""
    k = _pkey('dots', c, s, period, duty, axis)
    if k not in PM:
        m, nt_, out = _blank(k)
        N = nt_.nodes; Lk = nt_.links.new
        geo = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Position'], sp.inputs[0])
        dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = period; Lk(sp.outputs[axis], dv.inputs[0])
        fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; Lk(dv.outputs[0], fr.inputs[0])
        lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = duty; Lk(fr.outputs[0], lt.inputs[0])
        st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = s; Lk(lt.outputs[0], st.inputs[0])
        e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*lin(c), 1); Lk(st.outputs[0], e.inputs['Strength'])
        Lk(e.outputs[0], out.inputs['Surface']); m.diffuse_color = (*lin(c), 1); PM[k] = m
    return PM[k]

def camera_only(ob):
    """seen by camera rays only (no shadows, no bounce light): see-through glow costs one extra ray where it covers the frame"""
    for a_ in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter'):
        try: setattr(ob, a_, False)
        except Exception: pass
    return ob

def soft_trail(name, pts, c, r=.06, s=8.0, halo=.16, hs=1.2, fade=.15, axis='X', n=12):
    """a long-exposure trail: thin bright core (ends fade out) inside a broad see-through glow sleeve"""
    sm = [tuple(p) for p in smooth_path(pts, n)]
    core = path(name, sm, r, ptrail(c, s, fade, axis) if fade else pneon(c, s), 6)
    sl = camera_only(path(name + ' halo', sm, halo, psleeve(c, hs, fade, axis), 8)) if halo and not os.environ.get('NOSLEEVE') else None
    return core, sl

# keep-out zones the modules must respect: the block itself (x, y ranges) and the strip between the camera and the block
DECK_KEEP = (-16.0, 44.0, -7.0, 34.0)
def near_deck(x0, x1, y0, y1, pad=0.0):
    a, b, c, d = DECK_KEEP
    return x1 > a - pad and x0 < b + pad and y1 > c - pad and y0 < d + pad
def in_front(x0, x1, y0, y1):
    """True if a footprint sits between the home camera (14, -34, 36) and the block, where it would hide the street"""
    return y0 < -7.0 and x1 > -60 and x0 < 88

# elevated expressways weaving through the city below the block: ((x, y, z) points, width). 20_roads.py builds them;
# 10_skyline.py keeps its towers out of them.
ROADS = [
    ([(-175, 50, -34), (-90, 52, -35), (-30, 60, -37), (40, 50, -37), (110, 44, -36), (230, 46, -34)], 10.0),   # low: stays clear of the games and blogs plates
    ([(-42, -90, -31), (-44, 10, -31), (-28, 110, -27), (-66, 210, -23), (-90, 300, -21)], 9.0),
    ([(82, -90, -37), (80, 30, -37), (102, 130, -32), (150, 240, -29)], 9.0),
    ([(-175, 150, -45), (-60, 140, -45), (40, 128, -44), (160, 120, -42), (240, 128, -40)], 9.0),
    # two that the home view sees clearly: one sweeping across the top of the picture behind the block,
    # one running under the block (between the piers) and curving away on both sides
    ([(-110, 134, -15), (-40, 118, -13), (14, 108, -11), (50, 116, -11), (90, 126, -13), (150, 142, -16), (230, 150, -18)], 9.0),
    ([(-170, 34, -38), (-70, 32, -39), (-25, 32, -39.5), (-10.5, 24, -40), (14, 24.4, -40.5), (38.5, 24, -40), (53, 32, -41), (82, 32, -47), (130, 34, -47), (220, 36, -44)], 6.0),
]
VIEW_ROADS = {4: (14, 62), 5: (-10, 38)}            # road index: x range that must stay in view from the home camera
def _road_samples():
    out = []
    for pts, w in ROADS:
        for p in smooth_path(pts, 10): out.append((p.x, p.y, w))
    return out
ROAD_PTS = _road_samples()
CAM_HOME = (14.0, -34.43, 36.31)
VIEW_PTS = [(p.x, p.y, p.z) for ri, (lo, hi) in VIEW_ROADS.items() for p in smooth_path(ROADS[ri][0], 6) if lo <= p.x <= hi]
def view_top(x0, x1, y0, y1, margin=2.0):
    """highest roof z for a footprint so it does not hide the VIEW_PTS road points from the home camera (None = no limit)"""
    cx, cy, cz = CAM_HOME; lim = None
    for (rx, ry, rz) in VIEW_PTS:
        dx, dy = rx - cx, ry - cy; t0, t1 = 0.0, .97
        for (p, q) in ((-dx, cx - x0), (dx, x1 - cx), (-dy, cy - y0), (dy, y1 - cy)):
            if abs(p) < 1e-9:
                if q < 0: t0, t1 = 1, 0
            else:
                r = q/p
                if p < 0: t0 = max(t0, r)
                else: t1 = min(t1, r)
        if t0 < t1:
            z = cz + t1*(rz - cz) - margin
            lim = z if lim is None else min(lim, z)
    return lim
def on_road(x0, x1, y0, y1, pad=2.5):
    for (x, y, w) in ROAD_PTS:
        r = w/2 + pad
        if x0 - r < x < x1 + r and y0 - r < y < y1 + r: return True
    return False

# ---------------------------------------------------------------- detail modules
MODS = os.environ.get('MODS', '')
for f in sorted(glob.glob(H + '/paint/*.py')):
    nm = os.path.basename(f)
    if MODS == 'none': break
    if MODS and not any(nm.startswith(m.strip()) for m in MODS.split(',') if m.strip()): continue
    print('MODULE', nm, flush=True)
    random.seed(nm)
    try:
        exec(open(f).read())
    except Exception:                                  # a broken module must not stop the render: report it and carry on
        import traceback; print('MODULE FAILED', nm); traceback.print_exc()
        group('Skyline')

if os.environ.get('NOBLOCK'):                          # debugging only: hide the block to see the city behind it
    for nm_ in BLOCK:
        if nm_ in colmap: colmap[nm_].hide_render = True

# ---------------------------------------------------------------- colour remap of the old neon scene
def remap(c):
    """move a linear RGB colour onto the palette by hue band; whites only get warmer"""
    r, g, b = [max(0.0, v) for v in c[:3]]
    m = max(r, g, b)
    if m <= 0: return tuple(c)
    h, s, v = colorsys.rgb_to_hsv(r/m, g/m, b/m)
    deg = h*360
    if s < .18:
        out = colorsys.hsv_to_rgb(36/360, min(s + .06, .14), v)
    else:
        if 285 <= deg < 345: nd, ns = 352, max(s, .78)          # pinks, magentas -> rose red
        elif deg >= 345 or deg < 14: nd, ns = 6, max(s, .85)     # reds -> signal red
        elif deg < 40: nd, ns = 28, max(s, .8)                   # oranges -> sodium
        elif deg < 72: nd, ns = 40, max(s, .74)                  # yellows -> amber
        elif deg < 150: nd, ns = 96, max(s, .7)                  # greens -> acid green
        elif deg < 200: nd, ns = 165, min(max(s, .6), .82)       # cyans -> teal
        elif deg < 255: nd, ns = 214, s                          # blues stay
        else: nd, ns = 268, max(s, .7)
        out = colorsys.hsv_to_rgb(nd/360, ns, v)
    return tuple(o*m for o in out) + tuple(c[3:])

VIOLETS = (222, 232, 244, 256, 266, 205)
def tint(c, name):
    """dark greys become coloured darks (blue to violet), so shadows read as painted colour rather than black"""
    r, g, b = [max(0.0, v) for v in c[:3]]
    m = max(r, g, b)
    if m <= 0: return tuple(c)
    h, s, v = colorsys.rgb_to_hsv(r/m, g/m, b/m)
    if s > .3: return tuple(c)
    hue = VIOLETS[int(hashlib.md5(name.encode()).hexdigest(), 16) % len(VIOLETS)]
    out = colorsys.hsv_to_rgb(hue/360, .32 + .5*s, v)
    k = 2.0 if m < .03 else (1.5 if m < .08 else 1.0)              # painted darks are coloured mid-darks, not black
    return tuple(o*m*k for o in out) + tuple(c[3:])

RAMP_PREFIX = ('Arcade screen', 'Stage screen', 'Back screen', 'Mega', 'Vending', 'Terminal', 'Scraper', 'Pipeline', 'Intake', 'City lights')
for m in bpy.data.materials:
    if not m.use_nodes or m.name.startswith('P '): continue
    for n in m.node_tree.nodes:
        if n.type == 'EMISSION':
            n.inputs['Color'].default_value = remap(tuple(n.inputs['Color'].default_value))
        elif n.type == 'BSDF_PRINCIPLED':
            ec = n.inputs['Emission Color']
            if n.inputs['Emission Strength'].default_value > 0 and not ec.is_linked:
                ec.default_value = remap(tuple(ec.default_value))
            bc = n.inputs['Base Color']
            if not bc.is_linked and n.inputs['Transmission Weight'].default_value < .5:
                bc.default_value = tint(tuple(bc.default_value), m.name)
        elif n.type == 'VALTORGB' and m.name.startswith(RAMP_PREFIX):
            for e in n.color_ramp.elements:
                e.color = remap(tuple(e.color))
for L in bpy.data.lights:
    if L.type != 'SUN' and not L.name.startswith('P '): L.color = remap(tuple(L.color) + (1,))[:3]

# ---------------------------------------------------------------- sky, fog, back light
tc_ = nt.nodes.new('ShaderNodeTexCoord'); sz_ = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc_.outputs['Generated'], sz_.inputs[0])
sky = nt.nodes.new('ShaderNodeValToRGB')
sky.color_ramp.elements[0].position = 0.0; sky.color_ramp.elements[0].color = (*lin(PAL['sky_low']), 1)
sky.color_ramp.elements[1].position = .4; sky.color_ramp.elements[1].color = (*lin(PAL['sky_top']), 1)
nt.links.new(sz_.outputs['Z'], sky.inputs['Fac']); nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = float(os.environ.get('SKY', 1.0))
for n in nt.nodes:
    if n.type == 'PRINCIPLED_VOLUME':
        n.inputs['Color'].default_value = (*lin(PAL['fog']), 1)
        n.inputs['Density'].default_value = float(os.environ.get('FOG', .003))
        n.inputs['Emission Color'].default_value = (*lin(os.environ.get('FOGCOL', '#4A5CA0')), 1)
        n.inputs['Emission Strength'].default_value = float(os.environ.get('FOGGLOW', .0008))
hzm = bpy.data.materials.get('Street haze')
if hzm:
    hnt_ = hzm.node_tree
    hk_ = float(os.environ.get('PHAZE', .55))                    # paint version: thinner haze over the street
    for n in hnt_.nodes:
        if n.type == 'VALTORGB':
            for e in n.color_ramp.elements: e.color = tuple(v*hk_ for v in e.color[:3]) + (1,)
    for n in list(hnt_.nodes):
        if n.type == 'PRINCIPLED_VOLUME':
            n.inputs['Color'].default_value = (*lin(os.environ.get('HAZESCAT', '#6C88C4')), 1)
            n.inputs['Emission Color'].default_value = (*lin(os.environ.get('HAZECOL', '#3FA08C')), 1)
            src = n.inputs['Density'].links[0].from_socket if n.inputs['Density'].is_linked else None
            if src is not None:                                   # glow in proportion to density: the deep haze lights up
                bwn = hnt_.nodes.new('ShaderNodeRGBToBW'); hnt_.links.new(src, bwn.inputs[0])
                mul = hnt_.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = float(os.environ.get('HAZEGLOW', .12))
                hnt_.links.new(bwn.outputs[0], mul.inputs[0]); hnt_.links.new(mul.outputs[0], n.inputs['Emission Strength'])
mo = bpy.data.objects.get('Moon')
if mo:
    mo.data.energy = float(os.environ.get('RIM', .45)); mo.data.color = lin('#A8BEFF')
    mo.rotation_euler = (radians(58), 0, radians(200))          # from behind the block, so roofs and back edges catch it
if not bpy.data.objects.get('P fill'):
    fd = bpy.data.lights.new('P fill', 'SUN'); fd.energy = float(os.environ.get('FILL', .12)); fd.color = lin('#FFB98A'); fd.angle = radians(20)
    fo = bpy.data.objects.new('P fill', fd); sc.collection.objects.link(fo); fo.rotation_euler = (radians(70), 0, radians(-30))

# ---------------------------------------------------------------- compositor: painted surfaces, halos, halation, grain, grade
def film_image(w, h, grain=.065, vig=.30, seed=1988):
    """one multiply layer: film grain (mostly luminance, a little colour) times a soft vignette"""
    rng = np.random.default_rng(seed)
    gh, gw = h//2 + 2, w//2 + 2
    lum = rng.normal(0, 1, (gh, gw)).astype(np.float32)
    ch = rng.normal(0, 1, (gh, gw, 3)).astype(np.float32)
    def up(a):
        a = np.repeat(np.repeat(a, 2, 0), 2, 1)[:h, :w]
        return (a + np.roll(a, 1, 0) + np.roll(a, 1, 1) + np.roll(np.roll(a, 1, 0), 1, 1))/4
    L = up(lum); L /= L.std()
    C = up(ch); C /= C.std()
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx/w - .5)/.5)**2*.62 + ((yy/h - .5)/.5)**2*.38
    V = 1 - vig*np.clip(r2, 0, 1.6)**1.25
    px = np.empty((h, w, 4), np.float32)
    for i in range(3): px[..., i] = (1 + grain*L + grain*.35*C[..., i])*V
    px[..., 3] = 1
    img = bpy.data.images.new('P film', w, h, float_buffer=True, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(px[::-1].ravel())                  # Blender rows run bottom-up
    return img

def paint_comp(ct, rl, co):
    try: sc.render.compositor_device = 'GPU'
    except Exception: pass
    R_ = rl.outputs['Image']
    def node(t, **kw):
        n = ct.nodes.new(t)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    kw = node('CompositorNodeKuwahara', variation='ANISOTROPIC')
    kw.inputs['Size'].default_value = float(os.environ.get('KUWA', 3.5))*RW/1440
    kw.inputs['Uniformity'].default_value = 3; kw.inputs['Sharpness'].default_value = float(os.environ.get('KSHARP', .85)); kw.inputs['Eccentricity'].default_value = float(os.environ.get('KECC', 1.6))
    if 'High Precision' in kw.inputs: kw.inputs['High Precision'].default_value = True
    ct.links.new(R_, kw.inputs['Image'])
    bw = node('CompositorNodeRGBToBW'); ct.links.new(R_, bw.inputs['Image'])
    mr = node('CompositorNodeMapRange'); mr.inputs['From Min'].default_value = .35; mr.inputs['From Max'].default_value = float(os.environ.get('KMAX', 2.4))
    mr.inputs['To Min'].default_value = 0; mr.inputs['To Max'].default_value = 1; ct.links.new(bw.outputs[0], mr.inputs['Value'])
    cl = node('CompositorNodeMath', operation='MINIMUM'); cl.inputs[1].default_value = 1.0; ct.links.new(mr.outputs[0], cl.inputs[0])
    mx = node('CompositorNodeMixRGB', blend_type='MIX'); ct.links.new(cl.outputs[0], mx.inputs[0])
    ct.links.new(kw.outputs['Image'], mx.inputs[1]); ct.links.new(R_, mx.inputs[2])
    g1 = node('CompositorNodeGlare', glare_type='BLOOM', quality='HIGH')
    for k_, v_ in (('Threshold', 1.0), ('Smoothness', .4), ('Strength', float(os.environ.get('BLOOM', .5))), ('Size', .55)): g1.inputs[k_].default_value = v_
    ct.links.new(R_, g1.inputs['Image'])
    g2 = node('CompositorNodeGlare', glare_type='FOG_GLOW', quality='HIGH')
    for k_, v_ in (('Threshold', 1.8), ('Smoothness', .5), ('Strength', float(os.environ.get('HALATION', .28))), ('Size', 1.0)): g2.inputs[k_].default_value = v_
    g2.inputs['Tint'].default_value = (1.0, .5, .36, 1)
    ct.links.new(R_, g2.inputs['Image'])
    # crisp painted edges: a light diamond sharpen over the flattened image (before the glows, so halos stay soft)
    shp = node('CompositorNodeFilter', filter_type='SHARPEN_DIAMOND'); shp.inputs['Fac'].default_value = float(os.environ.get('SHARP', .04))
    ct.links.new(mx.outputs[0], shp.inputs['Image'])
    a1 = node('CompositorNodeMixRGB', blend_type='ADD'); a1.inputs[0].default_value = 1
    ct.links.new(shp.outputs[0], a1.inputs[1]); ct.links.new(g1.outputs['Glare'], a1.inputs[2])
    a2 = node('CompositorNodeMixRGB', blend_type='ADD'); a2.inputs[0].default_value = 1
    ct.links.new(a1.outputs[0], a2.inputs[1]); ct.links.new(g2.outputs['Glare'], a2.inputs[2])
    fi = node('CompositorNodeImage'); fi.image = film_image(RW, RH, float(os.environ.get('GRAIN', .04)), float(os.environ.get('VIG', .3)))
    fm = node('CompositorNodeMixRGB', blend_type='MULTIPLY'); fm.inputs[0].default_value = 1
    ct.links.new(a2.outputs[0], fm.inputs[1]); ct.links.new(fi.outputs['Image'], fm.inputs[2])
    cb = node('CompositorNodeColorBalance', correction_method='LIFT_GAMMA_GAIN')
    rgba = {i.name: i for i in cb.inputs if i.type == 'RGBA'}
    rgba['Lift'].default_value = (.97, .975, 1.03, 1); rgba['Gamma'].default_value = (1.0, 1.0, 1.02, 1); rgba['Gain'].default_value = (1.04, 1.0, .95, 1)
    ct.links.new(fm.outputs[0], cb.inputs['Image'])
    hs = node('CompositorNodeHueSat')                       # painted colour: a little more saturation in the mid tones
    for k_, v_ in (('Hue', .5), ('Saturation', float(os.environ.get('SAT', 1.2))), ('Value', 1.0), ('Fac', 1.0)):
        if k_ in hs.inputs: hs.inputs[k_].default_value = v_
    ct.links.new(cb.outputs[0], hs.inputs['Image'])
    bc_ = node('CompositorNodeBrightContrast')              # cel contrast: deeper darks, cleaner flats
    bc_.inputs['Bright'].default_value = float(os.environ.get('BRIGHT', 0.0)); bc_.inputs['Contrast'].default_value = float(os.environ.get('CONTRAST', 4.0))
    ct.links.new(hs.outputs[0], bc_.inputs['Image'])
    ct.links.new(bc_.outputs[0], co.inputs['Image'])
