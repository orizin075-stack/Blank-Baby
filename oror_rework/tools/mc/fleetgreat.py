"""fleetgreat.py (r117, the user: "飛空要塞や戦艦や空母も　防衛で邪悪は移動略奪　バリアも"): the great ships and what flies from them. The kingdom's carrier (a long white deck over a ship's hull, its hangar open
along both sides, lifting wheels on brackets), the dark one's (two black hulls and a deck between them that runs out of a glowing mouth, a gate of spires astride it), the dark fortress that wanders (a rock torn out of
the ground with a citadel on it, crystals holding it), and the two little aircraft. Of the game's own blocks; no beasts, no bones, no clocks. python3 fleetgreat.py <out> [names]"""
import json, math, os, random, sys
from fleetgen import *  # noqa: F401,F403
import fleetgen as FG
from fleetgen import Hull, ball, marks, pod, strut
from fleetships import FACE, GOLD, WL, lan, log, needle, port, shard, slab, storey, trap, tube, turret
from grandkit import Mat

LIGHT = 'pearlescent_froglight[axis=y]'


def disc(g, x, y, z, r, f):
    c = math.ceil(r)
    for a in range(-c, c + 1):
        for b in range(-c, c + 1):
            q = math.hypot(a, b)
            if q <= r + .25:
                s = f(a, b, q)
                if s: g.set(x + a, y, z + b, s)


def lift(k, M, x, y, z, r, ring, arm, hub, s):
    """A lifting wheel in its ring."""
    g = k.g; R = r + 1.2; c = math.ceil(R) + 1
    for a in range(-c, c + 1):
        for b in range(-c, c + 1):
            q = math.hypot(a, b)
            if R - .45 <= q <= R + .75: g.set(x + a, y, z + b, ring); g.set(x + a, y + 1, z + b, hub if (abs(a) < 1 or abs(b) < 1) else ring)
    for a in range(-int(R), int(R) + 1): g.put(x + a, y - 1, z, arm); g.put(x, y - 1, z + a, arm)
    for v in (-1, 0): g.set(x, y + v, z, hub)
    M['wheels'].append(dict(at=[x + .5, y + 1.4, z + .5], r=r - .4, blades=4, axis='y', s=s))


def wing(g, s, x0, x1, back, front, y, thick, skin, edge, rib, low):
    """A wing from the hull (x0) to its tip (x1): back(t), front(t): its two edges along z; thick(t): how thick it is at its middle. White above, ribs every sixth, a coloured border, copper beneath."""
    for x in range(x0, x1 + 1):
        t = (x - x0) / (x1 - x0); a, b = back(t), front(t)
        for z in range(math.ceil(a), math.floor(b) + 1):
            u = (z - a) / max(1., b - a); h = max(1, round(thick(t) * (1 - abs(2 * u - 1) ** 2.4))); e = z - a < 1.5 or b - z < 1.5 or x == x1
            for v in range(0, h):
                yy = y(t) - h // 2 + v; g.set(s * x, round(yy), z, edge if e else rib if (x - x0) % 6 == 0 or v == 0 and h > 1 and z % 9 == 0 else low if v == 0 and h > 1 else skin)


def duct(k, M, x, y, z, r, s, wall, rim, spoke, hub, high=5):
    """A lifting wheel sunk in a wing: a deep ring, a gilded lip above and below, four spokes under the wheel, a light in its hub."""
    g = k.g; c = math.ceil(r) + 3
    for a in range(-c, c + 1):
        for b in range(-c, c + 1):
            q = math.hypot(a, b)
            if q < r + .4: [g.set(x + a, y + v, z + b, AIR) for v in range(-4, high + 2)]
            elif q < r + 1.7: [g.set(x + a, y + v, z + b, rim if v in (-2, high - 2) else wall) for v in range(-2, high - 1)]
            elif q < r + 2.7: g.set(x + a, y + high - 3, z + b, wall); g.set(x + a, y - 1, z + b, wall)
    for a in range(-int(r), int(r) + 1):
        for p, q in ((a, 0), (0, a)): g.set(x + p, y - 2, z + q, spoke)
    for v in (-3, -2, -1): [g.set(x + a, y + v, z + b, hub if v > -3 else LIGHT) for a in (-1, 0, 1) for b in (-1, 0, 1) if abs(a) + abs(b) < 2]
    M['wheels'].append(dict(at=[x + .5, y + 1.2, z + .5], r=r - .5, blades=6, axis='y', s=s))


# ---------------------------------------------------------------------------------------------------------------------- 王国の空母
def carrier(A):
    """(the user, of the first one: "あと空母見た目とサイズもっと工夫して") The kingdom's carrier, half as large again as any battleship and more: a long white ship with two flight decks one over the other - her aircraft leave from a lit
    arch in the bow over the lower, and come down on the upper, which sweeps out over her left side -, two swept wings with two great wheels sunk in each, an arcade of a hangar along both sides with a gallery before it, a stern with
    the king's balcony between two fins, and on the right her castle: a bridge glazed all round, towers with green slate, two raked funnels, a mast with its flags. Under the keel a glazed gondola and a long gilded fin."""
    k = A.H('skyship', 811); g = k.g; M = marks(); L = 128; HG, Y = 19, 29                    # the hangar's floor (the lower deck), the upper deck
    for n, v in dict(white='smooth_quartz', trimw='quartz_bricks', green='waxed_oxidized_cut_copper', steel='polished_andesite', belt='blue_concrete', cloth='white_concrete', run='polished_deepslate', plank='spruce_planks').items(): k.roles[n] = ([v], {})
    h = Hull(k, L, 14, 18, HG, 2.3, .40, .66, (.62, .50), (0, 0), .0, planks='#cloth', wale='#belt', under='#green', rail='#white', rib=0).shell(); half = lambda z: max(2, h.edge(max(0, min(L - 1, z)))) if 0 <= z < L else 2
    for z in range(2, L - 4):                                                    # her sides: frames of white stone, two rows of round windows, a gilded line
        for s in (-1, 1):
            for y in range(4, HG):
                e = h.edge(z, y)
                if e < 2: continue
                if z % 8 == 0 and y > 6: g.set(s * e, y, z, '#white'); g.set(s * (e + 1), y, z, '#trimw') if y > 9 else None
                elif y in (15, 11) and z % 8 in (3, 5): g.set(s * e, y, z, 'light_blue_stained_glass'); g.set(s * (e - 1), y, z, 'shroomlight') if e > 3 else None
                elif y == 13: g.set(s * e, y, z, GOLD if z % 8 else '#white')
    # --- the hangar: its floor, piers with round arches, a gallery before them on brackets, ribs over it, lamps, aircraft in it
    Zb = 104                                                                     # where the upper deck ends and the arch stands over the lower
    for z in range(3, Zb + 1):
        e = half(z); u = z % 8
        for x in range(-e, e + 1): g.set(x, HG, z, '#steel' if abs(x) >= e - 1 or x == 0 else '#plank')
        for s in (-1, 1):
            for y in range(HG + 1, Y):
                r = [0, 5, 7, 8, 8, 8, 7, 5][u]
                g.set(s * e, y, z, ('#trimw' if y < Y - 2 else '#white') if u == 0 else '#white' if y - HG > r else 'iron_bars' if y == HG + 1 else AIR)
            if u == 0: g.set(s * (e + 1), Y - 2, z, '#trimw'); g.set(s * (e + 1), Y - 3, z, Mat('white').up('west' if s > 0 else 'east')); g.set(s * (e - 1), Y - 3, z, lan('lantern', True)); g.set(s * (e - 1), Y - 2, z, '#white')
            if 14 < z < 98:                                                      # the gallery
                for q in (1, 2, 3): g.set(s * (e + q), HG, z, '#white' if q == 3 else '#plank')
                g.set(s * (e + 3), HG + 1, z, '#trimw' if u == 0 else 'iron_bars'); g.set(s * (e + 1), HG - 1, z, '#white') if u in (0, 1, 7) else None; g.set(s * (e + 2), HG - 1, z, '#white') if u == 0 else None
                if u == 0: g.set(s * (e + 3), HG + 2, z, lan('lantern'))
        if u == 0:
            for x in range(-e + 1, e): g.set(x, Y - 1, z, '#green')
    for z in (18, 34, 50, 66):                                                   # what stands in it
        for s in (-1, 1): parked(g, s * 6, HG + 1, z, ('white_wool', 'blue_wool', 'waxed_oxidized_copper'))
        for q in (0, 1, 2): g.set(q % 2, HG + 1, z + 5 + q, 'barrel[facing=up,open=false]')
    # --- the bow: the arch, the lower deck that runs out of it
    e = half(Zb)
    for x in range(-e, e + 1):
        for y in range(HG + 1, Y + 1):
            r = math.hypot(x, (y - HG - 1) * 1.15); g.set(x, y, Zb + 1, AIR if r < e - 2.6 and y < Y - 1 else GOLD if r < e - 1.5 and y < Y else '#white' if (x + y) % 7 else '#trimw')
    for z in range(Zb + 2, L + 7):
        w = max(3, min(half(min(z, L - 3)), 12)) if z < L - 6 else max(3, 9 - (z - L + 6) // 2)
        for x in range(-w, w + 1):
            ed = abs(x) == w or z == L + 6; g.set(x, HG, z, '#white' if ed else '#run' if abs(x) < 5 else '#plank'); g.set(x, HG - 1, z, '#belt' if ed else '#green') if ed or z > L - 8 or abs(x) % 4 == 0 else None
            if ed and z % 3 == 0: g.set(x, HG, z, LIGHT)
            if abs(x) == w and z < L - 2: g.set(x, HG + 1, z, 'iron_bars' if z % 6 else '#trimw')
        if z % 6 < 3: g.set(0, HG, z, 'white_concrete')
        for x in (-4, 4): g.set(x, HG, z, 'iron_block' if z % 5 == 0 else 'white_concrete')
    for z in range(Zb - 30, Zb + 2):
        for x in range(-4, 5): g.set(x, HG, z, 'white_concrete' if abs(x) == 4 or x == 0 and z % 6 < 3 else '#run')
    for i in range(0, 12):                                                       # under it the prow: a cutwater of copper with a gilded edge
        for v in range(0, 12 - i): g.set(0, HG - 2 - v, L - 2 + i - v // 3, GOLD if v == 11 - i or i == 11 else '#green')
    # --- the upper deck: planks, a runway of dark stone set aslant, lines, lifts, lights; her edge moulded in three steps
    def out(z):
        base = 19 if z > 10 else 15 + z * .4; t = (z - Zb + 16) / 22.
        r = base if t < 0 else base - (base - 7) * min(1, t) ** 1.7; l = r
        if 14 <= z <= 88: l += 8 * math.sin((z - 14) / 74. * math.pi) ** .75
        return int(round(r)), int(round(l))
    Z0, Z1 = -5, Zb + 6
    for z in range(Z0, Z1 + 1):
        r, l = out(max(0, z)); mid = lambda q: -2.5 - 7.5 * (1 - (q - Z0) / (Z1 - Z0)) + 6 * (q - Z0) / (Z1 - Z0); c = mid(z)
        for x in range(-l, r + 1):
            ed = x in (-l, r) or z in (Z0, Z1); q = x - c
            g.set(x, Y, z, '#white' if ed else 'white_concrete' if 5.5 <= abs(q) < 6.5 or abs(q) < .5 and z % 7 < 4 else '#run' if abs(q) < 5.5 else 'stripped_spruce_log[axis=z]' if x % 5 == 0 else '#plank')
            if ed or abs(x) > half(min(max(z, 0), L - 1)): g.set(x, Y - 1, z, '#belt' if ed else '#white' if z % 8 == 0 else '#green')
        for s, w in ((1, r), (-1, l)):
            if z % 6 == 0: g.set(s * w, Y, z, LIGHT)
            g.set(s * (w - 1), Y - 2, z, '#white'); b = half(min(max(z, 0), L - 1))
            if z % 8 == 0:                                                       # brackets, curved like a ship's knees
                for q in range(b + 1, w): g.set(s * q, max(HG + 3, Y - 2 - round((1 - (q - b) / max(1, w - b)) ** 1.6 * 7)), z, '#white')
            if z % 3 and Z0 + 3 < z < Z1 - 3: g.set(s * w, Y + 1, z, 'iron_bars') if not 56 <= z <= 96 or s < 0 else None
    for x0, z0 in ((9, 14), (9, 34), (5, 90)):                                   # the lifts
        for a in range(0, 8):
            for b in range(0, 11): g.set(x0 + a, Y, z0 + b, GOLD if a in (0, 7) or b in (0, 10) else 'smooth_stone' if (a + b) % 2 else 'polished_andesite')
    for i, z in enumerate((4, 8, 12, 16)):                                       # the wires that catch them
        for x in range(-13, 1): g.set(x, Y, z, 'iron_block' if x in (-13, 0) else 'polished_blackstone')
    for x, z in ((14, 48), (14, 54), (-21, 40), (-22, 50), (-21, 60)): parked(g, x, Y + 1, z, ('white_wool', 'blue_wool', 'waxed_oxidized_copper'))
    # --- her wings, a wheel of nine blocks and one of seven sunk in each, a fin at each tip
    for s in (-1, 1):
        wing(g, s, 13, 56, lambda t: 40 - 12 * t ** 1.3 + 12 * t * 0, lambda t: 88 - 36 * t ** .9, lambda t: 13 + 3 * t, lambda t: 5 - 3 * t, '#cloth', '#belt', '#white', '#green')
        duct(k, M, s * 28, 13, 60, 9.4, s, '#white', GOLD, '#green', 'waxed_cut_copper'); duct(k, M, s * 46, 14, 45, 6.6, -s, '#white', GOLD, '#green', 'waxed_cut_copper', 4)
        for v in range(-5, 12):
            a, b = 27 + max(0, v) * .5, 53 - max(0, v) * 1.5 - max(0, -v) * 2.4
            for z in range(math.ceil(a), math.floor(b) + 1): g.set(s * 57, 16 + v, z, '#belt' if z - a < 1.2 or b - z < 1.2 or v == 11 else GOLD if v == 4 else '#cloth')
        g.set(s * 57, 28, 33, lan('lantern')); pod(k, M, s, 34, 19, 8, 5., body='#white', cone=GOLD, arm='#green'); [pod(k, M, s, 78, 19, 8, 5., body='#white', cone=GOLD, arm='#green')]
        for z in (32, 48, 64, 80, 94): x = h.edge(z, 13); port(k, M, s * x, 9, z, s) if (x := h.edge(z, 9)) > 3 else None
    # --- the stern: the king's balcony, a wall of glass in three bays, two fins, four nozzles
    e = half(3)
    for x in range(-e, e + 1):
        for y in range(HG + 1, Y): g.set(x, y, 2, '#trimw' if abs(x) == e or x % 6 == 3 else '#white' if y in (HG + 1, Y - 1) else 'light_blue_stained_glass')
        for z in range(-3, 3): g.set(x, HG, z, '#white' if z == -3 or abs(x) == e else '#plank'); (g.set(x, HG + 1, z, '#trimw' if x % 4 == 0 else 'iron_bars') if z == -3 or abs(x) == e and z < 2 else None)
        for z in range(-2, 3): g.set(x, HG - 1, z, '#belt') if abs(x) < e - (2 - z) else None
    for x in (-6, 0, 6): g.set(x, HG + 2, -3, lan('lantern'))
    for s in (-1, 1):
        for v in range(0, 20):
            for z in range(-9 + v // 3, 9 - v // 2): g.set(s * (15 + v // 4), Y - 4 + v, z, '#belt' if z in (-9 + v // 3, 8 - v // 2) or v == 19 else GOLD if v in (8, 9) else '#cloth') if v > 4 or z < 4 else None
        for y0 in (15, 8):
            x0 = 7 if y0 == 15 else 4
            for a in range(-3, 4):
                for b in range(-3, 4):
                    q = math.hypot(a, b)
                    if q <= 3.3: [g.set(s * x0 + a, y0 + b, z, (GOLD if z == -4 else '#green') if q > 2.2 else (AIR if z < -1 else 'shroomlight')) for z in range(-4, 5)]
            M.setdefault('jets', []).append([s * x0 + .5, y0 + .5, -4.5])
    # --- the castle on her right
    B = 11
    for x in range(B, 27):                                                       # its foot, hung out over the side on a great corbel
        for z in range(56, 97):
            ed = x == 26 or z in (56, 96); g.set(x, Y, z, '#white' if ed else '#steel'); d_ = min(z - 56, 96 - z, 26 - x)
            for v in range(1, 7):
                if d_ >= v - 1 and x > 13: g.set(x, Y - v, z, '#belt' if v == 1 and ed else '#white' if d_ == v - 1 or z % 8 == 0 else '#green' if v == 6 else '#white')
    def tier(x0, z0, x1, z1, y, hh, every, glass='light_blue_stained_glass', full=False):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                cut = (x in (x0, x1)) and (z in (z0, z1)); ed = x in (x0, x1) or z in (z0, z1); q = (z - z0) if x in (x0, x1) else (x - x0); post = q % every == 0 or cut
                g.set(x, y, z, '#plank')
                for v in range(1, hh + 1): g.set(x, y + v, z, ('#trimw' if post else '#white' if v in (1, hh) and not full else '#belt' if v == 2 and hh > 5 and not full else glass) if ed else AIR)
        for x in range(x0 - 1, x1 + 2):                                          # a cornice, a parapet with its merlons
            for z in range(z0 - 1, z1 + 2):
                ed = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1); g.set(x, y + hh + 1, z, '#white' if ed else '#steel'); g.set(x, y + hh + 2, z, '#white' if (x + z) % 2 == 0 else slab('smooth_quartz')) if ed else None
    tier(14, 60, 24, 92, Y, 7, 4); tier(15, 64, 23, 86, Y + 8, 6, 4); tier(15, 70, 23, 82, Y + 15, 5, 3); tier(13, 74, 25, 84, Y + 21, 5, 4, full=True)
    M['helm'] = [19.5, Y + 22, 82.5]
    for x in range(14, 25):                                                      # over the bridge: a low hipped roof, the great spire, a lesser on either hand
        for z in range(75, 84): d_ = min(x - 14, 24 - x, z - 75, 83 - z); [g.set(x, Y + 28 + v, z, '#slate') for v in range(0, d_ + 1)]
    needle(g, 19, Y + 32, 79, 3.4, 20, '#slate', None, GOLD)
    for x, z, y0, n_ in ((14, 60, Y + 1, 17), (24, 60, Y + 1, 17), (14, 92, Y + 1, 13), (24, 92, Y + 1, 13), (15, 70, Y + 9, 16), (23, 70, Y + 9, 16)):
        for v in range(0, n_):
            for a in range(-2, 3):
                for b in range(-2, 3):
                    q = math.hypot(a, b)
                    if q <= 2.3: g.set(x + a, y0 + v, z + b, ('light_blue_stained_glass' if v % 6 in (3, 4) and (a == 0 or b == 0) else '#trimw' if v % 6 == 0 or v == n_ - 1 else '#white') if q > 1.5 else AIR)
        needle(g, x, y0 + n_, z, 3., 10, '#slate', None, GOLD)
    for z0 in (66, 62):                                                          # the funnels, raked, a gilded band
        for v in range(1, 17 - (66 - z0)):
            for a in range(-2, 3):
                for b in range(-3, 4):
                    q = math.hypot(a * 1.15, b * .9); (g.set(19 + a, Y + 14 + v, z0 + b - v // 3, 'black_concrete' if v > 14 - (66 - z0) else GOLD if v == 10 - (66 - z0) // 2 else '#belt' if v in (8, 9) else '#white') if 1.5 < q <= 2.6 else None)
        M.setdefault('smoke', []).append([19.5, Y + 32 - (66 - z0), z0 - 5.])
    for v in range(0, 18): g.set(19, Y + 21 + v, 71, '#white' if v % 5 == 0 else 'iron_bars')      # the mast, its yards, its flags
    for v, w in ((10, 4), (14, 3)): [g.set(19 + a, Y + 21 + v, 71, 'iron_bars') for a in range(-w, w + 1)]
    for a in range(1, 8): [g.set(19, Y + 38 - b - (a > 4), 71 - a, '#belt' if b != 1 else GOLD) for b in range(0, 3)]
    for s in (-1, 1): g.set(19 + s * 4, Y + 30, 71, lan('lantern', True))
    # --- guns on her edges: tubs hung under the deck, four and four
    for s in (-1, 1):
        for z in (8, 26, 46, 100):
            r, l = out(z); w = (r if s > 0 else l) + 1
            for a in range(-1, 5):
                for b in range(-3, 4):
                    q = math.hypot(a - 1.5, b)
                    if q <= 3.2: g.set(s * (w + a), Y - 3, z + b, '#white'); g.set(s * (w + a), Y - 4, z + b, '#belt') if q <= 2 else None; g.set(s * (w + a), Y - 2, z + b, '#trimw' if q > 2.2 else AIR)
            g.set(s * (w + 1), Y - 2, z, '#green'); g.set(s * (w + 1), Y - 1, z, 'polished_blackstone'); g.set(s * (w + 2), Y - 1, z, WL % ('low', 'none', 'none', 'false', 'low')); g.set(s * (w + 3), Y, z, 'end_rod[facing=%s]' % FACE[s]); M['up'].append([s * (w + 4.) + .5, Y + .5, z + .5])
    # --- beneath: a gondola of glass, the gilded fin, the bay, lamps
    for z in range(66, 90):
        w = 3.6 * math.sin((z - 65) / 25. * math.pi) ** .6; b0 = math.floor(h.keel(z)) - 1
        for x in range(-4, 5):
            for v in range(0, 6):
                q = math.hypot(x / max(.6, w), v / 5.2)
                if q <= 1.02: g.set(x, b0 - v, z, ('#green' if z % 4 == 2 or x == 0 else 'light_blue_stained_glass') if q > .72 or v == 5 else 'shroomlight' if v == 1 and x == 0 and z % 4 == 0 else AIR)
    for z in range(10, 60):
        b0 = math.floor(h.keel(z)) - 1; n_ = round(6 * math.sin((z - 9) / 51. * math.pi) ** .8)
        for v in range(0, n_ + 1): g.set(0, b0 - v, z, GOLD if v == n_ else '#cloth' if z % 6 else '#green')
    for z in (100, 106, 112): M['under'].append([.5, h.keel(z) - 2., z + .5]); [g.set(x, math.floor(h.keel(z)) - 1, z, trap('iron', 'north', 'top')) for x in (-1, 1)]
    for z in range(6, 124, 12): [g.set(s * 5, min(q for q in range(0, HG) if h.edge(z, q) >= 5) - 1, z, lan('lantern', True)) for s in (-1, 1)] if h.edge(z, HG - 3) >= 5 else None
    for x, z in ((-9, 20), (4, 30), (8, 62), (-12, 74), (2, 92), (-6, 100), (6, 6), (-16, 56), (0, 44)): M['crew'].append([x + .5, Y + 1, z + .5])
    M['deck'] = [[.5, HG + 2., 72.], [.5, HG + 2.5, L + 5.]]; M['land'] = [-9.5, Y + 2., Z0 + 2.]
    M['lengths'] = [[.5, 3, z, 27, 16] for z in (18.5, 44.5, 70.5)] + [[.5, 4, 95.5, 22, 15], [.5, 8, 115.5, 14, 13]] + [[-2.5, HG + 1, z, 38, 11] for z in (15.5, 52.5, 88.5)] + [[19.5, Y + 1, 66.5, 14, 26], [19.5, Y + 1, 83.5, 14, 30]] + [[s * 28 + .5, 9, 62.5, 27, 9] for s in (-1, 1)] + [[s * 47 + .5, 10, 44.5, 20, 9] for s in (-1, 1)] + [[.5, HG - 3, 128.5, 12, 5]]
    return k, M


def parked(g, x, y, z, col):
    """A little aircraft standing on the deck, its nose forward: five long, seven wide, two high."""
    a, b, c = col
    for q in range(-2, 3): g.set(x, y, z + q, c if q == 2 else a)
    for q in range(-3, 4): g.set(x + q, y, z + 1, b if abs(q) > 1 else a)
    for q in range(-3, 4): g.set(x + q, y + 2, z + 1, a if abs(q) < 3 else b)
    for q in (-2, 2): g.set(x + q, y + 1, z + 1, 'iron_bars')
    g.set(x, y + 1, z, 'light_blue_stained_glass_pane[east=false,north=true,south=true,waterlogged=false,west=false]'); g.set(x, y + 1, z - 2, b); g.set(x - 1, y, z - 2, b); g.set(x + 1, y, z - 2, b)


# ---------------------------------------------------------------------------------------------------------------------- 闇の空母
def dark_carrier(A):
    """(the user: "あと空母見た目とサイズもっと工夫して") The dark one's carrier: two black ships like blades that bear a cathedral between them. Her aircraft leave by its west door, a pointed arch thirteen wide under a rose; the runway goes on
    under a gate of spires that stands astride both hulls, and ends in a point far before the bows. From the piers on the hulls flying arches lean on the nave; over its crossing a needle; beneath, seen by whoever stands in her shadow, the deck
    is carried on ribs and pointed arches like a vault, lamps on chains hang from it, and the crystal that holds it all hangs in a ring of iron."""
    k = A.H('skyship', 821); g = k.g; M = marks(); L = 118; PB, DB = 'polished_blackstone_bricks', 'deepslate_bricks'; S_ = 'soul_lantern'
    for n, v in dict(tile='deepslate_tiles', steel='polished_deepslate', edge='polished_blackstone', deck='black_concrete', glow='purple_stained_glass', rose='magenta_stained_glass').items(): k.roles[n] = ([v], {})
    W, Y = 21, 22; CR = lambda i, a, b: 'amethyst_block' if (a + b + i) % 4 else '#glow' if a or b else 'shroomlight'
    def hw(z):                                                                   # a hull's half breadth
        t = z / L; return 6.6 * (min(1, .5 + t * 2.2) if t < .22 else 1 if t < .48 else max(0., 1 - ((t - .48) / .52) ** 1.55))
    kl = lambda z: 3 + 11 * max(0, (z / L - .60) / .40) ** 1.6 + 6 * max(0, (.14 - z / L) / .14)
    rise = lambda z: round(5 * max(0, (z / L - .72) / .28) ** 1.8)               # the bows lift
    for s in (-1, 1):
        for z in range(0, L + 1):
            w, lo, T = hw(z), kl(z), Y + rise(z)
            for y in range(math.floor(lo), T + 1):
                v = (y - lo) / max(1., T - lo); f_ = min(1., .18 + 1.25 * v) * (1 - .12 * max(0, v - .7) / .3); q = max(.4, w * f_)
                for x in range(-8, 9):
                    if abs(x) > q + .1: continue
                    skin = abs(x) + 1 > q + .1 or y <= lo + 1 or z in (0, L) or abs(x) > hw(z + 1) * f_ + .1
                    if y == T: g.set(s * W + x, y, z, PB if skin else '#steel')
                    elif skin: g.set(s * W + x, y, z, '#edge' if y in (T - 1, T - 8) else '#steel' if y > T - 8 else '#tile' if (z // 3 + y) % 6 else PB)
            for m in (-1, 1):                                                    # piers down the sides, pointed windows with light behind them between, a string course, pinnacles on the rail
                q = max(1, math.floor(w * .98)); X = s * W + m * q; u = z % 9
                if 6 <= z <= 96 and q > 3:
                    if u == 0:
                        for y in range(T - 9, T + 5): g.set(X + m, y, z, PB if y < T + 3 else '#edge')
                        g.set(X + m, T + 5, z, '#wall|wl'); g.set(X + m, T + 6, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
                    elif u in (3, 4, 5, 6):
                        top_ = T - 2 if u in (4, 5) else T - 3
                        for y in range(T - 7, top_ + 1): g.set(X, y, z, '#rose' if y == top_ else '#glow'); g.set(X - m, y, z, 'shroomlight') if y == T - 5 else None
                    g.set(X, T + 1, z, PB if u in (0, 1, 8) else 'iron_bars')
        for z in range(11, 92, 9):
            x = W + max(1, math.floor(hw(z) * .82)); port(k, M, s * x, Y - 10, z, s)
        for z, r, n_ in ((14, 2., -9), (26, 2.8, -13), (40, 3.6, -18), (54, 3., -14), (68, 2.4, -11), (80, 1.8, -8)): shard(g, s * W, math.floor(kl(z)), z, r, n_, (s * .05, .05 * (42 - z) / 9), CR)
        turret(k, M, 90, Y + 1 + rise(90), PB, '#steel', 'amethyst_block', 4, 8, x=s * W, hi=1); turret(k, M, 101, Y + 1 + rise(101), PB, '#steel', 'amethyst_block', 3, 6, x=s * W); turret(k, M, 8, Y + 1, PB, '#steel', 'amethyst_block', 4, 6, x=s * W, way=-1)
        for y0, r in ((Y - 6, 4.2), (Y - 13, 3.)):                               # her engines, two to a hull
            for a in range(-6, 7):
                for b in range(-6, 7):
                    q = math.hypot(a, b)
                    if q <= r:
                        for z in range(-6, 3): g.set(s * W + a, y0 + b, z, (PB if z == -6 else '#edge' if z == -2 else '#steel') if q > r - 1.2 else ('#rose' if z == -3 else 'shroomlight' if z == -2 else AIR))
            M.setdefault('jets', []).append([s * W + .5, y0 + .5, -6.5])
    # --- the deck between them, on its vault: ribs every nine, pointed arches from hull to hull, lamps on chains
    Z1 = L + 16
    for z in range(6, Z1 + 1):
        w = 13 if z < 84 else max(1, round(13 - 12 * ((z - 84) / (Z1 - 84)) ** 1.25))
        for x in range(-w, w + 1):
            e = abs(x) == w; g.set(x, Y, z, PB if e else '#deck' if abs(x) < 7 else '#steel' if (x + z) % 7 else DB); g.set(x, Y - 1, z, '#edge' if e else '#tile' if z % 9 in (0, 1) or x == 0 or z > 100 else AIR) if e or z % 9 in (0, 1) or x == 0 or z > 100 else None
            if e: g.set(x, Y + 1, z, 'iron_bars' if z % 9 else '#edge'); (g.set(x, Y + 2, z, lan(S_)) if z % 9 == 0 and z < 110 else None)
        if z > 52 and w > 6:
            for x in (-6, 6): g.set(x, Y, z, '#rose' if z % 3 == 0 else 'purple_concrete'); (g.set(x, Y - 1, z, 'shroomlight') if z % 3 == 0 else None)
        if z % 8 in (0, 1, 2, 3) and z > 52 and w > 1: g.set(0, Y, z, 'purple_concrete')
        if z % 9 in (0, 1) and z < 96:
            for x in range(-W + 3, W - 2):
                a = abs(x) / (W - 3.); y = Y - 2 - round(13 * (1 - math.sqrt(max(0, 1 - a * a * .92))) ** .9)
                for v in (0, 1): g.set(x, y - v, z, PB if v or z % 9 else '#edge')
                if abs(x) > w: [g.set(x, q, z, PB) for q in range(y, Y + 1)] if abs(x) % 4 == 0 else g.set(x, Y, z, PB)
        elif z < 84:
            for s in (-1, 1): [g.set(s * x, Y, z, '#steel' if x % 2 else DB) for x in range(14, W - 5)]
        if z % 18 == 5 and z < 96:                                               # a lamp of eight lights on its chain
            for v in range(2, 8): g.set(0, Y - v, z, 'chain[axis=y,waterlogged=false]')
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)): g.set(a, Y - 8, z + b, '#edge'); (g.set(a * 2, Y - 8, z + b * 2, lan(S_, False)), g.set(a, Y - 9, z + b, lan(S_, True))) if a or b else None
    for t in range(64):                                                          # the crystal that bears her, in its ring
        a = math.tau * t / 64
        for r, y in ((8, 8), (8, 9), (9, 8)): g.set(round(math.cos(a) * r), y, 40 + round(math.sin(a) * r), PB if t % 8 else 'amethyst_block')
    for t in range(4):
        a = math.tau * (t + .5) / 4; strut(g, (round(math.cos(a) * 8), 10, 40 + round(math.sin(a) * 8)), (round(math.cos(a) * 6), Y - 2, 40 + round(math.sin(a) * 6)), 'chain[axis=y,waterlogged=false]')
    shard(g, 0, 8, 40, 5., -14, (0, 0), CR); shard(g, 0, 9, 40, 4.4, 7, (0, 0), CR)
    for t in range(6): a = math.tau * t / 6 + .3; shard(g, round(math.cos(a) * 6), 8, 40 + round(math.sin(a) * 6), 1.8, -8, (math.cos(a) * .2, math.sin(a) * .2), CR)
    # --- the cathedral: aisles, nave, clerestory, steep roofs; it is the hangar, and its west door the way out
    za, zb = 12, 50; N_, H1, H2 = 8, 10, 20
    for z in range(za, zb + 1):
        u = (z - za) % 7; pier = u == 0
        for s in (-1, 1):
            for v in range(1, H1 + 1):                                           # the aisle's wall
                win = u in (2, 3, 4, 5) and 3 <= v <= (8 if u in (3, 4) else 7); g.set(s * 13, Y + v, z, PB if pier or v in (1, H1) else ('#rose' if v == 8 else '#glow') if win else '#wall')
            for x in range(N_ + 1, 13): g.set(s * x, Y, z, '#floor'); [g.set(s * x, Y + v, z, AIR) for v in range(1, H1)]; g.set(s * x, Y + H1 + 1 + (13 - x) // 2, z, '#tile' if not pier else PB); g.set(s * x, Y + H1 + (13 - x) // 2, z, PB if pier else '#tile')
            for v in range(1, H2 + 1):                                           # the nave's: an arcade below, windows above
                arc = v <= (8 if u in (3, 4) else 7 if u in (2, 5) else 5) and not pier; hi_ = u in (2, 3, 4, 5) and 13 <= v <= (18 if u in (3, 4) else 17)
                g.set(s * N_, Y + v, z, AIR if arc else PB if pier or v in (H1 + 1, H2) else ('#rose' if v == 18 else '#glow') if hi_ else '#wall')
            if pier:                                                             # a flying arch from the pier on the hull, over the aisle, to the nave; a pinnacle on it
                for x in range(N_ + 1, W - 3): v = 17 - round(((x - N_) / (W - 4. - N_)) ** 1.8 * 9); g.set(s * x, Y + v, z, PB); g.set(s * x, Y + v + 1, z, '#edge')
                for v in range(1, 14): g.set(s * (W - 3), Y + v, z, PB); g.set(s * (W - 4), Y + v, z, PB) if v < 9 else None
                for v, b in ((14, '#edge'), (15, '#wall|wl'), (16, 'lightning_rod[facing=up,powered=false,waterlogged=false]')): g.set(s * (W - 3), Y + v, z, b)
        for x in range(-N_ + 1, N_):
            g.set(x, Y, z, '#deck' if abs(x) < 5 else '#steel'); [g.set(x, Y + v, z, AIR) for v in range(1, H2 + 1)]
            if pier: y = Y + H2 - round(5 * (abs(x) / (N_ - 1.)) ** 2.2); g.set(x, y, z, PB); (g.set(x, y - 1, z, 'shroomlight' if x == 0 else PB) if x in (0, -N_ + 1, N_ - 1) else None)
        for x in range(-N_ - 1, N_ + 2):                                         # its roof, steep, a crest along the ridge
            v = H2 + 1 + round((N_ + 1 - abs(x)) * 1.55)
            for q in range(max(H2 + 1, v - 2), v + 1): g.set(x, Y + q, z, 'amethyst_block' if x == 0 and u == 3 else PB if x == 0 or pier else '#tile')
        if z % 2 == 0: g.set(0, Y + H2 + 16, z, 'iron_bars')
        if pier and z < zb: [g.set(s * (N_ - 2), Y + 9, z + 3, lan(S_, True)) for s in (-1, 1)]; [g.set(s * (N_ - 2), Y + 10, z + 3, 'chain[axis=y,waterlogged=false]') for s in (-1, 1)]
    for z, s in ((18, -1), (18, 1), (27, -1), (27, 1), (36, -1), (36, 1)): parked(g, s * 5, Y + 1, z, ('black_wool', 'purple_wool', 'amethyst_block'))
    # the front: three orders of a pointed arch, the rose over it, a gable with its cross of light left out, two towers with their spires
    for x in range(-N_ - 1, N_ + 2):
        for v in range(1, H2 + 16):
            if v > H2 + 1 + round((N_ + 1 - abs(x)) * 1.55): continue
            a = 1 - (abs(x) / 6.6) ** 2 if abs(x) <= 6 else -1; arch = 13.4 * max(0, a) ** .55 if a > 0 else 0; r = math.hypot(x, v - 20)
            m = AIR if v <= arch else 'amethyst_block' if v <= arch + 1.2 and a > 0 else '#edge' if v <= arch + 2.4 and abs(x) < 8 else PB if abs(x) >= N_ or v % 15 == 0 else '#wall'
            if r <= 5.4 and v > arch + 2.4: m = PB if r > 4.7 else 'amethyst_block' if r < .8 else '#rose' if 1.6 < r < 2.4 or (round(math.degrees(math.atan2(x, v - 20)) / 30) % 2 == 0 and r >= 2.4) else '#glow'
            g.set(x, Y + v, zb + 1, m); (g.set(x, Y + v, zb + 2, m) if m in ('#edge', 'amethyst_block') and r > 5.4 else None)
    for s in (-1, 1):
        for v in range(1, 41):
            for a in range(-4, 5):
                for b in range(-4, 5):
                    d_ = max(abs(a), abs(b)); c_ = abs(a) + abs(b)
                    if c_ > 7: continue
                    ed = d_ == 4 or c_ == 7; t = v % 13
                    if ed: g.set(s * 13 + a, Y + v, 47 + b, '#edge' if v in (13, 26, 39) else PB if c_ >= 6 or v == 40 else ('#rose' if t == 9 else '#glow') if abs(a if d_ == abs(b) else b) <= 1 and 3 <= t <= 9 else '#wall')
                    else: g.set(s * 13 + a, Y + v, 47 + b, AIR)
        for a, b in ((-4, -3), (4, -3), (-4, 3), (4, 3), (-3, -4), (3, -4), (-3, 4), (3, 4)): [g.set(s * 13 + a, Y + 41 + v, 47 + b, PB if v < 3 else '#wall|wl') for v in range(0, 4)]
        needle(g, s * 13, Y + 41, 47, 4.2, 26, '#tile', 'purple_stained_glass')
    for v in range(0, 9):                                                        # the lantern over the crossing, its needle
        for a in range(-4, 5):
            for b in range(-4, 5):
                c_ = abs(a) + abs(b)
                if max(abs(a), abs(b)) <= 4 and c_ <= 6: g.set(a, Y + H2 + 10 + v, 26 + b, ('#glow' if v in (3, 4, 5, 6) and (a in (-1, 0, 1) or b in (-1, 0, 1)) else PB) if max(abs(a), abs(b)) == 4 or c_ == 6 else ('shroomlight' if v == 4 and c_ == 0 else AIR))
    needle(g, 0, Y + H2 + 19, 26, 4.4, 34, '#tile', 'purple_stained_glass')
    for z in range(4, za):                                                       # the apse astern
        r = round(N_ * math.sqrt(max(0, 1 - ((za - z) / 8.6) ** 2)))
        for x in range(-r, r + 1):
            for v in range(1, H2 - 2):
                e = abs(x) == r or z == 4; g.set(x, Y + v, z, (('#glow' if 3 < v < 14 and (x + z) % 3 else PB) if v not in (1, H2 - 3) else PB) if e else AIR)
            g.set(x, Y, z, '#floor'); [g.set(x, Y + H2 - 2 + q, z, '#tile') for q in range(0, max(1, round((r - abs(x)) * .9) + 1))]
    # --- the gate astride both hulls, over the runway
    zg = 74
    for s in (-1, 1):
        for v in range(1, 33):
            for a in range(-5, 6):
                for b in range(-5, 6):
                    d_, c_ = max(abs(a), abs(b)), abs(a) + abs(b)
                    if c_ > 8: continue
                    ed = d_ == 5 or c_ == 8; t = v % 11
                    if ed: g.set(s * W + a, Y + v, zg + b, '#edge' if t == 0 else PB if c_ >= 7 or v in (1, 32) else ('#rose' if t == 8 else '#glow') if abs(a if d_ == abs(b) else b) <= 1 and 3 <= t <= 8 else '#wall')
                    else: g.set(s * W + a, Y + v, zg + b, AIR if t else '#floor')
        for a in range(-6, 7):
            for b in range(-6, 7):
                d_, c_ = max(abs(a), abs(b)), abs(a) + abs(b)
                if d_ <= 6 and c_ <= 10 and (d_ == 6 or c_ == 10): g.set(s * W + a, Y + 32, zg + b, PB); g.set(s * W + a, Y + 33, zg + b, '#edge'); (g.set(s * W + a, Y + 34, zg + b, PB) if (a + b) % 2 == 0 else None)
        needle(g, s * W, Y + 33, zg, 5.2, 30, '#tile', 'purple_stained_glass')
        for a, b in ((-5, -5), (5, -5), (-5, 5), (5, 5)): needle(g, s * W + round(a * .9), Y + 30, zg + round(b * .9), 1.4, 12, '#tile')
    for x in range(-W + 5, W - 4):
        a = abs(x) / (W - 5.); y = Y + 14 + round(12 * (1 - a) ** .62)          # a pointed arch from tower to tower, a gallery on it, tracery hung in its head
        for z in range(zg - 4, zg + 5):
            sd = z in (zg - 4, zg + 4)
            for v in (0, 1): g.set(x, y + v, z, '#edge' if sd and v == 0 else PB if sd else '#tile')
            for v in range(y + 2, Y + 29): g.set(x, v, z, ('#wall' if (x % 5) else PB) if sd else AIR if v > Y + 22 else '#tile')
            if sd: [g.set(x, v, z, ('#rose' if v == Y + 27 else '#glow') if x % 5 in (1, 2, 3, 4) else PB) for v in range(Y + 24, Y + 28)]; g.set(x, Y + 29, z, PB)
            else: g.set(x, Y + 23, z, '#floor'); g.set(x, Y + 29, z, '#tile'); g.set(x, Y + 30 + max(0, 3 - abs(z - zg)), z, PB if z == zg else '#tile')
        if abs(x) > 3 and x % 3 == 0:
            for v in range(1, 4 + abs(x) % 4): g.set(x, y - v, zg + 4, 'iron_bars')
    for v in range(0, 3):
        for a in range(-4, 5):
            for b in range(-4, 5): g.set(a, Y + 30 + v, zg + b, PB if v < 2 or (a + b) % 2 == 0 and max(abs(a), abs(b)) == 4 else AIR) if max(abs(a), abs(b)) <= 4 else None
    needle(g, 0, Y + 32, zg, 4.4, 38, '#tile', 'purple_stained_glass')
    for s in (-1, 1):
        for v in range(0, 13):
            for a in (-2, -1, 0, 1, 2):
                if v < 11 + (a == 0) + (abs(a) < 2): g.set(s * 11 + a, Y + 18 - v, zg + 5, 'magenta_wool' if a == 0 else 'purple_wool' if abs(a) == 1 else 'black_wool')
    M['helm'] = [.5, Y + 24, zg + 2.5]; M['deck'] = [[.5, Y + 2., 34.], [.5, Y + 2.5, Z1 - 1.]]; M['land'] = [.5, Y + 2., Z1 - 6.]
    for x, z in ((-5, 56), (5, 56), (-8, 66), (8, 66), (-5, 88), (5, 88), (-W, 60), (W, 60), (-W, 30), (W, 30)): M['crew'].append([x + .5, Y + 1, z + .5])
    M['under'] += [[s * 4 + .5, Y - 11., z + .5] for z in (60, 70) for s in (-1, 1)]
    M['lengths'] = [[s * W + .5, 4, z, 14, 19] for s in (-1, 1) for z in (13.5, 38.5, 63.5, 88.5)] + [[s * W + .5, 12, 108.5, 8, 14] for s in (-1, 1)] + [[.5, Y - 3, z, 26, 4] for z in (64.5, 90.5, 114.5)] + [[.5, Y, 20.5, 25, 34], [.5, Y, 42.5, 27, 36]] + [[s * W + .5, Y + 1, zg + .5, 12, 36] for s in (-1, 1)] + [[.5, Y + 16, zg + .5, 14, 30], [.5, 0, 40.5, 16, 17]]
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 闇の移動要塞
def dark_fort(A):
    """The fortress that wanders: a rock torn out of the ground, its underside drawn to three points with light in the cracks, broken pieces chained to it; on the rock a ring wall with eight towers, a gate with a bridge that
    leads nowhere, within it halls, a donjon in three steps and its spires; crystals stand out of the rock and hold it; guns look out on every side and two long ones over the gate."""
    k = A.H('skyship', 831); g = k.g; M = marks(); PB, DB = 'polished_blackstone_bricks', 'deepslate_bricks'; rn = random.Random(7)
    for n, v in dict(tile='deepslate_tiles', steel='polished_deepslate', edge='polished_blackstone', glow='purple_stained_glass').items(): k.roles[n] = ([v], {})
    Y = 30; RD = 27
    nz = {}
    def noise(x, y, z, f=6.):                                                    # smooth noise, enough for a rock
        X, Y_, Z = x / f, y / f, z / f; i, j, l = math.floor(X), math.floor(Y_), math.floor(Z); t = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    p = (i + a, j + b, l + c); v = nz.setdefault(p, rn.random()); t += v * (1 - abs(X - i - a)) * (1 - abs(Y_ - j - b)) * (1 - abs(Z - l - c))
        return t - .5
    rim = lambda t: RD + 1.6 * math.sin(3 * t + 1) + 1.1 * math.sin(5 * t) + .7 * math.sin(9 * t + 2)
    tips = ((0, 3, 34, 1.), (-11, -7, 22, .62), (10, -9, 25, .66), (-9, 12, 20, .55), (12, 9, 18, .55))
    def rock(x, y, z):                                                           # is there rock
        if y > Y: return False
        t = math.atan2(z, x); q = math.hypot(x, z); d = Y - y
        if d < 4: return q <= rim(t) - d * .5 + noise(x, y, z) * 1.6
        for cx, cz, deep, wide in tips:
            v = d / deep
            if v <= 1:
                r = (RD * wide if wide < 1 else RD - 2) * (1 - v) ** .78 * (1 if wide == 1. else .62)
                if math.hypot(x - cx * min(1, .5 + v), z - cz * min(1, .5 + v)) <= r + noise(x, y, z) * 5.5 + noise(x, y, z, 2.6) * 1.8: return True
        return False
    R_ = {(x, y, z) for y in range(Y - 35, Y + 1) for x in range(-31, 32) for z in range(-31, 32) if rock(x, y, z)}
    for x, y, z in R_:
        if y == Y: continue
        if all((x + a, y + b, z + c) in R_ for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): continue
        n = noise(x + 90, y * 2.2, z, 5.); v = abs(noise(x, y - 60, z, 7.))
        g.set(x, y, z, 'magma_block' if v < .014 and y < Y - 5 else 'crying_obsidian' if v < .03 and y < Y - 5 else 'blackstone' if n > .16 else 'smooth_basalt' if n > .02 else 'deepslate[axis=y]' if n > -.14 else 'tuff' if n > -.24 else 'cobbled_deepslate')
    # pieces that came loose, on chains
    for x, y, z, r in ((-25, Y - 16, 10, 3), (24, Y - 14, -13, 3.4), (20, Y - 22, 14, 2.6), (-20, Y - 20, -16, 2.8)):
        for a in range(-4, 5):
            for b in range(-5, 5):
                for c in range(-4, 5):
                    q = math.hypot(a, c) + abs(b) * .7
                    if q <= r + noise(x + a, y + b, z + c, 2.) * 1.6: g.set(x + a, y + b, z + c, 'blackstone' if (a + c) % 3 else 'smooth_basalt')
        strut(g, (round(x * .8), Y - 8, round(z * .8)), (x, y + 3, z), 'chain[axis=y,waterlogged=false]')
    # the crystals: three great ones beneath, others out of the rock's shoulders
    CR = lambda i, a, b: 'amethyst_block' if (a + b + i) % 4 else '#glow' if a or b else 'shroomlight'
    for x, z, y, r, n, l in ((4, -14, Y - 20, 3, -13, (.12, -.2)), (-15, 3, Y - 17, 2.6, -11, (-.3, .05)), (16, 2, Y - 16, 2.6, -11, (.3, .1)), (-3, 17, Y - 18, 2.4, -11, (0, .25))): shard(g, x, y, z, r, n, l, CR)
    for t in range(0, 8):
        a = math.tau * t / 8 + .39; x, z = round(math.cos(a) * 27), round(math.sin(a) * 27); shard(g, x, Y - 3, z, 1.7, 7 + t % 3, (math.cos(a) * .55, math.sin(a) * .55), CR)
    # the ground on it: paved court, ash, a road from the gate
    for x, y, z in R_:
        if y == Y: q = math.hypot(x, z); g.set(x, y, z, '#steel' if abs(x) <= 2 and z > 0 else PB if 20 <= q < 21 else 'polished_blackstone' if q < 21 and (x + z) % 6 == 0 else DB if q < 21 else 'blackstone' if noise(x, 0, z, 3.) > 0 else 'coarse_dirt')
    # the ring wall with its walk, eight towers, the gate toward +z
    RW = 22
    for x in range(-RW - 2, RW + 3):
        for z in range(-RW - 2, RW + 3):
            q = math.hypot(x, z)
            if abs(q - RW) > 2.2: continue
            o, i_ = q > RW + 1.0, q < RW - 1.0; pier = round(math.degrees(math.atan2(z, x)) / 7.5) % 2 == 0
            for v in range(1, 9): g.set(x, Y + v, z, (PB if v in (1, 7, 8) or pier and o else '#wall') if o or i_ else AIR if v < 7 else '#tile')
            if o and q > RW + 1.: g.set(x, Y + 9, z, PB); g.set(x, Y + 10, z, '#edge') if pier else None
            if o and q > RW + 1.6 and pier: g.set(x, Y - 1, z, PB)
    for t in range(8):
        a = math.tau * (t + .5) / 8; x, z = round(math.cos(a) * RW), round(math.sin(a) * RW); hh = 15 if t % 2 else 13
        for v in range(-2, hh + 1):
            for p in range(-4, 5):
                for q in range(-4, 5):
                    d = math.hypot(p, q)
                    if d <= 3.6: g.set(x + p, Y + v, z + q, ('#glow' if v in (6, 7, 11) and (p == 0 or q == 0) else PB if v in (-2, 1, 5, 9, hh) else '#wall') if d > 2.6 else AIR if v > 0 else '#floor')
                    elif d <= 4.4 and v == hh: g.set(x + p, Y + v, z + q, PB); g.set(x + p, Y + v + 1, z + q, '#edge') if (p + q) % 2 == 0 else None
        needle(g, x, Y + hh + 1, z, 3.2, 12, '#tile', 'purple_stained_glass')
    for x in range(-5, 6):                                                       # the gate house, its passage
        for z in range(RW - 4, RW + 5):
            for v in range(1, 14):
                e = abs(x) == 5 or z in (RW - 4, RW + 4); way = abs(x) <= 2 and v <= 6 - max(0, abs(x) - 1); g.set(x, Y + v, z, AIR if way or not e and v < 13 else PB if v in (1, 8, 13) or abs(x) == 5 and z in (RW - 4, RW + 4) else '#glow' if v in (10, 11) and x % 2 == 0 and abs(x) < 4 else '#wall')
            if (abs(x) == 5 or z in (RW - 4, RW + 4)) and (x + z) % 2 == 0: g.set(x, Y + 14, z, '#edge')
    for x in range(-2, 3): [g.set(x, Y + v, RW + 1, 'iron_bars') for v in (5, 6) if v <= 6 - max(0, abs(x) - 1)]
    for z in range(RW + 5, RW + 14):                                             # the bridge that leads nowhere
        for x in range(-3, 4): g.set(x, Y, z, PB if abs(x) == 3 else '#steel'); (g.set(x, Y + 1, z, '#edge' if z % 3 else PB) if abs(x) == 3 else None); (g.set(x, Y - 1 - (RW + 13 - z) // 2, z, PB) if abs(x) < 3 else None)
    for s in (-1, 1): g.set(s * 3, Y + 2, RW + 13, lan('soul_lantern'))
    # within: halls about the court, the donjon in three steps
    for s in (-1, 1):
        for z0 in (-10, 3):
            storey(k, min(s * 11, s * 16), z0, max(s * 11, s * 16), z0 + 8, Y, 5, PB, '#wall', '#glow', 4, sill=PB, head=PB)
            for i in range(0, 5):
                for z in range(z0 - 1, z0 + 10):
                    for x in range(s * 10 if s > 0 else s * 17, (s * 17 if s > 0 else s * 10) + 1):
                        if abs(abs(x) - 13.5) <= 3.9 - i: g.set(x, Y + 6 + i, z, '#tile' if z not in (z0 - 1, z0 + 9) else PB)
    for i, (r, v0, v1) in enumerate(((8, 1, 12), (6, 13, 22), (4, 23, 31))):
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                X, Z = x, z - 5
                if abs(x) + abs(z) > r * 1.6: continue
                e = max(abs(x), abs(z)) == r or abs(x) + abs(z) > r * 1.6 - 1
                for v in range(v0, v1 + 1):
                    lance = (x % 4 == 0 and abs(z) == r or z % 4 == 0 and abs(x) == r) and v0 + 3 <= v <= v1 - 3; g.set(X, Y + v, Z, ('#glow' if lance else PB if v in (v0, v1) or abs(x) == abs(z) else '#wall') if e else AIR if v < v1 else '#floor')
                if e and (x + z) % 2 == 0: g.set(X, Y + v1 + 1, Z, '#edge')
        for sx in (-1, 1):
            for sz in (-1, 1):
                c = round(r * .8); [g.set(sx * c, Y + v, sz * c - 5, PB) for v in range(v0, v1 + 3)]; needle(g, sx * c, Y + v1 + 2, sz * c - 5, 1.6, 8, '#tile')
    needle(g, 0, Y + 32, -5, 4.4, 22, '#tile', 'purple_stained_glass')
    for s in (-1, 1):                                                            # flying arches from the donjon to the halls
        for q in range(0, 6): g.set(s * (8 + q), Y + 11 - q * q // 6, -5, PB); g.set(s * (8 + q), Y + 12 - q * q // 6, -5, PB)
    for x in range(-1, 2): [g.set(x, Y + v, 3, AIR) for v in (1, 2, 3)]
    for x in range(-2, 3):                                                       # a rose over the door
        for v in range(6, 11):
            q = math.hypot(x, v - 8)
            if q <= 2.3: g.set(x, Y + v, 3, 'amethyst_block' if q < .5 else 'magenta_stained_glass' if q < 1.6 else '#glow')
    for x, z in ((-7, 12), (7, 12), (-7, 17), (7, 17)): g.set(x, Y + 1, z, 'polished_blackstone_wall'); g.set(x, Y + 2, z, 'polished_blackstone_wall'); g.set(x, Y + 3, z, lan('soul_lantern'))
    # the guns: in the wall all round, on the towers, two long ones on the gate house
    for z in range(-16, 17, 4):
        for s in (-1, 1):
            x = round(math.sqrt((RW + 2) ** 2 - z * z)); port(k, M, s * x, Y + 4, z, s)
    for t in (0, 1, 2, 3, 4, 5, 6, 7):
        a = math.tau * (t + .5) / 8; x, z = math.cos(a) * (RW + 6), math.sin(a) * (RW + 6); M['up'].append([round(x, 1) + .5, Y + 12.5, round(z, 1) + .5])
        for i in range(3, 6): g.set(round(math.cos(a) * (RW + i)), Y + 11, round(math.sin(a) * (RW + i)), WL % ('low', 'low', 'low', 'false', 'low'))
    for s in (-1, 1):
        for z in range(RW - 3, RW + 16): g.set(s * 4, Y + 15, z, 'polished_blackstone' if z < RW + 5 else 'polished_deepslate' if z % 6 else 'amethyst_block'); (g.set(s * 4, Y + 14, z, PB) if z < RW + 5 else None)
        for z in range(RW - 3, RW + 4): g.set(s * 4 - 1, Y + 15, z, '#steel'); g.set(s * 4 + 1, Y + 15, z, '#steel'); g.set(s * 4, Y + 16, z, '#steel')
        M.setdefault('main', []).append([s * 4 + .5, Y + 15.5, RW + 17.])
    for x, z in ((0, 0), (-8, -8), (8, 8)): M['under'].append([x + .5, Y - 30., z + .5])
    M['jets'] = []
    M['helm'] = [.5, Y + 14, RW + .5]
    for t in range(0, 12):
        a = math.tau * t / 12 + .2; M['crew'].append([round(math.cos(a) * RW, 1) + .5, Y + 9, round(math.sin(a) * RW, 1) + .5]) if abs(math.degrees(a) - 90) > 20 else None
    M['lengths'] = [[.5, Y - 30, 3.5, 14, 16], [.5, Y - 16, .5, 34, 13]] + [[sx * 13.5 + .5, Y - 4, sz * 13.5 + .5, 26, 15] for sx in (-1, 1) for sz in (-1, 1)] + [[.5, Y, -4.5, 18, 14], [.5, Y + 14, -4.5, 13, 10], [.5, Y + 24, -4.5, 9, 22], [.5, Y, RW + .5, 11, 15], [.5, Y - 2, RW + 9.5, 8, 4], [.5, Y, -RW + .5, 16, 12]]
    return k, M


# ---------------------------------------------------------------------------------------------------------------------- 艦載機
def plane(A):
    """The kingdom's little aircraft, a biplane: white cloth and blue tips, a copper nose, wires between its wings, a tail. (Drawn at twice the size it flies at.)"""
    k = A.H('skyship', 841); g = k.g; M = marks(); c = 'white_wool'; b = 'blue_wool'; P = 'dark_oak_planks'
    for n, v in dict(c=c, b=b).items(): k.roles[n] = ([v], {})
    for z in range(0, 13):
        w = 1 if 4 <= z <= 10 else 0
        for x in range(-w, w + 1): g.set(x, 3, z, 'waxed_oxidized_cut_copper' if z > 9 else c); g.set(x, 2, z, P if z < 10 else 'waxed_oxidized_cut_copper') if z > 2 else None
        if 4 <= z <= 9: g.set(0, 4, z, AIR if z in (5, 6) else c)
    g.set(0, 4, 7, 'light_blue_stained_glass_pane[east=true,north=false,south=false,waterlogged=false,west=true]'); g.set(0, 4, 10, 'waxed_oxidized_cut_copper'); g.set(0, 3, 13, GOLD)
    for x in range(-8, 9):
        for z in (7, 8, 9): m = b if abs(x) > 6 else c; g.set(x, 2, z, m) if abs(x) < 8 or z != 7 else None; g.set(x, 6, z + 1, m) if abs(x) < 8 or z != 7 else None
    for x in (-6, -3, 3, 6):
        for y in (3, 4, 5): g.set(x, y, 8, 'dark_oak_fence' if abs(x) == 6 else 'iron_bars')
    for s in (-1, 1): g.set(s, 5, 8, 'dark_oak_fence'); g.set(s, 4, 8, 'dark_oak_fence'); g.set(s, 1, 9, 'dark_oak_fence'); g.set(s, 0, 9, 'black_wool'); g.set(s * 2, 1, 7, 'iron_block')
    for x in range(-3, 4): g.set(x, 3, 0, b if abs(x) == 3 else c); g.set(x, 3, 1, b if abs(x) == 3 else c)
    for y in (4, 5): g.set(0, y, 0, b); g.set(0, y, 1, c)
    M['wheels'].append(dict(at=[.5, 3.5, 14.2], r=2.6, blades=2, axis='z', s=1)); M['helm'] = [.5, 3.4, 5.6]; M['up'] = [[-2.5, 3.5, 12.], [3.5, 3.5, 12.]]; M['under'] = [[.5, 1., 7.5]]
    M['lengths'] = [[.5, 0, 6.5, 9, 6]]
    return k, M


def dark_plane(A):
    """The dark one's: a black blade with its wings swept back, violet glass for an eye of a cockpit, two burning pipes."""
    k = A.H('skyship', 842); g = k.g; M = marks(); PB, S_ = 'black_wool', 'polished_deepslate'
    for z in range(0, 15):
        w = 1 if z < 9 else 0
        for x in range(-w, w + 1): g.set(x, 3, z, S_ if z > 8 or x else PB); g.set(x, 2, z, PB) if z < 11 else None
    for z in (7, 8, 9): g.set(0, 4, z, 'purple_stained_glass')
    for z in (3, 4, 5, 6): g.set(0, 4, z, PB)
    for q in range(2, 10):
        for s in (-1, 1):
            z = 9 - q; [g.set(s * q, 3, z + a, 'purple_wool' if q == 9 or a == 3 else PB) for a in range(0, 4 - (q > 7))]
    for s in (-1, 1): g.set(s * 9, 4, 0, 'purple_wool'); g.set(s * 9, 4, 1, 'purple_wool'); g.set(s * 2, 2, 3, S_); g.set(s * 2, 2, 2, S_); g.set(s * 2, 2, 1, 'shroomlight'); g.set(s * 4, 2, 6, 'amethyst_block'); g.set(s * 4, 2, 5, S_)
    for y in (4, 5): g.set(0, y, 0, 'purple_wool' if y == 5 else PB); g.set(0, y, 1, PB)
    M['jets'] = [[-1.5, 2.5, .5], [2.5, 2.5, .5]]; M['helm'] = [.5, 3., 6.6]; M['up'] = [[-3.5, 2.5, 8.], [4.5, 2.5, 8.]]; M['under'] = [[.5, 1., 6.5]]; M['lengths'] = [[.5, 1, 6.5, 9, 5]]
    return k, M


GREAT = dict(carrier=('folk', carrier), dark_carrier=('dark', dark_carrier), dark_fort=('dark', dark_fort), plane=('folk', plane), dark_plane=('dark', dark_plane))


def made(n):
    import grandkit, grandlook
    grandkit.Big.set = FG.free; c_, f = GREAT[n]; P = dict(grandlook.LAND[c_]); P['dir'] = c_; P.setdefault('dark', c_ == 'dark'); A = OF[c_](P); k, M = f(A); k.dir = n; k.start = None; k.gate = None
    k.paint(); k.turn_corners(); connect(k.g); k.done = True
    for c, s in list(k.g.c.items()):
        if s == AIR or s.replace('minecraft:', '').startswith('light['): k.g.c.pop(c)
    return k, M


if __name__ == '__main__':
    out = sys.argv[1]
    for n in sys.argv[2:] or GREAT:
        k, M = made(n); lo, hi = k.bounds(); s = k.save(out); mv = lambda p: [round(p[i] - lo[i], 2) for i in range(3)] + list(p[3:])
        J = {q: [mv(p) for p in v] if q in ('side', 'under', 'up', 'crew', 'smoke', 'jets', 'main', 'deck') else mv(v) if q in ('helm', 'land') else [dict(w, at=mv(w['at'])) for w in v] if q == 'wheels' else v for q, v in M.items() if q not in ('lengths', 'lamps')}; J['size'] = list(s[:3])
        zs = [c[2] for c in k.g.c]; fort = n == 'dark_fort'; deck = dict(carrier=30, dark_carrier=23, dark_fort=31, plane=3, dark_plane=3)[n]
        J['mid'] = [round(-lo[0] + .5, 1), round(-lo[1] + deck, 1), round(-lo[2] + .5, 1) if fort else round((min(zs) + max(zs) + 1) / 2 - lo[2], 1)]
        J['parts'] = [mv(p[:3]) + p[3:] for p in M['lengths']]; J['dock'] = [0, 0, 0]
        json.dump(J, open(os.path.join(out, 'growth', n, 'skyship.json'), 'w'), separators=(',', ':')); print(n, s, 'blocks', len(k.g.c), 'guns', len(J['side']), len(J['up']), len(J['under']), len(J.get('main', [])), 'crew', len(J['crew']), 'parts', len(J['parts']))
