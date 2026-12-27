#!/bin/bash
# go.sh <script> <key=value...>: one piece, in Blender without its window
cd "$(dirname "$0")"; "${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}" -b --factory-startup -P "$1" -- "${@:2}" 2>&1 | grep -E "^mesh|^render|rror:"
