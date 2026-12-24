"""keepwalk.py <country> ...: a castle walked with housekit's own feet: which chests are out of reach, where one falls in and cannot get out again."""
import sys, housekit, castlelook
from housekit import *  # noqa: F401,F403
for n in sys.argv[1:]:
    P = dict(castlelook.LAND[n]); P['dir'] = n; p = castlelook.ALL[n](P); b = Home.__new__(Home); b.p, b.g, b.P = p, p.g, P; g = p.g
    zs = max(z for (x, y, z) in g.c if y == 0); b.start = (27, 1, zs); R = b.reach()
    for (x, y, z), s in sorted(g.c.items()):
        if s.startswith('minecraft:chest') and not any((x + a, y + c, z + d) in R for a in (-1, 0, 1) for c in (-1, 0, 1) for d in (-1, 0, 1)):
            print(n, 'chest out of reach', (x, y, z), 'around:', {k: name(g.get(x + dx, y, z + dz)) for k, (dx, dz) in DIRS.items()}, 'over', name(g.get(x, y + 1, z)))
        if s.startswith('minecraft:ladder') and (x, y, z) not in R and g.get(x, y - 1, z) and 'ladder' not in g.get(x, y - 1, z):
            print(n, 'ladder not climbed from', (x, y, z), {k: name(g.get(x + dx, y, z + dz)) for k, (dx, dz) in DIRS.items()}, 'below', name(g.get(x, y - 1, z)))
    print(n, 'cells', len(R), 'top', max(y for x, y, z in R), 'throne', any(name(s) in ('gold_block', 'gilded_blackstone') and any((x + a, y + c, z + d) in R for a in range(-3, 4) for c in (-1, 0, 1, -2) for d in range(-3, 4)) for (x, y, z), s in g.c.items() if z < 26))
