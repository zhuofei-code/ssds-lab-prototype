# Runs inside Blender after city.py has rendered a turned frame (see render_rot.py).
# Adds "_talks" to the frame's anchor JSON: the box of the TALKS screen (city.py: 'Screen frame', centre (28, 24.3, 7.0),
# size 13.2 x 0.3 x 7.8, plus the painted bulb border) in the 1440 x 900 frame, so the Events card can keep clear of it.
import bpy, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sc = bpy.context.scene
cam = sc.camera
xs, ys = [], []
for x in (21.1, 34.9):
    for y in (24.0, 24.5):
        for z in (2.8, 11.2):
            v = world_to_camera_view(sc, cam, Vector((x, y, z)))
            xs.append(v.x * 1440)
            ys.append((1 - v.y) * 900)
out = os.environ['ROT_ANCH']
d = json.load(open(out))
d['_talks'] = [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]
json.dump(d, open(out, 'w'), indent=1)
print('TALKS', d['_talks'], flush=True)
