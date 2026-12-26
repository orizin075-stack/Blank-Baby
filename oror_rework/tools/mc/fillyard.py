"""fillyard.py (r114, the user: "なんか余白多すぎん"): what stands about in the wards of a great castle. fill() looks for level open ground in the given fields and sets beds, wells, butts, wagons, booths there, in pairs to either hand of the castle's axis, always with two paces about each so that one walks between them."""
from grandkit import *  # noqa: F401,F403
import canopy


def bed(k, x, z, y, r, tree='cypress', h=8, soil='grass_block[snowy=false]', flowers=('red_tulip', 'white_tulip', 'pink_tulip'), hedge='azalea_leaves', edge='trim', dens=.4):
    """A bed in a frame of stone, flowers in rings, a clipped tree in its middle."""
    g = k.g; T = Mat(edge)
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            q = max(abs(a), abs(b)); g.set(x + a, y, z + b, T.b if q == r else soil)
            if q == r: g.set(x + a, y + 1, z + b, T.sb()) if hedge is None else g.set(x + a, y + 1, z + b, S(hedge, distance='1', persistent='true', waterlogged='false') if (abs(a) + abs(b)) % (2 * r) else T.b)
            elif q and k.g.rng.random() < dens * 1.6: g.set(x + a, y + 1, z + b, flowers[(q + (a * b > 0)) % len(flowers)])
    if tree: k.tree(x, z, y, tree, h, 2 if tree in ('cypress', 'spruce') else 3)


def well(k, x, z, y, r=2, post='#beam', roof='roof'):
    g = k.g; T = Mat('trim')
    for a in range(-1, 2):
        for b in range(-1, 2): g.set(x + a, y + 1, z + b, 'water_cauldron[level=3]' if not (a or b) else T.b if a and b else T.sb('double') if False else T.b)
    for a in (-1, 1): [g.set(x + a, y + v, z, post) for v in (2, 3)]
    g.set(x, y + 3, z, 'chain[axis=y,waterlogged=false]'); H = {}
    for a in range(-2, 3):
        for b in range(-2, 3): H[(x + a, z + b)] = 1.5 - abs(b) * .5
    k.field(H, roof, y + 4, thick=.5)


def butts(k, x, z, y, r=3):
    """A row of targets, a rack of arms: where the guard shoots."""
    g = k.g
    for a in range(-r, r + 1): g.set(x + a, y, z + 0, 'coarse_dirt'); [g.set(x + a, y, z + b, 'coarse_dirt') for b in range(-r, r + 1)]
    for a in (-2, 0, 2): g.set(x + a, y + 1, z - r + 1, 'hay_block[axis=y]'); g.set(x + a, y + 2, z - r + 1, 'target[power=0]')
    for a in (-r, r): [g.set(x + a, y + v, z - r + 1, 'spruce_fence') for v in (1, 2)]
    for a in (-2, 2): g.set(x + a, y + 1, z + r - 1, 'spruce_fence'); g.set(x + a, y + 2, z + r - 1, 'spruce_pressure_plate[powered=false]')
    g.set(x, y + 1, z + r - 1, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})


def wagon(k, x, z, y, r=2, load='hay_block[axis=x]'):
    g = k.g
    for a in (-1, 0, 1):
        for b in (0, 1): g.set(x + a, y + 1, z + b, 'spruce_slab[type=top,waterlogged=false]'); g.set(x + a, y + 2, z + b, load) if a else g.set(x + a, y + 2, z + b, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'})
    for a in (-1, 1): [g.set(x + a, y + 1, z + b, 'spruce_trapdoor[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % ('north' if b < 0 else 'south')) for b in (-1, 2)]
    g.set(x + 2, y + 1, z, 'spruce_fence')


def basin(k, x, z, y, r=3): k.fountain(x, z, y, r)


def booth(k, x, z, y, r=2, name=None):
    """A trader's booth, its cover after the custom of the country (canopy.py), what is sold there on its counter."""
    g = k.g; top, under = canopy.sell(k); post = k.P.get('fence', 'spruce_fence')
    for a in (-2, 2): [[g.set(x + a, y + v, z + b, post) for v in (1, 2, 3)] for b in (-1, 1)]
    for a in (-1, 0, 1):
        s = under[(a + x) % len(under)]; g.set(x + a, y + 1, z + 1, s, {'id': 'minecraft:barrel'} if s.startswith('barrel') else None)
        if a: g.set(x + a, y + 2, z + 1, top[(a + 1) % len(top)], {'id': 'minecraft:decorated_pot'} if top[(a + 1) % len(top)].startswith('decorated_pot') else None)
    for a in range(-2, 3):
        for b in (-1, 0): g.set(x + a, y + 4, z + b, canopy.cover(k, a + 2, 5, False, (k.P.get('banner', 'red_wool'), 'white_wool')))
        if canopy.plain(k): g.set(x + a, y + 4, z + 1, canopy.cover(k, a + 2, 5, False)); g.set(x + a, y + 3, z + 2, canopy.cover(k, a + 2, 5, True)) if False else None
        else: g.set(x + a, y + 4, z + 1, canopy.cover(k, a + 2, 5, True, (k.P.get('banner', 'red_wool'), 'white_wool')))


def stores(k, x, z, y, r=2):
    g = k.g
    for a, b, h in ((-1, -1, 2), (0, -1, 1), (1, 0, 2), (-1, 1, 1), (1, 1, 1)):
        for v in range(h): g.set(x + a, y + 1 + v, z + b, 'barrel[facing=up,open=false]' if (a + b + v) % 2 else 'hay_block[axis=y]', {'id': 'minecraft:barrel'} if (a + b + v) % 2 else None)


def crate(k, x, z, y, r=1):
    """A barrel or two, a sack, a pot."""
    g = k.g; g.set(x, y + 1, z, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); a, b = ((1, 0), (0, 1), (-1, 0), (0, -1))[(x * 3 + z) % 4]; g.set(x + a, y + 1, z + b, canopy.sell(k)[1][(x + z) % 4].replace('barrel[facing=up,open=false]', 'hay_block[axis=y]'))


def fill(k, C, fields, kinds, gap=2, ground=('#pave', '#sand', '#flag'), aisle=5, most=99, pairs=True):
    """fields: (x0, z0, x1, z1); kinds: (radius, what it does), taken in turn. Returns how many."""
    if getattr(k, 'yard_', None): return k.yard_.bits(kinds, fields, min(most, 80))                # (the ground is surveyed already: quarter.py)
    g = k.g; top = {}
    for (x, y, z), s in g.c.items():
        if s not in (AIR, 'minecraft:air') and y >= top.get((x, z), (-1,))[0]: top[(x, z)] = (y, s)
    used = set(); n = 0; turn = 0; k.pick_ = kinds[0]
    def free(x, z, r):
        a = top.get((x, z))
        if not a or a[1].split('|')[0] not in ground: return None
        y = a[0]; R = r + gap
        for p in range(x - R, x + R + 1):
            for q in range(z - R, z + R + 1):
                t = top.get((p, q))
                if t is None or t[0] != y or t[1].split('|')[0] not in ground or (p, q) in used: return None
        return y
    for x0, z0, x1, z1 in fields:
        z = z1
        while z >= z0:
            x = x0; adv = 0
            while x <= x1 and n < most:
                r, fn = kinds[turn % len(kinds)] if pairs else k.pick_; m = 2 * C - x
                if abs(x - C) <= aisle + r: x += 1; continue
                y = free(x, z, r)
                if y is None: x += 1; continue
                if not pairs and g.rng.random() < .35: x += g.rng.randint(2, 5); k.pick_ = g.rng.choice(kinds); continue              # (not in rows like soldiers)
                both = pairs and x0 <= m <= x1 and m != x and free(m, z, r) == y and abs(m - x) > 2 * (r + gap)
                for X in ((x, m) if both else (x,)):
                    fn(k, X, z, y, r); n += 1
                    for p in range(X - r - gap + 1, X + r + gap): used.update((p, q) for q in range(z - r - gap + 1, z + r + gap))
                turn += 1; x += 2 * r + gap + (0 if pairs else g.rng.randint(0, 3)); adv = 1; k.pick_ = g.rng.choice(kinds)
            z -= 1
    return n
