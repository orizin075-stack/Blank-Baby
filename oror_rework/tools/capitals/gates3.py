"""The three doors that stand in the old worlds and lead to the great cities (each kept with its city's drawings, stood by metro/MetroGate.java): a golden pass in the Nether, a violet one on the End's outer islands, and in the
overworld a stair down to a train. One stands in the middle, on the round of light, and is taken there. y 0 is the ground's top block; eight courses of foundation under it."""
import math

from kit3 import *  # noqa: F401,F403


def floor(d, r, s, rim, deep):
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            q = max(abs(x), abs(z), (abs(x) + abs(z)) / 1.42)
            if q > r + .3: continue
            for y in range(-9, 0): d.set(x, y, z, deep) if q < r - max(0, -y - 3) * .6 else None
            d.set(x, 0, z, rim if q > r - .9 else s(x, z, q))
            for y in range(1, 21): d.set(x, y, z, 'air')


def purgatory():
    d = D(1); BR, PB, GO, RB = 'polished_blackstone_bricks', 'polished_blackstone', 'gold_block', 'red_nether_bricks'; floor(d, 12, lambda x, z, q: 'ochre_froglight[axis=y]' if q < 1.5 else GO if 2.4 < q < 3.4 or abs(q - 8) < .5 else RB if (x + z) % 2 else BR, GO, 'blackstone')
    for s in (-1, 1):                                                   # two pylons that lean back, a pointed arch between
        for y in range(1, 18):
            a, b, w = 5, 10 - y // 6, 4 - y // 7
            for x in range(a, b + 1):
                for z in range(-w, w + 1):
                    e = min(x - a, b - x, w - abs(z)); v = PB if y < 3 else GO if y in (4, 13) and e == 0 else RB if e == 0 and abs(z) <= w - 2 and x not in (a, b) else BR; d.set(s * x, y, z, v if e < 1 or y < 3 else 'magma_block' if y % 3 == 0 else BR)
        d.box(s * 5, 18, -3, s * 9, 18, 3, GO); [d.set(s * x, 19, z, PB) for x in (5, 7, 9) for z in (-3, 0, 3)]; d.box(s * 7, 18, 0, s * 7, 19, 0, 'netherrack'); d.set(s * 7, 20, 0, 'fire[age=0,east=false,north=false,south=false,up=false,west=false]')
        for z in (-9, 9): d.box(s * 8, 1, z, s * 8, 3, z, 'polished_blackstone_brick_wall'); d.set(s * 8, 4, z, 'shroomlight'); d.set(s * 8, 5, z, sb(PB))
    for x in range(-5, 6):
        v = 13 - int((abs(x) / 5) ** 2.2 * 5)
        for z in range(-2, 3): d.box(x, v, z, x, 15, z, BR); d.set(x, v, z, GO); d.set(x, 16, z, GO if abs(z) == 2 else PB); (abs(z) == 2 and x % 2 == 0) and d.set(x, 17, z, PB)
    d.set(0, 14, 2, 'ochre_froglight[axis=y]'); d.set(0, 14, -2, 'ochre_froglight[axis=y]'); d.chest(-3, 1, -8, 'south', 'chests/bastion_other'); return d.done()


def terminus():
    d = D(2); E, V, W, OB = 'end_stone_bricks', 'purpur_block', 'smooth_quartz', 'obsidian'; floor(d, 11, lambda x, z, q: 'pearlescent_froglight[axis=y]' if q < 1.5 else V if abs(q - 4) < .5 or abs(x) == abs(z) else W if (x + z) % 2 else E, V, 'end_stone')
    for s in (-1, 1):
        for y in range(1, 20):
            t = y / 20; m, w = 6.4 + 1.6 * math.sin(math.pi * t) - 1.6 * t, 2.9 * (1 - t ** 2.6) ** .8
            for x in range(3, 12):
                for z in range(-3, 4):
                    if abs(x - m) <= w and abs(z) <= 3 - 2 * t: e = min(w - abs(x - m), 3 - 2 * t - abs(z)); d.set(s * x, y, z, V if w - abs(x - m) < .9 else 'magenta_stained_glass' if abs(z) > 1.4 - t and y % 6 in (2, 3, 4) else W)
        d.set(s * 5, 20, 0, "end_rod[facing=up]"); [d.box(s * 7, 1, z, s * 7, 3, z, 'end_stone_brick_wall') or d.set(s * 7, 4, z, 'pearlescent_froglight[axis=y]') for z in (-7, 7)]
    for a in range(-24, 25): t = a / 24 * math.pi / 2 * .94; X, Y = 5 * math.sin(t) , 9 + 5 * math.cos(t); d.set(round(X), round(Y), 0, 'crying_obsidian'); d.set(round(X), round(Y) + 1, 0, V)
    d.chest(3, 1, -7, 'south', 'chests/end_city_treasure'); return d.done()


def jackpot():
    """A way down as in the great cities of a hundred years ago: iron and glass over a stair, two lamps, its name in light."""
    d = D(3); I, G, W, B = 'waxed_oxidized_cut_copper', 'gold_block', 'smooth_quartz', 'polished_blackstone'; floor(d, 10, lambda x, z, q: 'sea_lantern' if q < 1.5 else B if q < 3.4 else W if (x // 2 + z // 2) % 2 else 'polished_andesite', G, 'smooth_stone')
    for x in (-5, 5):
        for z in range(-7, 5, 3): d.box(x, 1, z, x, 6, z, 'waxed_oxidized_copper')
        for z in range(-7, 3): d.set(x, 1, z, I) if d.get(x, 1, z) == 'air' else None; [d.set(x, y, z, 'light_blue_stained_glass_pane') for y in (2, 3, 4) if d.get(x, y, z) == 'air']
    for z in range(-8, 7):
        for x in range(-7, 8): y = 7 + round(3 * math.cos(x / 7 * 1.4)) + (1 if z > 4 else 0); d.set(x, y, z, I if abs(x) == 7 or z in (-8, 6) or x == 0 else 'white_stained_glass')
    d.box(-4, 1, -7, 4, 5, -7, 'bricks'); [d.set(x, y, -7, 'yellow_stained_glass') for x in (-3, -2, 2, 3) for y in (3, 4)]; d.box(-5, 6, 7, 5, 8, 7, 'black_concrete'); [d.set(x, 7, 7, 'ochre_froglight[axis=y]') for x in range(-4, 5) if x % 2 == 0]; [d.set(x, y, 7, G) for x in range(-5, 6) for y in (6, 8) if x % 5 == 0]
    for s in (-1, 1):                                                   # two lamps like stalks
        d.box(s * 7, 1, 7, s * 7, 7, 7, 'waxed_oxidized_copper'); d.set(s * 6, 8, 7, I); d.set(s * 7, 8, 7, I); d.set(s * 6, 7, 7, 'shroomlight'); d.box(s * 8, 1, 4, s * 8, 1, 6, 'grass_block[snowy=false]'); [d.set(s * 8, 2, z, 'azalea') for z in (4, 5, 6)]
    for x in (-3, 3): d.set(x, 1, -5, st('dark_oak_planks', 'north')); d.set(x, 1, -4, st('dark_oak_planks', 'north'))
    d.chest(0, 1, -6, 'south', 'chests/simple_dungeon'); return d.done()


if __name__ == '__main__':
    import os
    from metro import City, look, table
    c = City('x', 80, 0, 80, 'stone'); c.H[:] = 20; c.C[:] = c.col([(0, 0, 'smooth_stone')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    for i, f in enumerate((purgatory, terminus, jackpot)): c.draw('d%d' % i, f()); c.stand('d%d' % i, -32 + i * 32, 20, 0)
    raw = '/tmp/dr.raw'; c.raw(raw, table()); look(raw, [(S + 'ph_a.png', (12, 38, 52), (0, 27, 0), 66, (1500, 700), 4)], 'day')
