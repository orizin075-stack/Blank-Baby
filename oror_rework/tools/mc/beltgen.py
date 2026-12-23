"""(r113, the user: "王都の外の兵器格納庫や屋内なんかも見直して") The outer belt of the capital: its stores, barns, hangars, and what is
in them.

    python3 -I tools/mc/beltgen.py <out dir> <cap.npy> <cap.json> <garrison.json>     writes belt.npz and belt.json
    then tools/citadel/belt.py puts it in the capital's template.

There stood twelve bare stone halls as high as a church, eight of them across the farm road, with a ladder and a table in
them; barns like them on the fields; concrete boxes for the tanks; the aircraft in the rain. Now: at the road's corners
arsenals one drives through, shells on one side and the smiths on the other, the armoury above; by the avenues the gun
foundries, their cranes and barrels on the trestles; the airfields' headquarters with a glass watch room, a roof on posts
over the parked aircraft; yards for the horse; tithe barns; hangars under a vault with workshops along the back. The
towers', redoubts' and forts' rooms are furnished for those who are in them. The tanks, guns, their stations and stores
stay where they were. The capital's own coordinates; the ground is 64.
"""
import json
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fortgen as F  # noqa: E402
import kingdomgen as K  # noqa: E402
import capitalgen as P  # noqa: E402
import towngen as T  # noqa: E402
from fortgen import VEC, frame  # noqa: E402
from structgen import OPP  # noqa: E402

G, S = 64, 65
T.LIM, T.Y0, T.Y1 = 610, 60, 130
GOLD = P.GOLD


class Belt(T.Town):
    def __init__(self, cap, names):
        self.cap, self.cnames = cap, names
        self.short = [n.split(':')[1] for n in names]
        T.KEEP[:] = []
        super().__init__()
        self.rects, self.hold = [], []
        self.stock, self.r = [], random.Random(4711)

    def ok(self, x, y, z):
        return -T.LIM <= x <= T.LIM and -T.LIM <= z <= T.LIM and T.Y0 <= y <= T.Y1 and not any(a <= x <= d and b <= y <= e and c <= z <= f for a, b, c, d, e, f in self.hold)

    def held(self, x, z):
        return False

    def cur(self, x, y, z):
        """What the capital has there now, the new work over it."""
        s = self.b.get((x, y, z), (None,))[0]
        if s:
            return s
        if any(a <= x <= c and b <= z <= d and y >= G + 1 for a, b, c, d in self.rects) and not any(a <= x <= d and b <= y <= e and c <= z <= f for a, b, c, d, e, f in self.hold):
            return 'air'
        return self.short[self.cap[x + 640, y - 48, z + 640]]

    def begin(self, x0, z0, x1, z1):
        self.rects.append((x0, z0, x1, z1))
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                self.ground(x, z, 'cobblestone' if (x * 7 + z * 5) % 9 < 3 else 'stone_bricks' if (x + z) % 3 else 'andesite')

    PLAIN = {GOLD: 'polished_andesite', 'smooth_quartz_slab': 'smooth_stone_slab', 'smooth_quartz': 'smooth_stone', 'quartz_bricks': 'stone_bricks', 'quartz_pillar[axis=y]': 'polished_andesite', 'quartz_stairs': 'stone_brick_stairs',
             'chiseled_quartz_block': 'chiseled_stone_bricks', 'calcite': 'bricks', 'diorite_wall': 'stone_brick_wall', 'polished_diorite': 'stone_bricks'}

    def ungild(self, x0, z0, x1, z1):
        """A store is no palace: brick and grey stone for its white, and no gold."""
        a = self.b.a[x0 + T.LIM:x1 + T.LIM + 1, :, z0 + T.LIM:z1 + T.LIM + 1]
        for i, n in enumerate(list(self.b.names)):
            if n is None or not (a == i).any():
                continue
            for k, v in self.PLAIN.items():
                if n == k or n.split('[')[0] == k and '[' in n:
                    self.b[(0, T.Y0, 0)] = (v + n[len(k):] if '[' not in k else v, None)
                    a[a == i] = self.b.a[self.b.at((0, T.Y0, 0))]; self.b.pop((0, T.Y0, 0)); break


class Way:
    """A building's own directions: a along its road, b across it."""
    def __init__(self, c, x0, z0, axis):
        self.c, self.x0, self.z0, self.axis = c, x0, z0, axis

    def p(self, a, y, b):
        return (self.x0 + a, y, self.z0 + b) if self.axis == 'x' else (self.x0 + b, y, self.z0 + a)

    def f(self, d):
        return ({'a+': 'east', 'a-': 'west', 'b+': 'south', 'b-': 'north'} if self.axis == 'x' else {'a+': 'south', 'a-': 'north', 'b+': 'east', 'b-': 'west'})[d]

    def ax(self, d):
        return ({'a': 'x', 'b': 'z'} if self.axis == 'x' else {'a': 'z', 'b': 'x'})[d]

    def set(self, a, y, b, s):
        self.c.set(*self.p(a, y, b), s)

    def put(self, a, y, b, s):
        self.c.put(*self.p(a, y, b), s)

    def fill(self, a0, y0, b0, a1, y1, b1, s):
        p, q = self.p(a0, y0, b0), self.p(a1, y1, b1)
        self.c.fill(min(p[0], q[0]), p[1], min(p[2], q[2]), max(p[0], q[0]), q[1], max(p[2], q[2]), s)

    def cut(self, a0, y0, b0, a1, y1, b1):
        p, q = self.p(a0, y0, b0), self.p(a1, y1, b1)
        self.c.cut(min(p[0], q[0]), p[1], min(p[2], q[2]), max(p[0], q[0]), q[1], max(p[2], q[2]))

    def get(self, a, y, b):
        return self.c.get(*self.p(a, y, b))

    def keep(self, th, a, y, b, d, kind='chest'):
        self.c.keep(th, *self.p(a, y, b), self.f(d), kind)


# ================================================================================================ things
def shells(w, a, y, b, n=3):
    """Shells on a rack: brass, standing."""
    for k in range(n):
        w.put(a + k, y, b, 'smooth_stone_slab[type=bottom]' if False else 'stripped_spruce_log[axis=%s]' % w.ax('a')); w.put(a + k, y + 1, b, 'lightning_rod[facing=up]')


def crates(w, a, y, b, r):
    w.put(a, y, b, 'barrel[facing=up,open=false]')
    if r.random() < .55:
        w.put(a, y + 1, b, 'barrel[facing=up,open=false]' if r.random() < .6 else 'spruce_slab[type=bottom]')


def rack(w, a, y, b, d, n):
    """Rifles in a rack against the wall behind (d: the way it faces)."""
    for k in range(n):
        w.put(a + k, y, b, 'dark_oak_slab[type=top]'); w.put(a + k, y + 1, b, 'iron_bars'); w.put(a + k, y + 2, b, 'dark_oak_trapdoor[facing=%s,half=top,open=false]' % w.f(d))


def cannon(w, a, y, b, n=9):
    """A gun barrel on its trestles, turned along the hall."""
    for k in (1, n - 2):
        w.fill(a + k, y, b - 1, a + k, y, b + 1, 'dark_oak_log[axis=%s]' % w.ax('b')); w.put(a + k, y + 1, b - 1, 'dark_oak_stairs[facing=%s,half=bottom]' % w.f('b-')); w.put(a + k, y + 1, b + 1, 'dark_oak_stairs[facing=%s,half=bottom]' % w.f('b+'))
    for k in range(n):
        w.set(a + k, y + 1 if False else y + 2, b, 'polished_basalt[axis=%s]' % w.ax('a') if k < n - 3 else 'iron_block' if k == n - 1 else 'polished_deepslate')
        if k >= n - 3:
            w.set(a + k, y + 1, b, 'polished_deepslate')
        elif w.get(a + k, y + 1, b) is None and k in (1, 2):
            w.set(a + k, y + 1, b, 'dark_oak_log[axis=%s]' % w.ax('b'))
    w.set(a + n - 2, y + 3, b, 'polished_deepslate_slab[type=bottom]')


def bench(w, a, y, b, r, n):
    """A smith's row: what a workshop has along its wall."""
    kinds = ['smithing_table', 'crafting_table', 'grindstone[face=floor,facing=%s]' % w.f('b+'), 'anvil[facing=%s]' % w.f('a+'), 'blast_furnace[facing=%s,lit=false]' % w.f('b+'), 'stonecutter[facing=%s]' % w.f('b+'), 'cauldron', 'fletching_table', 'barrel[facing=up,open=false]']
    r.shuffle(kinds)
    for k in range(n):
        w.put(a + k, y, b, kinds[k % len(kinds)])


def bunks(w, a, y, b, n, d, color):
    """Beds along a wall, heads to it, a locker by every other one. d: 'b+' or 'b-', the way the head points."""
    s = 1 if d == 'b+' else -1
    for k in range(0, n, 2):
        foot, head = w.p(a + k, y, b), w.p(a + k, y, b + s)
        if w.c.get(*foot) is None and w.c.get(*head) is None:
            f = w.f(d)
            w.c.set(*foot, f'{color}_bed[facing={f},part=foot]', {'id': 'minecraft:bed'}); w.c.set(*head, f'{color}_bed[facing={f},part=head]', {'id': 'minecraft:bed'})
            if k % 4 == 0:
                w.keep('home', a + k + 1, y, b + s, 'b-' if d == 'b+' else 'b+')


def stairwell(c, cx, cz, y0, y1, r=2.6):
    K.spiral(c, cx, cz, .8, r, y0, y1, 1.9, .6, 'stone_bricks'); c.fill(cx, y0 + 1, cz, cx, y1 + 1, cz, 'polished_andesite')


# ================================================================================================ the arsenals
def shell(c, x0, z0, x1, z1, floors, fh, roof=8, wall='brick', bay=6):
    P.pile(c, x0, z0, x1, z1, floors, fh, 'nsew', wall, bay, G, lit=floors > 1)
    P.mansard(c, x0, z0, x1, z1, G + floors * fh + 1, roof, bay, 'nsew', chim=True)
    c.ungild(x0 - 3, z0 - 3, x1 + 3, z1 + 3)


def arsenal(c, x0, z0, x1, z1, axis, tower=False):
    """At a corner of the farm road: the road goes through it under an arch."""
    c.begin(x0 - 2, z0 - 2, x1 + 2, z1 + 2)
    shell(c, x0, z0, x1, z1, 2, 9)
    w = Way(c, x0, z0, axis)
    La, Wb = (x1 - x0, z1 - z0) if axis == 'x' else (z1 - z0, x1 - x0)
    m = Wb // 2
    r = c.r
    # the way through: seven wide, vaulted
    w.cut(-2, S, m - 3, La + 2, S + 6, m + 3)
    for a in range(-2, La + 3):
        for b in range(-3, 4):
            w.set(a, G, m + b, 'polished_andesite' if abs(b) == 3 else 'stone_bricks' if (a + b) % 3 else 'cobblestone')
            if 0 <= a <= La:
                if abs(b) == 3:
                    w.set(a, S + 6, m + b, 'stone_bricks'); w.set(a, S + 5, m + b, 'stone_brick_stairs[facing=%s,half=top]' % w.f('b-' if b < 0 else 'b+'))
                w.set(a, S + 7, m + b, 'stone_bricks')
        if 0 <= a <= La:
            for s in (-4, 4):
                for y in range(S, S + 8):
                    w.set(a, y, m + s, 'bricks' if y > S + 1 else 'stone_bricks')
            if a % 7 == 3:
                w.set(a, S + 6, m, 'lantern[hanging=true]')
    for a in (-1, La + 1):                                          # the arch' stones, a beam and hoist over it
        for b in range(-5, 6):
            if abs(b) in (4, 5):
                w.fill(a, S, m + b, a, S + 7, m + b, 'smooth_stone' if abs(b) == 4 else 'stone_bricks')
            w.set(a, S + 8, m + b, 'smooth_stone')
        w.set(a, S + 9, m, 'chiseled_stone_bricks')
        o = -1 if a < 0 else 1
        for k in range(0, 4):
            w.set(a + o * k, S + 16, m, 'dark_oak_log[axis=%s]' % w.ax('a'))
        w.fill(a + o * 3, S + 13, m, a + o * 3, S + 15, m, 'chain[axis=y]'); w.set(a + o * 3, S + 12, m, 'barrel[facing=up,open=false]')
    for s, b0, b1 in ((-1, 2, m - 5), (1, m + 5, Wb - 2)):          # the two sides
        for a in (La // 2 - 1, La // 2, La // 2 + 1):
            w.cut(a, S, m + s * 4, a, S + 3, m + s * 4); w.set(a, S + 4, m + s * 4, 'smooth_stone')
        inner, outer = (b1, b0) if s < 0 else (b0, b1)
        if s < 0:                                                    # shells and powder
            for b in range(b0, b1 + 1, 3):
                for a in list(range(3, La // 2 - 3, 5)) + list(range(La // 2 + 4, La - 4, 5)):
                    shells(w, a, S, b, 3)
            for a in range(3, La - 2, 2):
                if abs(a - La // 2) > 3 and w.get(a, S, outer) is None:
                    crates(w, a, S, outer, r)
            for a in (4, La - 4):
                w.keep('armoury', a, S, inner, 'b-' if s > 0 else 'b+'); w.keep('armoury', a + (1 if a < 9 else -1), S, inner, 'b+')
        else:                                                        # the smiths
            bench(w, 3, S, outer, r, La // 2 - 5); bench(w, La // 2 + 3, S, outer, r, La // 2 - 5)
            for a in (6, La - 7):
                w.put(a, S, (b0 + b1) // 2, 'anvil[facing=%s]' % w.f('a+')); w.put(a + 1, S, (b0 + b1) // 2, 'spruce_slab[type=top]'); w.fill(a, S + 5, (b0 + b1) // 2, a, S + 7, (b0 + b1) // 2, 'chain[axis=y]')
            w.keep('store', 3, S, inner, 'b-'); w.keep('store', La - 3, S, inner, 'b-')
    # above: the armoury, its racks down the middle, the guard's beds at the ends, a table with the maps
    Y = S + 9
    for a in range(5, La - 7, 6):
        for b in (m - 5, m + 5):
            if 3 <= b <= Wb - 3:
                rack(w, a, Y, b, 'b+' if b < m else 'b-', 4)
    bunks(w, 4, Y, 3, La - 8, 'b-', 'red'); bunks(w, 8, Y, Wb - 3, La - 12, 'b+', 'blue')
    for a in range(La // 2 - 3, La // 2 + 4):
        w.put(a, Y, m, 'dark_oak_slab[type=top]')
    w.put(La // 2, Y + 1, m, 'lantern[hanging=false]'); w.put(La // 2 + 2, Y + 1, m, 'candle[candles=3,lit=true]')
    for a in (La // 2 - 2, La // 2 + 1):
        w.put(a, Y, m - 1, 'dark_oak_stairs[facing=%s,half=bottom]' % w.f('b-')); w.put(a, Y, m + 1, 'dark_oak_stairs[facing=%s,half=bottom]' % w.f('b+'))
    w.put(La // 2 - 5, Y, m, 'cartography_table'); w.keep('armoury', La // 2 + 5, Y, m, 'b+')
    p = w.p(4, 0, Wb - 5)
    for a in range(1, 8):                                            # room for the stair
        for b in range(Wb - 8, Wb - 1):
            for y in range(S, S + 13):
                s_ = w.get(a, y, b)
                if s_ and a > 1 and b < Wb - 1 and not (y == S + 8):
                    w.c.b.pop(w.p(a, y, b), None)
    stairwell(c, p[0], p[2], G, G + 9)
    if tower:                                                        # an airfield's: the watch room over the roof
        watch(c, (x0 + x1) // 2, (z0 + z1) // 2, G + 27)
    # its yard: lamps, a banner each side of the arch
    for a in (-2, La + 2):
        for s in (-7, 7):
            q = w.p(a, 0, m + s)
            if c.ok(q[0], S, q[2]) and c.get(q[0], S, q[2]) is None:
                c.set(q[0], S, q[2], 'stone_brick_wall[up=true]'); c.set(q[0], S + 1, q[2], 'stone_brick_wall[up=true]'); c.set(q[0], S + 2, q[2], 'lantern[hanging=false]')


def watch(c, cx, cz, y):
    """A control tower's room: a white shaft out of the roof, glass all round, a rail, a mast."""
    for yy in range(y - 9, y + 5):
        for x, z in frame(cx - 3, cz - 3, cx + 3, cz + 3):
            c.set(x, yy, z, 'smooth_quartz' if (abs(x - cx) == 3 and abs(z - cz) == 3) or yy % 5 == 0 else 'white_concrete')
        c.cut(cx - 2, yy, cz - 2, cx + 2, yy, cz + 2)
        c.set(cx - 2, yy, cz, 'ladder[facing=east]')
    c.fill(cx - 5, y + 5, cz - 5, cx + 5, y + 5, cz + 5, 'smooth_quartz'); c.cut(cx - 2, y + 5, cz, cx - 2, y + 5, cz); c.set(cx - 2, y + 5, cz, 'ladder[facing=east]')
    for yy in range(y + 6, y + 10):
        for x, z in frame(cx - 4, cz - 4, cx + 4, cz + 4):
            c.set(x, yy, z, 'smooth_quartz' if abs(x - cx) == 4 and abs(z - cz) == 4 or yy == y + 6 else 'light_blue_stained_glass')
    c.fill(cx - 5, y + 10, cz - 5, cx + 5, y + 10, cz + 5, 'gray_concrete'); c.fill(cx - 3, y + 11, cz - 3, cx + 3, y + 11, cz + 3, 'smooth_stone_slab[type=bottom]')
    c.fill(cx, y + 11, cz, cx, y + 15, cz, 'iron_bars'); c.set(cx, y + 16, cz, 'redstone_block' if False else 'lightning_rod[facing=up]')
    for x in range(cx - 3, cx + 4, 2):
        c.put(x, y + 6, cz - 3, 'lectern[facing=south]' if x % 4 == 0 else 'smooth_quartz_slab[type=top]')
    c.put(cx + 3, y + 6, cz + 2, 'cartography_table'); c.set(cx, y + 9, cz, 'sea_lantern')
    for x, z in frame(cx - 5, cz - 5, cx + 5, cz + 5):
        c.put(x, y + 6, z, 'iron_bars')


def foundry(c, x0, z0, x1, z1, axis):
    """By an avenue: the gun foundry. One high hall, a gallery round it, the crane, two barrels on their trestles."""
    c.begin(x0 - 2, z0 - 2, x1 + 2, z1 + 2)
    shell(c, x0, z0, x1, z1, 1, 16, 8)
    w = Way(c, x0, z0, axis)
    La, Wb = (x1 - x0, z1 - z0) if axis == 'x' else (z1 - z0, x1 - x0)
    m, r = Wb // 2, c.r
    for a in (0, La):                                                # great doors at both ends
        w.cut(a, S, m - 3, a, S + 7, m + 3); w.cut(a + (1 if a == 0 else -1), S, m - 3, a + (1 if a == 0 else -1), S + 7, m + 3); w.cut(a + (-1 if a == 0 else 1), S, m - 3, a + (-1 if a == 0 else 1), S + 7, m + 3)
        for b in (-4, 4):
            w.fill(a, S, m + b, a, S + 8, m + b, 'smooth_stone')
        w.fill(a, S + 8, m - 4, a, S + 8, m + 4, 'smooth_stone')
        for b in range(-3, 4):
            w.set(a, G, m + b, 'stone_bricks'); w.set(a, S + 7, m + b, 'dark_oak_trapdoor[facing=%s,half=top,open=true]' % w.f('a+' if a else 'a-'))
    for a in range(2, La - 1):
        for b in range(2, Wb - 1):
            w.set(a, G, b, 'polished_andesite' if a % 6 == 0 or b in (m - 4, m + 4) else 'smooth_stone')
    for b in (2, 3, 4, Wb - 4, Wb - 3, Wb - 2):                      # the galleries
        for a in range(2, La - 1):
            w.set(a, S + 7, b, 'spruce_planks')
            if b in (4, Wb - 4):
                w.set(a, S + 8, b, 'dark_oak_fence')
                if a % 6 == 2:
                    w.fill(a, S, b, a, S + 6, b, 'dark_oak_log[axis=y]')
    for a in range(5, La - 4, 6):                                    # the crane's runway and trusses
        w.fill(a, S + 14, 2, a, S + 14, Wb - 2, 'dark_oak_log[axis=%s]' % w.ax('b'))
        w.set(a, S + 13, m, 'chain[axis=y]'); w.set(a, S + 12, m, 'lantern[hanging=true]')
    for b in (6, Wb - 6):
        w.fill(2, S + 12, b, La - 2, S + 12, b, 'iron_block' if False else 'polished_deepslate')
    cr = La // 2 + 3
    w.fill(cr, S + 13, 6, cr, S + 13, Wb - 6, 'waxed_copper_block'); w.fill(cr, S + 6, m - 4 if False else m - 5, cr, S + 12, m - 5, 'chain[axis=y]'); w.set(cr, S + 5, m - 5, 'iron_block')
    cannon(w, 5, S, m - 5, 10) if Wb > 19 else cannon(w, 5, S, m, 10)
    if Wb > 19:
        cannon(w, La - 15, S, m + 5, 10)
    # the hearths on one side, under a hood; the lathes on the other
    for a in range(4, 11, 3):
        w.set(a, S, Wb - 2, 'blast_furnace[facing=%s,lit=true]' % w.f('b-')); w.set(a + 1, S, Wb - 2, 'lava_cauldron'); w.set(a, S + 1, Wb - 2, 'bricks'); w.set(a + 1, S + 2, Wb - 2, 'bricks')
    bench(w, 13, S, Wb - 2, r, 7); bench(w, 4, S, 2, r, 6)
    for i, a in enumerate(range(La - 13, La - 4, 4)):                # cannonballs piled in fours
        for u in range(3):
            for v in range(3):
                w.put(a + u, S, 2 + v if False else 2 + v % 2, 'polished_deepslate')
        w.put(a + 1, S + 1, 2, 'polished_deepslate')
    for a in range(4, La - 4, 5):
        w.keep('armoury' if a % 2 else 'store', a, S + 8, 2, 'b+'); crates(w, a + 2, S + 8, 2, r); w.put(a, S + 8, Wb - 2, 'fletching_table' if a % 2 else 'smithing_table'); w.keep('armoury', a + 1, S + 8, Wb - 2, 'b-')
    for a in (2, 3, La - 3, La - 2):                                   # the galleries joined over the doors
        for b in range(5, Wb - 4):
            w.set(a, S + 7, b, 'spruce_planks')
            if a in (3, La - 3):
                w.set(a, S + 8, b, 'dark_oak_fence')
        for b in (4, Wb - 4):
            w.c.b.pop(w.p(a, S + 8, b), None)
    for b in range(5, 9 + 5):                                          # a straight flight up to them, along the end wall
        pass
    e = La - 5
    for k in range(8):                                                  # eight steps by the long wall
        for b in (5, 6):
            a = e - 8 + k
            w.c.b.pop(w.p(a, S + 8, 4), None) if False else None
            for y in range(S, S + 12):
                if w.get(a, y, b) and y != S + 12 and not (y >= S + 11):
                    w.c.b.pop(w.p(a, y, b), None)
            w.set(a, S + k, b, 'stone_brick_stairs[facing=%s,half=bottom]' % w.f('a+'))
            if k:
                w.fill(a, S, b, a, S + k - 1, b, 'stone_bricks')
    for a in (e, e + 1):                                                # its landing on the end gallery
        for b in (5, 6):
            w.set(a, S + 7, b, 'spruce_planks'); w.c.b.pop(w.p(a, S + 8, b), None)
    w.c.b.pop(w.p(La - 3, S + 8, 5), None); w.c.b.pop(w.p(La - 3, S + 8, 6), None)


# ================================================================================================ the farm's
def barn(c, x0, z0, x1, z1, axis, *old):
    """A tithe barn: stone to a man's height, boards above, a roof to the eaves; nave and aisles of oak, hay to the collar."""
    c.begin(*old)                                    # all the ground of the barn that stood here: its gables hung in the air
    w = Way(c, x0, z0, axis)
    La, Wb = (x1 - x0, z1 - z0) if axis == 'x' else (z1 - z0, x1 - x0)
    m, r, H = Wb // 2, c.r, 8
    for a in range(0, La + 1):
        for b in range(0, Wb + 1):
            edge = a in (0, La) or b in (0, Wb)
            w.set(a, G, b, 'coarse_dirt' if (a * 3 + b * 5) % 7 < 3 else 'packed_mud' if not edge else 'cobblestone')
            if edge:
                post = (a % 6 == 0 and b in (0, Wb)) or (b % 6 == 0 and a in (0, La)) or (a in (0, La) and b in (0, Wb))
                for y in range(S, S + H):
                    w.set(a, y, b, ('cobblestone', 'stone_bricks', 'mossy_cobblestone')[r.randrange(3)] if y < S + 3 else 'dark_oak_log[axis=y]' if post else 'spruce_planks')
    slope = 1.0
    for b in range(-2, Wb + 3):                                       # the roof, half as high again as the walls
        d = min(b, Wb - b)
        y = S + H - 2 + int((d + 2) * slope)
        for a in range(-1, La + 2):
            left = b < m
            s = 'dark_oak_planks' if b == m and Wb % 2 == 0 else 'dark_oak_stairs[facing=%s,half=bottom]' % w.f('b+' if b <= m and b != Wb - m or b < m else 'b-')
            if b == m:
                s = 'dark_oak_slab[type=bottom]'
            w.set(a, y, b, s)
            if d >= 0 and a in (0, La):
                for yy in range(S + H, y):
                    w.set(a, yy, b, 'dark_oak_log[axis=y]' if b % 6 == 0 else 'spruce_planks')
            if d >= 0 and 0 < a < La and w.get(a, y - 1, b) is None:
                w.set(a, y - 1, b, 'spruce_slab[type=top]')
    for a in (0, La):                                                  # doors for a hay wain, a hatch and a hoist over them
        w.cut(a, S, m - 2, a, S + 5, m + 2)
        for b in (-3, 3):
            w.fill(a, S, m + b, a, S + 6, m + b, 'dark_oak_log[axis=y]')
        w.fill(a, S + 6, m - 3, a, S + 6, m + 3, 'dark_oak_log[axis=%s]' % w.ax('b'))
        o = -1 if a == 0 else 1
        for b in (-3, 3):
            for y in range(S, S + 5):
                w.set(a + o, y, m + b + (-1 if b < 0 else 1), 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % w.f('a-' if a == 0 else 'a+'))
        w.cut(a, S + 9, m - 1, a, S + 11, m + 1); w.fill(a + o, S + 13, m, a + o * 2, S + 13, m, 'dark_oak_log[axis=%s]' % w.ax('a')); w.set(a + o * 2, S + 12, m, 'chain[axis=y]'); w.set(a + o * 2, S + 11, m, 'hay_block[axis=y]')
        w.set(a + o, S + 5, m - 4, 'lantern[hanging=false]') if False else None
    for a in range(6, La - 2, 6):                                      # posts and braces, a lantern in each bay
        for b in (m - 6, m + 6):
            if 1 < b < Wb - 1:
                w.fill(a, S, b, a, S + H - 4 + min(b, Wb - b), b, 'dark_oak_log[axis=y]')
        w.fill(a, S + 9, m - 6, a, S + 9, m + 6, 'dark_oak_log[axis=%s]' % w.ax('b')); w.set(a, S + 8, m, 'lantern[hanging=true]')
        for b in (2, Wb - 2):
            if w.get(a, S + 4, b) is None:
                w.set(a, S + 5, b, 'lantern[hanging=true]') if w.get(a, S + 6, b) else None
    for a in range(1, La):                                             # the lofts over the aisles, full of hay
        for b in list(range(1, m - 6)) + list(range(m + 7, Wb)):
            w.set(a, S + 5, b, 'spruce_planks')
        for b, bb in ((m - 6, 1), (m + 6, -1)):
            if w.get(a, S + 6, b) is None and a % 6:
                w.set(a, S + 5, b, 'spruce_planks'); w.set(a, S + 6, b, 'spruce_fence') if a % 3 else None
        for b in list(range(2, m - 7)) + list(range(m + 8, Wb - 1)):
            n = math.sin(a * .5 + b) + math.sin(b * .9)
            if n > .1:
                w.put(a, S + 6, b, 'hay_block[axis=y]'); w.put(a, S + 7, b, 'hay_block[axis=x]') if n > 1.0 and min(b, Wb - b) > 3 else None
    for i, a in enumerate(range(1, La - 4, 6)):                         # below: stalls on one side, stores on the other
        for b in range(1, m - 6):
            w.put(a + 5, S, b, 'spruce_fence'); w.put(a + 5, S + 1, b, 'spruce_fence') if b < 3 else None
        for k in range(1, 5):
            w.put(a + k, S, m - 7, 'spruce_fence' if k not in (2, 3) else 'spruce_fence_gate[facing=%s,open=false,in_wall=false,powered=false]' % w.f('b+'))
        w.put(a + 1, S, 1, 'hay_block[axis=y]'); w.put(a + 3, S, 1, 'water_cauldron[level=3]')
        for k in range(0, 5):
            b = Wb - 1 - (k % 2)
            q = r.random()
            w.put(a + k, S, b, 'barrel[facing=up,open=false]' if q < .4 else 'composter' if q < .5 else 'hay_block[axis=x]' if q < .8 else 'dried_kelp_block')
        w.keep('kitchen', a + 2, S, Wb - 4, 'b-', 'barrel')
    # a wain in the nave
    q = La // 2 - 3
    w.fill(q, S + 1, m - 1, q + 5, S + 1, m + 1, 'spruce_slab[type=bottom]'); w.fill(q + 1, S + 1, m - 1, q + 4, S + 2, m + 1, 'hay_block[axis=y]')
    for a in (q + 1, q + 4):
        for b in (-2, 2):
            w.set(a, S, m + b, 'dark_oak_trapdoor[facing=%s,half=bottom,open=true]' % w.f('b-' if b < 0 else 'b+'))
    p = w.p(3, 0, m + 7)                                               # the ladder to the loft
    for y in range(S, S + 6):
        w.set(5, y, m + 7, 'ladder[facing=%s]' % w.f('b-')); w.set(5, y, m + 8, 'spruce_planks') if y < S + 5 else None
        w.cut(5, y, m + 6, 5, y, m + 6) if y < S + 5 else None
    # its yard: carts' ruts, a trough
    for a in range(3, La - 2, 9):
        w.put(a, S, -1, 'hay_block[axis=y]') if r.random() < .6 else w.put(a, S, -1, 'composter')


def stables(c, x0, z0, x1, z1, open_):
    """The horse's yard: ranges on three sides, a ring of sand between them, the smithy by the gate; open to the road."""
    c.begin(x0, z0, x1, z1)
    h = T.Homes(c, 5)
    keep = c.stones, c.base, c.roofs, c.log, c.plank, c.wood, c.pane, c.fence, c.stair, c.trim
    c.stones, c.base = ('stone_bricks', 'cobblestone', 'andesite', 'stone_bricks'), ('cobblestone', 'stone_bricks', 'mossy_cobblestone')
    c.roofs, c.log, c.plank, c.wood, c.trim = 'dark_oak', 'dark_oak_log', 'spruce_planks', 'spruce', 'polished_andesite'
    d = 10
    back = x0 if open_ == 'east' else x1 - d
    F.hall(c, x0 + 1, z0 + 1, x1 - 1, z0 + d, 2, 'x', [], 'white_terracotta', light=5, bay=5)
    F.hall(c, x0 + 1, z1 - d, x1 - 1, z1 - 1, 2, 'x', [], 'white_terracotta', light=5, bay=5)
    F.hall(c, back + (1 if open_ == 'east' else 0), z0 + d + 1, back + d - (0 if open_ == 'east' else 1), z1 - d - 1, 1, 'z', [], 'white_terracotta', light=5, bay=5)
    c.stones, c.base, c.roofs, c.log, c.plank, c.wood, c.pane, c.fence, c.stair, c.trim = keep
    for zf, zi, s in ((z0 + d, z0 + 1, -1), (z1 - d, z1 - 1, 1)):     # stalls open on the yard, half doors
        for k, x in enumerate(range(x0 + 4, x1 - 5, 5)):
            for u in (0, 1, 2):
                c.cut(x + u, S, zf, x + u, S + 2, zf); c.set(x + u, S, zf, 'spruce_fence_gate[facing=south,open=%s,in_wall=false,powered=false]' % ('true' if (k + u) % 3 == 0 else 'false') if u == 1 else 'spruce_fence')
                c.set(x + u, G, zf, 'cobblestone')
            for zz in range(min(zf - s * -1, zi + s * -1), max(zf - s * -1, zi + s * -1) + 1):
                if c.get(x + 3, S, zz) is None and zz != zi:
                    c.set(x + 3, S, zz, 'spruce_fence'); c.set(x + 3, S + 1, zz, 'spruce_fence') if zz % 2 else None
            c.put(x, S, zi - s, 'hay_block[axis=y]'); c.put(x + 2, S, zi - s, 'water_cauldron[level=3]'); c.put(x + 1, S, zi - s * 2, 'hay_block[axis=x]') if k % 2 else None
        for x in range(x0 + 6, x1 - 5, 4):                             # the troopers over them
            z = zi - s * 2
            if c.get(x, S + 5, z) is None and c.get(x, S + 5, z - 1) is None:
                c.bed(x, S + 5, z, ('red', 'blue')[x % 2], 'north'); c.keep('home', x + 1, S + 5, zi - s, 'north' if s > 0 else 'south')
        ex, px, f = (x1 - 2, x1 - 1, 'west') if open_ == 'east' else (x0 + 2, x0 + 1, 'east')     # a door and a ladder at the gate's end
        for y in range(S, G + 6):
            c.set(ex, y, zi - s, f'ladder[facing={f}]')
        for u in (0, 1):
            x = ex + (u if f == 'east' else -u)
            c.cut(x, S, zf, x, S + 1, zf); c.ground(x, zf, 'cobblestone')
            for z in range(min(zf, zi - s), max(zf, zi - s) + 1):
                for y in (S, S + 1):
                    if (c.get(x, y, z) or '').split('[')[0] in ('spruce_fence', 'hay_block', 'water_cauldron', 'barrel', 'lantern'):
                        c.b.pop((x, y, z), None)
        for u in range(-1, 2):
            for v in range(0, 3):
                q = (ex + u, S + 5, zi - s - s * v)
                if 'bed' in (c.get(*q) or ''):
                    c.b.pop(q, None)
    cx, cz = (x0 + x1) // 2 + (4 if open_ == 'east' else -4), (z0 + z1) // 2
    for x in range(x0 + 1, x1):
        for z in range(z0 + d + 1, z1 - d):
            q = math.hypot((x - cx) / 1.35, z - cz)
            if c.get(x, S, z) is None and (x > back + d if open_ == 'east' else x < back):
                c.ground(x, z, 'sand' if q < 5.6 else 'gravel' if q < 6.4 else c.r.choice(('coarse_dirt', 'gravel', 'packed_mud')))
                if 5.6 <= q < 6.4 and abs(x - cx) > 1:
                    c.set(x, S, z, 'spruce_fence')
    for z in range(z0 + d + 3, z1 - d - 2, 4):                          # the saddlers', the smithy
        a = back + 2 if open_ == 'east' else back + d - 2
        c.put(a, S, z, ('loom[facing=south]', 'smithing_table', 'anvil[facing=north]', 'grindstone[face=floor,facing=south]', 'blast_furnace[facing=south,lit=false]')[z % 5]); c.keep('store', a, S, z + 1, 'east' if open_ == 'east' else 'west')
    fx = back + d if open_ == 'east' else back
    for z in (cz - 1, cz, cz + 1):
        c.cut(fx, S, z, fx, S + 2, z); c.ground(fx, z, 'cobblestone')
    gx = x1 if open_ == 'east' else x0
    for z in (cz - 4, cz + 4):                                          # the gate to the road
        c.fill(gx, S, z, gx, S + 5, z, 'stone_bricks'); c.set(gx, S + 6, z, 'lantern[hanging=false]')
    for z in range(z0 + d + 1, z1 - d):
        if abs(z - cz) > 4:
            c.set(gx, S, z, 'cobblestone_wall[up=true]')
    c.fill(gx, S + 5, cz - 3, gx, S + 5, cz + 3, 'dark_oak_log[axis=z]')


# ================================================================================================ the machines
def hangar(c, x0, z0, x1, z1, face):
    """A tank shed: what stands on its floor stays (y up to 68), the box over it goes; a vault of ribs and copper, a great
    window over the doors, a gallery with the spares, hoists over the bays."""
    c.hold.append((x0 + 1, 60, z0 + 1, x1 - 1, 68, z1 - 1))
    c.rects.append((x0 - 2, z0 - 2, x1 + 2, z1 + 2))
    along = 'x' if face in ('north', 'south') else 'z'
    w = Way(c, x0, z0, along)
    La, Wb = (x1 - x0, z1 - z0) if along == 'x' else (z1 - z0, x1 - x0)
    front = {'south': Wb, 'north': 0, 'east': Wb, 'west': 0}[face]
    back = Wb - front
    o = 1 if front else -1
    m = La / 2
    for a in range(-1, La + 2):
        for b in range(-1, Wb + 2):
            w.set(a, G, b, 'smooth_stone' if min(a, La - a, b, Wb - b) >= 0 else 'stone_bricks')
    prof = lambda a: S + 6 + int(round(math.sqrt(max(0, 1 - ((a - m) / (m + 1.2)) ** 2)) * 8))
    for b in range(-1, Wb + 2):
        rib = (b % 4 == 0)
        for a in range(0, La + 1):
            y = prof(a)
            lo = min(prof(max(0, a - 1)), prof(min(La, a + 1)), y)
            for yy in range(lo, y + 1):
                w.set(a, yy, b, 'polished_deepslate' if rib else 'waxed_weathered_cut_copper' if abs(a - m) > 3 else 'light_blue_stained_glass' if b % 4 != 2 or True else 'glass')
            if rib and 0 < a < La:
                w.set(a, y - 1 if y - 1 > S + 5 else y, b, 'polished_deepslate_slab[type=top]')
        for a in (0, La):                                               # the side walls, piers under the ribs
            if 0 <= b <= Wb:
                for y in range(S, prof(a)):
                    w.set(a, y, b, 'polished_deepslate' if rib else 'bricks' if y > S + 1 and y != S + 4 and y != S + 3 else 'glass' if y in (S + 3, S + 4) else 'stone_bricks')
                if rib:
                    w.fill(-1 if a == 0 else La + 1, S, b, -1 if a == 0 else La + 1, S + 5, b, 'stone_bricks'); w.set(-1 if a == 0 else La + 1, S + 6, b, 'stone_brick_slab[type=bottom]')
    for a in range(0, La + 1):
        for y in range(S, prof(a)):                                     # the back wall; over the doors glass between bars
            w.set(a, y, back, 'polished_deepslate' if a % 6 == 0 else 'bricks' if y > S + 1 else 'stone_bricks')
            if y > S + 6:
                w.set(a, y, front, 'iron_bars' if a % 4 == 0 and False else 'waxed_weathered_cut_copper' if a % 6 == 0 or y == S + 7 else 'glass')
        w.set(a, S + 6, front, 'polished_deepslate'); w.set(a, S + 6, front + o, 'yellow_concrete' if (a // 2) % 2 else 'black_concrete')
    for a in range(1, La):                                              # the gallery at the back
        for k in range(1, 4):
            w.set(a, S + 5, back + o * k, 'spruce_planks' if k < 3 else 'polished_andesite')
        w.set(a, S + 6, back + o * 3, 'iron_bars')
        if a % 3 == 1:
            crates(w, a, S + 6, back + o, c.r)
        elif a % 6 == 2:
            w.keep('armoury', a, S + 6, back + o, 'b+' if o > 0 else 'b-')
    for y in range(S, S + 6):                                            # up to it
        q = w.p(1, y, back + o * 4)
        c.b[q] = ('ladder[facing=%s]' % w.f('a+'), None)
    c.b.pop(w.p(1, S + 6, back + o * 3), None)
    for a in (int(m) - 8, int(m), int(m) + 8):                           # a hoist over each bay, a lamp by it
        for b in (Wb // 2,):
            t = prof(a) - 1
            w.fill(a, S + 7, b, a, t, b, 'chain[axis=y]'); w.set(a, S + 6, b, 'iron_block' if False else 'waxed_copper_block'); w.set(a + 2, prof(a + 2) - 1, b, 'chain[axis=y]'); w.set(a + 2, prof(a + 2) - 2, b, 'lantern[hanging=true]')
            w.set(a - 2, prof(a - 2) - 1, b, 'chain[axis=y]'); w.set(a - 2, prof(a - 2) - 2, b, 'lantern[hanging=true]')
    for a in (-2, La + 2):
        q = w.p(a, 0, front)
    # what the pulled down walls held up: the doors' lintel is clear for a turret (six over the floor)


def canopy(c, x0, z0, x1, z1):
    """Over the parked aircraft: a roof on posts, high, open on all four sides."""
    top = S + 11
    c.rects_air = getattr(c, 'rects_air', []) + [(x0, S + 8, z0, x1, S + 14, z1)]
    for x in range(x0, x1 + 1):
        u = abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2)
        y = top + int((1 - u * u) * 3)
        for z in range(z0, z1 + 1):
            c.set(x, y, z, 'polished_deepslate' if z in (z0, z1) or (z - z0) % 6 == 0 else 'waxed_weathered_cut_copper' if (x - x0) % 7 else 'light_blue_stained_glass')
        if x in (x0, x1):
            for z in range(z0, z1 + 1):
                c.set(x, y - 1, z, 'polished_deepslate')
    for x in (x0, x1):
        for z in (z0, z1):
            for a in (0, 1):
                xx = x + (a if x == x0 else -a)
                for y in range(S, top):
                    if a == 0 or y > top - 3:
                        c.set(xx, y, z, 'polished_deepslate' if a == 0 else 'polished_deepslate_wall[up=true]')
            c.set(x, S, z, 'yellow_concrete'); c.set(x, S + 1, z, 'black_concrete'); c.set(x, S + 2, z, 'yellow_concrete')
    for z in (z0 + 4, z1 - 4):
        for x in ((x0 + x1) // 2 - 5, (x0 + x1) // 2 + 5):
            u = abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2)
            c.set(x, top + int((1 - u * u) * 3) - 1, z, 'sea_lantern')


# ================================================================================================ the rooms that stay
def furnish(c, x0, z0, x1, z1, kind, posts, y0=S, y1=126):
    """Whatever floors there are inside: along their walls what the room is for, a table in the open, nothing on a way.
    Reads the capital as it stands; sets only into empty air."""
    air = lambda x, y, z: c.cur(x, y, z).split('[')[0] in ('air', 'cave_air', 'light')
    hard = lambda x, y, z: not any(k in c.cur(x, y, z) for k in ('air', 'light', 'torch', 'lantern', 'ladder', 'door', 'carpet', 'button', 'lever', 'sign', 'banner', 'chain', 'bars', 'fence', 'pane', 'stairs', 'slab', 'wall[', 'water', 'plate', 'rod', 'candle', '_bed', 'chest', 'barrel'))
    r, n = c.r, 0
    for y in range(y0, y1):
        floor = {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) if air(x, y, z) and air(x, y + 1, z) and hard(x, y - 1, z) and any(hard(x, y + k, z) for k in range(2, 22) if y + k < 140)}
        if len(floor) < 24:
            continue
        busy = set()
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if any(k in c.cur(x, y + d, z) for k in ('ladder', 'door', 'stairs', 'lever', 'dispenser', 'chest', 'gate') for d in (0, 1)) or (x, y, z) in posts or (x, y + 1, z) in posts:
                    busy |= {(x + a, z + b) for a in range(-2, 3) for b in range(-2, 3)}
        wall = [(x, z) for x, z in floor if (x, z) not in busy and sum(hard(x + a, y, z + b) and hard(x + a, y + 1, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 1
                and all((x + a, z + b) in floor or hard(x + a, y, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1))]
        r.shuffle(wall)
        put = 0
        for x, z in wall:
            if put >= len(floor) // 9 + 3 or not air(x, y, z):
                continue
            d = next(w for w, (a, b) in VEC.items() if hard(x + a, y, z + b))   # the wall behind; it faces away from it
            face = OPP[d]
            q = r.random()
            if kind == 'guard' and q < .4:
                dx, dz = VEC[face]
                if (x + dx, z + dz) in floor and (x + dx, z + dz) not in busy and air(x + dx, y, z + dz):
                    c.set(x, y, z, f'red_bed[facing={d},part=head]', {'id': 'minecraft:bed'}); c.set(x + dx, y, z + dz, f'red_bed[facing={d},part=foot]', {'id': 'minecraft:bed'}); put += 2
                continue
            if q < .55:
                c.set(x, y, z, 'barrel[facing=up,open=false]')
                if r.random() < .4 and air(x, y + 1, z):
                    c.set(x, y + 1, z, 'lantern[hanging=false]' if r.random() < .4 else 'barrel[facing=up,open=false]')
            elif q < .68:
                c.set(x, y, z, 'dark_oak_slab[type=top]'); c.set(x, y + 1, z, 'iron_bars'); 
            elif q < .8 and kind != 'hall':
                c.set(x, y, z, 'stripped_spruce_log[axis=x]'); c.set(x, y + 1, z, 'lightning_rod[facing=up]')
            elif q < .9:
                c.set(x, y, z, r.choice(('smithing_table', 'fletching_table', 'crafting_table', f'grindstone[face=floor,facing={face}]', 'cartography_table')))
            else:
                c.set(x, y, z, 'bookshelf'); c.set(x, y + 1, z, 'bookshelf')
            put += 1
        # a table with benches where there is most room
        best = None
        for x, z in floor:
            if (x, z) in busy or (x * 3 + z * 7) % 5:
                continue
            if all((x + a, z + b) in floor and (x + a, z + b) not in busy and air(x + a, y, z + b) for a in range(-3, 4) for b in range(-3, 4)):
                k = abs(x - (x0 + x1) / 2) + abs(z - (z0 + z1) / 2)
                best = min(best, (k, x, z)) if best else (k, x, z)
        if best:
            _, x, z = best
            c.fill(x - 1, y, z, x + 1, y, z, 'dark_oak_slab[type=top]'); c.set(x, y + 1, z, 'lantern[hanging=false]')
            for a in (-1, 1):
                c.set(x + a, y, z - 1, 'dark_oak_stairs[facing=north,half=bottom]'); c.set(x + a, y, z + 1, 'dark_oak_stairs[facing=south,half=bottom]')
        n += put
    return n


def dress(c, x0, z0, x1, z1, y0, y1, bay=6):
    """The forts' great halls were bare from the ground to the eaves: tall windows between buttresses, a string course."""
    for way, cells in P.sides(x0, z0, x1, z1, 'nsew'):
        dx, dz = VEC[way]
        n = len(cells); m = n // 2
        for i, (x, z) in enumerate(cells):
            d = abs(i - m) % bay
            e = min(d, bay - d)
            solid = lambda y: c.cur(x, y, z).split('[')[0] in ('stone_bricks', 'cracked_stone_bricks', 'polished_deepslate')
            clear = lambda y: c.cur(x + dx, y, z + dz).split('[')[0] in ('air', 'cave_air', 'light', 'wall_torch')
            if e == bay // 2 and 1 < i < n - 2:
                for y in range(y0, y1):
                    if solid(y) and clear(y):
                        c.set(x + dx, y, z + dz, 'polished_andesite' if y < y1 - 1 else 'stone_brick_stairs[facing=%s,half=bottom]' % OPP[way])
            elif e <= 1 and 2 < i < n - 3:
                for lo, hi in ((y0 + 2, y0 + 6), (y0 + 9, y0 + 14)):
                    if hi >= y1 - 1 or not all(solid(y) and clear(y) for y in range(lo - 1, hi + 2)):
                        continue
                    for y in range(lo, hi + 1):
                        if y == hi and e:
                            continue
                        c.set(x, y, z, 'glass_pane' if c.cur(x - dx, y, z - dz).split('[')[0] in ('air', 'cave_air', 'light') else 'glass_pane')
                        if c.cur(x - dx, y, z - dz).split('[')[0] in ('stone_bricks', 'polished_deepslate') and c.cur(x - 2 * dx, y, z - 2 * dz).split('[')[0] in ('air', 'cave_air', 'light', 'wall_torch', 'torch'):
                            c.set(x - dx, y, z - dz, 'air')
                    if e == 0:
                        c.set(x + dx, hi + 1, z + dz, 'stone_brick_stairs[facing=%s,half=top]' % OPP[way])
                    c.set(x + dx, lo - 1, z + dz, 'stone_brick_slab[type=top]')


def roofed(c, x0, z0, x1, z1, y0, y1):
    """The walls of the hall under the green roof in this square: its eaves, two in."""
    ids = [i for i, n in enumerate(c.short) if n.startswith('dark_prismarine')]
    m = np.isin(np.asarray(c.cap[x0 + 640:x1 + 641, y0 - 48:y1 - 47, z0 + 640:z1 + 641]), ids).any(axis=1)
    m &= np.convolve(m.sum(1) > 12, [1], 'same')[:, None].astype(bool) & (m.sum(0) > 12)[None, :]
    q = np.argwhere(m)
    a, b = q.min(0), q.max(0)
    x0, z0, x1, z1 = x0 + int(a[0]), z0 + int(a[1]), x0 + int(b[0]), z0 + int(b[1])
    y = y0
    stone = lambda x, z: c.cur(x, y, z).split('[')[0] in ('stone_bricks', 'cracked_stone_bricks', 'polished_deepslate')
    y = min(y1, y0 + 6); mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    # from outside in, till the wall is met on all four sides
    while x0 < mx and not stone(x0, mz - 7): x0 += 1
    while x1 > mx and not stone(x1, mz - 7): x1 -= 1
    while z0 < mz and not stone(mx - 7, z0): z0 += 1
    while z1 > mz and not stone(mx - 7, z1): z1 -= 1
    return x0, z0, x1, z1


def belt(cap, names, garrison):
    c = Belt(cap, names)
    posts = {(e['x'], e['y'], e['z']) for e in garrison}
    for s in (-1, 1):
        for t in (-1, 1):
            a, b = sorted((s * 429, s * 401)); d, e = sorted((t * 377, t * 355))
            arsenal(c, a, d, b, e, 'x', tower=(s, t) == (1, -1))
            a, b = sorted((s * 380, s * 352)); d, e = sorted((t * 427, t * 405))
            arsenal(c, a, d, b, e, 'z')
            a, b = sorted((s * 143, s * 115)); d, e = sorted((t * 427, t * 405))
            if (s, t) == (-1, -1):
                arsenal(c, a, d, b, e, 'x', tower=True)
            else:
                foundry(c, a, d, b, e, 'x')
            a, b = sorted((s * 431, s * 389)); d, e = sorted((t * 142, t * 106))
            stables(c, a, d, b, e, 'east' if s < 0 else 'west')
    for r in BARNS:
        barn(c, *r)
    for r in ((-417, -36, -393, -20, 'south'), (393, 20, 417, 36, 'north'), (20, -417, 36, -393, 'west'), (-36, 393, -20, 417, 'east')):
        hangar(c, *r)
    for x0, z0, x1, z1 in ((-170, -379, -120, -350), (354, -195, 385, -145)):   # the aprons, by their yellow edge
        m = np.isin(np.asarray(cap[x0 + 640:x1 + 641, 64 - 48, z0 + 640:z1 + 641]), [i for i, q in enumerate(c.short) if q.startswith('yellow_concrete')])
        q = np.argwhere(m & (m.sum(1) > 0)[:, None]); u, v = q.min(0), q.max(0)
        print('apron', x0 + u[0], z0 + u[1], x0 + v[0], z0 + v[1]); canopy(c, int(x0 + u[0]), int(z0 + u[1]), int(x0 + v[0]), int(z0 + v[1]))
    n = 0
    for s in (-1, 1):
        for t in (-1, 1):                                              # the corner fortresses
            a, b = sorted((s * 460, s * 414)); d, e = sorted((t * 462, t * 414))
            a, d, b, e = roofed(c, a, d, b, e, 92, 126)
            print('fortress hall', a, d, b, e); dress(c, a, d, b, e, 90, 108); n += furnish(c, a, d, b, e, 'guard', posts, 70)
        for r in ((s * 590, -20, s * 550, 20), (-20, s * 590, 20, s * 550)):    # the forts before the gates
            a, b, d, e = min(r[0], r[2]), min(r[1], r[3]), max(r[0], r[2]), max(r[1], r[3])
            a, b, d, e = roofed(c, a, b, d, e, 82, 106)
            print('fort hall', a, b, d, e); dress(c, a, b, d, e, 68, 88); n += furnish(c, a, b, d, e, 'guard', posts, 66)
        for q in (-405, -270, -135, 135, 270, 405):                     # the watch towers and the redoubts' cellars
            for x, z in ((s * 562, q), (q, s * 562)):
                n += furnish(c, x - 9, z - 9, x + 9, z + 9, 'guard', posts, 65)
        for q in (-360, -100, 100, 360):
            for x, z in ((s * 529, q), (q, s * 529)):
                n += furnish(c, x - 11, z - 11, x + 11, z + 11, 'ammo', posts, 65, 73)
    print('furniture', n)
    return c


BARNS = []

if __name__ == '__main__':
    to = sys.argv[1]
    cap, names, garrison = np.load(sys.argv[2], mmap_mode='r'), json.load(open(sys.argv[3])), json.load(open(sys.argv[4]))['entries']
    BARNS += [tuple(r) for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'barns.json')))]
    c = belt(cap, names, garrison)
    g = c.b
    print('blocks', int((g.a > 0).sum()), 'stock places', len(c.stock), 'rects', len(c.rects))
    np.savez_compressed(os.path.join(to, 'belt.npz'), a=g.a)
    json.dump({'names': g.names, 'stock': c.stock, 'lim': T.LIM, 'y0': T.Y0, 'rects': c.rects, 'hold': c.hold, 'be': [[list(p), v.get('id')] for p, v in g.n.items() if v.get('id')]}, open(os.path.join(to, 'belt.json'), 'w'))
