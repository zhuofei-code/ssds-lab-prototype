# SSDS Lab homepage, cyberpunk city block: the whole block (home) and the block lifted over the machine room (under).
# One scene, two looks: neon night (Cycles) and black lines on white paper (Freestyle, parallel projection).
# Original buildings, signs and words; only the genre's look is borrowed.
# Run:  blender -b --factory-startup --python homepage/city.py -- MODE W H SAMPLES OUT     (or ./render.sh, which sets STYLE=paint)
#       MODE = home | under | top      env STYLE = paint (the website's look) | neon | line      camera overrides: EL AZ DIST LENS TGT OSCALE
import bpy, bmesh, sys, os, random, json
from math import *
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

H = os.path.dirname(os.path.abspath(__file__))              # this folder (homepage/)
exec(open(H + '/kit.py').read())
LINE = os.environ.get('STYLE', 'neon') == 'line'
PAINT = os.environ.get('STYLE', 'neon') == 'paint'           # painted night city (own palette), see paint.py
exec(open(H + '/ckit.py').read())
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = argv[0] if argv else 'home'
RW, RH = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (1440, 900)
SPP = int(argv[3]) if len(argv) > 3 else 32
STY = 'line' if LINE else ('paint' if PAINT else 'neon')
OUT = argv[4] if len(argv) > 4 else f'{H}/tests/{MODE}-{STY}.png'
UNDER = MODE == 'under'
LIFT = float(os.environ.get('LIFT', 11.0)) if UNDER else 0.0
random.seed(1216)
for o in list(bpy.data.objects):
    if o.name in ('Cube', 'Light', 'Camera'): bpy.data.objects.remove(o, do_unlink=True)
BLOCK = []                                   # collections that ride up with the block in the 'under' view
def bgroup(name):
    if name not in BLOCK: BLOCK.append(name)
    return group(name)

# ------------------------------------------------------------------ render, world, fog
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'METAL'; prefs.get_devices()
for d in prefs.devices: d.use = True
cy = sc.cycles
cy.device = 'GPU'; cy.samples = SPP; cy.use_denoising = not LINE
cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 8; cy.volume_bounces = 1; cy.transparent_max_bounces = 12
cy.sample_clamp_indirect = 6.0; cy.blur_glossy = 1.0
sc.view_settings.view_transform = 'AgX'
sc.view_settings.exposure = float(os.environ.get('EXPO', .4))
for lk in ('AgX - Medium High Contrast', 'Medium High Contrast', 'None'):
    try: sc.view_settings.look = lk; break
    except Exception: pass
w = bpy.data.worlds.new('Night'); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; bg.inputs['Color'].default_value = (.005, .007, .013, 1); bg.inputs['Strength'].default_value = 1.0
if not LINE:
    vol = nt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = float(os.environ.get('FOG', .004))
    vol.inputs['Anisotropy'].default_value = .35; vol.inputs['Color'].default_value = (.78, .82, .92, 1)
    nt.links.new(vol.outputs[0], nt.nodes['World Output'].inputs['Volume'])
    group('Haze')                                                     # thick in the drop below the block, thin over the street
    hz = bpy.data.materials.new('Street haze'); hz.use_nodes = True; hnt = hz.node_tree
    for n in list(hnt.nodes):
        if n.type != 'OUTPUT_MATERIAL': hnt.nodes.remove(n)
    hv = hnt.nodes.new('ShaderNodeVolumePrincipled')
    hg = hnt.nodes.new('ShaderNodeNewGeometry'); hs = hnt.nodes.new('ShaderNodeSeparateXYZ'); hnt.links.new(hg.outputs['Position'], hs.inputs[0])
    hm = hnt.nodes.new('ShaderNodeMapRange')
    ztop = -12.0 if UNDER else 14.0                                   # keep the machine room clear in the 'under' view
    hm.inputs['From Min'].default_value = ztop - 54; hm.inputs['From Max'].default_value = ztop
    hnt.links.new(hs.outputs['Z'], hm.inputs['Value'])
    hr = hnt.nodes.new('ShaderNodeValToRGB'); hk = float(os.environ.get('HAZE', 1.0))
    hr.color_ramp.elements[0].position = 0.0; hr.color_ramp.elements[0].color = (.04*hk,)*3 + (1,)
    e_ = hr.color_ramp.elements.new(.72); e_.color = (.007*hk,)*3 + (1,)
    e_ = hr.color_ramp.elements.new(.8); e_.color = (.0035*hk,)*3 + (1,)
    hr.color_ramp.elements[-1].position = 1.0; hr.color_ramp.elements[-1].color = (.001*hk,)*3 + (1,)
    hnt.links.new(hm.outputs['Result'], hr.inputs['Fac']); hnt.links.new(hr.outputs['Color'], hv.inputs['Density'])
    hv.inputs['Anisotropy'].default_value = .4; hv.inputs['Color'].default_value = (.8, .84, .95, 1)
    hnt.links.new(hv.outputs[0], hnt.nodes['Material Output'].inputs['Volume'])
    box('Haze', (14, 90, ztop - 54), (340, 340, 108), hz, 0)
    moon = bpy.data.lights.new('Moon', 'SUN'); moon.energy = .2; moon.color = (.62, .72, 1.0); moon.angle = radians(2)
    mo = bpy.data.objects.new('Moon', moon); sc.collection.objects.link(mo); mo.rotation_euler = (radians(52), 0, radians(28))

# ------------------------------------------------------------------ the deck: a raised street block over the city
DX0, DX1, DY0, DY1 = -12.0, 40.0, -3.0, 30.0
bgroup('Deck')
box('Deck slab', ((DX0 + DX1)/2, (DY0 + DY1)/2, -1.4), (DX1 - DX0, DY1 - DY0, 2.8), CONC_D, .03)
box('Deck LED front', ((DX0 + DX1)/2, DY0 - .03, -.14), (DX1 - DX0, .05, .07), neon(CYAN, 5), 0)
box('Deck LED left', (DX0 - .03, (DY0 + DY1)/2, -.14), (.05, DY1 - DY0, .07), neon(CYAN, 5), 0)
box('Deck LED right', (DX1 + .03, (DY0 + DY1)/2, -.14), (.05, DY1 - DY0, .07), neon(CYAN, 5), 0)
items = [((x, DY0 - .02, -.62), (.5, .04, .3), 0) for x in [DX0 + .5 + k*1.0 for k in range(int(DX1 - DX0))]]
boxes_mesh('Deck hazard yellow', items, PAINT_Y)
box('Deck hazard back', ((DX0 + DX1)/2, DY0 - .01, -.62), (DX1 - DX0, .03, .3), BLACK, 0)
for k in range(8):                                    # fascia ribs with small amber lamps
    x = DX0 + 2 + k*6.5
    if x + 3.3 > DX1: break
    box('Deck fascia rib', (x, DY0 - .06, -1.6), (.3, .12, 2.2), STEEL, .01)
    cyl('Deck lamp', (x + 3.2, DY0 - .05, -1.25), .09, .06, neon('#FFB23A', 6), 16, (pi/2, 0, 0))
if not UNDER:
    for x in (-10.0, 0.0, 10.0, 20.0, 30.0, 38.0):    # piers down into the fog
        box('Deck pier', (x, DY0 + 1.5, -40), (1.6, 1.6, 74), CONC_D, .02)
        for z in (-8, -18, -28):
            box('Deck pier band', (x, DY0 + 1.5, z), (1.75, 1.75, .3), STEEL, .01)
    for y in (6.0, 18.0, 28.0):
        box('Deck pier', (DX0 + 1.5, y, -40), (1.6, 1.6, 74), CONC_D, .02)
        box('Deck pier', (DX1 - 1.5, y, -40), (1.6, 1.6, 74), CONC_D, .02)

if not LINE:
    group('City below')                                # lights far below, seen through the fog
    m, ntc, out = _blank('City lights')
    geo = ntc.nodes.new('ShaderNodeNewGeometry')
    vo = ntc.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = .35; vo.feature = 'F1'
    ntc.links.new(geo.outputs['Position'], vo.inputs['Vector'])
    lt = ntc.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .09
    ntc.links.new(vo.outputs['Distance'], lt.inputs[0])
    cr = ntc.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    for i, c in enumerate(('#FFB45E', '#7FE9FF', '#FF5FB0', '#FFE38A')):
        e = cr.color_ramp.elements[i] if i < 2 else cr.color_ramp.elements.new(i/4)
        e.position = i/4; e.color = (*lin(c), 1)
    ntc.links.new(vo.outputs['Color'], cr.inputs['Fac'])
    em = ntc.nodes.new('ShaderNodeEmission'); ntc.links.new(cr.outputs['Color'], em.inputs['Color'])
    sm = ntc.nodes.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; sm.inputs[1].default_value = 40.0; ntc.links.new(lt.outputs[0], sm.inputs[0])
    ntc.links.new(sm.outputs[0], em.inputs['Strength']); ntc.links.new(em.outputs[0], out.inputs['Surface'])
    box('City lights', (14, 60, -78), (520, 520, .2), m, 0)

# ------------------------------------------------------------------ street level
bgroup('Street')
box('Walkway front', ((DX0 + DX1)/2, -1.8, .06), (DX1 - DX0, 2.4, .12), PAVE, .01)
box('Kerb front', ((DX0 + DX1)/2, -.6, .07), (DX1 - DX0, .14, .14), CONC, .01)
box('Street', ((DX0 + DX1)/2, 2.5, .004), (DX1 - DX0, 6.0, .008), ASPHALT, 0)
box('Walkway back', ((DX0 + DX1)/2, 6.6, .06), (DX1 - DX0, 2.0, .12), PAVE, .01)
box('Kerb back', ((DX0 + DX1)/2, 5.6, .07), (DX1 - DX0, .14, .14), CONC, .01)
box('Alley', (0.4, 13.0, .004), (4.4, 11.0, .008), ASPHALT, 0)
box('Plaza', (29.6, 13.3, .03), (20.8, 11.4, .06), PAVE, .005)
items = [((DX0 + 1 + k*4.0, 2.5, .012), (2.0, .12, .006), 0) for k in range(int((DX1 - DX0)/4))]
boxes_mesh('Centre line', items, PAINT_Y)
boxes_mesh('Edge lines', [(((DX0 + DX1)/2, -.3, .012), (DX1 - DX0, .1, .006), 0), (((DX0 + DX1)/2, 5.3, .012), (DX1 - DX0, .1, .006), 0)], PAINT_W)
boxes_mesh('Crossing', [((0.4, -.1 + k*.9, .013), (3.0, .45, .006), 0) for k in range(7)], PAINT_W)
boxes_mesh('Crossing', [((27.4, -.1 + k*.9, .013), (3.0, .45, .006), 0) for k in range(7)], PAINT_W)
for k in range(int((DX1 - DX0)/2.0)):                  # railings: posts, glass, LED rail along front, left and right edges
    box('Rail post', (DX0 + .4 + k*2.0, DY0 + .25, .6), (.06, .06, 1.1), STEEL, .005)
box('Rail glass', ((DX0 + DX1)/2, DY0 + .25, .62), (DX1 - DX0 - .6, .03, .9), glass('#7D929E', .1), 0)
box('Rail LED', ((DX0 + DX1)/2, DY0 + .25, 1.17), (DX1 - DX0 - .6, .05, .03), neon(MAGENTA, 1.8), 0)
for sx, x in ((-1, DX0 + .25), (1, DX1 - .25)):
    for k in range(int((DY1 - DY0)/2.0)):
        box('Rail post', (x, DY0 + .4 + k*2.0, .6), (.06, .06, 1.1), STEEL, .005)
    box('Rail glass', (x, (DY0 + DY1)/2, .62), (.03, DY1 - DY0 - .6, .9), glass('#7D929E', .1), 0)
    box('Rail LED', (x, (DY0 + DY1)/2, 1.17), (.05, DY1 - DY0 - .6, .03), neon(MAGENTA, 1.8), 0)
for x in (-7.5, 6.5, 20.5, 34.5):                      # street lights: pole, arm over the road, cool LED bar
    box('Lamp pole', (x, -1.2, 3.2), (.18, .18, 6.4), STEEL, .01)
    box('Lamp arm', (x, .6, 6.25), (.14, 3.7, .14), STEEL, .01)
    box('Lamp bar', (x, 2.0, 6.12), (.22, 1.2, .06), neon('#DDEBFF', 14), 0)
    area('Lamp light', (x, 2.0, 6.05), (0, 0, 0), .3, (.85, .92, 1.0), 1400, 'RECTANGLE', 1.2)
    box('Lamp ring', (x, -1.2, 2.6), (.26, .26, .1), neon(CYAN, 6), 0)

# ------------------------------------------------------------------ the arcade (Games)
bgroup('Arcade')
AX0, AX1, AY0, AY1, AH, GF = -11.0, -1.8, 7.6, 14.0, 9.2, 3.6
box('Arcade body', ((AX0 + AX1)/2, (AY0 + AY1)/2, (GF + AH)/2), (AX1 - AX0, AY1 - AY0, AH - GF), PANEL, .03)
box('Arcade back wall', ((AX0 + AX1)/2, AY1 - .2, GF/2), (AX1 - AX0, .4, GF), CONC_D, .01)
box('Arcade side', (AX0 + .15, (AY0 + AY1)/2, GF/2), (.3, AY1 - AY0, GF), PANEL, .01)
box('Arcade side', (AX1 - .15, (AY0 + AY1)/2, GF/2), (.3, AY1 - AY0, GF), PANEL, .01)
box('Arcade floor', ((AX0 + AX1)/2, (AY0 + AY1)/2, .13), (AX1 - AX0 - .6, AY1 - AY0 - .4, .02), mat('#140F1A', .2, .18), 0)
for i in range(4):
    box('Arcade ceiling light', (AX0 + 1.7 + i*2.05, (AY0 + AY1)/2 + .3, GF - .05), (1.3, AY1 - AY0 - 1.8, .04), neon('#FF4FC8', 2.2), 0)
area('Arcade fill', ((AX0 + AX1)/2, (AY0 + AY1)/2, GF - .25), (0, 0, 0), 7.0, rgb('#FF6AD0'), 900, 'RECTANGLE', 4.5)
SCR = [CYAN, MAGENTA, YELLOW, '#9BFF6A', WHITE]
for row, yy in enumerate((10.2, 12.4)):
    for k in range(6):
        x = AX0 + 1.3 + k*1.35
        box('Cabinet', (x, yy, .95), (.78, .8, 1.66), BLACK, .02)
        box('Cabinet screen', (x, yy - .41, 1.3), (.6, .02, .46), neon(SCR[(k + row*2) % 5], 4), 0)
        box('Cabinet marquee', (x, yy - .41, 1.68), (.66, .02, .14), neon(SCR[(k + row*2 + 2) % 5], 5), 0)
        box('Cabinet panel', (x, yy - .45, .95), (.7, .2, .06), PANEL2, .01)
for k in range(5):
    if k == 3: continue                                # the door
    x0 = AX0 + .3 + k*1.82
    box('Arcade glass', (x0 + .91, AY0 + .05, GF/2 + .05), (1.78, .03, GF - .3), glass('#B5C7D3', .03), 0)
for k in range(6):
    box('Arcade mullion', (AX0 + .3 + k*1.82, AY0 + .05, GF/2), (.08, .1, GF), BLACK, .005)
box('Arcade awning', ((AX0 + AX1)/2, AY0 - .55, GF + .1), (AX1 - AX0 + .2, 1.1, .14), PANEL2, .01)
box('Arcade awning LED', ((AX0 + AX1)/2, AY0 - 1.1, GF + .1), (AX1 - AX0 + .2, .04, .05), neon(CYAN, 10), 0)
box('Arcade screen frame', (-7.2, AY0 - .06, 6.35), (6.5, .1, 4.4), BLACK, .01)
box('Arcade screen', (-7.2, AY0 - .12, 6.35), (6.1, .02, 4.0), screen('Arcade screen', '#2A0752', '#E0207F', 2.6, 70), 0)
label('Arcade PLAY', 'PLAY', (-7.2, AY0 - .2, 6.75), 2.3, neon('#FFF1C2', 9))
label('Arcade sub', 'NEW LEVEL EVERY WEEK', (-7.2, AY0 - .2, 5.05), .42, neon(CYAN, 8))
box('Arcade blade back', (-2.75, AY0 - .45, 6.9), (1.2, .22, 6.2), BLACK, .02)
for (a, b) in (((-3.35, 3.8), (-3.35, 10.0)), ((-2.15, 3.8), (-2.15, 10.0)), ((-3.35, 10.0), (-2.15, 10.0)), ((-3.35, 3.8), (-2.15, 3.8))):
    rod('Arcade blade tube', (a[0], AY0 - .58, a[1]), (b[0], AY0 - .58, b[1]), .03, neon(CYAN, 10))
label('Arcade ARCADE', 'A\nR\nC\nA\nD\nE', (-2.75, AY0 - .6, 6.95), .92, neon(MAGENTA, 12), spacing=.88)
for z in (4.6, 9.2):
    box('Arcade blade bracket', (-2.75, AY0 - .2, z), (.12, .4, .12), STEEL, .005)
box('Arcade parapet', ((AX0 + AX1)/2, AY0 + .1, AH + .25), (AX1 - AX0, .2, .5), PANEL2, .01)
rod('Arcade roof tube', (AX0 + .1, AY0 - .02, AH + .52), (AX1 - .1, AY0 - .02, AH + .52), .03, neon(CYAN, 9))
for x, y in ((-9.6, 10.0), (-8.1, 12.6), (-5.0, 11.0), (-3.4, 13.0)):
    box('Roof AC', (x, y, AH + .4), (1.2, .9, .8), PANEL2, .02)
    cyl('Roof AC fan', (x, y, AH + .82), .32, .04, BLACK, 20)
cyl('Roof tank', (-6.8, 12.8, AH + 1.4), .8, 1.8, STEEL, 24)
rod('Roof antenna', (-10.2, 13.2, AH), (-10.2, 13.2, AH + 4.5), .04, STEEL)
ball('Roof beacon', (-10.2, 13.2, AH + 4.55), .09, neon(RED, 12), 10)
for z in (4.8, 7.4):                                   # side facing the alley
    for y in (9.0, 11.2, 13.0):
        lit = random.random() < .7
        box('Arcade side window', (AX1 + .02, y, z), (.03, 1.1, 1.3), neon(random.choice(['#FFB45E', '#D6EAFF', '#FF6FB5']), 2.4) if lit else BLACK, 0)
rod('Arcade pipe', (AX1 + .12, 8.2, 0), (AX1 + .12, 8.2, AH + .3), .07, STEEL)
rod('Arcade pipe', (AX1 + .12, 8.45, 0), (AX1 + .12, 8.45, AH + .3), .05, STEEL)
box('Arcade side AC', (AX1 + .35, 12.1, 6.1), (.6, .9, .7), PANEL2, .02)
if LINE: facade_grid('Arcade side windows', 'x', 7.6, 14.0, 4.0, 9.0, AX0, pu=2.1, pz=2.6)
box('Annex', (-6.9, 16.2, 2.4), (8.2, 3.8, 4.8), PANEL2, .02)          # low annex behind the arcade
for x in (-9.5, -6.0, -3.6):
    box('Annex AC', (x, 16.0, 5.2), (1.1, .9, .8), PANEL, .02)

# ------------------------------------------------------------------ capsule flats (People)
bgroup('Capsules')
CX0, CX1, CY0, CY1, CH, CG = 2.6, 11.4, 7.6, 14.0, 27.0, 3.4
box('Capsule lobby back', ((CX0 + CX1)/2, CY1 - .3, CG/2), (CX1 - CX0, .6, CG), CONC_D, .01)
box('Capsule lobby side', (CX0 + .15, (CY0 + CY1)/2, CG/2), (.3, CY1 - CY0, CG), CONC, .01)
box('Capsule lobby side', (CX1 - .15, (CY0 + CY1)/2, CG/2), (.3, CY1 - CY0, CG), CONC, .01)
box('Capsule lobby floor', ((CX0 + CX1)/2, (CY0 + CY1)/2, .13), (CX1 - CX0 - .6, CY1 - CY0 - .6, .02), mat('#2A2620', .1, .25), 0)
box('Capsule lobby light', ((CX0 + CX1)/2, (CY0 + CY1)/2, CG - .06), (CX1 - CX0 - 1.6, CY1 - CY0 - 2.0, .04), neon('#FFE6C2', 2.0), 0)
area('Capsule lobby fill', ((CX0 + CX1)/2, (CY0 + CY1)/2, CG - .3), (0, 0, 0), 6, rgb('#FFD9A8'), 500, 'RECTANGLE', 4)
box('Capsule lobby glass', ((CX0 + CX1)/2 - 1.4, CY0 + .05, CG/2), (CX1 - CX0 - 3.4, .03, CG - .3), glass('#B5C7D3', .03), 0)
for k in range(5):
    box('Capsule mullion', (CX0 + .3 + k*1.7, CY0 + .05, CG/2), (.08, .1, CG), BLACK, .005)
box('Capsule core', ((CX0 + CX1)/2, (CY0 + CY1)/2 + .6, (CG + CH)/2), (CX1 - CX0 - 1.2, CY1 - CY0 - 1.2, CH - CG), CONC, .02)
label('Capsule ROOMS', 'ROOMS', ((CX0 + CX1)/2 + 2.6, CY0 - .12, CG + .45), .62, neon(CYAN, 9))
box('Capsule ROOMS back', ((CX0 + CX1)/2 + 2.6, CY0 - .04, CG + .45), (2.2, .08, .75), BLACK, .01)
SHELL = [mat('#2B3037', .3, .4), mat('#363C44', .3, .4), mat('#23272D', .3, .4), mat('#3A3346', .25, .4), mat('#2D3E44', .25, .4)]
WIN = ['#FFC27A', '#FFDDB0', '#D2E6FF', '#FFC27A', '#FFDDB0', '#D2E6FF', '#6FE6FF', '#FF7CC0']
fy = CY0 + .6
for row in range(9):
    z = CG + .25 + row*2.7
    for col in range(3):
        x = CX0 + .6 + 1.35 + col*2.7 + random.uniform(-.12, .12)
        dep = random.uniform(.8, 1.5)
        box('Capsule', (x, fy - dep/2, z + 1.25), (2.5, dep, 2.5), random.choice(SHELL), .03)
        lit = random.random() < .68
        wm = neon(random.choice(WIN), random.uniform(1.6, 3.0)) if lit else mat('#0B0D10', .2, .1)
        if random.random() < .45:
            cyl('Capsule window rim', (x - .35, fy - dep - .03, z + 1.4), .5, .08, PANEL, 24, (pi/2, 0, 0))
            cyl('Capsule window', (x - .35, fy - dep - .06, z + 1.4), .38, .03, wm, 24, (pi/2, 0, 0))
        else:
            box('Capsule window frame', (x - .2, fy - dep - .03, z + 1.4), (1.3, .06, .95), PANEL, .01)
            box('Capsule window', (x - .2, fy - dep - .065, z + 1.4), (1.1, .02, .75), wm, 0)
            box('Capsule window bar', (x - .2, fy - dep - .08, z + 1.4), (.04, .02, .75), PANEL, 0)
        box('Capsule seam', (x, fy - dep - .005, z + .02), (2.5, .02, .05), BLACK, 0)
        if random.random() < .55:
            box('Capsule AC', (x + .85, fy - dep - .25, z + .45), (.55, .45, .4), PANEL2, .01)
        if random.random() < .3:
            box('Capsule ledge', (x, fy - dep - .35, z + .08), (2.3, .7, .06), STEEL, .005)
            rod('Capsule rail', (x - 1.1, fy - dep - .68, z + .75), (x + 1.1, fy - dep - .68, z + .75), .015, STEEL)
for sd, sx in ((-1, CX0 + .6), (1, CX1 - .6)):            # both sides: the alley side and the side facing the empty lot
    for row in range(9):
        z = CG + .25 + row*2.7
        for col in range(2):
            y = CY0 + 1.9 + col*2.7
            dep = random.uniform(.7, 1.3)
            box('Capsule', (sx + sd*dep/2, y, z + 1.25), (dep, 2.5, 2.5), random.choice(SHELL), .03)
            lit = random.random() < .6
            wm = neon(random.choice(WIN), random.uniform(1.6, 3.0)) if lit else mat('#0B0D10', .2, .1)
            box('Capsule window frame', (sx + sd*(dep + .03), y, z + 1.35), (.06, 1.3, .9), PANEL, .01)
            box('Capsule window', (sx + sd*(dep + .065), y, z + 1.35), (.02, 1.1, .72), wm, 0)
rod('Capsule corner strip', (CX0 + .15, CY0 - .2, CG + .2), (CX0 + .15, CY0 - .2, CH), .06, neon(YELLOW, 10))
box('Capsule banner', (CX1 - .2, CY0 - 1.75, 12.5), (.9, .18, 11.0), BLACK, .02)
label('Capsule banner text', 'R\nO\nO\nM\nS', (CX1 - .2, CY0 - 1.86, 12.5), 1.4, neon(MAGENTA, 10), spacing=.95)
for xx in (CX1 - .65, CX1 + .25):
    rod('Capsule banner tube', (xx, CY0 - 1.88, 7.0), (xx, CY0 - 1.88, 18.0), .025, neon(CYAN, 8))
for k in range(7):
    z = CG + .3 + random.randrange(9)*2.7; x = CX0 + .6 + 1.35 + random.randrange(3)*2.7
    box('Capsule LED trim', (x, fy - 1.55, z), (2.4, .04, .04), neon(random.choice([CYAN, MAGENTA, '#FFB45E']), 6), 0)
for (x, z, c) in ((5.0, 9.0, MAGENTA), (9.0, 16.0, CYAN), (4.0, 21.0, '#FFB45E')):
    lamp('Capsule spill', (x, CY0 - 3.0, z), rgb(c), 220, .4)
rod('Capsule riser', (CX0 + .6 - 1.55, CY0 + .4, 0), (CX0 + .6 - 1.55, CY0 + .4, CH), .09, STEEL)
rod('Capsule riser', (CX0 + .6 - 1.75, CY0 + .4, 0), (CX0 + .6 - 1.75, CY0 + .4, CH), .06, STEEL)
box('Capsule roof plant', ((CX0 + CX1)/2, (CY0 + CY1)/2 + .6, CH + .7), (3.4, 2.6, 1.4), PANEL2, .02)
rod('Capsule mast', (8.6, 12.6, CH), (8.6, 12.6, CH + 5.0), .05, STEEL)
ball('Capsule beacon', (8.6, 12.6, CH + 5.05), .1, neon(RED, 12), 10)

# ------------------------------------------------------------------ the data hub (Data) and its chart over the alley
bgroup('Data hub')
HX0, HX1, HY0, HY1, HH = -0.6, 5.8, 17.8, 23.2, 8.4
box('Data hub body', ((HX0 + HX1)/2, (HY0 + HY1)/2, HH/2), (HX1 - HX0, HY1 - HY0, HH), PANEL2, .03)
leds = {CYAN: [], '#B8FFF4': [], MAGENTA: []}
for i in range(26):
    for j in range(16):
        if random.random() < .55:
            c = random.choice([CYAN, CYAN, '#B8FFF4', MAGENTA])
            leds[c].append(((HX0 + .5 + i*.28, HY0 - .02, .6 + j*.45), (.07, .03, .05), 0))
for c, its in leds.items(): boxes_mesh('Data hub LEDs', its, neon(c, 7))
for k in range(9):
    box('Data hub slat', (HX0 + .35 + k*.94, HY0 - .05, HH/2), (.05, .06, HH - .2), BLACK, .005)
box('Data hub band', ((HX0 + HX1)/2, HY0 - .06, HH - .3), (HX1 - HX0, .05, .08), neon(CYAN, 10), 0)
label('Data hub DATA', 'DATA', (0.4, HY0 - .1, HH + .95), 1.3, neon(CYAN, 9))
box('Data hub DATA back', (0.4, HY0 + .05, HH + .95), (3.0, .15, 1.4), BLACK, .01)
lathe('Projector dish', [(0, 0), (.9, .25), (1.05, .45), (1.0, .5), (0, .3)], (0.6, HY0 + .9, HH), STEEL, 32, (radians(-38), 0, 0))
cyl('Projector eye', (0.6, HY0 + .72, HH + .42), .26, .08, neon(CYAN, 30), 24, (radians(-38) + pi/2, 0, 0))
if LINE:
    box('Data hub door', (HX0 - .03, 20.0, 1.2), (.06, 1.4, 2.4), PANEL, 0)
    for k in range(4): box('Data hub vent', (HX0 - .03, 21.6 + k*.35, 5.4), (.06, .25, 1.6), PANEL, 0)
HC = (-0.9, 12.0, float(os.environ.get('CHARTZ', 10.2)))
gx = [HC[0] - 3.0 + k*.75 for k in range(9)]
for x in gx: rod('Chart grid', (x, HC[1] - 1.6, HC[2]), (x, HC[1] + 1.6, HC[2]), .014, neon(CYAN, 5))
for k in range(5):
    y = HC[1] - 1.6 + k*.8; rod('Chart grid', (gx[0], y, HC[2]), (gx[-1], y, HC[2]), .014, neon(CYAN, 5))
HEIGHTS = [2.0, 3.2, 2.7, 4.5, 3.8, 5.7, 5.0]
tops = []
for k, h in enumerate(HEIGHTS):
    x = HC[0] - 2.7 + k*.9
    box('Chart bar', (x, HC[1], HC[2] + h/2 + .02), (.56, .56, h), holo(CYAN, 3.0, .45), 0)
    e = box('Chart bar edge', (x, HC[1], HC[2] + h/2 + .02), (.56, .56, h), neon('#A8F6FF', 8), 0)
    wf = e.modifiers.new('wire', 'WIREFRAME'); wf.thickness = .025; wf.use_replace = True
    tops.append((x, HC[1] - .3, HC[2] + h + .55))
tube('Chart line', tops, .055, neon(MAGENTA, 12))
for p in tops: ball('Chart point', p, .13, neon('#FFD1EC', 14), 12)
label('Chart label', 'CHARTS BY STUDENTS', (HC[0], HC[1] - 1.65, HC[2] + .35), .42, neon('#BDF7FF', 6))
spot('Projector beam', (0.6, HY0 + .5, HH + .6), (HC[0], HC[1], HC[2] + 2.0), rgb(CYAN), 1200, 40, .6, .05)

# ------------------------------------------------------------------ the alley: cables, hanging signs, steam
bgroup('Alley')
for k in range(9):
    y = 8.6 + k*1.15; z1 = random.uniform(5.2, 8.6); z2 = random.uniform(5.2, 10.5)
    cable((AX1, y, z1), (CX0 + .6 - .8, y + random.uniform(-.6, .6), z2), random.uniform(.3, .9))
for x0, x1 in ((-9.5, -9.0), (-4.0, -4.4), (4.2, 4.6), (8.8, 9.2)):
    cable((x0, AY0 - .1, random.uniform(5.5, 7.0)), (x1, -1.2, 6.3), .8)
SIGNS = [((-1.15, 9.2, 5.4), 'NOODLES', YELLOW), ((1.95, 10.4, 6.6), 'REPAIR', '#7FFFD4'), ((-1.15, 11.8, 7.2), '24H', MAGENTA), ((1.95, 8.2, 4.4), 'BAR', RED)]
for (x, y, z), t, c in SIGNS:
    side = -1 if x < 0.4 else 1
    cx_ = -1.05 if side < 0 else 1.2
    box('Hanging sign back', (cx_, y, z), (1.4, .1, .58), BLACK, .01)
    label('Hanging sign text', t, (cx_, y - .07, z), .4, neon(c, 9))
    rod('Hanging sign arm', (cx_ - .7*side, y, z + .34), (cx_ + .7*side, y, z + .34), .025, STEEL)
    for dx in (-.55, .55): rod('Hanging sign wire', (cx_ + dx, y, z + .29), (cx_ + dx, y, z + .34), .008, STEEL)
if not LINE:
    smoke = bpy.data.materials.new('Steam'); smoke.use_nodes = True; snt = smoke.node_tree
    for n in list(snt.nodes):
        if n.type != 'OUTPUT_MATERIAL': snt.nodes.remove(n)
    pv = snt.nodes.new('ShaderNodeVolumePrincipled'); pv.inputs['Density'].default_value = .09; pv.inputs['Color'].default_value = (.9, .92, .95, 1)
    snt.links.new(pv.outputs[0], snt.nodes['Material Output'].inputs['Volume'])
for (x, y), s in (((-5.6, 3.2), 1.0), ((0.9, 9.6), .8), ((31.0, 3.0), .9)):
    cyl('Manhole', (x, y, .012), .45, .01, STEEL, 24)
    if not LINE:
        for k in range(3):
            ball('Steam', (x + k*.25, y + k*.1, .7 + k*1.0), (.7*s + k*.25, .7*s + k*.25, .8 + k*.3), smoke, 16)

# ------------------------------------------------------------------ the empty lot (the next game)
bgroup('Next game')
NX0, NX1, NY0, NY1 = 12.4, 19.2, 8.0, 15.0
box('Lot ground', ((NX0 + NX1)/2, (NY0 + NY1)/2, .03), (NX1 - NX0, NY1 - NY0, .06), mat('#26221E', 0, .9), 0)
for (x, y, sx, sy, h) in ((14.0, 12.6, 2.2, 1.6, .5), (17.2, 13.4, 1.6, 1.2, .35), (15.6, 10.4, 1.0, .8, .25)):
    box('Rubble', (x, y, h/2), (sx, sy, h), mat('#3A352F', 0, .9), .05)
for k in range(3):
    box('Pallet', (17.6 - k*.1, 9.4, .12 + k*.24), (1.2, 1.0, .12), mat('#4A3A2A', 0, .8), .01)
posts = [(NX0 + k*(NX1 - NX0)/5, NY0) for k in range(6)] + [(NX0, NY0 + k*(NY1 - NY0)/4) for k in range(1, 5)] + [(NX1, NY0 + k*(NY1 - NY0)/4) for k in range(1, 5)]
for x, y in posts: box('Fence post', (x, y, 1.1), (.08, .08, 2.2), STEEL, .005)
for z in (.25, 1.15, 2.15):
    rod('Fence rail', (NX0, NY0, z), (NX1, NY0, z), .025, STEEL); rod('Fence rail', (NX0, NY0, z), (NX0, NY1, z), .025, STEEL)
    rod('Fence rail', (NX1, NY0, z), (NX1, NY1, z), .025, STEEL)
if not LINE:
    m, nt_, out = _blank('Chain link')
    tc = nt_.nodes.new('ShaderNodeTexCoord'); br_ = nt_.nodes.new('ShaderNodeTexBrick')
    br_.inputs['Scale'].default_value = 1.0; br_.inputs['Brick Width'].default_value = .09; br_.inputs['Row Height'].default_value = .09
    br_.inputs['Mortar Size'].default_value = .012; br_.offset = .5
    br_.inputs['Color1'].default_value = (0, 0, 0, 1); br_.inputs['Color2'].default_value = (0, 0, 0, 1); br_.inputs['Mortar'].default_value = (1, 1, 1, 1)
    nt_.links.new(tc.outputs['Object'], br_.inputs['Vector'])
    pb = nt_.nodes.new('ShaderNodeBsdfPrincipled'); pb.inputs['Base Color'].default_value = (.25, .27, .3, 1); pb.inputs['Metallic'].default_value = .8
    tr = nt_.nodes.new('ShaderNodeBsdfTransparent'); mx = nt_.nodes.new('ShaderNodeMixShader')
    nt_.links.new(br_.outputs['Color'], mx.inputs[0]); nt_.links.new(tr.outputs[0], mx.inputs[1]); nt_.links.new(pb.outputs[0], mx.inputs[2])
    nt_.links.new(mx.outputs[0], out.inputs['Surface'])
    box('Chain link', ((NX0 + NX1)/2, NY0, 1.2), (NX1 - NX0, .02, 1.9), m, 0)
    box('Chain link', (NX0, (NY0 + NY1)/2, 1.2), (.02, NY1 - NY0, 1.9), m, 0)
    box('Chain link', (NX1, (NY0 + NY1)/2, 1.2), (.02, NY1 - NY0, 1.9), m, 0)
box('Lot sign', (15.8, NY0 - .06, 1.45), (1.6, .05, .7), mat('#D8D2C4', 0, .6), 0)
label('Lot sign text', 'SOON', (15.8, NY0 - .1, 1.45), .42, mat('#1A1A1A', 0, .6) if not LINE else PANEL)
cyl('Holo projector', (15.8, 11.6, .1), .7, .2, STEEL, 32)
cyl('Holo projector eye', (15.8, 11.6, .21), .45, .02, neon(MAGENTA, 12), 32)
label('Holo question', '?', (15.8, 11.6, 4.6), 5.2, holo(MAGENTA, 4.0, .5, 18), extrude=.3)
lamp('Holo glow', (15.8, 11.0, 3.8), rgb(MAGENTA), 300, 1.0)

# ------------------------------------------------------------------ the freight lift down to the machine room
bgroup('Lift')
LX0, LX1, LY0, LY1 = 21.2, 25.2, 9.0, 13.0
LCX, LCY = (LX0 + LX1)/2, (LY0 + LY1)/2
box('Lift pit glow', (LCX, LCY, .02), (LX1 - LX0 - .3, LY1 - LY0 - .3, .02), neon('#3BE6FF', 1.4), 0)
boxes_mesh('Lift grate', [((LX0 + .3 + k*.3, LCY, .08), (.05, LY1 - LY0 - .3, .06), 0) for k in range(int((LX1 - LX0 - .45)/.3) + 1)], STEEL)
yel, blk = [], []
for side in range(4):
    n_ = 10
    for k in range(n_):
        t0 = k/n_
        if side in (0, 2):
            y_ = LY0 + .1 if side == 0 else LY1 - .1
            it = ((LX0 + (k + .5)*(LX1 - LX0)/n_, y_, .07), ((LX1 - LX0)/n_, .2, .04), 0)
        else:
            x_ = LX0 + .1 if side == 1 else LX1 - .1
            it = ((x_, LY0 + (k + .5)*(LY1 - LY0)/n_, .07), (.2, (LY1 - LY0)/n_, .04), 0)
        (yel if k % 2 == 0 else blk).append(it)
boxes_mesh('Lift hazard yellow', yel, PAINT_Y); boxes_mesh('Lift hazard black', blk, BLACK)
for x, y in ((LX0, LY0), (LX1, LY0), (LX0, LY1), (LX1, LY1)):
    box('Lift post', (x, y, 1.75), (.2, .2, 3.5), STEEL, .01)
for (a, b) in (((LX0, LY0), (LX1, LY0)), ((LX0, LY1), (LX1, LY1)), ((LX0, LY0), (LX0, LY1)), ((LX1, LY0), (LX1, LY1))):
    rod('Lift beam', (a[0], a[1], 3.5), (b[0], b[1], 3.5), .1, STEEL, 8)
for k in range(9):                                     # folding gate on the front
    x = LX0 + .3 + k*(LX1 - LX0 - .6)/8
    rod('Lift gate bar', (x, LY0 - .05, .2), (x, LY0 - .05, 2.1), .025, STEEL, 6)
for z in (.25, 2.1):
    rod('Lift gate rail', (LX0 + .2, LY0 - .05, z), (LX1 - .2, LY0 - .05, z), .03, STEEL, 6)
for k in range(8):
    rod('Lift gate cross', (LX0 + .3 + k*(LX1 - LX0 - .6)/8, LY0 - .07, .25), (LX0 + .3 + (k + 1)*(LX1 - LX0 - .6)/8, LY0 - .07, 2.1), .015, STEEL, 6)
box('Lift sign back', (LCX, LY0 - .1, 4.5), (3.8, .12, 1.6), BLACK, .01)
label('Lift sign', 'B2', (LCX - .85, LY0 - .18, 4.5), 1.2, neon(YELLOW, 10))
label('Lift sign sub', 'MACHINE\nROOM', (LCX + .75, LY0 - .18, 4.5), .42, neon(WHITE, 7), spacing=.9)
if not LINE and not UNDER: spot('Lift beam', (LCX, LCY, .3), (LCX, LCY, 30), rgb('#5CEBFF'), 5000, 46, .5, 1.0)
rod('Lift sign strut', (LCX - 1.4, LY0, 3.5), (LCX - 1.4, LY0 - .05, 3.7), .03, STEEL); rod('Lift sign strut', (LCX + 1.4, LY0, 3.5), (LCX + 1.4, LY0 - .05, 3.7), .03, STEEL)
box('Lift control', (LX1 + .25, LY0 + .2, 1.3), (.3, .25, .5), PANEL2, .01)
box('Lift button', (LX1 + .25, LY0 + .06, 1.38), (.12, .02, .12), neon(RED, 10), 0)
ball('Lift beacon', (LX0, LY0, 3.75), .14, neon('#FF8A1F', 12), 12); ball('Lift beacon', (LX1, LY0, 3.75), .14, neon('#FF8A1F', 12), 12)
area('Lift up-light', (LCX, LCY, .2), (pi, 0, 0), 3.0, rgb('#5CEBFF'), 260, 'SQUARE')

# ------------------------------------------------------------------ the stage (Events)
bgroup('Stage')
SX0, SX1, SY0, SY1, SZ = 21.0, 35.0, 19.0, 24.0, 1.2
box('Stage deck', ((SX0 + SX1)/2, (SY0 + SY1)/2, SZ/2), (SX1 - SX0, SY1 - SY0, SZ), PANEL2, .02)
box('Stage floor', ((SX0 + SX1)/2, (SY0 + SY1)/2, SZ + .01), (SX1 - SX0 - .3, SY1 - SY0 - .3, .02), mat('#191A20', .3, .25), 0)
box('Stage edge LED', ((SX0 + SX1)/2, SY0 - .03, SZ - .08), (SX1 - SX0, .04, .06), neon(MAGENTA, 8), 0)
for k in range(3):
    box('Stage step', (28.0, SY0 - .45 - k*.45, (3 - k)*SZ/4), (2.6, .45, (3 - k)*SZ/4*2), PANEL2, .01)
box('Screen frame', ((SX0 + SX1)/2, SY1 + .3, 7.0), (13.2, .3, 7.8), BLACK, .02)
box('Stage screen', ((SX0 + SX1)/2, SY1 + .13, 7.0), (12.8, .02, 7.4), screen('Stage screen', '#2A0A5E', '#C2187A', 2.4, 120), 0)
label('Stage screen text', 'TALKS', ((SX0 + SX1)/2, SY1 + .05, 7.7), 3.0, neon('#FFF0F7', 8))
label('Stage screen sub', 'EVERY THURSDAY', ((SX0 + SX1)/2, SY1 + .05, 5.2), .8, neon(CYAN, 8))
def truss(x, y, z0, z1, s=.6):
    for dx, dy in ((-s/2, -s/2), (s/2, -s/2), (s/2, s/2), (-s/2, s/2)):
        rod('Truss chord', (x + dx, y + dy, z0), (x + dx, y + dy, z1), .03, STEEL, 6)
    n_ = int((z1 - z0)/s)
    for k in range(n_):
        za, zb = z0 + k*s, z0 + (k + 1)*s
        rod('Truss brace', (x - s/2, y - s/2, za), (x + s/2, y - s/2, zb), .015, STEEL, 4)
        rod('Truss brace', (x - s/2, y + s/2, zb), (x - s/2, y - s/2, za), .015, STEEL, 4)
def truss_x(x0, x1, y, z, s=.6):
    for dy, dz in ((-s/2, -s/2), (s/2, -s/2), (s/2, s/2), (-s/2, s/2)):
        rod('Truss chord', (x0, y + dy, z + dz), (x1, y + dy, z + dz), .03, STEEL, 6)
    n_ = int((x1 - x0)/s)
    for k in range(n_):
        xa, xb = x0 + k*s, x0 + (k + 1)*s
        rod('Truss brace', (xa, y - s/2, z - s/2), (xb, y - s/2, z + s/2), .015, STEEL, 4)
        rod('Truss brace', (xa, y - s/2, z + s/2), (xa, y + s/2, z + s/2), .015, STEEL, 4)
truss(SX0 - .6, SY1 + .3, 0, 12.0); truss(SX1 + .6, SY1 + .3, 0, 12.0)
truss_x(SX0 - .6, SX1 + .6, SY1 + .3, 12.0)
truss_x(SX0 - .6, SX1 + .6, SY0 + 1.0, 12.0)
for x in (SX0 - .6, SX1 + .6):
    rod('Truss tie', (x, SY0 + 1.0, 11.7), (x, SY1 + .3, 11.7), .03, STEEL, 6)
for x in (SX0 + .9, SX1 - .9):
    box('Speaker stack', (x, SY0 + 1.1, SZ + 1.3), (1.2, 1.1, 2.6), BLACK, .03)
    for z in (SZ + .55, SZ + 1.35, SZ + 2.15):
        cyl('Speaker cone', (x, SY0 + .54, z), .34, .04, PANEL2, 24, (pi/2, 0, 0))
box('Lectern', (28.0, SY0 + 1.6, SZ + .55), (.8, .55, 1.1), PANEL2, .02)
box('Lectern LED', (28.0, SY0 + 1.31, SZ + .9), (.6, .02, .05), neon(CYAN, 8), 0)
SPOTS = [(22.6, MAGENTA, (24.0, 15.5)), (25.0, CYAN, (27.5, 17.5)), (27.0, WHITE, (28.0, SY0 + 1.6)), (29.0, WHITE, (28.0, SY0 + 1.6)),
         (31.0, CYAN, (29.0, 16.0)), (33.4, MAGENTA, (32.0, 15.0))]
for x, c, (tx, ty) in SPOTS:
    cyl('Stage lamp', (x, SY0 + 1.0, 11.4), .22, .45, BLACK, 16)
    cyl('Stage lamp lens', (x, SY0 + 1.0, 11.15), .17, .04, neon(c, 14), 16)
    spot('Stage beam', (x, SY0 + 1.0, 11.1), (tx, ty, SZ if ty > SY0 else 0), rgb(c), 1800 if c != WHITE else 1200, 16, .3, .05)
area('Screen glow', ((SX0 + SX1)/2, SY1 - 1.0, 7.0), (radians(90), 0, 0), 12.0, rgb('#B0309A'), 600, 'RECTANGLE', 7.0)

# ------------------------------------------------------------------ the kiosk and poster wall (Blogs)
bgroup('Kiosk')
KX0, KX1, KY0, KY1, KH = 31.8, 38.8, 8.4, 12.6, 6.6
box('Kiosk back', ((KX0 + KX1)/2, KY1 - .6, 1.35), (KX1 - KX0, 1.2, 2.7), PANEL, .02)
box('Kiosk counter', ((KX0 + KX1)/2, KY0 + .45, .5), (KX1 - KX0, .9, 1.0), PANEL2, .02)
for x in (KX0 + .1, KX1 - .1):
    box('Kiosk side', (x, (KY0 + KY1)/2, 1.35), (.2, KY1 - KY0, 2.7), PANEL, .01)
box('Kiosk roof', ((KX0 + KX1)/2, (KY0 + KY1)/2 - .4, 2.8), (KX1 - KX0 + .4, KY1 - KY0 + .8, .2), PANEL2, .02)
box('Kiosk roof LED', ((KX0 + KX1)/2, KY0 - .82, 2.74), (KX1 - KX0 + .4, .04, .05), neon('#FFD9A0', 9), 0)
box('Kiosk upper', ((KX0 + KX1)/2, (KY0 + KY1)/2 + .2, (2.9 + KH)/2), (KX1 - KX0 - .4, KY1 - KY0 - .8, KH - 2.9), PANEL, .02)
PAPER = ['#D8D2C4', '#C9CED4', '#2E8C9A', '#B5386E', '#C9B23A', '#E6E1D6', '#7E5BA6']
uy = KY0 + .4 + .2 - .02                               # front face of the upper box
for k in range(28):
    x = random.uniform(KX0 + .6, KX1 - .6); z = random.uniform(3.2, KH - .4); wdt = random.uniform(.45, .8)
    c = random.choice(PAPER)
    m_ = neon(c, 1.8) if random.random() < .25 else mat(c, 0, .65)
    box('Poster', (x, uy - .01 - k*.002, z), (wdt, .01, wdt*1.35), m_, 0, (0, random.uniform(-.12, .12), 0))
for k in range(16):
    y = random.uniform(KY0 + .8, KY1 - .6); z = random.uniform(3.2, KH - .4); wdt = random.uniform(.45, .75)
    box('Poster', (KX1 - .2 + .01 + k*.002, y, z), (.01, wdt, wdt*1.35), mat(random.choice(PAPER), 0, .65), 0, (random.uniform(-.12, .12), 0, 0))
for k in range(7):                                     # zines on the counter
    box('Zine', (KX0 + .6 + k*.8, KY0 + .2, 1.08), (.5, .04, .66), mat(random.choice(PAPER), 0, .6), 0, (radians(-18), 0, 0))
box('Kiosk sign back', ((KX0 + KX1)/2, KY0 + .5, KH + .95), (6.8, .14, 1.5), BLACK, .02)
label('Kiosk sign', 'WRITE IT UP', ((KX0 + KX1)/2, KY0 + .41, KH + .95), 1.1, neon(YELLOW, 10))
if not LINE: area('Poster wash', ((KX0 + KX1)/2, KY0 - 1.6, 4.9), (radians(75), 0, 0), 6.0, rgb('#FFE9D2'), 650, 'RECTANGLE', 2.4)
for x in (KX0 + 1.0, KX1 - 1.0):
    rod('Kiosk sign leg', (x, KY0 + .6, KH), (x, KY0 + .6, KH + .3), .04, STEEL)
area('Kiosk light', ((KX0 + KX1)/2, KY0 + 1.2, 2.55), (0, 0, 0), 4.0, rgb('#FFE2B8'), 300, 'RECTANGLE', 2.0)
lamp('Kiosk spill', ((KX0 + KX1)/2, KY0 - 2.2, 2.4), rgb('#FFD3A0'), 160, .5).visible_glossy = False

# ------------------------------------------------------------------ street furniture: noodle cart, vending machines, cars
bgroup('Street things')
cx, cyy = 6.2, -2.2
box('Cart body', (cx, cyy, .55), (2.2, .9, .9), PANEL2, .02)
box('Cart counter', (cx, cyy - .25, 1.03), (2.4, .7, .06), mat('#3A2A22', .1, .4), .01)
for sx_ in (-1.05, 1.05):
    rod('Cart post', (cx + sx_, cyy + .3, 1.0), (cx + sx_, cyy + .3, 2.3), .03, STEEL)
box('Cart canopy', (cx, cyy - .1, 2.35), (2.6, 1.4, .06), mat('#4A1420', 0, .6), .01)
box('Cart canopy LED', (cx, cyy - .8, 2.33), (2.6, .04, .05), neon('#FFB45E', 9), 0)
lathe('Cart lantern', [(0, 0), (.16, .05), (.2, .2), (.16, .38), (0, .42)], (cx - .9, cyy - .75, 1.85), neon(RED, 6), 16)
area('Cart light', (cx, cyy - .2, 2.2), (0, 0, 0), 2.0, rgb('#FFB070'), 160)
for sx_ in (-.6, .3):
    cyl('Cart stool', (cx + sx_, cyy - .95, .35), .17, .7, STEEL, 12)
for k, x in enumerate((9.6, 10.6)):
    box('Vending', (x, 7.15, 1.0), (.9, .7, 1.9), PANEL2, .02)
    box('Vending front', (x, 6.79, 1.08), (.76, .02, 1.5), screen('Vending ' + str(k), '#DDF6FF', '#7FD8FF', 3.0, 12, stripes=(5, '#2B3A44')), 0)
    box('Vending top', (x, 6.79, 1.86), (.76, .02, .14), neon(MAGENTA if k else CYAN, 7), 0)
car(13.5, 4.3, 0, mat('#2A1E3A', .7, .25))
car(-6.5, .9, pi, mat('#1D2A33', .7, .25))
car(31.0, .9, pi, mat('#33202A', .7, .25))
for x in (18.0, 19.4):                                 # bollards and a bench on the plaza edge
    cyl('Bollard', (x, 7.3, .45), .12, .9, STEEL, 12)
box('Bench', (37.0, 15.2, .45), (.6, 2.2, .1), PANEL2, .01)

bgroup('Pools')
for xs, y, z, c, wts in (((-9.4, -6.4, -3.4), 6.9, 2.6, '#FF5FC0', 260), ((4.6, 7.2, 9.8), 7.0, 2.5, '#FFD3A0', 190), ((0.4,), 9.5, 3.6, '#33E6FF', 160)):
    for x in xs:
        o_ = lamp('Shop spill', (x, y, z), rgb(c), wts*1.3, .5); o_.visible_glossy = False
for y, z1, z2 in ((8.4, 5.6, 6.2), (10.0, 6.4, 5.8), (12.6, 7.0, 7.4), (15.2, 6.0, 6.6)):
    light_string((AX1, y, z1), (CX0 + .6 - 1.0, y + .3, z2), .55, 12)
light_string((-10.6, AY0 - 1.05, 3.5), (-3.0, AY0 - 1.05, 3.5), .3, 16, '#FFB0DA')
light_string((SX0 - .6, SY0 + 1.0, 9.0), (KX0 + .6, KY1 - .4, KH + .1), 1.2, 18, '#FFE0A8')
light_string((SX0 - .6, SY0 + 1.0, 8.0), (LX0, LY1, 3.5), 1.0, 16, '#FFB0DA')

# ------------------------------------------------------------------ back of the block
bgroup('Back')
box('Back block', (-6.0, 22.0, 9), (10, 6, 18), towers('Back block skin', '#14171C', .3), .03)
box('Back screen', (-7.8, 18.95, 11.6), (5.0, .05, 3.6), screen('Back screen', '#B0185F', '#2A0A5E', 2.4, 50), 0)
label('Back screen text', 'SCRAPE\nTRACK\nSHARE', (-7.8, 18.88, 11.6), .95, neon('#FFF0F7', 7), spacing=.9)
box('Back block 2', (12.0, 24.0, 12), (12, 8, 24), towers('Back block 2 skin', '#13161B', .28), .03)
box('Back screen 2', (14.0, 19.95, 15.0), (6.0, .05, 4.4), screen('Back screen 2', '#032830', '#0FA9C4', 2.4, 80), 0)
label('Back screen 2 text', 'TRACK\nTHE PLATFORMS', (14.0, 19.88, 15.0), .95, neon('#EFFFFF', 8), spacing=.9)
box('Back row', (28.0, 27.8, 4.5), (16.0, 4.4, 9.0), towers('Back row skin', '#15181D', .3, (3.0, 2.6), 1.0, 1.6), .03)
box('Back right', (38.0, 22.0, 8.0), (4.0, 16.0, 16.0), towers('Back right skin', '#14171C', .3), .03)
rod('Back right strip', (35.98, 14.2, .3), (35.98, 14.2, 15.8), .05, neon(MAGENTA, 9))
if LINE:
    facade_grid('Back block windows', 'y', -11.0, -1.0, 1.0, 18.0, 19.0, skip=((-10.6, -5.0, 9.4, 13.8),))
    facade_grid('Back block windows', 'x', 19.0, 25.0, 1.0, 18.0, -11.0)
    facade_grid('Back block 2 windows', 'y', 6.0, 18.0, 1.0, 24.0, 20.0, skip=((10.8, 17.2, 12.6, 17.4),))
    facade_grid('Back block 2 windows', 'x', 20.0, 28.0, 9.0, 24.0, 6.0)
    facade_grid('Back row windows', 'y', 20.0, 36.0, 1.0, 9.0, 25.6)
    facade_grid('Back right windows', 'x', 14.0, 30.0, 1.0, 16.0, 36.0)

# ------------------------------------------------------------------ people
bgroup('People')
PEOPLE = [(-8.6, 6.4, .3, None, None), (-6.9, 6.8, -.4, CYAN, None), (-4.2, 6.3, .9, None, MAGENTA), (-0.2, 6.6, 2.6, None, None),
          (1.0, 7.9, 3.1, MAGENTA, None), (0.6, 11.0, 3.0, None, CYAN), (-0.6, 15.6, .2, None, None),
          (4.4, 6.5, -.3, None, YELLOW), (7.8, 6.9, .4, None, None), (10.2, 6.2, 2.9, YELLOW, None),
          (5.6, -1.4, 3.1, None, None), (6.9, -1.45, 3.2, None, None), (-3.0, -1.7, 1.4, CYAN, None), (-9.8, -2.0, .2, None, None),
          (0.1, 1.4, 1.5, MAGENTA, None), (0.9, 3.6, -1.6, None, None), (15.5, 6.5, .4, None, CYAN),
          (21.8, 6.4, .2, None, None), (24.0, 8.2, 2.8, CYAN, None), (26.8, 8.4, 3.3, None, MAGENTA),     # waiting by the lift
          (27.2, 1.2, 1.6, None, None), (27.8, 3.4, -1.5, MAGENTA, None),                              # crossing
          (33.4, 7.2, 3.1, None, None), (34.6, 7.4, 2.9, None, YELLOW), (36.8, 7.0, -2.8, CYAN, None),   # at the kiosk
          (35.5, 10.0, 0.0, None, None),                                                              # the seller
          (17.0, -1.6, 1.6, None, None), (24.5, -2.0, -1.4, YELLOW, None), (32.0, -1.8, 1.5, None, None), (38.0, -1.5, 3.0, None, CYAN)]
for i, (x, y, r, umb, gl) in enumerate(PEOPLE):
    figure(x, y, r, COATS[i % len(COATS)], random.uniform(1.64, 1.84), umb, gl)
figure(28.0, SY0 + 2.3, 0.0, '#2B2F36', 1.76, None, CYAN, z=SZ)                                       # the speaker
k = 0
while k < 26:                                                                                         # the audience, facing the stage
    x = random.uniform(SX0 + .6, SX1 - .6); y = random.uniform(13.6, SY0 - 1.2)
    if abs(x - 28.0) < 1.5 and y > SY0 - 2.0: continue
    figure(x, y, pi + random.uniform(-.35, .35), random.choice(COATS), random.uniform(1.62, 1.86), None, random.choice([None, None, CYAN, MAGENTA]))
    k += 1

# ------------------------------------------------------------------ megabuildings around the block
if not LINE and not PAINT:
    group('Megabuildings')
    MEGA = [(-31, 22, 18, 30, -110, 150, .3), (59, 34, 20, 34, -110, 170, .28), (-2, 92, 40, 30, -150, 140, .22),
            (-62, 70, 22, 22, -150, 110, .22), (64, 96, 24, 26, -150, 130, .2), (-30, 130, 30, 24, -150, 160, .2), (28, 70, 26, 20, -150, 120, .22)]
    for i, (x, y, wx, wy, z0, z1, lit) in enumerate(MEGA):
        box('Megabuilding', (x, y, (z0 + z1)/2), (wx, wy, z1 - z0), towers(f'Mega skin {i}', '#101318', lit*.8), .05)
    box('Mega screen', (-21.95, 15.0, 8.0), (.08, 9.0, 34.0), screen('Mega screen A', '#061C44', '#1597C2', 2.4, 140), 0)
    label('Mega A text', 'O\nP\nE\nN\n\nD\nA\nT\nA', (-21.85, 15.0, 8.0), 3.4, neon('#E8FBFF', 8), (pi/2, 0, pi/2), spacing=.92)
    box('Mega screen', (-21.95, 29.0, -6.0), (.08, 6.0, 22.0), screen('Mega screen B', '#2A0A2E', '#C2187A', 2.4, 110), 0)
    label('Mega B text', 'SEMINAR\nBOSS\nFIGHT', (-21.85, 29.0, -4.0), 1.15, neon('#FFE8F4', 8), (pi/2, 0, pi/2), spacing=.95)
    box('Mega screen', (48.95, 26.0, 4.0), (.08, 8.0, 26.0), screen('Mega screen C', '#04211F', '#0E8F7E', 2.2, 100), 0)
    label('Mega C text', 'P\nY\nT\nH\nO\nN\n\nA\nN\nD\n\nR', (48.85, 26.0, 4.0), 1.7, neon('#DFFFF8', 7), (pi/2, 0, -pi/2), spacing=.92)
    for z in range(-60, 150, 18):
        box('Mega band', (-21.94, 22, z), (.06, 30, .25), neon(CYAN, 5), 0)

# ------------------------------------------------------------------ the machine room under the block
ANCH = {
    'games':    (-6.4, AY0 + 1.0, AH + 1.2),
    'events':   ((SX0 + SX1)/2, SY1 + .3, 12.6),
    'data':     (HC[0], HC[1], HC[2] + 6.6),
    'blogs':    ((KX0 + KX1)/2, KY0 + .5, KH + 1.8),
    'people':   ((CX0 + CX1)/2, CY0 - .6, 16.5),
    'hatch':    (LCX, LY0 - .1, 5.4),
    'nextgame': (15.8, 11.6, 7.4),
}
if UNDER:
    for name in BLOCK:                                 # lift the block
        for o in list(colmap[name].objects):
            if o.parent is None: o.location.z += LIFT
    for k_ in ANCH: ANCH[k_] = (ANCH[k_][0], ANCH[k_][1], ANCH[k_][2] + LIFT)
    exec(open(H + '/room.py').read())

# ------------------------------------------------------------------ line drawing: paper and ink
if LINE:
    for o in list(bpy.data.objects):
        if o.name.startswith(('Haze', 'Steam', 'City lights', 'Megabuilding', 'Mega ', 'Deck pier', 'Room pier', 'Rail glass', 'Arcade glass',
                              'Capsule lobby glass', 'Chart bar edge', 'Chain link')):
            bpy.data.objects.remove(o, do_unlink=True)
    paper, pnt, pout = _blank('Paper')
    pe = pnt.nodes.new('ShaderNodeEmission'); pe.inputs['Color'].default_value = (1, 1, 1, 1); pnt.links.new(pe.outputs[0], pout.inputs['Surface'])
    ink, int_, iout = _blank('Ink')
    ie = int_.nodes.new('ShaderNodeEmission'); ie.inputs['Color'].default_value = (.02, .02, .02, 1); int_.links.new(ie.outputs[0], iout.inputs['Surface'])
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE', 'FONT'):
            o.data.materials.clear(); o.data.materials.append(ink if o.name.startswith('Cut ') else paper)
    bg.inputs['Color'].default_value = (1, 1, 1, 1)
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = radians(float(os.environ.get('CREASE', 146)))
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('Lines')
    ls.select_by_visibility = True; ls.visibility = 'VISIBLE'; ls.select_by_edge_types = True
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
    st = ls.linestyle; st.color = (.03, .03, .03); st.thickness = float(os.environ.get('THK', 1.0))*RW/1440

if PAINT: exec(open(H + '/paint.py').read())

# ------------------------------------------------------------------ camera
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36; cam.data.clip_end = 1500
def env(k, d): return float(os.environ.get(k, d))
def envv(k, d): return Vector([float(v) for v in os.environ.get(k, d).split(',')])
if MODE == 'top':
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = env('OSCALE', 60)
    T = envv('TGT', '14,13,0'); cam.location = T + Vector((0, 0, 200)); cam.rotation_euler = (0, 0, 0)
else:
    if LINE:                                           # parallel projection
        DEF = {'home': ('-30', '34', '14,13.5,8', '84'), 'under': ('0', '12', '7.2,12,3', '86')}[MODE]
        AZ = radians(env('AZ', DEF[0])); EL = radians(env('EL', DEF[1])); T = envv('TGT', DEF[2])
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = env('OSCALE', DEF[3]); DIST = 260
    else:
        DEF = {'home': ('0', '34', '14,12,5', '56', '30'), 'under': ('0', '24', '8,12,-3', '76', '30')}[MODE]
        AZ = radians(env('AZ', DEF[0])); EL = radians(env('EL', DEF[1])); T = envv('TGT', DEF[2])
        DIST = env('DIST', DEF[3]); cam.data.lens = env('LENS', DEF[4])
    d = Vector((sin(AZ)*cos(EL), -cos(AZ)*cos(EL), sin(EL)))
    cam.location = T + d*DIST; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    if LINE: cam.data.clip_start = 1
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RW, RH, 100
bpy.context.view_layer.update()

# ------------------------------------------------------------------ anchors for the interface layer (CSS px at 1440 x 900)
A = {}
for k_, p in ANCH.items():
    v = world_to_camera_view(sc, cam, Vector(p)); A[k_] = [round(v.x*1440, 1), round((1 - v.y)*900, 1)]
os.makedirs(H + '/ui', exist_ok=True)
if MODE != 'top':
    json.dump(A, open(f'{H}/ui/anchors-{MODE}-{STY}.json', 'w'), indent=1)
print('ANCH', json.dumps(A), flush=True)

# ------------------------------------------------------------------ glow and render
sc.use_nodes = True; ct = sc.node_tree
for n in list(ct.nodes): ct.nodes.remove(n)
rl = ct.nodes.new('CompositorNodeRLayers'); co = ct.nodes.new('CompositorNodeComposite')
if LINE:
    ct.links.new(rl.outputs['Image'], co.inputs['Image'])
elif PAINT:
    paint_comp(ct, rl, co)
else:
    gl = ct.nodes.new('CompositorNodeGlare')
    for t in ('BLOOM', 'FOG_GLOW'):
        try: gl.glare_type = t; break
        except Exception: pass
    try: gl.quality = 'HIGH'
    except Exception: pass
    for k_, v_ in (('Threshold', 1.4), ('Smoothness', .35), ('Strength', env('BLOOM', .5)), ('Size', .6)):
        if k_ in gl.inputs: gl.inputs[k_].default_value = v_
    ct.links.new(rl.outputs['Image'], gl.inputs['Image']); ct.links.new(gl.outputs['Image'], co.inputs['Image'])
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('RENDERED', OUT, flush=True)
if os.environ.get('SAVE'):
    bpy.ops.wm.save_as_mainfile(filepath=f'{H}/city-{MODE}-{STY}.blend', copy=True)
