#!/bin/bash
# Render the painted city.  usage:  ./render.sh MODE W H SPP OUT   (MODE = home | under | top; OUT is relative to this folder)
# Extra settings go in front as environment variables, e.g.  MODS=10,20 FOG=.006 ./render.sh home 960 600 24 tests/p.png
# Blender 4.5: set BLENDER to its path if `blender` is not on your PATH,
# e.g. BLENDER=/Applications/Blender.app/Contents/MacOS/Blender ./render.sh home 960 600 24 tests/p.png
B="${BLENDER:-blender}"
cd "$(dirname "$0")"
mkdir -p "$(dirname "$5")"
STYLE=paint "$B" -b --factory-startup --python city.py -- "$1" "$2" "$3" "$4" "$(cd "$(dirname "$5")" && pwd)/$(basename "$5")" 2>&1 | grep -E "Error|Traceback|File \"|MODULE|RENDERED|Exception|FAILED" | grep -v "^$" | head -40
