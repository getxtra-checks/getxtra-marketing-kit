#!/bin/bash
set -e
cd "$(dirname "$0")"
export HOME="$(pwd)/local-home" XDG_CONFIG_HOME="$(pwd)/local-home/.config" XDG_CACHE_HOME="$(pwd)/blender-cache" BLENDER_USER_CONFIG="$(pwd)/blender-config" BLENDER_USER_SCRIPTS="$(pwd)/scripts" MPFB_LOCAL_HOME="$(pwd)/mpfb-user"
blender -b -t 8 --python realism_lighting_qa.py -- "$@"

