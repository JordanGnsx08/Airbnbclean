#!/bin/bash
# r.sh <dir> <times> : quick stills
cd "$(dirname "$0")" && NODE_PATH=$(npm root -g) node render.mjs "$@"
