"""town.py <template dir> <town.npz> <town.json> <reach.json>: the capital's new town (tools/mc/towngen.py) put into the
template in the place of the old one (r113). Run after castle.py, before lights.py.

Between the inner moat and the wall's road everything over the ground goes but the pads and guns that keep their places
(town.json "keep"); the new town's blocks are set. What the old houses' chests and barrels held is kept: put together like
with like and shared out by what a place is for (castle.py's way); a chest that was to be filled from a loot table hands
that table on. The townsfolk (as many as before, of the same trades) and the guard of the streets get their places in the
new town; those of the walls and gates stay. The seven power stands for the guards' electric guns go to the new squares.
"""
import sys, os, json, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import anvil, template_io, patch, castle
from anvil import Typed, val

POWER = [(16, 198), (-30, 214), (150, 100), (148, -18), (-148, 14), (-146, -112), (236, -218), (18, -146)]


def main():
    folder, npz, meta, reach = sys.argv[1:5]
    t = template_io.Template(folder)
    J = json.load(open(meta))
    L, Y0, IN = J['lim'], J['y0'], J['in']
    a = np.load(npz)['a']
    stats = collections.Counter()
    X, Z = np.meshgrid(range(-L, L + 1), range(-L, L + 1), indexing='ij')
    m, mn = np.maximum(abs(X), abs(Z)), np.minimum(abs(X), abs(Z))
    mask = (m >= IN) & ~((m < 142) & (mn <= 17))
    for x0, z0, x1, z1 in J['keep']:
        mask &= ~((X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1))
    inside = lambda x, z: -L <= x <= L and -L <= z <= L and mask[x + L, z + L]
    # ---- the old stock
    old, tables = [], collections.Counter()
    for x, y, z, be in t.block_entities_in(-L, L, Y0, 191, -L, L):
        if not inside(x, z) or y < 64 and not a[x + L, y - Y0, z + L]:
            continue
        if be.get('LootTable'):
            tables[be['LootTable']] += 1
        old += [i for i in be.get('Items') or [] if val(i['count']) > 0]
        stats['old block entities'] += 1
    want = collections.Counter()
    for i in old:
        want[i['id']] += val(i['count'])
    stock = castle.merge(old)
    stats['old stacks'], stats['stacks'], stats['loot tables'] = len(old), len(stock), sum(tables.values())
    # ---- the blocks: only those that are other than what is there
    names = [None] + [template_io.norm((n if ':' in n.split('[')[0] else 'minecraft:' + n)) for n in J['names'][1:]]
    names = [None if n is None else 'minecraft:air' if n.split('[')[0] in ('minecraft:cave_air', 'minecraft:structure_void') else n for n in names]
    for x in range(-L, L + 1):
        for z in range(-L, L + 1):
            if not mask[x + L, z + L]:
                continue
            col = a[x + L, :, z + L]
            for y in range(Y0, 192):
                v = col[y - Y0]
                if v:
                    stats['changed'] += t.set(x, y, z, names[v])
                elif y >= 64 and t.get(x, y, z) != 'minecraft:air':
                    t.set(x, y, z, 'minecraft:air'); stats['taken away'] += 1
    # every block entity of the old town goes, those under a like block of the new one too
    for x, y, z, be in t.block_entities_in(-L, L, 64, 191, -L, L):
        if inside(x, z):
            t.edited.setdefault((x >> 4, z >> 4), set()).add((x, y, z))
    for (x, y, z), i in J['be']:
        if inside(x, z) and i != 'minecraft:chest':
            t.set_be(x, y, z, {'id': i, 'keepPacked': Typed(1, 0)})
    # beds, campfires, lecterns and the like need theirs too
    NEED = {'_bed[': 'minecraft:bed', 'brewing_stand': 'minecraft:brewing_stand', 'lectern': 'minecraft:lectern', 'blast_furnace': 'minecraft:blast_furnace', 'smoker': 'minecraft:smoker', ':furnace': 'minecraft:furnace', 'campfire': 'minecraft:campfire',
            ':barrel': 'minecraft:barrel', 'decorated_pot': 'minecraft:decorated_pot', 'bell[': 'minecraft:bell', '_banner[': 'minecraft:banner', ':chest[': 'minecraft:chest'}
    need = {i: next((b for k, b in NEED.items() if n and k in n), None) for i, n in enumerate(names)}
    done = {tuple(p) for p, _ in J['be']}
    stocked = {(x, y, z) for _, x, y, z in J['stock']}
    has = np.isin(a, [i for i, b in need.items() if b])
    for i, k, j in zip(*np.nonzero(has)):
        x, y, z = int(i) - L, int(k) + Y0, int(j) - L
        if inside(x, z) and (x, y, z) not in done and (x, y, z) not in stocked:
            t.set_be(x, y, z, {'id': need[int(a[i, k, j])], 'keepPacked': Typed(1, 0)})
    # ---- the stock
    rnd = random.Random(1789)
    spots = collections.defaultdict(list)
    for th, x, y, z in J['stock']:
        if inside(x, z):
            spots[th].append((x, y, z))
    for v in spots.values():
        rnd.shuffle(v)
    home = spots['home']
    looted = home[:min(sum(tables.values()), len(home) * 2 // 3)]
    spots['home'] = home[len(looted):]
    where = {'kitchen': ['market', 'home'], 'library': ['library', 'home'], 'armoury': ['armoury', 'home'], 'treasury': ['store', 'home'], 'store': ['home', 'store', 'market']}
    fill = collections.defaultdict(list)
    turn = collections.Counter()
    for i in stock:
        th = castle.theme(i['id'])
        for _ in range(4000):
            ways = where[th]
            w = ways[turn[th] % len(ways)]; k = turn[th, w]
            turn[th] += 1; turn[th, w] += 1
            p = spots[w][k % len(spots[w])] if spots[w] else None
            if p and len(fill[p]) < 27:
                fill[p].append(i); break
        else:
            raise SystemExit('no room for the stock')
    got = collections.Counter()
    for th in spots:
        for p in spots[th]:
            its = []
            for n, i in enumerate(fill[p]):
                i = {k: v for k, v in i.items() if k != 'Slot'}
                i['Slot'] = Typed(1, n if len(fill[p]) > 13 else n * 2)
                its.append(i); got[i['id']] += val(i['count'])
            t.set_be(*p, {'id': t.get(*p).split('[')[0], 'Items': its, 'keepPacked': Typed(1, 0)}); stats['chests stocked'] += 1
    assert got == want, 'the stock is not the same: %s' % ((want - got) or (got - want))
    bag = [k for k, n in tables.items() for _ in range(n)]
    rnd.shuffle(bag)
    for p, k in zip(looted, bag):
        t.set_be(*p, {'id': t.get(*p).split('[')[0], 'LootTable': k, 'LootTableSeed': Typed(4, rnd.getrandbits(40)), 'keepPacked': Typed(1, 0)}); stats['chests of loot'] += 1
    # ---- the guards' power stands
    solid = castle.solid
    free = lambda x, y, z: not solid(t.get(x, y, z)) and not solid(t.get(x, y + 1, z)) and solid(t.get(x, y - 1, z))
    bare = lambda x, z: inside(x, z) and all(t.get(x, y, z) == 'minecraft:air' for y in range(65, 70)) and solid(t.get(x, 64, z))
    stands = []
    for x, z in POWER[:7]:
        best = min(((abs(u) + abs(w), x + u, z + w) for u in range(-14, 15) for w in range(-14, 15) if bare(x + u, z + w)), default=None)
        if not best:
            continue
        _, x, z = best
        t.set(x, 65, z, 'superbwarfare:charging_station[facing=north,show_range=false]'); t.set(x, 66, z, 'minecraft:hopper[enabled=true,facing=down]'); t.set(x, 67, z, 'minecraft:chest[facing=south,type=single,waterlogged=false]')
        coal = lambda s: {'id': 'minecraft:coal_block', 'count': 64, 'Slot': Typed(1, s)}
        t.set_be(x, 65, z, {'id': 'superbwarfare:charging_station', 'Energy': 2000000, 'FuelTick': 0, 'MaxFuelTick': 1600, 'ShowRange': Typed(1, 0), 'Items': [coal(0)]})
        t.set_be(x, 66, z, {'id': 'minecraft:hopper', 'Items': [], 'TransferCooldown': 0}); t.set_be(x, 67, z, {'id': 'minecraft:chest', 'Items': [coal(s) for s in range(4)]})
        stats['power stands'] += 1; stands.append((x, z))
    # ---- who lives where
    gp = os.path.join(folder, 'garrison.json')
    g = json.load(open(gp))
    town = [e for e in g['entries'] if e['role'] == 'VILLAGER' and inside(e['x'], e['z'])]
    street = [e for e in g['entries'] if e['role'] == 'GUARD' and e['post'] == 'street' and inside(e['x'], e['z'])]
    R = [tuple(p) for p in json.load(open(reach)) if inside(p[0], p[2]) and free(*p)]
    R = sorted(set(R)); rnd.shuffle(R)
    seen = collections.Counter(); order = []                           # spread: not all of one house's places before another's
    for p in R:
        k = (p[0] // 9, p[2] // 9); order.append((seen[k], rnd.random(), p)); seen[k] += 1
    order.sort()
    if len(order) < len(town):
        raise SystemExit('places for %d of %d' % (len(order), len(town)))
    for e, (_, _, p) in zip(town, order):
        e['x'], e['y'], e['z'] = p
    stats['townsfolk'], stats['of places'] = len(town), len(order)
    beat = [(s * 7, d * q) for q in (152, 176, 200, 224, 248, 266) for d in (-1, 1) for s in (-1, 1)] + [(d * q, s * 7) for q in (152, 176, 200, 224, 248, 266) for d in (-1, 1) for s in (-1, 1)] \
        + [(-178, 26), (178, -40), (-64, -152), (64, -147), (36, 178), (-36, 178), (212, 196), (-212, 196), (212, -196), (-212, -196)]
    for e, (x, z) in zip(street, beat):
        best = min(((abs(u) + abs(w), x + u, z + w) for u in range(-9, 10) for w in range(-9, 10) if inside(x + u, z + w) and free(x + u, 65, z + w)), default=None)
        e['x'], e['y'], e['z'] = best[1], 65, best[2]
        e['yaw'] = (0 if z > 0 else 180) if abs(z) > abs(x) else (-90 if x > 0 else 90)
        stats['street guards'] += 1
    watch = [e for e in g['entries'] if e['role'] == 'GUARD' and e['post'] == 'watch' and inside(e['x'], e['z'])]
    used = set()
    for n, e in enumerate(watch):                                       # the watch stands by the power stands, four to each
        x, z = stands[n // 4 % len(stands)]
        best = min(((abs(abs(u) + abs(w) - 3), rnd.random(), x + u, z + w) for u in range(-6, 7) for w in range(-6, 7) if abs(u) + abs(w) > 1 and inside(x + u, z + w) and free(x + u, 65, z + w) and (x + u, z + w) not in used), default=None)
        e['x'], e['y'], e['z'] = best[2], 65, best[3]; used.add(best[2:])
        stats['the watch'] += 1
    for e in g['entries']:                                              # the rest: none may stand in a wall now
        x, y, z = e['x'], e['y'], e['z']
        if e.get('vehicle') or not (-L - 4 <= x <= L + 4 and -L - 4 <= z <= L + 4) or not solid(t.get(x, y, z)) and not solid(t.get(x, y + 1, z)) and (solid(t.get(x, y - 1, z)) or not inside(x, z)):
            continue
        best = min(((abs(u) + abs(w) + 2 * abs(d), x + u, y + d, z + w) for u in range(-7, 8) for w in range(-7, 8) for d in range(-2, 3) if free(x + u, y + d, z + w)), default=None)
        print('moved', e['role'], e['post'], (x, y, z), best and best[1:])
        if best:
            e['x'], e['y'], e['z'] = best[1:]
    json.dump(g, open(gp, 'w'), indent=0)
    stats['chunks saved'] = t.save(folder)
    print(json.dumps(stats, indent=1))


if __name__ == '__main__':
    main()
