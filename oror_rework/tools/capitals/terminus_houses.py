"""The houses of the Citadel of the End.

Everything here grows upward from a small foot: a stem of end stone or obsidian, storeys that come out over it on a flaring corbel, a tall slender roof whose sides curve in like a petal. Plans are eight-sided or round, so a street
of them bends as it likes. The country is ivory, violet and black; its light is cold (rods, froglight of pearl, amethyst). Within, one stair turns about a post from the ground to the roof."""
import math

from kit3 import *  # noqa: F401,F403
from rooms3 import Rooms

BASE = dict(wood='purpur_block', post='end_stone_brick_wall', top='heavy_weighted_pressure_plate[power=0]', seat='purpur_block', carpet=('purple', 'magenta'), glow='pearlescent_froglight[axis=y]', metal='obsidian', pot='decorated_pot[cracked=false,facing=north,waterlogged=false]', bed='purple', stone='end_stone_bricks', trim='chiseled_quartz_block',
            glasses=['purple', 'magenta', 'white', 'light_blue'], goods=['amethyst_block', 'purpur_pillar[axis=y]', 'crying_obsidian', 'quartz_block', 'end_stone'], loot='chests/end_city_treasure', candle='purple')
# foot, body, rib, sill (the strings), panel, glass, roof, ridge, floor
STYLE = dict(
    pearl=dict(foot='end_stone_bricks', body='smooth_quartz', rib='purpur_pillar[axis=y]', sill='purpur_block', panel='pink_terracotta', glass='magenta_stained_glass', roof='purpur_block', ridge='end_stone_bricks', floor='purpur_block', T=dict(BASE, carpet=('magenta', 'white'), bed='magenta')),
    homes=dict(foot='obsidian', body='obsidian', rib='polished_deepslate', sill='purpur_block', panel='crying_obsidian', glass='purple_stained_glass', roof='polished_blackstone_bricks', ridge='purpur_block', floor='end_stone_bricks', T=dict(BASE, seat='end_stone_bricks', wood='end_stone_bricks')),
    works=dict(foot='polished_deepslate', body='end_stone_bricks', rib='waxed_oxidized_cut_copper', sill='obsidian', panel='waxed_oxidized_copper', glass='cyan_stained_glass', roof='waxed_oxidized_cut_copper', ridge='obsidian', floor='polished_deepslate', T=dict(BASE, goods=['raw_iron_block', 'iron_block', 'waxed_oxidized_copper', 'amethyst_block', 'obsidian'], loot='chests/village/village_weaponsmith', carpet=('cyan', 'gray'), bed='cyan', wood='waxed_oxidized_cut_copper')),
    academy=dict(foot='polished_diorite', body='calcite', rib='amethyst_block', sill='smooth_quartz', panel='purple_terracotta', glass='light_blue_stained_glass', roof='purple_terracotta', ridge='smooth_quartz', floor='smooth_quartz', T=dict(BASE, seat='quartz_block', wood='smooth_quartz', carpet=('light_blue', 'purple'), bed='light_blue', loot='chests/stronghold_library')),
    guard=dict(foot='obsidian', body='end_stone_bricks', rib='obsidian', sill='polished_blackstone', panel='black_terracotta', glass='white_stained_glass', roof='obsidian', ridge='end_stone_bricks', floor='polished_blackstone', T=dict(BASE, goods=['iron_block', 'obsidian', 'target', 'crying_obsidian'], carpet=('black', 'purple'), bed='black')),
    port=dict(foot='end_stone_bricks', body='white_concrete', rib='prismarine_bricks', sill='dark_prismarine', panel='light_blue_terracotta', glass='light_blue_stained_glass', roof='dark_prismarine', ridge='sea_lantern', floor='prismarine_bricks', T=dict(BASE, wood='prismarine_bricks', seat='dark_prismarine', carpet=('light_blue', 'white'), bed='white')),
)
STYLE['ivory'] = dict(foot='polished_diorite', body='end_stone_bricks', rib='smooth_quartz', sill='smooth_quartz', panel='white_terracotta', glass='purple_stained_glass', roof='purpur_block', ridge='smooth_quartz', floor='end_stone_bricks', T=dict(BASE, seat='end_stone_bricks', wood='smooth_quartz', carpet=('white', 'purple'), bed='white'))
STYLE['violet'] = dict(foot='end_stone_bricks', body='purpur_block', rib='end_stone_bricks', sill='end_stone_bricks', panel='magenta_terracotta', glass='white_stained_glass', roof='obsidian', ridge='end_stone_bricks', floor='smooth_quartz', T=dict(BASE, carpet=('white', 'magenta'), bed='magenta'))
KINDS = dict(ivory=['home', 'sleep', 'study', 'home'], violet=['tavern', 'home', 'shop', 'sleep'], pearl=['shop', 'shop', 'home', 'sleep'], homes=['home', 'home', 'sleep', 'study'], works=['forge', 'store', 'home', 'forge'], academy=['study', 'alchemy', 'study', 'sleep'], guard=['arms', 'arms', 'store', 'hall'], port=['store', 'tavern', 'home', 'sleep'])


def oct8(r): return lambda x, z: min(r - max(abs(x), abs(z)), (r * 1.4142 - abs(x) - abs(z)) / 1.4142 + .35)
def round8(r): return lambda x, z: r + .4 - math.hypot(x, z)


def spiral(d, y0, y1, b, post, floors):
    """One stair about a post, half a block to a step."""
    W = [(1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1)]
    for y in range(y0, y1 + 4):
        for a, c in W: d.set(a, y, c, 'air') if y <= y1 + 3 else None
    for i in range((y1 - y0 + 1) * 2):
        a, c = W[i % 8]; d.set(a, y0 + i // 2, c, sb(b, 'bottom' if i % 2 == 0 else 'top'))
    for y in range(y0, y1 + 1): d.set(0, y, 0, post)
    d.set(0, y1 + 1, 0, 'pearlescent_froglight[axis=y]')


def tower(quarter, r, floors, plan='oct', stem_=1, flare=2, roof='petal', seed=0, high=5, balcony=True, rooms=None, tall=1.7):
    """r: how wide the stem is; the storeys from stem_ on stand out over it by flare. Front south; middle 0, 0."""
    P = STYLE[quarter]; d = D(seed); T = Rooms(d, P['T'], seed); shape = oct8 if plan == 'oct' else round8; Y = [0]
    for i in range(floors): Y.append(Y[-1] + (high + 1 if i == 0 else high))
    R = r + flare; kinds = rooms or KINDS[quarter]
    def disc_(q, y, f, m=0):
        t = shape(q)
        for x in range(-int(q) - 2, int(q) + 3):
            for z in range(-int(q) - 2, int(q) + 3):
                e = t(x, z)
                if e >= m: s = f(x, z, e); s and d.set(x, y, z, s)
    for y in (-2, -1, 0): disc_(r + 1, y, lambda x, z, e: P['foot'])
    for i in range(floors):
        q = r if i < stem_ else R
        for y in range(Y[i], Y[i + 1]):
            v = y - Y[i]; h = Y[i + 1] - Y[i]; out = q
            if i == stem_ - 1 and i + 1 < floors and flare: out = q + max(0, flare - (h - 1 - v)) if v > 1 else q      # the corbel, curving out under the storey above
            def cell(x, z, e):
                if e >= 1 + (out - q): return P['floor'] if v == 0 else 'air'
                a = math.atan2(z, x) / math.pi * 4; k = abs(a - round(a)); s = q * k * math.pi / 4
                if e >= 1: return P['panel'] if v else P['floor']
                face = abs(a % 1 - .5) < (.17 if q > 6 else .2) if plan != 'oct' else max(abs(x), abs(z)) >= out - .5 and min(abs(x), abs(z)) <= max(1, q // 3)
                diag = plan == 'oct' and not max(abs(x), abs(z)) >= out - .5
                if v == 0: return P['sill']
                if out > q: return P['rib'] if diag and abs(abs(x) - abs(z)) < 1 else P['sill'] if v == h - 1 else P['body']
                if face and 2 <= v <= h - 2: return P['glass'] if min(abs(x), abs(z)) < max(1, q // 3) or v < h - 2 else P['body']
                if diag and abs(abs(x) - abs(z)) >= 1 and q > 5 and 2 <= v <= h - 2 and (abs(abs(x) - abs(z)) <= 1.5): return P['glass']
                if face and v == 1: return P['panel']
                return P['foot'] if i == 0 and v < 2 else P['rib'] if diag and abs(abs(x) - abs(z)) < 1 or plan != 'oct' and k < .13 else P['body']
            disc_(out, y, cell)
    top = Y[-1]; disc_(R if floors > stem_ else r, top, lambda x, z, e: P['sill'] if e < 1 else P['floor']); Q = R if floors > stem_ else r
    if balcony and floors > stem_ + 1:                                  # a gallery about the second of the broad storeys
        y = Y[stem_ + 1]; t = shape(Q); t2 = shape(Q + 2)
        for x in range(-Q - 3, Q + 4):
            for z in range(-Q - 3, Q + 4):
                if t(x, z) < 0 <= t2(x, z): d.set(x, y, z, P['sill']); d.set(x, y + 1, z, wl('end_stone_bricks') if t2(x, z) < 1 and (x + z) % 2 else 'air' if t2(x, z) >= 1 else sb('end_stone_bricks')) if y else None; d.set(x, y - 1, z, P['rib']) if t2(x, z) >= 1 and (abs(x) == abs(z) or x * z == 0) else None
        for f, a, b in (('south', 0, Q), ('north', 0, -Q)): d.set(a, y + 1, b, 'air'); d.set(a, y + 2, b, 'air'); T.keep |= {(a, y + 1, b - (1 if b > 0 else -1)), (a, y + 1, b)}
    spiral(d, 1, top, 'end_stone_brick' if False else 'end_stone_bricks', P['rib'] if 'copper' not in P['rib'] else 'obsidian', floors)
    # the door, in a pointed frame that stands out
    q = r if stem_ else R
    for x in range(-2, 3):
        for y in range(1, 5):
            if abs(x) + max(0, y - 2) <= 2: d.set(x, y, q + 1, P['rib'] if abs(x) + max(0, y - 2) == 2 else 'air' if y < 3 or x else None); d.set(x, y, q, P['body'] if abs(x) + max(0, y - 2) == 2 else 'air')
        d.set(x, 0, q + 1, P['sill']); d.set(x, 0, q + 2, st('end_stone_bricks', 'north')) if abs(x) < 2 else None
    for x in (-1, 1):
        for y in (1, 2, 3): d.set(x, y, q, P['foot'])
    d.set(0, 3, q, P['T']['glow']); d.set(0, 4, q, P['body']); d.set(0, 5, q + 1, 'end_rod[facing=up]'); d.door(0, 1, q, 'south', 'warped' if quarter in ('works', 'port') else 'crimson' if quarter == 'pearl' else 'dark_oak')
    ring_ = {(a, y, b) for y in range(0, top + 4) for a in range(-2, 3) for b in range(-2, 3)}; T.keep |= ring_ | {(0, y, k) for y in (1, 2) for k in range(1, q)}
    for i in range(floors):
        w = (r if i < stem_ else R) - 1; T.fill(kinds[min(i, len(kinds) - 1)] if i < len(kinds) else d.r.choice(kinds), -w, -w, w, w, Y[i] + 1, Y[i + 1] - Y[i] - 1)
        for a, b in ((-1, -1), (1, 1)): x, z = a * max(3, w // 2 + 1), b * max(3, w // 2 + 1); d.set(x, Y[i + 1] - 1, z, lamp(True, True)) if d.get(x, Y[i + 1] - 1, z) == 'air' else None
    ROOFS[roof](d, P, Q, top, shape, tall)
    return d.done()


def petal(d, P, q, top, shape, tall):
    """Sides that curve in: broad at the eave, then steep, a rod at the point."""
    h = int(q * tall) + 3; eave = q + 2
    for k in range(h + 1):
        t = k / h; g = eave * (1 - t) ** 1.9 + .2; g2 = eave * (1 - min(1, (k + 1) / h)) ** 1.9 + .2; s = shape(g)
        for x in range(-eave - 1, eave + 2):
            for z in range(-eave - 1, eave + 2):
                e = s(x, z)
                if e < 0: continue
                if e < max(1.3, g - g2 + 1): d.set(x, top + 1 + k, z, P['sill'] if k == 0 else P['ridge'] if x * z == 0 or abs(abs(x) - abs(z)) < .5 else P['roof'])
                elif k: d.set(x, top + 1 + k, z, 'air') if d.get(x, top + 1 + k, z) is None else None
    for f, (a, b) in N4.items(): d.set(a * (eave + 0), top + 2, b * eave, P['ridge']); d.set(a * eave, top + 3, b * eave, 'end_rod[facing=up]')
    d.set(0, top + h + 2, 0, P['ridge']); d.set(0, top + h + 3, 0, 'end_rod[facing=up]')


def crown(d, P, q, top, shape, tall):
    """Eight blades about a terrace, a crystal lantern in their midst."""
    s = shape(q)
    for x in range(-q - 1, q + 2):
        for z in range(-q - 1, q + 2):
            e = s(x, z)
            if 0 <= e < 1:
                k = min(min(abs(x), abs(z)), abs(abs(x) - abs(z))); h = max(1, 7 - 2 * k) if q > 4 else 3; d.box(x, top + 1, z, x, top + h, z, P['ridge'] if k == 0 else P['roof'])
                if k == 0: d.set(x, top + h + 1, z, 'end_rod[facing=up]')
    d.set(0, top + 2, 0, P['T']['glow']); [d.set(a, top + 3, b, 'amethyst_block' if a or b else 'amethyst_block') for a, b in ((0, 0),)]; d.set(0, top + 4, 0, 'amethyst_cluster[facing=up,waterlogged=false]')


def twin(d, P, q, top, shape, tall):
    """A small second house upon the first, then the petal."""
    g = max(3, q - 3); s = shape(g); s2 = shape(q)
    for y in range(top + 1, top + 6):
        for x in range(-q, q + 1):
            for z in range(-q, q + 1):
                e = s(x, z)
                if 0 <= e < 1: d.set(x, y, z, P['rib'] if abs(abs(x) - abs(z)) < 1 else P['glass'] if y in (top + 2, top + 3, top + 4) else P['body'])
                elif e >= 1 and max(abs(x), abs(z)) > 1: d.set(x, y, z, 'air')
                elif y == top + 1 and 0 <= s2(x, z) < 1: d.set(x, y, z, 'end_stone_brick_wall' if (x + z) % 2 else sb('end_stone_bricks'))
    d.set(0, top + 1, g, 'air'); d.set(0, top + 2, g, 'air'); petal(d, P, g, top + 5, shape, tall)


ROOFS = dict(petal=petal, crown=crown, twin=twin)


def hall(quarter, w, l, floors=1, high=8, seed=0, rooms=None):
    """A long house for trade: arcades below, windows between fins above, a roof that sweeps down in two curves and turns up at the eaves. Front south, middle x 0; z 0 its front line."""
    P = STYLE[quarter]; d = D(seed); T = Rooms(d, P['T'], seed); x0, x1, z0, z1 = -(w // 2), w // 2, -l + 1, 0; Y = [0]
    for i in range(floors): Y.append(Y[-1] + high)
    top = Y[-1]
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            e = min(x - x0, x1 - x, z - z0, z1 - z); k = x if z in (z0, z1) else z
            for y in (-2, -1, 0): d.set(x, y, z, P['foot'] if y < 0 or e < 0 else P['floor'])
            if e < 0:
                if (k if z in (z0 - 1, z1 + 1) else z) % 4 == 0 and (x in (x0 - 1, x1 + 1)) != (z in (z0 - 1, z1 + 1)): d.box(x, 1, z, x, top + 1, z, P['rib'])
                continue
            for y in range(1, top + 1):
                i = next(j for j in range(floors) if y <= Y[j + 1]); v = y - Y[i]; h = high
                if e == 0: s = P['rib'] if k % 4 == 0 else P['sill'] if v == h else P['foot'] if v == 1 else P['glass'] if 2 < v < h - 1 and (k % 4 == 2 or v < h - 2) else P['body'] if v != 2 else P['panel']
                else: s = P['floor'] if v == h and y < top else 'air'
                d.set(x, y, z, s)
    c, q = (z0 + z1) / 2, (z1 - z0) / 2 + 3; H = int(q * 1.15) + 2
    for x in range(x0 - 3, x1 + 4):
        lift = max(0, abs(x) - x1 + 1) * .7
        for z in range(z0 - 3, z1 + 4):
            a = abs(z - c) / q
            if a > 1: continue
            y = H * (1 - a) ** 1.55 + lift + (1.6 * max(0, a - .82) / .18); y2 = H * (1 - max(0, a - 1 / q)) ** 1.55 + lift
            for v in range(int(y), max(int(y) + 1, int(y2) + 0)): d.set(x, top + 1 + v, z, P['ridge'] if abs(z - c) < .6 or x in (x0 - 3, x1 + 3) else P['sill'] if a > .93 else P['roof'])
            if x in (x0, x1):
                for v in range(1, int(y)): d.set(x, top + v, z, P['glass'] if abs(z - c) < 2.5 and 2 < v < H * .62 else P['body'])
            elif x0 < x < x1 and z0 < z < z1:
                for v in range(1, int(y)): d.set(x, top + v, z, 'air')
    for x in (x0 - 3, x1 + 3): d.set(x, top + H + 4, int(c), 'end_rod[facing=up]')
    for x in range(-2, 3):
        for y in range(1, 6):
            if abs(x) + max(0, y - 3) <= 2: d.set(x, y, 0, 'air'); d.set(x, y, 1, P['rib'] if abs(x) + max(0, y - 3) == 2 else 'air')
        d.set(x, 0, 1, P['sill'])
    T.keep |= {(a, 1, -b) for a in (-1, 0, 1) for b in range(0, 4)}; kinds = rooms or KINDS[quarter]
    for i in range(floors):
        T.fill(kinds[i % len(kinds)], x0 + 1, z0 + 1, x1 - 1, z1 - 1, Y[i] + 1, high - 1)
        if i + 1 < floors or True:
            if i + 1 < floors:
                for k in range(high): d.set(x1 - 2 - k, Y[i] + 1 + k, z0 + 1, st('end_stone_bricks', 'west')); [d.set(x1 - 2 - k, Y[i] + 1 + k + h, z0 + 1, 'air') for h in (1, 2, 3)]
    for x in range(x0 + 4, x1 - 2, 6): d.set(x, top - 0, round(c), P['T']['glow']); d.set(x, top + 1, round(c), 'chain[axis=y,waterlogged=false]')
    return d.done()


if __name__ == '__main__':
    import os
    from metro import City, look, table
    c = City('x', 160, 0, 220, 'end_stone'); c.H[:] = 20; c.C[:] = c.col([(0, 0, 'end_stone_bricks')]); S = os.environ.get('OUT', '/tmp/claude-0/s/744839924422/scratchpad/')
    L = [tower('pearl', 5, 3, roof='petal', seed=1), hall('pearl', 25, 15, 2, 7, 2), tower('homes', 5, 8, roof='petal', seed=3, stem_=2), tower('homes', 4, 5, 'round', roof='crown', seed=4), tower('homes', 6, 11, roof='twin', seed=5, stem_=3), tower('works', 7, 3, roof='crown', seed=6, stem_=0, flare=0), tower('academy', 6, 5, 'round', roof='twin', seed=7, flare=3), tower('guard', 6, 4, roof='crown', seed=8, stem_=1), tower('port', 5, 3, roof='petal', seed=9), hall('works', 29, 17, 1, 10, 10)]; x = -118
    for i, h in enumerate(L): c.draw('h%d' % i, h); a, b, e, f = c.ground('h%d' % i, 0, 0); c.stand('h%d' % i, x - a, 20, 0); x += e - a + 5
    raw = '/tmp/th.raw'; c.raw(raw, table()); look(raw, [(S + 'ph_a.png', (-95, 40, 70), (-50, 44, 0), 66, (1500, 760), 4), (S + 'ph_b.png', (75, 40, 62), (40, 40, 0), 70, (1500, 760), 4)], 'end')
