"""(r113, the user: "他のステージやダンジョンも確認して 改修して") Three dungeons that were one flat box in three colours, each now a place of
its own: the azure palace of swords, the forbidden laboratory, the theatre of tragedy.

    python3 -I tools/mc/dungeongen.py <overlay dir>

Writes structure/{sword_sanctum,forbidden_laboratory,tragedy_theatre}.nbt and their worldgen/structure and pool files. Ground
at 30 (two storeys of cellars under it), the start's jigsaw in the middle of it. What the old ones held is kept: the sealed
gate that calls the god (opened with the Dungeon Key), the boss seal, four spawners of the god's own minions with their
levels, the five chests of the god's own tables; new are closed fights, seals, trials and hidden rooms (DungeonGates).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fortgen as F  # noqa: E402
import kingdomgen as K  # noqa: E402
from fortgen import VEC, NS, frame, secret, flamer, trap  # noqa: E402
from structgen import Byte, Double, Float, Int, IntArray, L, OPP, Short, item  # noqa: E402

G, S = 30, 31
F.G, F.S = G, S
K.G, K.S, K.TR = G, S, S
OPEN = 'cave_air'
foe, arms, suit = K.foe, K.arms, K.suit


class Place(K.City):
    def __init__(self, name, w, h, seed, stones, base, trim, plank, log, wood, stair, slab, wall, lamp, banner, low):
        super().__init__(name, w, h, w, seed, stones, base, trim, plank, log, wood, stair, slab, wall, lamp, banner)
        self.low_stones = low
        self.gild, self.pane, self.fence, self.rail = 'gold_block', 'light_blue_stained_glass_pane', wood + '_fence', wall + '[up=true]'
        self.roof = self.roof2 = 'deepslate_tiles'
        self.gates = 0

    def land(self, r, mix, edge=None):
        """A round court of ground about the middle, its edge broken so that it runs into the grass."""
        m = self.w // 2
        for x in range(self.w):
            for z in range(self.d):
                q = math.hypot(x - m, z - m) + math.sin(math.atan2(z - m, x - m) * 7) * 1.6 + math.sin(math.atan2(z - m, x - m) * 3 + 1) * 1.4
                if q <= r:
                    n = math.sin(x * .33 + math.sin(z * .21) * 2) + math.sin(z * .29 - x * .13 + 1) + (self.r.random() - .5) * .9
                    k = min(len(mix) - 1, max(0, int((n + 2.2) / 4.4 * len(mix))))
                    self.put(x, G - 1, z, 'dirt'); self.put(x, G, z, mix[k] if q < r - 2 or self.r.random() < .5 else (edge or 'grass_block'))

    def minions(self, x, y, z, kind, role, level):
        """The old dungeon's spawner, as it was."""
        self.set(x, y, z, 'spawner', {'id': 'minecraft:mob_spawner', 'SpawnData': {'entity': {'id': f'{NS}:dungeon_minion', 'DungeonKind': kind, 'DungeonRole': Int(role), 'DungeonLevel': Int(level)}},
                 'Delay': Short(40), 'MinSpawnDelay': Short(200), 'MaxSpawnDelay': Short(400), 'SpawnCount': Short(2), 'MaxNearbyEntities': Short(4), 'RequiredPlayerRange': Short(12), 'SpawnRange': Short(3)})

    def close(self):
        n = self.finish()
        m = self.w // 2
        self.b[(m, G, m)] = ('jigsaw[orientation=up_north]', {'id': 'minecraft:jigsaw', 'name': f'{NS}:realm_center', 'target': 'minecraft:empty', 'pool': 'minecraft:empty',
                             'final_state': 'minecraft:' + (self.b.get((m, G, m), ('stone_bricks',))[0].split('[')[0]), 'joint': 'rollable', 'selection_priority': Int(0), 'placement_priority': Int(0)})
        print(self.name, 'size', self.w, self.h, 'blocks', len(self.b), 'columns', n, 'gates', self.gates, 'chests', sum('LootTable' in (q or {}) for _, q in self.b.values()), 'people', len(self.ents))
        return self


def minion(kind, role, level, n=1, name=None):
    return foe(f'{NS}:dungeon_minion', n, name, {'DungeonKind': kind, 'DungeonRole': Int(role), 'DungeonLevel': Int(level)})


def age(c, low, stones, water=(), rubble='cobbled_deepslate', p=.10):
    """Rubble along the walls' feet, roots and webs above, underground (kingdomgen.weather's way, for any place)."""
    side = ((1, 0), (-1, 0), (0, 1), (0, -1))
    keep = set()
    for (x, y, z), (s, n) in c.b.items():
        if s.startswith(('lever', 'command', 'iron_door', 'chest', 'vault', 'trial', 'stone_pressure', 'dispenser', 'ladder', 'spawner', 'redstone')) or 'gate' in s or 'seal' in s:
            keep |= {(x + a, z + d) for a in range(-2, 3) for d in range(-2, 3)}
    for (x, y, z), (s, n) in list(c.b.items()):
        if s != OPEN or (x, z) in keep:
            continue
        if y - 1 in low:
            u = c.b.get((x, y - 1, z), (OPEN,))[0]
            near = [d for d in side if c.b.get((x + d[0], y, z + d[1]), (OPEN,))[0].split('[')[0] in stones]
            if u != OPEN and u.split('[')[0] in stones and len(near) == 1 and c.r.random() < p:
                f = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[near[0]]
                c.set(x, y, z, c.r.choice((f'{rubble}_stairs[facing={f},half=bottom]', f'{rubble}_slab[type=bottom]', f'{rubble}_wall[up=true]')))
        elif c.b.get((x, y + 1, z), (OPEN,))[0].split('[')[0] in stones and c.r.random() < .03:
            c.set(x, y, z, 'hanging_roots' if c.r.random() < .6 else 'cobweb')


# =============================================================================================== 蒼珀剣宮
def sword():
    """A round temple open to the sky about a sword as tall as a tower, driven through its floor into the hall below."""
    c = Place('sword_sanctum', 81, 104, 1141, ('calcite', 'polished_diorite', 'diorite', 'quartz_bricks'), ('diorite', 'andesite', 'polished_diorite'), 'prismarine_bricks', 'warped_planks', 'warped_stem', 'warped',
              'diorite_stairs', 'smooth_quartz_slab', 'diorite_wall', 'soul_lantern', 'light_blue', ('deepslate_bricks', 'cracked_deepslate_bricks', 'polished_deepslate', 'deepslate_tiles'))
    m, y = 40, S
    c.land(39, ['calcite', 'diorite', 'polished_diorite', 'grass_block', 'grass_block', 'andesite'])
    # steps up to the floor of the temple, all round
    for x in range(81):
        for z in range(81):
            q = math.hypot(x - m, z - m)
            if q <= 31.5:
                k = 0 if q > 30 else 1 if q > 28.5 else 2 if q > 27 else 3
                for h in range(k):
                    c.set(x, y + h, z, 'polished_diorite' if h < k - 1 else 'smooth_quartz' if int(q) % 6 else 'prismarine_bricks')
                if k == 3 and q < 26:
                    a = math.atan2(z - m, x - m)
                    ray = abs(math.sin(a * 6)) < .10
                    c.set(x, y + 2, z, 'prismarine_bricks' if ray or abs(q - 18) < .6 else 'polished_diorite' if (x + z) % 2 else 'calcite')
    Y = y + 3
    # two rings of columns, the outer carrying an entablature, part of it fallen
    for a in range(20):
        t = a * math.pi / 10
        x, z = round(m + math.cos(t) * 25), round(m + math.sin(t) * 25)
        broken = a in (3, 4, 11, 16)
        h = c.r.randint(3, 9) if broken else 15
        for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
            c.box(x + dx, Y, z + dz, x + dx, Y + h - 1, z + dz, 'quartz_pillar[axis=y]'); c.set(x + dx, Y, z + dz, 'chiseled_quartz_block')
        if broken:
            c.set(x, Y + h, z, 'quartz_slab[type=bottom]')
            for k in range(4):                                     # its drums lie where they fell
                xx, zz = x + round(math.cos(t + .8) * (k * 1.6 + 2)), z + round(math.sin(t + .8) * (k * 1.6 + 2))
                c.put(xx, Y, zz, 'quartz_pillar[axis=x]' if k % 2 else 'quartz_pillar[axis=z]')
        else:
            for dx, dz in frame(-1, -1, 2, 2):
                c.set(x + dx, Y + h, z + dz, 'chiseled_quartz_block')
    for x in range(81):
        for z in range(81):
            q = math.hypot(x - m - .5, z - m - .5)
            a = (math.atan2(z - m, x - m) / (math.pi / 10)) % 20
            gone = any(abs((a - b + 10) % 20 - 10) < 1.35 for b in (3, 4, 11, 16))
            if 23 < q < 27.4 and not gone:
                c.set(x, Y + 16, z, 'smooth_quartz'); c.set(x, Y + 17, z, 'prismarine_bricks' if q > 26.4 or q < 24 else 'polished_diorite')
                if q > 26.4 or q < 24:
                    c.set(x, Y + 18, z, 'smooth_quartz_slab[type=bottom]' if (x + z) % 3 else 'dark_prismarine')
    for a in range(10):                                            # swords in the ground between: the ones who failed
        t = a * math.pi / 5 + .31
        x, z = round(m + math.cos(t) * 21), round(m + math.sin(t) * 21)
        h = c.r.randint(4, 7)
        c.box(x, Y, z, x, Y + h, z, 'light_blue_stained_glass' if a % 3 else 'packed_ice'); c.set(x, Y + h + 1, z, 'prismarine'); c.set(x, Y + h + 2, z, 'dark_prismarine'); c.set(x, Y + h + 3, z, 'end_rod[facing=up]')
        f = abs(math.cos(t)) > .7
        for s in (-1, 1):
            c.set(x + (0 if f else s), Y + h + 1, z + (s if f else 0), 'prismarine_wall[up=true]')
    # the great sword
    for yy in range(4, S + 60):
        w = 4 if yy > 14 else max(1, (yy - 3) // 3)
        for s in range(-w, w + 1):
            for d in (-1, 0, 1):
                if d and (abs(s) > 1 or yy < 9):
                    continue
                edge = abs(s) >= w - 1
                c.set(m + s, yy, m + d, 'blue_ice' if s == 0 else 'packed_ice' if not edge else 'light_blue_stained_glass' if c.r.random() < .85 else 'ice')
                if s == 0 and d and yy % 7 == 3:
                    c.set(m, yy, m + d, 'sea_lantern')
    t = S + 60
    for s in range(-13, 14):                                       # its guard, swept up at the ends
        u = abs(s)
        k = 0 if u < 7 else (u - 6) // 2
        for d in (-2, -1, 0, 1, 2) if u < 5 else (-1, 0, 1):
            for h in range(0, 4 if u < 5 else 2):
                c.set(m + s, t + k + h, m + d, 'prismarine_bricks' if (u + h) % 3 else 'dark_prismarine')
        if u == 13:
            c.set(m + s, t + k + 2, m, 'end_rod[facing=up]')
    c.fill(m - 1, t + 4, m - 1, m + 1, t + 11, m + 1, 'dark_prismarine')   # its grip, bound, and the stone in its pommel
    for h in range(4, 12, 2):
        for x, z in frame(m - 1, m - 1, m + 1, m + 1):
            c.set(x, t + h, z, 'prismarine_bricks')
    c.fill(m - 2, t + 11, m - 2, m + 2, t + 12, m + 2, 'prismarine_bricks'); c.set(m, t + 12, m, 'sea_lantern')
    c.set(m, t + 3, m - 2, 'sea_lantern'); c.set(m, t + 3, m + 2, 'sea_lantern')
    return c, m, Y


def sword_down(c, m, Y):
    """Under it: the hall of blades about the sword's point, the two trials, the smith's spring, the gate."""
    A, B = 17, 3                                                   # the floors of the two storeys
    tiles = lambda x, y, z: 'deepslate_tiles' if c.r.random() < .8 else 'cracked_deepslate_tiles'
    # the way down: a stair round a drum on the south of the floor
    c.round_room(m, m + 14, 4, A + 1, Y - 1, 'polished_diorite')
    for x in range(m - 5, m + 6):
        for z in range(m + 9, m + 20):
            q = math.hypot(x - m, z - m - 14)
            if q <= 4:
                for yy in range(S, Y + 1):
                    c.b.pop((x, yy, z), None)
            elif q <= 5.2 and not (z > m + 17 and abs(x - m) <= 1):
                c.set(x, Y, z, 'diorite_wall[up=true]')
    K.spiral(c, m, m + 14, 1.0, 4.0, A, Y - 1, 2.6, math.pi / 2 + .3 - (Y - 1 - A) / 2.6, 'polished_diorite')
    c.fill(m, A + 1, m + 14, m, Y + 1, m + 14, 'quartz_pillar[axis=y]'); c.set(m, Y + 2, m + 14, 'soul_lantern[hanging=false]')
    # the upper hall: a ring about the blade, a lake of still water in it
    c.round_room(m, m, 13, A + 1, A + 9, None, tiles, 0)
    for x in range(m - 14, m + 15):
        for z in range(m - 14, m + 15):
            q = math.hypot(x - m, z - m)
            if q <= 8.2 and not (abs(x - m) <= 4 and abs(z - m) <= 1):
                c.set(x, A, z, 'water'); c.set(x, A - 1, z, 'prismarine_bricks' if q > 6 else 'sea_lantern' if (x + z) % 5 == 0 and q < 6 else 'dark_prismarine')
            elif 8.2 < q <= 9.3:
                c.set(x, A, z, 'prismarine_bricks')
    for a in range(12):
        t = a * math.pi / 6 + .26
        x, z = round(m + math.cos(t) * 11.4), round(m + math.sin(t) * 11.4)
        c.fill(x, A + 1, z, x, A + 9, z, 'quartz_pillar[axis=y]'); c.set(x, A + 9, z, 'chiseled_quartz_block'); c.put(x, A + 1, z, 'chiseled_quartz_block')
    c.cut(m - 1, A + 1, m + 10, m + 1, A + 4, m + 14)
    # west: the hall of the fallen blades (a closed fight), its seal; east: the trial of the stream, its seal
    c.room(6, A + 1, m - 8, 22, A + 8, m + 8, None, tiles); K.ribs(c, 6, m - 8, 22, m + 8, A, A + 8, 'x', 5, 4, 'polished_diorite')
    c.room(23, A + 1, m - 1, 27, A + 4, m + 1, None, tiles)
    for x in range(8, 22, 4):
        for z in (m - 6, m + 6):
            c.set(x, A + 1, z, 'polished_diorite'); c.box(x, A + 2, z, x, A + 4, z, 'light_blue_stained_glass'); c.set(x, A + 5, z, 'prismarine_wall[up=true]')
    c.fill(6, A + 1, m - 1, 6, A + 5, m + 1, 'packed_ice'); L1 = (7, A + 2, m); c.set(6, A + 2, m, 'prismarine_bricks'); c.set(*L1, 'lever[face=wall,facing=east,powered=false]')
    KIND = 'kokuhaku'
    blade = arms(item('diamond_sword', 1, {'sharpness': 4}), hp=130, **suit('diamond', 2))
    c.mark(14, A - 1, m, {'Kind': 'fight', 'Begin': '折れた剣たちが、持ち主の影を呼び起こした……', 'Say': '剣の影は鎮まった。奥の封印に触れられる', 'Room': [6, A + 1, m - 8, 22, A + 8, m + 8],
           'Doors': [23, A + 1, m - 1, 23, A + 4, m + 1], 'Spots': [11, A + 1, m - 4, 17, A + 1, m - 4, 11, A + 1, m + 4, 17, A + 1, m + 4],
           'Waves': L(9, [L(10, [foe('stray', 3, '剣士の影', arms(item('iron_sword', 1, {'sharpness': 3}), hp=80, **suit('iron', 2))), foe('skeleton', 2, '剣士の影', arms(item('bow', 1, {'power': 3}), hp=60, **suit('chainmail', 2)))]),
                          L(10, [K.foe(f'{NS}:dungeon_minion', 3, None, {'DungeonKind': KIND, 'DungeonRole': Int(0), 'DungeonLevel': Int(4)}), foe('stray', 1, '剣聖の影', {**blade})])])})
    c.room(58, A - 6, m - 9, 74, A + 8, m + 9, 'prismarine_bricks', 'dark_prismarine'); c.room(53, A + 1, m - 1, 57, A + 4, m + 1, None, tiles)
    for x in range(58, 75):
        for z in range(m - 9, m + 10):
            for yy in range(A - 6, A - 2):
                c.set(x, yy, z, 'water')
    c.fill(58, A, m - 1, 59, A, m + 1, 'prismarine_bricks')
    for i, (x, z) in enumerate(((61, m), (63, m + 2), (65, m + 1), (66, m - 1), (67, m - 3), (69, m - 3), (71, m - 1))):   # stones over the stream, the blades that cross it
        c.fill(x, A - 6, z, x, A, z, 'dark_prismarine'); c.set(x, A, z, 'prismarine_brick_slab[type=top]')
    for z in (m - 6, m + 6):
        for x in (61, 66, 71):
            c.fill(x, A - 6, z, x, A + 8, z, 'prismarine'); c.set(x, A + 3, z, 'sea_lantern')
    c.fill(72, A - 6, m - 3, 74, A, m + 3, 'prismarine_bricks')
    for yy in range(A - 3, A + 1):
        c.set(60, yy, m + 1, 'ladder[facing=east]') if False else None
        c.set(71, yy, m + 2, 'ladder[facing=west]'); c.set(60, yy, m, 'ladder[facing=east]')
        c.set(59, yy, m, 'prismarine_bricks')
    L2 = (74, A + 2, m); c.set(75, A + 2, m, 'prismarine_bricks'); c.set(*L2, 'lever[face=wall,facing=west,powered=false]')
    c.minions(66, A - 5, m + 4, KIND, 0, 3); c.minions(72, A + 1, m - 3, KIND, 1, 3)
    c.chest(74, A + 1, m + 3, 'west', 'kokuhaku_tier1'); c.chest(8, A + 1, m - 8, 'south', 'kokuhaku_tier1')
    # north: the old smithy, a spring of cold fire, and the hidden way behind its shelves
    c.room(m - 7, A + 1, 12, m + 7, A + 6, 24, None, tiles); K.ribs(c, m - 7, 12, m + 7, 24, A, A + 6, 'z', 5, 3, 'polished_diorite'); c.room(m - 1, A + 1, 25, m + 1, A + 4, 28, None, tiles)
    for x in (m - 5, m + 5):
        c.fill(x - 1, A + 1, 13, x + 1, A + 1, 15, 'prismarine_bricks'); c.set(x, A + 1, 14, 'soul_sand'); c.set(x, A + 2, 14, 'soul_fire') if False else c.set(x, A + 2, 14, 'soul_campfire[lit=true]')
    c.set(m - 2, A + 1, 18, 'anvil[facing=east]'); c.set(m + 2, A + 1, 18, 'smithing_table'); c.set(m, A + 1, 20, 'water_cauldron[level=3]'); c.chest(m + 7, A + 1, 22, 'west', 'fort_armory')
    c.chest(m - 7, A + 1, 22, 'east', 'kokuhaku_tier2')
    K.trial(c, m, A + 1, 15, 'stray', {'HandItems': L(10, [item('iron_sword'), {}])}, 6, 3); K.vault(c, m, A + 1, 12, 'south', 'fort_hidden')
    # down to the point of the sword: a stair behind the seals' door
    c.room(m - 2, A + 1, 53 + 6, m + 2, A + 5, 70, None, tiles); c.cut(m - 1, A + 1, m + 17, m + 1, A + 4, m + 19)
    for x in range(m - 2, m + 3):
        for k in range(1, 6):
            c.set(x, A + k, 62, 'packed_ice' if abs(x - m) + k < 6 else 'prismarine_bricks')
            c.set(x, A + k, 63, 'blue_ice' if abs(x - m) + k < 5 else 'prismarine_bricks')
    c.mark(m, A - 1, 62, {'Kind': 'seals', 'Levers': [*L1, *L2], 'Door': [m - 1, A + 1, 62, m + 1, A + 4, 63], 'Say': '二つの封印が解け、氷の扉が砕け散った'})
    for k in range(0, 15):                                         # the stair turns back under the hall
        z = 66 - k if k < 0 else 70
        pass
    c.room(m - 2, A - 6, 66, m + 2, A, 70, None, None) if False else None
    c.round_room(m, 70, 4, B + 1, A + 5)
    K.spiral(c, m, 70, 1.0, 4.0, B, A, 2.6, -math.pi / 2 + .3 - (A - B) / 2.6, 'polished_diorite'); c.fill(m, B + 1, 70, m, A + 2, 70, 'quartz_pillar[axis=y]'); c.set(m, A + 3, 70, 'soul_lantern[hanging=false]')
    c.room(m - 2, B + 1, 56, m + 2, B + 5, 66, None, tiles)
    c.round_room(m, m, 19, B + 1, B + 8, None, lambda x, y, z: 'polished_deepslate', 3)
    for x in range(m - 20, m + 21):
        for z in range(m - 20, m + 21):
            q = math.hypot(x - m, z - m)
            if q <= 18.5:
                a = abs(math.sin(math.atan2(z - m, x - m) * 4))
                c.set(x, B, z, 'blue_ice' if q < 3 else 'light_blue_glazed_terracotta' if False else 'prismarine_bricks' if abs(q - 10) < .6 or abs(q - 16) < .6 else 'packed_ice' if a < .08 and q < 16 else 'polished_deepslate' if (x + z) % 2 else 'deepslate_tiles')
    for yy in range(4, 16):                                        # the sword's point stands in the middle of it
        w = max(1, (yy - 3) // 3)
        for s in range(-w, w + 1):
            c.set(m + s, yy, m, 'blue_ice' if s == 0 else 'packed_ice')
    for a in range(8):
        t = a * math.pi / 4 + .39
        x, z = round(m + math.cos(t) * 16), round(m + math.sin(t) * 16)
        c.fill(x, B + 1, z, x, B + 8, z, 'quartz_pillar[axis=y]'); c.set(x, B + 5, z, 'sea_lantern')
    c.set(m, B + 1, m + 8, 'prismarine_bricks') if False else None
    c.set(m, B + 1, m - 8, f'{NS}:sword_gate'); c.set(m, B + 1, m - 15, f'{NS}:kokuhaku_boss_seal' if False else 'packed_ice')
    c.minions(m - 13, B + 1, m, KIND, 0, 5); c.minions(m + 13, B + 1, m, KIND, 1, 5)
    c.chest(m, B + 1, m - 17, 'south', 'kokuhaku_tier3'); c.chest(m + 11, B + 1, m - 11, 'west', 'kokuhaku_tier2')
    secret(c, m + 2 + 1, B + 1, 58, 'south', 'east'); c.room(m + 6, B + 1, 56, m + 10, B + 3, 60, None, tiles); c.cut(m + 5, B + 1, 58, m + 6, B + 2, 58)
    c.chest(m + 10, B + 1, 58, 'west', 'fort_hidden'); c.set(m + 8, B + 3, 58, 'soul_lantern[hanging=true]')
    age(c, {A, B}, {'deepslate_bricks', 'cracked_deepslate_bricks', 'polished_deepslate', 'deepslate_tiles', 'cracked_deepslate_tiles'})
    return c.close()


# =============================================================================================== 生命禁域
def laboratory():
    """A house of glass gone wild over a shaft of white rooms, where what was made got out."""
    WH = ('smooth_quartz', 'white_concrete', 'smooth_quartz', 'polished_diorite')
    c = Place('forbidden_laboratory', 81, 84, 1142, ('tuff_bricks', 'polished_tuff', 'chiseled_tuff_bricks', 'tuff'), ('tuff_bricks', 'cobbled_deepslate', 'polished_tuff'), 'waxed_cut_copper', 'spruce_planks', 'spruce_log', 'spruce',
              'tuff_brick_stairs', 'tuff_brick_slab', 'tuff_brick_wall', 'lantern', 'lime', WH)
    m, A, B = 40, 17, 3
    KIND = 'relentless_research'
    pave = ['tuff_bricks'] * 4 + ['polished_tuff'] * 2 + ['moss_block', 'gravel', 'grass_block']
    # ---- the glass house: ribs of copper, green panes, a third of them gone, the forest out through them
    R = 23
    for x in range(81):
        for z in range(81):
            q = math.hypot(x - m, z - m)
            if q <= R + 1.5:
                c.set(x, G - 1, z, 'tuff_bricks'); c.set(x, G, z, c.r.choice(pave) if q > 7 else 'waxed_cut_copper')
            for h in range(0, R + 2):
                e = math.sqrt(q * q + (h * 1.02) ** 2)
                if R - .1 <= e < R + 1.1:
                    a = math.atan2(z - m, x - m)
                    rib = abs(math.sin(a * 6)) * max(q, 3) < 1.15 or h in (0, 1, 9, 16)
                    hole = math.sin(x * .45 + 1) + math.sin(z * .52) + math.sin(h * .61 + x * .2) > 1.0
                    if rib:
                        c.set(x, S + h, z, c.r.choice(('waxed_weathered_cut_copper', 'waxed_oxidized_cut_copper', 'waxed_exposed_cut_copper')))
                    elif not hole:
                        c.set(x, S + h, z, c.r.choice(('green_stained_glass', 'lime_stained_glass', 'glass', 'glass')))
    c.land(39, ['grass_block'] * 5 + ['coarse_dirt', 'gravel', 'moss_block', 'podzol'])
    for i in range(16):                                            # what grows in it, some of it with teeth
        t, q = c.r.random() * 6.28, c.r.uniform(9, 19)
        x, z = round(m + math.cos(t) * q), round(m + math.sin(t) * q)
        if c.get(x, S, z) is None:
            if i % 4 == 0:
                h = c.r.randint(9, 15); c.fill(x, S, z, x, S + h, z, 'jungle_log[axis=y]')
                for a in range(-3, 4):
                    for b in range(-3, 4):
                        if abs(a) + abs(b) < 5:
                            c.put(x + a, S + h + (0 if abs(a) + abs(b) > 2 else 1), z + b, 'jungle_leaves[persistent=true]')
            elif i % 4 == 1:
                h = c.r.randint(3, 6); c.fill(x, S, z, x, S + h, z, 'crimson_stem[axis=y]'); c.set(x, S + h + 1, z, 'shroomlight')
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)):
                    c.put(x + a, S + h + 1, z + b, 'nether_wart_block'); c.put(x + a, S + h, z + b, 'weeping_vines') if False else None
            else:
                c.set(x, S, z, 'moss_block'); c.set(x, S + 1, z, c.r.choice(('azalea', 'flowering_azalea', 'big_dripleaf[facing=south]', 'fern')))
    for i in range(260):
        t, q = c.r.random() * 6.28, c.r.uniform(6, 37)
        x, z = round(m + math.cos(t) * q), round(m + math.sin(t) * q)
        if c.get(x, G, z) in ('grass_block', 'moss_block', 'podzol') and c.get(x, S, z) is None:
            c.set(x, S, z, c.r.choice(('short_grass', 'fern', 'short_grass', 'azalea')))
    # its door, blown outward; the lane of lamps to it
    c.cut(m - 2, S, m + R - 4, m + 2, S + 4, m + R + 3)
    for x in (m - 3, m + 3):
        c.box(x, S, m + R - 3, x, S + 5, m + R + 2, 'waxed_cut_copper')
    c.fill(m - 3, S + 5, m + R - 3, m + 3, S + 5, m + R + 2, 'waxed_cut_copper')
    c.put(m - 4, S, m + R + 5, 'iron_block'); c.put(m - 5, S, m + R + 6, 'iron_trapdoor[facing=north,half=bottom,open=false]')
    for z in range(m + 26, 78, 5):
        for x in (m - 4, m + 4):
            c.put(x, S, z, 'waxed_chiseled_copper'); c.put(x, S + 1, z, 'lightning_rod[facing=up]') if False else c.put(x, S + 1, z, 'ochre_froglight')
        for x in range(m - 2, m + 3):
            c.set(x, G, z, 'tuff_bricks')
    # two coils beside it, that still spark
    for x in (12, 69):
        for z in (22,):
            c.disc(x, z, 4, G, S, lambda a, b, d: 'tuff_bricks')
            for h in range(2, 34):
                r = 2.4 if h < 12 else 1.6 if h < 26 else 1
                c.disc(x, z, r, S + h - 1, S + h - 1, lambda a, b, d: 'waxed_copper_block' if h % 3 else 'waxed_exposed_copper')
                if h in (14, 19, 24, 29):
                    for a, b in c.ring(x, z, 4.2 - (h - 14) * .08):
                        c.set(a, S + h, b, 'waxed_cut_copper')
                    for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2), (3, 0), (-3, 0), (0, 3), (0, -3)):
                        c.put(x + a, S + h, z + b, 'waxed_cut_copper')
            for h in range(33, 39):
                c.disc(x, z, 3.4 - abs(h - 35.5) * .7, S + h, S + h, lambda a, b, d: 'waxed_copper_block' if c.r.random() < .8 else 'pearlescent_froglight')
            c.set(x, S + 39, z, 'lightning_rod[facing=up]')
    # ---- the shaft: a great lift gone down with its rope, a stair of grates round it
    c.round_room(m, m, 8, B + 1, G - 1, lambda x, y, z: 'waxed_cut_copper' if y % 7 == 0 else c.r.choice(WH), 'polished_deepslate')
    for x in range(m - 9, m + 10):
        for z in range(m - 9, m + 10):
            q = math.hypot(x - m, z - m)
            if q <= 8:
                c.b.pop((x, G, z), None); c.set(x, G, z, OPEN)
            elif q <= 9.2 and not (z > m + 6 and abs(x - m) < 3):
                c.set(x, S, z, 'iron_bars')
            if 5.2 < q <= 8:
                c.set(x, A, z, 'waxed_copper_grate' if q < 7 else 'waxed_cut_copper')
            if q < 3.2:
                c.set(x, B, z, 'waxed_copper_block'); c.set(x, B + 1, z, 'iron_block' if q > 2.2 else 'waxed_copper_grate') if q > 2.2 and (x + z) % 2 else None
    for yy in range(B + 2, G + 12):
        c.set(m, yy, m, 'chain[axis=y]') if yy > B + 6 else None
    K.spiral(c, m, m, 5.4, 8.0, A, G, 4.6, math.pi / 2 - .1 - (G - A) / 4.6, 'waxed_cut_copper'); K.spiral(c, m, m, 5.4, 8.0, B, A, 4.6, math.pi / 2 - .6 - (A - B) / 4.6, 'waxed_cut_copper')
    # ---- first storey: a ring of white passages, light in lines along them
    floor = lambda x, y, z: 'white_concrete' if (x + z) % 7 else 'light_gray_concrete'
    def hall(x0, z0, x1, z1, h=5):
        c.room(min(x0, x1) - 1, A + 1, min(z0, z1) - 1, max(x0, x1) + 1, A + h - 1, max(z0, z1) + 1, None, floor)
        along = abs(x1 - x0) > abs(z1 - z0)
        for q in range(min(x0, x1), max(x0, x1) + 1) if along else range(min(z0, z1), max(z0, z1) + 1):
            p = (q, A + h, z0) if along else (x0, A + h, q)
            if q % 4 < 2:
                c.set(*p, 'verdant_froglight[axis=y]' if c.r.random() < .75 else 'waxed_oxidized_copper_bulb[lit=false]')
    for a, b, d, e in ((22, 22, 58, 22), (58, 22, 58, 58), (58, 58, 22, 58), (22, 58, 22, 22), (m, 58, m, m + 8), (m, 22, m, m - 8)):
        hall(a, b, d, e)
    # west: the hall of tanks (a closed fight)
    c.room(4, A + 1, 26, 19, A + 8, 54, None, floor); c.cut(20, A + 1, 39, 20, A + 4, 41); c.cut(21, A + 1, 39, 21, A + 4, 41)
    def tank(x, z, what, broken=False):
        for a in range(-1, 2):
            for b in range(-1, 2):
                c.set(x + a, A + 1, z + b, 'waxed_cut_copper'); c.set(x + a, A + 7, z + b, 'waxed_cut_copper')
                if (a, b) != (0, 0):
                    for y in range(A + 2, A + 7):
                        if not broken or y < A + 4 and c.r.random() < .7:
                            c.set(x + a, y, z + b, 'lime_stained_glass' if abs(a) + abs(b) == 1 else 'waxed_copper_block')
        for y in range(A + 2, A + 7):
            c.set(x, y, z, 'water' if not broken else OPEN)
        if not broken:
            c.set(x, A + 3, z, what); c.set(x, A + 7, z, 'verdant_froglight[axis=y]')
        else:
            c.put(x + 2, A + 1, z, 'slime_block') if False else c.put(x + 2, A + 1, z, 'lime_carpet')
    for i, z in enumerate(range(29, 54, 6)):
        tank(7, z, ('bone_block[axis=y]', 'brain_coral_block', 'nether_wart_block', 'slime_block', 'sculk')[i], i in (1, 3)); tank(16, z, ('horn_coral_block', 'amethyst_block', 'bone_block[axis=x]', 'dried_kelp_block', 'honeycomb_block')[i], i == 2)
    for z in range(28, 54, 8):
        c.set(11, A + 9, z, 'verdant_froglight[axis=y]'); c.set(12, A + 9, z, 'verdant_froglight[axis=y]')
    c.fill(4, A + 1, 38, 4, A + 5, 42, 'waxed_copper_block'); L1 = (5, A + 2, 40); c.set(*L1, 'lever[face=wall,facing=east,powered=false]')
    c.mark(12, A - 1, 40, {'Kind': 'fight', 'Begin': '警報――培養槽が割れた。実験体が脱走している！', 'Say': '実験体は沈黙した。隔離レバーに触れられる', 'Room': [4, A + 1, 26, 19, A + 8, 54], 'Doors': [20, A + 1, 39, 20, A + 4, 41],
           'Spots': [12, A + 1, 30, 12, A + 1, 36, 12, A + 1, 44, 12, A + 1, 50],
           'Waves': L(9, [L(10, [foe('slime', 3, None, {'Size': Int(3)}), foe('zombie_villager', 4, '被験者', arms(None, hp=70))]),
                          L(10, [minion(KIND, 0, 4, 3), foe('cave_spider', 4, None, arms(None, hp=40))]),
                          L(10, [foe('zombie', 1, '合成体零号', {**arms(None, hp=600), 'IsBaby': Byte(0), 'attributes': L(10, [{'id': 'minecraft:generic.max_health', 'base': Double(600)}, {'id': 'minecraft:generic.scale', 'base': Double(1.8)}, {'id': 'minecraft:generic.attack_damage', 'base': Double(14)}, {'id': 'minecraft:generic.movement_speed', 'base': Double(.27)}, {'id': 'minecraft:generic.knockback_resistance', 'base': Double(1)}])}), minion(KIND, 1, 4, 2)])])})
    # east: the containment, cells with their doors torn; the second lever at the end of the live wire
    c.room(61, A + 1, 26, 76, A + 6, 54, None, floor); c.cut(59, A + 1, 39, 60, A + 4, 41)
    for z in range(27, 54, 9):
        for x0, x1, bx in ((61, 65, 66), (72, 76, 71)):
            c.fill(x0, A + 1, z - 1, x1, A + 6, z - 1, 'waxed_cut_copper'); c.fill(x0, A + 1, z + 7, x1, A + 6, z + 7, 'waxed_cut_copper')
            torn = c.r.random() < .5
            for q in range(z, z + 7):
                for y in range(A + 1, A + 7):
                    if not (torn and z + 2 <= q <= z + 4 and y < A + 4):
                        c.set(bx, y, q, 'iron_bars' if y < A + 6 else 'waxed_cut_copper')
            if not torn:
                c.cut(bx, A + 1, z + 3, bx, A + 2, z + 3); c.set(bx, A + 1, z + 3, 'iron_door[facing=%s,half=lower,hinge=left,open=false,powered=false]' % ('west' if bx == 66 else 'east')); c.set(bx, A + 2, z + 3, 'iron_door[facing=%s,half=upper,hinge=left,open=false,powered=false]' % ('west' if bx == 66 else 'east'))
                c.set(bx, A + 1, z + 4, 'waxed_cut_copper'); c.set(bx, A + 2, z + 4, 'waxed_cut_copper'); c.set(bx + (1 if bx == 66 else -1), A + 2, z + 4, 'lever[face=wall,facing=%s,powered=false]' % ('east' if bx == 66 else 'west'))
            c.put(x0 + 2, A + 1, z + 1, c.r.choice(('sculk', 'slime_block', 'bone_block[axis=z]'))); c.put(x0 + 1, A + 1, z + 5, 'cauldron')
    for z in range(28, 54, 6):
        c.set(69, A + 7, z, 'verdant_froglight[axis=y]' if z % 4 else 'waxed_oxidized_copper_bulb[lit=false]')
    c.minions(63, A + 1, 40, KIND, 0, 3); c.minions(74, A + 1, 49, KIND, 1, 3)
    c.chest(76, A + 1, 32, 'west', 'relentless_research_tier1'); c.chest(61, A + 1, 50, 'east', 'relentless_research_tier1')
    c.fill(67, A + 1, 54, 70, A + 5, 54, 'waxed_copper_block'); L2 = (69, A + 2, 53); c.set(*L2, 'lever[face=wall,facing=north,powered=false]')
    for z in (44, 47):
        flamer(c, 68, A, z)
    # north: the study; behind its shelves a room nobody wrote down
    c.room(30, A + 1, 8, 50, A + 6, 19, None, 'spruce_planks'); c.cut(39, A + 1, 20, 41, A + 4, 20)
    for x in range(32, 50, 4):
        c.set(x, A + 1, 12, 'spruce_slab[type=top]'); c.set(x + 1, A + 1, 12, 'spruce_slab[type=top]'); c.set(x, A + 2, 12, c.r.choice(('brewing_stand', 'lantern[hanging=false]', 'decorated_pot', 'flower_pot')))
        c.fill(x, A + 1, 8, x + 1, A + 3, 8, 'bookshelf')
    c.set(40, A + 1, 15, 'lectern[facing=south]'); c.chest(50, A + 1, 18, 'west', 'relentless_research_tier2'); K.trial(c, 34, A + 1, 16, 'bogged', None, 6, 3); K.vault(c, 46, A + 1, 8, 'south', 'fort_hidden')
    for x in (35, 45):
        c.set(x, A + 7, 14, 'ochre_froglight[axis=y]')
    secret(c, 29, A + 1, 13, 'south', 'west'); c.room(20, A + 1, 11, 25, A + 3, 16, 'sculk', 'sculk'); c.cut(26, A + 1, 13, 26, A + 2, 13)
    c.chest(20, A + 1, 13, 'east', 'fort_hidden'); c.chest(20, A + 1, 15, 'east', 'fort_armory'); c.set(23, A + 3, 13, 'soul_lantern[hanging=true]')
    # ---- second storey: the heart
    c.room(m - 3, B + 1, m + 8, m + 3, B + 6, m + 16, None, floor)
    for x in range(m - 3, m + 4):
        for k in range(1, 7):
            c.set(x, B + k, m + 12, 'waxed_cut_copper' if abs(x - m) > 1 or k > 4 else 'iron_block'); c.set(x, B + k, m + 13, 'waxed_cut_copper' if abs(x - m) > 1 or k > 4 else 'waxed_copper_block')
    c.mark(m, B - 1, m + 12, {'Kind': 'seals', 'Levers': [*L1, *L2], 'Door': [m - 1, B + 1, m + 12, m + 1, B + 4, m + 13], 'Say': '隔離解除――炉心区画の隔壁が開いた'})
    hz = m + 27
    c.round_room(m, 62, 15, B + 1, B + 8, lambda x, y, z: 'sculk' if math.sin(x * .8) + math.sin(z * .7 + y) > .9 else c.r.choice(WH), 'polished_deepslate', 0)
    for x in range(m - 16, m + 17):
        for z in range(46, 79):
            q = math.hypot(x - m, z - 62)
            if q <= 14.6:
                n = math.sin(x * .6) + math.sin(z * .7) + math.sin((x - z) * .3)
                c.set(x, B, z, 'waxed_copper_grate' if 6 < q < 7.4 else 'verdant_froglight[axis=y]' if q < 2 else 'sculk' if n > .7 else 'polished_deepslate' if q < 6 else 'white_concrete')
                if q < 14 and n > 1.5:
                    c.put(x, B + 1, z, 'sculk_vein[down=true]') if False else None
    for a in range(8):
        t = a * math.pi / 4 + .39
        x, z = round(m + math.cos(t) * 13), round(62 + math.sin(t) * 13)
        c.fill(x, B + 1, z, x, B + 8, z, 'waxed_cut_copper'); c.set(x, B + 4, z, 'verdant_froglight[axis=y]')
        x, z = round(m + math.cos(t) * 5), round(62 + math.sin(t) * 5)
        if a % 2 == 0:
            for y in range(B + 5, B + 9):
                c.set(x, y, z, 'chain[axis=y]')
    c.set(m, B + 1, 60, f'{NS}:laboratory_gate'); c.set(m, B + 1, 72, f'{NS}:forbidden_arcana_boss_seal')
    c.minions(m - 11, B + 1, 62, KIND, 0, 5); c.minions(m + 11, B + 1, 62, KIND, 1, 5)
    c.chest(m, B + 1, 75, 'north', 'relentless_research_tier3'); c.chest(m - 9, B + 1, 70, 'east', 'relentless_research_tier2')
    age(c, {A, B}, set(WH) | {'white_concrete', 'light_gray_concrete'}, rubble='tuff_brick', p=.05)
    return c.close()


# =============================================================================================== 悲劇劇場
def theatre():
    """An opera house gone dark: the house, the stage where the play begins again, the machines and the lake under it."""
    c = Place('tragedy_theatre', 81, 86, 1143, ('polished_blackstone_bricks', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'polished_blackstone'), ('blackstone', 'polished_blackstone_bricks', 'cobbled_deepslate'), 'gilded_blackstone',
              'dark_oak_planks', 'dark_oak_log', 'dark_oak', 'polished_blackstone_brick_stairs', 'polished_blackstone_brick_slab', 'polished_blackstone_brick_wall', 'soul_lantern', 'red',
              ('polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'blackstone', 'polished_blackstone'))
    m, A, B, KIND = 40, 17, 3, 'cursed_love'
    c.land(39, ['polished_blackstone_bricks', 'blackstone', 'cobbled_deepslate', 'coarse_dirt', 'podzol', 'gravel'])
    x0, x1, z0, z1, H = 18, 62, 10, 66, 22
    # ---- the house: walls with tall blind arches, a front of columns, a mansard and a dome
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c.set(x, G, z, 'dark_oak_planks' if 14 < z < 54 else 'polished_blackstone' if (x + z) % 2 else 'red_nether_bricks')
            c.set(x, G - 1, z, 'blackstone')
    for t in (0, 1):
        for x, z in frame(x0 + t, z0 + t, x1 - t, z1 - t):
            for k in range(1, H + 1):
                c.set(x, G + k, z, c.stone(x, G + k, z) if not t else 'red_nether_bricks' if k > 4 else 'dark_oak_planks')
    c.cut(x0 + 2, S, z0 + 2, x1 - 2, G + H, z1 - 2)
    for z in range(z0 + 3, z1 - 2, 7):
        for x, w in ((x0, 'west'), (x1, 'east')):
            dx = -1 if x == x0 else 1
            for d, top in ((1, H - 1), (2, H - 9)):
                c.box(x + dx * d, S, z, x + dx * d, G + top, z); c.set(x + dx * d, G + top + 1, z, f'polished_blackstone_brick_stairs[facing={"east" if dx < 0 else "west"},half=bottom]')
            c.set(x + dx, G + H + 1, z, 'polished_blackstone_brick_wall[up=true]'); c.set(x + dx, G + H + 2, z, 'soul_lantern[hanging=false]')
            if z + 5 < z1:
                K.lancets(c, x, S + 4, z + 1, w, 11, 5, 'red_stained_glass_pane')
    c.pale = c.stone
    ring = frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1)
    for i, (x, z) in enumerate(ring):
        c.put(x, G + H, z, 'polished_blackstone_bricks'); c.put(x, G + H + 1, z, 'gilded_blackstone' if i % 7 == 0 else 'polished_blackstone_brick_wall[up=true]')
    c.fill(x0, G + H + 1, z0, x1, G + H + 1, z1, 'dark_oak_planks')
    K.hip(c, x0 + 1, z0 + 1, x1 - 1, z1 - 1, G + H + 2, 1.7, 0, flat=26)
    # the dome over the house, a lantern on it
    for k in range(0, 15):
        for x in range(m - 16, m + 17):
            for z in range(20, 54):
                q, q0, q1 = math.hypot(x - m, z - 37), math.sqrt(max(0, 14.4 ** 2 - k * k)), math.sqrt(max(0, 14.4 ** 2 - (k + 1) ** 2))
                if q1 - 1.3 < q <= q0:
                    c.set(x, G + H + 9 + k, z, 'waxed_oxidized_cut_copper' if abs(math.sin(5 * math.atan2(z - 37, x - m))) > .22 else 'polished_blackstone_bricks')
    c.fill(m - 1, G + H + 23, 36, m + 1, G + H + 27, 38, 'red_stained_glass'); c.set(m, G + H + 25, 37, 'shroomlight'); K.cone(c, m, 37, 2.4, G + H + 28, 5, 1)
    for x in range(m - 13, m + 14):                                # open within, up into it
        for z in range(24, 51):
            if math.hypot(x - m, z - 37) < 12.6:
                for y in range(G + H + 1, G + H + 9):
                    c.b.pop((x, y, z), None)
    # the front: steps, six columns, a pediment, two masks
    for k in range(4):
        c.fill(m - 19 + k, S, z1 + 9 - k * 1 - 0, m + 19 - k, S + k - 0, z1 + 9 - k, 'polished_blackstone_bricks')
    c.fill(m - 16, S, z1 + 1, m + 16, S + 3, z1 + 5, 'polished_blackstone_bricks')
    for x in range(m - 15, m + 16, 6):
        c.fill(x, S + 4, z1 + 4, x + 1, S + 17, z1 + 5, 'polished_basalt[axis=y]'); c.fill(x - 1, S + 4, z1 + 3, x + 2, S + 4, z1 + 6, 'polished_blackstone'); c.fill(x - 1, S + 17, z1 + 3, x + 2, S + 17, z1 + 6, 'chiseled_polished_blackstone')
    c.fill(m - 17, S + 18, z1 + 1, m + 17, S + 19, z1 + 6, 'polished_blackstone_bricks')
    for k in range(0, 9):
        w = 17 - k * 2
        c.fill(m - w, S + 20 + k, z1 + 1, m + w, S + 20 + k, z1 + 5, 'polished_blackstone_bricks')
        for s in (-1, 1):
            c.set(m + s * (w + 1), S + 20 + k, z1 + 6, 'gilded_blackstone'); c.set(m + s * w, S + 20 + k, z1 + 6, 'polished_blackstone_brick_wall[up=true]')
    for a in range(-5, 6):                                          # a wheel of red glass in it, three figures against the sky
        for b in range(-5, 6):
            q = math.hypot(a, b)
            if q < 4.6:
                t = math.atan2(b, a)
                c.set(m + a, S + 25 + b, z1 + 6, 'gilded_blackstone' if q > 3.6 else 'polished_blackstone_bricks' if q > 1.4 and abs(math.sin(t * 3)) < .3 else 'red_stained_glass')
                c.set(m + a, S + 25 + b, z1 + 5, 'shroomlight' if q < 3 and (a + b) % 2 == 0 else 'polished_blackstone_bricks')
    for x, y in ((m, S + 29), (m - 16, S + 20), (m + 16, S + 20)):
        c.set(x, y, z1 + 4, 'chiseled_polished_blackstone'); c.fill(x, y + 1, z1 + 4, x, y + 3, z1 + 4, 'polished_diorite'); c.set(x, y + 4, z1 + 4, 'calcite')
        for s_ in (-1, 1):
            c.set(x + s_, y + 3, z1 + 4, 'diorite_wall[up=true]')
        c.set(x + 1, y + 4, z1 + 4, 'end_rod[facing=up]')
    c.cut(m - 2, S + 4, z1 - 1, m + 2, S + 11, z1 + 3)
    for x in range(m - 2, m + 3):
        for q in range(z1 - 1, z1 + 1):
            c.box(x, S, q, x, S + 3, q)
    for x in (m - 9, m + 9):
        K.hanging(c, x - 1, S + 16, z1 + 1, 3, 11, 'red', 'black')
    # ---- the foyer, two stairs down into the house
    for x in range(x0 + 2, x1 - 1):
        for z in range(56, z1 - 1):
            c.box(x, S, z, x, S + 3, z, 'blackstone'); c.set(x, S + 3, z, 'polished_blackstone' if (x + z) % 2 else 'red_nether_bricks')
    for k in range(4):
        c.fill(m - 9, S + 3 - k, 55 - k, m + 9, S + 3 - k, 55 - k, 'polished_blackstone_brick_stairs[facing=south,half=bottom]')
        for q in range(0, 3 - k):
            c.fill(m - 9, S + q, 55 - k, m + 9, S + q, 55 - k, 'blackstone')
    c.fill(m - 2, S + 4, 56, m + 2, S + 4, z1 - 2, 'red_carpet')
    for x in (24, 32, 48, 56):
        c.fill(x, S + 4, 60, x, G + H, 60, 'polished_basalt[axis=y]'); c.torch(x, S + 8, 59, 'north') if False else c.set(x, S + 4, 60, 'gilded_blackstone')
        K.chandelier(c, x, G + H, 57, 1, 8)
    # ---- the house: rows of seats, two tiers of boxes round it, the chandelier that fell and the one that hangs
    for z in range(36, 52, 2):
        for x in range(25, 56):
            if abs(x - m) > 1 and (x * 7 + z) % 13 and not (math.hypot(x - 46, z - 42) < 4):
                c.set(x, S, z, 'crimson_stairs[facing=south,half=bottom]')
            elif abs(x - m) <= 1:
                c.set(x, S, z, 'red_carpet'); c.set(x, S, z + 1, 'red_carpet')
    for t, f in enumerate((7, 14)):
        for x in range(x0 + 2, x1 - 1):
            for z in range(30, 56):
                q = min(x - x0 - 2, x1 - 2 - x, 55 - z)
                if q < 5:
                    c.set(x, S + f, z, 'dark_oak_planks'); c.set(x, S + f - 1, z, 'polished_blackstone_brick_slab[type=top]') if q == 4 else None
                    if q == 4:
                        c.set(x, S + f + 1, z, 'gilded_blackstone' if (x + z) % 5 == 0 else 'crimson_planks'); c.set(x, S + f - 1, z, 'red_nether_brick_slab[type=top]')
                    elif q == 2 and (x + z) % 2 == 0:
                        c.set(x, S + f + 1, z, 'crimson_stairs[facing=south,half=bottom]') if z < 54 else None
                if q == 4 and (x + z) % 9 == 0:
                    c.fill(x, S, z, x, S + f - 2, z, 'polished_basalt[axis=y]') if t == 0 else c.fill(x, S + 8, z, x, S + f - 2, z, 'polished_basalt[axis=y]')
    for (x, f) in ((x0 + 3, 7), (x1 - 3, 7)):                         # ladders behind to the boxes
        for y in range(S, S + 15):
            c.set(x, y, 55, 'ladder[facing=north]'); c.put(x, y, 56, 'blackstone')
    K.chandelier(c, m, G + H + 22, 37, 5, 9)
    for a in range(-4, 5):                                          # the other lies in the stalls
        for b in range(-4, 5):
            if 2.6 < math.hypot(a, b) < 3.8:
                c.set(46 + a, S + (1 if a > 1 else 0), 42 + b, 'gold_block' if (a + b) % 3 else 'raw_gold_block')
    c.set(46, S, 42, 'chain[axis=y]'); c.set(46, S + 1, 42, 'chain[axis=y]'); c.put(44, S, 40, 'candle[candles=3,lit=true]'); c.put(48, S, 44, 'candle[candles=2,lit=true]')
    # ---- the stage: its arch, the curtain half drawn, a painted night; the first act is a closed fight
    c.fill(x0 + 2, S, 14, x1 - 2, S + 1, 31, 'dark_oak_planks')
    for k in range(2):
        c.fill(m - 3, S + 1 - k, 32 + k, m + 3, S + 1 - k, 32 + k, 'dark_oak_stairs[facing=north,half=bottom]'); c.fill(m - 3, S, 32, m + 3, S, 32, 'dark_oak_planks') if k == 0 else None
    for x in range(x0 + 2, x1 - 1):
        u = abs(x - m)
        for y in range(S + 2, G + H + 1):
            if u > 15 or y > S + 17 - max(0, u - 9) * .5:
                c.set(x, y, 30, 'red_nether_bricks' if u < 17 or y > S + 17 else 'polished_blackstone_bricks')
                if u in (16,) or abs(y - (S + 18)) < 1 and u < 16:
                    c.set(x, y, 31, 'gilded_blackstone' if (x + y) % 3 == 0 else 'gold_block' if False else 'polished_blackstone_bricks')
            elif u > 10 - (y - S) * .12:
                c.set(x, y, 29, 'red_wool' if (x % 3) else 'red_concrete')
    for x in range(m - 13, m + 14):
        for y in range(S + 2, S + 16):
            n = math.hypot(x - m - 6, y - S - 11)
            c.set(x, y, 14, 'glowstone' if n < 2.4 else 'black_wool' if y > S + 6 + math.sin(x * .5) * 2 else 'gray_wool' if y > S + 4 else 'black_concrete')
    for x in (m - 9, m + 8):                                         # a balcony of boards, a tree of boards, for the last scene
        c.fill(x, S + 2, 18, x, S + 7, 18, 'dark_oak_log[axis=y]')
    c.fill(m - 11, S + 7, 17, m - 7, S + 7, 19, 'dark_oak_planks')
    for x in range(m + 5, m + 12):
        c.put(x, S + 8 + (x % 2), 18, 'crimson_hyphae[axis=x]') if False else c.put(x, S + 8, 18, 'nether_wart_block')
    c.set(m, S + 2, 20, 'red_bed[facing=north,part=foot]', {'id': 'minecraft:bed'}); c.set(m, S + 2, 19, 'red_bed[facing=north,part=head]', {'id': 'minecraft:bed'}); c.set(m + 1, S + 2, 19, 'wither_rose') if False else c.set(m + 1, S + 2, 19, 'potted_wither_rose')
    L1 = (x0 + 3, S + 3, 22); c.set(x0 + 2, S + 3, 22, 'gilded_blackstone'); c.set(*L1, 'lever[face=wall,facing=east,powered=false]')
    c.mark(m, G - 1, 24, {'Kind': 'fight', 'Begin': '――第一幕。幕が上がる。観客席の扉が閉ざされた', 'Say': '第一幕は終わった。舞台袖の仕掛けに触れられる', 'Room': [x0 + 2, S + 2, 15, x1 - 2, S + 14, 28],
           'Doors': [m - 14, S + 2, 29, m + 14, S + 4, 29], 'Spots': [m - 8, S + 2, 22, m + 14, S + 2, 24, m - 4, S + 2, 25, m + 4, S + 2, 25],
           'Waves': L(9, [L(10, [foe('vindicator', 3, '仮面の役者', arms(item('iron_sword', 1, {'sharpness': 3}), None, None, None, None, item('carved_pumpkin'), hp=90)), foe('vex', 3)]),
                          L(10, [minion(KIND, 0, 4, 3), foe('witch', 1, '毒を盛る侍女', {})]),
                          L(10, [foe('vindicator', 1, '嫉妬の公爵', arms(item('netherite_sword', 1, {'sharpness': 5}), hp=560, **suit('netherite', 3))), foe('evoker', 1, '哀れな花嫁', arms(None, hp=260)), minion(KIND, 1, 4, 2)])])})
    c.chest(x1 - 3, S + 2, 16, 'west', 'cursed_love_tier1'); c.chest(26, S + 8, 53, 'north', 'fort_armory')
    # ---- under the stage: the trap, the machine room, the wardrobe
    c.room(24, A + 1, 13, 56, A + 9, 33, None, 'dark_oak_planks')
    for x in range(26, 56, 6):
        for z in (15, 31):
            c.fill(x, A + 1, z, x, A + 9, z, 'dark_oak_log[axis=y]')
        c.fill(x, A + 9, 14, x, A + 9, 32, 'dark_oak_log[axis=z]')
    for x in range(m + 8, m + 11):                                   # the stage's own trap, a stair under it
        for z in range(16, 28):
            k = z - 16
            y = S + 1 - k
            for yy in range(y, S + 2):
                c.set(x, yy, z, OPEN) if yy <= G else c.b.pop((x, yy, z), None)
            if y > A:
                c.set(x, y - 1, z, 'dark_oak_stairs[facing=north,half=bottom]')
                for q in range(1, 5):
                    if y - 1 + q <= S + 1:
                        c.set(x, y - 1 + q, z, OPEN) if y - 1 + q <= G else c.b.pop((x, y - 1 + q, z), None)
    for x in (m + 7, m + 11):
        for z in range(15, 28):
            c.put(x, S + 2, z, 'polished_blackstone_brick_wall[up=true]') if z % 2 else None
    def wheel(cx, cy, z, r):
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                q = math.hypot(a, b)
                if r - 1 < q <= r + .3 or abs(a) < .6 and q < r or abs(b) < .6 and q < r:
                    c.set(cx + a, cy + b, z, 'stripped_dark_oak_wood[axis=x]' if q > r - 1 else 'dark_oak_fence' if q else 'gilded_blackstone')
        for a in range(8):
            c.put(round(cx + math.cos(a * math.pi / 4) * (r + 1)), round(cy + math.sin(a * math.pi / 4) * (r + 1)), z, 'dark_oak_planks')
    wheel(31, A + 5, 24, 3); wheel(37, A + 4, 24, 2); wheel(30, A + 5, 20, 3)
    for x, z in ((28, 29), (34, 28), (52, 17)):
        for y in range(A + 5, A + 10):
            c.put(x, y, z, 'chain[axis=y]')
        c.set(x, A + 4, z, 'soul_lantern[hanging=true]')
    c.minions(28, A + 1, 17, KIND, 0, 3); c.minions(45, A + 1, 30, KIND, 1, 3); c.chest(25, A + 1, 32, 'north', 'cursed_love_tier1')
    # east: the wardrobe, mirrors and empty clothes; the second seal is behind the wrong mirror
    c.room(60, A + 1, 14, 74, A + 5, 38, None, 'crimson_planks'); c.room(57, A + 1, 22, 59, A + 4, 24, None, 'dark_oak_planks')
    for i, (x, z) in enumerate(((63, 17), (63, 21), (63, 27), (63, 31), (63, 35), (71, 17), (71, 21), (71, 27), (71, 31), (71, 35))):
        c.ents.append(((x + .5, float(A + 1), z + .5), (x, A + 1, z), {'id': 'minecraft:armor_stand', 'PersistenceRequired': Byte(1), 'Rotation': L(5, [Float(-90 if x < 66 else 90), Float(0)]),
                       'ArmorItems': L(10, [item('golden_boots'), item('leather_leggings'), item('golden_chestplate' if i % 2 else 'leather_chestplate'), item('carved_pumpkin' if i % 3 == 0 else 'golden_helmet')])}))
    for z in range(15, 38, 5):
        c.fill(67, A + 1, z, 67, A + 4, z + 2, 'light_gray_stained_glass'); c.fill(66, A + 5, z + 1, 68, A + 5, z + 1, 'soul_lantern[hanging=true]') if z % 2 else None
    secret(c, 75, A + 1, 26, 'south', 'east'); c.room(78, A + 1, 24, 79, A + 3, 28, None, 'gilded_blackstone')
    L2 = (79, A + 2, 27); c.set(80, A + 2, 27, 'gilded_blackstone'); c.set(*L2, 'lever[face=wall,facing=west,powered=false]'); c.chest(79, A + 1, 24, 'west', 'cursed_love_tier2'); c.chest(78, A + 1, 28, 'north', 'fort_hidden')
    # west: the paint shop, a trial in it
    c.room(4, A + 1, 14, 20, A + 6, 32, None, 'polished_blackstone'); c.room(21, A + 1, 22, 23, A + 4, 24, None, 'dark_oak_planks')
    for z, col in zip(range(15, 32, 3), ('red', 'orange', 'yellow', 'blue', 'purple', 'black')):
        c.fill(4, A + 1, z, 4, A + 4, z + 1, f'{col}_wool'); c.set(6, A + 1, z, 'barrel[facing=up]')
    K.trial(c, 13, A + 1, 23, 'vindicator', {'HandItems': L(10, [item('iron_axe'), {}])}, 6, 3); K.vault(c, 12, A + 1, 14, 'south', 'fort_hidden'); K.chandelier(c, 13, A + 6, 27, 2, 1); K.chandelier(c, 13, A + 6, 18, 2, 1)
    # ---- the lake: down behind the seals' door, over the water by candlelight to the organ
    c.room(m - 2, A + 1, 34, m + 2, A + 5, 44, None, 'polished_blackstone')
    for x in range(m - 2, m + 3):
        for k in range(1, 6):
            c.set(x, A + k, 38, 'red_wool' if abs(x - m) < 2 and k < 5 else 'gilded_blackstone'); c.set(x, A + k, 39, 'red_concrete' if abs(x - m) < 2 and k < 5 else 'polished_blackstone_bricks')
    c.mark(m, A - 1, 38, {'Kind': 'seals', 'Levers': [*L1, *L2], 'Door': [m - 1, A + 1, 38, m + 1, A + 4, 39], 'Say': '――最終幕。緋色の緞帳が落ち、地下の湖への道が開いた'})
    c.round_room(m, 47, 4, B + 1, A + 5); K.spiral(c, m, 47, 1.0, 4.0, B, A, 2.6, -math.pi / 2 + .3 - (A - B) / 2.6, 'polished_blackstone_bricks'); c.fill(m, B + 1, 47, m, A + 2, 47, 'polished_basalt[axis=y]'); c.set(m, A + 3, 47, 'soul_lantern[hanging=false]')
    cx, cz = m, 47
    c.room(12, B + 1, 14, 68, B + 9, 40, lambda x, y, z: c.r.choice(('blackstone', 'deepslate', 'cobbled_deepslate', 'blackstone')), 'blackstone'); c.room(m - 2, B + 1, 41, m + 2, B + 5, 44, None, 'polished_blackstone')
    K.ribs(c, 12, 14, 68, 40, B, B + 9, 'x', 9, 5, 'polished_blackstone_bricks')
    for x in range(12, 69):
        for z in range(14, 41):
            shore = z > 37 + math.sin(x * .4) * 1.2 or math.hypot((x - m) / 1.5, z - 22) < 9 or abs(x - m) <= 1 and z % 3 != 0
            c.set(x, B - 1, z, 'blackstone'); c.set(x, B - 2, z, 'blackstone')
            c.set(x, B, z, 'polished_blackstone_bricks' if shore and abs(x - m) > 1 and z < 35 else 'polished_blackstone' if shore else 'water')
            if not shore:
                c.set(x, B - 1, z, 'water' if c.r.random() < .93 else 'sea_lantern')
            elif c.r.random() < .07 and z < 34:
                c.put(x, B + 1, z, 'candle[candles=%d,lit=true]' % c.r.randint(1, 4))
    for x in range(14, 68, 7):
        for z in (17, 34):
            if math.hypot((x - m) / 1.5, z - 22) > 10:
                c.put(x, B, z, 'lily_pad') if False else None
    for i in range(-7, 8):                                          # the organ at the head of the island
        h = 7 - abs(i) // 2
        c.fill(m + i, B + 1, 14, m + i, B + h, 14, 'waxed_copper_block' if i % 2 else 'gold_block')
        c.set(m + i, B + 1, 15, 'dark_oak_planks')
    c.fill(m - 2, B + 1, 16, m + 2, B + 1, 16, 'dark_oak_slab[type=top]'); c.set(m, B + 1, 17, 'dark_oak_stairs[facing=south,half=bottom]')
    c.set(m, B + 1, 23, f'{NS}:tragedy_gate')
    c.minions(m - 10, B + 1, 20, KIND, 0, 5); c.minions(m + 10, B + 1, 20, KIND, 1, 5)
    c.chest(m - 4, B + 1, 17, 'south', 'cursed_love_tier3'); c.chest(m + 4, B + 1, 17, 'south', 'cursed_love_tier2')
    age(c, {A, B}, {'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'blackstone', 'polished_blackstone', 'deepslate', 'cobbled_deepslate', 'dark_oak_planks'}, rubble='blackstone')
    return c.close()


# =============================================================================================== 商人の取引所
def exchange():
    """A caravanserai: a court of arcades with an inn over them, a great tiled gate, a domed market in the middle of it."""
    c = Place('trader_exchange', 65, 74, 1144, ('smooth_sandstone', 'cut_sandstone', 'sandstone', 'smooth_sandstone'), ('sandstone', 'cut_sandstone', 'smooth_sandstone'), 'cut_sandstone', 'acacia_planks', 'acacia_log', 'acacia',
              'sandstone_stairs', 'smooth_sandstone_slab', 'sandstone_wall', 'lantern', 'cyan', ('sandstone', 'cut_sandstone', 'smooth_sandstone', 'packed_mud'))
    m = 32
    tiles = ('cyan_terracotta', 'light_blue_glazed_terracotta', 'dark_prismarine', 'prismarine_bricks')
    for x in range(65):                                             # trodden ground round it, square as it is, its edge broken
        for z in range(65):
            if min(x, z, 64 - x, 64 - z) >= 1.2 + math.sin(x * .7) + math.sin(z * .6 + 1):
                n = math.sin(x * .33 + math.sin(z * .21) * 2) + math.sin(z * .29 - x * .13 + 1) + (c.r.random() - .5) * .9
                c.set(x, G - 1, z, 'dirt'); c.set(x, G, z, ('coarse_dirt', 'packed_mud', 'gravel', 'grass_block', 'grass_block', 'grass_block')[min(5, max(0, int((n + 2.2) / 4.4 * 6)))])
    a, b, i0, i1, H = 7, 57, 16, 48, 11
    for x in range(a, b + 1):
        for z in range(a, b + 1):
            e = min(x - a, z - a, b - x, b - z)
            c.set(x, G - 1, z, 'sandstone')
            c.set(x, G, z, c.r.choice(('cut_sandstone', 'smooth_sandstone', 'packed_mud', 'mud_bricks')) if e > 8 else 'acacia_planks' if e < 6 else 'cut_sandstone')
            for y in range(S, S + H + 1):
                if e <= 1 or e == 8 and ((x - a) % 4 == 0 if z in (i0 - 1, i1 + 1) else (z - a) % 4 == 0) and y != S + 5:
                    c.set(x, y, z, 'terracotta' if y in (S + 5,) and e == 0 else c.stone(x, y, z))
                elif e == 5:
                    c.set(x, y, z, 'white_terracotta' if y not in (S + 5, S + H) else 'cut_sandstone')
            if e <= 8:
                c.set(x, S + 5, z, 'acacia_planks' if 1 < e < 8 else 'cut_sandstone'); c.set(x, S + H, z, 'smooth_sandstone')
            if e == 8 or e == 7:
                if (x + z) % 4 != 1 and e == 8:
                    c.set(x, S + 4, z, 'sandstone_stairs[facing=%s,half=top]' % ('north' if z in (i0 - 1,) else 'south' if z == i1 + 1 else 'west' if x < m else 'east')) if c.get(x, S + 4, z) is None else None
                    c.set(x, S + 6, z, 'acacia_fence') if c.get(x, S + 6, z) is None else None
    for i, (x, z) in enumerate(frame(a, a, b, b)):                   # the parapet, stepped; a band of blue under it
        c.set(x, S + H + 1, z, 'cut_sandstone'); c.set(x, S + H - 1, z, tiles[i % 3])
        if i % 4 < 2:
            c.set(x, S + H + 2, z, 'smooth_sandstone_slab[type=bottom]' if i % 4 else 'cut_sandstone')
    for x, z in frame(i0 - 1, i0 - 1, i1 + 1, i1 + 1):
        c.set(x, S + H + 1, z, 'sandstone_wall[up=true]')
    # the rooms: a wall and a door every bay
    for k in range(a + 8, b - 7, 8):
        for u0, u1 in ((a + 2, a + 4), (b - 4, b - 2)):
            for y in list(range(S, S + 5)) + list(range(S + 6, S + H)):
                for u in range(u0, u1 + 1):
                    c.set(u, y, k, 'white_terracotta'); c.set(k, y, u, 'white_terracotta')
    colours = ('red', 'yellow', 'lime', 'light_blue', 'orange', 'magenta', 'cyan', 'purple')
    n = 0
    for k in range(a + 11, b - 8, 8):
        for w, (x, z), (ox, oz) in (('west', (a + 5, k), (1, 0)), ('east', (b - 5, k), (-1, 0)), ('north', (k, a + 5), (0, 1)), ('south', (k, b - 5), (0, -1))):
            if w == 'south' and abs(k - m) < 5:
                continue
            for f in (S, S + 6):
                for y in range(f, f + 3):
                    for q in (0, 1) if f == S else (0,):
                        c.cut(x + (q if oz else 0), y, z + (q if ox else 0), x + (q if oz else 0), y, z + (q if ox else 0))
                bx, bz = x - ox * 3, z - oz * 3                       # the inner corner of the room
                if f == S:
                    c.put(bx, f, bz, 'barrel[facing=up]'); c.put(bx + (1 if oz else 0), f, bz + (1 if ox else 0), c.r.choice(('decorated_pot', 'composter', 'loom[facing=south]', 'cartography_table', 'barrel[facing=up]')))
                else:
                    c.bed(bx + (0 if oz else 0), f, bz, colours[n % 8], 'south' if not oz or oz > 0 else 'north') if c.get(bx, f, bz + (1 if not oz or oz > 0 else -1)) is None else None
                    n += 1
                c.put(bx + (-1 if oz else 0), f + (4 if f == S else 4), bz + (-1 if ox else 0), 'lantern[hanging=true]')
            for y in (S + 7, S + 8):                                  # windows outward, with their lattice
                o = (x - ox * 5, z - oz * 5); q = (x - ox * 4, z - oz * 4)
                c.b.pop((o[0], y, o[1]), None); c.set(q[0], y, q[1], 'acacia_fence')
            # an awning over each shop
            if (k // 8) % 2 or w in ('west', 'east'):
                for q in range(-1, 3):
                    for d in (4, 5):
                        c.put(x + ox * d + (q if oz else 0), S + 4 - (d - 4), z + oz * d + (q if ox else 0), f'{colours[(n + (0 if q % 2 else 3)) % 8]}_wool' if q % 2 else 'white_wool')
    # corner towers with small domes
    for x, z in ((a + 1, a + 1), (b - 1, a + 1), (a + 1, b - 1), (b - 1, b - 1)):
        for y in range(G, S + H + 6):
            c.disc(x, z, 4.3 if y < S + 3 else 3.9, y, y, lambda p, q, r: c.stone(p, q, r) if q != S + H + 3 else tiles[(p + r) % 3])
        for p, q in c.ring(x, z, 4.6):
            c.set(p, S + H + 5, q, 'cut_sandstone')
        for k in range(0, 5):
            c.disc(x, z, math.sqrt(max(0, 4.2 ** 2 - k * k)), S + H + 6 + k, S + H + 6 + k, lambda p, q, r: 'waxed_oxidized_cut_copper' if (p + r) % 5 else 'prismarine_bricks')
        c.set(x, S + H + 11, z, 'gold_block'); c.set(x, S + H + 12, z, 'lightning_rod[facing=up]')
    # the great gate: a tall face of tiles, a pointed arch deep in it
    c.box(m - 8, G, b - 6, m + 8, S + 19, b + 2)
    for x in range(m - 8, m + 9):
        for y in range(S, S + 20):
            u = abs(x - m)
            if u > 5 or y > S + 14:
                rim = u in (8, 6) or y in (S + 15, S + 19)
                c.set(x, y, b + 2, 'cut_sandstone' if rim else tiles[(x * (1 if x < m else -1) + y) % 4])
        if x % 2 == 0:
            c.set(x, S + 20, b + 2, 'cut_sandstone'); c.set(x, S + 20, b - 6, 'cut_sandstone')
    for d in range(0, 9):
        z = b + 2 - d
        w, h = (5, 13) if d < 4 else (2, 5)
        for x in range(m - w, m + w + 1):
            top = S + h - int(abs(x - m) ** 1.6 * (.62 if w == 5 else .5))
            c.cut(x, S, z, x, top, z)
        for x in range(m - 2, m + 3):
            c.set(x, G, z, 'cut_sandstone' if abs(x - m) < 2 else 'prismarine_bricks')
    for x in range(m - 4, m + 5):                                     # stalactites of plaster under the arch
        for y in range(S + 8, S + 14):
            if c.get(x, y, b - 1) is None and c.get(x, y + 1, b - 1):
                c.set(x, y, b - 1, 'sandstone_stairs[facing=north,half=top]')
    c.fill(m - 3, S + 7, b - 2, m + 3, S + 7, b - 2, tiles[1]); c.hang(m, S + 13, b, 4)
    for x in (m - 8, m + 8):
        c.disc(x, b - 2, 1.6, S + 20, S + 27, lambda p, q, r: tiles[q % 4] if q % 4 == 0 else 'smooth_sandstone'); c.disc(x, b - 2, 2.6, S + 28, S + 28, lambda p, q, r: 'cut_sandstone')
        c.disc(x, b - 2, 1.3, S + 29, S + 31, lambda p, q, r: 'acacia_log[axis=y]' if q < S + 31 and (p, r) != (x, b - 2) else 'shroomlight' if q < S + 31 else 'waxed_oxidized_cut_copper'); c.set(x, S + 32, b - 2, 'lightning_rod[facing=up]')
        c.torch(x + (3 if x < m else -3), S + 3, b + 2, 'south') if False else None
        F.hanging(c, x - 1 + (1 if x < m else -1) * 0, S + 12, b + 3, 3, 8, 'cyan', 'yellow')
    # the market in the middle: eight sides, a dome of copper, water under it
    for k in range(8):
        t = k * math.pi / 4 + math.pi / 8
        x, z = round(m + math.cos(t) * 8.6), round(m + math.sin(t) * 8.6)
        c.box(x, S, z, x, S + 7, z, 'smooth_sandstone'); c.set(x, S, z, 'chiseled_sandstone'); c.set(x, S + 6, z, 'chiseled_sandstone')
    for x in range(m - 11, m + 12):
        for z in range(m - 11, m + 12):
            q = math.hypot(x - m, z - m)
            if q <= 9.6:
                c.set(x, G, z, tiles[2] if 7.4 < q <= 8.4 else 'smooth_sandstone' if (x + z) % 2 else 'cut_sandstone')
            if 7.6 <= q <= 9.6:
                c.set(x, S + 7, z, 'cut_sandstone'); c.set(x, S + 8, z, tiles[(x + z) % 3] if q > 8.7 else 'smooth_sandstone'); c.set(x, S + 9, z, 'smooth_sandstone_slab[type=bottom]')
            for k in range(0, 10):
                r0, r1 = math.sqrt(max(0, 8.8 ** 2 - (k * 1.0) ** 2)), math.sqrt(max(0, 8.8 ** 2 - ((k + 1) * 1.0) ** 2))
                if r1 - 1.1 < q <= r0:
                    c.set(x, S + 9 + k, z, 'waxed_oxidized_cut_copper' if abs(math.sin(4 * math.atan2(z - m, x - m))) > .2 else 'waxed_weathered_cut_copper')
            if q <= 3.3:
                c.set(x, G - 2, z, 'prismarine_bricks'); c.set(x, G - 1, z, 'prismarine_bricks' if q > 2.5 else 'sea_lantern' if q < 1 else 'prismarine')
                c.set(x, G, z, 'water' if q <= 2.5 else tiles[2]); c.set(x, S, z, 'smooth_sandstone_slab[type=bottom]') if q > 2.5 else None
    c.set(m, S + 19, m, 'gold_block'); c.set(m, S + 20, m, 'lightning_rod[facing=up]'); K.chandelier(c, m, S + 17, m, 2, 6)
    # stalls between the dome and the arcades, the beasts' corner, goods in heaps
    for i, (x, z) in enumerate(((19, 20), (19, 30), (19, 40), (43, 30), (43, 40), (29, 18))):
        for p, q in ((0, 0), (4, 0), (0, 3), (4, 3)):
            c.fill(x + p, S, z + q, x + p, S + 2, z + q, 'acacia_fence')
        for p in range(-1, 6):
            for q in range(-1, 5):
                c.set(x + p, S + 3 + (0 < q < 3), z + q, f'{colours[i]}_wool' if p % 2 else 'white_wool')
        c.fill(x + 1, S, z + 3, x + 3, S, z + 3, 'barrel[facing=up]'); c.set(x + 2, S + 1, z + 3, ('lantern[hanging=false]', 'decorated_pot', 'potted_cactus')[i % 3])
        c.ents.append(((x + 2.5, float(S), z + 1.5), (x + 2, S, z + 1), {'id': 'minecraft:wandering_trader', 'DespawnDelay': Int(0), 'PersistenceRequired': Byte(1), 'NeoForgeData': {'OrorCaravan': IntArray([1869770610, 19968, 0, 0]), 'OrorExchange': Byte(1)}}))
    for x in range(40, 49):
        for z in range(17, 26):
            c.set(x, G, z, c.r.choice(('coarse_dirt', 'packed_mud', 'hay_block[axis=x]') if (x + z) % 5 == 0 else ('coarse_dirt', 'packed_mud')))
            if x == 40 or z == 25:
                c.set(x, S, z, 'acacia_fence_gate[facing=%s,open=true,in_wall=false,powered=false]' % ('west' if x == 40 else 'south') if (x, z) in ((40, 21), (45, 25)) else 'acacia_fence')
    c.set(47, S, 18, 'water_cauldron[level=3]'); c.fill(46, S, 23, 47, S, 24, 'hay_block[axis=y]')
    for i, (x, z) in enumerate(((42, 18), (44, 18), (42, 20), (44, 20), (42, 22), (44, 22))):
        c.ents.append(((x + .5, float(S), z + .5), (x, S, z), {'id': 'minecraft:trader_llama', 'Tame': Byte(1), 'Variant': Int(i % 4), 'DespawnDelay': Int(0), 'PersistenceRequired': Byte(1), 'NeoForgeData': {'OrorCaravan': IntArray([1869770610, 19968, 0, 0])}}))
    guard = {'id': 'guardvillagers:guard', 'PersistenceRequired': Byte(1), 'HandItems': L(10, [item('diamond_sword', 1, {'sharpness': 3}), item('shield')]), 'ArmorItems': L(10, [item('diamond_boots'), item('diamond_leggings'), item('diamond_chestplate'), item('diamond_helmet')])}
    for x, z in ((m - 4, b + 4), (m + 4, b + 4), (m - 5, i1 - 2), (m + 5, i1 - 2)):
        c.ents.append(((x + .5, float(S), z + .5), (x, S, z), dict(guard)))
    for x, z in ((26, 24), (38, 40)):
        c.ents.append(((x + .5, float(S), z + .5), (x, S, z), {'id': 'minecraft:iron_golem', 'PlayerCreated': Byte(0), 'PersistenceRequired': Byte(1)}))
    # stairs to the gallery over the arcade, ladders to the roof
    for k in range(6):
        c.set(i0, S + k, i0 + 8 - k, 'sandstone_stairs[facing=north,half=bottom]'); c.fill(i0, S, i0 + 8 - k, i0, S + k - 1, i0 + 8 - k, 'cut_sandstone') if k else None
        c.set(i0 + 1, S + k, i0 + 8 - k, 'sandstone_stairs[facing=north,half=bottom]'); c.fill(i0 + 1, S, i0 + 8 - k, i0 + 1, S + k - 1, i0 + 8 - k, 'cut_sandstone') if k else None
    c.cut(i0 - 1, S + 6, i0 + 1, i0 + 1, S + 8, i0 + 2); c.fill(i0, S + 5, i0 + 1, i0 + 1, S + 5, i0 + 2, 'cut_sandstone')
    # under the gate's west shop: what is not on the stalls
    c.room(a + 9, G - 8, b - 14, a + 24, G - 4, b - 4, None, 'packed_mud')
    for z in range(b - 14, b - 3, 5):
        c.fill(a + 9, G - 4, z, a + 24, G - 4, z, 'acacia_log[axis=x]')
        for x in (a + 12, a + 20):
            c.fill(x, G - 8, z, x, G - 5, z, 'acacia_log[axis=y]')
    for y in range(G - 8, G + 1):
        c.set(a + 9, y, b - 4, 'ladder[facing=north]')
    c.cut(a + 9, G, b - 4, a + 9, G, b - 4); c.set(a + 9, S, b - 4, 'acacia_trapdoor[facing=south,half=bottom,open=false]')
    c.set(a + 9, G, b - 4, 'ladder[facing=north]')
    for i, x in enumerate(range(a + 13, a + 24, 2)):
        c.set(x, G - 8, b - 14, 'barrel[facing=up]'); c.put(x, G - 7, b - 14, 'barrel[facing=south]') if i % 2 else None
    c.set(a + 24, G - 8, b - 9, 'chest[facing=west,type=single]', {'id': 'minecraft:chest', 'LootTable': 'minecraft:chests/village/village_weaponsmith'})
    c.chest(a + 24, G - 8, b - 7, 'west', 'fort_hidden'); c.hang(a + 16, G - 3, b - 9, 2)
    for x, z in ((m - 6, b + 5), (m + 6, b + 5), (m - 6, i1 - 1), (m + 6, i1 - 1), (i0 + 2, m), (i1 - 2, m)):
        if c.get(x, S, z) is None:
            c.set(x, S, z, 'sandstone_wall[up=true]'); c.set(x, S + 1, z, 'sandstone_wall[up=true]'); c.set(x, S + 2, z, 'lantern[hanging=false]')
    return c.close()


JSON = {
    'type': 'minecraft:jigsaw', 'step': 'top_layer_modification', 'spawn_overrides': {}, 'terrain_adaptation': 'none', 'start_jigsaw_name': f'{NS}:realm_center', 'size': 1,
    'start_height': {'absolute': -G}, 'project_start_to_heightmap': 'WORLD_SURFACE_WG', 'max_distance_from_center': 116, 'use_expansion_hack': False}


if __name__ == '__main__':
    out = sys.argv[1]
    base = os.path.join(out, 'data', NS)
    for make in (lambda: sword_down(*sword()), laboratory, theatre, exchange):
        c = make()
        print(c.save(os.path.join(base, 'structure', c.name + '.nbt')))
        for folder, body in (('structure', {**JSON, **({'spawn_overrides': {'monster': {'bounding_box': 'piece', 'spawns': []}}} if c.name == 'trader_exchange' else {}), 'biomes': f'#{NS}:has_{c.name}', 'start_pool': f'{NS}:{c.name}/start_pool'}),
                             ('template_pool/' + c.name, {'fallback': 'minecraft:empty', 'elements': [{'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element',
                              'location': f'{NS}:{c.name}', 'processors': f'{NS}:royal_clear', 'projection': 'rigid'}}]})):
            p = os.path.join(base, 'worldgen', folder, 'start_pool.json' if 'pool' in folder else c.name + '.json')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            json.dump(body, open(p, 'w'), indent=2)
