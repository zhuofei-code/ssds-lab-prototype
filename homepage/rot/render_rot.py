"""Render the painted homepage city from a row of camera angles, for the turnable homepage.

Each frame i: OUT/fNN.png and OUT/fNN.json (plate anchors in the 1440 x 900 frame, plus "_talks", the TALKS screen box).
Angle of frame i = AZMIN + i * STEP degrees (city.py's AZ: 0 = the approved view, + = camera moves to the right).
Same scene and settings as ./render.sh; only the camera azimuth changes.
city.py writes ui/anchors-home-paint.json on every render: rot/pre.py sends that write to the frame's JSON instead,
and this script stops if the ui file changes anyway.

usage:  python3 rot/render_rot.py W H SPP OUTDIR [FIRST LAST]
  dev frames:    python3 rot/render_rot.py 1440 900 24 renders/rot/dev
  final frames:  python3 rot/render_rot.py 2880 1800 160 renders/rot/png      (about 5 min a frame)
then:           python3 rot/make_frames.py <OUTDIR>
"""
import hashlib, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CY = os.path.dirname(HERE)
B = os.environ.get('BLENDER') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'   # Blender 4.5
AZMIN, STEP, N = -30.0, 2.5, 21

W, H, SPP, OUT = sys.argv[1:5]
FIRST, LAST = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, N - 1)
OUT = os.path.abspath(OUT)
os.makedirs(OUT, exist_ok=True)
UI = os.path.join(CY, 'ui', 'anchors-home-paint.json')
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
H0 = sha(UI)

for i in sorted(range(FIRST, LAST + 1), key=lambda i: abs(AZMIN + i * STEP)):   # front view first
    az = AZMIN + i * STEP
    png, js = f'{OUT}/f{i:02d}.png', f'{OUT}/f{i:02d}.json'
    env = dict(os.environ, STYLE='paint', AZ=str(az), ROT_ANCH=js)
    t = time.time()
    r = subprocess.run([B, '-b', '--factory-startup', '--python', f'{HERE}/pre.py', '--python', f'{CY}/city.py',
                        '--python', f'{HERE}/post.py', '--', 'home', W, H, SPP, png],
                       cwd=CY, env=env, capture_output=True, text=True)
    ok = os.path.exists(png) and os.path.exists(js) and 'RENDERED' in r.stdout and 'TALKS' in r.stdout
    bad = [l for l in (r.stdout + r.stderr).splitlines() if 'Traceback' in l or 'Error' in l][:5]
    print(f'f{i:02d} az={az:+.1f} {"ok" if ok else "FAILED"} {time.time() - t:.0f} s', *bad, sep='\n  ', flush=True)
    if sha(UI) != H0:
        print('ui/anchors-home-paint.json changed: stopping', flush=True)
        sys.exit(1)
print('done', flush=True)
