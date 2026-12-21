"""Small image helpers for the build scripts: picture size and PNG -> JPEG.

Uses the `sips` tool that comes with macOS when it is there, otherwise Pillow (pip install pillow).
"""
import re
import shutil
import subprocess


def _pillow():
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit('Converting pictures needs macOS (sips) or Pillow: pip install pillow')
    return Image


def size(path):
    """(width, height) in pixels."""
    if shutil.which('sips'):
        o = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', path], capture_output=True, text=True).stdout
        return int(re.search(r'pixelWidth: (\d+)', o).group(1)), int(re.search(r'pixelHeight: (\d+)', o).group(1))
    with _pillow().open(path) as im:
        return im.size


def to_jpeg(src, dst, quality, max_width=None):
    """Write src (an opaque PNG) to dst as a JPEG; scale it down to max_width if it is wider."""
    w, h = size(src)
    if shutil.which('sips'):
        cmd = ['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', str(quality)]
        if max_width and w > max_width:
            cmd += ['-Z', str(max_width)]
        subprocess.run(cmd + [src, '--out', dst], check=True, capture_output=True)
        return
    Image = _pillow()
    with Image.open(src) as im:
        im = im.convert('RGB')
        if max_width and w > max_width:
            im = im.resize((max_width, round(h * max_width / w)), Image.LANCZOS)
        im.save(dst, 'JPEG', quality=quality)
