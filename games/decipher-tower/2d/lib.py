import bpy, sys, math, random, os, time, json, struct, array, traceback
from math import *
from mathutils import Vector,Matrix,Euler
from pathlib import Path
from mathutils.bvhtree import BVHTree
BASE=Path(__file__).resolve().parent
os.chdir(BASE)
out=BASE/'out'
start=time.time()
def info(*a): print(round(time.time()-start,1),*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
random.seed(1215)
colmap={}; obs={};materials={}
def group(name):
 global curr,gid
 if name not in colmap:
  coll=bpy.data.collections.new(name);sc.collection.children.link(coll);colmap[name]=coll;obs[name]=[]
 curr=colmap[name];gid=name
def srgb(v):
 return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def mat(c,metal=0.,rough=.6,emit=0.,alpha=1.):
 if isinstance(c,bpy.types.Material):return c
 k=c,metal,rough,emit,alpha
 if k not in materials:
  vals=c.strip().lstrip('#')
  if len(vals)==3:vals=''.join(i*2 for i in vals)
  rgb=tuple(srgb(int(vals[j:j+2],16)/255) for j in (0,2,4))
  m=bpy.data.materials.new(c+(' • metal' if metal else '')+(' • lamp' if emit else ''));m.diffuse_color=(*rgb,alpha);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF').inputs;p['Base Color'].default_value=(*rgb,1);p['Metallic'].default_value=metal;p['Roughness'].default_value=rough;p['Alpha'].default_value=alpha
  if emit:
   p['Emission Color'].default_value=(*rgb,1);p['Emission Strength'].default_value=emit
  if alpha<1:m.surface_render_method='BLENDED'
  m['settings']=[float(metal),float(rough),float(emit),float(alpha)]
  materials[k]=m
 return materials[k]
def addob(name,data,c,pos=None,rot=None):
 ob=bpy.data.objects.new(name,data);curr.objects.link(ob);obs[gid].append(ob)
 if c is not None:data.materials.append(mat(c))
 if pos is not None:ob.location=pos
 if rot is not None:ob.rotation_euler=rot
 return ob
def mesh(name,verts,faces,c,smooth=False):
 data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.update()
 if smooth:data.polygons.foreach_set('use_smooth',[True]*len(faces))
 return addob(name,data,c)
def bev(ob,b):
 if b>.0001:
  m=ob.modifiers.new('Edge highlights','BEVEL');m.width=b;m.segments=2 if b>.009 else 1;m.harden_normals=True;m.limit_method='ANGLE';m.angle_limit=.51
 return ob
def box(name,pos,size,c,b=.02,rot=None):
 x,y,z=[abs(d)*.5 for d in size]
 ob=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
 ob.location=pos
 if rot is not None:ob.rotation_euler=rot
 return bev(ob,min(b,min(x,y,z)*.94))
def cone(name,pos,r1,r2,h,c,n=16,rot=None):
 vs=[(r*cos(t*tau/n),r*sin(t*tau/n),z) for r,z in [(r1,-h*.5),(r2,h*.5)] for t in range(n)]
 fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[list(reversed(range(n))),list(range(n,2*n))]
 ob=mesh(name,vs,fs,c);ob.location=pos
 if n>=10:ob.data.polygons.foreach_set('use_smooth',[True]*n+[False]*2)
 if rot is not None:ob.rotation_euler=rot
 return ob
def cyl(name,pos,r,h,c,n=16,rot=None,b=0):return bev(cone(name,pos,r,r,h,c,n,rot),b)
def rod(name,p1,p2,r,c,n=10):
 a=Vector(p1);d=Vector(p2)-a
 return cyl(name,a+d*.5,r,max(d.length,1e-6),c,n,d.to_track_quat('Z','Y').to_euler())
def ball(name,pos,size,c,n=12,rot=None):
 rx,ry,rz=size if not isinstance(size,(float,int)) else (size,)*3
 m=max(3,n//2);vs=[(0,0,-rz)]
 for j in range(1,m):
  z=-cos(j*pi/m);r=sin(j*pi/m)
  vs.extend((rx*r*cos(i*tau/n),ry*r*sin(i*tau/n),rz*z) for i in range(n))
 vs.append((0,0,rz))
 fs=[(0,1+(i+1)%n,i+1) for i in range(n)]
 for j in range(m-2):
  k=j*n+1
  for i in range(n):
   a=k+i;d=k+(i+1)%n;fs.append((a,d,d+n,a+n))
 k=1+n*(m-2);fs.extend((k+i,k+(i+1)%n,len(vs)-1) for i in range(n))
 ob=mesh(name,vs,fs,c,True);ob.location=pos
 if rot is not None:ob.rotation_euler=rot
 return ob
def path(name,pts,r,c,n=8):
 data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=max(0,(n-4)//2);data.use_fill_caps=True
 sp=data.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,t in zip(sp.points,pts):p.co=(*t,1)
 return addob(name,data,c)
def ring(name,pos,R,r,c,rot=None,n=24):
 ob=path(name,[(R*cos(i*tau/n),R*sin(i*tau/n),0) for i in range(n)],r,c,8);ob.data.splines[0].use_cyclic_u=True;ob.location=pos
 if rot is not None:ob.rotation_euler=rot
 return ob
