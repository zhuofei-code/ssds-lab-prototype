# Blender driver for floor 1. Usage (Blender 4.5): blender -b --factory-startup -P main.py -- [preview|final]
import sys, json
from pathlib import Path
BASEDIR = Path(__file__).resolve().parent
exec(compile((BASEDIR / 'lib.py').read_text(), 'lib.py', 'exec'))
exec(compile((BASEDIR / 'hall.py').read_text(), 'hall.py', 'exec'))
exec(compile((BASEDIR / 'toon.py').read_text(), 'toon.py', 'exec'))
from bpy_extras.object_utils import world_to_camera_view
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
final = 'final' in args
parts = hall(); vista_far()
glass_on = mat('F6C35A', emit=2.)
toon_scene(sc); toon_material(glass_on)
glass_off = parts['glass'].data.materials[0]
for ls in sc.view_layers[0].freestyle_settings.linesets:
    ls.linestyle.thickness = (2.3 if ls.name == 'Ink' else 1.2) * (1 if final else .5)
cam = addob('Floor 1 camera', bpy.data.cameras.new('Lens'), None, (0, -15.5, 3.6)); sc.camera = cam
cam.data.lens = 35; cam.data.sensor_width = 36
cam.rotation_euler = (Vector((0, 2.6, 3.3)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 100 if final else 50
bpy.context.view_layer.update()
out = BASEDIR / 'out'; out.mkdir(exist_ok=True)
hot = {}
for k, pts in HOT.items():
    hot[k] = [[round(v.x, 5), round(1 - v.y, 5)] for v in (world_to_camera_view(sc, cam, Vector(p)) for p in pts)]
(out / 'hotspots.json').write_text(json.dumps(hot, indent=1))
def tree(o): return [o] + list(o.children_recursive)
def state(lamp, door):
    parts['glass'].data.materials[0] = glass_on if lamp else glass_off
    for o in (parts['glow'], parts['pool']): o.hide_render = not lamp
    for leaf in parts['shut']:
        for o in tree(leaf): o.hide_render = bool(door)
    for leaf in parts['opened']:
        for o in tree(leaf): o.hide_render = not door
sc.render.image_settings.file_format = 'WEBP' if final else 'PNG'
if final: sc.render.image_settings.quality = 90
todo = [(0, 0), (1, 0), (0, 1), (1, 1)] if final or 'all' in args else [(0, 0)]
for lamp, door in todo:
    state(lamp, door)
    sc.render.filepath = str(out / (f'L1-{lamp}{door}' + ('.webp' if final else '.png')))
    bpy.ops.render.render(write_still=True); print('rendered', lamp, door, flush=True)
if 'save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=str(out / 'floor1.blend'), compress=True)
