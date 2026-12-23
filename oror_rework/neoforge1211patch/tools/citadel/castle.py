"""castle.py <template dir> <castle.nbt> <castle.json>: the new royal castle (tools/mc/capitalgen.py) put into the capital's
template, in the place of the old one (r113).

Everything from the town's ground up within the platform's square goes; what the castle's template writes is set, with its
own block entities; under the ground only what it writes. The stock of every chest that stood there (564 of them, 2,916
stacks) is kept: put together by kind, like with like up to its stack, and shared out over the new castle's chests by what
each room is for. The garrison's posts 'throne' and 'keep' are the new ones; anyone else whose post is now in a wall or
over a drop stands on the nearest free spot.
"""
import sys, os, json, gzip, collections, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anvil, template_io
from anvil import Typed, val

R = 93                          # the square cleared; the steps' ways beyond it are in the template
CONTAINER = ('chest', 'barrel')
FOOD = ('bread', 'beef', 'potato', 'apple', 'mutton', 'carrot', 'pie', 'cake', 'honey', 'porkchop', 'chicken', 'cookie', 'stew', 'soup', 'milk', 'melon', 'sugar', 'wheat', 'fish', 'cod', 'salmon', 'berries')
ARMS = ('arrow', 'sword', 'bow', 'shield', 'helmet', 'chestplate', 'leggings', 'boots', 'ammo', 'axe', 'armor', 'superbwarfare', 'tacz', 'trident', 'mace', 'elytra', 'potion', 'spear', 'coal', 'gunpowder', 'tnt')
BOOKS = ('book', 'paper', 'ink', 'essence', 'experience', 'lapis', 'scroll', 'spell', 'mana', 'sands', 'rune', 'pearl', 'map')
RICH = ('gold', 'diamond', 'emerald', 'netherite', 'star', 'gem', 'dragon', 'totem', 'neodymium', 'silver', 'crystal', 'orb', 'heart', 'shard', 'darkness', 'godforged', 'relic', 'beacon', 'warp', 'bloom', 'dew')


def theme(i):
    n = i.split(':')[1]
    if 'golden_apple' in n or 'golden_carrot' in n or 'enchanted_book' in n:
        return 'treasury' if 'enchanted_golden' in n or 'enchanted_book' in n else 'kitchen'
    for t, words in (('kitchen', FOOD), ('armoury', ARMS), ('treasury', RICH), ('library', BOOKS)):
        if any(w in i for w in words):
            return t
    return 'store'


ONE = ('sword', 'bow', 'shield', 'helmet', 'chestplate', 'leggings', 'boots', '_axe', 'pickaxe', 'shovel', 'hoe', 'elytra', 'totem', 'potion', 'enchanted_book', 'cake', 'stew', 'soup', 'trident', 'mace')
SIXTEEN = ('ender_pearl', 'honey_bottle', 'egg', 'snowball', 'sign', 'banner', 'bucket')


def most(i, had):
    n = i.split(':')[1]
    if not i.startswith('minecraft:'):
        return max(had, 1)                                   # another mod's: never more than one stack had
    if any(n == w or n.endswith(w) for w in ONE):
        return max(1, had)
    if any(w in n for w in SIXTEEN):
        return max(16, had)
    return max(64, had) if had <= 64 else had


def merge(items):
    """The stacks put together: same item, same components, up to what one stack holds."""
    by = collections.OrderedDict()
    for it in items:
        k = (it['id'], json.dumps(plain(it.get('components') or {}), sort_keys=True, default=str))
        e = by.setdefault(k, [it, 0, 0])
        e[1] += val(it['count']); e[2] = max(e[2], val(it['count']))
    out = []
    for (i, _), (it, total, had) in by.items():
        m = most(i, had)
        while total > 0:
            n = min(m, total); total -= n
            s = {k: v for k, v in copy.deepcopy(it).items() if k != 'Count'}; s['count'] = Typed(3, n)
            out.append(s)
    return out


def plain(o):
    if isinstance(o, Typed):
        return plain(o.v)
    if isinstance(o, dict):
        return {k: plain(v) for k, v in o.items()}
    if isinstance(o, list):
        return [plain(v) for v in o]
    return o


SOFT = ('air', 'carpet', 'torch', 'lantern', 'button', 'pressure_plate', 'sign', 'banner', 'tulip', 'daisy', 'orchid', 'allium', 'bluet', 'cornflower', 'lily_of', 'poppy', 'dandelion', 'short_grass', 'tall_grass', 'fern', 'vine', 'chain',
        'ladder', 'cobweb', 'potted', 'candle', 'light')


def solid(s):
    if s is None:
        return False
    n = s.split(':')[1].split('[')[0]
    return n not in ('cave_air', 'light') and not any(k in n for k in SOFT) or 'light_' in n and not n.endswith('carpet')


def main():
    folder, nbt, meta, plan = sys.argv[1:5]
    t = template_io.Template(folder)
    J = json.load(open(meta))
    ox, oy = J['origin']
    raw = open(nbt, 'rb').read()
    C = anvil.read_nbt_typed(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
    keys = []
    for p in C['palette']:
        pr = p.get('Properties') or {}
        keys.append(p['Name'] + ('[' + ','.join('%s=%s' % (k, val(v)) for k, v in sorted(pr.items())) + ']' if pr else ''))
    stats = collections.Counter()
    # the lights the light tool found wanting are not seen in the palace: a hall is lit by its chandeliers, not by two
    # thousand torches; under it the torches stay
    planned = set()
    P = anvil.read_nbt_typed(gzip.decompress(open(plan, 'rb').read()) if open(plan, 'rb').read(2) == b'\x1f\x8b' else open(plan, 'rb').read())
    for b in P['blocks']:
        planned.add(tuple(val(v) for v in b['pos']))
    # ---- the old stock, out of every container the new castle takes the place of
    cells = {}
    for b in C['blocks']:
        x, y, z = (val(v) for v in b['pos'])
        k = keys[val(b['state'])]
        if 'torch' in k and y + oy >= 74 and (x, y, z) not in planned:
            k = 'minecraft:light[level=13,waterlogged=false]'
            stats['lights unseen'] += 1
        cells[(x - ox, y + oy, z - ox)] = (k, b.get('nbt'))
    old = []
    for x, y, z, be in t.block_entities_in(-ox, ox, 0, 191, -ox, ox):
        if (max(abs(x), abs(z)) <= R and y >= 64 or (x, y, z) in cells) and be.get('Items'):
            old += [i for i in be['Items'] if val(i['count']) > 0]
            stats['old chests'] += 1
    want = collections.Counter()
    for i in old:
        want[i['id']] += val(i['count'])
    stock = merge(old)
    stats['old stacks'], stats['stacks'] = len(old), len(stock)
    # ---- the blocks
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            for y in range(65, 192):
                if (x, y, z) not in cells:
                    t.set(x, y, z, 'minecraft:air')
    for (x, y, z), (s, be) in cells.items():
        t.set(x, y, z, 'minecraft:air' if s.startswith('minecraft:cave_air') or s == 'minecraft:structure_void' else s)
        if t.edited.setdefault((x >> 4, z >> 4), set()) is not None:
            t.edited[(x >> 4, z >> 4)].add((x, y, z))
        if be:
            d = {k: v for k, v in be.items() if k not in ('x', 'y', 'z')}
            d['keepPacked'] = Typed(1, 0)
            t.set_be(x, y, z, d)
            stats['block entities'] += 1
    # ---- the stock on the shelves
    spots = collections.defaultdict(list)
    for th, x, y, z in J['stock']:
        spots[th].append((x, y, z))
    by = collections.defaultdict(list)
    for i in stock:
        by[theme(i['id'])].append(i)
    fill = collections.defaultdict(list)
    spare = []
    for th in ('treasury', 'armoury', 'kitchen', 'library', 'store'):
        # each stack to the next chest in turn, so every chest has some of what the room is for
        q = by[th]
        for n, i in enumerate(q):
            p = spots[th][n % len(spots[th])]
            if len(fill[p]) < 27:
                fill[p].append(i)
            else:
                spare.append(i)
    for i in spare:
        p = next(p for ps in (spots['store'], spots['armoury'], spots['library'], spots['treasury'], spots['kitchen']) for p in ps if len(fill[p]) < 27)
        fill[p].append(i)
    stats['put elsewhere'] = len(spare)
    got = collections.Counter()
    for th, x, y, z in J['stock']:
        its = []
        for n, i in enumerate(fill[(x, y, z)]):
            i = {k: v for k, v in i.items() if k != 'Slot'}
            i['Slot'] = Typed(1, n if len(fill[(x, y, z)]) > 13 else n * 2)
            its.append(i); got[i['id']] += val(i['count'])
        kind = t.get(x, y, z).split('[')[0]
        assert any(k in kind for k in CONTAINER), (x, y, z, kind)
        t.set_be(x, y, z, {'id': kind, 'Items': its, 'keepPacked': Typed(1, 0)})
        stats['chests stocked'] += 1
    assert got == want, 'the stock is not the same: %s' % ((want - got) or (got - want))
    # ---- who stands where
    gp = os.path.join(folder, 'garrison.json')
    g = json.load(open(gp))
    was = len(g['entries'])
    new = J['posts']
    g['entries'] = [e for e in g['entries'] if e.get('post') not in ('throne', 'keep')]
    stats['posts taken'], stats['posts set'] = was - len(g['entries']), len(new)
    keep = [e for e in g['entries'] if max(abs(e['x']), abs(e['z'])) <= ox and not e.get('vehicle')]
    free = lambda x, y, z: not solid(t.get(x, y, z)) and not solid(t.get(x, y + 1, z)) and solid(t.get(x, y - 1, z))
    for e in keep + new:
        x, y, z = e['x'], e['y'], e['z']
        if free(x, y, z):
            continue
        best = min(((abs(a) + abs(b) + 2 * abs(d), x + a, y + d, z + b) for a in range(-6, 7) for b in range(-6, 7) for d in range(-3, 4) if free(x + a, y + d, z + b)), default=None)
        print('moved', e['role'], e['post'], (x, y, z), '->', best and best[1:])
        if best and e.get('post') != 'throne':
            e['x'], e['y'], e['z'] = best[1:]
            stats['posts moved'] += 1
        elif e['role'] != 'KING':
            raise SystemExit('no place for %s' % e)
    # the court last, as before
    g['entries'] += [e for e in new if e['post'] != 'throne'] + [e for e in new if e['post'] == 'throne']
    json.dump(g, open(gp, 'w'), indent=0)
    stats['chunks saved'] = t.save(folder)
    print(json.dumps(stats, indent=1))


if __name__ == '__main__':
    main()
