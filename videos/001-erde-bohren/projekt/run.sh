cd /tmp/claude-0/s/965082987487/scratchpad/film
for i in 1 2 3; do ../tools/v/bin/python -W ignore shots.py full frames "$1" >> "$2" 2>&1 && break; done
