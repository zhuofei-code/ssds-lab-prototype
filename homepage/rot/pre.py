# Runs inside Blender before city.py (see render_rot.py).
# city.py writes the default-camera plate anchors to ui/anchors-home-paint.json on every render; the approved
# pages use that file, so for the turned frames the write goes to the frame's own JSON ($ROT_ANCH) instead.
import builtins, os

_open = builtins.open
_TARGET = os.environ['ROT_ANCH']


def _open_redirect(file, mode='r', *a, **k):
    if isinstance(file, str) and file.endswith('/ui/anchors-home-paint.json') and ('w' in mode or 'a' in mode):
        file = _TARGET
    return _open(file, mode, *a, **k)


builtins.open = _open_redirect
