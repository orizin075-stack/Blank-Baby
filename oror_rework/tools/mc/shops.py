"""shops.py (r114, the user: "街だけど木が多すぎじゃない？　もっといろいろ建物を置いた方がいいと思う"): thirteen buildings more for each of the ten countries, in its own way of building (the walls and roofs of town_*.py): a baker's, a weaver's and
dyer's, an apothecary's, a mason's and carpenter's yard, a tanner's stable; a school with its library, a house of prayer, baths, a covered market, a granary; and three small ones for the ground behind the houses. Each has the bench of its
trade in it, so that a villager takes it up and trades. No beasts, no idols, no clocks."""
import town_ash as AS, town_dark as DA, town_ice as IC, town_jungle as JU, town_kara as KA, town_sand as SA, town_snow as SN, town_terra as TE, town_wa as WA, town_west as WE
from townkit import *  # noqa: F401,F403
import townkit

ITEMS = {'shop_1': [('smoker', 'low', 2), ('compost', 'low', 1), ('barrel', 'low', 3), ('craft', 'low', 1), ('chest', 'low', 1), ('bed', 'high', 1), ('chest', 'high', 1), ('pot', 'low', 1)],
         'shop_2': [('loom', 'low', 3), ('wool', 'low', 3), ('chest', 'low', 1), ('barrel', 'low', 1), ('bed', 'high', 2), ('shelf', 'high', 1), ('chest', 'high', 1)],
         'shop_3': [('brew', 'low', 2), ('cauldron', 'low', 1), ('shelf', 'low', 2), ('chest', 'low', 1), ('pot', 'low', 2), ('bed', 'high', 1), ('shelf', 'high', 2), ('chest', 'high', 1)],
         'shop_4': [('stonecutter', 'low', 2), ('fletch', 'low', 1), ('craft', 'low', 2), ('chest', 'low', 2), ('barrel', 'low', 1), ('bed', 'high', 1)],
         'shop_5': [('cauldron', 'low', 1), ('hay', 'low', 4), ('barrel', 'low', 2), ('chest', 'low', 1), ('craft', 'low', 1), ('bed', 'high', 1)],
         'hall_1': [('lectern', 'low', 3), ('carto', 'low', 1), ('shelf', 'low', 5), ('shelf', 'high', 7), ('lectern', 'high', 1), ('chest', 'high', 2), ('pot', 'high', 1)],
         'hall_2': [('lectern', 'low', 1), ('brew', 'low', 1), ('pot', 'low', 2), ('chest', 'low', 1)],
         'hall_3': [('barrel', 'low', 2), ('pot', 'low', 3), ('chest', 'low', 1), ('cauldron', 'low', 1)],
         'hall_4': [], 'hall_5': [('barrel', 'low', 8), ('hay', 'low', 5), ('chest', 'low', 4), ('barrel', 'high', 3), ('hay', 'high', 4), ('compost', 'low', 1)],
         'cot_1': [('bed', 'low', 1), ('chest', 'low', 1), ('smoker', 'low', 1), ('pot', 'low', 1)], 'cot_2': [('fletch', 'low', 1), ('craft', 'low', 1), ('barrel', 'low', 2), ('carto', 'low', 1)], 'cot_3': [('barrel', 'low', 4), ('hay', 'low', 2), ('chest', 'low', 1)]}
COL = {'folk': ('red', 'white', 'blue', 'yellow', 'green'), 'folk_wa': ('blue', 'white', 'red', 'purple', 'green'), 'folk_kara': ('red', 'yellow', 'green', 'orange', 'light_blue'), 'folk_sand': ('orange', 'white', 'light_blue', 'magenta', 'yellow'),
       'folk_terra': ('red', 'yellow', 'cyan', 'orange', 'lime'), 'folk_snow': ('red', 'white', 'light_blue', 'yellow', 'green'), 'folk_jungle': ('green', 'yellow', 'orange', 'pink', 'cyan'), 'dark': ('purple', 'black', 'magenta', 'gray', 'red'),
       'dark_ash': ('red', 'orange', 'black', 'yellow', 'brown'), 'dark_ice': ('cyan', 'white', 'light_blue', 'blue', 'light_gray')}
MOD = {'folk': WE, 'folk_wa': WA, 'folk_kara': KA, 'folk_sand': SA, 'folk_terra': TE, 'folk_snow': SN, 'folk_jungle': JU, 'dark': DA, 'dark_ash': AS, 'dark_ice': IC}


def ring(r): return [(a, b) for a in range(-4, 5) for b in range(-4, 5) if math.hypot(a, b) <= r + .35]


def board(k, A, x, z, block):
    """What he sells, hung out on a beam over the street."""
    g = k.g; y = 4 + A.f0; w = k.P.get('log') or k.W
    for d in (1, 2): g.set(x, y + 1, z + d, k.log('z')) if g.empty(x, y + 1, z + d) or d == 2 else None
    g.set(x, y, z + 2, 'chain[axis=y,waterlogged=false]'); g.set(x, y - 1, z + 2, block)


def bay_of(k, n, u, bay=4):
    q = k.posts(n, bay); return {i for i in range(len(q) - 1) if q[i] <= u <= q[i + 1]}


def even(n, door=None, gap=4, w=1):
    """Places for windows along a wall n long, none at the door."""
    m = max(1, (n - 1) // gap); at = [round((i + .5) * n / m - w / 2) for i in range(m)]
    return [u for u in at if 0 < u < n and (door is None or abs(u - door) > 2)]


# ==================================================================================================== how each country builds: a house within that square, so many floors, its door in the south; what covers it; an open hall
class Folk:
    f0 = 0                                                              # how high its floor lies

    def __init__(self, P): self.P, self.n = P, P['dir']; self.c = COL[self.n]

    def H(self, nm, seed, **k): return MOD[self.n].H(nm, self.P, seed, **k)

    def house(self, k, a, fl, dx, axis='z', role='roof'):
        x0, z0, x1, z1 = a; k.brace_at = (1, 5); k.plinth(*a); k.timber(*a, 1, 4, 4, sunk=True, skip={('s', i) for i in bay_of(k, x1 - x0, dx - x0)}); k.entry(dx, z1 - 1); y = 5; b = z1
        for i in range(1, fl): k.jetty(x0, z0, x1, b, y, 4, sides='s'); b += 1; k.timber(x0, z0, x1, b, y, 4, 4, box=True); y += 4
        self.roof(k, (x0, z0, x1, b), y, axis, role)
        if axis == 'x': [k.gablet(x, b - 2, 'south', 1, 2, 5) for x in even(x1 - x0, None, 6) for x in (x0 + x,)]
        self.climb(k, a, fl, (0, 5, 9, 13)); return y, b

    def climb(self, k, a, fl, ys):
        x0, z0, x1, z1 = a
        if x1 - x0 < 9: return
        k.stairs(x0 + 2, z0 + 1, ys[0], ys[1], 'east')
        if fl > 1: k.stairs(x1 - 2, z0 + 3, ys[1], ys[2], 'west')

    def roof(self, k, a, y, axis='z', role='roof'): return k.saddle(*a, y, axis, 1.25, 2, 1, role)
    def chimney(self, k, x, z, y0, y1): k.stack(x, z, y0, y1, (1, 1))
    def pillar(self, k): return k.log()

    def open(self, k, a, h, axis='x', role='roof', bay=4):
        """A hall without walls: posts on stones, braces, a roof."""
        g = k.g; x0, z0, x1, z1 = a; k.pavement(*a)
        for f, n, at in k.sides(*a):
            Q = k.posts(n, bay)
            for q in range(n + 1): x, z = at(q, 0); g.set(x, h, z, k.log('x' if f in ('north', 'south') else 'z'))
            for q in Q:
                x, z = at(q, 0); g.set(x, 0, z, '#base'); g.set(x, 1, z, '#base'); [g.set(x, y, z, self.pillar(k)) for y in range(2, h)]
                for d in (-1, 1):
                    if 0 < q + d < n: x, z = at(q + d, 0); g.put(x, h - 1, z, Mat('beam').up({'south': ('east' if d < 0 else 'west'), 'north': ('west' if d < 0 else 'east'), 'east': ('north' if d < 0 else 'south'), 'west': ('south' if d < 0 else 'north')}[f]) if 'beam' in k.roles else k.wst({'south': ('east' if d < 0 else 'west'), 'north': ('west' if d < 0 else 'east'), 'east': ('north' if d < 0 else 'south'), 'west': ('south' if d < 0 else 'north')}[f], 'top'))
        return self.roof(k, a, h, axis, role)

    def tone(self): return ('roof', 'slate')

    def cot(self, k, a, dx, axis, role): self.house(k, a, 1, dx, axis, role)

    def temple(self, k):                                                # a wayside chapel grown to a church: a nave, a steeple over its door
        g = k.g; k.plinth(25, 12, 35, 27, 2, role='stonew')
        for x in range(25, 36):
            for z in range(12, 28):
                if x in (25, 35) or z in (12, 27): [g.set(x, y, z, '#stonew') for y in range(1, 9)]
        for z in (15, 19, 23):
            for x, d in ((25, -1), (35, 1)): [g.set(x, y, z + q, '%s_stained_glass' % ('blue', 'red', 'yellow', 'light_blue')[(y + z) % 4]) for y in range(3, 7) for q in (0, 1)]; [g.set(x + d, y, z + 2, '#stonew' if y < 6 else Mat('stonew').st('east' if d < 0 else 'west')) for y in range(0, 7)]
        for q in (-1, 0, 1): [g.set(30 + q, y, 12, '%s_stained_glass' % ('blue', 'yellow', 'red')[(y + q) % 3]) for y in range(3, 8 - abs(q))]
        k.saddle(25, 12, 35, 27, 8, 'z', 1.5, 1, 1, 'slate'); k.tower(30, 26, 3, 0, 17, role='stonew', trim='trim', belts=(9, 14), foot=0, head=0, win=5, floors=(), wh=2, crown=False); k.spire(30, 26, 3.6, 18, 12, 'slate', flare=1.3)
        for y in range(1, 5): [g.set(30 + q, y, z, AIR) for q in (-1, 0, 1) for z in range(22, 32) if y < 4 or not q]
        for y in (13, 14): [g.set(30 + a, y, 26 + b, AIR) for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3))]
        g.set(30, 15, 26, k.log('x')); g.set(30, 14, 26, 'bell[attachment=ceiling,facing=north,powered=false]'); [g.set(30 + q, 0, z, '#floor') for q in (-1, 0, 1) for z in range(23, 31)]; k.start = (30, 1, 25)
        pews(k, 26, 34, 15, 22, 30); altar(k, 30, 13); k.pavement(26, 29, 34, 33); [k.lamp(x, 32, 0) for x in (26, 34)]; k.floors.update({(30 + q, z): 0 for q in (-1, 0, 1) for z in range(23, 30)})


def pews(k, x0, x1, z0, z1, mid):
    for z in range(z0, z1 + 1, 2):
        for x in range(x0 + 1, x1):
            if abs(x - mid) > 1: k.g.put(x, 1, z, k.wst('south'))


def altar(k, x, z, s='#trim', y=1, cloth='white_carpet'):
    g = k.g
    for q in (-1, 0, 1): g.set(x + q, y, z, s); g.set(x + q, y + 1, z, cloth if q == 0 else 'candle[candles=3,lit=true,waterlogged=false]')


class Wa(Folk):
    def house(self, k, a, fl, dx, axis='z', role='roof'):
        x0, z0, x1, z1 = a; WA.machiya(k, x0, x1, z0, z1, 5, 4 if fl > 1 else 3, dx < 30, self.col); k.stairs(x1 - 2, z0 + 2, 0, 6, 'west'); return 9, z1

    def roof(self, k, a, y, axis='z', role='roof'): return k.saddle(*a, y, axis, .75, 2, 1, role, flare=3, edge='deepslate_tile_stairs', frame=False)
    def tone(self): return ('roof', 'thatch')

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; k.plinth(*a, 1, batter=False); k.timber(*a, 1, 4, 3, fill='#boards', brace=False, stud=False, box=False, shut=False, sunk=True, skip={('s', i) for i in bay_of(k, x1 - x0, dx - x0, 3)}); k.entry(dx, z1, deep=0, hood=False, lamp=False)
        k.saddle(*a, 5, axis, 1.5 if role == 'thatch' else .75, 1, 1, role, flare=1, edge='mud_brick_stairs' if role == 'thatch' else 'deepslate_tile_stairs', frame=False, fill='#boards')

    def temple(self, k):                                                # a shrine's hall: steps, a rail of vermilion, a roof that sweeps; the gate before it
        g = k.g; R = 'red_concrete'
        for x in range(22, 39):
            for z in range(11, 25): g.set(x, 0, z, '#base'); g.set(x, 1, z, '#base' if x in (22, 38) or z in (11, 24) else '#floor'); k.floors[(x, z)] = 1
        for x in range(23, 38):
            if x in (23, 26, 29, 31, 34, 37): [g.set(x, y, z, 'stripped_mangrove_log[axis=y]') for y in range(2, 7) for z in (12, 21)]
        for z in range(12, 22):
            for x in (23, 37): [g.set(x, y, z, 'stripped_mangrove_log[axis=y]' if z in (12, 15, 18, 21) else '#wall' if y < 6 else k.log('z')) for y in range(2, 7)]
        for x in range(24, 37):
            [g.set(x, y, 12, '#wall' if y < 6 else k.log('x')) for y in range(2, 7) if x not in (26, 29, 31, 34)]
            if not 29 <= x <= 31: [g.set(x, y, 21, '#boards' if y < 3 else 'dark_oak_fence' if y < 6 else k.log('x')) for y in range(2, 7) if x not in (26, 34)]
            else: g.set(x, 6, 21, k.log('x'))
        k.sweep(23, 12, 37, 23, 7, 3, rise=.75, curl=1.6, gable='x' if False else None, reach=5, ridge='ridge', role='roof', fill='#wall')
        for x in range(22, 39): g.set(x, 2, 24, 'mangrove_fence') if abs(x - 30) > 2 else None
        for i in (0,):
            for q in range(-2, 3): g.set(30 + q, 1, 25, Mat('base').st('north')); g.set(30 + q, 0, 25, '#base')
        k.start = (30, 2, 22); altar(k, 30, 13, 'gold_block', 2, 'red_carpet')
        for x in (26, 34): [g.set(x, y, 32, R) for y in range(1, 8)]; g.set(x, 0, 32, '#base')                       # the gate
        for x in range(23, 38): g.set(x, 8, 32, R); g.set(x, 9, 32, 'polished_blackstone_slab[type=bottom,waterlogged=false]' if 24 < x < 36 else 'polished_blackstone_slab[type=top,waterlogged=false]')
        for x in range(25, 36): g.set(x, 6, 32, R)
        g.set(30, 7, 32, 'gold_block'); k.pavement(28, 26, 32, 34); [WA.lamp(k, x, 28) for x in (25, 35)]
        for x in (27, 29, 31, 33): g.put(x, 5, 32, 'white_wool' if False else 'chain[axis=y,waterlogged=false]')
        for q in range(-1, 2): g.set(30 + q, 6, 22, 'white_wall_banner[facing=south]', {'id': 'minecraft:banner'})


class Kara(Folk):
    def house(self, k, a, fl, dx, axis='z', role='roof'):
        x0, z0, x1, z1 = a; h = 4 * fl + 1 if fl > 1 else 5; g = k.g; W = [('s', u, v) for v in ([3] if fl < 2 else [3, 7]) for u in even(x1 - x0, dx - x0 if v == 3 else None, 5, 2)] + [(s, u, v) for s in 'ew' for v in ([3] if fl < 2 else [7]) for u in even(z1 - z0, None, 5, 2)]
        KA.block(k, *a, h, W, floors=(4,) if fl > 1 else ()); KA.low(k, *a, h, role=role)
        for x in (x0 - 1, x1 + 1): KA.horse(k, x, z0 - 1, z1 + 1, 1, h + 4, 3)
        KA.portal(k, dx, z1, 0, 0); k.door(dx, 1, z1, 'south', False); g.set(dx, 3, z1, '#trim'); k.start = (dx, 1, z1 - 2)
        if fl > 1: k.stairs(x0 + 2, z0 + 1, 0, 4, 'east')
        return h, z1

    def roof(self, k, a, y, axis='x', role='roof'): return k.sweep(a[0], a[1], a[2], a[3], y + 1, 2, rise=.6, curl=1.1, reach=4, ridge='gridge' if role == 'gold' else 'ridge', role=role, fill='#red')
    def pillar(self, k): return KA.RD + '[axis=y]'
    def tone(self): return ('roof', 'green')

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; KA.block(k, *a, 5, [('e', 3, 3), ('w', 2, 3)]); KA.low(k, *a, 5, ax='x', role=role); k.door(dx, 1, z1, 'south', False); k.g.set(dx, 3, z1, '#trim'); k.start = (dx, 1, z1 - 2); [k.g.set(dx + q, 3, z1 + 1, lantern('lantern', True)) or k.g.set(dx + q, 4, z1 + 1, '#trim') for q in (-1, 1)]; k.g.set(dx, 0, z1 + 1, '#base')

    def temple(self, k):                                                # a hall of prayer on a terrace of white stone, two roofs of gold
        g = k.g
        for x in range(21, 40):
            for z in range(11, 27): e = x in (21, 39) or z in (11, 26); g.set(x, 0, z, '#base'); g.set(x, 1, z, '#quartz'); k.floors[(x, z)] = 1; g.set(x, 2, z, 'diorite_wall') if e and not (z == 26 and abs(x - 30) < 3) else None
        KA.pavilion(k, 23, 13, 37, 23, 1, 6, 'gold', 2, open_=('s',), top=(27, 16, 33, 20) if False else None); 
        for x in range(24, 37):
            if abs(x - 30) > 2 and x % 4 != 1: [g.put(x, y, 23, 'mangrove_fence') for y in (2,)]
        for q in range(-2, 3): g.set(30 + q, 1, 27, 'smooth_quartz_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'); g.set(30 + q, 0, 27, '#base')
        k.start = (30, 2, 22); altar(k, 30, 14, 'gold_block', 2, 'yellow_carpet'); k.pavement(25, 28, 35, 33)
        for x in (26, 34): g.set(x, 1, 30, '#base'); g.set(x, 2, 30, '#trim|wl'); g.set(x, 3, 30, lantern('lantern'))
        for a in (-1, 0, 1): g.set(30 + a, 1, 30, '#trim' if a else 'cauldron'); g.set(30, 0, 30, '#base')            # the great burner of incense
        g.set(30, 1, 30, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


class Sand(Folk):
    def house(self, k, a, fl, dx, axis='z', role='roof'):
        x0, z0, x1, z1 = a; g = k.g; W = lambda v, d: [('s', u, v) for u in even(x1 - x0, d, 4)] + [(s, u, v) for s in 'ew' for u in even(z1 - z0, None, 5)]
        SA.clay(k, *a, 0, 5, win=W(3, dx - x0)); y = 5
        k.door(dx, 1, z1, 'south', False); [g.set(dx + q, v, z1, k.log()) for q in (-1, 1) for v in (1, 2, 3)]; g.set(dx, 3, z1, k.log('x')); g.set(dx, 0, z1 + 1, '#base'); g.set(dx, 1, z1 + 1, AIR); g.set(dx, 2, z1 + 1, AIR); k.start = (dx, 1, z1 - 2)
        if fl > 1:
            b = (x0, z0, x1, z1 - 4); SA.clay(k, *b, 5, 5, lean=False, win=[(s, u, 8) for s in 'ews' for u in even((b[2] - b[0]) if s == 's' else (b[3] - b[1]), None, 4)]); k.stairs(x0 + 2, z0 + 1, 0, 5, 'east'); [g.set((x0 + x1) // 2, v, z1 - 4, AIR) for v in (6, 7)]; y = 10
        t = (x0 + x1) // 2; (SA.dome(k, t, z0 + 4, 3, y + 1, 'cup' if role == 'slate' else 'wall') if min(x1 - x0, z1 - z0) > 7 else None); return y, z1

    def roof(self, k, a, y, axis='x', role='roof'):
        x0, z0, x1, z1 = a
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2): k.g.set(x, y + 1, z, '#wall'); (k.g.set(x, y + 2, z, '#wall' if (x + z) % 3 else '#trim|sb|bottom') if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1) else None)
        for x in range(x0 + 4, x1 - 2, 8): SA.dome(k, x, (z0 + z1) // 2, 3, y + 2, 'cup')
        return y + 6
    def chimney(self, k, x, z, y0, y1): SA.windtower(k, x, z, max(1, y0), y1 + 2, 1)
    def pillar(self, k): return '#wall'

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; g = k.g; SA.clay(k, *a, 0, 5, win=[('e', 3, 3), ('w', 3, 3)]); k.door(dx, 1, z1, 'south', False); g.set(dx, 3, z1, k.log('x')); g.set(dx, 0, z1 + 1, '#base'); g.set(dx, 1, z1 + 1, AIR); g.set(dx, 2, z1 + 1, AIR); k.start = (dx, 1, z1 - 2); SA.dome(k, (x0 + x1) // 2, (z0 + z1) // 2, 2, 6, 'cup' if role == 'slate' else 'wall')

    def temple(self, k):                                                # a hall under a blue dome, a great niche of tiles, two slender towers
        g = k.g; SA.clay(k, 22, 11, 38, 24, 0, 8, win=[(s, u, 4, 1, 3) for s in 'ew' for u in (3, 7, 11)], beams=False); SA.iwan(k, 30, 25, 3, 8, deep=3); [g.set(30 + q, y, 24, AIR) for q in range(-2, 3) for y in range(1, 6)]
        for y in range(8, 13):
            for q in k.disc(5): (g.set(30 + q[0], y, 17 + q[1], '#wall' if y != 10 or (q[0] + q[1]) % 3 else '#glass') if q not in k.disc(4) else g.set(30 + q[0], y, 17 + q[1], AIR))
        SA.dome(k, 30, 17, 5, 13, 'cup'); k.start = (30, 1, 21); altar(k, 30, 12, '#tile', 1, 'light_blue_carpet')
        for x in (21, 39):
            for y in range(0, 20): [g.set(x + q[0], y, 25 + q[1], '#blue' if y in (8, 16) else '#wall') for q in k.disc(1)]
            for q in k.disc(2): g.set(x + q[0], 20, 25 + q[1], '#trim'); 
            [g.set(x, y, 25, '#wall') for y in (21, 22, 23)]; SA.dome(k, x, 25, 1, 24, 'cup')
        for x in range(24, 37): [g.set(x, 0, z, 'light_blue_terracotta' if (x + z) % 2 else 'white_terracotta') for z in range(13, 24)]
        k.pavement(24, 26, 36, 32); [g.set(30 + q, 0, 29, 'water[level=0]') for q in range(-3, 4)]; [g.set(30 + q, 1, z, '#trim|sb|bottom') for q in range(-4, 5) for z in (28, 30)]


class Terra(Folk):
    def house(self, k, a, fl, dx, axis='z', role='roof'):
        x0, z0, x1, z1 = a; TE.mud(k, *a, 0, 5, [(s, u, 3) for s in 'ew' for u in even(z1 - z0, None, 5)] + [('s', u, 3) for u in even(x1 - x0, dx - x0, 4)]); y = 5; TE.door(k, dx, z1); k.start = (dx, 1, z1 - 2)
        if fl > 1:
            b = (x0, z0, x1 - 3, z1 - 4); TE.mud(k, *b, 5, 4, [('w', 3, 7), ('s', 2, 7), ('n', 4, 7)]); k.up(x0 + 2, z0 + 2, 0, 5, 'south'); m = (b[0] + b[2]) // 2 + 1; [k.g.set(m, v, z1 - 4, AIR) for v in (6, 7)]; TE.ladder(k, x1 + 1, z1 - 3, 1, 5, 'east'); y = 9
        return y, z1

    def roof(self, k, a, y, axis='x', role='roof'):
        x0, z0, x1, z1 = a
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2): d = min(x - x0 + 1, x1 + 1 - x, z - z0 + 1, z1 + 1 - z); h = min(d, 4) * .5; k.g.set(x, y + 1 + int(h), z, '#straw' if h == int(h) else '#straw|sb|top'); k.g.put(x, y + int(h), z, '#straw') if d < 5 and h == int(h) else None
        return y + 4
    def chimney(self, k, x, z, y0, y1): [k.g.set(x, y, z, 'mud_bricks') for y in range(y0, y1 - 3)]
    def tone(self): return ('roof', 'roof')

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; TE.mud(k, *a, 0, 4, [('e', 3, 2, 1), ('w', 3, 2, 1)]); TE.door(k, dx, z1); k.start = (dx, 1, z1 - 2); self.roof(k, (x0 + 1, z0 + 1, x1 - 1, z1 - 1), 4) if role == 'straw' else TE.ladder(k, x1 + 1, z0 + 3, 1, 4, 'east')

    def temple(self, k):                                                # after Djenné, small: three towers in the front, poles in rows
        g = k.g; TE.mud(k, 22, 11, 38, 24, 0, 8, [(s, u, 4, 3) for s in 'ew' for u in (3, 7, 11)], vig=2)
        for x, h in ((25, 12), (30, 16), (35, 12)): TE.toron(k, x, 25, 2, h)
        for x in (27, 28, 32, 33): [g.set(x, y, 24, '#wall' if y < 9 else AIR) for y in range(1, 10)]
        TE.door(k, 30, 24)                                              # through the foot of the middle one
        for z in (22, 23, 25, 26, 27, 28): [g.set(30, y, z, AIR) for y in (1, 2, 3)]; g.set(30, 0, z, '#base')
        g.set(30, 4, 27, k.log('x')); k.start = (30, 1, 22)
        altar(k, 30, 12, '#trim', 1, 'orange_carpet'); TE.rugs(k, 32, 33, 6, 25); k.pavement(22, 27, 38, 32); TE.jars(k, (24, 29), (36, 29))
        for x in (26, 30, 34): [g.set(x, y, z, k.log()) for y in range(1, 8) for z in (15, 20)]


class Snow(Folk):
    f0 = 1

    def house(self, k, a, fl, dx, axis='z', role='roof'):
        x0, z0, x1, z1 = a; g = k.g; SN.foot(k, *a, 1); w = lambda v, d: [('s', u, v) for u in even(x1 - x0, d, 4)] + [(s, u, v) for s in 'ew' for u in even(z1 - z0, None, 5)]
        SN.logs(k, *a, 1, 5, w(3, dx - x0)); y = 6
        if fl > 1: SN.logs(k, *a, 6, 4, w(8, None), strip=True); y = 10
        self.roof(k, a, y, axis, role); SN.dr(k, dx, 2, z1); g.set(dx, 1, z1 + 1, '#base|st|north|bottom'); g.set(dx, 0, z1 + 1, '#base'); [g.set(dx, v, z1 + 1, AIR) for v in (2, 3)]; k.start = (dx, 2, z1 - 2); self.climb(k, a, fl, (1, 6, 10)); return y, z1

    def roof(self, k, a, y, axis='z', role='roof'): return SN.bochka(k, *a, y, axis, 'tile') if role == 'slate' else SN.gable(k, *a, y, axis, 1.25, 2, 1)
    def pillar(self, k): return SN.ST_ + '[axis=y]'

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; g = k.g; SN.foot(k, *a, 1); SN.logs(k, *a, 1, 4, [('e', 3, 3), ('w', 3, 3)]); SN.gable(k, *a, 5, axis, 1.25, 1, 1, win=False) if role != 'slate' else SN.bochka(k, *a, 5, axis); SN.dr(k, dx, 2, z1); g.set(dx, 1, z1 + 1, '#base|st|north|bottom'); g.set(dx, 0, z1 + 1, '#base'); [g.set(dx, v, z1 + 1, AIR) for v in (2, 3)]; k.start = (dx, 2, z1 - 2)

    def temple(self, k):                                                # a church of logs, a tent over it with an onion, a smaller on its porch
        g = k.g; SN.foot(k, 24, 11, 36, 23, 1); SN.logs(k, 24, 11, 36, 23, 1, 7, [(s, u, 4) for s in 'ew' for u in (3, 9)] + [('s', 2, 4), ('s', 10, 4)])
        SN.tent(k, 30, 17, 7, 8, 13, onion=True); SN.logs(k, 27, 23, 33, 28, 1, 5, [('e', 3, 3), ('w', 3, 3)]); SN.foot(k, 27, 23, 33, 28, 1); [g.set(x, y, 23, AIR) for x in (29, 30, 31) for y in (2, 3, 4)]; SN.bochka(k, 27, 24, 33, 28, 6, 'z'); k.onion(30, 27, 1, 11, 3, 'gold', None, neck=.8)
        SN.dr(k, 30, 2, 28); g.set(30, 1, 29, '#base|st|north|bottom'); g.set(30, 0, 29, '#base'); [g.set(30, v, 29, AIR) for v in (2, 3)]; k.start = (30, 2, 26); altar(k, 30, 12, '#gold', 2, 'red_carpet'); k.pavement(26, 30, 34, 33); [k.lamp(x, 32, 0) for x in (26, 34)]


class Jungle(Folk):
    f0 = 3

    def house(self, k, a, fl, dx, axis='z', role='roof'):
        x0, z0, x1, z1 = a; g = k.g; JU.deck(k, x0 - 1, z0 - 1, x1 + 1, z1 + 3, 3, 4, gap={(dx + q, z1 + 3) for q in (-1, 0, 1)}); JU.room(k, *a, 3, 4 if fl < 2 else 5, 4, skip={('s', i) for i in bay_of(k, x1 - x0, dx - x0)}); y = 7 if fl < 2 else 8
        if fl > 1: JU.room(k, *a, 8, 4, 4); y = 12; k.up(x1 - 2, z0 + 2, 3, 8, 'south')
        JU.tiers(k, *a, y, axis, 2, role if role != 'slate' else 'thatch', edge='jungle_stairs' if role == 'slate' else 'dark_prismarine_stairs'); q = [q for q in bay_of(k, x1 - x0, dx - x0)][0]; P_ = k.posts(x1 - x0, 4)
        for x in range(x0 + P_[q] + 1, x0 + P_[q + 1]): [g.set(x, v, z1, '#panel') for v in (4, 5)]
        k.door(dx, 4, z1, 'south', False); g.set(dx, 6, z1, JU.SJ + '[axis=x]'); JU.steps(k, dx, z1 + 3, 3); k.start = (dx, 4, z1 + 2); [g.put(x, 6, z1 + 1, lantern('lantern', True)) for x in ()]; return y, z1

    def roof(self, k, a, y, axis='z', role='roof'): return JU.tiers(k, *a, y + 1, axis, 2, 'thatch' if role == 'slate' else role)
    def pillar(self, k): return JU.JL + '[axis=y]'

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; g = k.g; k.plinth(*a, 1, batter=False); JU.room(k, *a, 0, 4, 3, skip={('s', i) for i in bay_of(k, x1 - x0, dx - x0, 3)}); [g.set(x, v, z1, '#panel') for x in range(x0 + 1, x1) for v in (1, 2, 3) if g.empty(x, v, z1) or g.get(x, v, z1) == AIR]; k.door(dx, 1, z1, 'south', False); JU.tiers(k, *a, 4, axis, 1, 'thatch' if role != 'roof' else 'roof', over=1, end=1, edge='jungle_stairs'); k.start = (dx, 1, z1 - 2); g.set(dx, 0, z1 + 1, '#base')

    def temple(self, k):                                                # a hall in three tiers on stone, a bell-shaped tower of gold behind it
        g = k.g
        for x in range(21, 40):
            for z in range(8, 28): g.set(x, 0, z, '#base'); g.set(x, 1, z, '#base' if x in (21, 39) or z in (8, 27) else '#floor'); k.floors[(x, z)] = 1
        for i, r in enumerate((3, 3, 2.4, 2.4, 2, 2, 1.4, 1, 1, .5, .5, .5)): [g.set(30 + q[0], 2 + i, 11 + q[1], '#gold' if i % 3 == 0 or i > 6 else '#stonew') for q in ring(r)]
        for x in (23, 27, 33, 37): [g.set(x, y, z, JU.JL + '[axis=y]' if y > 2 else '#base') for y in range(2, 8) for z in (16, 21, 26)]
        for z in range(16, 26):
            for x in (23, 37): [g.set(x, y, z, '#panel' if y < 4 else '#glass' if y < 6 else '#wall') for y in range(2, 8) if z not in (16, 21)]
        for x in range(24, 37): [g.set(x, y, 16, '#wall' if (x + y) % 2 else '#panel') for y in range(2, 8) if x not in (27, 33)]
        k.saddle(23, 16, 37, 26, 8, 'z', 1.25, 2, 2, 'roof', flare=2, edge='dark_prismarine_stairs', frame=False, window=False, fill='#panel') if False else JU.tiers(k, 23, 16, 37, 26, 8, 'z', 2, 'roof', pitch=1.25, step=3)
        for q in range(-2, 3): g.set(30 + q, 1, 28, Mat('base').st('north')); g.set(30 + q, 0, 28, '#base')
        k.start = (30, 2, 25); altar(k, 30, 17, '#gold', 2, 'orange_carpet'); k.pavement(26, 29, 34, 33); [g.set(x, 1, 31, '#base') or g.set(x, 2, 31, '#gold') or g.set(x, 3, 31, lantern('lantern')) for x in (26, 34)]


class Dark(Folk):
    def house(self, k, a, fl, dx, axis='z', role='roof'):
        b, y, top = DA.crooked(k, *a, (5, 4) if fl < 3 else (5, 4, 4), axis, ((0, 1), (1, 1)), pitch=2.0 if axis == 'z' else 1.75); k.entry(dx, a[3], deep=0, hood=False, lamp=False); DA.lampon(k, a[2] - 1, 4, a[3], 'south'); k.start = (dx, 1, a[3] - 2); k.stairs(a[0] + 2, a[1] + 1, 0, 5, 'east'); return y, b[3]

    def roof(self, k, a, y, axis='z', role='roof'): return k.saddle(*a, y, axis, 1.5, 1, 1, flare=1, frame=True, window=True)
    def tone(self): return ('roof', 'roof')

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; k.plinth(*a, 1, batter=False); k.timber(*a, 1, 4, 3, brace=False, box=False, shut=False, sunk=True, skip={('s', i) for i in bay_of(k, x1 - x0, dx - x0, 3)}); k.entry(dx, z1, deep=0, hood=False, lamp=False); k.saddle(*a, 5, axis, 2.0, 1, 1, flare=1, frame=True); k.start = (dx, 1, z1 - 2)

    def temple(self, k):                                                # black, tall and narrow, a rose of violet glass over its door
        g = k.g; k.plinth(25, 11, 35, 27, 2, role='stonew')
        for x in range(25, 36):
            for z in range(11, 28):
                if x in (25, 35) or z in (11, 27): [g.set(x, y, z, '#stonew') for y in range(1, 11)]
        for z in (14, 18, 22):
            for x, d in ((25, -1), (35, 1)): [g.set(x, y, z, 'purple_stained_glass' if y % 3 else 'magenta_stained_glass') for y in range(3, 9)]; [k.stepped(x, z + 2, 'west' if d < 0 else 'east', 0, 8, n=2) for _ in (0,)]
        k.saddle(25, 11, 35, 27, 10, 'z', 2.0, 1, 1)
        for q in ring(2.4): g.set(30 + q[0], 9 + q[1], 27, ('purple', 'magenta', 'pink')[(q[0] * q[0] + q[1] * q[1]) % 3] + '_stained_glass')
        for q in (-1, 0, 1): [g.set(30 + q, y, 27, AIR) for y in range(1, 5 - abs(q))]; g.set(30 + q, 0, 28, '#base')
        for x in (25, 35): [g.set(x + a, y, 27 + b, '#stonew') for y in range(0, 15) for a in (-1, 0, 1) for b in (-1, 0, 1) if not (a == b == 0)]; k.spire(x, 27, 1.8, 15, 9)
        k.start = (30, 1, 24); pews(k, 26, 34, 15, 22, 30); altar(k, 30, 12, 'polished_blackstone', 1, 'purple_carpet'); k.pavement(26, 29, 34, 33); [k.lamp(x, 32, 0) for x in (26, 34)]


class Ash(Folk):
    def house(self, k, a, fl, dx, axis='x', role='roof'):
        x0, z0, x1, z1 = a; h = 5 if fl < 2 else 9; AS.hall(k, *a, h, slits='swe', floors=(5,) if fl > 1 else (), clay=role == 'slate'); AS.iron(k, *a, h, axis, 2, 1, 1.25 if axis == 'x' else 1.75); AS.frames(k, *a, 0, h, (x0, x1), 's'); AS.dr(k, dx, z1); k.start = (dx, 1, z1 - 2)
        if fl > 1: k.stairs(x0 + 2, z0 + 1, 0, 5, 'east')
        return h, z1

    def roof(self, k, a, y, axis='x', role='roof'): return AS.iron(k, *a, y, axis, 2, 1, 1.25)
    def chimney(self, k, x, z, y0, y1): AS.flue(k, x, z, y0, y1, 1)
    def pillar(self, k): return 'polished_blackstone_bricks'
    def tone(self): return ('roof', 'slate')

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; AS.hall(k, *a, 4, slits='we', clay=role == 'slate'); AS.iron(k, *a, 4, axis, 1, 1, 1.25, crest=False); AS.dr(k, dx, z1); k.start = (dx, 1, z1 - 2)

    def temple(self, k):                                                # eight sides of blackstone about a fire that never goes out, a crown over it
        g = k.g; O = k.disc(7, 'oct'); I = k.disc(6, 'oct')
        for q in O:
            x, z = 30 + q[0], 18 + q[1]; k.floors[(x, z)] = 0; g.set(x, 0, z, '#floor' if q in I else '#base')
            if q not in I: [g.set(x, y, z, '#base' if y < 3 else '#trim' if y in (10, 11) else '#wall') for y in range(1, 12)]
        for q in O:
            if q not in I and (abs(q[0]) < 2 or abs(q[1]) < 2): [g.set(30 + q[0], y, 18 + q[1], 'orange_stained_glass' if y % 2 else 'red_stained_glass') for y in range(4, 9)]
        k.spire(30, 18, 7.4, 12, 11, shape='oct', flare=1.2); [k.needle(30 + s * 5, 18 + t * 5, 12, 5) for s in (-1, 1) for t in (-1, 1)]
        for q in (-1, 0, 1): [g.set(30 + q, y, z, AIR) for y in range(1, 5 - abs(q)) for z in (24, 25)]; g.set(30 + q, 0, 26, '#base'); g.set(30 + q, 0, 25, '#base')
        for q in k.disc(1): g.set(30 + q[0], 1, 18 + q[1], '#trim'); 
        g.set(30, 1, 18, 'netherrack'); g.set(30, 2, 18, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'); k.start = (30, 1, 22); altar(k, 30, 12, 'gilded_blackstone', 1, 'red_carpet'); k.pavement(25, 27, 35, 32); AS.gutter(k, 25, 28, 30); AS.gutter(k, 32, 35, 30)


class Ice(Folk):
    def house(self, k, a, fl, dx, axis='z', role='roof'):
        x0, z0, x1, z1 = a; h = 5 if fl < 2 else 9; sk = bay_of(k, x1 - x0, dx - x0); w = {('w', '*'), ('e', '*')} | {('s', i) for i in range(len(k.posts(x1 - x0, 4)) - 1) if i not in sk}
        IC.body(k, *a, h, win=w, floors=(5,) if fl > 1 else ()); IC.shard(k, *a, h, axis, 2.0 if axis == 'z' else 1.5, 1, 1); IC.dr(k, dx, z1); k.start = (dx, 1, z1 - 2)
        if fl > 1: k.stairs(x0 + 2, z0 + 1, 0, 5, 'east')
        IC.ices(k, (x1 + 2, z1 + 1, 1, 6, (.12, .1)), (x0 - 2, z1, .9, 5, (-.15, 0))); return h, z1

    def roof(self, k, a, y, axis='z', role='roof'): return IC.shard(k, *a, y, axis, 1.25, 1, 1)
    def pillar(self, k): return '#trim'

    def cot(self, k, a, dx, axis, role):
        x0, z0, x1, z1 = a; IC.body(k, *a, 4, win={('e', '*'), ('w', '*')}); IC.shard(k, *a, 4, axis, 2.0, 1, 1, window=False); IC.dr(k, dx, z1); k.start = (dx, 1, z1 - 2)

    def temple(self, k):                                                # a hall between leaning blades, light in the ice behind its altar
        g = k.g; IC.body(k, 24, 11, 36, 25, 8, win={('w', '*'), ('e', '*')}); IC.shard(k, 24, 11, 36, 25, 8, 'z', 2.25, 1, 1)
        for q in (-1, 0, 1): [g.set(30 + q, y, 25, AIR) for y in range(1, 5 - abs(q))]; g.set(30 + q, 0, 26, '#base'); [g.set(30 + q, y, 26, AIR) for y in range(1, 5)]
        for y in range(3, 9): [g.set(30 + q, y, 11, 'light_blue_stained_glass' if (y + q) % 2 else 'cyan_stained_glass') for q in (-2, -1, 0, 1, 2)]
        IC.ices(k, (22, 26, 1.6, 15, (.05, 0)), (38, 26, 1.6, 15, (-.05, 0)), (21, 19, 1.3, 10, (.05, 0)), (39, 19, 1.3, 10, (-.05, 0)), (22, 12, 1.4, 12, (.05, .02)), (38, 12, 1.4, 12, (-.05, .02))); k.start = (30, 1, 22); pews(k, 25, 35, 15, 21, 30); altar(k, 30, 12, 'sea_lantern', 1, 'cyan_carpet'); k.pavement(26, 27, 34, 32); [IC.post(k, x, 31) for x in (26, 34)]


OF = {'folk': Folk, 'folk_wa': Wa, 'folk_kara': Kara, 'folk_sand': Sand, 'folk_terra': Terra, 'folk_snow': Snow, 'folk_jungle': Jungle, 'dark': Dark, 'dark_ash': Ash, 'dark_ice': Ice}


# ==================================================================================================== what each of them is
def oven(k, x, z, s):
    """A baker's oven of stone, a fire in its mouth."""
    g = k.g; B_ = Mat('base')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): g.set(x + a, 0, z + b, '#base'); g.set(x + a, 1, z + b, '#base' if (a, b) != (0, 1) else AIR); g.set(x + a, 2, z + b, '#flue' if (a, b) == (0, 0) else B_.st('west' if a > 0 else 'east' if a < 0 else 'north' if b > 0 else 'south'))
    g.set(x, 1, z, 'campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]'); [g.set(x, y, z - 1, '#flue') for y in (2, 3, 4)]; g.set(x, 1, z + 1, '#base|sb|bottom')


def sheets(k, x0, x1, z, y, cols, posts=True):
    """Dyed cloths on their lines."""
    g = k.g
    for x in range(x0, x1 + 1): g.set(x, y, z, 'chain[axis=x,waterlogged=false]') if x not in (x0, x1) else [g.set(x, v, z, k.P['fence']) for v in range(1, y + 1)]
    for i, x in enumerate(range(x0 + 1, x1)): [g.set(x, v, z, cols[(i // 2) % len(cols)] + '_wool') for v in (y - 1, y - 2)] if i % 2 == 0 or (x1 - x0) < 7 else None


def shop_1(A):
    k = A.H('shop_1', 501); A.col = A.c[0]; a = (25, 14, 35, 24); y, b = A.house(k, a, 2, 28, 'x', A.tone()[0]); z = b + 1; f = A.f0; A.chimney(k, 36, 17, 0, y + 7) if f < 3 else None
    k.pavement(23, z, 38, z + 5); q = 3 if f == 3 else 0; oven(k, 37, z + 2, 0); zz = z + 1 + q; T = [(31 + i, zz + (1 if q else 1)) for i in range(4)]
    for i, (x, t) in enumerate(T): k.g.put(x, 1, t + 1, k.wsb('top')); k.g.put(x, 2, t + 1, ('cake[bites=0]', 'potted_dandelion', 'cake[bites=2]', 'candle[candles=2,lit=false,waterlogged=false]')[i])
    k.awning(30, 35, zz, 4, 3, (A.c[0] + '_wool', A.c[1] + '_wool')) if f < 3 else None; k.barrels(24, z + 3, n=3); k.g.put(24, 1, z + 5, 'hay_block[axis=x]'); k.g.put(23, 1, z + 5, 'hay_block[axis=z]'); board(k, A, 26, b, 'hay_block[axis=y]'); return k


def shop_2(A):
    k = A.H('shop_2', 502); A.col = A.c[2]; a = (24, 14, 35, 23); y, b = A.house(k, a, 2, 32, 'x', A.tone()[1]); z = b + 1; f = A.f0; o = 4 if f == 3 else 0
    k.pavement(22, z, 38, z + 6); C_ = [A.c[i] for i in (2, 0, 3, 1, 4)]; sheets(k, 22, 29, z + 3 + o // 2, 5, C_); sheets(k, 22, 29, z + 5 + o // 2, 4, C_[::-1])
    board(k, A, 34, b, A.c[0] + '_wool')
    for i, x in enumerate((34, 36, 38)): k.g.put(x, 1, z + 4 + o // 2, 'water_cauldron[level=3]'); k.g.put(x, 0, z + 5 + o // 2, C_[i] + '_concrete'); k.g.put(x - 1, 1, z + 4 + o // 2, C_[i] + '_wool') if i else None
    return k


def shop_3(A):
    k = A.H('shop_3', 503); A.col = A.c[4]; a = (25, 14, 34, 23); y, b = A.house(k, a, 2, 30, 'z', A.tone()[0]); z = b + 1; o = 4 if A.f0 == 3 else 0
    k.pavement(23, z, 37, z + 5 + o // 2); board(k, A, 33, b, 'emerald_block' if not A.P.get('dark') else 'amethyst_block')
    for x0, x1 in ((23, 27), (33, 37)):                                 # her herbs, bed by bed
        for x in range(x0, x1 + 1):
            for t in range(z + 2, z + 5): k.g.set(x, 0, t, 'podzol' if A.P.get('dark') else 'grass_block[snowy=false]'); k.g.put(x, 1, t, (('crimson_roots', 'dead_bush', 'crimson_fungus') if A.n == 'dark_ash' else ('allium', 'fern', 'brown_mushroom', 'dead_bush') if A.P.get('dark') else ('allium', 'azure_bluet', 'blue_orchid', 'lily_of_the_valley', 'poppy'))[(x + t) % (3 if A.n == 'dark_ash' else 4)] if A.n != 'dark_ash' else 'dead_bush') if A.n not in ('dark_ash',) else k.g.set(x, 0, t, 'crimson_nylium') or k.g.put(x, 1, t, ('crimson_roots', 'crimson_fungus')[(x + t) % 2])
    k.g.put(29, 1, z + 4 + o // 2, 'decorated_pot[cracked=false,facing=south,waterlogged=false]'); k.g.put(31, 1, z + 4 + o // 2, 'decorated_pot[cracked=false,facing=south,waterlogged=false]'); return k


def shop_4(A):
    k = A.H('shop_4', 504); A.col = A.c[1]; a = (22, 14, 32, 23); y, b = A.house(k, a, 1, 26, 'x', A.tone()[0]); z = b + 1; g = k.g; w = A.P.get('stone', 'stone_bricks')
    x0 = 34 + (1 if A.f0 == 3 or A.n in ('folk_wa', 'folk_kara') else 0); k.pavement(20, z, 42, z + 5); A.open(k, (x0, 15, x0 + 8, 23), 5, 'x', A.tone()[1] if A.n != 'folk_sand' else 'roof', 4)
    for i in range(3): [g.put(x, 1 + (1 if i == 2 else 0), 16 + (i % 2) + (0 if i < 2 else 0), k.log('x')) for x in range(x0 + 1, x0 + 7)]
    for x, t, h in ((x0 + 1, 20, 2), (x0 + 2, 20, 1), (x0 + 1, 21, 1), (x0 + 6, 20, 2), (x0 + 6, 21, 1)): [g.put(x, v, t, Mat('base').b) for v in range(1, h + 1)]
    g.put(x0 + 4, 1, 20, 'stonecutter[facing=south]'); g.put(x0 + 4, 1, 22, 'crafting_table'); g.put(x0 + 2, 1, z + 3, Mat('trim').b); g.put(x0 + 3, 1, z + 3, Mat('trim').b); g.put(x0 + 2, 2, z + 3, Mat('trim').sb('bottom')); k.woodpile(x0 + 5, z + 3, 3, 'x', 2); k.barrels(21, z + 4, n=2); board(k, A, 30, b, 'chiseled_stone_bricks'); return k


def shop_5(A):
    k = A.H('shop_5', 505); A.col = A.c[3]; a = (21, 14, 31, 23); y, b = A.house(k, a, 1, 28, 'x', A.tone()[1]); z = b + 1; g = k.g; F = A.P.get('fence') or k.P['fence']; F = k.P.get('fence', 'oak_fence')
    x0 = 33 + (1 if A.f0 == 3 or A.n in ('folk_wa', 'folk_kara') else 0); A.open(k, (x0, 14, x0 + 9, 21), 5, 'x', A.tone()[0], 3)
    for x in range(x0, x0 + 10):                                        # the stalls: a back wall, rails between, a rack of hay
        [g.set(x, v, 14, k.P.get('plank', 'oak_planks') if (x - x0) % 3 else A.pillar(k)) for v in (1, 2, 3)]
        if (x - x0) % 3 == 0: [g.put(x, 1, t, F) for t in range(15, 21)]
        else: g.put(x, 1, 15, 'hay_block[axis=x]' if (x - x0) % 3 == 1 else 'water_cauldron[level=3]'); g.set(x, 0, 16, 'coarse_dirt'); g.set(x, 0, 18, 'coarse_dirt')
    k.pavement(20, z, x0 + 10, z + 5)
    for x in range(x0 - 1, x0 + 11): [g.put(x, 1, t, F) for t in ((z + 5,) if (x - x0) not in (3, 4) else ())]
    for i, x in enumerate((x0 + 6, x0 + 8)): [g.put(x, v, z + 3, F) for v in (1, 2)]; g.put(x + 1, 2, z + 3, F) if not i else None                        # hides on a frame
    g.put(x0 + 7, 1, z + 3, 'brown_wool'); g.put(x0 + 7, 2, z + 3, 'brown_wool'); g.put(22, 1, z + 3, 'hay_block[axis=x]'); g.put(23, 1, z + 3, 'hay_block[axis=x]'); g.put(22, 2, z + 3, 'hay_block[axis=x]'); g.put(24, 1, z + 4, 'water_cauldron[level=3]'); board(k, A, 23, b, 'brown_wool'); return k


def hall_1(A):
    k = A.H('hall_1', 506); A.col = A.c[2]; a = (22, 12, 38, 24); y, b = A.house(k, a, 2, 30, 'x', A.tone()[1]); z = b + 1; o = 4 if A.f0 == 3 else 0; g = k.g; k.pavement(22, z, 38, z + 5 + o // 2)
    f = A.f0
    for x in (25, 28, 32, 35):                                          # benches and desks
        for t in (19, 21):
            if all(g.get(q, f + 1, t) in (None, AIR) for q in (x, x + 1)) and g.get(x, f, t): g.put(x, f + 1, t, k.wsb('top')); g.put(x + 1, f + 1, t, k.wsb('top')) if x + 1 < 38 else None
    for x in (23, 37): k.lamp(x, z + 4 + o // 2, 0)
    k.bench(26, z + 3 + o // 2, 'south', 2); k.bench(33, z + 3 + o // 2, 'south', 2); return k


def hall_2(A):
    k = A.H('hall_2', 507); A.temple(k); return k


def hall_3(A):
    k = A.H('hall_3', 508); A.col = A.c[4]; a = (22, 12, 38, 25); y, b = A.house(k, a, 1, 30, 'x', A.tone()[0]); z = b + 1; f = A.f0; g = k.g; o = 4 if f == 3 else 0
    for x in range(24, 37):                                             # the pool: steps down on one side, a kerb, light under the water
        for t in range(14, 20):
            e = x in (24, 36) or t in (14, 19)
            if f == 3: g.set(x, f - 1, t, '#base'); g.set(x, f - 2, t, '#base')
            g.set(x, f, t, '#trim' if e else 'water[level=0]'); [g.set(x, f + v, t, AIR) for v in (1, 2, 3)]
            if not e: g.set(x, f - 1, t, 'sea_lantern' if (x - 24) % 4 == 2 and t == 16 else '#base') if f else k.keepoff.add((x, 1, t))
            k.keepoff.add((x, f + 1, t)) if not e else None
    k.pavement(22, z, 38, z + 5 + o // 2)
    for x in (24, 36): g.put(x, 1, z + 3 + o // 2, '#trim'); g.put(x, 2, z + 3 + o // 2, 'campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]')                # the fires that heat it
    k.barrels(26, z + 4 + o // 2, n=2); A.chimney(k, 39, 17, 0, y + 6) if f < 3 else None; k.bench(33, z + 4 + o // 2, 'south', 2); return k


def hall_4(A):
    k = A.H('hall_4', 509); g = k.g; a = (21, 13, 39, 25); A.open(k, a, 6, 'x', A.tone()[1], 6); C_ = A.c; goods = ('melon', 'pumpkin', 'hay_block[axis=y]', 'barrel[facing=up,open=false]', 'red_wool', 'decorated_pot[cracked=false,facing=south,waterlogged=false]', 'honeycomb_block', 'moss_block')
    for i, (x, t) in enumerate(((23, 15), (29, 15), (35, 15), (23, 21), (29, 21), (35, 21))):                                # six stalls, each its colour
        c = C_[i % 5]
        for q in range(3): g.put(x + q, 1, t + 1, k.wsb('top')); g.put(x + q, 2, t + 1, ('potted_poppy', 'cake[bites=0]', 'candle[candles=3,lit=false,waterlogged=false]', 'potted_cactus', 'decorated_pot[cracked=false,facing=south,waterlogged=false]')[(i + q) % 5]); g.put(x + q, 1, t - 1, goods[(i * 3 + q) % 8]); g.put(x + q, 4, t, c + '_wool'); g.put(x + q, 4, t + 1, 'white_wool' if c != 'white' else 'light_gray_wool')
        for q in (-1, 3): [g.put(x + q, v, t, k.P['fence'] if 'fence' in k.P else 'oak_fence') for v in (1, 2, 3)]; g.put(x + q, 4, t, c + '_wool')
    k.pavement(19, 11, 41, 29); k.start = (33, 1, 19); [k.lamp(x, 28, 0) for x in (20, 40)]; k.barrels(37, 27, n=3); k.barrels(22, 27, n=2); k.stall(29, 28, 4, (C_[0] + '_wool', C_[1] + '_wool')); return k


def hall_5(A):
    k = A.H('hall_5', 510); A.col = A.c[1]; g = k.g
    if A.n == 'folk_terra':
        for x, t, h in ((24, 15, 7), (31, 14, 9), (38, 16, 7), (27, 22, 6)): TE.granary(k, x, t, h)
        a = (31, 20, 38, 26); A.cot(k, a, 35, 'x', 'roof'); k.pavement(22, 12, 41, 30); TE.jars(k, (29, 27), (28, 27), (40, 24)); return k
    a = (24, 13, 35, 24); y, b = A.house(k, a, 2, 30, 'z', A.tone()[1]); z = b + 1; o = 4 if A.f0 == 3 else 0; k.pavement(21, z, 39, z + 5 + o // 2)
    if A.f0 < 3:
        for v in range(2): g.put(27, y + 2, b + 2 + v, k.log('z'))                                       # the hoist
        g.set(27, y + 2, b, k.log('z')) if not g.empty(27, y + 2, b) else None; g.set(27, y + 2, b + 1, k.log('z')); [g.set(27, v, b + 3, 'chain[axis=y,waterlogged=false]') for v in range(y - 2, y + 2)]; g.set(27, y - 3, b + 3, 'hay_block[axis=y]')
    for i, (x, t) in enumerate(((22, 3), (23, 3), (22, 4), (36, 3), (37, 3), (37, 4), (38, 4))): g.put(x, 1, z + t + o // 2, ('hay_block[axis=x]', 'barrel[facing=up,open=false]', 'hay_block[axis=z]')[i % 3])
    g.put(22, 2, z + 3 + o // 2, 'hay_block[axis=x]'); g.put(37, 2, z + 3 + o // 2, 'barrel[facing=south,open=false]'); return k


def cot_1(A):                                                           # one room, one bed
    k = A.H('cot_1', 511); A.col = A.c[0]; A.cot(k, (27, 17, 34, 23), 30, 'x', A.tone()[1] if A.n != 'folk_terra' else 'straw'); k.pavement(26, 24, 35, 26); k.barrels(33, 25, n=2) ; k.g.put(27, 1, 25, k.P.get('fence', 'oak_fence')); k.g.put(27, 2, 25, lantern(k.P['lamp'])); return k


def cot_2(A):                                                           # a workshop open in front
    k = A.H('cot_2', 512); A.col = A.c[2]; g = k.g; A.open(k, (26, 16, 34, 22), 4, 'x', A.tone()[0], 4)
    for x in range(26, 35): [g.set(x, v, 16, '#wall' if (x - 26) % 4 else A.pillar(k)) for v in (1, 2, 3)]
    for z in range(17, 20): [g.set(x, v, z, '#wall') for x in (26, 34) for v in (1, 2, 3)]
    for x in (28, 29, 31, 32): g.put(x, 1, 20, k.wsb('top'))
    g.put(28, 2, 20, 'candle[candles=2,lit=true,waterlogged=false]'); g.put(32, 2, 20, 'potted_fern'); k.start = (30, 1, 21); k.pavement(26, 23, 34, 25); return k


def cot_3(A):                                                           # a store for one family's winter
    k = A.H('cot_3', 513); A.col = A.c[3]; A.cot(k, (27, 16, 33, 23), 30, 'z' if A.n not in ('folk_kara',) else 'x', A.tone()[0]); k.pavement(26, 24, 34, 26); k.woodpile(26, 25, 3, 'x', 2); k.g.put(33, 1, 25, 'hay_block[axis=x]'); k.g.put(34, 1, 25, 'hay_block[axis=x]'); k.g.put(33, 2, 25, 'hay_block[axis=x]'); return k


ALL = (shop_1, shop_2, shop_3, shop_4, shop_5, hall_1, hall_2, hall_3, hall_4, hall_5, cot_1, cot_2, cot_3)


def shops(P, which=None):
    A = OF[P['dir']](P); out = []
    for f in ALL:
        if which and f.__name__ not in which: continue
        k = f(A); left = k.furnish(ITEMS[f.__name__]); out.append((k, left))
    return out


if __name__ == '__main__':
    import os, subprocess, sys, traceback
    import grandlook
    col, out, n = sys.argv[1:4]; P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); a, x, z, deep = [], 0, 0, 0; A = OF[n](P)
    for f in ALL:
        if len(sys.argv) > 4 and f.__name__ not in sys.argv[4:]: continue
        try: k = f(A); left = k.furnish(ITEMS[f.__name__])
        except Exception as e: print(n, f.__name__, 'FAILED', traceback.format_exc().splitlines()[-3:]); continue
        s = k.save(out)
        if x + s[0] > 118: x, z, deep = 0, z + deep + 5, 0
        a.append('%s/growth/%s/%s.nbt@%d,0,%d' % (out, n, k.nm, x, z)); x += s[0] + 4; deep = max(deep, s[2]); print(n, k.nm, s, 'NOT IN %s' % left if left else '')
    gr = 'sand' if 'sand' in n else 'snow_block' if n in ('dark_ice', 'folk_snow') else 'red_sand' if 'terra' in n else 'coarse_dirt' if n == 'dark' else 'blackstone' if n == 'dark_ash' else 'grass_block'
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'), col, '%s/S_%s.png' % (out, n), 'se'] + a + ['--fov=48', '--eye=60,72,%d' % (z + deep + 58), '--at=58,0,%d' % ((z + deep) // 2 - 4), '--size=1700x1150', '--ground=' + gr], stdout=subprocess.DEVNULL)
