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
                    self.put(x, G - 1, z, 'dirt'); self.put(x, G, z, self.r.choice(mix) if q < r - 2 or self.r.random() < .5 else (edge or 'grass_block'))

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
                if abs(s) == w and d or yy < 9 and d:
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
    for h in range(4, 5):
        c.fill(m - 2, t + h, m - 2, m + 2, t + h, m + 2, 'dark_prismarine')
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


if __name__ == '__main__':
    out = sys.argv[1]
    for make in (lambda: sword_down(*sword()),):
        c = make()
        print(c.save(os.path.join(out, 'data', NS, 'structure', c.name + '.nbt')))
