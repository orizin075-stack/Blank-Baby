"""belt.py <template dir> <belt.npz> <belt.json>: the capital's outer belt (tools/mc/beltgen.py) put into the template
(r113). Run after town.py, before lights.py. In each building's rectangle everything over the ground goes but what is held
(the tanks' floors with their stations and stores); elsewhere only the new blocks are set. The stock is kept as town.py
keeps it; who has his post in a new wall stands beside it.
"""
import sys, os, json, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import template_io, castle
from anvil import Typed, val


def main():
    folder, npz, meta = sys.argv[1:4]
    t = template_io.Template(folder)
    J = json.load(open(meta))
    L, Y0, a = J['lim'], J['y0'], np.load(npz)['a']
    stats = collections.Counter()
    held = lambda x, y, z: any(p <= x <= s and q <= y <= u and r <= z <= v for p, q, r, s, u, v in J['hold'])
    over = lambda x, y, z: y >= 65 and any(p <= x <= r and q <= z <= s for p, q, r, s in J['rects']) and not held(x, y, z)
    new = lambda x, y, z: abs(x) <= L and abs(z) <= L and Y0 <= y < Y0 + a.shape[1] and a[x + L, y - Y0, z + L]
    old, tables = [], collections.Counter()
    for x, y, z, be in t.block_entities_in(-L, L, Y0, 191, -L, L):
        if not (over(x, y, z) or new(x, y, z)):
            continue
        if be.get('LootTable'):
            tables[be['LootTable']] += 1
        old += [i for i in be.get('Items') or [] if val(i['count']) > 0]; stats['old block entities'] += 1
        t.edited.setdefault((x >> 4, z >> 4), set()).add((x, y, z))
    want = collections.Counter()
    for i in old:
        want[i['id']] += val(i['count'])
    stock = castle.merge(old)
    names = [None] + [template_io.norm(n if ':' in n.split('[')[0] else 'minecraft:' + n) for n in J['names'][1:]]
    names = [None if n is None else 'minecraft:air' if n.split('[')[0] in ('minecraft:cave_air', 'minecraft:structure_void') else n for n in names]
    for x0, z0, x1, z1 in J['rects']:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(65, 192):
                    if not new(x, y, z) and not held(x, y, z) and t.get(x, y, z) != 'minecraft:air':
                        t.set(x, y, z, 'minecraft:air'); stats['taken away'] += 1
    for i, k, j in zip(*np.nonzero(a)):
        stats['changed'] += t.set(int(i) - L, int(k) + Y0, int(j) - L, names[a[i, k, j]])
    NEED = {'_bed[': 'minecraft:bed', 'lectern': 'minecraft:lectern', 'blast_furnace': 'minecraft:blast_furnace', 'smoker': 'minecraft:smoker', ':barrel': 'minecraft:barrel', '_banner[': 'minecraft:banner', ':chest[': 'minecraft:chest'}
    need = {i: next((b for k, b in NEED.items() if n and k in n), None) for i, n in enumerate(names)}
    stocked = {(x, y, z) for _, x, y, z in J['stock']}
    for i, k, j in zip(*np.nonzero(np.isin(a, [i for i, b in need.items() if b]))):
        p = (int(i) - L, int(k) + Y0, int(j) - L)
        if p not in stocked:
            t.set_be(*p, {'id': need[int(a[i, k, j])], 'keepPacked': Typed(1, 0)})
    rnd = random.Random(1789)
    spots = [(x, y, z) for _, x, y, z in J['stock']]
    arms = [(x, y, z) for th, x, y, z in J['stock'] if th == 'armoury']
    rnd.shuffle(spots); rnd.shuffle(arms)
    for p in arms[:len(arms) // 2]:                                     # an arsenal with something in it: the forts' own table
        t.set_be(*p, {'id': t.get(*p).split('[')[0], 'LootTable': 'oror_supreme_bosses:chests/fort_armory', 'LootTableSeed': Typed(4, rnd.getrandbits(40)), 'keepPacked': Typed(1, 0)}); stats['arsenal chests'] += 1
    spots = [p for p in spots if p not in set(arms[:len(arms) // 2])]
    bag = [k for k, n in tables.items() for _ in range(n)]
    for p, k in zip(spots, bag[:len(spots) * 2 // 3]):
        t.set_be(*p, {'id': t.get(*p).split('[')[0], 'LootTable': k, 'LootTableSeed': Typed(4, rnd.getrandbits(40)), 'keepPacked': Typed(1, 0)}); stats['chests of loot'] += 1
    spots = spots[min(len(bag), len(spots) * 2 // 3):]
    fill = collections.defaultdict(list)
    for n, i in enumerate(stock):
        fill[spots[n % len(spots)]].append(i)
    got = collections.Counter()
    for p in spots:
        assert len(fill[p]) <= 27, 'no room'
        its = []
        for n, i in enumerate(fill[p]):
            i = {k: v for k, v in i.items() if k != 'Slot'}; i['Slot'] = Typed(1, n if len(fill[p]) > 13 else n * 2)
            its.append(i); got[i['id']] += val(i['count'])
        t.set_be(*p, {'id': t.get(*p).split('[')[0], 'Items': its, 'keepPacked': Typed(1, 0)}); stats['chests stocked'] += 1
    assert got == want, (want - got) or (got - want)
    gp = os.path.join(folder, 'garrison.json')
    g = json.load(open(gp))
    solid = castle.solid
    free = lambda x, y, z: not solid(t.get(x, y, z)) and not solid(t.get(x, y + 1, z)) and solid(t.get(x, y - 1, z))
    for e in g['entries']:
        x, y, z = e['x'], e['y'], e['z']
        if e.get('vehicle') or max(abs(x), abs(z)) < 300 or not solid(t.get(x, y, z)) and not solid(t.get(x, y + 1, z)):
            continue
        best = min(((abs(u) + abs(w) + 2 * abs(d), x + u, y + d, z + w) for u in range(-7, 8) for w in range(-7, 8) for d in range(-2, 3) if free(x + u, y + d, z + w)), default=None)
        print('moved', e['role'], e['post'], (x, y, z), best and best[1:])
        if best:
            e['x'], e['y'], e['z'] = best[1:]
    json.dump(g, open(gp, 'w'), indent=0)
    stats['old stacks'], stats['stacks'], stats['loot tables'] = len(old), len(stock), sum(tables.values())
    stats['chunks saved'] = t.save(folder)
    print(json.dumps(stats, indent=1))


if __name__ == '__main__':
    main()
