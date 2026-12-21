"""Pictures and manifest for the turnable homepage, from rot/render_rot.py output.

usage:  python3 rot/make_frames.py SRC_DIR          (SRC_DIR holds f00.png ... f20.png and f00.json ... f20.json)
writes  renders/rot/drag/fNN.jpg   shown while the city turns (at most 1920 px wide, JPEG quality 80)
        renders/rot/full/fNN.jpg   shown once it stops (as rendered, JPEG quality 85)
        renders/rot/frames.json    the angles, and per frame the plate anchors and the TALKS screen box (1440 x 900 frame)
then rebuild the prototype:  python3 proto/build_proto.py
"""
import json, os, sys, time

AZMIN, STEP, N = -30.0, 2.5, 21          # same as render_rot.py
CY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CY)
from imgtools import size, to_jpeg   # macOS sips, or Pillow elsewhere
R = os.path.join(CY, 'renders', 'rot')
SRC = os.path.abspath(sys.argv[1])


for d in ('drag', 'full'):
    os.makedirs(os.path.join(R, d), exist_ok=True)
anchors, talks, sizes = [], [], set()
for i in range(N):
    png, js = f'{SRC}/f{i:02d}.png', f'{SRC}/f{i:02d}.json'
    a = json.load(open(js))
    talks.append(a.pop('_talks'))
    anchors.append(a)
    sizes.add(size(png))
    to_jpeg(png, os.path.join(R, 'full', f'f{i:02d}.jpg'), 85)
    to_jpeg(png, os.path.join(R, 'drag', f'f{i:02d}.jpg'), 80, 1920)
assert len(sizes) == 1, sizes
man = {'az0': AZMIN, 'step': STEP, 'n': N, 'size': list(sizes.pop()), 'v': time.strftime('%m%d%H%M%S'),
       'anchors': anchors, 'talks': talks}
json.dump(man, open(os.path.join(R, 'frames.json'), 'w'))
mb = lambda d: sum(os.path.getsize(os.path.join(R, d, f)) for f in os.listdir(os.path.join(R, d)) if f.endswith('.jpg')) / 1e6
print(f'frames.json: {N} frames from {SRC}, source {man["size"][0]} x {man["size"][1]}; '
      f'drag set {mb("drag"):.1f} MB, full set {mb("full"):.1f} MB')
