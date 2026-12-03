"""loose.py <template dir> [report.json]: what still hangs in the air or stands open in the capital (r90, the user after
r89: "他にもないか探してデバッグ"). Run after gables.py.

A sweep of the whole template for blocks that touch nothing that reaches the ground (float.py's 6-connected search) and
for see-through gaps building by building found, besides the stair-step house roofs (closed to the eye, their rows meet
at the edges) and the fountains' floating sea lanterns (meant so):

- the 32 army tents in the camps outside the gates: two slopes of wool laid as single blocks touching only at their edges,
  striped with gaps one can see through (as the castle's roofs were before r88), and open along the top, the two
  slopes stopping three blocks apart. Each step is filled on the outside (the cell over the lower block, so nothing
  inside the tent is taken), and the ridge is capped from slope to slope with the tent's wool;
- the crenels left hanging on the outer wall's towers over the batteries' fronts, cut open in 059f (fieldfire.py kept
  what went on up past the parapet): taken away;
- the studs standing one block off the walls' inner faces with nothing between (polished deepslate, chiseled stone
  bricks), and the palace's loose quartz pieces in its attic rooms: taken away;
- a sea lantern hanging in the air in a palace room: hung from the ceiling on a chain; a candle two blocks over its floor:
  set down on it;
- the planters and lantern posts by the halls (leaves or a fence with a pot or lantern on it) standing a block off the
  ground: their leaves or fence carried down to it; the field's cornflowers a block over the ground: taken away;
- the red awning on spruce posts at the inner moat's edge, its posts a block over the water: the posts carried down and
  footed with stone bricks in the moat; the crafting tables, composter and pots standing over the moat: taken away;
- three ladders with nothing behind them: taken away.
"""
import sys, os, json, collections
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grid, template_io

EMPTY = ('air', 'cave_air', 'void_air', 'light')
WET = ('water', 'lava')


def base(n):
    return n.split('[')[0].split(':')[-1]


def main():
    folder = sys.argv[1]
    g = grid.load(folder)
    t = template_io.Template(folder)
    names = g.names
    B = [base(n) for n in names]
    empty_l = np.array([b in EMPTY for b in B])
    wet_l = np.array([b in WET for b in B])
    empty = empty_l[g.ids]
    wet = wet_l[g.ids]
    X0, Y0, Z0 = grid.X0, grid.Y0, grid.Z0
    edits = {}
    out = collections.Counter()

    def at(x, y, z):
        return names[g.ids[x - X0, y - Y0, z - Z0]]

    def isempty(x, y, z):
        return (x, y, z) not in edits and bool(empty[x - X0, y - Y0, z - Z0]) or edits.get((x, y, z), '').endswith(':air')

    def put(x, y, z, s, key):
        edits[(x, y, z)] = s
        out[key] += 1

    # ---------------------------------------------------------------- the tents
    wool = np.array(['_wool' in b for b in B])[g.ids]
    lab, n = ndimage.label(wool, structure=np.ones((3, 3, 3)))
    slopes = []
    for i, o in enumerate(ndimage.find_objects(lab)):
        sub = lab[o] == i + 1
        dx, dy, dz = (s.stop - s.start for s in o)
        if dy < 4 or o[1].start + Y0 > 70:
            continue
        xs, ys, zs = np.nonzero(sub)
        xs, ys, zs = xs + o[0].start + X0, ys + o[1].start + Y0, zs + o[2].start + Z0
        # a slope: each layer one row (one x for every z, or one z for every x), the rows stepping one block per layer
        axis = 0 if dz > dx else 2           # the ridge runs along z when the slope is long in z: steps go along x
        rows = collections.defaultdict(set)
        for x, y, z in zip(xs, ys, zs):
            rows[y].add(x if axis == 0 else z)
        if not all(len(v) == 1 for v in rows.values()):
            continue
        ylist = sorted(rows)
        if ylist != list(range(ylist[0], ylist[-1] + 1)):
            continue
        steps = [next(iter(rows[y])) for y in ylist]
        d = steps[1] - steps[0]
        if abs(d) != 1 or any(steps[k + 1] - steps[k] != d for k in range(len(steps) - 1)):
            continue
        state = at(int(xs[0]), int(ys[0]), int(zs[0]))
        along = sorted(set(zs if axis == 0 else xs))
        slopes.append(dict(axis=axis, steps=steps, ys=ylist, d=d, state=state, along=along))
        # each step filled on the outside: the cell over the lower block
        for k in range(len(steps) - 1):
            for a in along:
                p = (steps[k], ylist[k] + 1, a) if axis == 0 else (a, ylist[k] + 1, steps[k])
                if isempty(*p):
                    put(*p, state, 'tent steps filled')
    # the ridge: two slopes rising toward each other over the same run
    used = set()
    for i, s in enumerate(slopes):
        for j, u in enumerate(slopes):
            if j <= i or i in used or j in used or s['axis'] != u['axis'] or s['along'] != u['along'] or s['d'] == u['d']:
                continue
            if s['ys'][-1] != u['ys'][-1]:
                continue
            a, b = sorted((s['steps'][-1], u['steps'][-1]))
            left = s if s['steps'][-1] == a else u
            if b - a > 8 or left['d'] != 1:
                continue
            y = s['ys'][-1] + 1
            for c in range(a, b + 1):
                for w in s['along']:
                    p = (c, y, w) if s['axis'] == 0 else (w, y, c)
                    if isempty(*p):
                        put(*p, left['state'], 'tent ridge blocks')
            used |= {i, j}
            out['tents capped'] += 1

    # ---------------------------------------------------------------- what floats
    solid = ~(empty | wet)
    lab, n = ndimage.label(solid)
    grounded = np.unique(lab[:, :64 - Y0 + 1, :])
    free = np.ones(n + 1, bool)
    free[grounded] = False
    free[0] = False
    objs = ndimage.find_objects(lab)
    for c in np.nonzero(free)[0]:
        o = objs[c - 1]
        sub = lab[o] == c
        xs, ys, zs = np.nonzero(sub)
        cells = [(int(x + o[0].start + X0), int(y + o[1].start + Y0), int(z + o[2].start + Z0)) for x, y, z in zip(xs, ys, zs)]
        kinds = collections.Counter(base(at(*p)) for p in cells)
        size = len(cells)
        ymin = min(p[1] for p in cells)
        if any(k.endswith('_wool') or k.endswith('stairs') for k in kinds):
            continue                          # tents (done above), stair-step roofs
        if size <= 8 and set(kinds) == {'stone_bricks'} and ymin >= 100 and max(max(abs(p[0]), abs(p[2])) for p in cells) >= 470:
            for p in cells:
                put(*p, 'minecraft:air', 'hanging crenels removed')
            continue
        if size == 1 and set(kinds) <= {'polished_deepslate', 'chiseled_stone_bricks'} and ymin > 66:
            put(*cells[0], 'minecraft:air', 'wall studs removed')
            continue
        if set(kinds) == {'smooth_quartz'} and all(abs(p[0]) <= 100 and abs(p[2]) <= 105 for p in cells):
            for p in cells:
                put(*p, 'minecraft:air', 'palace loose quartz removed')
            continue
        if size == 1 and set(kinds) == {'sea_lantern'} and ymin > 70:
            x, y, z = cells[0]
            top = next((yy for yy in range(y + 1, min(y + 17, grid.Y0 + grid.H)) if not isempty(x, yy, z)), None)
            if top is not None:
                for yy in range(y + 1, top):
                    put(x, yy, z, 'minecraft:chain[axis=y,waterlogged=false]', 'chain links to hang a lantern')
            else:
                put(x, y, z, 'minecraft:air', 'loose lanterns removed')
            continue
        if size == 1 and set(kinds) == {'candle'}:
            x, y, z = cells[0]
            fl = next((yy for yy in range(y - 1, y - 6, -1) if not isempty(x, yy, z)), None)
            if fl is not None:
                put(x, fl + 1, z, at(x, y, z), 'candles set down')
                put(x, y, z, 'minecraft:air', 'candles set down (old place)')
            continue
        if ymin <= 67 and size <= 30:
            bottom = [p for p in cells if p[1] == ymin]
            under_wet = any(wet[p[0] - X0, y - Y0, p[2] - Z0] for p in bottom for y in range(64, ymin))
            if under_wet:
                posts = [p for p in bottom if base(at(*p)).endswith('_fence')]
                if posts and len(posts) == len(bottom):
                    for x, _, z in posts:
                        for y in range(65, ymin):
                            put(x, y, z, at(x, ymin, z), 'posts carried down to the moat')
                        put(x, 64, z, 'minecraft:stone_bricks', 'post footings in the moat')
                elif all(k in ('crafting_table', 'composter', 'barrel') or k.startswith('potted_') or k.endswith('_leaves')
                         for k in kinds):
                    for p in cells:
                        put(*p, 'minecraft:air', 'things over the moat removed')
                else:
                    out['over water left (fountain lights, bridge posts)'] += 1
                continue
            if all(k in ('cornflower', 'poppy', 'dandelion', 'short_grass') for k in kinds):
                for p in cells:
                    put(*p, 'minecraft:air', 'flowers off the ground removed')
                continue
            ok = True
            for x, _, z in bottom:
                s = at(x, ymin, z)
                if not (base(s).endswith('_leaves') or base(s).endswith('_fence')):
                    ok = False
            if ok:
                for x, _, z in bottom:
                    s = at(x, ymin, z)
                    y = ymin - 1
                    while y >= 64 and isempty(x, y, z):
                        put(x, y, z, s, 'planters and posts carried down')
                        y -= 1
                continue
            out['low things left'] += 1
            continue
        out['floating left (roof edges, fixtures)'] += 1

    # ---------------------------------------------------------------- the spruce-post awning over the moat
    # (its posts and its red wool are one piece; the wool rule above passes it by)
    for c in np.nonzero(free)[0]:
        o = objs[c - 1]
        sub = lab[o] == c
        xs, ys, zs = np.nonzero(sub)
        cells = [(int(x + o[0].start + X0), int(y + o[1].start + Y0), int(z + o[2].start + Z0)) for x, y, z in zip(xs, ys, zs)]
        kinds = collections.Counter(base(at(*p)) for p in cells)
        if not any(k.endswith('_fence') for k in kinds) or not any(k.endswith('_wool') for k in kinds):
            continue
        ymin = min(p[1] for p in cells)
        for x, y, z in cells:
            if y != ymin or not base(at(x, y, z)).endswith('_fence'):
                continue
            for yy in range(65, ymin):
                put(x, yy, z, at(x, y, z), 'posts carried down to the moat')
            if wet[x - X0, 64 - Y0, z - Z0] or isempty(x, 64, z):
                put(x, 64, z, 'minecraft:stone_bricks', 'post footings in the moat')

    # ---------------------------------------------------------------- ladders with nothing behind them
    D = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}
    for i, nm in enumerate(names):
        if B[i] != 'ladder':
            continue
        f = dict(p.split('=') for p in nm[nm.index('[') + 1:-1].split(','))['facing']
        dx, _, dz = D[f]
        for x, y, z in zip(*np.nonzero(g.ids == i)):
            x, y, z = int(x + X0), int(y + Y0), int(z + Z0)
            if isempty(x - dx, y, z - dz):
                put(x, y, z, 'minecraft:air', 'loose ladders removed')

    for (x, y, z), s in edits.items():
        t.set(x, y, z, s)
    t.save()
    res = dict(out)
    res['blocks changed'] = len(edits)
    print(json.dumps(res, indent=1))
    if len(sys.argv) > 2:
        json.dump(res, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
