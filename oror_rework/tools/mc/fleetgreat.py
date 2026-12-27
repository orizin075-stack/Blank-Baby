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


# ---------------------------------------------------------------------------------------------------------------------- 王国の空母
def carrier(A):
    """The kingdom's carrier: white sides with a blue belt, copper below; between the hull and the flight deck a hangar open to both sides, arch after arch, lit within; the deck runs from end to end with its lines, its lights,
    two lifts and two catapults, a landing deck set at a slant over the left side; on the right the island: bridge, funnel, mast and a slate spire."""
    k = A.H('skyship', 811); g = k.g; M = marks(); L = 84
    for n, v in dict(white='smooth_quartz', trimw='quartz_bricks', green='waxed_oxidized_cut_copper', steel='polished_andesite', deck='gray_concrete', belt='blue_concrete', cloth='white_concrete', line='white_concrete').items(): k.roles[n] = ([v], {})
    h = Hull(k, L, 9, 12, 12, 3.0, .30, .84, (.55, .35), (0, 0), .0, planks='#cloth', wale='#belt', under='#green', rail='#white', rib=0).shell()
    Y = 19                                                                       # the flight deck
    # plates in the hull's side: thin seams, port holes, a gold line under the hangar
    for z in range(4, L - 6):
        for s in (-1, 1):
            e = h.edge(z, 10); g.set(s * e, 10, z, 'light_blue_stained_glass' if z % 4 == 2 else '#cloth') if e > 2 else None
            e = h.edge(z, 7)
            if z % 9 == 0:
                for y in range(3, 11):
                    q = h.edge(z, y)
                    if q > 1 and y not in (8,): g.set(s * q, y, z, '#white')
    # the hangar: a floor, piers, arches to both sides, lamps, crates within
    for z in range(1, L - 5):
        e = min(9, max(3, h.edge(z)))
        for x in range(-e, e + 1): g.set(x, 12, z, '#steel' if abs(x) in (0, e) else '#floor')
        for s in (-1, 1):
            u = z % 7
            for y in range(13, Y):
                if u == 0: g.set(s * e, y, z, '#trimw' if y < Y - 1 else '#white')
                elif y == Y - 1 or (y == Y - 2 and u in (1, 6)): g.set(s * e, y, z, '#white')
                elif y == 13: g.set(s * e, y, z, 'iron_bars')
            if u == 0: g.set(s * (e - 1), Y - 2, z, lan('lantern', True)); g.set(s * (e - 1), Y - 1, z, '#white')
        if z % 7 == 0:
            for x in range(-e, e + 1): g.set(x, Y - 1, z, '#green')
    for z in (0, L - 5):                                                         # its ends: a wall with a great door
        e = 7 if z == 0 else 5
        for x in range(-e, e + 1):
            for y in range(13, Y): g.set(x, y, z, AIR if abs(x) < e - 1 and y < Y - 1 and z == 0 else '#trimw' if abs(x) == e else '#white')
    for z in range(8, L - 14, 14):                                               # what stands in it
        for s in (-1, 1):
            for a, b, y, m in ((6, 0, 13, 'barrel[facing=up,open=false]'), (6, 1, 13, 'barrel[facing=up,open=false]'), (6, 0, 14, 'barrel[facing=up,open=false]'), (5, 2, 13, 'iron_block'), (6, 3, 13, 'waxed_copper_block')): g.set(s * a, y, z + b, m) if h.edge(z + b) > 7 else None
    # the flight deck
    def out(z):                                                                  # how far it reaches to the right and to the left
        r = 11 if z < L - 12 else 11 - round((z - L + 12) * .42); l = r
        if 16 <= z <= 62: l = max(l, 11 + min(5, (z - 16) // 2, (62 - z) // 2))
        return r, l
    Z0, Z1 = -4, L + 4
    for z in range(Z0, Z1 + 1):
        r, l = out(z)
        for x in range(-l, r + 1):
            e = x in (-l, r) or z in (Z0, Z1)
            g.set(x, Y, z, '#white' if e else '#deck'); g.set(x, Y - 1, z, '#belt' if e else '#green') if e or abs(x) > 8 and z % 7 == 0 else None
        if z % 5 == 0: g.set(r, Y, z, LIGHT); g.set(-l, Y, z, LIGHT)
        if z % 7 == 0:                                                           # brackets under what overhangs
            for s, w in ((1, r), (-1, l)):
                b = min(9, max(3, h.edge(max(0, min(L - 6, z)))))
                for q in range(b + 1, w): g.set(s * q, max(13, Y - 2 - (w - 1 - q)), z, '#white')
    # its lines: the middle, dashed; the slanted landing deck between two white ones; numbers' bars at the stern; the catapults' rails
    for z in range(Z0 + 3, Z1 - 1):
        if z % 6 < 3 and z > 60: g.set(0, Y, z, '#line')
        x = 4 - round((z - Z0) * .20)
        if z < 62: g.set(x - 6, Y, z, '#line'); g.set(x + 5, Y, z, '#line'); g.set(x, Y, z, 'yellow_concrete') if z % 6 < 4 else None
    for x in (-3, 3):
        for z in range(56, Z1 - 1): g.set(x, Y, z, '#steel' if z % 8 else 'iron_block')
        g.set(x, Y + 1, 56, slab('polished_blackstone'))
    for z in range(8, 20, 4):
        for x in range(-4 - z // 6, 8 - z // 6): g.set(x, Y, z, 'polished_blackstone' if x % 5 else 'iron_block')     # the wires' line
    for x0, z0 in ((5, 24), (5, 46)):                                            # the lifts, framed in yellow
        for a in range(0, 6):
            for b in range(0, 9): g.set(x0 + a, Y, z0 + b, 'yellow_concrete' if a in (0, 5) or b in (0, 8) else 'smooth_stone')
    for z in (Z0 + 1, Z0 + 2): [g.set(x, Y, z, '#line') for x in range(-9, 10) if x % 4 in (0, 1)]
    # galleries under the deck's edge: anti-aircraft guns, four and four, nets
    for s in (-1, 1):
        for z in (6, 18, 40, 66):
            r, l = out(z); w = (r if s > 0 else l) + 1
            for b in range(-2, 3):
                for a in range(0, 4): g.set(s * (w + a), Y - 2, z + b, '#white' if a == 3 or abs(b) == 2 else '#steel')
                g.set(s * (w + 3), Y - 1, z + b, 'iron_bars'); g.set(s * w, Y - 2, z + b, '#white')
            for a in (1, 2): g.set(s * (w + a), Y - 1, z - 2, 'iron_bars'); g.set(s * (w + a), Y - 1, z + 2, 'iron_bars')
            g.set(s * (w + 1), Y - 1, z, '#green'); g.set(s * (w + 1), Y, z, 'polished_blackstone'); g.set(s * (w + 2), Y, z, WL % ('low', 'none', 'none', 'false', 'low')); g.set(s * (w + 3), Y + 1, z, 'end_rod[facing=%s]' % FACE[s]); M['up'].append([s * (w + 4.) + .5, Y + 1.5, z + .5])
        for z in (26, 33, 47, 54): port(k, M, s * h.edge(z, 10), 9, z, s)
    # the island
    X0, X1 = 8, 13
    for x in range(9, 15):
        for z in range(28, 46): g.set(x, Y, z, '#white'); g.set(x, Y - 1, z, '#belt' if x == 14 or z in (28, 45) else '#green')
    for z in range(29, 45, 3): [g.set(q, Y - 2 - (13 - q), z, '#white') for q in range(10, 14)]
    storey(k, X0 + 1, 30, X1, 43, Y, 5, '#trimw', '#white', 'light_blue_stained_glass', 3, sill='#belt', doors='', head='#white')
    storey(k, X0 + 1, 32, X1, 40, Y + 6, 4, '#trimw', '#white', 'light_blue_stained_glass', 2, sill='#belt', doors='s', head='#white')
    for x in range(X0, X1 + 2):                                                  # the bridge, wider than what bears it, glazed forward
        for z in range(35, 44):
            y = Y + 11; e = x in (X0, X1 + 1) or z in (35, 43); g.set(x, y, z, '#belt' if e else '#floor')
            for v in (1, 2, 3): g.set(x, y + v, z, ('#white' if v == 1 or z == 35 or (x in (X0, X1 + 1) and z in (35, 43)) else 'light_blue_stained_glass') if e else AIR)
            g.set(x, y + 4, z, '#white' if e else '#green')
    M['helm'] = [X0 + 3.5, Y + 12, 41.5]
    for x in range(X0 + 1, X1 + 1):
        for z in (29, 44): g.set(x, Y + 6, z, slab('smooth_quartz'))
    for i in range(0, 8):                                                        # a steep hipped roof of slate, its foot flared
        r = (4, 3, 2, 2, 1, 1, 1, 0)[i]
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if abs(a) + abs(b) <= r * 1.6 + .4 and abs(a) <= 3: g.set(11 + a, Y + 16 + i, 39 + b, 'deepslate_tiles')
    g.set(11, Y + 24, 39, GOLD); g.set(11, Y + 25, 39, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for v in range(1, 12):                                                       # the funnel, raked, a blue band about it
        for a in range(-2, 3):
            for b in range(-2, 3):
                if 1.3 < math.hypot(a, b) <= 2.4: g.set(11 + a, Y + 5 + v, 32 + b - v // 4, 'black_concrete' if v > 9 else '#belt' if v in (6, 7) else '#white')
    M['smoke'] = [[11.5, Y + 18, 29.5]]
    for v in range(0, 10): g.set(11, Y + 11 + v, 34, 'iron_bars' if v % 3 else '#white')     # the mast
    for q in range(-2, 3): g.set(11 + q, Y + 17, 34, 'iron_bars'); g.set(11, Y + 19, 34 + q, 'iron_bars')
    g.set(11, Y + 21, 34, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); g.set(9, Y + 16, 34, lan('lantern', True)); g.set(13, Y + 16, 34, lan('lantern', True))
    for a in range(0, 5): [g.set(11, Y + 20 - b, 33 - a, '#belt' if b != 1 else GOLD) for b in range(0, 3)]
    # the wheels that hold her, on brackets below the deck; two that drive her
    for s in (-1, 1):
        for i, z in enumerate((12, 38, 64)):
            X = 19 if h.edge(z) > 6 else 17
            for q in range(6, X - 5): g.set(s * q, 8, z, '#white'); g.set(s * q, 7, z, '#green'); g.set(s * q, 8, z + 1, '#white') if q % 2 else None
            strut(g, (s * 7, 3, z), (s * (X - 7), 7, z), '#white'); lift(k, M, s * X, 8, z, 5.6, '#white', '#green', GOLD, s if i % 2 else -s)
        pod(k, M, s, 1, 6, 4, 4.4, body='#white', cone='#green', arm='#white')
    # her bow: a spar of copper; the crest; the keel's lamps
    for i in range(0, 7): [g.set(x, 11 - i // 2, L - 1 + (6 - i) // 2, '#green') for x in ((-1, 0, 1) if i < 3 else (0,))]
    for z in range(8, 70, 10): g.set(0, math.floor(h.keel(z)) - 3, z, lan('lantern', True))
    for z in (30, 36): M['under'].append([.5, h.keel(z) - 3., z + .5]); [g.set(x, math.floor(h.keel(z)) - 1, z, trap('iron', 'north', 'top')) for x in (-1, 1)]
    # three aircraft on her deck, their wings folded back is asking too much of blocks: they stand aslant beside the lifts
    for x, z in ((-11, 24), (-11, 33), (-11, 42)): parked(g, x, Y + 1, z, ('white_wool', 'blue_wool', 'waxed_oxidized_copper'))
    for x, z in ((-6, 12), (4, 16), (7, 34), (-6, 50), (6, 58), (-5, 66), (3, 70), (0, 6)): M['crew'].append([x + .5, Y + 1, z + .5])
    M['deck'] = [[.5, Y + 2., 48.], [.5, Y + 2., Z1 - 1.]]; M['land'] = [4.5, Y + 2., Z0 + 1.]
    M['lengths'] = [[.5, 1, 10.5, 15, 12], [.5, 1, 26.5, 18, 12], [.5, 1, 42.5, 18, 12], [.5, 1, 58.5, 17, 12], [.5, 4, 73.5, 13, 9]] + [[.5, 13, z, 23, 7] for z in (6.5, 28.5, 50.5, 72.5)] + [[11.5, Y + 1, 36.5, 9, 16], [19.5, 6, 38.5, 14, 4], [-18.5, 6, 38.5, 14, 4]]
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
    """Two black hulls like blades, side by side; between and over them the deck, which comes out of a mouth lit from within; astride it a gate of three spires, under which her aircraft leave; violet crystals along both keels,
    a rail of thorns of iron at her edges, great guns on the hulls' shoulders."""
    k = A.H('skyship', 821); g = k.g; M = marks(); L = 80; PB, DB = 'polished_blackstone_bricks', 'deepslate_bricks'
    for n, v in dict(tile='deepslate_tiles', steel='polished_deepslate', edge='polished_blackstone', deck='black_concrete', glow='purple_stained_glass').items(): k.roles[n] = ([v], {})
    W = 13; Y = 15                                                               # how far apart the hulls lie; the deck
    def hw(z):                                                                   # a hull's half breadth
        t = z / L
        return 5.2 * (min(1, .55 + t * 1.6) if t < .28 else 1 if t < .5 else max(0., 1 - ((t - .5) / .5) ** 1.5))
    kl = lambda z: 2 + 7 * max(0, (z / L - .62) / .38) ** 1.5 + 4 * max(0, (.16 - z / L) / .16)
    for s in (-1, 1):
        for z in range(0, L + 1):
            w, lo = hw(z), kl(z)
            for y in range(math.floor(lo), Y + 1):
                v = (y - lo) / max(1., Y - lo); q = max(.4, w * min(1., .25 + 1.25 * v))
                for x in range(-6, 7):
                    if abs(x) > q + .1: continue
                    skin = abs(x) + 1 > q + .1 or y <= lo + 1 or z in (0, L) or abs(x) > hw(z + 1) * min(1., .25 + 1.25 * v) + .1
                    if y == Y: g.set(s * W + x, y, z, PB if skin else '#steel')
                    elif skin: g.set(s * W + x, y, z, PB if y in (Y - 1, Y - 5) else '#steel' if y > Y - 5 else '#tile')
            if 6 < z < 62 and z % 6 in (2, 3, 4):                                # light in the seam
                q = max(1, round(w * min(1., .25 + 1.25 * (Y - 5 - lo) / max(1, Y - lo)))); g.set(s * (W + q), Y - 5, z, 'amethyst_block' if z % 6 == 3 else '#glow')
        for z in range(10, 62, 5): x = W + math.floor(hw(z) + .1); port(k, M, s * x, Y - 2, z, s)
        for z, r, n in ((12, 1.8, -7), (20, 2.4, -10), (30, 3., -13), (40, 2.4, -10), (49, 1.8, -7)): shard(g, s * W, math.floor(kl(z)), z, r, n, (0, .04 * (28 - z) / 6), lambda i, a, b: 'amethyst_block' if (a + b + i) % 4 else '#glow' if a or b else 'shroomlight')
        turret(k, M, 60, Y + 1, PB, '#steel', 'amethyst_block', 3, 5, x=s * W); turret(k, M, 8, Y + 1, PB, '#steel', 'amethyst_block', 3, 5, x=s * W, way=-1)
        # the engines astern
        for y0 in (Y - 4,):
            for a in range(-3, 4):
                for b in range(-3, 4):
                    q = math.hypot(a, b)
                    if q <= 3.2:
                        for z in range(-4, 1): g.set(s * W + a, y0 + b, z, (PB if z == -4 else '#steel') if q > 2.1 else ('magenta_stained_glass' if z == -2 else 'shroomlight' if z == -1 else AIR))
            M.setdefault('jets', []).append([s * W + .5, y0 + .5, -4.5])
    # the deck between: from the mouth to well before the bows, narrowing in steps; a runway of light in it
    for z in range(4, L + 9):
        w = 8 if z < 66 else 8 - (z - 66) // 4
        for x in range(-w, w + 1):
            e = abs(x) == w; g.set(x, Y, z, PB if e else '#deck'); g.set(x, Y - 1, z, '#tile' if (e or z % 6 == 0 or x == 0) else AIR)
            if e and z % 3 == 0: g.set(x, Y + 1, z, 'iron_bars' if z % 6 else '#edge')
        if z % 4 == 0 and z > 20: [g.set(x, Y, z, 'magenta_stained_glass') for x in (-w + 2, w - 2)]; [g.set(x, Y - 1, z, 'shroomlight') for x in (-w + 2, w - 2)]
        if z % 7 in (0, 1, 2) and z > 26: g.set(0, Y, z, 'purple_concrete')
        if z % 6 == 0 and z < 62: strut(g, (-W + 4, Y - 3, z), (0, Y - 5, z), PB); strut(g, (W - 4, Y - 3, z), (0, Y - 5, z), PB); g.set(0, Y - 4, z, PB); g.set(0, Y - 3, z, PB); g.set(0, Y - 2, z, PB)
    # the hangar astern with its mouth, and the gate over it
    H_ = 9
    for z in range(4, 25):
        for x in range(-9, 10):
            r = 9; top = H_ - round(max(0, abs(x) - 5) * .9)
            for v in range(1, top + 1):
                e = v == top or abs(x) == 9 or z == 4 or v >= top - 1 and abs(x) > 5
                g.set(x, Y + v, z, (PB if z % 5 == 4 or v == 1 else '#tile' if v == top else '#wall') if e else AIR)
            if abs(x) < 7 and z % 5 == 0 and z < 23: g.set(x, Y + top - 1, z, PB); (g.set(x, Y + top - 2, z, 'shroomlight') if abs(x) in (0, 4) else None)
        if z % 5 in (1, 2, 3):
            for s in (-1, 1): [g.set(s * 9, Y + v, z, '#glow') for v in (3, 4)]
        if z % 5 == 4:                                                           # ribs over its roof, a rod on each
            for x in range(-9, 10): g.set(x, Y + H_ + 1 - round(max(0, abs(x) - 5) * .9), z, PB)
            g.set(0, Y + H_ + 2, z, '#edge'); g.set(0, Y + H_ + 3, z, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        else: g.set(0, Y + H_ + 1, z, 'amethyst_block')
    for x in range(-9, 10):                                                      # the mouth's own arch, toothless, moulded in three steps
        for i, m in enumerate((PB, '#edge', 'amethyst_block')):
            top = H_ + 2 - i - round(max(0, abs(x) - 4) * .9)
            if top > 0 and (abs(x) <= 9 - i): g.set(x, Y + top, 25, m) if i < 2 else None
        for v in range(1, H_ + 3 - round(max(0, abs(x) - 4) * .9)): (g.set(x, Y + v, 25, PB) if abs(x) >= 8 else None)
    for s in (-1, 1):                                                            # the gate: towers on the hulls, a bridge from one to the other, three spires
        for v in range(1, 25):
            for a in range(-3, 4):
                for b in range(-3, 4):
                    e = max(abs(a), abs(b)); c = abs(a) + abs(b)
                    if c > 5: continue
                    skin = e == 3 or c == 5; g.set(s * W + a, Y + v, 30 + b, ('#glow' if (a == 0 or b == 0) and v % 8 in (3, 4, 5) else PB if v % 8 == 0 or c == 5 else '#wall') if skin else AIR)
            if v < 14 and v % 1 == 0: [g.set(s * (W + 4), Y + v, 30 + b, PB) for b in (0,) if v < 12]
        for a in range(-4, 5):
            for b in range(-4, 5):
                if abs(a) + abs(b) <= 6 and max(abs(a), abs(b)) == 4 or abs(a) + abs(b) == 7 and max(abs(a), abs(b)) == 4: g.set(s * W + a, Y + 24, 30 + b, PB); g.set(s * W + a, Y + 25, 30 + b, '#edge') if (a + b) % 2 == 0 else None
        needle(g, s * W, Y + 25, 30, 3.4, 20, '#tile', 'purple_stained_glass')
    for z in range(27, 34):
        for x in range(-W + 3, W - 2):
            lift_ = round(5 - (abs(x) / 10) ** 2 * 5); y = Y + 12 + lift_                          # an arch of a bridge
            g.set(x, y, z, PB if z in (27, 33) else '#tile'); g.set(x, y + 1, z, '#wall' if z in (27, 33) else '#floor')
            for v in (2, 3, 4): g.set(x, y + v, z, ('#glow' if x % 3 and v < 4 else PB) if z in (27, 33) else AIR)
            g.set(x, y + 5, z, '#tile' if z not in (27, 33) else PB); (g.set(x, y + 6, z, '#edge') if z in (27, 33) and x % 2 == 0 else None)
    needle(g, 0, Y + 23, 30, 3., 24, '#tile', 'purple_stained_glass'); [g.set(a, Y + 22, 30 + b, PB) for a in range(-3, 4) for b in range(-3, 4)]
    for s in (-1, 1):                                                            # banners of cloth down the gate
        for v in range(0, 9): [g.set(s * 6 + a, Y + 14 - v, 34, 'purple_wool' if abs(a) else 'magenta_wool') for a in (-1, 0, 1) if v < 8 or a == 0]
    M['helm'] = [.5, Y + 18, 31.5]; M['deck'] = [[.5, Y + 2., 30.], [.5, Y + 2., L + 6.]]; M['land'] = [.5, Y + 2., L + 6.]
    for x, z in ((-4, 28), (4, 28), (-5, 44), (5, 44), (-5, 56), (5, 56), (-W, 44), (W, 44), (-W, 20), (W, 20)): M['crew'].append([x + .5, Y + 1, z + .5])
    for s in (-1, 1): M['under'] += [[s * 2 + .5, Y - 6., z + .5] for z in (36, 44)]
    for x, z in ((-4, 13), (4, 13), (-4, 20), (4, 20)): parked(g, x, Y + 1, z, ('black_wool', 'purple_wool', 'amethyst_block'))
    M['lengths'] = [[s * W + .5, 2, z, 11, 14] for s in (-1, 1) for z in (12.5, 34.5, 54.5)] + [[.5, Y - 5, z, 17, 6] for z in (40.5, 62.5)] + [[.5, Y, 14.5, 19, 10]] + [[s * W + .5, Y + 1, 30.5, 8, 30] for s in (-1, 1)] + [[.5, Y + 12, 30.5, 9, 24]]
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
        zs = [c[2] for c in k.g.c]; fort = n == 'dark_fort'; deck = dict(carrier=20, dark_carrier=16, dark_fort=31, plane=3, dark_plane=3)[n]
        J['mid'] = [round(-lo[0] + .5, 1), round(-lo[1] + deck, 1), round(-lo[2] + .5, 1) if fort else round((min(zs) + max(zs) + 1) / 2 - lo[2], 1)]
        J['parts'] = [mv(p[:3]) + p[3:] for p in M['lengths']]; J['dock'] = [0, 0, 0]
        json.dump(J, open(os.path.join(out, 'growth', n, 'skyship.json'), 'w'), separators=(',', ':')); print(n, s, 'blocks', len(k.g.c), 'guns', len(J['side']), len(J['up']), len(J['under']), len(J.get('main', [])), 'crew', len(J['crew']), 'parts', len(J['parts']))
