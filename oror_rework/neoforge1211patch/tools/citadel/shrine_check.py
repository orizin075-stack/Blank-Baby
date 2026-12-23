"""python3 shrine_check.py <old structure dir> [god ...]: walks each holy ground as a player would, one trial after another: every
lever, fire, chest, the ways that open, the seal; and that nothing is open before its time."""
import gzip, os, sys, math
from concurrent.futures import ProcessPoolExecutor
import anvil, god_citadels as old, god_shrines as GS, shrine as Q, shrines, trials as X

LOW = ('torch', 'carpet', 'button', 'petals', 'short_grass', 'fern', 'tulip', 'allium', 'roots', 'fungus', 'dead_bush', 'lever', 'air', 'light[', 'sign', 'snow[', 'lily', 'wither_rose', 'rail', 'vine')


def tall(s):
    if s is None or s == Q.AIR: return 0
    n = s.split('[')[0].split(':')[1]
    if n in ('water', 'lava') or n == 'light': return 0
    if any(k in s for k in LOW) and 'block' not in n and 'planks' not in n: return 0
    if n.endswith(('_wall', '_fence')) or n == 'iron_bars' or n.endswith('_pane'): return 1.5
    if n.endswith('_slab') and 'type=bottom' in s or 'campfire' in n or n.endswith('stairs') and 'half=bottom' in s: return .5
    if 'candle' in n or 'skull' in n or n == 'chain' or 'lantern' in n and n != 'sea_lantern': return .5
    return 1


def flood(g, start, shut=(), doors=()):
    H = {p: tall(s) for p, s in g.c.items()}
    for p in doors: H[p] = 0
    for p in shut: H[p] = 1
    h = lambda x, y, z: H.get((x, y, z), 1 if y <= Q.G else 0)            # what is left out below is the land
    wet = lambda x, y, z: 'water' in (g.c.get((x, y, z)) or '')
    lad = lambda x, y, z: 'ladder' in (g.c.get((x, y, z)) or '')
    free = lambda x, y, z: h(x, y, z) <= .5 and h(x, y + 1, z) <= .1
    seen, todo = {start}, [start]
    while todo:
        x, y, z = todo.pop(); out = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, z + dz
            if not (0 <= a < Q.W and 0 <= b < Q.D): continue
            if free(a, y, b): out.append((a, y, b))
            elif free(a, y + 1, b) and h(x, y + 2, z) == 0 and h(a, y, b) <= 1: out.append((a, y + 1, b))
            if free(a, y, b) and h(a, y - 1, b) == 0 and y <= Q.G + 5 and 14 <= z <= 53 and (12 < x < 30 or 48 < x < 66):                  # a leap: three out, one up at the most
                for q in (2, 3, 4):
                    for s in range(-3, 4):
                        c, d = (x + dx * q, z + s) if dx else (x + s, z + dz * q)
                        if math.hypot(c - x, d - z) > 4.3 or not 14 <= d <= 53 or not (13 <= c <= 28 if x < 39 else 50 <= c <= 65): continue
                        if any(h(round(x + (c - x) * k / 4), y + 1, round(z + (d - z) * k / 4)) for k in (1, 2, 3)): continue
                        for up in (1, 0, -1, -2):
                            if free(c, y + up, d) and h(c, y + up - 1, d) >= .5 and h(x, y + 2, z) == 0:
                                out.append((c, y + up, d)); break
        if lad(x, y, z) or wet(x, y, z):
            for e in (1, -1):
                if free(x, y + e, z): out.append((x, y + e, z))
        if h(x, y + 1, z) == 0 and lad(x, y + 1, z): out.append((x, y + 1, z))
        for a, q, b in out:
            f = 0
            while q > 1 and h(a, q - 1, b) == 0 and h(a, q, b) == 0 and not wet(a, q - 1, b) and not lad(a, q, b) and f < 30: q -= 1; f += 1
            if (a, q, b) not in seen: seen.add((a, q, b)); todo.append((a, q, b))
    return seen


def cells(p, d):
    out = set()
    for i in range(0, len(d), 6):
        a = [p[k % 3] + d[i + k] for k in range(6)]
        for x in range(min(a[0], a[3]), max(a[0], a[3]) + 1):
            for y in range(min(a[1], a[4]), max(a[1], a[4]) + 1):
                for z in range(min(a[2], a[5]), max(a[2], a[5]) + 1): out.add((x, y, z))
    return out


def one(a):
    god, src = a
    n = anvil.read_nbt_typed(gzip.decompress(open(os.path.join(src, god + '_citadel.nbt'), 'rb').read()))
    seal, chests, spawners, dv = old.harvest(n)
    g, used = GS.build(god, chests, spawners)
    bad = []
    M = [(p, g.be[p]['NeoForgeData']['OrorGate']) for p in g.marks]
    tA, tB, first, boss, last = M
    near = lambda seen, p, r=4: any(abs(q[0] - p[0]) <= r and abs(q[1] - p[1]) <= r and abs(q[2] - p[2]) <= r and math.dist(p, (q[0], q[1] + 1, q[2])) <= r + .3 for q in seen)
    start = (Q.C, Q.G + 1, Q.D - 3)
    doors = {id(m): cells(m[0], m[1].get('Doors') or m[1].get('Door')) for m in M}
    if tA[1]['Kind'] == 'fight': pass
    shutall = set()
    for m in M:
        d = doors[id(m)] if m is not boss else set()
        shutall |= {c for c in d if (g.c.get(c) or Q.AIR) != Q.AIR and 'copper_bulb' not in (g.c.get(c) or '') or c in d and m in (first, last)}
    al = shutall
    s0 = flood(g, start, shutall, al)
    pts = lambda m, k: [tuple(m[0][q] + m[1][k][i + q] for q in range(3)) for i in range(0, len(m[1][k]), 3)]
    for m, w in ((tA, 'west'), (tB, 'east')):
        for k in ('Levers', 'Fires'):
            for p in pts(m, k) if k in m[1] else ():
                if not near(s0, p): bad.append('%s %s %s out of reach' % (w, k, p))
        if 'End' in m[1]:
            e = cells(m[0], m[1]['End'])
            if not (e & s0): bad.append(w + ' end out of reach')
    seal_ = (Q.C, Q.P + 1, Q.AZ)
    if near(s0, seal_, 5): bad.append('the seal is open from the start')
    room = cells(boss[0], boss[1]['Room'])
    if room & s0: bad.append('the great hall is open from the start')
    s1 = flood(g, start, shutall - doors[id(tA)] - doors[id(tB)], al)
    if room & s1: bad.append('the great hall opens without its hatch')
    if not any(29 < x < 49 and 14 < z < 28 and y == Q.G + 1 for x, y, z in s1): bad.append('the chamber is out of reach')
    s2 = flood(g, start, shutall - doors[id(tA)] - doors[id(tB)] - doors[id(first)], al)
    if not room & s2: bad.append('the great hall is out of reach')
    if near(s2, seal_, 5): bad.append('the seal is open before the guardian fell')
    s3 = flood(g, start, set(), al)
    if not near(s3, seal_, 3): bad.append('the seal is out of reach')
    for p in used:
        if 'chest' in g.c[p] and not near(s3, p, 3): bad.append('chest %s out of reach' % (p,))
    clear = all(tall(g.c.get((x, y, z))) == 0 for x in range(Q.C - 5, Q.C + 6) for z in range(Q.AZ - 5, Q.AZ + 6) for y in range(Q.P + 2, Q.P + 14))
    if not clear: bad.append('no room over the seal')
    c = sum('chest[' in s for s in g.c.values()); sp = sum(s == 'minecraft:spawner' for s in g.c.values())
    if (c, sp) != (11, 8): bad.append('%d chests %d lairs' % (c, sp))
    return god, tA[1]['Kind'], tB[1]['Kind'], len(s0), len(s3), bad


if __name__ == '__main__':
    src, want = sys.argv[1], sys.argv[2:] or sorted(shrines.GODS)
    with ProcessPoolExecutor(4) as p:
        R = list(p.map(one, [(k, src) for k in want]))
    for r in R:
        if r[-1]: print(r)
    print(len(R), 'walked,', sum(not r[-1] for r in R), 'whole')
