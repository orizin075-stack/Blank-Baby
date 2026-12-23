"""stages_c.py: the gods' stages built anew (r113, the user: "他のステージやダンジョンも確認して　改修して", "時計がひどい").
A builder here is taken before the one of the same name in stages_a.py and stages_b.py (god_stages.build).

The first stages were a disc with emblems set on it. These are places: walls with depth, a roof one sees from afar, rooms
one can go into, cover to fight from; and no dial on them.
"""
import math
from stage_kit import AIR, W, C, S, stair, slab, lantern, outward, OPP
from stages_a import plaza, vring


def mix(g, *stones):
    return g.rng.choice(stones)


def stair_ring(g, cx, cz, r, y, block):
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for z in range(int(cz - r - 1), int(cz + r + 2)):
            if r - 0.7 < math.hypot(x - cx, z - cz) <= r + 0.3:
                g.set(x, y, z, stair(block, OPP[outward(x - cx, z - cz)]))


# ================================================================================================ Ferdinand
def chimney(g, x, z, y0, y1):
    """A brick stack: five wide at its foot, three at its lip, belted with stone, smoking."""
    for y in range(y0, y1 + 1):
        r = 2 if y < y0 + (y1 - y0) * .45 else 1
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if r == 2 and abs(dx) == 2 and abs(dz) == 2:
                    continue
                g.set(x + dx, y, z + dz, 'polished_andesite' if (y - y0) % 8 == 7 else mix(g, 'bricks', 'bricks', 'bricks', 'granite'))
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) == 2 or abs(dz) == 2:
                d = 'east' if dx == 2 else 'west' if dx == -2 else 'south' if dz == 2 else 'north'
                g.set(x + dx, y1, z + dz, stair('stone_brick_stairs', OPP[d], 'top')); g.set(x + dx, y1 + 1, z + dz, slab('stone_brick_slab'))
    g.set(x, y1 - 1, z, 'hay_block'); g.set(x, y1, z, 'campfire[facing=north,lit=true,signal_fire=true,waterlogged=false]')
    for d, (dx, dz) in {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}.items():
        g.set(x + dx, y1 + 1, z + dz, 'bricks')


def window(g, x, z, y0, y1, half, face):
    """An arched light of iron and glass, two deep in the wall."""
    for dx in range(-half, half + 1):
        top = y1 - (1 if abs(dx) == half else 0)
        for y in range(y0, top + 1):
            g.set(x + dx, y, z, 'gray_stained_glass' if (y - y0) % 3 == 2 or half > 1 and dx == 0 else 'light_gray_stained_glass')
            g.set(x + dx, y, z + face, AIR)
        g.set(x + dx, y0 - 1, z + face, 'smooth_stone_slab[type=top,waterlogged=false]')
        g.set(x + dx, top + 1, z + face, stair('stone_brick_stairs', 'south' if face < 0 else 'north', 'top') if abs(dx) < half else 'stone_bricks')


def boiler(g, x0, x1, y, z):
    """A boiler lying along x: copper, hooped with iron, its fire door at the end, a gauge pipe off its back."""
    for x in range(x0, x1 + 1):
        for dy in range(-2, 3):
            for dz in range(-2, 3):
                if dy * dy + dz * dz <= 5:
                    g.set(x, y + dy, z + dz, 'polished_deepslate' if (x - x0) % 4 == 0 else 'waxed_exposed_cut_copper' if (x + dy) % 3 else 'waxed_cut_copper')
        if (x - x0) % 4 == 0:
            for dz in (-2, -1, 1, 2):
                g.set(x, 1, z + dz, 'deepslate_bricks')
    g.set((x0 + x1) // 2, y + 3, z, 'waxed_copper_block'); g.line(((x0 + x1) // 2, y + 4, z), ((x0 + x1) // 2, 11, z), 'waxed_copper_block')


def ferdinand(g):
    """文明遊匠 フェルディナント (a craftsman; coat, tools, monocle; prototype guns, repair, a city's supply lines): 「蒸気大工廠」.
    An engine works round its yard. North the engine hall: brick piers and iron lights, a saw-tooth roof, a flywheel as
    high as a house turning in its arch, two stacks; one can go in between the boilers. West the gasholder in its iron
    frame and the coal, east the shed where the guns are put together; a travelling crane over the yard with a gun barrel
    in its chains, rails from the gate to the turntable, crates and pipes to fight from."""
    g.floor_block = 'minecraft:polished_deepslate'
    lo, hi = 1, 53
    for x in range(lo, hi + 1):
        for z in range(lo, hi + 1):
            d = math.hypot(x - C, z - C)
            if d <= 9.3:
                s = 'waxed_cut_copper' if d > 8.3 else 'polished_deepslate' if (x - C) % 4 and (z - C) % 4 else 'deepslate_tiles'
            elif abs(x - C) in (2,) and z > C:
                s = 'spruce_planks'
            elif x % 6 == 3 or z % 6 == 3:
                s = 'bricks'
            else:
                s = mix(g, 'stone_bricks', 'stone_bricks', 'polished_andesite', 'cracked_stone_bricks', 'andesite')
            g.set(x, 0, z, s)
            for y in range(1, 27):
                g.set(x, y, z, AIR)
    for z in range(C + 10, 53):                                       # the line in from the gate
        for x in (C - 1, C, C + 1):
            g.set(x, 0, z, 'spruce_planks' if z % 2 else 'gravel')
        g.set(C, 1, z, 'rail[shape=north_south,waterlogged=false]')
    # ---------------------------------------------------------------- the engine hall
    x0, x1, z0, z1, top = 4, 50, 2, 14, 13
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g.set(x, 0, z, 'polished_andesite' if (x // 2 + z // 2) % 2 else 'smooth_stone')
            if x in (x0, x1) or z in (z0, z1):
                for y in range(1, top + 1):
                    g.set(x, y, z, 'stone_bricks' if y < 3 else 'polished_andesite' if y == 8 else mix(g, 'bricks', 'bricks', 'bricks', 'bricks', 'granite'))
    bays = [8, 14, 40, 46]
    for x in bays:
        window(g, x, z1, 3, 7, 1, 1); window(g, x, z1, 10, 12, 1, 1); window(g, x, z0, 3, 7, 1, -1); window(g, x, z0, 10, 12, 1, -1)
    for x in (5, 11, 17, 37, 43, 49):                                  # piers, stepped in twice
        for y in range(1, top + 1):
            g.set(x, y, z1 + 1, 'stone_bricks' if y < 3 else 'polished_andesite' if y in (8, top) else 'bricks')
            if y < 5:
                g.set(x, y, z1 + 2, 'stone_bricks' if y < 4 else stair('stone_brick_stairs', 'north'))
    for x in range(x0 - 1, x1 + 2):                                    # the cornice
        for z, f in ((z1 + 1, 'north'), (z0 - 1, 'south')):
            g.set(x, top + 1, z, stair('stone_brick_stairs', f, 'top')); g.set(x, top + 2, z, slab('stone_brick_slab'))
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            g.set(x, top + 1, z, 'polished_andesite')
        if (z - z0) % 4 == 2 and z < z1 - 1:
            for x, o in ((x0, -1), (x1, 1)):
                for y in range(4, 8):
                    g.set(x, y, z, 'light_gray_stained_glass')
    for x in range(x0, x1 + 1):                                        # saw teeth: a slope of slates and an upright light, six wide
        if 19 <= x <= 35:
            continue
        k = (x - x0) % 6 if x < 19 else (x - 38) % 6 if x >= 38 else 5
        for z in range(z0, z1 + 1):
            h = top + 1 + k
            if k < 5:
                g.set(x, h, z, stair('deepslate_tile_stairs', 'east'))
                for y in range(top + 1, h) if z in (z0, z1) else ():
                    g.set(x, y, z, 'bricks')
            else:
                for y in range(top + 1, h + 1):
                    g.set(x, y, z, 'polished_deepslate' if z in (z0, z1) or y in (top + 1, h) else 'light_blue_stained_glass' if z % 3 else 'polished_deepslate')
    # the middle bay: it stands forward, a stepped gable, the flywheel in its arch
    a0, a1, zf = 19, 35, 16
    for x in range(a0, a1 + 1):
        step = min(x - a0, a1 - x)
        h = 17 + min(8, step // 2 * 2)
        for z in range(z0, zf + 1):
            edge = x in (a0, a1) or z in (z0, zf)
            for y in range(1, h + 1):
                if edge and (z in (z0, zf) or y <= 17):
                    g.set(x, y, z, 'stone_bricks' if y < 3 else 'polished_andesite' if y == 17 and z == zf else mix(g, 'bricks', 'bricks', 'bricks', 'granite'))
                elif y == h and z0 < z < zf:
                    g.set(x, y, z, 'deepslate_tiles')
                else:
                    g.set(x, y, z, AIR)
            if z in (z0, zf):
                g.set(x, h + 1, z, 'smooth_stone'); g.set(x, h + 2, z, slab('smooth_stone_slab')) if step % 2 == 0 else None
        for y in range(1, 18):
            if x in (a0, a1):
                g.set(x, y, zf + 1, 'stone_bricks' if y < 4 or y > 15 else 'bricks')
    cy = 9
    for x in range(a0 + 1, a1):
        for y in range(1, 19):
            d = math.hypot(x - C, y - cy)
            if d <= 7.0 or abs(x - C) <= 7 and y < cy and y < 1:
                g.set(x, y, zf, AIR)
            elif d <= 8.2:
                g.set(x, y, zf, 'smooth_stone' if round(math.atan2(y - cy, x - C) * 4) % 2 else 'stone_bricks')
    vring(g, C, cy, zf - 2, 6.0, 'waxed_copper_block', thick=1.05, spokes=8, spoke='polished_deepslate')
    vring(g, C, cy, zf - 2, 4.8, 'waxed_cut_copper', thick=0.5)
    for k in range(16):                                               # its teeth
        t = k / 16 * 2 * math.pi
        g.set(C + math.cos(t) * 7.0, cy + math.sin(t) * 7.0, zf - 2, 'waxed_copper_block')
    g.box(C - 1, cy - 1, zf - 5, C + 1, cy + 1, zf - 1, 'polished_deepslate'); g.set(C, cy, zf - 1, 'waxed_copper_block')
    for x in (C - 6, C + 6):                                          # its bearings
        g.box(x, 1, zf - 5, x, 7, zf - 5, 'polished_deepslate')
    g.line((C - 6, 8, zf - 5), (C + 6, 8, zf - 5), 'polished_deepslate')
    for x in range(C - 3, C + 4):                                     # an iron light in the gable
        for y in range(19, 23 - abs(x - C) // 2):
            g.set(x, y, zf, 'light_gray_stained_glass' if (x - C) % 2 else 'gray_stained_glass')
    for x in (13, 41):                                                # the doors, a lamp over each
        for dx in (-1, 0, 1):
            for y in range(1, 5 if dx else 6):
                g.set(x + dx, y, z1, AIR); g.set(x + dx, y, z1 + 1, AIR)
            g.set(x + dx, 5 if dx else 6, z1 + 1, 'stone_bricks')
        g.set(x, 5, z1 + 2, lantern(hanging=True)); g.set(x, 6, z1 + 2, 'polished_deepslate_wall')
    boiler(g, 6, 16, 4, 6); boiler(g, 38, 48, 4, 6)
    for x, d in ((17, 1), (37, -1)):                                  # their fires, facing the middle
        for z in (5, 6, 7):
            g.set(x, 1, z, 'bricks'); g.set(x, 2, z, 'blast_furnace[facing=%s,lit=true]' % ('east' if d > 0 else 'west') if z == 6 else 'bricks')
    for x in (10, 22, 32, 44):
        g.set(x, top, 9, 'chain[axis=y,waterlogged=false]'); g.set(x, top - 1, 9, lantern(hanging=True))
        for z in range(z0 + 1, z1):
            g.set(x, top + 1, z, 'dark_oak_log[axis=z]') if x < 19 or x > 35 else None
        g.set(x, top, 9, 'chain[axis=y,waterlogged=false]')
    for x in (22, 32):
        for y in range(top + 1, 21):
            g.set(x, y, 9, 'chain[axis=y,waterlogged=false]')
    for x in (20, 21, 33, 34):
        g.set(x, 1, 4, ('smithing_table', 'anvil[facing=north]', 'crafting_table', 'stonecutter[facing=south]')[x % 4])
    chimney(g, 11, 5, top + 1, 45); chimney(g, 43, 5, top + 1, 45)
    # ---------------------------------------------------------------- west: the gasholder in its frame, the coal
    gx, gz = 9, 25
    g.cyl(gx, gz, 6, 1, 1, 'stone_bricks')
    for y in range(2, 12):
        g.cyl(gx, gz, 5, y, y, 'waxed_weathered_cut_copper' if y % 4 else 'waxed_oxidized_cut_copper')
    g.dome(gx, 12, gz, 5, 'waxed_weathered_cut_copper', rib='waxed_oxidized_cut_copper', squash=.35, inside=None)
    for k in range(8):
        t = k / 8 * 2 * math.pi
        px, pz = round(gx + math.cos(t) * 6.4), round(gz + math.sin(t) * 6.4)
        for y in range(1, 17):
            g.set(px, y, pz, 'polished_deepslate' if y in (1, 9, 16) else 'polished_deepslate_wall')
    for y in (9, 16):
        for k in range(60):
            t = k / 60 * 2 * math.pi
            g.put(gx + math.cos(t) * 6.4, y, gz + math.sin(t) * 6.4, 'iron_bars')
    for x in range(2, 10):                                            # coal in its bins, a jib crane over it
        for z in range(37, 48):
            if x == 2 or z in (37, 42, 47):
                g.set(x, 1, z, 'spruce_planks'); g.set(x, 2, z, 'spruce_planks') if x < 7 else None
            else:
                h = (9 - x) * .5 + math.sin(z * 1.3) * .8
                for y in range(1, 1 + int(max(1, h))):
                    g.set(x, y, z, mix(g, 'coal_block', 'coal_block', 'black_concrete_powder') if z < 42 else mix(g, 'raw_iron_block', 'iron_ore', 'tuff'))
    for y in range(1, 13):
        g.set(12, y, 42, 'dark_oak_log[axis=y]')
    g.line((12, 12, 42), (4, 14, 42), 'dark_oak_wood[axis=y]'); g.line((12, 7, 42), (8, 12, 42), 'dark_oak_wood[axis=y]')
    for y in range(6, 14):
        g.set(5, y, 42, 'chain[axis=y,waterlogged=false]')
    g.set(5, 5, 42, 'waxed_copper_block')
    # ---------------------------------------------------------------- east: the assembly shed, a barrel roof on iron posts
    ex0, ex1 = 42, 52
    for z in range(20, 47):
        for x in range(ex0, ex1 + 1):
            u = (x - (ex0 + ex1) / 2) / ((ex1 - ex0) / 2)
            y = 8 + int(round(math.sqrt(max(0, 1 - u * u * .92)) * 4))
            rib = (z - 20) % 6 == 0 or z == 46
            g.set(x, y, z, 'polished_deepslate' if rib else 'waxed_exposed_cut_copper' if abs(u) > .3 else 'light_blue_stained_glass')
            if abs(u) > .85:
                g.set(x, y - 1, z, 'polished_deepslate')
            v = min(1, abs(u) + 2 / (ex1 - ex0))                       # no gap where the curve is steep
            for yy in range(8 + int(round(math.sqrt(max(0, 1 - v * v * .92)) * 4)) + 1, y):
                g.set(x, yy, z, 'polished_deepslate' if rib else 'waxed_exposed_cut_copper')
        if (z - 20) % 6 == 0 or z == 46:
            for x in (ex0, ex1):
                for y in range(1, 9):
                    g.set(x, y, z, 'polished_deepslate' if y in (1, 8) else 'polished_deepslate_wall')
        if z not in (32, 33, 34):
            g.set(ex1, 1, z, 'bricks'); g.set(ex1, 2, z, 'bricks'); g.set(ex1, 3, z, 'iron_bars')
    for z in (23, 35):                                                # a gun on its carriage, a barrel on trestles
        g.box(45, 1, z, 49, 1, z + 3, 'dark_oak_planks'); g.box(46, 2, z + 1, 48, 3, z + 2, 'waxed_cut_copper')
        g.line((47, 4, z + 2), (47, 6, z - 3), 'black_concrete', r=.9)
        for x in (44, 50):
            g.set(x, 1, z + 1, 'polished_deepslate'); g.set(x, 2, z + 1, 'polished_deepslate')
    for z in (29, 30, 41, 42, 43):
        g.set(51, 1, z, ('smithing_table', 'fletching_table', 'grindstone[face=floor,facing=west]', 'cartography_table', 'crafting_table')[z % 5])
    for z in (26, 38):
        g.set(47, 11, z, 'chain[axis=y,waterlogged=false]'); g.set(47, 10, z, lantern(hanging=True))
    # ---------------------------------------------------------------- the travelling crane over the yard
    for x in (14, 40):
        for z in (18, 24):
            g.line((x, 1, z), (x, 19, 21), 'polished_deepslate')
        for z in range(16, 27):
            g.set(x, 1, z, 'polished_deepslate')
        g.line((x, 9, 20), (x, 9, 22), 'polished_deepslate')
    for x in range(12, 43):
        g.set(x, 20, 20, 'polished_deepslate'); g.set(x, 20, 22, 'polished_deepslate'); g.set(x, 21, 21, 'yellow_concrete' if x // 2 % 2 else 'black_concrete')
        if x % 4 == 0:
            g.set(x, 20, 21, 'polished_deepslate')
    g.box(33, 22, 20, 36, 23, 22, 'waxed_cut_copper'); g.box(34, 18, 21, 35, 20, 21, 'polished_deepslate')
    for y in range(12, 18):
        g.set(33, y, 21, 'chain[axis=y,waterlogged=false]'); g.set(37, y, 21, 'chain[axis=y,waterlogged=false]')
    for x in (33, 37):
        g.set(x, 18, 21, 'polished_deepslate'); g.set(x, 19, 21, 'chain[axis=y,waterlogged=false]')
    for x in range(31, 40):
        g.ball(x, 11, 21, 1.0, 'polished_basalt[axis=x]' if x < 37 else 'polished_deepslate')
    # ---------------------------------------------------------------- the wall, the gate
    for k in range(17, 54):
        for x in (1, 53):
            g.set(x, 1, k, 'stone_bricks'); g.set(x, 2, k, 'bricks'); g.set(x, 3, k, 'iron_bars' if k % 6 else 'bricks'); g.set(x, 4, k, slab('stone_brick_slab')) if k % 6 == 0 else None
    for x in range(1, 54):
        if abs(x - C) > 5:
            pier = (x - 1) % 6 == 0
            g.set(x, 1, 53, 'stone_bricks'); g.set(x, 2, 53, 'bricks')
            for y in (3, 4):
                g.set(x, y, 53, 'bricks' if pier else 'iron_bars')
            if pier:
                g.set(x, 5, 53, slab('stone_brick_slab'))
    for x in (C - 6, C + 6):
        g.box(x - 1, 1, 51, x + 1, 9, 53, 'bricks'); g.box(x - 1, 1, 51, x + 1, 1, 53, 'stone_bricks'); g.box(x - 1, 9, 51, x + 1, 9, 53, 'polished_andesite')
        for d, (dx, dz) in {'north': (0, -2), 'south': (0, 2), 'east': (2, 0), 'west': (-2, 0)}.items():
            for q in (-1, 0, 1):
                g.set(x + dx + (q if dz else 0), 9, 52 + dz + (q if dx else 0), stair('stone_brick_stairs', OPP[d], 'top'))
        g.set(x, 10, 52, 'polished_andesite'); g.set(x, 11, 52, lantern())
    g.arch(C - 5, C + 5, 52, 9, 4, 'polished_deepslate')
    g.set(C, 12, 52, 'chain[axis=y,waterlogged=false]'); g.set(C, 11, 52, lantern(hanging=True)); g.box(C - 1, 14, 52, C + 1, 14, 52, 'waxed_copper_block')
    # ---------------------------------------------------------------- what one fights from
    for (x, z) in ((16, 34), (37, 35), (18, 45), (35, 46), (39, 29)):
        g.box(x, 1, z, x + 1, 2, z + 1, 'spruce_planks'); g.set(x, 3, z, 'stripped_spruce_log[axis=x]'); g.set(x + 2, 1, z, 'stripped_spruce_log[axis=z]')
    for z in (30, 31, 32):
        for i, x in enumerate((15, 16, 17)):
            g.set(x, 1, z, 'waxed_copper_block')
        g.set(16, 2, z, 'waxed_copper_block')
    g.box(C - 1, 2, 42, C + 1, 3, 47, 'polished_deepslate'); g.box(C - 1, 4, 42, C + 1, 5, 44, 'waxed_cut_copper'); g.set(C, 4, 46, 'polished_deepslate'); g.set(C, 5, 46, 'polished_deepslate_wall')
    for z in (42, 44, 47):                                            # a small engine on the line
        for x in (C - 1, C + 1):
            g.set(x, 1, z, 'polished_blackstone')
    for z in range(42, 48):
        g.set(C, 1, z, 'rail[shape=north_south,waterlogged=false]')


# ================================================================================================ Ouroboros
def ouroboros(g):
    """無限円環 ウロボロス (a guardian; slate blue and gold; the wheel; what was comes again): 「円環の蛇神殿」. A round temple
    open to the sky: a ring of twelve columns under a broken architrave, two steps down to a floor with the endless knot
    laid in gold. The serpent goes round it outside the columns, over the way in like a gate, and at the north, before the
    great wheel, bites its own tail. Four braziers for cover. (There lay a dial here, with its hands.)"""
    g.floor_block = 'minecraft:polished_deepslate'

    def floor(x, z, d):
        if d > 15.5:
            return 'gold_block' if abs(d - 16) < .5 else 'deepslate_tiles' if (int(d) + int(math.degrees(math.atan2(z - C, x - C)) // 15)) % 2 else 'polished_deepslate'
        return mix(g, 'deepslate_tiles', 'deepslate_tiles', 'deepslate_tiles', 'cracked_deepslate_tiles', 'deepslate_bricks')
    plaza(g, 26, floor, clear_h=27)
    for i in range(1400):                                             # the endless knot
        t = i / 1400 * 2 * math.pi
        q = 1 + math.sin(t) ** 2
        px, pz = 14.0 * math.cos(t) / q, 14.0 * 1.45 * math.sin(t) * math.cos(t) / q
        for w in (-1.5, -.8, 0, .8, 1.5):
            ln = math.hypot(px, pz) or 1
            g.set(C + px + (-pz / ln) * w * .7 + px / ln * w * .7, 0, C + pz + px / ln * w * .7 + pz / ln * w * .7, 'gold_block' if abs(w) == 1.5 else 'light_blue_terracotta')
    # the ring walk, a step up
    for x in range(W):
        for z in range(W):
            d = math.hypot(x - C, z - C)
            if 17.6 < d <= 25.4:
                g.set(x, 1, z, 'polished_deepslate' if d < 18.6 or d > 24.6 else mix(g, 'deepslate_bricks', 'deepslate_tiles', 'deepslate_bricks', 'cracked_deepslate_bricks'))
            elif 16.6 < d <= 17.6:
                g.set(x, 1, z, stair('polished_deepslate_stairs', outward(x - C, z - C)))
            elif 25.4 < d <= 26.4:
                g.set(x, 0, z, stair('polished_deepslate_stairs', OPP[outward(x - C, z - C)]))
    # twelve columns, their architrave broken in two places
    for k in range(12):
        a = math.radians(15 + 30 * k)
        x, z = round(C + math.cos(a) * 19.5), round(C + math.sin(a) * 19.5)
        broken = k in (0, 7)
        h = 9 if broken else 14
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                g.set(x + dx, 2, z + dz, 'polished_deepslate')
                if not broken:
                    g.set(x + dx, h, z + dz, 'gold_block' if dx == 0 or dz == 0 else 'polished_deepslate')
                if dx and dz:
                    continue
                for y in range(3, h if not (broken and dx) else h - 2):
                    g.set(x + dx, y, z + dz, 'gold_block' if y in (4, h - 1) and not broken else 'light_blue_terracotta' if (dx or dz) and y % 1 == 0 and not broken else 'polished_deepslate')
    for i in range(720):
        deg = i / 2
        a = math.radians(deg)
        k = (deg - 15) / 30
        gap = 11.35 < k % 12 or k % 12 < .65 or 6.4 < k % 12 < 7.6 or 8.25 < k % 12 < 8.75 or 8 < k % 12 < 9
        for r in (18.7, 19.5, 20.3):
            x, z = C + math.cos(a) * r, C + math.sin(a) * r
            if gap:
                continue
            g.set(x, 15, z, 'polished_deepslate'); g.set(x, 16, z, 'gold_block' if int(deg) % 5 < 2 and r != 19.5 else 'deepslate_bricks')
            g.set(x, 17, z, slab('polished_deepslate_slab'))
    for x, y, z in ((44, 2, 34), (46, 2, 30), (9, 2, 19), (8, 2, 23), (45, 2, 33)):   # what fell
        g.box(x, y, z, x + 1, y, z + 1, 'polished_deepslate'); g.set(x + 2, y, z, slab('polished_deepslate_slab'))
    # the wheel at the north, the seat of what comes again
    wx, wy, wz = C, 16, 3
    vring(g, wx, wy, wz, 12.2, 'polished_blackstone', thick=1.5)
    vring(g, wx, wy, wz + 1, 11.0, 'gold_block', thick=.5); vring(g, wx, wy, wz + 1, 13.4, 'gold_block', thick=.5)
    for k in range(24):
        t = k / 24 * 2 * math.pi
        g.set(wx + math.cos(t) * 12.2, wy + math.sin(t) * 12.2, wz + 2, 'light_blue_terracotta' if k % 2 else 'gold_block')
    for k in range(6):                                                # its tracery, six thin rings interlaced
        t = k / 6 * 2 * math.pi + math.pi / 6
        vring(g, wx + math.cos(t) * 5.4, wy + math.sin(t) * 5.4, wz, 5.0, 'gold_block' if k % 2 else 'light_blue_stained_glass', thick=.4)
    for s in (-1, 1):
        g.box(wx + s * 9 - 2, 1, wz - 1, wx + s * 9 + 2, 6, wz + 2, 'deepslate_bricks'); g.box(wx + s * 9 - 2, 7, wz - 1, wx + s * 9 + 2, 7, wz + 2, 'polished_deepslate')
        g.set(wx + s * 9, 8, wz + 2, lantern('soul_lantern'))
    # the serpent: from its neck at the north, down, round, over the gate at the south, round, up into its own mouth
    n = 1500
    path = []
    bump = lambda u, m, w: math.exp(-((u - m) / w) ** 2)
    for i in range(n + 1):
        u = i / n
        a = -math.pi / 2 + .20 + u * (2 * math.pi - .36)
        y = 4.2 + 14.0 * bump(u, 0, .085) + 9.0 * bump(u, .5, .072) + 14.0 * bump(u, 1, .085) + .5 * math.sin(u * 40)
        r = 23.6 + .5 * math.sin(u * 26)
        th = 2.35 if u < .7 else 2.35 - (u - .7) / .3 * 1.35
        path.append((C + math.cos(a) * r, y, C + math.sin(a) * r, th, a))
    for i, (px, py, pz, th, a) in enumerate(path):
        R = int(math.ceil(th))
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                for dz in range(-R, R + 1):
                    d = math.sqrt(dx * dx + dy * dy + dz * dz)
                    if d > th:
                        continue
                    x, y, z = round(px + dx), round(py + dy), round(pz + dz)
                    if dy <= -th * .55:
                        s = 'cut_sandstone' if i // 9 % 2 else 'smooth_sandstone'
                    elif dy >= th * .8:
                        s = 'polished_blackstone'
                    else:
                        s = ('polished_blackstone', 'blackstone', 'gilded_blackstone', 'polished_blackstone_bricks')[(i // 12 + (dy > 0)) % 4]
                    g.set(x, y, z, s)
        if i % 26 in (0, 1, 2) and .06 < i / n < .85:                 # its crest
            g.set(px, py + th + (.9 if i % 26 == 1 else .3), pz, 'gold_block' if i % 26 == 1 else 'gilded_blackstone')
    # the head, over the wheel's foot, looking west where the tail comes from
    hx, hy, hz = C + 3, 18, 6
    for dx in range(-11, 7):
        for dy in range(-5, 6):
            for dz in range(-5, 6):
                back = dx > 0
                wid = 4.3 if back else 4.3 + dx * .17
                if (dx / (6.0 if back else 11.0)) ** 2 + (dz / wid) ** 2 + (dy / 4.2) ** 2 > 1:
                    continue
                mouth = dx < -2 and abs(dy + .8) < (-dx - 2) * .28
                if mouth:
                    g.set(hx + dx, hy + dy, hz + dz, AIR); continue
                g.set(hx + dx, hy + dy, hz + dz, 'smooth_sandstone' if dy < -2 else 'gold_block' if dy > 3 and dz == 0 else ('polished_blackstone', 'polished_blackstone_bricks', 'gilded_blackstone')[(dx + dz) % 3 if dx % 2 else 0])
    for dz in (-4, 4):                                                # eyes, horns swept back
        s = 1 if dz > 0 else -1
        g.set(hx - 2, hy + 1, hz + dz, 'shroomlight'); g.set(hx - 2, hy + 1, hz + dz + s, 'orange_stained_glass'); g.set(hx - 2, hy + 2, hz + dz, 'gold_block'); g.set(hx - 3, hy + 2, hz + dz, 'gold_block'); g.set(hx - 1, hy + 2, hz + dz, 'gold_block')
        g.curve([(hx + 1, hy + 2, hz + dz), (hx + 5, hy + 5, hz + dz + s), (hx + 9, hy + 5, hz + dz + s)], 'gold_block', r0=.9, r1=.3)
    for dx in (-10, -8, -6):                                          # teeth
        for dz in (-3, 3) if dx > -9 else (-1, 1):
            up = next((y for y in range(hy - 1, hy + 5) if not g.empty(hx + dx, y, hz + dz)), None); dn = next((y for y in range(hy - 1, hy - 6, -1) if not g.empty(hx + dx, y, hz + dz)), None)
            for y, o in ((up, -1), (dn, 1)):
                if y is not None:
                    g.set(hx + dx, y + o, hz + dz, 'quartz_block')
                    if dx == -8:
                        g.set(hx + dx, y + 2 * o, hz + dz, 'end_rod[facing=%s,waterlogged=false]' % ('down' if o < 0 else 'up'))
    for i in range(int(n * .955), n + 1):                             # and the tail in it
        px, py, pz, th, a = path[i]
        for q in (0, 1):
            g.set(px, py + q * .5, pz, 'gilded_blackstone' if i // 10 % 2 else 'polished_blackstone')
    e = path[-1]
    g.line((e[0], e[1], e[2]), (hx - 2, hy - 1, hz), 'gilded_blackstone', r=.9)
    # braziers
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = C + sx * 11, C + sz * 11
            g.box(x - 1, 1, z - 1, x + 1, 1, z + 1, 'polished_deepslate'); g.box(x, 2, z, x, 2, z, 'gold_block')
            for d, (dx, dz) in {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}.items():
                g.set(x + dx, 2, z + dz, 'polished_deepslate_wall'); g.set(x + dx, 3, z + dz, stair('polished_blackstone_stairs', OPP[d], 'top'))
            for dx in (-1, 1):
                for dz in (-1, 1):
                    g.set(x + dx, 3, z + dz, 'polished_blackstone')
            g.set(x, 3, z, 'soul_soil'); g.set(x, 4, z, 'soul_campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for z in range(C + 17, W):                                        # the way in under it
        for x in range(C - 3, C + 4):
            d = math.hypot(x - C, z - C)
            if d <= 26.4:
                for y in range(2 if d > 17.6 else 1, 8):
                    if 'terracotta' in (g.get(x, y, z) or '') or 'deepslate' in (g.get(x, y, z) or ''):
                        g.set(x, y, z, AIR)
