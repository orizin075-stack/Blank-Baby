"""python3 furnish_osb.py <structure_packed dir>: (r114) the insides of the villagers' kingdom, the two fortresses and the evil city, as furnish.py does the capital's. Marks, spawners, traps, chests and beds stay as they are; where somebody stands nothing is put."""
import collections, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import anvil, furnish as F, walk_all as W
from osb_edit import Osb

JOBS = (('folk', {(0, 0): 'royal036/kingdom_0_0.osb', (1, 0): 'royal036/kingdom_1_0.osb', (0, 1): 'royal036/kingdom_0_1.osb', (1, 1): 'royal036/kingdom_1_1.osb'}), ('folk', {(0, 0): 'royal033/villager_fortress.osb'}), ('dark', {(0, 0): 'royal033/illager_fortress.osb'}), ('dark', {(0, 0): 'royal033/illager_city.osb'}))
KEEP = ('jigsaw', 'structure_block', 'spawner', 'vault', 'tripwire', 'dispenser', 'sculk', 'command_block', 'redstone', 'piston', 'observer', 'lava', 'pointed_dripstone', 'pressure_plate', 'barrier')


def kinds(c, size, lo, hi):
    return F.kind(c, size, (lo[0] + 5000, lo[1], lo[2]), (hi[0] + 5000, hi[1], hi[2]))


def main():
    folder = sys.argv[1]
    for style, parts in JOBS:
        T = time.time(); O = {k: Osb(os.path.join(folder, f)) for k, f in parts.items()}; w0, d0 = O[(0, 0)].w, O[(0, 0)].d; w = w0 + (O[(1, 0)].w if (1, 0) in O else 0); d = d0 + (O[(0, 1)].d if (0, 1) in O else 0); h = max(o.h for o in O.values())
        ids, names = {'minecraft:air': 0}, ['minecraft:air']; g = np.zeros((w, h, d), np.uint16); posts = set()
        for (i, j), o in O.items():
            lut = np.zeros(len(o.pal) + 1, np.uint16)
            for k, s in enumerate(o.pal):
                if s not in ids: ids[s] = len(names); names.append(s)
                lut[k + 1] = ids[s]
            g[i * w0:i * w0 + o.w, :o.h, j * d0:j * d0 + o.d] = lut[o.a].transpose(2, 0, 1)
            for e in o.t.get('entities') or []:
                p = [float(anvil.val(v)) for v in (e['pos'][1] if isinstance(e['pos'], tuple) else e['pos'])]; posts.add((int(p[0]) + i * w0, int(p[1]), int(p[2]) + j * d0))
        base = [n.split(':', 1)[1].split('[')[0] for n in names]; special = np.array([any(k in b for k in KEEP) and 'heavy' not in b and 'light' not in b for b in base])[g]
        for x, y, z in np.argwhere(special).tolist(): posts.add((x, y, z))
        b = np.array(base); V = np.array([W.tall(n) for n in names], np.float32)[g]; best = None
        # from the open sky: the place at the edge from which one gets furthest
        # (r115) and from its streets: a dozen places in the open at the height most of them have (the evil city was only entered over the ornament on its gate; that went, and no house was furnished)
        sky = lambda x, z: next((y for y in range(h - 4, 2, -1) if V[x, y - 1, z] >= .9 and V[x, y, z] == 0 and V[x, y + 1, z] == 0), None); lie = {(x, z): sky(x, z) for x in range(12, w - 12, 9) for z in range(12, d - 12, 9)}; most = __import__('collections').Counter(v for v in lie.values() if v is not None).most_common(1)
        for x, z in [p for p, v in lie.items() if most and v == most[0][0]][::max(1, len(lie) // 40)][:12] + [(w // 2, 2), (w // 2, d - 3), (2, d // 2), (w - 3, d // 2), (w // 2, 8), (w // 2, d - 9), (8, d // 2), (w - 9, d // 2)]:
            top = next((y for y in range(h - 4, 2, -1) if V[x, y - 1, z] >= .9 and V[x, y, z] == 0 and V[x, y + 1, z] == 0), None)
            if top is None: continue
            s = W.walk(V, (b == 'ladder')[g], (b == 'water')[g], (x, top, z)); k = int(s.sum()); best = (k, s) if best is None or k > best[0] else best
        print(list(parts.values())[0], (w, h, d), 'walked', best and best[0], 'kept clear about', len(posts))
        if not best: continue
        made = F.work(g, names, best[1], posts, set(), set(), style, np.array([0, 0, 0]), kinds, T); n = 0
        for (x, y, z), s in made.items():
            o = O[(x // w0 if (1, 0) in O else 0, z // d0 if (0, 1) in O else 0)]; q = (x % w0 if (1, 0) in O else x, y, z % d0 if (0, 1) in O else z)
            if o.get(*q) is None and y < 2: continue
            o.set(*q, s); n += 1
        for o in O.values(): o.save()
        print('cells', n, round(time.time() - T, 1), flush=True)


if __name__ == '__main__': main()
