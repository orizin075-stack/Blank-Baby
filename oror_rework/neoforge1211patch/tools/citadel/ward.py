"""ward.py <template dir> <ward.json>: (r114) the wall of the castle's ward (tools/mc/wardgen.py) put into the capital's template in the place of the old one, whose black towers hid the palace. Run after castle.py, before town.py.

What the old wall's chests held (1,200 stacks) is kept: put together like with like and shared out over the new towers' chests. The wall of the town (axis 303) by the same way. The charging stands stay where they are, or step out of the new wall; the guards and tanks of the ward too."""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import template_io, castle
from anvil import Typed, val

OLD = ('polished_blackstone', 'deepslate', 'stone_brick', 'chain', 'lantern', 'gilded_blackstone', 'iron_bars', 'ladder', 'planks', 'fence', 'torch', 'chest', 'light')
HARD = ('polished_blackstone', 'deepslate', 'stone_brick', 'gilded_blackstone', 'iron_bars', 'ladder', 'chain')             # of these the old walls were; the lamps by the avenue are not
G = 64


def main():
    t = template_io.Template(sys.argv[1]); J = json.load(open(sys.argv[2])); cells = {(x, y + G, z): s for x, y, z, s in J['cells']}; stats = collections.Counter()
    AX, MOAT = J.get('axis', 115), J.get('moat', 122); IN, OUT = AX - 11, AX + 10; lim = AX + 18; ring = [(x, z) for x in range(-lim, lim + 1) for z in range(-lim, lim + 1) if max(abs(x), abs(z)) >= AX - 15]      # (the old towers' heads stood out over the moat as far as 130)
    block = lambda *p: t.get(*p).split('[')[0].split(':')[1]
    # ---- the stands: pad, station, hopper, chest
    stands = [(x, z) for x, y, z, be in t.block_entities_in(-lim, lim, 60, 80, -lim, lim) if 'charging_station' in be['id'] and max(abs(x), abs(z)) >= AX - 21 and 'charging' in t.get(x, y, z)]
    bes = {(x, y, z): be for x, y, z, be in t.block_entities_in(-lim, lim, 60, 140, -lim, lim) if max(abs(x), abs(z)) >= AX - 21}
    taken = {(x, z) for (x, y, z), s in cells.items() if G + 1 < y < G + 6 and s != 'minecraft:air'}; hold = {(x, z): [(t.get(x, y, z), bes.get((x, y, z))) for y in range(G + 1, G + 6)] for x, z in stands}; own = {(x, z) for x, z in stands}
    # ---- the old stock
    old = []
    for (x, y, z), be in bes.items():
        m = max(abs(x), abs(z))
        if m < AX - 15 or m > AX + 12 or y <= G or (x, z) in own: continue
        if be.get('Items'): old += [i for i in be['Items'] if val(i['count']) > 0]; stats['old chests'] += 1
    want = collections.Counter()
    for i in old: want[i['id']] += val(i['count'])
    stock = castle.merge(old); stats['old stacks'], stats['stacks'] = len(old), len(stock)
    # ---- the old wall goes, grass and water where it stood
    for x, z in ring:
        m, n = max(abs(x), abs(z)), min(abs(x), abs(z)); whole = IN <= m <= OUT
        for y in range(G + 1 if m <= AX + 12 else G + 4, G + 70):
            s = block(x, y, z)
            if s != 'air' and (whole or any(k in s for k in (OLD if m > OUT else HARD))) and not ((x, z) in own and y < G + 6): t.set(x, y, z, 'minecraft:air'); stats['taken away'] += 1
        if (x, z) in own or m > AX + 12: continue
        s = block(x, G, z)
        if any(k in s for k in (OLD if m >= IN else HARD)) or s == 'air': t.set(x, G, z, 'minecraft:water[level=0]' if m >= MOAT and n > 14 else 'minecraft:grass_block[snowy=false]' if n > 14 else 'minecraft:polished_andesite'); stats['ground mended'] += 1
    # ---- the new one
    for (x, y, z), s in cells.items():
        if (x, z) in own and (x, z) not in taken and G < y < G + 6: continue
        if s == 'minecraft:air' and y <= G: continue
        t.set(x, y, z, s); stats['blocks'] += s != 'minecraft:air'
        if y == G and s != 'minecraft:air':
            for q in range(G - 1, G - 7, -1):
                if block(x, q, z) in ('water', 'air'): t.set(x, q, z, 'minecraft:stone_bricks')
    for x, z in stands:
        spot = (x, z)
        near = lambda a, b: any((a + i, b + j) in taken for i in (-1, 0, 1) for j in (-1, 0, 1))
        if near(x, z):
            spot = min(((a - x) ** 2 + (b - z) ** 2, a, b) for a, b in ring if AX - 15 <= max(abs(a), abs(b)) <= AX - 5 and min(abs(a), abs(b)) > 11 and not near(a, b) and (a, b) not in own)[1:]; own.add(spot); stats['stands moved'] += 1; print('stand', (x, z), '->', spot)
        for i, (s, be) in enumerate(hold[(x, z)]):
            if spot != (x, z) and (x, G + 1 + i, z) not in cells: t.set(x, G + 1 + i, z, 'minecraft:air')
            if spot != (x, z) and s != 'minecraft:air':
                t.set(spot[0], G + 1 + i, spot[1], s)
                if be: t.set_be(spot[0], G + 1 + i, spot[1], {k: [{a: b for a, b in i.items() if a != 'Count'} for i in v] if k == 'Items' else v for k, v in be.items() if k not in ('x', 'y', 'z')})
    # ---- the stock
    spots = [(x, y + G, z) for x, y, z in J['stock']]; fill = collections.defaultdict(list); q = sorted(stock, key=lambda i: (castle.theme(i['id']), i['id'])); per = -(-len(q) // len(spots)); assert per <= 27, per
    for n, i in enumerate(q): fill[spots[n // per]].append(i)
    got = collections.Counter()
    for p in spots:
        its = []
        for n, i in enumerate(fill[p]): i = {k: v for k, v in i.items() if k != 'Slot'}; i['Slot'] = Typed(1, n); its.append(i); got[i['id']] += val(i['count'])
        assert 'chest' in block(*p), p; t.set_be(*p, {'id': 'minecraft:chest', 'Items': its, 'keepPacked': Typed(1, 0)}); stats['chests stocked'] += 1
    assert got == want
    # ---- who stands there
    gp = os.path.join(sys.argv[1], 'garrison.json'); g = json.load(open(gp)); solid = castle.solid; free = lambda x, y, z: not solid(t.get(x, y, z)) and not solid(t.get(x, y + 1, z)) and solid(t.get(x, y - 1, z))
    for e in g['entries']:
        x, y, z = e['x'], e['y'], e['z']; m = max(abs(x), abs(z))
        if not AX - 17 <= m <= AX + 15: continue
        r = 2 if e.get('post') == 'casemate' else 4 if e.get('vehicle') or e['role'] == 'TANK' else 0
        ok = lambda a, b, c: free(a, b, c) if not r else all(not solid(t.get(a + i, b + v, c + j)) for i in range(-r, r + 1) for j in range(-r, r + 1) for v in (0, 1, 2)) and all('water' not in t.get(a + i, b - 1, c + j) and solid(t.get(a + i, b - 1, c + j)) for i in range(-r, r + 1, 2) for j in range(-r, r + 1, 2))
        if ok(x, y, z): continue
        best = min(((abs(a) + abs(b) + 2 * abs(d), x + a, y + d, z + b) for a in range(-16, 17) for b in range(-16, 17) for d in range(-2, 3) if ok(x + a, y + d, z + b)), default=None)
        print('moved', e['role'], e.get('post'), (x, y, z), '->', best and best[1:])
        if best: e['x'], e['y'], e['z'] = best[1:]; stats['posts moved'] += 1
        else: raise SystemExit('no place for %s' % e)
    json.dump(g, open(gp, 'w'), indent=0); stats['chunks saved'] = t.save(sys.argv[1]); print(json.dumps(stats))


if __name__ == '__main__':
    main()
