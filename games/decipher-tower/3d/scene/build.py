# Decipher Tower 3D, floor 1 ("the Hall of First Words") as a Blender diorama -> 3d/build/floor1.glb
# Run (from anywhere; Blender 4.5):
#   blender -b --factory-startup --python-exit-code 1 \
#       -P scene/build.py -- [preview|export|all] [fast] [only=default,portal,...]
#   export  : build + write build/floor1.glb (CONTRACT.md settings)
#   preview : build + toon stills in shots/scene-*.png (no GLB)
#   all     : both (GLB is written before the preview look is applied)
# Coordinates: Blender, metres, Z up. "s" = distance from the tower centre along the default camera axis
# (towards the camera), "t" = sideways (screen right). D(s, t, z) converts to world x, y, z.
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
exec(compile((HERE / 'lib.py').read_text(), str(HERE / 'lib.py'), 'exec'))
exec(compile((HERE / 'toon.py').read_text(), str(HERE / 'toon.py'), 'exec'))
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = ARGS[0] if ARGS and ARGS[0] in ('preview', 'export', 'all') else 'all'
FAST = 'fast' in ARGS
ONLY = None
for a in ARGS:
    if a.startswith('only='): ONLY = set(a[5:].split(','))
SHOTS = HERE.parent / 'shots'

# ============================================================ layout
R2 = sqrt(2.0)
ZB = -44.0                         # bottom of every substructure (deep in the cloud sea)
ZE, ZF, ZP = 0.0, 1.6, 4.8         # entry terrace, forecourt, portal terrace
TW, TCH = 11.0, 15.0               # tower half width; chamfer plane x + y = -TCH
S_T = TCH / R2                     # portal face (s)
XP, S_V = TW + 3.5, S_T + 3.5      # P band outer edge (arms at x/y = -XP; chamfer "V wall" at s = S_V)
XF, S_F = 22.5, 28.4               # F band outer edge
XE, S_E = 27.5, 35.5               # E band outer edge (prow)
YEND = 3.0                         # arm ends: left arm at y = YEND, right arm at x = YEND
RISE = 0.2
G_GRAND, N_GRAND, HW_GRAND = 0.34, 16, 2.8     # grand stair F -> P (tread, risers, clear half width)
G_ENTRY, N_ENTRY, HW_ENTRY = 0.34, 8, 2.6      # entry stair E -> F
G_IN, N_IN = 0.30, 8                            # stair inside the portal (WalkLocked)
CHEEK = 0.45
S_DAIS, R_DAIS_TOP, R_DAIS = 23.6, 2.3, 2.6
Z_T1 = 14.4                        # top of the floor-1 tower block (= floor-2 terrace)
SUN = Vector((-.35, .25, .90))

def D(s, t, z=0.0): return Vector(((t - s) / R2, -(s + t) / R2, z))
def ST(x, y): return (-(x + y) / R2, (x - y) / R2)
OUT = Vector((-1, -1, 0)).normalized(); IN = -OUT; RIGHT = Vector((1, -1, 0)).normalized()
ROT45 = -pi / 4                    # box rotation: local X -> +t (RIGHT), local Y -> IN (into the tower)
XA, YA, ZA = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

def dbox(name, s, t, z, size, c, **kw):
    """Box in the diagonal frame: size = (along t, along s, height), centred at D(s, t, z)."""
    return box(name, D(s, t, z), size, c, rot=ROT45, **kw)

# ============================================================ walk regions and obstacles (filled while modelling)
REGIONS = []     # dict(name, test(x,y)->bool, z(x,y)->float, planar, locked, bbox)
OBST = []        # dict(test(x,y)->bool, bbox)

def poly_test(poly):
    P = list(poly)
    def f(x, y):
        inside = False; j = len(P) - 1
        for i in range(len(P)):
            xi, yi = P[i]; xj, yj = P[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: inside = not inside
            j = i
        return inside
    return f
def bbox_of(pts, pad=0.0):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
def st_rect_pts(s0, s1, t0, t1):
    return [tuple(D(s0, t0))[:2], tuple(D(s0, t1))[:2], tuple(D(s1, t1))[:2], tuple(D(s1, t0))[:2]]
def st_rect_test(s0, s1, t0, t1):
    def f(x, y):
        s, t = ST(x, y); return s0 <= s <= s1 and t0 <= t <= t1
    return f

def region(name, poly=None, z=0.0, test=None, bbox=None, zfn=None, planar=True, locked=False):
    REGIONS.append(dict(name=name, test=test or poly_test(poly), bbox=bbox or bbox_of(poly),
                        z=zfn or (lambda x, y, z=z: z), planar=planar, locked=locked))

def obstacle_poly(pts, pad=0.0):
    OBST.append(dict(test=poly_test(pts), bbox=bbox_of(pts, pad)))
def obstacle_rect(center, du, dv, ang=0.0, pad=0.0):
    """Rectangle footprint du (along angle ang) x dv, centred at center (x, y)."""
    c = Vector((center[0], center[1], 0)); u = Vector((cos(ang), sin(ang), 0)); v = Vector((-sin(ang), cos(ang), 0))
    a, b = du / 2 + pad, dv / 2 + pad
    obstacle_poly([tuple(c - u * a - v * b)[:2], tuple(c + u * a - v * b)[:2], tuple(c + u * a + v * b)[:2], tuple(c - u * a + v * b)[:2]])
def obstacle_circle(center, r):
    cx, cy = center[0], center[1]
    OBST.append(dict(test=lambda x, y: (x - cx) ** 2 + (y - cy) ** 2 <= r * r, bbox=(cx - r, cy - r, cx + r, cy + r)))

# ============================================================ outlines, edges
def band_outline(xo, so, yend=YEND):
    c = so * R2 - xo
    return [(-xo, yend), (-xo, -c), (-c, -xo), (yend, -xo), (yend, -TW), (-(TCH - TW), -TW), (-TW, -(TCH - TW)), (-TW, yend)]

def band_front(xo, so, yend=YEND):
    """Outer polyline of a band: left arm back -> front chamfer -> right arm back (CCW, outside on the right)."""
    c = so * R2 - xo
    return [(-xo, yend), (-xo, -c), (-c, -xo), (yend, -xo)]

def seg_normal_out(p, q):
    d = Vector((q[0] - p[0], q[1] - p[1], 0)).normalized()
    return Vector((d.y, -d.x, 0))

def offset_polyline(pts, dist):
    """Offset a polyline to its right (outside for band_front) with mitred corners."""
    ns = [seg_normal_out(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    res = []
    for i, p in enumerate(pts):
        if i == 0: n = ns[0]
        elif i == len(pts) - 1: n = ns[-1]
        else:
            a, b = ns[i - 1], ns[i]; n = (a + b) / (1 + a.dot(b))
        res.append((p[0] + n.x * dist, p[1] + n.y * dist))
    return res

def cornice(name, pts, z_top, depth, h, c, inset=0.0):
    """A band running along a polyline, projecting `depth` outward, top at z_top."""
    inner = offset_polyline(pts, -inset) if inset else list(pts)
    outer = offset_polyline(pts, depth)
    return prism(name, inner + outer[::-1], z_top - h, z_top, c)

# ============================================================ balustrades
BAL_W = 0.34
OBST_ON = [True]
def balustrade(p0, p1, z, gaps=(), c='Stone', post_every=2.2, end_posts=True, name='Balustrade'):
    """Balustrade with its outer face flush with segment p0->p1 (outside on the right of p0->p1).
    gaps: (u0, u1) intervals along the segment (m from p0) that stay open."""
    a = Vector((p0[0], p0[1], z)); b = Vector((p1[0], p1[1], z)); dv = b - a; Lt = dv.length; u = dv / Lt
    inward = -seg_normal_out(p0, p1)
    ivs = [(0.0, Lt)]
    for g0, g1 in gaps:
        nv = []
        for x0, x1 in ivs:
            if g1 <= x0 or g0 >= x1: nv.append((x0, x1)); continue
            if g0 > x0: nv.append((x0, g0))
            if g1 < x1: nv.append((g1, x1))
        ivs = nv
    ang = atan2(u.y, u.x); off = inward * (BAL_W / 2)
    for u0, u1 in ivs:
        L = u1 - u0
        if L < .35: continue
        mid = a + u * ((u0 + u1) / 2) + off
        box(name, mid + Vector((0, 0, .07)), (L, BAL_W, .14), c, rot=ang, drop_bottom=True)
        box(name, mid + Vector((0, 0, 1.0)), (L, BAL_W - .04, .12), c, rot=ang)
        npost = max(1, ceil((L - .26) / post_every))
        pos = [u0 + .13 + (L - .26) * k / npost for k in range(npost + 1)]
        for k, pu in enumerate(pos):
            if not end_posts and k in (0, npost): continue
            box(name, a + u * pu + off + Vector((0, 0, .53)), (.24, .24, .94), c, rot=ang, drop_bottom=True)
        for k in range(npost):
            b0, b1 = pos[k] + .12, pos[k + 1] - .12; nb = max(1, int((b1 - b0) / .55))     # sparse: reads clean at 1-1.5 px ink
            for m in range(nb):
                pu = b0 + (b1 - b0) * (m + .5) / nb
                box(name, a + u * pu + off + Vector((0, 0, .53)), (.12, .12, .78), c, rot=ang, drop_bottom=True)
        if OBST_ON[0]: obstacle_rect(tuple(mid)[:2], L, BAL_W + .06, ang)

# ============================================================ stairs (diagonal, rising towards the tower)
def stair(name, s_top, n, g, hw, z_low, c='Stone', cheek_c='Stone', parapet=.95, newel=True, walk=True, locked=False):
    """Stair on the axis whose last riser is at s_top (the upper terrace edge); first riser at s_top+(n-1)g.
    Treads: z_low + (k+1)*RISE. Cheek walls with sloped parapets on both sides."""
    s_foot = s_top + (n - 1) * g
    for k in range(n - 1):
        sf = s_foot - k * g          # riser k position
        h = (k + 1) * RISE
        dbox(name, sf - g / 2, 0, z_low + h / 2, (2 * hw, g, h), c)
    z_high = z_low + n * RISE
    for side in (-1, 1):
        tc = side * (hw + CHEEK / 2)
        # sloped cheek: polygon in (u = distance from the foot towards the tower, z)
        L = (n - 1) * g + .35
        pts = [(0, z_low), (L, z_low), (L, z_high + parapet), (.0, z_low + RISE + parapet)]
        o = D(s_foot + .35, tc - CHEEK / 2) + Vector((0, 0, 0))
        vprism(name + ' cheek', pts, o, IN, RIGHT, CHEEK, cheek_c)
        if newel:
            dbox(name + ' newel', s_foot + .1, tc, z_low + (RISE + parapet + .35) / 2, (CHEEK + .2, .7, RISE + parapet + .35), cheek_c)
            dbox(name + ' newel cap', s_foot + .1, tc, z_low + RISE + parapet + .35 + .08, (CHEEK + .34, .84, .16), 'StoneMid')
        pts_o = st_rect_pts(s_top - .05, s_foot + .45, tc - CHEEK / 2, tc + CHEEK / 2)
        obstacle_poly(pts_o, 0.03)
    if walk:
        slope = RISE / g
        zf = (lambda x, y, s_foot=s_foot, z_low=z_low, z_high=z_high, g=g, slope=slope:
              min(z_high, max(z_low, z_low + ((s_foot - ST(x, y)[0]) + g) * slope)))
        s1 = s_foot + g
        region(name + ' ramp', test=st_rect_test(s_top, s1, -hw, hw), bbox=bbox_of(st_rect_pts(s_top, s1, -hw, hw)),
               zfn=zf, planar=True, locked=locked)
    return s_foot

# ============================================================ tablets, faces
TABLETS = {}
def wall_tablet(key, center, out_n, right):
    """Tablet set on a wall: center = point on the wall surface at the face centre height."""
    par = empty(key, tuple(center))
    out_n = Vector(out_n).normalized(); r = Vector(right).normalized(); ang = atan2(r.y, r.x)
    c = Vector(center)
    fr = box(key + ' frame', c + out_n * .07, (2.5, .14, 1.5), 'Lavender', rot=ang)     # fix 12-16: was Trim (read dull taupe in close-ups)
    cap = box(key + ' cap', c + out_n * .12 + Vector((0, 0, .84)), (2.8, .24, .16), 'StoneMid', rot=ang)
    led = box(key + ' ledge', c + out_n * .14 + Vector((0, 0, -.84)), (2.7, .28, .14), 'StoneMid', rot=ang)
    for o in (fr, cap, led):
        o.parent = par; o.location = o.location - par.location; KIND[o.name] = 'tablet:' + key
    face = quad_face(key + '_Face', c + out_n * (.14 + .004), r, 2.0, 1.0, 'Face', parent=par)
    obstacle_rect(tuple(c + out_n * .12)[:2], 2.8, .3, ang)
    TABLETS[key] = dict(center=c, out=out_n, right=r)
    return par

# ============================================================ BUILD
group('Main', 'decor')
SPOT = {}

# ---------------- terraces (blocks dropping into the cloud sea)
group('Main', 'floor')
outE, outF, outP = band_outline(XE, S_E), band_outline(XF, S_F), band_outline(XP, S_V)
prism('Terrace_E', outE, ZB, ZE, 'Stone')
prism('Terrace_F', outF, ZE - .6, ZF, 'Stone')
prism('Terrace_P', outP, ZF - .6, ZP, 'Stone')
group('Main', 'decor')
region('E', outE, ZE); region('F', outF, ZF); region('P', outP, ZP)

# paving: a lavender runner along the axis on F and E, a ring around the dais
dc = D(S_DAIS, 0)
for s0, s1, z in [(S_DAIS + R_DAIS + .6, S_F - .3, ZF), (S_F + N_ENTRY * G_ENTRY + .25, S_E - 1.2, ZE)]:
    dbox('Runner', (s0 + s1) / 2, 0, z + .006, (3.0, s1 - s0, .012), 'StoneMid')
    for sd in (-1, 1):
        dbox('Runner edge', (s0 + s1) / 2, sd * 1.62, z + .008, (.22, s1 - s0, .016), 'Lavender')

# cornices (shadow lines under every edge) and the E substructure fins
cornice('Cornice E', band_front(XE, S_E), ZE - .22, .38, .38, 'StoneMid')
cornice('Cornice F', band_front(XF, S_F), ZF - .18, .30, .30, 'StoneMid')
cornice('Cornice P', band_front(XP, S_V), ZP - .16, .32, .34, 'StoneMid')
cornice('Base course V', band_front(XP, S_V), ZF + .35, .16, .35, 'StoneMid')
fE = band_front(XE, S_E)
for (p, q) in zip(fE[:-1], fE[1:]):
    a = Vector((*p, 0)); b = Vector((*q, 0)); L = (b - a).length; u = (b - a) / L; n = seg_normal_out(p, q)
    k = max(1, round(L / 4.6))
    for i in range(1, k):
        c = a + u * (L * i / k) + n * .45
        box('Sub fin', (c.x, c.y, (ZB + ZE - .9) / 2), (1.3, .9, ZE - .9 - ZB), 'Stone', rot=atan2(u.y, u.x))

for c0 in (fE[1], fE[2]):
    box('Sub pier', (c0[0], c0[1], (ZB + ZE - .9) / 2), (1.8, 1.8, ZE - .9 - ZB), 'Stone')
# balustrades on every outer edge
def band_balustrades(xo, so, z, chamfer_gap=None):
    pts = band_front(xo, so)
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        gaps = ()
        if i == 1 and chamfer_gap:      # chamfer: gap centred on the axis
            L = (Vector(q) - Vector(p)).length; gaps = [(L / 2 - chamfer_gap, L / 2 + chamfer_gap)]
        balustrade(p, q, z, gaps)
band_balustrades(XE, S_E, ZE)
band_balustrades(XF, S_F, ZF, chamfer_gap=HW_ENTRY + CHEEK)
band_balustrades(XP, S_V, ZP, chamfer_gap=HW_GRAND + CHEEK)
# arm ends (each band's own strip)
for x0, x1, z in [(XE, XF, ZE), (XF, XP, ZF), (XP, TW, ZP)]:
    balustrade((-x1, YEND), (-x0, YEND), z)          # left arm end, outside = +y
    balustrade((YEND, -x0), (YEND, -x1), z)          # right arm end, outside = +x

# ---------------- stairs
s_foot_grand = stair('Grand stair', S_V, N_GRAND, G_GRAND, HW_GRAND, ZF)
s_foot_entry = stair('Entry stair', S_F, N_ENTRY, G_ENTRY, HW_ENTRY, ZE)

# ---------------- tower, floor-1 block
group('Main', 'decor')
def tower_poly(hw, ch, notch=None):
    a = ch - hw
    if not notch:
        return [(-a, -hw), (hw, -hw), (hw, hw), (-hw, hw), (-hw, -a)]
    s_face, depth, nh = notch
    return [(-a, -hw), (hw, -hw), (hw, hw), (-hw, hw), (-hw, -a),
            tuple(D(s_face, -nh))[:2], tuple(D(s_face - depth, -nh))[:2], tuple(D(s_face - depth, nh))[:2], tuple(D(s_face, nh))[:2]]
Z_ARCH, R_ARCH, HW_DOOR, HW_PASS, PASS_D = ZP + 3.7, 1.8, 1.8, 2.2, 9.0
Z_PASS_TOP = Z_ARCH + R_ARCH
prism('Tower base', tower_poly(TW, TCH), ZB, ZP, 'Stone')
prism('Tower portal storey', tower_poly(TW, TCH, (S_T, PASS_D, HW_PASS)), ZP, Z_PASS_TOP, 'Stone')
prism('Tower upper', tower_poly(TW, TCH), Z_PASS_TOP, Z_T1, 'Stone')
cornice('Tower cornice', [(-TW, TW), (-TW, -(TCH - TW)), (-(TCH - TW), -TW), (TW, -TW)], Z_T1, .55, .7, 'Stone')
cornice('Tower band', [(-TW, TW), (-TW, -(TCH - TW)), (-(TCH - TW), -TW), (TW, -TW)], Z_T1 - 1.05, .2, .22, 'StoneMid')
# deep canopy over the portal bay. The chamfer face is almost edge-on to the sun (N.L ~ .07), so every small
# ledge striped it with long diagonal cast shadows; a .95 m canopy puts the whole bay evenly into the lavender band.
CAN_P = 1.15
dbox('Portal canopy', S_T + CAN_P / 2, 0, Z_T1 - .375, ((2 * TW - TCH) * R2, CAN_P, .81), 'Stone')
# fins (deep vertical buttresses) on both camera-facing faces
FIN_D, FIN_W = 1.0, 1.0
for k in (0.0, 4.0, 8.0):
    box('Tower fin', (-TW - FIN_D / 2, k, (ZB + Z_T1 + .5) / 2), (FIN_D, FIN_W, Z_T1 + .5 - ZB), 'Stone')
    box('Tower fin', (k, -TW - FIN_D / 2, (ZB + Z_T1 + .5) / 2), (FIN_W, FIN_D, Z_T1 + .5 - ZB), 'Stone')
    for fx, fy in ((-TW - FIN_D / 2, k), (k, -TW - FIN_D / 2)):
        box('Tower fin cap', (fx, fy, Z_T1 + .5 + .15), (FIN_W + .2, FIN_D + .2, .3), 'StoneMid')
        if fx < -TW and -XP < fx and fy < YEND: obstacle_rect((fx, fy), FIN_D + .02, FIN_W + .02)
        if fy < -TW and -XP < fy and fx < YEND: obstacle_rect((fx, fy), FIN_W + .02, FIN_D + .02)
# back corners
for cx, cy in ((-TW, TW), (TW, -TW)):
    box('Tower corner', (cx, cy, (ZB + Z_T1 + .5) / 2), (2.0, 2.0, Z_T1 + .5 - ZB), 'Stone')
# portal pylons at the chamfer corners, with small pointed roofs
for cx, cy in ((-TW, -(TCH - TW)), (-(TCH - TW), -TW)):
    box('Pylon', (cx, cy, (ZB + Z_T1 + 3.0) / 2), (2.2, 2.2, Z_T1 + 3.0 - ZB), 'Stone')
    box('Pylon band', (cx, cy, Z_T1 + 3.0 - .2), (2.5, 2.5, .4), 'StoneMid')
    cone('Pylon roof', (cx, cy, Z_T1 + 3.0 + 1.3), 1.75, 0, 2.6, 'Terracotta', n=4, rot=(0, 0, pi / 4), smooth=False)
    obstacle_rect((cx, cy), 2.25, 2.25)
# tall slit windows between the fins (above the portal terrace)
def slit(name, base, right, out_n, w=.8, z0=8.4, z1=12.4, c='Umber'):
    pts = [(-w / 2, z0), (w / 2, z0), (w / 2, z1 - w / 2)] + arc(0, z1 - w / 2, w / 2, 0, pi, 8)[1:-1] + [(-w / 2, z1 - w / 2)]
    vprism(name, pts, Vector(base) + Vector(out_n) * .04, right, -Vector(out_n), .06, c)
    box(name + ' sill', Vector(base) + Vector(out_n) * .12 + Vector((0, 0, z0 - .08)), (w + .4, .24, .16), 'StoneMid', rot=atan2(right[1], right[0]))
for k in (-1.75, 6.0, 9.6):
    slit('Window', (-TW, k, 0), (0, -1, 0), (-1, 0, 0))
    slit('Window', (k, -TW, 0), (1, 0, 0), (0, -1, 0))
for k in (2.0,):  # lower small windows in the bay that carries the banner
    pass

# ---------------- portal (Door) on the chamfer face
group('Main', 'door')
door = empty('Door', tuple(D(S_T, 0, ZP)))
frame_pts_outer = [(-2.55, ZP), (-2.55, Z_ARCH)] + arc(0, Z_ARCH, 2.55, pi, 0, 16)[1:-1] + [(2.55, Z_ARCH), (2.55, ZP)]
frame_pts_inner = [(HW_DOOR, ZP), (HW_DOOR, Z_ARCH)] + arc(0, Z_ARCH, R_ARCH, 0, pi, 16)[1:-1] + [(-HW_DOOR, Z_ARCH), (-HW_DOOR, ZP)]
fr = vprism('Door frame', frame_pts_outer + frame_pts_inner, D(S_T + .3, 0), RIGHT, IN, .3, 'StoneMid')   # fix 12-16: was Trim
# reveal (the tower wall's thickness at the opening, down to the door plane)
spandrel = [(-HW_PASS, ZP), (-HW_PASS, Z_PASS_TOP), (HW_PASS, Z_PASS_TOP), (HW_PASS, ZP), (HW_DOOR, ZP), (HW_DOOR, Z_ARCH)] + \
           arc(0, Z_ARCH, R_ARCH, 0, pi, 16)[1:-1] + [(-HW_DOOR, Z_ARCH), (-HW_DOOR, ZP)]
rv = vprism('Door reveal', spandrel, D(S_T, 0), RIGHT, IN, .55, 'StoneMid')
panel_pts = [(-2.75, ZP), (-2.75, Z_ARCH + 2.75), (2.75, Z_ARCH + 2.75), (2.75, ZP), (2.2, ZP), (2.2, Z_ARCH)] + \
            arc(0, Z_ARCH, 2.2, 0, pi, 16)[1:-1] + [(-2.2, Z_ARCH), (-2.2, ZP)]
pn = vprism('Door panel', panel_pts, D(S_T + .12, 0), RIGHT, IN, .12, 'StoneMid')    # covers the passage notch corners
ks = dbox('Door keystone', S_T + .36, 0, Z_ARCH + 2.55 - .05, (.7, .3, .9), 'StoneMid')
sun_disc = cyl('Door sun', D(S_T + .55, 0, Z_ARCH + 2.55 - .05), .36, .08, 'Saffron', n=20, rot=(pi / 2, 0, -pi / 4))
th = dbox('Door threshold', S_T + .25, 0, ZP + .008, (5.3, .5, .016), 'Trim')     # flush inlay: Walk stays on the floor
plq_fr = dbox('Door plaque frame', S_T + .12, 0, ZP + 7.55, (2.5, .24, 1.5), 'StoneMid')
plq_cap = dbox('Door plaque cap', S_T + .18, 0, ZP + 7.55 + .83, (2.9, .36, .16), 'StoneMid')
for o in (fr, rv, pn, ks, sun_disc, th, plq_fr, plq_cap):
    o.parent = door; o.location = o.location - door.location; KIND[o.name] = 'door'
quad_face('Door_Plaque', D(S_T + .24 + .004, 0, ZP + 7.55), RIGHT, 2.0, 1.0, 'Face', parent=door)
S_DOOR = S_T - .55 - .07            # door plane (leaf centre line), just behind the reveal
leaf_pts = lambda: [(0, 0), (HW_DOOR, 0), (HW_DOOR, Z_ARCH - ZP + R_ARCH)] + \
    [(HW_DOOR + R_ARCH * cos(a), Z_ARCH - ZP + R_ARCH * sin(a)) for a in [pi / 2 + (pi / 2) * i / 8 for i in range(1, 8)]] + [(HW_DOOR - R_ARCH, Z_ARCH - ZP)]
for nm, sd in (('Door_L', -1), ('Door_R', 1)):
    hinge = D(S_DOOR, sd * HW_DOOR, ZP)
    toward_c = RIGHT * (-sd)                    # from the hinge towards the door centre
    pts = leaf_pts()
    pts = [(u * (1 if sd < 0 else 1), z) for u, z in pts]
    # build in world orientation relative to the hinge (object has no rotation)
    leaf = vprism(nm, pts, Vector((0, 0, 0)) + OUT * .06, toward_c, IN, .12, 'TealLight')   # fix 12-16: Teal read near-black in the shade band
    leaf.location = hinge
    parts = []
    for zz in (.75, 2.6):
        b = box(nm + ' band', hinge + toward_c * (HW_DOOR / 2) + OUT * .075 + Vector((0, 0, zz)), (HW_DOOR - .2, .05, .12), 'Ink', rot=atan2(toward_c.y, toward_c.x)); parts.append(b)
    ring_ = cyl(nm + ' ring', hinge + toward_c * (HW_DOOR - .32) + OUT * .1 + Vector((0, 0, 1.55)), .12, .06, 'Saffron', n=12, rot=(pi / 2, 0, -pi / 4)); parts.append(ring_)
    for p_ in parts: KIND[p_.name] = 'leafpart:' + nm
    leaf.parent = door; leaf.location = hinge - door.location; KIND[leaf.name] = 'leaf'
SPOT['Spot_Door'] = D(S_T + 1.6, 0, ZP)
obstacle_poly(st_rect_pts(S_T - .6, S_T + .42, 1.75, 2.7)); obstacle_poly(st_rect_pts(S_T - .6, S_T + .42, -2.7, -1.75))

# passage inside the portal (seen when the door opens) + WalkLocked
group('Main', 'decor')
s_in = S_T - 5.0
for k in range(N_IN - 1):
    h = (k + 1) * RISE
    dbox('Inner stair', s_in - k * G_IN - G_IN / 2, 0, ZP + h / 2, (2 * HW_PASS, G_IN, h), 'StoneMid')
s_last = s_in - (N_IN - 1) * G_IN
dbox('Inner landing', (s_last + S_T - PASS_D) / 2, 0, ZP + N_IN * RISE / 2, (2 * HW_PASS, s_last - (S_T - PASS_D), N_IN * RISE), 'StoneMid')
dbox('Inner door', S_T - PASS_D + .03, 0, ZP + N_IN * RISE + 1.6, (2.0, .06, 3.2), 'Umber')
region('Threshold', test=st_rect_test(S_T - .62, S_T + .02, -HW_DOOR + .05, HW_DOOR - .05),
       bbox=bbox_of(st_rect_pts(S_T - .62, S_T + .02, -HW_DOOR, HW_DOOR)), z=ZP, locked=True)
region('Passage', test=st_rect_test(s_in + G_IN, S_T - .62, -HW_PASS, HW_PASS),
       bbox=bbox_of(st_rect_pts(s_in + G_IN, S_T - .62, -HW_PASS, HW_PASS)), z=ZP, locked=True)
region('Inner stair ramp', test=st_rect_test(s_last, s_in + G_IN, -HW_PASS, HW_PASS),
       bbox=bbox_of(st_rect_pts(s_last, s_in + G_IN, -HW_PASS, HW_PASS)),
       zfn=lambda x, y: min(ZP + N_IN * RISE, max(ZP, ZP + ((s_in - ST(x, y)[0]) + G_IN) * RISE / G_IN)), locked=True)
region('Inner landing', test=st_rect_test(S_T - PASS_D + .2, s_last, -HW_PASS, HW_PASS),
       bbox=bbox_of(st_rect_pts(S_T - PASS_D + .2, s_last, -HW_PASS, HW_PASS)), z=ZP + N_IN * RISE, locked=True)
EXIT = D(S_T - 4.0, 0, ZP)

# ---------------- dais + speaking stone
group('Main', 'floor')
cyl('Dais', (dc.x, dc.y, ZF + .1), R_DAIS, .2, 'StoneMid', n=40)
cyl('Dais top', (dc.x, dc.y, ZF + .3), R_DAIS_TOP, .2, 'Stone', n=40)
group('Main', 'decor')
cyl('Dais inlay', (dc.x, dc.y, ZF + .405), R_DAIS_TOP - .35, .01, 'Lavender', n=40)
cyl('Dais inlay in', (dc.x, dc.y, ZF + .41), R_DAIS_TOP - .55, .012, 'Stone', n=40)
region('Dais ring', test=lambda x, y: (x - dc.x) ** 2 + (y - dc.y) ** 2 <= 2.9 ** 2,
       bbox=(dc.x - 2.9, dc.y - 2.9, dc.x + 2.9, dc.y + 2.9), planar=False,
       zfn=lambda x, y: ZF + min(.4, max(0, (2.9 - hypot(x - dc.x, y - dc.y)) * (RISE / .3))))
region('Dais top', test=lambda x, y: (x - dc.x) ** 2 + (y - dc.y) ** 2 <= R_DAIS_TOP ** 2,
       bbox=(dc.x - R_DAIS_TOP, dc.y - R_DAIS_TOP, dc.x + R_DAIS_TOP, dc.y + R_DAIS_TOP), z=ZF + .4)
group('Main', 'stone')
Z_DT = ZF + .4
stone = empty('Stone', tuple(D(S_DAIS, 0, Z_DT)))
st_parts = [dbox('Stone plinth', S_DAIS, 0, Z_DT + .15, (4.3, 1.1, .3), 'StoneMid'),
            dbox('Stone body', S_DAIS, 0, Z_DT + .3 + 1.35, (3.9, .7, 2.7), 'StoneShade'),
            dbox('Stone cap', S_DAIS, 0, Z_DT + 3.0 + .11, (4.2, .95, .22), 'StoneMid'),
            dbox('Stone crest', S_DAIS, 0, Z_DT + 3.22 + .2, (1.2, .5, .4), 'StoneShade')]
st_parts.append(cyl('Stone gem', D(S_DAIS + .27, 0, Z_DT + 3.22 + .2), .16, .06, 'Saffron', n=12, rot=(pi / 2, 0, -pi / 4)))
for o in st_parts: o.parent = stone; o.location = o.location - stone.location; KIND[o.name] = 'stone'
quad_face('Stone_Face', D(S_DAIS + .35 + .004, 0, Z_DT + .3 + 1.35), RIGHT, 3.2, 1.6, 'Face', parent=stone)
obstacle_poly(st_rect_pts(S_DAIS - .58, S_DAIS + .58, -2.2, 2.2))
SPOT['Spot_Stone'] = D(S_DAIS + .35 + 1.6, 0, Z_DT)

# ---------------- tablets on the V wall (P's retaining wall, 3.2 m, facing the forecourt)
group('Main', 'tablet')
ZTAB = ZF + 1.8
YT1, YT2, TT3, XT5 = -0.7, -3.9, 4.82, -2.0
wall_tablet('T1', (-XP, YT1, ZTAB), (-1, 0, 0), (0, -1, 0))
wall_tablet('T2', (-XP, YT2, ZTAB), (-1, 0, 0), (0, -1, 0))
wall_tablet('T3', D(S_V, -TT3, ZTAB), OUT, RIGHT)
wall_tablet('T4', D(S_V, TT3, ZTAB), OUT, RIGHT)
wall_tablet('T5', (XT5, -XP, ZTAB), (0, -1, 0), (1, 0, 0))
for k, d in TABLETS.items():
    SPOT['Spot_' + k] = Vector((d['center'].x, d['center'].y, ZF)) + d['out'] * 1.6

# ---------------- lamp near T2
group('Main', 'lamp')
LP = Vector((-17.3, -2.0, ZF))
lamp = empty('Lamp', tuple(LP))
lparts = [cyl('Lamp base', LP + Vector((0, 0, .14)), .36, .28, 'Umber', n=8),
          cyl('Lamp post', LP + Vector((0, 0, .28 + 1.2)), .075, 2.4, 'Umber', n=8),
          cyl('Lamp collar', LP + Vector((0, 0, 2.68 + .04)), .3, .08, 'Umber', n=6),
          cone('Lamp roof', LP + Vector((0, 0, 3.3 + .18)), .42, .06, .36, 'Umber', n=6, smooth=False),
          ball('Lamp finial', LP + Vector((0, 0, 3.72)), .08, 'Umber', n=8)]
for i in range(6):
    a_ = i * tau / 6 + pi / 6
    lparts.append(rod('Lamp frame', LP + Vector((.27 * cos(a_), .27 * sin(a_), 2.76)), LP + Vector((.27 * cos(a_), .27 * sin(a_), 3.3)), .02, 'Umber', 4))
for o in lparts: o.parent = lamp; o.location = o.location - lamp.location; KIND[o.name] = 'lamp'
glass = cyl('Lamp_Glass', LP + Vector((0, 0, 3.03)), .25, .54, 'LampGlass', n=6, smooth=False)
glass.parent = lamp; glass.location = glass.location - lamp.location; KIND[glass.name] = 'lampkeep'
empty('Lamp_Light', tuple(LP + Vector((0, 0, 3.03))), parent=lamp)
pool = mesh('Lamp_Pool', [(2.2 * cos(i * tau / 40), 2.2 * sin(i * tau / 40), 0) for i in range(40)], [list(range(40))], 'LampPool')
pool.location = LP + Vector((0, 0, .02))
pool.parent = lamp; pool.location = pool.location - lamp.location; KIND[pool.name] = 'lampkeep'
obstacle_circle(LP, .4)
SPOT['Spot_Lamp'] = LP + Vector((-1.3, -.9, 0))

# ---------------- colonnade on the outer edge of F's left arm
group('Main', 'decor')
COL_X = -XF + BAL_W / 2
col_ys = [-15.2 + 2.5 * i for i in range(6)]
for y in col_ys:
    box('Column base', (COL_X, y, ZF + .15), (.78, .78, .3), 'StoneMid')
    cyl('Column', (COL_X, y, ZF + .3 + 1.5), .27, 3.0, 'Stone', n=12)
    box('Column capital', (COL_X, y, ZF + 3.3 + .14), (.82, .82, .28), 'StoneMid')
    obstacle_rect((COL_X, y), .82, .82)
box('Architrave', (COL_X, (col_ys[0] + col_ys[-1]) / 2, ZF + 3.58 + .25), (.9, col_ys[-1] - col_ys[0] + .9, .5), 'Stone')
box('Architrave band', (COL_X - .02, (col_ys[0] + col_ys[-1]) / 2, ZF + 3.58 + .56), (1.0, col_ys[-1] - col_ys[0] + 1.0, .14), 'StoneMid')

# ---------------- domed kiosk at the end of E's left arm (kept out of the T1/T2 focus views, which look along -X)
KC = Vector((-24.95, 1.0, ZE))
for dx in (-1.3, 1.3):
    for dy in (-1.3, 1.3):
        box('Kiosk base', KC + Vector((dx, dy, .12)), (.5, .5, .24), 'StoneMid')
        cyl('Kiosk column', KC + Vector((dx, dy, .24 + 1.3)), .17, 2.6, 'Stone', n=10)
        obstacle_rect((KC.x + dx, KC.y + dy), .55, .55)
box('Kiosk entablature', KC + Vector((0, 0, 2.84 + .2)), (3.3, 3.3, .4), 'Stone')
box('Kiosk band', KC + Vector((0, 0, 2.84 + .44)), (3.5, 3.5, .1), 'StoneMid')
cyl('Kiosk drum', KC + Vector((0, 0, 3.34 + .25)), 1.35, .5, 'Stone', n=20)
dome('Kiosk dome', KC + Vector((0, 0, 3.59)), 1.35, 'Terracotta', n=20, m=6, squash=1.05)
cone('Kiosk finial', KC + Vector((0, 0, 3.59 + 1.42 + .3)), .1, 0, .6, 'Saffron', n=6)

# ---------------- water rill along the outer edge of F's right arm
RY = -XF + 2.1
rx0, rx1 = -15.0, 2.2
box('Rill kerb', ((rx0 + rx1) / 2, RY - .34, ZF + .05), (rx1 - rx0, .12, .1), 'TealLight')
box('Rill kerb', ((rx0 + rx1) / 2, RY + .34, ZF + .05), (rx1 - rx0, .12, .1), 'TealLight')
for xx in (rx0, rx1):
    box('Rill kerb', (xx, RY, ZF + .05), (.12, .8, .1), 'TealLight')
box('Rill water', ((rx0 + rx1) / 2, RY, ZF + .035), (rx1 - rx0 - .1, .56, .02), 'Water')   # fix 12-16: top at ZF+.045 (was under the floor)
box('Rill bed', ((rx0 + rx1) / 2, RY, ZF - .12), (rx1 - rx0, .56, .14), 'TealLight')
obstacle_rect(((rx0 + rx1) / 2, RY), rx1 - rx0 + .2, .9)
# spout block at its head
box('Rill basin', (rx0 - .55, RY, ZF + .25), (1.1, 1.1, .5), 'StoneMid')
box('Rill basin water', (rx0 - .55, RY, ZF + .505), (.8, .8, .01), 'Water')
obstacle_rect((rx0 - .55, RY), 1.15, 1.15)

# ---------------- cypresses in planters
def cypress(name, p, h=4.6, r=.55, pot='Trim', z=None):
    p = Vector(p)
    box(name + ' planter', p + Vector((0, 0, .35)), (1.2, 1.2, .7), pot)
    box(name + ' planter rim', p + Vector((0, 0, .72)), (1.34, 1.34, .1), 'StoneMid')
    box(name + ' soil', p + Vector((0, 0, .76)), (1.0, 1.0, .04), 'GreenMid')
    cone(name, p + Vector((0, 0, .78 + h / 2)), r, .05, h, 'Green', n=10)
    cone(name + ' tip', p + Vector((0, 0, .78 + h * .78)), r * .55, 0, h * .45, 'GreenMid', n=8)
    obstacle_rect((p.x, p.y), 1.3, 1.3)
for (s_, t_) in ((25.8, -4.4), (25.8, 4.4)):
    cypress('Cypress', D(s_, t_, ZF))
cypress('Cypress', (.6, -18.6, ZF)); cypress('Cypress', (-24.9, -4.6, ZE), h=4.0)
cypress('Cypress', (-2.0, -24.9, ZE), h=4.0)
cypress('Cypress', (-13.0, 1.4, ZP), h=3.8); cypress('Cypress', (1.4, -13.0, ZP), h=3.8)

# ---------------- sundial on the prow (the landmark)
SD = D(32.9, 3.1, ZE)
cyl('Sundial plate', SD + Vector((0, 0, .06)), 1.55, .12, 'StoneMid', n=36)
cyl('Sundial ring', SD + Vector((0, 0, .125)), 1.45, .01, 'Lavender', n=36)
cyl('Sundial face', SD + Vector((0, 0, .13)), 1.3, .01, 'Stone', n=36)
for i in range(12):
    a_ = i * tau / 12
    box('Sundial mark', SD + Vector((1.12 * cos(a_), 1.12 * sin(a_), .14)), (.3 if i % 3 else .44, .06, .02), 'Umber', rot=a_)
gdir = Vector((.35, -.25, 0)).normalized(); gang = atan2(gdir.y, gdir.x)
gn = [(-.75, 0), (.8, 0), (-.75, 1.55)]
vprism('Sundial gnomon', gn, SD + Vector((0, 0, .13)) - Vector((-gdir.y, gdir.x, 0)) * .05, gdir, Vector((-gdir.y, gdir.x, 0)), .1, 'TrimDark')
ball('Sundial sun', SD - gdir * .75 + Vector((0, 0, .13 + 1.68)), .15, 'Saffron', n=10)
obstacle_poly([tuple(SD - gdir * 1.0 + Vector((-gdir.y, gdir.x, 0)) * .2)[:2], tuple(SD + gdir * 1.05 + Vector((-gdir.y, gdir.x, 0)) * .2)[:2],
               tuple(SD + gdir * 1.05 - Vector((-gdir.y, gdir.x, 0)) * .2)[:2], tuple(SD - gdir * 1.0 - Vector((-gdir.y, gdir.x, 0)) * .2)[:2]])
region('Sundial', test=lambda x, y: (x - SD.x) ** 2 + (y - SD.y) ** 2 <= 1.55 ** 2, bbox=(SD.x - 1.55, SD.y - 1.55, SD.x + 1.55, SD.y + 1.55), z=ZE + .12)

# ---------------- banners on the tower (origin at the top edge)
group('Main', 'banner')
BANNERS = []
def banner(name, top_center, right, out_n, w=1.6, L=6.6, cloth='Indigo', mark='Saffron', rod_c='TrimDark'):
    tc = Vector(top_center); r = Vector(right).normalized(); o = Vector(out_n).normalized()
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, -L), (0, -L + .7), (-w / 2, -L)]
    b = vprism(name, pts, o * .2, r, -o, .05, cloth)
    b.location = tc
    rod_ = rod(name + ' rod', tc + o * .2 - r * (w / 2 + .25) + Vector((0, 0, .08)), tc + o * .2 + r * (w / 2 + .25) + Vector((0, 0, .08)), .06, rod_c, 6)
    disc = cyl(name + ' mark', tc + o * .235 + Vector((0, 0, -1.6)), .42, .02, mark, n=16, rot=(pi / 2, 0, atan2(r.y, r.x)))
    tri = vprism(name + ' mark2', [(-.3, -2.55), (.3, -2.55), (0, -2.15)], tc + o * .232, r, -o, .02, mark)
    KIND[rod_.name] = 'bannerpart:' + name; KIND[disc.name] = 'bannerpart:' + name; KIND[tri.name] = 'bannerpart:' + name
    KIND[b.name] = 'banner'
    BANNERS.append(b)
    return b
banner('Banner_1', (-TW - .02, 2.0, Z_T1 - 1.2), (0, -1, 0), (-1, 0, 0), cloth='Indigo', mark='Saffron')
banner('Banner_2', (2.0, -TW - .02, Z_T1 - 1.2), (1, 0, 0), (0, -1, 0), cloth='Terracotta', mark='Stone')

# ============================================================ floors 2-3 (Upper) and the far tower
def tier(prefix, hw, ch, z0, z1, fins=(), fin_d=.8, windows=(), cornice_c='Stone', door=None):
    prism(prefix + ' block', tower_poly(hw, ch), z0, z1, 'Stone')
    edge = [(-hw, hw), (-hw, -(ch - hw)), (-(ch - hw), -hw), (hw, -hw)]
    cornice(prefix + ' cornice', edge, z1, .45, .6, cornice_c)
    for k in fins:
        box(prefix + ' fin', (-hw - fin_d / 2, k, (z0 + z1) / 2), (fin_d, .9, z1 - z0), 'Stone')
        box(prefix + ' fin', (k, -hw - fin_d / 2, (z0 + z1) / 2), (.9, fin_d, z1 - z0), 'Stone')
    for k, wz0, wz1 in windows:
        slit(prefix + ' window', (-hw, k, 0), (0, -1, 0), (-1, 0, 0), w=.7, z0=wz0, z1=wz1)
        slit(prefix + ' window', (k, -hw, 0), (1, 0, 0), (0, -1, 0), w=.7, z0=wz0, z1=wz1)
    return edge

def roof_balustrade(hw, ch, z, inner_hw):
    """Balustrade along the visible roof edge of a tier (floor terrace above)."""
    pts = [(-hw, hw - 1.0), (-hw, -(ch - hw)), (-(ch - hw), -hw), (hw - 1.0, -hw)]
    for p, q in zip(pts[:-1], pts[1:]):
        balustrade(p, q, z)

group('Upper', 'decor')
upper = empty('Upper', (0, 0, 0))
OBST_ON[0] = False
roof_balustrade(TW + .55, TCH + .55 * R2, Z_T1, 8.0)
T2HW, T2CH, Z_T2 = 8.0, 11.0, 22.4
tier('Floor2', T2HW, T2CH, Z_T1, Z_T2, fins=(-0.5, 3.5), windows=[(-1.75, 16.8, 20.6), (5.75, 16.8, 20.6)])
# floor-2 doorway on the chamfer and two small banners
dbox('Floor2 door frame', T2CH / R2 + .12, 0, Z_T1 + 2.0, (3.0, .24, 4.0), 'StoneMid')
dbox('Floor2 door', T2CH / R2 + .25, 0, Z_T1 + 1.75, (2.0, .06, 3.5), 'Lavender')   # sealed: only the portal is teal
banner('Banner_3', (-T2HW - .02, 1.5, Z_T2 - 1.0), (0, -1, 0), (-1, 0, 0), w=1.3, L=5.2, cloth='Coral', mark='Stone')
banner('Banner_4', (1.5, -T2HW - .02, Z_T2 - 1.0), (1, 0, 0), (0, -1, 0), w=1.3, L=5.2, cloth='Indigo', mark='Saffron')
for p_ in [D(T2CH / R2 + 1.3, -3.2, Z_T1), D(T2CH / R2 + 1.3, 3.2, Z_T1)]:
    cypress('Upper cypress', p_, h=3.2, r=.45)
roof_balustrade(T2HW + .45, T2CH + .45 * R2, Z_T2, 6.0)
T3HW, T3CH, Z_T3 = 6.0, 8.4, 30.4
tier('Floor3', T3HW, T3CH, Z_T2, Z_T3, fins=(1.0,), windows=[(-1.0, 24.8, 28.4), (3.5, 24.8, 28.4)])
dbox('Floor3 door', T3CH / R2 + .2, 0, Z_T2 + 1.6, (1.6, .06, 3.2), 'Umber')
roof_balustrade(T3HW + .45, T3CH + .45 * R2, Z_T3, 4.6)

group('Far', 'decor')
far = empty('Far', (0, 0, 0))
z = Z_T3
for i, (hw, ch, h) in enumerate([(4.6, 6.6, 11.0), (3.6, 5.2, 13.0), (2.6, 3.8, 16.0)]):
    prism('Far tower block', tower_poly(hw, ch), z, z + h, 'Stone')
    cornice('Far tower cornice', [(-hw, hw), (-hw, -(ch - hw)), (-(ch - hw), -hw), (hw, -hw)], z + h - .05, .35, .5, 'Stone')
    slit('Far tower window', (-hw, 0, 0), (0, -1, 0), (-1, 0, 0), w=.6, z0=z + 3, z1=z + h - 3)
    slit('Far tower window', (0, -hw, 0), (1, 0, 0), (0, -1, 0), w=.6, z0=z + 3, z1=z + h - 3)
    z += h
cone('Far tower spire', (0, 0, z + 6), 2.2, 0, 12, 'Terracotta', n=8, smooth=False)

# far scenery: mesas and the cloud sea
def mesa(name, cx, cy, r, z_top, sides=7, seed=0):
    rnd = random.Random(seed)
    pts = []
    for i in range(sides):
        a_ = i * tau / sides + rnd.uniform(-.25, .25); rr = r * rnd.uniform(.75, 1.15)
        pts.append((cx + rr * cos(a_), cy + rr * sin(a_)))
    sc_ = lambda k: [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts]
    prism(name + ' foot', sc_(1.2), z_top - 24.0, z_top - 15.0, 'Lavender')     # sinks into a cloud collar
    prism(name, pts, z_top - 15.0, z_top - 7.0, 'Lavender')
    prism(name + ' upper', sc_(.8), z_top - 7.0, z_top - 1.0, 'Stone')
    prism(name + ' top', sc_(.72), z_top - 1.0, z_top, 'GreenLight')
# placed on a ring 120-170 m from the look-at point, beside and behind the tower, never near the camera's orbit
# (the default camera sits ~95 m out at azimuth 225 deg and may turn +-35 deg)
VD0 = D(19.5, 0, 0); MESA_C = []
MESAS = [(100, 160, 9, -16), (135, 140, 6, -22), (340, 160, 9, -16), (-5, 140, 6, -22), (55, 185, 13, -12)]
for i, (az_, r_, rr_, zt) in enumerate(MESAS):
    cx, cy, r = VD0.x + r_ * cos(radians(az_)), VD0.y + r_ * sin(radians(az_)), rr_
    mesa('Far mesa', cx, cy, r, zt, seed=i)
    MESA_C.append((cx, cy, r, zt))

CLOUD_OBJS = []
def cloud_bank(cx, cy, cz, size, n=5, seed=0, flat=.42, seg=(12, 6)):
    rnd = random.Random(seed)
    for i in range(n):
        dx, dy = rnd.uniform(-1, 1) * size, rnd.uniform(-.6, .6) * size
        rr = size * rnd.uniform(.45, .8)
        o = ball('Cloud', (cx + dx, cy + dy, cz + rnd.uniform(-.2, .3) * size * flat), (rr * 1.25, rr, rr * flat * 1.1), 'Cloud', n=seg[0], m=seg[1])
        CLOUD_OBJS.append(o)
rnd = random.Random(42)
def ring_angle(lo, hi): return radians(225) + radians(rnd.uniform(lo, hi))
# banks hugging the substructure on the camera side and the flanks (keeps the sky beside the tower calm)
for i in range(24):
    a_ = ring_angle(-115, 115); r_ = rnd.uniform(30, 50)
    cloud_bank(-8 + r_ * cos(a_), -8 + r_ * sin(a_), rnd.uniform(-19, -13), rnd.uniform(6, 10), n=rnd.randint(3, 6), seed=i, seg=(20, 8))   # near banks: finer silhouettes (fix 12-16)
for i in range(11):
    a_ = ring_angle(-150, 150); r_ = rnd.uniform(58, 125)
    cloud_bank(-8 + r_ * cos(a_), -8 + r_ * sin(a_), rnd.uniform(-34, -24), rnd.uniform(10, 16), n=rnd.randint(3, 5), seed=100 + i)
# a deep layer all round (shows through haze when the camera turns)
for i in range(12):
    a_ = rnd.uniform(0, tau); r_ = rnd.uniform(40, 110)
    cloud_bank(-8 + r_ * cos(a_), -8 + r_ * sin(a_), rnd.uniform(-40, -32), rnd.uniform(14, 22), n=4, seed=200 + i)
# a collar of cloud round each mesa's foot
for i, (cx, cy, r, zt) in enumerate(MESA_C):
    cloud_bank(cx, cy, zt - 17.0, r * 1.9, n=5, seed=400 + i)
# under the front of the prow, where the frame bottom looks down
for i, (s_, t_) in enumerate([(39, -8), (41, 6), (36, -18), (37, 17), (44, -1), (31, -26), (31, 26)]):
    p_ = D(s_, t_, -12 - (i % 3) * 2.0)
    cloud_bank(p_.x, p_.y, p_.z, 7 + (i % 2) * 2, n=4, seed=300 + i, seg=(20, 8))

# ============================================================ markers (contract empties)
group('Main', 'empty')
for k, v in SPOT.items():
    empty(k, tuple(v))
START = D(33.4, -1.6, ZE)
empty('Start', tuple(START))
empty('Exit', tuple(EXIT))
empty('Sun_Dir', tuple(SUN.normalized() * 10))
VIEW_T = D(19.5, 0, 7.6)
VIEW_DIST = 112.0
vd = empty('View_Default', tuple(VIEW_T)); vd['dist'] = float(VIEW_DIST)
empty('Npc_1', tuple(D(S_T + 2.0, -3.6, ZP)), rot=(0, 0, -pi / 4))    # beside the portal, clear of the door focus
empty('Npc_2', (-8.0, -25.1, ZE), rot=(0, 0, -pi / 2))          # E right arm, looking along the arm to the prow
empty('Npc_3', tuple(D(T2CH / R2 + 1.6, 1.4, Z_T1)), rot=(0, 0, -pi / 4))
empty('Landing2', tuple(D((S_T + T2CH / R2) / 2, 0, Z_T1)))
info('modelled', len(bpy.data.objects), 'objects')

# ============================================================ walk mesh (grid sampled, greedy merged)
def build_walk():
    cell = .25
    bx0 = min(r['bbox'][0] for r in REGIONS); by0 = min(r['bbox'][1] for r in REGIONS)
    bx1 = max(r['bbox'][2] for r in REGIONS); by1 = max(r['bbox'][3] for r in REGIONS)
    x0 = floor(bx0 / cell) * cell; y0 = floor(by0 / cell) * cell
    nx = int(ceil((bx1 - x0) / cell)); ny = int(ceil((by1 - y0) / cell))
    # spatial hash for obstacles (1 m buckets)
    buckets = {}
    for oi, o in enumerate(OBST):
        b = o['bbox']
        for bi in range(int(floor(b[0])), int(floor(b[2])) + 1):
            for bj in range(int(floor(b[1])), int(floor(b[3])) + 1):
                buckets.setdefault((bi, bj), []).append(oi)
    fr_ = (.04, .5, .96)
    grid = [[-1] * nx for _ in range(ny)]
    for j in range(ny):
        cy = y0 + (j + .5) * cell
        for i in range(nx):
            cx = x0 + (i + .5) * cell
            ri = -1
            for k in range(len(REGIONS) - 1, -1, -1):
                r = REGIONS[k]; b = r['bbox']
                if b[0] <= cx <= b[2] and b[1] <= cy <= b[3] and r['test'](cx, cy): ri = k; break
            if ri < 0: continue
            blocked = False
            for fx in fr_:
                for fy in fr_:
                    px, py = x0 + (i + fx) * cell, y0 + (j + fy) * cell
                    for oi in buckets.get((int(floor(px)), int(floor(py))), ()):
                        b = OBST[oi]['bbox']
                        if b[0] <= px <= b[2] and b[1] <= py <= b[3] and OBST[oi]['test'](px, py): blocked = True; break
                    if blocked: break
                if blocked: break
            if not blocked: grid[j][i] = ri
    out_q = {False: [], True: []}
    used = [[False] * nx for _ in range(ny)]
    for j in range(ny):
        for i in range(nx):
            r = grid[j][i]
            if r < 0 or used[j][i]: continue
            R = REGIONS[r]
            if not R['planar']:
                used[j][i] = True; out_q[R['locked']].append((i, j, i, j, r)); continue
            i1 = i
            while i1 + 1 < nx and grid[j][i1 + 1] == r and not used[j][i1 + 1]: i1 += 1
            j1 = j
            while j1 + 1 < ny and all(grid[j1 + 1][k] == r and not used[j1 + 1][k] for k in range(i, i1 + 1)): j1 += 1
            for jj in range(j, j1 + 1):
                for ii in range(i, i1 + 1): used[jj][ii] = True
            out_q[R['locked']].append((i, j, i1, j1, r))
    objs = {}
    for locked, quads in out_q.items():
        vs = []; fs = []
        for (i, j, i1, j1, r) in quads:
            zf = REGIONS[r]['z']
            xa, ya, xb, yb = x0 + i * cell, y0 + j * cell, x0 + (i1 + 1) * cell, y0 + (j1 + 1) * cell
            k = len(vs)
            vs += [(xa, ya, zf(xa, ya)), (xb, ya, zf(xb, ya)), (xb, yb, zf(xb, yb)), (xa, yb, zf(xa, yb))]
            fs.append((k, k + 1, k + 2, k + 3))
        name = 'WalkLocked' if locked else 'Walk'
        me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update()
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bm.to_mesh(me); bm.free()
        me.materials.append(mat('Walk'))
        ob = bpy.data.objects.new(name, me); colmap['Main'].objects.link(ob); KIND[ob.name] = 'walk'
        assert ob.name == name
        objs[name] = ob
    info('walk', {k: len(v) for k, v in out_q.items()}, 'quads; grid', nx, 'x', ny)
    return objs, (x0, y0, nx, ny, cell, grid)
group('Main', 'walk')
WALK, WALKGRID = build_walk()

# ============================================================ join static decor by material
def world_matrix(o):
    M = Matrix.LocRotScale(o.location, o.rotation_euler, o.scale)
    if o.parent is not None:
        M = world_matrix(o.parent) @ o.matrix_parent_inverse @ M
    return M

def join_into(objs, name, coll, parent=None, origin=None):
    """Merge mesh objects (no modifiers are used) into one object; vertices relative to `origin`."""
    bm = bmesh.new(); mats = []
    for o in objs:
        if o.type != 'MESH': continue
        me = o.data
        n0 = len(bm.faces); v0 = len(bm.verts)
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        M = world_matrix(o)
        if origin is not None: M = Matrix.Translation(-Vector(origin)) @ M
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts[v0:])
        remap = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            remap.append(mats.index(m))
        for f in bm.faces[n0:]:
            f.material_index = remap[f.material_index] if remap else 0
    me_out = bpy.data.meshes.new(name); bm.to_mesh(me_out); bm.free()
    for m in mats: me_out.materials.append(m)
    for o in objs:
        if o.type == 'MESH':
            d = o.data; bpy.data.objects.remove(o, do_unlink=True)
            if d.users == 0: bpy.data.meshes.remove(d)
    ob = bpy.data.objects.new(name, me_out); coll.objects.link(ob)
    if origin is not None: ob.location = Vector(origin)
    if parent is not None:
        ob.parent = parent; ob.location = ob.location - parent.location
    assert ob.name == name, ('join name clash', name, ob.name)
    return ob

def join_all():
    # 1) interactive bodies
    for key in ('T1', 'T2', 'T3', 'T4', 'T5'):
        par = bpy.data.objects[key]
        parts = [o for o in par.children if KIND.get(o.name, '').startswith('tablet')]
        join_into(parts, key + '_Body', colmap['Main'], parent=par, origin=par.location)
    par = bpy.data.objects['Stone']
    join_into([o for o in par.children if KIND.get(o.name) == 'stone'], 'Stone_Body', colmap['Main'], parent=par, origin=par.location)
    par = bpy.data.objects['Lamp']
    join_into([o for o in par.children if KIND.get(o.name) == 'lamp'], 'Lamp_Body', colmap['Main'], parent=par, origin=par.location)
    par = bpy.data.objects['Door']
    join_into([o for o in par.children if KIND.get(o.name) == 'door'], 'Door_Frame', colmap['Main'], parent=par, origin=par.location)
    for nm in ('Door_L', 'Door_R'):
        leaf = bpy.data.objects[nm]; hinge = world_matrix(leaf).translation.copy()
        parts = [o for o in bpy.data.objects if KIND.get(o.name) == 'leafpart:' + nm]
        # rebuild the leaf as one mesh (leaf + bands + ring) with the origin on the hinge, no rotation
        tmp = join_into([leaf] + parts, nm, colmap['Main'], parent=par, origin=hinge)
    # 2) banners: each one object (cloth + rod + marks), origin at its top edge
    for b in list(BANNERS):
        nm = b.name; top = world_matrix(b).translation.copy()
        parts = [o for o in bpy.data.objects if KIND.get(o.name) == 'bannerpart:' + nm]
        coll = b.users_collection[0]
        newb = join_into([b] + parts, nm, coll, origin=top)
        if coll == colmap['Upper']:
            newb.parent = bpy.data.objects['Upper']
    # 3) static decor per collection and material
    for gname, coll in colmap.items():
        decor = [o for o in coll.objects if o.type == 'MESH' and KIND.get(o.name) == 'decor' and o.parent is None]
        clouds = [o for o in decor if o.name.startswith('Cloud')]
        decor = [o for o in decor if not o.name.startswith('Cloud')]
        bymat = {}
        for o in decor:
            mname = o.data.materials[0].name if o.data.materials else 'none'
            bymat.setdefault(mname, []).append(o)
        par = {'Upper': bpy.data.objects.get('Upper'), 'Far': bpy.data.objects.get('Far')}.get(gname)
        for mname, lst in bymat.items():
            nm = ('%s_%s' % (gname, mname)) if gname != 'Far' else 'Far_' + mname
            join_into(lst, nm, coll, parent=par)
        if clouds:
            # split the cloud sea in 4 quadrants (keeps bounding spheres reasonable)
            quad = {}
            for o in clouds:
                p = o.location; quad.setdefault((p.x > -8, p.y > -8), []).append(o)
            for i, (k, lst) in enumerate(sorted(quad.items())):
                join_into(lst, 'Cloud_Sea_%d' % (i + 1), coll, parent=par)
    # 4) floors: terrace blocks, stairs and dais stay separate objects (named), parented nowhere
    info('joined ->', len([o for o in bpy.data.objects if o.type == 'MESH']), 'mesh objects')

join_all()

# keep everything flat-shaded except what asked for smooth; floors renamed cleanly
for o in bpy.data.objects:
    if o.type == 'MESH' and KIND.get(o.name) == 'floor':
        pass

# ============================================================ sanity: required names exist exactly once
REQ = ['T1', 'T2', 'T3', 'T4', 'T5', 'T1_Face', 'T2_Face', 'T3_Face', 'T4_Face', 'T5_Face', 'Stone', 'Stone_Face',
       'Door', 'Door_L', 'Door_R', 'Door_Plaque', 'Lamp', 'Lamp_Glass', 'Lamp_Light', 'Lamp_Pool',
       'Spot_T1', 'Spot_T2', 'Spot_T3', 'Spot_T4', 'Spot_T5', 'Spot_Stone', 'Spot_Door', 'Spot_Lamp',
       'Start', 'Exit', 'Walk', 'WalkLocked', 'Sun_Dir', 'View_Default', 'Far', 'Upper', 'Landing2']
missing = [n for n in REQ if n not in bpy.data.objects]
assert not missing, ('missing', missing)
bad = [o.name for o in bpy.data.objects if '.0' in o.name]
assert not bad, ('suffixed names', bad[:20])
tris = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
info('objects', len(bpy.data.objects), 'meshes', len([o for o in bpy.data.objects if o.type == 'MESH']), 'tris ~', tris)

# ============================================================ export
if MODE in ('export', 'all'):
    out.mkdir(exist_ok=True)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(out / 'floor1.glb'), export_format='GLB', export_apply=True,
                              export_extras=True, export_yup=True, export_lights=False, export_cameras=False,
                              export_animations=False, export_draco_mesh_compression_enable=False)
    info('exported', out / 'floor1.glb', round((out / 'floor1.glb').stat().st_size / 1e6, 2), 'MB')
    # small sidecar for the log / engine: key positions
    keys = {k: [round(v, 3) for v in bpy.data.objects[k].matrix_world.translation] for k in
            ['Start', 'Exit', 'Spot_T1', 'Spot_T2', 'Spot_T3', 'Spot_T4', 'Spot_T5', 'Spot_Stone', 'Spot_Door', 'Spot_Lamp',
             'View_Default', 'Landing2', 'T1', 'T2', 'T3', 'T4', 'T5', 'Stone', 'Door', 'Lamp']}
    (out / 'floor1-points.json').write_text(json.dumps(keys, indent=1))

if MODE == 'export':
    sys.exit(0)

# ============================================================ preview stills
SHOTS.mkdir(exist_ok=True)
HAZE['center'] = Vector(VIEW_T)
for nm in ('Walk', 'WalkLocked', 'Lamp_Pool'):
    bpy.data.objects[nm].hide_render = True
far_mats = set()
for o in colmap['Far'].objects:
    if o.type == 'MESH' and not o.name.startswith('Cloud'):
        for m in o.data.materials: far_mats.add(m.name)
far_mats -= {'Stone', 'StoneMid', 'Terracotta', 'Umber'}   # shared materials: no extra haze
toon_scene(sc, SUN, ink_groups=[colmap['Main']], far_groups=[colmap['Upper'], colmap['Far']],
           cloud_mats=('Cloud',), far_mats=far_mats, emit_mats=())
# clouds: no ink -> move them out of the inked collections
cl = bpy.data.collections.new('Clouds'); sc.collection.children.link(cl)
for o in list(colmap['Far'].objects):
    if o.name.startswith('Cloud'):
        colmap['Far'].objects.unlink(o); cl.objects.link(o)
info('clouds coll', [c.name for c in bpy.data.objects['Cloud_Sea_1'].users_collection])
# Face material: in the game the engine draws code here; for the stills show a pale slab with "lines"
# (preview-only) capsule at Start to judge scale, 1.5 m, indigo coat + saffron scarf
group('Main', 'preview')
cap_body = cyl('Preview capsule', START + Vector((0, 0, .62)), .24, 1.0, 'Indigo', n=12)
ball('Preview capsule top', START + Vector((0, 0, 1.22)), .26, 'Indigo', n=12)
cyl('Preview scarf', START + Vector((0, 0, 1.08)), .27, .12, 'Saffron', n=12)
ball('Preview head', START + Vector((0, 0, 1.36)), .16, 'Umber', n=10)
for m in bpy.data.materials:
    if m.users and not m.get('toon_done'):
        toon_material(m, sun=SUN)

def flat_emit(nm, hx):
    m = bpy.data.materials.new(nm); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin_rgb(hx), 1); o_ = n.new('ShaderNodeOutputMaterial')
    m.node_tree.links.new(e.outputs[0], o_.inputs[0]); m['toon_done'] = 1; return m
# what the engine draws on the faces (web/world3d/faces.js colours), with a few fake text lines
pv_tab, pv_slate, pv_ink, pv_light = flat_emit('pv tab', 'EEEBF3'), flat_emit('pv slate', '332E47'), flat_emit('pv ink', '3A3150'), flat_emit('pv light', 'EEF1EE')
for fname in ['T1_Face', 'T2_Face', 'T3_Face', 'T4_Face', 'T5_Face', 'Stone_Face', 'Door_Plaque']:
    fo = bpy.data.objects[fname]; slate = fname == 'Stone_Face'
    fo.material_slots[0].link = 'OBJECT'; fo.material_slots[0].material = pv_slate if slate else pv_tab
    M = world_matrix(fo); v = [M @ vv.co for vv in fo.data.vertices]
    right = (v[1] - v[0]).normalized(); w_ = (v[1] - v[0]).length; h_ = (v[3] - v[0]).length
    nrm = right.cross(Vector((0, 0, 1)))
    for k, (fx, fy) in enumerate([(.62, .72), (.45, .5), (.7, .28)] if not slate else [(.5, .78), (.35, .6), (.6, .42)]):
        c = v[0] + right * (w_ * (.08 + fx / 2)) + Vector((0, 0, h_ * fy)) + nrm * .004
        bo = box('pv line', c, (w_ * fx, .004, h_ * .07), 'Ink', rot=atan2(right.y, right.x))
        bo.material_slots[0].link = 'OBJECT'; bo.material_slots[0].material = pv_light if slate else pv_ink

def report_frame(cam, pts):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    for k, p in pts.items():
        v = world_to_camera_view(sc, cam, Vector(p)); info('  frame', k, round(v.x, 3), round(v.y, 3))

def make_cam(name, target, dist, az=225.0, el=32.0, fov=20.0, ortho=None):
    cd = bpy.data.cameras.new(name); cd.sensor_fit = 'VERTICAL'; cd.angle_y = radians(fov)
    cd.clip_start = 1.0; cd.clip_end = 3000
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    ob = bpy.data.objects.new(name, cd); sc.collection.objects.link(ob)
    a, e = radians(az), radians(el)
    d = Vector((cos(a) * cos(e), sin(a) * cos(e), sin(e)))
    ob.location = Vector(target) + d * dist
    ob.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return ob

def shot(fname, cam, w=1600, h=1000):
    if ONLY and fname not in ONLY: return
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 50 if FAST else 100
    set_line_scale(sc)
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = str(SHOTS / ('scene-%s.png' % fname))
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    if sc.render.film_transparent and fname != 'walk': composite_sky(sc.render.filepath)
    info('rendered', fname, round(time.time() - t0, 1), 's')

cam_def = make_cam('Cam default', VIEW_T, VIEW_DIST)
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
report_frame(cam_def, {'prow front': D(S_E, 0, ZE), 'E left back': (-XE, YEND, ZE), 'E right back': (YEND, -XE, ZE),
                       'portal top': D(S_T, 0, Z_ARCH + R_ARCH), 'stone': D(S_DAIS, 0, 3.5), 'start': START,
                       'floor2 front': D(S_T, 0, Z_T1), 'floor3 front': D(T2CH / R2, 0, Z_T2), 'tier1 left': (-TW, TW, Z_T1)})
shot('default', cam_def)
shot('rot-l', make_cam('Cam rot l', VIEW_T, VIEW_DIST, az=225 - 30))
shot('rot-r', make_cam('Cam rot r', VIEW_T, VIEW_DIST, az=225 + 30))
shot('portal', make_cam('Cam portal', D(S_T, 0, ZP + 4.6), 34.0, az=225, el=14, fov=20))
shot('zoom', make_cam('Cam zoom', D(S_DAIS + 4, -2, 2.5), VIEW_DIST / 2.2))
if not ONLY or 'portal-open' in ONLY:          # CONTRACT: Door_L +100 deg, Door_R -100 deg about vertical -> into the tower
    dl, dr = bpy.data.objects['Door_L'], bpy.data.objects['Door_R']
    dl.rotation_euler.z = radians(100); dr.rotation_euler.z = radians(-100)
    shot('portal-open', make_cam('Cam portal open', D(S_T - 1.0, 0, ZP + 2.5), 30.0, az=225, el=34, fov=20))
    dl.rotation_euler.z = 0; dr.rotation_euler.z = 0

# ---------------- walk coverage, top-down orthographic
if not ONLY or 'walk' in ONLY:
    sc.render.use_freestyle = False
    keep = set(['Walk', 'WalkLocked', 'Terrace_E', 'Terrace_F', 'Terrace_P', 'Dais', 'Dais top'])
    def flat_mat(nm, hx):
        m = bpy.data.materials.new(nm); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
        e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin_rgb(hx), 1); o_ = n.new('ShaderNodeOutputMaterial')
        m.node_tree.links.new(e.outputs[0], o_.inputs[0]); return m
    m_floor, m_walk, m_lock, m_spot = flat_mat('chk floor', 'C9C5D6'), flat_mat('chk walk', '5F8F6A'), flat_mat('chk lock', 'E07F64'), flat_mat('chk spot', 'C4583F')
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        if o.name not in keep and not o.name.startswith(('Grand stair', 'Entry stair', 'Inner')):
            o.hide_render = True; continue
        o.hide_render = False
        mm = m_walk if o.name == 'Walk' else m_lock if o.name == 'WalkLocked' else m_floor
        for sl in o.material_slots: sl.link = 'OBJECT'; sl.material = mm
    bpy.data.objects['Walk'].location.z += .3; bpy.data.objects['WalkLocked'].location.z += .3
    for k in list(SPOT) + ['Start', 'Exit']:
        p = bpy.data.objects[k].matrix_world.translation
        o = cyl('chk ' + k, p + Vector((0, 0, .6)), .28, .05, 'Saffron', n=12); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m_spot
    ww = bpy.data.worlds.new('White'); ww.use_nodes = True; ww.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.world = ww; sc.render.film_transparent = False
    wc = D(18.3, 0)
    cam = make_cam('Cam walk', (wc.x, wc.y, 0), 200, az=225, el=90, ortho=46)
    cam.rotation_euler = (0, 0, -pi / 4)
    shot('walk', cam, 1400, 1400)
info('done')
