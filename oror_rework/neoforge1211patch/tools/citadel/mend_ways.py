"""python3 mend_ways.py <structure_packed dir>: (r113) the ways out that were missing. The dungeons' stairs that a room carved later had cut short
(the palace of swords' spiral, the theatre's stair to its stage cellar) get their steps back; ditches, moats and pits one could only fall into
get ladders up their walls (walk_back.py finds where)."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from osb_edit import Osb
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
WET = ('minecraft:water',)


def ladders(name, start, piece):
    env = dict(os.environ, LADDERS='1'); out = subprocess.run([sys.executable, os.path.join(HERE, 'walk_back.py'), D, name, start], env=env, capture_output=True, text=True).stdout
    L = [l.split()[1:] for l in out.splitlines() if l.startswith('LADDER')]; O = {}
    for x, y, z, f, wet in L:
        x, y, z = int(x), int(y), int(z); p, a, b = piece(x, z)
        o = O.get(p) or O.setdefault(p, Osb(os.path.join(D, p + '.osb')))
        w = (o.get(a, y, b) or '').startswith(WET)
        o.set(a, y, b, 'minecraft:ladder[facing=%s,waterlogged=%s]' % (f, 'true' if w else 'false'))
    for o in O.values(): o.save()
    return name, len(L), [l.strip()[:120] for l in out.splitlines() if 'no wall' in l]


o = Osb(os.path.join(D, 'sword_sanctum.osb')); n = 0
for dx, y, dz in ((-1, 23, -2), (-1, 23, -3), (0, 24, -2), (0, 24, -3), (1, 25, -2), (1, 25, -3)):
    if 'air' in (o.get(40 + dx, y, 54 + dz) or ''): o.set(40 + dx, y, 54 + dz, 'minecraft:polished_diorite'); n += 1
if n: o.save()
print('sword_sanctum', n, 'steps')
o = Osb(os.path.join(D, 'tragedy_theatre.osb')); n = 0; st = o.get(48, 20, 27)
for x in (48, 49, 50):
    for y, z in ((19, 28), (18, 29)):
        if 'air' in (o.get(x, y, z) or ''): o.set(x, y, z, st); n += 1
if n: o.save()
print('tragedy_theatre', n, 'steps', st)
# the kingdom's two gate towers: the door is three blocks over the floor of the room under it, its stair one step long
for f, xs in (('royal036/kingdom_0_0.osb', (59, 58, 57, 56)), ('royal036/kingdom_1_0.osb', (197 - 128, 198 - 128, 199 - 128, 200 - 128))):
    o = Osb(os.path.join(D, f)); n = 0
    for z in (66, 67, 68):
        st = o.get(xs[0], 68, z)
        if not st or 'stairs' not in st: print('no stair', f, z, st); continue
        for k in (1, 2, 3):
            if (o.get(xs[k], 68 - k, z) or 'air') == 'air' or 'void' in o.get(xs[k], 68 - k, z): o.set(xs[k], 68 - k, z, st); n += 1
    if n: o.save()
    print(f, n, 'steps')
one = lambda n: lambda x, z: (n, x, z)
J = [('tragedy_theatre', '40,31,76', one('tragedy_theatre')), ('royal033/villager_fortress', '64,19,120', one('royal033/villager_fortress')),
     ('royal033/illager_fortress', '72,19,136', one('royal033/illager_fortress')), ('kingdom', '128,53,232', lambda x, z: ('royal036/kingdom_%d_%d' % (x // 128, z // 128), x % 128, z % 128))]
with ThreadPoolExecutor(4) as e:
    for r in e.map(lambda a: ladders(*a), J): print(*r)
