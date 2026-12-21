# Preview look for the scene stills (EEVEE + Freestyle), adapted from the 2D version (../../2d/toon.py).
# It mirrors the three.js engine (web/world3d/toon.js, sky.js) so the stills predict the game:
#   bands on dot(N, sun) incl. cast shadows: shadow < .06 <= mid < .40 <= lit
#   lit = base, mid = base * (.85,.85,.93), shadow = base * (.55,.55,.77)   (linear)
#   haze towards the screen-space sky colour: radial 48->175 m (max .78), height 20->80 m (.55),
#   depth below the floor -5->-38 m (.75); sky = smoothstep(.10, 1.0) from #E9F1EE (bottom) to #7FB8C9 (top)
# Only used for preview renders AFTER the GLB has been exported (it rewrites the material node trees).
import bpy, math
from mathutils import Vector

TOON = dict(shadow=(.55, .55, .77), mid=(.85, .85, .93), cut1=.06, cut2=.40,
            ink='2A2440', far_ink='8A87A6', sky_top='7FB8C9', sky_low='E9F1EE')
HAZE = dict(center=Vector((0, 0, 0)), R=(48, 175, .78), H=(20, 80, .55), D=(-5, -38, .75))

def _smooth(n, L, src, a, b, k):
    """k * smoothstep(a, b, src) as nodes; returns the output socket."""
    mr = n.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.clamp = True
    mr.inputs['From Min'].default_value = a; mr.inputs['From Max'].default_value = b
    mr.inputs['To Min'].default_value = 0; mr.inputs['To Max'].default_value = k
    L.new(src, mr.inputs['Value']); return mr.outputs['Result']

def _sky_rgb(n, L):
    """Screen-space sky colour behind the pixel (same curve as the engine)."""
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Window'], sep.inputs[0])
    f = _smooth(n, L, sep.outputs[1], .10, 1.0, 1.0)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*lin_rgb(TOON['sky_low']), 1); mx.inputs[7].default_value = (*lin_rgb(TOON['sky_top']), 1)
    L.new(f, mx.inputs[0]); return mx.outputs[2]

def _haze_factor(n, L, extra=0.0):
    geo = n.new('ShaderNodeNewGeometry')
    sub = n.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'
    L.new(geo.outputs['Position'], sub.inputs[0]); sub.inputs[1].default_value = HAZE['center']
    sep = n.new('ShaderNodeSeparateXYZ'); L.new(sub.outputs[0], sep.inputs[0])
    cmb = n.new('ShaderNodeCombineXYZ'); L.new(sep.outputs[0], cmb.inputs[0]); L.new(sep.outputs[1], cmb.inputs[1])
    ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cmb.outputs[0], ln.inputs[0])
    r = _smooth(n, L, ln.outputs['Value'], *HAZE['R'])
    h = _smooth(n, L, sep.outputs[2], *HAZE['H'])
    neg = n.new('ShaderNodeMath'); neg.operation = 'MULTIPLY'; neg.inputs[1].default_value = -1
    L.new(sep.outputs[2], neg.inputs[0])
    d = _smooth(n, L, neg.outputs[0], -HAZE['D'][0], -HAZE['D'][1], HAZE['D'][2])
    m1 = n.new('ShaderNodeMath'); m1.operation = 'MAXIMUM'; L.new(r, m1.inputs[0]); L.new(h, m1.inputs[1])
    m2 = n.new('ShaderNodeMath'); m2.operation = 'MAXIMUM'; L.new(m1.outputs[0], m2.inputs[0]); L.new(d, m2.inputs[1])
    ad = n.new('ShaderNodeMath'); ad.operation = 'ADD'; ad.use_clamp = False; ad.inputs[1].default_value = extra
    L.new(m2.outputs[0], ad.inputs[0])
    cl = n.new('ShaderNodeMath'); cl.operation = 'MINIMUM'; cl.inputs[1].default_value = .94
    L.new(ad.outputs[0], cl.inputs[0])
    return cl.outputs[0]

def toon_material(m, extra=0.0, cloud=False, sun=Vector((-.35, .25, .9)), emit=False):
    if m.get('toon_done'): return
    c = tuple(m.diffuse_color[:3]); alpha = m.diffuse_color[3]
    m.use_nodes = True; nt = m.node_tree; n = nt.nodes; L = nt.links; n.clear()
    out_ = n.new('ShaderNodeOutputMaterial')
    if emit:
        e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = 1.0
        L.new(e.outputs[0], out_.inputs[0]); m['toon_done'] = 1; return
    if cloud:
        geo = n.new('ShaderNodeNewGeometry'); dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
        L.new(geo.outputs['Normal'], dot.inputs[0]); dot.inputs[1].default_value = sun.normalized()
        f = _smooth(n, L, dot.outputs['Value'], -.05, .30, 1.0)
        col = n.new('ShaderNodeMix'); col.data_type = 'RGBA'
        col.inputs[6].default_value = (*lin_rgb(PAL['CloudShade']), 1); col.inputs[7].default_value = (*lin_rgb(PAL['Cloud']), 1)
        L.new(f, col.inputs[0]); base = col.outputs[2]
    else:
        d = n.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (1, 1, 1, 1)
        s2r = n.new('ShaderNodeShaderToRGB'); L.new(d.outputs[0], s2r.inputs[0])
        bw = n.new('ShaderNodeRGBToBW'); L.new(s2r.outputs[0], bw.inputs[0])
        def step(at):
            r = n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'
            r.color_ramp.elements[0].position = 0; r.color_ramp.elements[0].color = (0, 0, 0, 1)
            r.color_ramp.elements[1].position = at; r.color_ramp.elements[1].color = (1, 1, 1, 1)
            L.new(bw.outputs[0], r.inputs[0]); return r
        s1, s2 = step(TOON['cut1']), step(TOON['cut2'])
        m1 = n.new('ShaderNodeMix'); m1.data_type = 'RGBA'
        m1.inputs[6].default_value = (*(c[i] * TOON['shadow'][i] for i in range(3)), 1)
        m1.inputs[7].default_value = (*(c[i] * TOON['mid'][i] for i in range(3)), 1)
        L.new(s1.outputs[0], m1.inputs[0])
        m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'
        L.new(m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = (*c, 1); L.new(s2.outputs[0], m2.inputs[0])
        base = m2.outputs[2]
    hz = n.new('ShaderNodeMix'); hz.data_type = 'RGBA'
    L.new(_haze_factor(n, L, extra), hz.inputs[0]); L.new(base, hz.inputs[6]); L.new(_sky_rgb(n, L), hz.inputs[7])
    e = n.new('ShaderNodeEmission'); L.new(hz.outputs[2], e.inputs[0])
    if alpha < .99:
        t = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out_.inputs[0])
        m.surface_render_method = 'BLENDED'
    else:
        L.new(e.outputs[0], out_.inputs[0])
    m['toon_done'] = 1

def toon_world(sc):
    """Black world (no light at all); the sky gradient is composited behind the transparent film afterwards."""
    w = bpy.data.worlds.new('Black'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    sc.render.film_transparent = True

def composite_sky(path):
    """Put the screen-space sky gradient (engine curve) behind a transparent PNG render, in place."""
    import numpy as np
    img = bpy.data.images.load(str(path)); w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)     # rows bottom->top, linear? (PNG = sRGB bytes)
    y = (np.arange(h, dtype=np.float32) + .5) / h
    t = np.clip((y - .10) / (1.0 - .10), 0, 1); t = t * t * (3 - 2 * t)
    lo = np.array(lin_rgb(TOON['sky_low'])); hi = np.array(lin_rgb(TOON['sky_top']))
    sky_lin = lo[None, :] * (1 - t[:, None]) + hi[None, :] * t[:, None]
    sky = np.where(sky_lin <= .0031308, sky_lin * 12.92, 1.055 * np.power(sky_lin, 1 / 2.4) - .055)   # to sRGB
    a = px[:, :, 3:4]
    rgb = px[:, :, :3] * a + sky[:, None, :] * (1 - a)       # Blender stores straight alpha for PNG
    px[:, :, :3] = rgb; px[:, :, 3] = 1.0
    img.pixels[:] = px.ravel(); img.filepath_raw = str(path); img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)

def toon_scene(sc, sun_vec, ink_groups, far_groups, cloud_mats=(), far_mats=(), emit_mats=()):
    sun_vec = Vector(sun_vec).normalized()
    for m in bpy.data.materials:
        if not m.users: continue
        toon_material(m, extra=(.18 if m.name in far_mats else 0.0), cloud=m.name in cloud_mats,
                      sun=sun_vec, emit=m.name in emit_mats)
    toon_world(sc)
    sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = math.pi; sd.angle = math.radians(.5)
    so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
    so.rotation_euler = (-sun_vec).to_track_quat('-Z', 'Y').to_euler()
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.eevee.taa_render_samples = 24
    sc.eevee.use_fast_gi = False          # no screen-space bounce: bands must follow N.L and cast shadows only
    try: sc.eevee.shadow_resolution_scale = 1.0
    except Exception: pass
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 1.0
    vl = sc.view_layers[0]; vl.use_freestyle = True
    fs = vl.freestyle_settings; fs.crease_angle = math.radians(128); fs.use_culling = False
    while fs.linesets: fs.linesets.remove(fs.linesets[0])
    def lineset(name, colour, k, coll):
        ls = fs.linesets.new(name)
        ls.select_by_visibility = True; ls.visibility = 'VISIBLE'; ls.select_by_edge_types = True
        ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; ls.select_external_contour = True
        ls.select_by_collection = True; ls.collection = coll; ls.collection_negation = 'INCLUSIVE'
        st = bpy.data.linestyles.new(name); ls.linestyle = st
        st.color = lin_rgb(colour); st.thickness = k; st.chaining = 'PLAIN'
        return ls
    for g in ink_groups: lineset('Ink ' + g.name, TOON['ink'], 1.35, g)
    for g in far_groups: lineset('Far ink ' + g.name, TOON['far_ink'], 1.0, g)

def set_line_scale(sc, base_w=1600):
    k = sc.render.resolution_x * sc.render.resolution_percentage / 100 / base_w
    for ls in sc.view_layers[0].freestyle_settings.linesets:
        b = 1.35 if ls.name.startswith('Ink') else 1.0
        ls.linestyle.thickness = max(.7, b * k)
