#!/usr/bin/env sh
# Usage: BLENDER=/path/to/blender sh rebuild.sh [--preview] [--samples 48]
set -eu
cd "$(dirname "$0")"
"${BLENDER:-blender}" -b --factory-startup --python-exit-code 7 --python build_blender.py -- "$@"
"${BLENDER:-blender}" -b --factory-startup --python-exit-code 7 --python verify_blender.py
