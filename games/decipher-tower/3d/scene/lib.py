# Modelling helpers for the floor-1 3D diorama.
# Adapted from the 2D version (../../2d/lib.py): same box / cone / cyl / rod / ball / mesh / group ideas, but
#   - materials are named by palette role (STYLE-3D.md) instead of by hex,
#   - no bevel by default (low poly, crisp edges),
#   - output goes to 3d/build,
#   - every created object is recorded with its "kind" so the build can join static decor later.
# Exec'd from build.py with shared globals.
import bpy, bmesh, sys, math, random, os, time, json
from math import *
from mathutils import Vector, Matrix, Euler
from pathlib import Path

BASE = Path(__file__).resolve().parent            # 3d/scene
out = BASE.parent / 'build'                         # 3d/build
start = time.time()
def info(*a): print(round(time.time() - start, 1), *a, flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(1215)

# ------------------------------------------------------------------ palette (STYLE-3D.md, sRGB hex)
PAL = dict(
    Stone='F4F2EE', StoneMid='DCD7E4', StoneShade='B3AACB',
    Trim='CFC0B6', TrimDark='B9998F', Umber='7E6A6E',
    Terracotta='C4583F', Coral='E07F64', Saffron='E3AE4C',
    Teal='1F6B70', TealLight='3E9898', Aqua='A8D5D0', Water='A8D5D0',
    Indigo='35457E', Lavender='A79FC6',
    Green='3D6B57', GreenMid='5F8F6A', GreenLight='A8C48C',
    Cloud='FFFFFF', CloudShade='D9D5E8', Ink='2A2440',
    Face='F4F2EE', LampGlass='A8D5D0', LampPool='E3AE4C', Walk='5F8F6A',
)

def srgb(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def lin_rgb(h):
    h = h.strip().lstrip('#')
    return tuple(srgb(int(h[j:j + 2], 16) / 255) for j in (0, 2, 4))

materials = {}
def mat(role, rough=.8):
    """Material named exactly after its palette role, base colour = exact STYLE hex."""
    if isinstance(role, bpy.types.Material): return role
    if role not in materials:
        rgb = lin_rgb(PAL[role])
        m = bpy.data.materials.new(role)
        assert m.name == role, ('material name clash', role, m.name)
        m.diffuse_color = (*rgb, 1); m.use_nodes = True
        p = m.node_tree.nodes.get('Principled BSDF').inputs
        p['Base Color'].default_value = (*rgb, 1); p['Metallic'].default_value = 0.; p['Roughness'].default_value = rough
        materials[role] = m
    return materials[role]

# ------------------------------------------------------------------ collections / bookkeeping
colmap = {}; obs = {}; KIND = {}
curr = None; gid = None; kind_now = 'decor'
def group(name, kind='decor'):
    """Select the collection new objects go to, and their default 'kind' (decor objects get joined)."""
    global curr, gid, kind_now
    if name not in colmap:
        coll = bpy.data.collections.new(name); sc.collection.children.link(coll); colmap[name] = coll; obs[name] = []
    curr = colmap[name]; gid = name; kind_now = kind

def addob(name, data, c, pos=None, rot=None):
    ob = bpy.data.objects.new(name, data); curr.objects.link(ob); obs[gid].append(ob)
    KIND[ob.name] = kind_now
    if c is not None and data is not None: data.materials.append(mat(c))
    if pos is not None: ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    return ob

def empty(name, pos=(0, 0, 0), parent=None, size=.5, rot=None):
    ob = bpy.data.objects.new(name, None); curr.objects.link(ob); obs[gid].append(ob)
    KIND[ob.name] = 'empty'
    ob.empty_display_type = 'PLAIN_AXES'; ob.empty_display_size = size
    if parent is not None:
        ob.parent = parent; ob.location = Vector(pos) - parent.location
    else:
        ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    assert ob.name == name, ('name clash', name, ob.name)
    return ob

def mesh(name, verts, faces, c, smooth=False):
    data = bpy.data.meshes.new(name); data.from_pydata(verts, [], faces); data.update()
    if smooth: data.polygons.foreach_set('use_smooth', [True] * len(faces))
    return addob(name, data, c)

def bev(ob, b):
    if b > .0001:
        m = ob.modifiers.new('Edge', 'BEVEL'); m.width = b; m.segments = 1; m.harden_normals = True
        m.limit_method = 'ANGLE'; m.angle_limit = .51
    return ob

BOXF = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def box(name, pos, size, c, b=0, rot=None, drop_bottom=False):
    x, y, z = [abs(d) * .5 for d in size]
    vs = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    fs = BOXF[1:] if drop_bottom else BOXF
    ob = mesh(name, vs, fs, c); ob.location = pos
    if rot is not None: ob.rotation_euler = rot if not isinstance(rot, (int, float)) else (0, 0, rot)
    return bev(ob, min(b, min(x, y, z) * .94))

def cone(name, pos, r1, r2, h, c, n=16, rot=None, smooth=None):
    if r2 <= 1e-6:
        vs = [(r1 * cos(t * tau / n), r1 * sin(t * tau / n), -h * .5) for t in range(n)] + [(0, 0, h * .5)]
        fs = [(i, (i + 1) % n, n) for i in range(n)] + [list(reversed(range(n)))]
        ob = mesh(name, vs, fs, c)
        if (n >= 8 if smooth is None else smooth): ob.data.polygons.foreach_set('use_smooth', [True] * n + [False])
    else:
        vs = [(r * cos(t * tau / n), r * sin(t * tau / n), z) for r, z in [(r1, -h * .5), (r2, h * .5)] for t in range(n)]
        fs = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [list(reversed(range(n))), list(range(n, 2 * n))]
        ob = mesh(name, vs, fs, c)
        if (n >= 10 if smooth is None else smooth): ob.data.polygons.foreach_set('use_smooth', [True] * n + [False] * 2)
    ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    return ob

def cyl(name, pos, r, h, c, n=16, rot=None, b=0, smooth=None):
    return bev(cone(name, pos, r, r, h, c, n, rot, smooth), b)

def rod(name, p1, p2, r, c, n=8):
    a = Vector(p1); d = Vector(p2) - a
    return cyl(name, a + d * .5, r, max(d.length, 1e-6), c, n, d.to_track_quat('Z', 'Y').to_euler())

def ball(name, pos, size, c, n=12, rot=None, m=None):
    rx, ry, rz = size if not isinstance(size, (float, int)) else (size,) * 3
    m = m or max(3, n // 2); vs = [(0, 0, -rz)]
    for j in range(1, m):
        z = -cos(j * pi / m); r = sin(j * pi / m)
        vs.extend((rx * r * cos(i * tau / n), ry * r * sin(i * tau / n), rz * z) for i in range(n))
    vs.append((0, 0, rz))
    fs = [(0, 1 + (i + 1) % n, i + 1) for i in range(n)]
    for j in range(m - 2):
        k = j * n + 1
        for i in range(n):
            a = k + i; d = k + (i + 1) % n; fs.append((a, d, d + n, a + n))
    k = 1 + n * (m - 2); fs.extend((k + i, k + (i + 1) % n, len(vs) - 1) for i in range(n))
    ob = mesh(name, vs, fs, c, True); ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    return ob

def dome(name, pos, r, c, n=16, m=6, squash=1.0):
    """Half sphere (open bottom), base at pos."""
    vs = []
    for j in range(m):
        a = j * (pi / 2) / m
        vs.extend((r * cos(a) * cos(i * tau / n), r * cos(a) * sin(i * tau / n), r * sin(a) * squash) for i in range(n))
    vs.append((0, 0, r * squash))
    fs = []
    for j in range(m - 1):
        k = j * n
        for i in range(n):
            a_ = k + i; d = k + (i + 1) % n; fs.append((a_, d, d + n, a_ + n))
    k = (m - 1) * n; fs.extend((k + i, k + (i + 1) % n, len(vs) - 1) for i in range(n))
    ob = mesh(name, vs, fs, c, True); ob.location = pos
    return ob

# ------------------------------------------------------------------ polygons
def area2(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))

def prism(name, poly, z0, z1, c, top=True, bottom=True):
    """Extrude a simple polygon (XY) between z0 and z1. Any winding; normals point out."""
    poly = list(poly)
    if area2(poly) < 0: poly = poly[::-1]
    n = len(poly)
    vs = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    fs = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    if bottom: fs.append(list(reversed(range(n))))
    if top: fs.append(list(range(n, 2 * n)))
    return mesh(name, vs, fs, c)

def vprism(name, pts2, origin, right, depth_dir, depth, c):
    """Extrude a polygon drawn in a vertical plane: pts2 = [(u, z)], u along `right` from `origin`,
    extruded by `depth` along `depth_dir` (horizontal). Normals point out."""
    o = Vector(origin); r = Vector(right).normalized(); d = Vector(depth_dir).normalized() * depth
    pts2 = list(pts2)
    if area2(pts2) < 0: pts2 = pts2[::-1]
    n = len(pts2)
    front = [o + r * u + Vector((0, 0, z)) for u, z in pts2]
    back = [p + d for p in front]
    vs = [tuple(p) for p in front + back]
    nrm = r.cross(Vector((0, 0, 1)))          # normal of the CCW (u, z) polygon
    fr = list(range(n)); bk = list(range(n, 2 * n))
    sides = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    if nrm.dot(d) > 0:
        faces = [fr[::-1], bk] + sides
    else:
        faces = [fr, bk[::-1]] + [sd[::-1] for sd in sides]
    return mesh(name, vs, faces, c)

def arc(cx, cz, r, a0, a1, k):
    return [(cx + r * cos(a0 + (a1 - a0) * i / k), cz + r * sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]

def quad_face(name, center, right, w, h, c, parent=None):
    """One quad facing out = right x up (vertical). Vertices relative to its centre (no rotation).
    UVs: u 0->1 left->right seen from the front, v 0->1 bottom->top."""
    cvec = Vector(center); r = Vector(right).normalized(); u = Vector((0, 0, 1))
    pts = [cvec - r * w / 2 - u * h / 2, cvec + r * w / 2 - u * h / 2, cvec + r * w / 2 + u * h / 2, cvec - r * w / 2 + u * h / 2]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p - cvec) for p in pts], [], [(0, 1, 2, 3)]); me.update()
    uvl = me.uv_layers.new(name='UVMap')
    for li, uv in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]): uvl.data[li].uv = uv
    ob = addob(name, me, c)
    KIND[ob.name] = 'face'
    if parent is not None:
        ob.parent = parent; ob.location = cvec - parent.location
    else:
        ob.location = cvec
    assert ob.name == name, ('name clash', name, ob.name)
    return ob
