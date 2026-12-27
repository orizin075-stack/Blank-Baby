#!/bin/bash
# look.sh <file> <who> [times] [cols] [width]: a film made and seen, beside others
S=/tmp/claude-0/s/744839924422/scratchpad; cd "$(dirname "$0")"; timeout 110 python3 $1.py $S $2 2>&1 | tail -3; timeout 100 node stage.js $S/film_$2 $S/f_$2.png "$3" ${4:-7} ${5:-440} 2>&1 | grep -v "GL Driver"; true
