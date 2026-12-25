"""battery.py (r114, the user: "都市であると同時に戦略拠点兼防衛拠点だからだいぶ軍隊の砲台やら兵器やらあるよ 対空対地両方ね"): a field battery for each country, in its own stone: a low rampart with its firing step, two great guns
on their pads behind embrasures against what comes on the ground, a launcher between them, on the raised drum in the middle the close-in gun against what flies; the magazine under its own roof, racks of shells, the
country's flags at the way in. The guns look away from the town, one comes in from the town's side. Where the guns stand goes into growth/<country>/battery.json (realm/Realms.battery)."""
import importlib
import json
import os
from townkit import *  # noqa: F401,F403
from squares import MOD

X, Z_, A, B = 30, 24, 11, 8
GREAT, AA, TOW = 0, 1, 2
GUNS = ((-6, 2, -3, GREAT), (6, 2, -3, GREAT), (0, 3, 2, AA), (0, 1, -5, TOW))


def battery(P):
    k = importlib.import_module(MOD[P['dir']]).H('battery', P, 31); g = k.g; has = lambda *r: next(q for q in r if q in k.roles)
    W, T, F = Mat(has('stonew', 'wall')), Mat(has('trim')), Mat(has('base', 'trim')); wood = Mat(has('ridge', 'floor'))
    inn = lambda a, b: abs(a) <= A and abs(b) <= B and abs(a) + abs(b) <= 15
    ring = {(a, b) for a in range(-A, A + 1) for b in range(-B, B + 1) if inn(a, b) and not all(inn(a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1))}
    step = {(a, b) for a in range(-A, A + 1) for b in range(-B, B + 1) if inn(a, b) and (a, b) not in ring and any((a + i, b + j) in ring for i in (-1, 0, 1) for j in (-1, 0, 1))}
    gate = lambda a, b: b >= B - 1 and abs(a) <= 1
    for a in range(-A, A + 1):
        for b in range(-B, B + 1):
            if inn(a, b): g.set(X + a, 0, Z_ + b, '#trim' if (a, b) in ring else '#pave'); k.floors[(X + a, Z_ + b)] = 0
    order = sorted(ring, key=lambda q: math.atan2(q[1], q[0]))
    for i, (a, b) in enumerate(order):                                  # the rampart: a battered foot, the wall, a string, merlons
        if gate(a, b): continue
        x, z = X + a, Z_ + b; port = b < 0 and any(abs(a - q[0]) <= 1 and b < q[2] - 2 for q in GUNS[:2]) or b < 0 and abs(a) <= 1
        g.set(x, 1, z, F.b); g.set(x, 2, z, T.sb() if port else W.b)
        if port: continue
        if P['dir'] in ('folk_wa', 'folk_heian'): g.set(x, 3, z, '#roof|sb|bottom')       # (a wall under tiles: no teeth in Wa)
        else: g.set(x, 3, z, T.b if i % 4 < 2 else T.sb()); g.set(x, 4, z, T.sb()) if i % 4 < 2 else None
    for a, b in step:                                                   # the firing step behind it
        if b < B - 1 and not any(abs(a - q[0]) <= 2 and abs(b - q[2]) <= 2 for q in GUNS[:2]) and abs(a) > 1: g.set(X + a, 1, Z_ + b, T.sb('bottom') if (a, b) in {(s * (A - 1), 2) for s in (-1, 1)} else F.b)
    for s in (-1, 1):                                                   # the two pads
        for a in range(-2, 3):
            for b in range(-2, 3):
                g.set(X + s * 6 + a, 1, Z_ - 3 + b, T.b if max(abs(a), abs(b)) == 2 else '#pave')
        for a in (-1, 0, 1): g.set(X + s * 6 + a, 1, Z_, T.st('north'))
    for a in range(-3, 4):                                              # the drum of the gun that looks up
        for b in range(-3, 4):
            if math.hypot(a, b) > 3.3: continue
            g.set(X + a, 1, Z_ + 2 + b, F.b); g.set(X + a, 2, Z_ + 2 + b, T.b if math.hypot(a, b) > 2.4 else '#pave')
    for a in (-1, 0, 1): g.set(X + a, 2, Z_ + 5, T.st('north')); g.set(X + a, 1, Z_ + 5, F.b); g.set(X + a, 1, Z_ + 6, T.st('north'))
    # ---- the magazine: a back and a side of stone, posts, a roof of the country's; its chests and shells
    x0, x1, z0, z1 = X + 5, X + 9, Z_ + 2, Z_ + 5; log = k.log()
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in (1, 2, 3, 4): g.set(x, y, z, AIR)
            if x == x1 or z == z0: [g.set(x, y, z, W.b if y < 3 else T.b) for y in (1, 2, 3)]
            if (x, z) in ((x0, z0), (x0, z1), (x1, z0), (x1, z1)): [g.set(x, y, z, log) for y in (1, 2, 3)]
            g.set(x, 0, z, '#floor')
    for x in range(x0 - 1, x1 + 1):
        for z in range(z0, z1 + 1):
            g.set(x, 4, z, wood.b if x0 <= x else wood.sb('top'))
            if z0 <= z <= z1 and x0 <= x: g.set(x, 5, z, '#roof|sb|bottom' if 'roof' in k.roles else wood.sb())
    k.chest(x1 - 1, 1, z0 + 1, 'west'); k.chest(x1 - 1, 1, z0 + 2, 'west'); k.chest(x1 - 2, 1, z0 + 1, 'south')
    for x, y, z in ((x0 + 1, 1, z0 + 1), (x0 + 1, 2, z0 + 1), (x1 - 1, 1, z1)): g.set(x, y, z, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    g.set(x0 + 2, 3, z0 + 1, lantern(P['lamp'], True))
    # ---- the other corner: racks of shells, an anvil, a lamp; ready ammunition by each gun
    for x, z, n in ((X - 8, Z_ + 3, 2), (X - 8, Z_ + 4, 1), (X - 7, Z_ + 3, 1), (X - 9, Z_, 1), (X + 9, Z_, 1), (X - 3, Z_ - 5, 1), (X + 3, Z_ - 5, 1)):
        for y in range(1, n + 1):
            if g.empty(x, y, z): g.set(x, y, z, 'barrel[facing=%s,open=false]' % ('up' if y == n else 'south'), {'id': 'minecraft:barrel'})
    g.set(X - 6, 1, Z_ + 5, 'anvil[facing=east]'); g.set(X - 7, 1, Z_ + 5, 'smithing_table')
    for s in (-1, 1):                                                   # the country's flags at the way in
        x = X + s * 3; [g.set(x, y, Z_ + B, P['fence']) for y in range(4, 10)]; g.set(x, 3, Z_ + B, T.b)
        for q in (1, 2, 3): [g.set(x + s * q, y, Z_ + B, P['banner'] if q < 3 or y == 9 else AIR) for y in (8, 9)]
    for x, z in ((X - 4, Z_ + 5), (X - 9, Z_ + 2)): g.set(x, 1, z, P['fence']); g.set(x, 2, z, lantern(P['lamp']))
    for s in (-1, 1): g.set(X + s * (A - 1), 2, Z_ - 3, lantern(P['lamp']))
    k.work = ''; k.paint(); k.turn_corners(); connect(g); k.done = True
    if not k.dark: k.lit()
    k.start = (X, 1, Z_ + B); k.way_in = X
    return k


def marks(k):
    lo, hi = k.bounds()
    return dict(guns=[[X + a - int(lo[0]), y - int(lo[1]), Z_ + b - int(lo[2]), q] for a, y, b, q in GUNS], size=[int(hi[i] - lo[i] + 1) for i in range(3)])


def check(k):
    """What is wrong with it: a gun without its room, a chest out of reach."""
    g, bad = k.g, []
    for a, y, b, q in GUNS:
        r = 1 if q == TOW else 2
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                if not all(is_open(g.get(X + a + i, y + v, Z_ + b + j)) for v in (0, 1, 2)): bad.append('gun %s has no room at %s' % ((a, b), (i, j)))
                elif is_open(g.get(X + a + i, y - 1, Z_ + b + j)) and max(abs(i), abs(j)) < 2: bad.append('gun %s stands on nothing at %s' % ((a, b), (i, j)))
    R = k.reach()
    for (x, y, z), s in g.c.items():
        if s.startswith(('minecraft:chest', 'minecraft:barrel')) and not any((x + i, y + v, z + j) in R for i in (-1, 0, 1) for v in (-1, 0, 1) for j in (-1, 0, 1)): bad.append('a chest out of reach %s' % ((x, y, z),))
    return bad


if __name__ == '__main__':
    import subprocess, sys
    import grandlook
    col, out = sys.argv[1:3]; a = []
    for i, n in enumerate(grandlook.LAND):
        P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); k = battery(P); print(n, k.save(out), marks(k), check(k)[:4]); a.append('%s/growth/%s/battery.nbt@%d,0,%d' % (out, n, i % 5 * 26, i // 5 * 21))
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'), col, out + '/batteries.png', 'se:0.62'] + a + ['--size=1800x1000', '--ground=grass_block'])
