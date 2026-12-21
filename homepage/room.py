# The machine room under the block. exec()'d from city.py in 'under' mode, after the block has been lifted by LIFT.
# A concrete box hung under the deck, front wall cut away so the camera looks in.
# Four stations, left to right: Scrapers -> Pipelines -> Datasets -> Toolkit, joined by coloured pipes on the floor.
# Four rams hold the lifted block up.
RZ0, RZ1, FT, WT = -11.0, -2.8, 1.6, 1.0          # floor top, wall tops, floor thickness, wall thickness
IX0, IX1, IY1 = DX0 + WT, DX1 - WT, DY1 - WT       # inside faces of the left, right and back walls
LOWL = LINE and os.environ.get('LOWLEFT', '0') == '1'   # set LOWLEFT=1 to cut the left wall low (for a view from the front-left)
SLAB = LIFT - 2.8                                  # underside of the lifted deck
AMBER = '#FFB23A'

def tiles(name, c1='#15181C', c2='#1A1E23', joint='#07080A', s=.6):
    m, nt_, out = _blank(name)
    geo = nt_.nodes.new('ShaderNodeNewGeometry')
    br = nt_.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = s; br.inputs['Row Height'].default_value = s
    br.inputs['Mortar Size'].default_value = .014; br.inputs['Mortar Smooth'].default_value = 0.0
    br.inputs['Color1'].default_value = (*lin(c1), 1); br.inputs['Color2'].default_value = (*lin(c2), 1); br.inputs['Mortar'].default_value = (*lin(joint), 1)
    nt_.links.new(geo.outputs['Position'], br.inputs['Vector'])
    pb = nt_.nodes.new('ShaderNodeBsdfPrincipled')
    nt_.links.new(br.outputs['Color'], pb.inputs['Base Color'])
    rr = nt_.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .2; rr.inputs['To Max'].default_value = .65
    nt_.links.new(br.outputs['Fac'], rr.inputs['Value']); nt_.links.new(rr.outputs['Result'], pb.inputs['Roughness'])
    nt_.links.new(pb.outputs[0], out.inputs['Surface'])
    return m
def nog(o):                                        # a light that does not show up as a blob in the shiny floor
    o.visible_glossy = False; return o

group('Room')
CONC_R = mat('#262A30', 0, .8)
CUT = mat('#0A0B0D', 0, .9)                         # the cut faces (solid black in the line drawing)
FLOOR = tiles('Room floor', '#1C2025', '#22272D', '#0B0D10')
PC = {'blue': mat('#2F64E8', .1, .32), 'red': mat('#D8382F', .1, .32), 'yellow': mat('#E8B820', .1, .32), 'green': mat('#21A65A', .1, .32)}
CAB = [mat('#14171B', .1, .5), mat('#1D2128', .1, .5)]

# ---- the box: floor, three walls, cut faces at the front (y = DY0)
box('Room floor', ((DX0 + DX1)/2, (DY0 + DY1)/2, RZ0 - FT/2), (DX1 - DX0, DY1 - DY0, FT), FLOOR, 0)
LH = (2.2 if LOWL else RZ1 - RZ0)                  # height of the left wall
box('Room wall back', ((DX0 + DX1)/2, IY1 + WT/2, (RZ0 + RZ1)/2), (DX1 - DX0, WT, RZ1 - RZ0), CONC_R, 0)
box('Room wall right', (IX1 + WT/2, (DY0 + IY1)/2, (RZ0 + RZ1)/2), (WT, IY1 - DY0, RZ1 - RZ0), CONC_R, 0)
box('Room wall left', (DX0 + WT/2, (DY0 + IY1)/2, RZ0 + LH/2), (WT, IY1 - DY0, LH), CONC_R, 0)
box('Cut floor', ((DX0 + DX1)/2, DY0 - .01, RZ0 - FT/2), (DX1 - DX0, .02, FT), CUT, 0)
box('Cut wall right', (IX1 + WT/2, DY0 - .01, (RZ0 + RZ1)/2), (WT, .02, RZ1 - RZ0), CUT, 0)
box('Cut wall left', (DX0 + WT/2, DY0 - .01, RZ0 + LH/2), (WT, .02, LH), CUT, 0)
if LOWL:
    box('Cut wall left top', (DX0 + WT/2, (DY0 + IY1)/2, RZ0 + LH + .01), (WT, IY1 - DY0, .02), CUT, 0)
    box('Cut wall back end', (DX0 + WT/2, IY1 + WT/2, (RZ0 + RZ1)/2), (WT, WT, RZ1 - RZ0), CONC_R, 0)
if LINE:
    box('Cut deck', ((DX0 + DX1)/2, DY0 - .005, SLAB + 1.4), (DX1 - DX0, .01, 2.8), CUT, 0)
else:                                              # neon outline round the cut, like a section line
    C = neon(CYAN, 5)
    for (a, b) in (((DX0, RZ0 - FT), (DX1, RZ0 - FT)), ((DX0, RZ0 - FT), (DX0, RZ1)), ((DX1, RZ0 - FT), (DX1, RZ1)),
                   ((DX0, RZ1), (IX0, RZ1)), ((IX1, RZ1), (DX1, RZ1)), ((IX0, RZ0), (IX1, RZ0)), ((IX0, RZ0), (IX0, RZ1)), ((IX1, RZ0), (IX1, RZ1))):
        rod('Cut line', (a[0], DY0 - .03, a[1]), (b[0], DY0 - .03, b[1]), .028, C, 6)
    yel = [((DX0 + .5 + k*1.0, DY0 - .02, RZ0 - FT/2), (.5, .03, FT*.6), 0) for k in range(int(DX1 - DX0))]
    boxes_mesh('Cut hazard', yel, PAINT_Y)
for k in range(int((DX1 - DX0)/4)):                  # ribs on the outside of the back wall
    box('Room rib', (DX0 + 2 + k*4, DY1 + .2, (RZ0 + RZ1)/2 - .8), (.4, .4, RZ1 - RZ0 + 1.6), CONC_R, .01)
for x in (-10.0, 0.0, 10.0, 20.0, 30.0, 38.0):        # piers down into the fog
    box('Room pier', (x, DY0 + 1.5, RZ0 - FT - 40), (1.6, 1.6, 80), CONC_D, .02)
for y in (8.0, 20.0, 28.0):
    box('Room pier', (DX0 + 1.5, y, RZ0 - FT - 40), (1.6, 1.6, 80), CONC_D, .02)
    box('Room pier', (DX1 - 1.5, y, RZ0 - FT - 40), (1.6, 1.6, 80), CONC_D, .02)

boxes_mesh('Floor line', [(((IX0 + IX1)/2, 3.0, RZ0 + .006), (IX1 - IX0 - 1, .12, .01), 0), (((IX0 + IX1)/2, 4.4, RZ0 + .006), (IX1 - IX0 - 1, .12, .01), 0)], PAINT_Y)
# ---- four rams hold the block up, with a cyan ring at each stage
for (x, y) in ((DX0 + 1.6, DY0 + 1.6), (DX1 - 1.6, DY0 + 1.6), (DX0 + 1.6, DY1 - 1.6), (DX1 - 1.6, DY1 - 1.6)):
    stages = [(RZ0, RZ1 + 1.0, .75), (RZ1 + 1.0, RZ1 + 1.0 + (SLAB - RZ1 - 1.0)*.55, .58), (RZ1 + 1.0 + (SLAB - RZ1 - 1.0)*.55, SLAB, .42)]
    for z0, z1, r in stages:
        cyl('Ram', (x, y, (z0 + z1)/2), r, z1 - z0, STEEL if r < .7 else PANEL2, 32, None, .02)
        cyl('Ram ring', (x, y, z1 - .05), r + .05, .1, neon(CYAN, 8), 32)
    box('Ram foot', (x, y, RZ0 + .2), (2.2, 2.2, .4), PANEL2, .02)
    box('Ram head', (x, y, SLAB - .25), (1.8, 1.8, .5), PANEL2, .02)
    for k in range(6):
        box('Ram hazard', (x, y - .76, RZ0 + .7 + k*.5), (.6, .04, .22), PAINT_Y if k % 2 == 0 else BLACK, 0)

# ---- the underside of the lifted block: beams and the lights that shine down into the room
group('Underside')
for k in range(7):
    box('Slab beam', (DX0 + 2 + k*(DX1 - DX0 - 4)/6, (DY0 + DY1)/2, SLAB - .4), (.6, DY1 - DY0 - 1, .8), CONC_D, .01)
for k in range(3):
    box('Slab beam', ((DX0 + DX1)/2, DY0 + 5 + k*11, SLAB - .4), (DX1 - DX0 - 1, .6, .8), CONC_D, .01)
for i in range(6):
    for j in range(3):
        x = DX0 + 2 + (i + .5)*(DX1 - DX0 - 4)/6; y = DY0 + 5 + (j + .5)*11 - (5.5 if j == 2 else 0)
        box('Slab light', (x, y, SLAB - .02), (2.6, .5, .04), neon('#DDEBFF', 6), 0)
        if not LINE: nog(area('Slab light', (x, y, SLAB - .1), (0, 0, 0), 2.6, (.86, .92, 1.0), 700, 'RECTANGLE', .6))
group('Room')

# ---- Scrapers: cables come in through the left wall into six intake racks
PORT_C = [CYAN, MAGENTA, AMBER, '#9BFF6A', CYAN, MAGENTA]
PY = [8.0, 11.0, 14.0, 17.0, 20.0, 23.0]
PZ = [RZ0 + 1.3, RZ0 + 1.8, RZ0 + 1.2, RZ0 + 1.9, RZ0 + 1.4, RZ0 + 1.7] if LOWL else [RZ0 + 5.4, RZ0 + 4.6, RZ0 + 5.8, RZ0 + 4.8, RZ0 + 5.6, RZ0 + 4.4]
RACKS = [(x, y) for y in (12.0, 17.5) for x in (-8.4, -6.1, -3.8)]
for i, (y, z) in enumerate(zip(PY, PZ)):
    cyl('Port ring', (IX0 + .05, y, z), .42, .14, STEEL, 24, (0, pi/2, 0), .01)
    cyl('Port glow', (IX0 + .12, y, z), .3, .02, neon(PORT_C[i], 10), 24, (0, pi/2, 0))
    rx, ry = RACKS[i]
    a = Vector((IX0 + .6, y, z)); b = Vector((rx, ry + .3, RZ0 + 2.65))
    mid = (a + b)/2 + Vector((0, 0, .9))
    tube('Intake cable', [(IX0 - .9, y, z), tuple(a), tuple(a.lerp(mid, .5) + Vector((0, 0, .2))), tuple(mid), tuple(mid.lerp(b, .6) + Vector((0, 0, .25))), tuple(b)], .11, CAB[i % 2])
    for t in (.35, .7):                            # glowing bands on the cable
        p = a.lerp(mid, t*2) if t < .5 else mid.lerp(b, (t - .5)*2)
        ball('Cable band', tuple(p + Vector((0, 0, .05 if t < .5 else .1))), .14, neon(PORT_C[i], 8), 12)
for i, (x, y) in enumerate(RACKS):
    box('Intake rack', (x, y, RZ0 + 1.3), (1.9, 1.2, 2.6), BLACK, .02)
    for j in range(12):
        box('Intake LED', (x - .6 + (j % 4)*.4, y - .61, RZ0 + .55 + (j//4)*.55), (.22, .02, .05), neon([CYAN, '#9BFF6A', MAGENTA][(i + j) % 3], 6), 0)
    box('Intake strip', (x + .9, y - .61, RZ0 + 1.3), (.05, .02, 2.4), neon(PORT_C[i], 8), 0)
    box('Intake screen', (x, y - .62, RZ0 + 2.25), (1.3, .02, .42), screen('Intake screen ' + str(i), '#031B22', '#0B5566', 2.0, 16), 0)
box('Scraper screen', (-5.6, IY1 - .06, RZ0 + 4.6), (7.0, .06, 3.2), screen('Scraper screen', '#031B22', '#0B5566', 2.0, 60), 0)
label('Scraper log', 'GET /posts?page=12   200\nGET /posts?page=13   200\nGET /jobs?city=leeds 200\nGET /jobs?city=york  429\nwait 30s', (-5.6, IY1 - .12, RZ0 + 4.6), .4, neon('#9FF6FF', 6), spacing=1.0)
if not LINE: nog(area('Scraper light', (-6.0, 15.0, RZ0 + 6.6), (0, 0, 0), 6.0, rgb('#9FE8FF'), 900, 'RECTANGLE', 9.0))

# ---- Pipelines: coloured pipes from the scrapers, through three tanks, on to the datasets
COLS = ['blue', 'red', 'yellow', 'green']
MY = [5.4, 6.0, 6.6, 7.2]                          # the floor manifold, front of the stations
for c, y in zip(COLS, MY):
    rod('Floor pipe ' + c, (-3.0, y, RZ0 + .42), (15.4, y, RZ0 + .42), .2, PC[c], 20)
    rod('Feed ' + c, (-3.0, y, RZ0 + .42), (-3.0, 11.2, RZ0 + .42), .16, PC[c], 16)            # from the intake racks
    ball('Elbow ' + c, (-3.0, y, RZ0 + .42), .2, PC[c], 16)
for x in range(-2, 16, 3):
    box('Pipe saddle', (x, 6.3, RZ0 + .12), (.3, 2.4, .24), STEEL, .005)
TANKS = [(3.0, 20.0), (7.2, 20.0), (11.4, 20.0)]
for i, (x, y) in enumerate(TANKS):
    cyl('Tank', (x, y, RZ0 + 3.0), 1.5, 6.0, STEEL, 40, None, .03)
    cyl('Tank cap', (x, y, RZ0 + 6.1), 1.25, .3, PANEL2, 40, None, .02)
    cyl('Tank band', (x, y, RZ0 + 1.0), 1.54, .14, PANEL2, 40)
    box('Tank window', (x, y - 1.44, RZ0 + 3.0), (.7, .2, 4.4), holo([CYAN, MAGENTA, AMBER][i], 3.0, .3, 30), 0)
    box('Tank window frame', (x, y - 1.38, RZ0 + 3.0), (.92, .12, 4.6), PANEL, .01)
    cyl('Tank gauge', (x + .85, y - 1.24, RZ0 + 4.8), .2, .06, neon(WHITE, 3), 20, (pi/2, 0, 0))
    box('Tank base', (x, y, RZ0 + .1), (3.4, 3.4, .2), PANEL2, .02)
    for k, c in enumerate(COLS):                   # each tank takes two of the four colours from the floor pipes
        if (i + k) % 2: continue
        px = x - .75 + k*.5
        rod('Tank feed ' + c, (px, MY[k], RZ0 + .42), (px, y - 1.6, RZ0 + .42), .13, PC[c], 14)
        rod('Tank feed ' + c, (px, y - 1.6, RZ0 + .42), (px, y - 1.6, RZ0 + 1.4), .13, PC[c], 14)
        ball('Elbow ' + c, (px, y - 1.6, RZ0 + .42), .13, PC[c], 12)
for k, c in enumerate(COLS):                       # pipes along the back wall, and two that rise to the block
    z = RZ0 + 6.9 - k*.55
    rod('Wall pipe ' + c, (IX0 + .3, IY1 - .5, z), (IX1 - .3, IY1 - .5, z), .2, PC[c], 20)
for x in range(int(IX0) + 2, int(IX1), 3):
    box('Pipe clamp', (x, IY1 - .3, RZ0 + 6.1), (.14, .5, 2.2), STEEL, .005)
for i, (x, y) in enumerate(TANKS):
    c = COLS[i % 4]
    rod('Tank riser ' + c, (x, y, RZ0 + 6.2), (x, y, RZ0 + 6.9 - (i % 4)*.55), .13, PC[c], 14)
    rod('Tank riser ' + c, (x, y, RZ0 + 6.9 - (i % 4)*.55), (x, IY1 - .5, RZ0 + 6.9 - (i % 4)*.55), .13, PC[c], 14)
for k, c in enumerate(COLS[:2]):
    x = 13.6 + k*.7
    rod('Riser ' + c, (x, IY1 - .5, RZ0 + 6.9 - k*.55), (x, IY1 - .5, SLAB), .2, PC[c], 20)
box('Pipeline desk', (7.2, 14.6, RZ0 + .55), (3.4, .8, 1.1), PANEL2, .02)
box('Pipeline screen', (7.2, 14.9, RZ0 + 1.75), (3.0, .08, 1.3), BLACK, .01)
box('Pipeline screen face', (7.2, 14.85, RZ0 + 1.75), (2.8, .02, 1.12), screen('Pipeline screen', '#1A0630', '#6B1E8C', 2.0, 40), 0)
label('Pipeline screen text', 'CLEAN  >  MERGE  >  CHECK', (7.2, 14.82, RZ0 + 1.75), .24, neon('#F4E8FF', 6))
if not LINE: nog(area('Pipeline light', (7.2, 18.0, RZ0 + 7.4), (0, 0, 0), 10.0, rgb('#FFF1DC'), 1300, 'RECTANGLE', 5.0))

# ---- Datasets: three walls of racks facing the room, light strips one colour per wall
DW = [(16.6, CYAN, 'D1', 3.0), (21.0, MAGENTA, 'D2', 3.4), (25.4, AMBER, 'D3', 3.8)]
DX_0, DX_1 = 15.8, 31.0
for y, c, nm, h in DW:
    n_ = int((DX_1 - DX_0)/.64)
    for k in range(n_):
        x = DX_0 + .32 + k*.64
        box('Rack', (x, y, RZ0 + h/2), (.6, 1.2, h), BLACK, .01)
        box('Rack strip', (x - .26, y - .61, RZ0 + h/2), (.05, .02, h - .3), neon(c, 9 if k % 4 else 16), 0)
        for j in range(3):
            if random.random() < .6:
                box('Rack LED', (x + .05, y - .61, RZ0 + .5 + random.uniform(0, h - .9)), (.22, .02, .04), neon(random.choice([WHITE, c, '#9BFF6A']), 6), 0)
    box('Rack top tray', ((DX_0 + DX_1)/2, y, RZ0 + h + .15), (DX_1 - DX_0, .5, .1), STEEL, .005)
    box('Zone sign', (DX_0 - .2, y - .7, RZ0 + h + .7), (1.7, .08, .9), BLACK, .01)
    label('Zone name', nm, (DX_0 - .2, y - .76, RZ0 + h + .7), .7, neon(c, 9))
    rod('Zone sign rod', (DX_0 - .2, y - .7, RZ0 + h + 1.15), (DX_0 - .2, y - .7, RZ1), .02, STEEL, 6)
    box('Aisle glow', ((DX_0 + DX_1)/2, y - 1.4, RZ0 + .01), (DX_1 - DX_0, .7, .01), neon(c, .7), 0)
    if not LINE: nog(area('Aisle light', ((DX_0 + DX_1)/2, y - 1.6, RZ0 + 4.0), (0, 0, 0), DX_1 - DX_0, rgb(c), 1100, 'RECTANGLE', 1.0))
for k in range(9):                                 # cable drops from the tray above into the racks
    x = DX_0 + 1 + k*1.7
    tube('Rack cable', [(x, DW[0][0], RZ0 + 3.2), (x + .2, DW[0][0] + 2.2, RZ0 + 5.6), (x, DW[2][0], RZ0 + 4.0)], .06, CAB[k % 2])
for c, y in zip(COLS, MY):                         # the floor pipes end in a header at the first rack wall
    rod('Header ' + c, (15.4, y, RZ0 + .42), (15.4, DW[0][0] - .8, RZ0 + .42), .2, PC[c], 20)
    ball('Elbow ' + c, (15.4, y, RZ0 + .42), .2, PC[c], 16)
box('Header box', (15.4, DW[0][0] - 1.4, RZ0 + 1.0), (1.4, 1.2, 2.0), PANEL2, .02)
box('Header lamp', (15.4, DW[0][0] - 2.01, RZ0 + 1.6), (.8, .02, .12), neon(CYAN, 8), 0)

# ---- the lift shaft comes down here (B2): a lattice tower from the room floor to the lifted block
LXa, LXb, LYa, LYb = LX0 + .1, LX1 - .1, LY0 + .1, LY1 - .1
for x, y in ((LXa, LYa), (LXb, LYa), (LXa, LYb), (LXb, LYb)):
    rod('Shaft post', (x, y, RZ0), (x, y, SLAB), .09, STEEL, 8)
z = RZ0; k = 0
while z < SLAB - .1:
    z1 = min(z + 1.6, SLAB)
    for (a, b) in (((LXa, LYa), (LXb, LYa)), ((LXa, LYb), (LXb, LYb)), ((LXa, LYa), (LXa, LYb)), ((LXb, LYa), (LXb, LYb))):
        rod('Shaft ring', (a[0], a[1], z1), (b[0], b[1], z1), .04, STEEL, 6)
        if k % 2 == 0: rod('Shaft brace', (a[0], a[1], z), (b[0], b[1], z1), .025, STEEL, 6)
        else: rod('Shaft brace', (b[0], b[1], z), (a[0], a[1], z1), .025, STEEL, 6)
    z = z1; k += 1
box('Lift car floor', ((LX0 + LX1)/2, (LY0 + LY1)/2, RZ0 + .15), (LX1 - LX0 - .4, LY1 - LY0 - .4, .3), PANEL2, .02)
box('Lift car glow', ((LX0 + LX1)/2, (LY0 + LY1)/2, RZ0 + .31), (LX1 - LX0 - .9, LY1 - LY0 - .9, .02), neon('#3BE6FF', 1.5), 0)
for x in (LX0 + .3, LX1 - .3):
    rod('Lift car rail', (x, LY0 + .3, RZ0 + 1.1), (x, LY1 - .3, RZ0 + 1.1), .04, PAINT_Y, 6)
box('Shaft B2 back', ((LX0 + LX1)/2, LY0 - .1, RZ0 + 4.2), (2.2, .1, 1.8), BLACK, .01)
label('Shaft B2', 'B2', ((LX0 + LX1)/2, LY0 - .17, RZ0 + 4.2), 1.4, neon(YELLOW, 10))
for z in (RZ1 - .2, (RZ1 + SLAB)/2):
    box('Shaft band', ((LX0 + LX1)/2, LYa - .05, z), (LX1 - LX0, .06, .12), neon(AMBER, 8), 0)

# ---- Toolkit: two workbenches with terminals, a robot arm and a tool wall
TX = 35.4
for by in (12.6, 18.6):
    box('Bench top', (TX, by, RZ0 + .95), (6.0, 1.4, .08), mat('#2E2A26', .1, .45), .01)
    for x in (TX - 2.8, TX + 2.8):
        for y in (by - .6, by + .6):
            box('Bench leg', (x, y, RZ0 + .47), (.08, .08, .94), STEEL, .005)
    box('Bench shelf', (TX, by + .3, RZ0 + .35), (5.8, .7, .05), STEEL, .005)
    for i, x in enumerate((TX - 1.9, TX + .2)):
        box('Terminal', (x, by + .45, RZ0 + 1.5), (1.4, .08, .9), BLACK, .01)
        box('Terminal screen', (x, by + .4, RZ0 + 1.52), (1.28, .02, .78), screen(f'Terminal {by} {i}', ['#04261A', '#0B1E3A'][i], ['#0E7A4E', '#1E5AA8'][i], 2.0, 30), 0)
        box('Terminal stand', (x, by + .55, RZ0 + 1.08), (.12, .12, .25), STEEL, .005)
        box('Keyboard', (x, by - .25, RZ0 + 1.0), (.8, .25, .03), PANEL2, .004)
    if not LINE: nog(area('Bench light', (TX, by - .2, RZ0 + 3.2), (0, 0, 0), 5.0, rgb('#FFE2B8'), 500, 'RECTANGLE', 1.6))
    lathe('Bench lamp', [(0, 0), (.4, .0), (.45, .08), (.08, .35), (0, .35)], (TX + 2.0, by - .1, RZ0 + 3.3), PANEL2, 24)
    box('Bench lamp glow', (TX + 2.0, by - .1, RZ0 + 3.29), (.6, .6, .02), neon('#FFE6C2', 6), 0)
    rod('Bench lamp wire', (TX + 2.0, by - .1, RZ0 + 3.65), (TX + 2.0, by - .1, RZ1), .015, STEEL)
label('Terminal text', 'import pandas as pd', (TX - 1.9, 12.6 + .38, RZ0 + 1.65), .1, neon('#B8FFD8', 6))
label('Terminal text', 'library(tidyverse)', (TX + .2, 12.6 + .38, RZ0 + 1.65), .1, neon('#CFE3FF', 6))
ax, ay, az = TX + 2.3, 12.4, RZ0 + .99                # a small robot arm on the front bench
cyl('Arm base', (ax, ay, az + .08), .28, .16, PANEL2, 24)
rod('Arm link', (ax, ay, az + .16), (ax - .3, ay - .1, az + 1.0), .07, PAINT_Y, 12)
rod('Arm link', (ax - .3, ay - .1, az + 1.0), (ax - .9, ay - .2, az + .7), .06, PAINT_Y, 12)
ball('Arm joint', (ax - .3, ay - .1, az + 1.0), .1, PANEL2, 12)
box('Arm grip', (ax - .95, ay - .2, az + .6), (.14, .2, .16), STEEL, .005)
box('Tool wall', (IX1 - .06, 15.6, RZ0 + 3.0), (.1, 10.0, 3.2), mat('#1E2228', .2, .6), .01)
for k in range(24):
    y = 11.2 + (k % 12)*.8; z = RZ0 + 2.0 + (k//12)*1.5
    shape = k % 3
    if shape == 0: box('Tool', (IX1 - .14, y, z), (.04, .12, .8), STEEL, .005)
    elif shape == 1: cyl('Tool', (IX1 - .14, y, z), .22, .04, STEEL, 16, (0, pi/2, 0))
    else: box('Tool', (IX1 - .14, y, z), (.04, .5, .12), PAINT_Y, .005)
cyl('Stool', (TX - 1.0, 11.4, RZ0 + .35), .2, .7, STEEL, 12); cyl('Stool', (TX + 1.0, 17.4, RZ0 + .35), .2, .7, STEEL, 12)
box('Parts cart', (TX - 3.8, 15.6, RZ0 + .55), (1.0, .7, 1.1), PANEL2, .02)
for k in range(3): box('Parts bin', (TX - 3.8, 15.22, RZ0 + .3 + k*.33), (.8, .04, .25), neon([CYAN, MAGENTA, AMBER][k], 2), 0)

# ---- catwalk along the top of the back wall, with lights pointing down
box('Catwalk', ((IX0 + IX1)/2, IY1 - .7, RZ1 - .9), (IX1 - IX0, 1.4, .08), STEEL, .005)
rod('Catwalk rail', (IX0, IY1 - 1.4, RZ1 + .1), (IX1, IY1 - 1.4, RZ1 + .1), .03, STEEL, 6)
for k in range(int((IX1 - IX0)/2)):
    rod('Catwalk post', (IX0 + .5 + k*2, IY1 - 1.4, RZ1 - .9), (IX0 + .5 + k*2, IY1 - 1.4, RZ1 + .1), .02, STEEL, 6)
for k in range(8):
    box('Catwalk light', (IX0 + 3 + k*6.2, IY1 - 1.45, RZ1 - .98), (1.6, .1, .04), neon('#E8F2FF', 8), 0)

# ---- things on the open floor: crates on a pallet truck, cable reels
for k, (cx_, cy_) in enumerate(((-1.2, 1.2), (-0.1, 1.2), (-0.65, 1.2))):
    box('Crate', (cx_, cy_, RZ0 + .35 + (k == 2)*.7), (1.0, .9, .7), mat('#2A2F36', .2, .55), .02)
box('Pallet truck', (-.65, 1.2, RZ0 + .1), (2.4, 1.1, .12), PAINT_Y, .01)
rod('Pallet handle', (-1.9, 1.2, RZ0 + .1), (-2.5, 1.2, RZ0 + 1.1), .04, BLACK, 8)
for cx_ in (30.4, 32.0):
    cyl('Reel', (cx_, 1.6, RZ0 + .6), .6, .5, PANEL2, 24, (pi/2, 0, 0), .01)
    cyl('Reel core', (cx_, 1.6, RZ0 + .6), .32, .52, CAB[0], 24, (pi/2, 0, 0))
# ---- people at work
for (x, y, r, g) in ((-6.0, 9.6, pi + .2, CYAN), (-2.0, 13.6, 2.4, None), (5.4, 13.4, pi - .3, None), (9.6, 16.2, .4, MAGENTA),
                     (19.4, 14.2, pi + .1, None), (27.8, 14.6, -1.6, CYAN), (30.0, 19.4, 1.6, None), (34.4, 11.2, pi, None), (36.4, 17.3, pi, AMBER),
                     (13.0, 3.6, 2.8, None), (24.0, 2.4, -.6, MAGENTA), (1.0, 2.8, .5, None), (-8.0, 3.0, 1.2, None)):
    figure(x, y, r, random.choice(COATS), random.uniform(1.66, 1.84), None, g, z=RZ0)

# ---- anchors for the machine-room interface
ANCH['scrapers'] = (-6.1, 12.0, RZ0 + 3.2)
ANCH['pipelines'] = (7.2, 20.0, RZ0 + 6.6)
ANCH['datasets'] = (28.6, DW[0][0], RZ0 + 3.4)
ANCH['toolkit'] = (TX, 18.6, RZ0 + 2.6)
