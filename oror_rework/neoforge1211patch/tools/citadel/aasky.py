"""aasky.py <template dir> [report.json]: the capital's anti-aircraft guns where they can see the sky (r85, the user:
"兵器の置き場所とかも見直し").

Of the 168 guns at the capital's posts, 56 are HPJ-11 close-in guns, made to shoot what flies. Six of them stood in the
inner walls' casemates (a gun room in the wall, roofed), two under the outer gatehouses' roofs, and some on wall
batteries under a tower's overhang: from the muzzle, rays to the sky (every 15 degrees round, 25 to 85 degrees up, out
to 32 blocks) found the sky open for 3 to 7 of each hundred. Meanwhile cannons that only fire at the ground stood on
open walls.

Each HPJ-11 post whose sky is less than half open swaps its gun with the nearest cannon post (a wall battery or a
redoubt, however far: the inner walls' casemates have none near) whose sky is open four parts in five or more and which is not swapped already; the
crews (one gunner each) and the posts' facings stay. So the kingdom keeps the same guns, and every one of its
anti-aircraft guns has the sky over it.
"""
import sys, os, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import template_io

AA = 'hpj_11'
CANNONS = ('mle_1934', 'bl_132', 'mk_42')
SOFT = ('air', 'cave_air', 'light', 'short_grass', 'tall_grass', 'fern', 'snow', 'torch', 'wall_torch', 'lantern', 'soul_lantern', 'chain', 'water')


def name(st):
    return None if st is None else st.split('[')[0].split(':')[-1]


def soft(n):
    return n is None or n in SOFT or n.endswith(('_carpet', '_sapling', '_button', '_banner', '_sign', 'flower', '_tulip', '_rail', '_leaves'))


def sky(t, e):
    x, y, z = e['x'] + .5, e['y'] + 1.6, e['z'] + .5
    total = opened = 0
    for a in range(0, 360, 15):
        for p in (25, 40, 55, 70, 85):
            total += 1
            dx = math.cos(math.radians(a)) * math.cos(math.radians(p))
            dz = math.sin(math.radians(a)) * math.cos(math.radians(p))
            dy = math.sin(math.radians(p))
            d, hit = 1.0, False
            while d < 32:
                if not soft(name(t.get(math.floor(x + dx * d), math.floor(y + dy * d), math.floor(z + dz * d)))):
                    hit = True
                    break
                d += 0.5
            opened += not hit
    return opened / total


def main():
    folder = sys.argv[1]
    t = template_io.Template(folder)
    path = os.path.join(folder, 'garrison.json')
    g = json.load(open(path))
    guns = [e for e in g['entries'] if e['role'] == 'TANK' and e.get('still') and e.get('vehicle') in (AA,) + CANNONS]
    for e in guns:
        e['_sky'] = sky(t, e)
    bad = sorted((e for e in guns if e['vehicle'] == AA and e['_sky'] < 0.5), key=lambda e: e['_sky'])
    taken = set()
    swaps = []
    for e in bad:
        best = None
        for o in guns:
            if o['vehicle'] not in CANNONS or o['post'] not in ('battery', 'redoubt') or o['_sky'] < 0.8 or id(o) in taken:
                continue
            d = math.dist((e['x'], e['z']), (o['x'], o['z']))
            if best is None or d < best[0]:
                best = (d, o)
        if best is None:
            swaps.append({'aa': [e['x'], e['y'], e['z']], 'post': e['post'], 'sky': round(e['_sky'], 2), 'swapped': None})
            continue
        o = best[1]
        taken.add(id(o))
        swaps.append({'aa': [e['x'], e['y'], e['z']], 'post': e['post'], 'sky': round(e['_sky'], 2), 'to': [o['x'], o['y'], o['z']],
                      'toPost': o['post'], 'toSky': round(o['_sky'], 2), 'cannon': o['vehicle'], 'distance': round(best[0], 1)})
        e['vehicle'], o['vehicle'] = o['vehicle'], AA
        e['seats'], o['seats'] = o['seats'], e['seats']
    for e in guns:
        del e['_sky']
    json.dump(g, open(path, 'w'), ensure_ascii=False, indent=0)
    aa = [e for e in guns if e['vehicle'] == AA]
    report = {'aa': len(aa), 'moved': sum(1 for s in swaps if s.get('to')), 'unmoved': [s for s in swaps if not s.get('to')], 'swaps': swaps,
              'count': dict(collections.Counter(e['vehicle'] for e in guns))}
    print(json.dumps({k: v for k, v in report.items() if k != 'swaps'}))
    if len(sys.argv) > 2:
        json.dump(report, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
