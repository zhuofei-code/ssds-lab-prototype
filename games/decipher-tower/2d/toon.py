# Flat colour bands + ink lines (EEVEE + Freestyle). Exec'd from finish.py with the build globals.
import bpy, math
from mathutils import Vector

def _lin(v): return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def _hex(h): h = h.lstrip('#'); return tuple(_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))

TOON = dict(shadow=(.55, .55, .77), mid=(.85, .85, .93), cut1=.06, cut2=.40,
            ink='2A2440', far_ink='7C7898', sky_top='8EC2D4', sky_low='EEF1EE')

def toon_material(m):
    if m.name.startswith('Haze') or m.get('toon_done'): return
    c = tuple(m.diffuse_color[:3]); alpha = m.diffuse_color[3]
    emit = m['settings'][2] if 'settings' in m else 0
    m.use_nodes = True; nt = m.node_tree; n = nt.nodes; L = nt.links; n.clear()
    out = n.new('ShaderNodeOutputMaterial')
    if emit:
        e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = 1.15
        L.new(e.outputs[0], out.inputs[0]); m['toon_done'] = 1; return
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
    e = n.new('ShaderNodeEmission'); L.new(m2.outputs[2], e.inputs[0])
    if alpha < .99:
        t = n.new('ShaderNodeBsdfTransparent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = 'BLENDED'
    else:
        L.new(e.outputs[0], out.inputs[0])
    m['toon_done'] = 1

def toon_scene(sc, pct=100):
    for m in bpy.data.materials:
        if m.users: toon_material(m)
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT': bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new('Flat sky'); sc.world = w; w.use_nodes = True
    n = w.node_tree.nodes; L = w.node_tree.links; n.clear()
    o = n.new('ShaderNodeOutputWorld'); lp = n.new('ShaderNodeLightPath')
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Window'], sep.inputs[0])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = .30; ramp.color_ramp.elements[0].color = (*_hex(TOON['sky_low']), 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (*_hex(TOON['sky_top']), 1)
    L.new(sep.outputs[1], ramp.inputs[0])
    sky = n.new('ShaderNodeBackground'); L.new(ramp.outputs[0], sky.inputs[0])
    dark = n.new('ShaderNodeBackground'); dark.inputs[0].default_value = (0, 0, 0, 1)
    mix = n.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    L.new(dark.outputs[0], mix.inputs[1]); L.new(sky.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], o.inputs[0])
    sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 3.2; sd.angle = math.radians(.6)
    so = bpy.data.objects.new('Sun', sd); sc.collection.objects.link(so)
    so.rotation_euler = Vector((.55, .9, -1.25)).to_track_quat('-Z', 'Y').to_euler()
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.eevee.taa_render_samples = 32
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = 1.0
    vl = sc.view_layers[0]; vl.use_freestyle = True
    fs = vl.freestyle_settings; fs.crease_angle = math.radians(128); fs.use_culling = False
    while fs.linesets: fs.linesets.remove(fs.linesets[0])
    scen = bpy.data.collections.get('Scenery')
    def lineset(name, colour, k, exclude):
        ls = fs.linesets.new(name)
        ls.select_by_visibility = True; ls.visibility = 'VISIBLE'; ls.select_by_edge_types = True
        ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; ls.select_external_contour = True
        if scen:
            ls.select_by_collection = True; ls.collection = scen
            ls.collection_negation = 'EXCLUSIVE' if exclude else 'INCLUSIVE'
        st = bpy.data.linestyles.new(name); ls.linestyle = st
        st.color = _hex(colour); st.thickness = k; st.chaining = 'PLAIN'
        return ls
    lineset('Ink', TOON['ink'], 2.4, True)
    lineset('Far ink', TOON['far_ink'], 1.3, False)
    set_line_scale(sc, pct)

def set_line_scale(sc, pct):
    """Keep ink width proportional to the output size (2.4 px at 2460 px wide)."""
    k = sc.render.resolution_x * pct / 100 / 2460
    for ls in sc.view_layers[0].freestyle_settings.linesets:
        base = 2.4 if ls.name == 'Ink' else 1.3
        ls.linestyle.thickness = max(.8, base * k)
