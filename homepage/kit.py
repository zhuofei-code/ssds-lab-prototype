# Shared modelling helpers for the SSDS Lab homepage scene (first written for an earlier park concept).
# Taken from the build script of the earlier lakeside-campus concept so new parts matched its look:
# hex-coloured Principled materials, bevelled edges, chunky toy proportions.
# Usage inside Blender:  exec(open(KIT).read())  then call group('Name') before making objects.
import bpy, math, random
from math import *
from mathutils import Vector, Matrix, Euler
sc = bpy.context.scene
colmap = {}; obs = {}; materials = {}
curr = None; gid = None
def group(name, parent=None):
    global curr, gid
    if name not in colmap:
        coll = bpy.data.collections.get(name)
        if coll is None:
            coll = bpy.data.collections.new(name)
            (parent or sc.collection).children.link(coll)
        colmap[name] = coll; obs[name] = []
    curr = colmap[name]; gid = name
    return curr
def srgb(v):
    return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
def mat(c, metal=0., rough=.6, emit=0., alpha=1.):
    if isinstance(c, bpy.types.Material): return c
    k = c, metal, rough, emit, alpha
    if k not in materials:
        vals = c.strip().lstrip('#')
        if len(vals) == 3: vals = ''.join(i*2 for i in vals)
        rgb = tuple(srgb(int(vals[j:j+2], 16)/255) for j in (0, 2, 4))
        m = bpy.data.materials.new('home ' + c + (' • metal' if metal else '') + (' • lamp' if emit else ''))
        m.diffuse_color = (*rgb, alpha); m.use_nodes = True
        p = m.node_tree.nodes.get('Principled BSDF').inputs
        p['Base Color'].default_value = (*rgb, 1); p['Metallic'].default_value = metal; p['Roughness'].default_value = rough; p['Alpha'].default_value = alpha
        if emit:
            p['Emission Color'].default_value = (*rgb, 1); p['Emission Strength'].default_value = emit
        if alpha < 1: m.surface_render_method = 'BLENDED'
        materials[k] = m
    return materials[k]
def addob(name, data, c, pos=None, rot=None):
    ob = bpy.data.objects.new(name, data); curr.objects.link(ob); obs[gid].append(ob)
    if c is not None: data.materials.append(mat(c))
    if pos is not None: ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    return ob
def mesh(name, verts, faces, c, smooth=False):
    data = bpy.data.meshes.new(name); data.from_pydata(verts, [], faces); data.update()
    if smooth: data.polygons.foreach_set('use_smooth', [True]*len(faces))
    return addob(name, data, c)
def bev(ob, b):
    if b > .0001:
        m = ob.modifiers.new('Edge highlights', 'BEVEL'); m.width = b; m.segments = 2 if b > .009 else 1; m.harden_normals = True; m.limit_method = 'ANGLE'; m.angle_limit = .51
    return ob
def box(name, pos, size, c, b=.02, rot=None):
    x, y, z = [abs(d)*.5 for d in size]
    ob = mesh(name, [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)], [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], c)
    ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    return bev(ob, min(b, min(x, y, z)*.94))
def cone(name, pos, r1, r2, h, c, n=16, rot=None):
    vs = [(r*cos(t*tau/n), r*sin(t*tau/n), z) for r, z in [(r1, -h*.5), (r2, h*.5)] for t in range(n)]
    fs = [(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)]+[list(reversed(range(n))), list(range(n, 2*n))]
    ob = mesh(name, vs, fs, c); ob.location = pos
    if n >= 10: ob.data.polygons.foreach_set('use_smooth', [True]*n+[False]*2)
    if rot is not None: ob.rotation_euler = rot
    return ob
def cyl(name, pos, r, h, c, n=16, rot=None, b=0): return bev(cone(name, pos, r, r, h, c, n, rot), b)
def rod(name, p1, p2, r, c, n=10):
    a = Vector(p1); d = Vector(p2)-a
    return cyl(name, a+d*.5, r, max(d.length, 1e-6), c, n, d.to_track_quat('Z', 'Y').to_euler())
def ball(name, pos, size, c, n=12, rot=None):
    rx, ry, rz = size if not isinstance(size, (float, int)) else (size,)*3
    m = max(3, n//2); vs = [(0, 0, -rz)]
    for j in range(1, m):
        z = -cos(j*pi/m); r = sin(j*pi/m)
        vs.extend((rx*r*cos(i*tau/n), ry*r*sin(i*tau/n), rz*z) for i in range(n))
    vs.append((0, 0, rz))
    fs = [(0, 1+(i+1) % n, i+1) for i in range(n)]
    for j in range(m-2):
        k = j*n+1
        for i in range(n):
            a = k+i; d = k+(i+1) % n; fs.append((a, d, d+n, a+n))
    k = 1+n*(m-2); fs.extend((k+i, k+(i+1) % n, len(vs)-1) for i in range(n))
    ob = mesh(name, vs, fs, c, True); ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    return ob
def path(name, pts, r, c, n=8):
    data = bpy.data.curves.new(name, 'CURVE'); data.dimensions = '3D'; data.bevel_depth = r; data.bevel_resolution = max(0, (n-4)//2); data.use_fill_caps = True
    sp = data.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p, t in zip(sp.points, pts): p.co = (*t, 1)
    return addob(name, data, c)
def ring(name, pos, R, r, c, rot=None, n=24):
    ob = path(name, [(R*cos(i*tau/n), R*sin(i*tau/n), 0) for i in range(n)], r, c, 8); ob.data.splines[0].use_cyclic_u = True; ob.location = pos
    if rot is not None: ob.rotation_euler = rot
    return ob
def rounded(name, x, y, z, w, d, h, r, c, n=6, b=.016):
    """rounded-rectangle slab centred at (x,y,z), size w x d x h, corner radius r (the island-base shape)"""
    pts = []
    for s, t, a in [(1, 1, 0), (-1, 1, pi/2), (-1, -1, pi), (1, -1, pi*1.5)]:
        for i in range(n+1):
            ang = a+.5*pi*i/n
            pts.append((x+s*(w/2-r)+r*cos(ang), y+t*(d/2-r)+r*sin(ang)))
    k = len(pts)
    vs = [(xx, yy, z+dz) for dz in [-h/2, h/2] for xx, yy in pts]
    fs = [(i, (i+1) % k, (i+1) % k+k, i+k) for i in range(k)]+[list(reversed(range(k))), list(range(k, k*2))]
    o = mesh(name, vs, fs, c); o.data.polygons.foreach_set('use_smooth', [True]*k+[False, False])
    if b: bev(o, b)
    return o
def lamp(name, pos, color=(1, .78, .52), watts=40, radius=.08):
    """small warm point light, linked into the current collection"""
    d = bpy.data.lights.new(name, 'POINT'); d.energy = watts; d.color = color; d.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, d); curr.objects.link(ob); obs[gid].append(ob); ob.location = pos
    return ob
