"""(r113, the user: "砦を建て直す") The villagers' fort and the illagers' fortress as places of war, not walled towns.

    python3 -I tools/mc/fortgen.py <overlay dir>

Writes data/oror_supreme_bosses/structure/royal033/{villager_fortress,illager_fortress}.nbt: the same size, ground (18, one
stands at 19), start jigsaw (realm_center in the middle, open to the sky: the rebels' general and Azazel's people come
there) and marks as the ones before (RoyalClearHeight: what of the land is cleared over a column; OrorSettlement and the
deferred trades of the villagers). The old fortress' machines (the warden's nest, the pits, the dripstone, the wires) are
kept block for block in fort_traps.json.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structgen import Byte, Canvas, Double, Float, Int, L, OPP, Short as structgen_short, item  # noqa: E402

NS = 'oror_supreme_bosses'
G = 18            # the ground; one stands at G + 1
S = G + 1
RIGHT = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
VEC = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}


class Fort(Canvas):
    spiked = False
    def __init__(self, name, w, h, d, seed, stones, base, trim, plank, log, wood, stair, slab, wall, lamp, banner):
        super().__init__(name, w, h, d, seed)
        self.stones, self.base, self.trim = stones, base, trim
        self.walls, self.jobs, self.kit = set(), [], False           # (r114) kit: its spires are the kit's (royalty.py), put up once all stands
        self.plank, self.log, self.wood, self.stair, self.slab, self.wallb, self.lamp, self.ban = plank, log, wood, stair, slab, wall, lamp, banner

    # ------------------------------------------------------------------------------------------ stuff
    def stone(self, x, y, z):
        """The masonry: weathered in patches, coarser near the ground."""
        n = math.sin(x * .55 + y * .23) + math.sin(z * .47 - y * .31) + math.sin((x + z) * .21)
        k = self.r.random() + n * .09
        if y < G + 4:
            self.r.random()
        if y >= G + 3: self.walls.add((x, y, z))
        return self.base[0] if y < G + 3 else self.stones[0]      # (r114) one stone to a face, another at its foot; it was strewn with four

    def box(self, x0, y0, z0, x1, y1, z1, s=None):
        self.fill(x0, y0, z0, x1, y1, z1, s or self.stone)

    def cut(self, x0, y0, z0, x1, y1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.b.pop((x, y, z), None)

    def put(self, x, y, z, s, nbt=None):
        """Only where nothing stands."""
        if (x, y, z) not in self.b:
            self.set(x, y, z, s, nbt)

    def solid(self, x, y, z):
        s = self.get(x, y, z)
        return s is not None and not any(k in s for k in ('structure_void', 'torch', 'lantern', 'banner', 'chain', 'carpet', 'bars', 'pane', 'ladder', 'slab', 'stairs', 'fence', 'wall[', '_wall', 'bed', 'door', 'plate', 'wire', 'web', 'fire', 'water', 'button', 'rod'))

    def torch(self, x, y, z, facing):
        dx, dz = VEC[facing]
        if self.solid(x - dx, y, z - dz):
            self.put(x, y, z, f'wall_torch[facing={facing}]')

    def flag(self, x, y, z, facing, color=None):
        self.set(x, y, z, f'{color or self.ban}_wall_banner[facing={facing}]', {'id': 'minecraft:banner'})

    def hang(self, x, y, z, n=2, lamp=None):
        """A lantern on a chain from the block at y."""
        for k in range(1, n):
            self.set(x, y - k, z, 'chain[axis=y]')
        self.set(x, y - n, z, f'{lamp or self.lamp}[hanging=true]')

    def chest(self, x, y, z, facing, table, trapped=False):
        self.set(x, y, z, f'{"trapped_" if trapped else ""}chest[facing={facing},type=single]',
                 {'id': 'minecraft:trapped_chest' if trapped else 'minecraft:chest', 'LootTable': f'{NS}:chests/{table}', 'NeoForgeData': {'RoyalTreasury': Byte(0)}})

    def bed(self, x, y, z, color, facing='south'):
        dx, dz = VEC[facing]
        self.set(x, y, z, f'{color}_bed[facing={facing},part=foot]', {'id': 'minecraft:bed'})
        self.set(x + dx, y, z + dz, f'{color}_bed[facing={facing},part=head]', {'id': 'minecraft:bed'})

    # ------------------------------------------------------------------------------------------ works
    @property
    def tst(self): return {'polished_andesite': 'polished_andesite_stairs', 'polished_blackstone': 'polished_blackstone_stairs'}.get(self.trim, self.stair)

    def out4(self, x, z, cx, cz):
        """Which way a place looks, seen from the middle of its tower."""
        dx, dz = x - cx, z - cz; return ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else 'south' if dz > 0 else 'north'

    def merlons(self, cells, y, every=3, open_=1):
        """A parapet: two up, one down, along the cells given in order."""
        for i, (x, z) in enumerate(cells):
            self.set(x, y, z, self.stone(x, y, z))
            if i % every >= open_:
                self.set(x, y + 1, z, self.stone(x, y + 1, z))
                if self.spiked and i % every == open_ + (every - open_) // 2:
                    self.set(x, y + 2, z, f'{self.wallb}[up=true]')

    def ring(self, cx, cz, r):
        """The cells of a circle's rim in order round it."""
        c = [(x, z) for x in range(int(cx - r) - 1, int(cx + r) + 2) for z in range(int(cz - r) - 1, int(cz + r) + 2)
             if r - 1 < math.hypot(x - cx, z - cz) <= r]
        return sorted(c, key=lambda p: math.atan2(p[1] - cz, p[0] - cx))

    def disc(self, cx, cz, r, y0, y1, s=None):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                if math.hypot(x - cx, z - cz) <= r:
                    for y in range(y0, y1 + 1):
                        self.set(x, y, z, (s or self.stone)(x, y, z) if callable(s or self.stone) else s)

    def round_tower(self, cx, cz, r, top, roof=None, door=None, floors=6, doors2=(), base=None):
        base = G if base is None else base
        """A drum tower: a battered foot, slits, corbels under a wider parapet; its floors, ladder and lights; a spire if given."""
        for y in range(G - 3 if base == G else base + 1, top + 1):
            rr = r + (0 if base != G else .9 if y <= G + 2 else .45 if y <= G + 4 else 0) + .3
            for x in range(int(cx - rr) - 1, int(cx + rr) + 2):
                for z in range(int(cz - rr) - 1, int(cz + rr) + 2):
                    q = math.hypot(x - cx, z - cz)
                    if q <= rr:
                        if y <= base or q > r - 2:
                            self.set(x, y, z, self.stone(x, y, z))
                        else:
                            self.b.pop((x, y, z), None)
        # a floor at the sill of every door, and others between them
        stops = sorted({base, top} | {d[1] - 1 for d in list(doors2) + ([door] if door else []) if isinstance(d, tuple)})
        levels = [stops[0]]
        for a, b in zip(stops, stops[1:]):
            n = max(1, round((b - a) / floors)) if b - a > floors + 1 else 1
            levels += [a + round((b - a) * k / n) for k in range(1, n + 1)]
        for f in levels[1:]:
            self.disc(cx, cz, r - 1.7, f, f, (lambda x, y, z: self.plank) if f != top else None)
        # corbels and the parapet
        for i, (x, z) in enumerate(self.ring(cx, cz, r + 1.3)):          # (r114) corbels with the holes between them, a shelf on them
            f = OPP[self.out4(x, z, cx, cz)]
            if i % 2 == 0 and not self.get(x, top - 2, z): self.set(x, top - 2, z, f'{self.tst}[facing={f},half=top]')
            self.set(x, top - 1, z, self.trim if i % 2 == 0 else f'{self.tst}[facing={f},half=top]')
            self.set(x, top, z, self.stone(x, top, z))
        rim = self.ring(cx, cz, r + 1.3)
        self.merlons(rim, top + 1)
        for x, z in self.ring(cx, cz, r + .3):
            self.b.pop((x, top + 1, z), None)
        for x, z in self.ring(cx, cz, r + .3):
            for q in range(G + 9, top - 5, 9 if r > 4.5 else 12): self.set(x, q, z, self.trim) if base == G else None
        # the ladder on a side without a door (a door on it cut the ladder in two)
        taken = {d[0] if isinstance(d, tuple) else d for d in ([door] if door else []) + list(doors2)}
        way = next(w for w in ('north', 'south', 'west', 'east') if w not in taken)
        ux, uz = VEC[way]
        lx, lz = int(cx + ux * (r - 2)), int(cz + uz * (r - 2))
        # arrow slits on every floor, eight ways
        for f in levels[:-1]:
            for k in range(8):
                a = k * math.pi / 4 + math.pi / 8
                if f == base and k % 2:
                    continue
                for q in (r + 1.3, r + .3, r - .6, r - 1.4):
                    x, z = round(cx + math.cos(a) * q), round(cz + math.sin(a) * q)
                    for y in (f + 2, f + 3):
                        if y < top - 1 and self.get(x, y, z) and math.hypot(x - cx, z - cz) > r - 2:
                            self.b.pop((x, y, z), None)
                x, z = round(cx + math.cos(a) * (r + .3)), round(cz + math.sin(a) * (r + .3))       # its lintel, its sill
                for y in (f + 1, f + 4):
                    if (x, y, z) in self.walls and y < top - 2: self.set(x, y, z, self.trim)
        # inside: a ladder on the north, lights, stores
        for y in range(base + 1, top + 1):
            self.set(lx, y, lz, f'ladder[facing={OPP[way]}]')
            self.set(lx + ux, y, lz + uz, self.stone(lx + ux, y, lz + uz))
        self.set(lx, top + 1, lz, f'{self.wood}_trapdoor[facing={way},half=bottom,open=false]')
        for f, g in zip(levels, levels[1:]):
            self.hang(int(cx), g, int(cz), 2 if g - f > 5 else 1)
            for k, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
                q = (r - 2) * .7
                x, z = round(cx + dx * q), round(cz + dz * q)
                if self.r.random() < .75 and (x, f + 1, z) not in self.b:
                    self.set(x, f + 1, z, self.r.choice(('barrel[facing=up]', 'barrel[facing=up]', 'fletching_table', 'hay_block[axis=y]', self.base[0])))
        for d in ([door] if door else []) + list(doors2):
            side, y = d if isinstance(d, tuple) else (d, S)
            dx, dz = VEC[side]
            for q in range(0, 4):
                x, z = round(cx + dx * (r - 1.6 + q)), round(cz + dz * (r - 1.6 + q))
                for w in (0, 1):
                    xx, zz = x + (w if dz else 0), z + (w if dx else 0)
                    self.cut(xx, y, zz, xx, y + 2, zz)
                    if not self.get(xx, y - 1, zz):
                        self.set(xx, y - 1, zz, self.stone(xx, y - 1, zz))
        if roof:
            self.spire(cx, cz, r + .3, top + 3, roof)
            for a in range(8):
                x, z = round(cx + math.cos(a * math.pi / 4) * (r - .4)), round(cz + math.sin(a * math.pi / 4) * (r - .4))
                for y in (top + 1, top + 2, top + 3):
                    self.set(x, y, z, self.log)
        else:
            self.set(int(cx), top + 1, int(cz) + 1, f'{self.lamp}[hanging=false]')
        return top + 1

    def spire(self, cx, cz, r, y, steep, tip=True):
        """A pointed roof, steep blocks up for each one in."""
        if self.kit:
            q, h, role = max(2, int(round(r))), int((r + 1.2) * steep * 1.35), 'roof' if self.roof == 'deepslate_tiles' else self.roof.split('_')[0]
            self.jobs.append(lambda k: k.lanterned(int(cx), int(cz), q, y, h + 5, role, 'trim', needles=0) if q >= (8 if type(self) is Fort else 6) else k.spire(int(cx), int(cz), q, y, h, role))
            return
        q, h = r + 1.2, y
        while q > .4:
            for x in range(int(cx - q) - 1, int(cx + q) + 2):
                for z in range(int(cz - q) - 1, int(cz + q) + 2):
                    e = math.hypot(x - cx, z - cz)
                    if q - (1.6 if q > 2.4 else 9) < e <= q:
                        self.set(x, h, z, self.roof if self.r.random() < .9 else self.roof2)
            h += 1
            q -= 1 / steep
        if tip:
            for k in range(3):
                self.set(int(cx), h + k, int(cz), f'{self.wallb}[up=true]' if k < 2 else f'{self.ban}_banner[rotation={self.r.randint(6, 10)}]', None if k < 2 else {'id': 'minecraft:banner'})

    def curtain(self, x0, z0, x1, z1, thick, top, out):
        """A straight wall seen from the side out: a battered foot, buttresses, a string course, corbels, a walk with parapets."""
        dx, dz = VEC[out]
        self.box(x0, G - 3, z0, x1, top, z1)
        along = [(x, None) for x in range(x0, x1 + 1)] if dz else [(None, z) for z in range(z0, z1 + 1)]
        fx, fz = (x1 if dx > 0 else x0), (z1 if dz > 0 else z0)
        ix, iz = (x0 if dx > 0 else x1), (z0 if dz > 0 else z1)
        for i, (x, z) in enumerate(along):
            ox, oz = (x if dz else fx) + dx, (z if dx else fz) + dz
            px, pz = (x if dz else ix), (z if dx else iz)
            self.box(ox, G - 3, oz, ox, G + 2, oz)
            self.set(ox, G + 3, oz, f'{self.stair}[facing={OPP[out]},half=bottom]')
            if i % 9 in (4, 5):                    # buttress
                self.box(ox, G + 3, oz, ox, top - 4, oz)
                self.set(ox, top - 3, oz, f'{self.stair}[facing={OPP[out]},half=bottom]')
            if i % 9 == 0 and 2 < i < len(along) - 3:   # slit, wide inside
                for y in (G + 7, G + 8):
                    for q in range(thick):
                        self.b.pop((ox - dx * (q + 1), y, oz - dz * (q + 1)), None)
            if i % 9 in (3, 6) and 2 < i < len(along) - 3:                # the head of the bay springs from the buttress
                t = {(True, 3): 'east', (True, 6): 'west', (False, 3): 'south', (False, 6): 'north'}[(bool(dz), i % 9)]
                self.put(ox, top - 4, oz, f'{self.stair}[facing={t},half=top]')
            self.put(ox, top - 3, oz, self.stone(ox, top - 3, oz)) if i % 9 not in (4, 5) else self.set(ox, top - 3, oz, self.stone(ox, top - 3, oz))
            self.set(ox, top - 2, oz, self.trim) if not self.get(ox, top - 2, oz) else None
            if i % 2 == 0: self.put(ox + dx, top - 1, oz + dz, f'{self.tst}[facing={OPP[out]},half=top]') if False else None
            self.set(ox, top - 1, oz, f'{self.stair}[facing={OPP[out]},half=top]')
            self.set(ox, top, oz, self.stone(ox, top, oz))
            self.set(ox, top + 1, oz, self.stone(ox, top + 1, oz))
            if i % 4 < 2:
                self.set(ox, top + 2, oz, self.stone(ox, top + 2, oz))
                if self.spiked and i % 4 == 0:
                    self.set(ox, top + 3, oz, f'{self.wallb}[up=true]')
            else:
                self.set(ox, top + 2, oz, f'{self.slab}[type=bottom]') if i % 4 == 2 and self.r.random() < .12 else None
            if i % 2 == 0:                          # a rail on the inner side
                self.set(px, top + 1, pz, f'{self.wallb}[up=true]')
            if i % 10 == 5:
                self.set(px, top + 1, pz, self.stone(px, top + 1, pz))
                self.set(px, top + 2, pz, f'{self.lamp}[hanging=false]')
            if i % 12 == 6:
                self.flag(ox + dx if False else ox, top - 6, oz, out) if not self.get(ox, top - 6, oz) else None
                self.torch(px - dx, S + 3, pz - dz, OPP[out])

    def steps(self, x, z, way, side, top, width=2):
        """A flight up the inner face to the walk: from (x, z), going way, its body on the side."""
        dx, dz = VEC[way]
        sx, sz = VEC[side]
        for k in range(top - G):
            for w in range(width):
                xx, zz = x + dx * k + sx * w, z + dz * k + sz * w
                self.box(xx, S, zz, xx, S + k - 1, zz) if k else None
                self.set(xx, S + k, zz, f'{self.stair}[facing={way},half=bottom]')
                self.cut(xx, S + k + 1, zz, xx, S + k + 3, zz)
        for k in (top - G - 2, top - G - 1, top - G):
            for w in (-2, -1) if width else ():
                self.cut(x + dx * k + sx * w, top + 1, z + dz * k + sz * w, x + dx * k + sx * w, top + 3, z + dz * k + sz * w)

    def finish(self):
        """What of the land goes: every column of the works, from its lowest open cell up (RoyalClearHeight)."""
        cols = {}
        for x, y, z in self.b:
            cols.setdefault((x, z), []).append(y)
        n = 0
        for (x, z), ys in cols.items():
            y = min(ys) + 1
            full = set(ys)
            while y in full:
                y += 1
            if y < self.h:
                self.b[(x, y, z)] = ('structure_void', {'RoyalClearHeight': Int(self.h - y)})
                n += 1
        j = (self.w // 2, G, self.d // 2)
        self.b[j] = ('jigsaw[orientation=up_north]', {'id': 'minecraft:jigsaw', 'name': f'{NS}:realm_center', 'target': 'minecraft:empty', 'pool': 'minecraft:empty',
                     'final_state': 'minecraft:stone_bricks', 'joint': 'rollable', 'selection_priority': Int(0), 'placement_priority': Int(0)})
        return n

    def who(self, x, y, z, kind, extra=None):
        """Someone, where there is a floor and room to stand; tells if there is not."""
        if self.solid(x, y, z) or self.solid(x, y + 1, z) or not self.get(x, y - 1, z):
            print('  no room for', kind, 'at', x, y, z, self.get(x, y, z), self.get(x, y - 1, z))
            return
        self.ents.append(((x + .5, float(y), z + .5), (x, y, z), {'id': kind if ':' in kind else 'minecraft:' + kind, 'PersistenceRequired': Byte(1), **(extra or {})}))


def frame(x0, z0, x1, z1):
    c = [(x, z0) for x in range(x0, x1 + 1)] + [(x1, z) for z in range(z0 + 1, z1 + 1)]
    return c + [(x, z1) for x in range(x1 - 1, x0 - 1, -1)] + [(x0, z) for z in range(z1 - 1, z0, -1)]


def hall(c, x0, z0, x1, z1, storeys, ridge, doors, wallmat=None, light=6, bay=4, chimney=None, eaves=None):
    """A long building: a stone lower storey, timbered ones over it, a roof along the ridge ('x' or 'z').
    (r114, the user: "既存の王国も含めて作り直していってね") As a carpenter and a mason would leave it: a plinth and dressed corners, windows in frames with shutters and a shelf of flowers, posts, beams and their ends, a bay hung out over the door or a small roof
    over it, bargeboards or a stepped gable, windows in the roof, a chimney of brick with a head. Within everything is where it was."""
    h, W, r = 5, wallmat or c.plank, c.r
    logx, sill = f'{c.log}[axis=%s]', f'{c.wood}_trapdoor[facing=%s,half=top,open=false]'
    free = lambda x, y, z: c.get(x, y, z) is None
    front = {side for _, _, side in doors}
    stepped = W in ('bricks', 'smooth_sandstone', 'pink_terracotta', 'light_blue_terracotta') and storeys > 1 and min(x1 - x0, z1 - z0) >= 6 and (x0 * 7 + z0 * 3) % 10 < 4
    sides = (('north', [(x, z0) for x in range(x0, x1 + 1)]), ('south', [(x, z1) for x in range(x0, x1 + 1)]), ('west', [(x0, z) for z in range(z0, z1 + 1)]), ('east', [(x1, z) for z in range(z0, z1 + 1)]))
    for s in range(storeys):
        y = G + s * h
        stone = s == 0 and (storeys > 1 or not wallmat)
        for side, cells in sides:
            dx, dz = VEC[side]; ax = 'x' if dz else 'z'; n = len(cells) - 1
            for i, (x, z) in enumerate(cells):
                corner = i in (0, n); post = corner or i % bay == 0
                for k in range(1, h + 1):
                    if k == h:
                        m = c.trim if stone else logx % ax
                    elif k == 1 and s == 0:
                        m = c.base[-1]
                    elif stone:
                        m = c.trim if corner and (k + s) % 2 == 0 else c.stone(x, y + k, z)
                    else:
                        m = logx % 'y' if post else W
                    c.set(x, y + k, z, m)
                if corner and not stone:                          # the ends of the beams
                    c.put(x + dx, y + h, z + dz, logx % ('z' if dz else 'x'))
            for i, (x, z) in enumerate(cells):
                if i % bay != 2 or i in (0, n) or i + 1 == n and bay > 3:
                    continue
                for k in (2, 3):
                    c.set(x, y + k, z, c.pane)
                ox, oz = x + dx, z + dz
                a, b = (1, 0) if dz else (0, 1)
                if stone:                                          # a stone frame: a sill that throws the water off, a stone over it
                    c.set(x, y + 4, z, c.trim); c.put(ox, y + 1, oz, f'{c.stair}[facing={OPP[side]},half=top]')
                else:
                    c.put(ox, y + 1, oz, sill % side)
                    if side in front or r.random() < .3:
                        c.put(ox, y + 2, oz, r.choice(('potted_poppy', 'potted_cornflower', 'potted_allium', 'potted_red_tulip', 'potted_oxeye_daisy', 'potted_azalea_bush')))
                if not stone or side in front:
                    for q in (-1, 1):
                        for k in (2, 3):
                            c.put(ox + a * q, y + k, oz + b * q, f'{c.wood}_trapdoor[facing={side},half=bottom,open=true]')
        c.cut(x0 + 1, y + 1, z0 + 1, x1 - 1, y + h, z1 - 1)
        c.fill(x0 + 1, y + (h if s < storeys - 1 else 0), z0 + 1, x1 - 1, y + (h if s < storeys - 1 else 0), z1 - 1, c.plank)
        if s == storeys - 1 and s:
            c.fill(x0 + 1, G + s * h, z0 + 1, x1 - 1, G + s * h, z1 - 1, c.plank)
        c.fill(x0 + 1, G, z0 + 1, x1 - 1, G, z1 - 1, c.plank)
    y = G + storeys * h + 1
    # the roof
    lo, hi = (z0, z1) if ridge == 'x' else (x0, x1)
    a0, a1 = (x0, x1) if ridge == 'x' else (z0, z1)
    P = (lambda a, q: (a, q)) if ridge == 'x' else (lambda a, q: (q, a))
    F_ = ('south', 'north') if ridge == 'x' else ('east', 'west')       # which way the two slopes' stairs look
    half = (hi - lo) // 2 + 1
    ends = (a0, a1) if stepped else (a0 - 1, a1 + 1)
    for k in range(half + 1):
        l, rr = lo - 1 + k, hi + 1 - k
        if l > rr:
            break
        for a in range(ends[0], ends[1] + 1):
            rim = a in ends and not stepped
            for q, f in ((l, F_[0]), (rr, F_[1])):
                x, z = P(a, q)
                n = c.wood if rim else c.roofs                       # bargeboards of plain wood
                c.set(x, y + k - 1, z, f'{n}_stairs[facing={f},half=bottom]' if l != rr else f'{n}_slab[type=bottom]')
                if rim and k and l != rr:
                    c.put(x, y + k - 2, z, f'{c.wood}_stairs[facing={OPP[f]},half=top]')
            if a in (a0, a1):
                for q in range(l + 1, rr):
                    x, z = P(a, q); mid = abs(q - (lo + hi) / 2)
                    if k:
                        c.set(x, y + k - 1, z, W if stepped or not (mid < 1 or k % 4 == 0) else logx % ('y' if mid < 1 else 'z' if ridge == 'x' else 'x'))
    if stepped:                                                       # a gable that goes up in steps, over the roof behind it
        for a in (a0, a1):
            for q in range(lo, hi + 1):
                d = min(q - lo, hi - q); t = (d // 2) * 2 + 2; x, z = P(a, q)
                for v in range(-1, t):
                    if v >= d:
                        c.set(x, y + v, z, W)
                c.set(x, y + t, z, 'smooth_quartz_slab[type=bottom]' if d != (hi - lo) // 2 else 'quartz_bricks')
            x, z = P(a, (lo + hi) // 2)
    top = y + half - 1
    if half >= 5:                                                     # a window in each gable
        for a, f in ((a0, 'west' if ridge == 'x' else 'north'), (a1, 'east' if ridge == 'x' else 'south')):
            for q in {(lo + hi) // 2, (lo + hi + 1) // 2}:
                x, z = P(a, q)
                for v in (1, 2):
                    c.set(x, y + v, z, c.pane)
                c.set(x, y + 3, z, c.trim if stepped else logx % ('z' if ridge == 'x' else 'x')); c.put(x + VEC[f][0], y, z + VEC[f][1], sill % f)
        n = max(1, (a1 - a0) // 8)                                     # and small ones that stand out of its slopes
        for i in range(n):
            a = a0 + round((a1 - a0) * (i + .5) / n)
            if not a0 + 2 <= a <= a1 - 2:
                continue
            for q0, d, f in ((lo, 1, OPP[F_[0]]), (hi, -1, OPP[F_[1]])):
                if f not in front and r.random() < .5 or chimney and any(abs(chimney[0] + u - P(a, q0 + d * 2)[0]) <= 1 and abs(chimney[1] + u - P(a, q0 + d * 2)[1]) <= 1 for u in (0, 1)):
                    continue
                for b in range(0, 4):
                    q = q0 + d * (1 + b)
                    for u in (-1, 0, 1):
                        x, z = P(a + u, q)
                        for v in (1, 2, 3):
                            if v >= b + (2 if u == 0 else 1) - (b == 0) * 1:
                                c.set(x, y + v, z, (c.pane if v < 3 else W) if u == 0 and b == 0 else W) if u or b == 0 else c.b.pop((x, y + v, z), None)
                        if u:
                            c.set(x, y + 3, z, f'{c.roofs}_stairs[facing={(F_[0] if ridge == "z" else ("east" if u < 0 else "west")) if ridge == "x" else ("south" if u < 0 else "north")},half=bottom]')
                        else:
                            c.set(x, y + 4, z, f'{c.roofs}_slab[type=bottom]')
                            if b:
                                c.set(x, y + 3, z, W)
    # tie beams and their lanterns, every other bay
    for a in range(a0 + 2, a1 - 1, light):
        x, z = P(a, (lo + hi) // 2)
        for q in range(lo + 1, hi):
            xx, zz = P(a, q)
            c.set(xx, y - 1, zz, f'{c.log}[axis={"z" if ridge == "x" else "x"}]')
        c.hang(x, y - 1, z, 1)
        for s in range(storeys - 1):
            c.hang(x, G + (s + 1) * h, z, 1)
    for x, z, side in doors:
        dx, dz = VEC[side]
        a, b = (1, 0) if dz else (0, 1)
        for w in (-1, 0, 1, 2):                                       # its frame
            for v in (0, 1, 2):
                if w in (-1, 2):
                    c.set(x + a * w, S + v, z + b * w, logx % 'y' if storeys == 1 and wallmat else c.trim)
            c.cut(x + a * w + dx, S, z + b * w + dz, x + a * w + dx, S + 2, z + b * w + dz) if w in (0, 1) else None
        for w in (0, 1):
            xx, zz = x + (w if dz else 0), z + (w if dx else 0)
            c.set(xx, S, zz, f'{c.wood}_door[facing={OPP[side]},half=lower,hinge={"right" if w else "left"},open=false]')
            c.set(xx, S + 1, zz, f'{c.wood}_door[facing={OPP[side]},half=upper,hinge={"right" if w else "left"},open=false]')
            c.set(xx, S + 2, zz, c.trim)
        out = [(x + a * w + dx, z + b * w + dz) for w in (-1, 0, 1, 2)]
        inn = (z0, z1) if dx else (x0, x1)
        bayed = storeys > 1 and wallmat and all(inn[0] < (p[1] if dx else p[0]) < inn[1] for p in out) and all(free(*p[:1], S + 3, p[1]) for p in out) and r.random() < .7
        if bayed:                                                    # a bay hung out over the door, through the storeys above
            for i, (p, q) in enumerate(out):
                for v in range(S + 3, y):
                    if v > S + 4:
                        c.b.pop((p, v, q), None)
                c.set(p, G + h, q, f'{c.wood}_stairs[facing={OPP[side]},half=top]')
                for s in range(1, storeys):
                    yy = G + s * h
                    for k in range(1, h + 1):
                        c.set(p, yy + k, q, logx % ('x' if dz else 'z') if k == h else logx % 'y' if i in (0, 3) else c.pane if k in (2, 3) else W)
                if stepped or (ridge == 'x') == bool(dx):             # under a gable: a roof of its own
                    c.set(p, y, q, f'{c.roofs}_stairs[facing={OPP[side]},half=bottom]')
        else:                                                        # a small roof over it on two brackets
            for i, (p, q) in enumerate(out):
                c.put(p, S + 3, q, f'{c.roofs}_stairs[facing={OPP[side]},half=bottom]')
                if i in (0, 3):
                    c.put(p, S + 2, q, f'{c.wood}_stairs[facing={OPP[side]},half=top]')
        for w in (-2, 3):
            c.torch(x + dx + (w if dz else 0), S + 2, z + dz + (w if dx else 0), side)
    if storeys > 1:
        lx, lz = x0 + 1, z0 + 1
        for yy in range(S, G + (storeys - 1) * h + 1):
            c.set(lx, yy, lz, 'ladder[facing=south]')
    if chimney:
        x, z = chimney
        c.box(x, S, z, x + 1, y - 1, z + 1)
        c.fill(x, y, z, x, top + 1, z + 1, 'bricks')                   # over the roof it is slender
        for b in (0, 1):
            c.set(x, top + 2, z + b, c.trim)
        c.set(x, top + 3, z, 'brick_wall[up=true]'); c.set(x, top + 3, z + 1, 'campfire[lit=true,signal_fire=false]')


def trebuchet(c, x, z, way):
    """A trebuchet, 5 by 9: its frame, its beam up with the counterweight down, a heap of stones."""
    dx, dz = VEC[way]
    rx, rz = VEC[RIGHT[way]]
    at = lambda f, s: (x + dx * f + rx * s, z + dz * f + rz * s)
    ax = 'z' if dz else 'x'
    for s in (-2, 2):
        for f in range(-3, 4):
            c.set(*(lambda p: (p[0], S, p[1]))(at(f, s)), f'{c.log}[axis={ax}]')
        for k in range(1, 7):
            f = (6 - k) // 2
            for q in {f, -f}:
                p = at(q, s)
                c.set(p[0], S + k, p[1], f'{c.log}[axis=y]' if k == 6 else c.fence)
    for s in range(-2, 3):
        p = at(0, s)
        c.set(p[0], S + 7, p[1], f'{c.log}[axis={"x" if dz else "z"}]')
        p = at(-3, s)
        c.set(p[0], S, p[1], f'{c.log}[axis={"x" if dz else "z"}]')
    for k in range(-3, 9):
        p = at(-k * .72 // 1 if False else -round(k * .62), 0)
        c.set(int(p[0]), S + 7 + round(k * .78), int(p[1]), f'{c.log}[axis=y]')
    p = at(2, 0)
    for yy in (S + 3, S + 4):
        for s in (-1, 0, 1):
            q = at(2, s)
            c.set(q[0], yy, q[1], c.weight)
    q = at(-5, 0)
    c.set(q[0], S + 12, q[1], 'chain[axis=y]')
    c.set(q[0], S + 11, q[1], 'cobblestone')


def balls(c, x, z, s):
    for a in range(3):
        for b in range(3):
            c.set(x + a, S, z + b, s)
    for a, b in ((0, 0), (1, 1), (1, 0), (0, 1)):
        c.set(x + a, S + 1, z + b, s)


def ballista(c, x, y, z, way):
    dx, dz = VEC[way]
    rx, rz = VEC[RIGHT[way]]
    c.set(x, y, z, c.fence)
    ax = 'z' if dz else 'x'
    for f in range(-2, 3):
        c.set(x + dx * f, y + 1, z + dz * f, f'{c.stripped}[axis={ax}]')
    for s in (-2, -1, 1, 2):
        b = 1 if abs(s) == 1 else 0
        c.set(x + dx * (1 + b) + rx * s, y + 1, z + dz * (1 + b) + rz * s, c.fence)
    c.set(x + dx * 3, y + 1, z + dz * 3, f'chain[axis={ax}]')


def hanging(c, x0, y, z, w, h, a, b):
    """A long hanging of wool on a wall that looks south."""
    for k in range(h):
        for q in range(w):
            if k == h - 1 and q % 2 == (0 if w % 4 == 1 else 1) and w > 2 or k < h - 1:
                c.set(x0 + q, y - k, z, f'{b if (q == w // 2 and 2 <= k <= 4) or (w > 3 and k == 3 and abs(q - w // 2) <= 1) else a}_wool')


YAW = {'south': 0.0, 'west': 90.0, 'north': 180.0, 'east': -90.0}


def gun(c, x, y, z, kind, way, crew, plinth=2):
    """A gun of Superb Warfare on a plinth, its gunner posted to it (FortArms, RoyalPilots.motorPool bring it out)."""
    if kind == 'tow':
        plinth = max(1, plinth)                      # its tube is a man's height: from the wall walk it saw the parapet's back
    if plinth:
        for dx in range(-plinth, plinth + 1):
            for dz in range(-plinth, plinth + 1):
                c.set(x + dx, y, z + dz, c.trim if max(abs(dx), abs(dz)) == plinth else c.stones[0])
                c.cut(x + dx, y + 1, z + dz, x + dx, y + 5, z + dz)
        y += 1
    if kind != 'hpj_11':
        embrasure(c, x, y if plinth else y + 1, z, way, kind == 'tow')
    c.ents.append(((x + .5, float(y), z + .5), (x, y, z), {'id': crew, 'PersistenceRequired': Byte(1), 'Rotation': L(5, [Float(YAW[way]), Float(0)]),
                   'NeoForgeData': {'OrorMotor': kind, 'OrorMotorSeats': Int(1), 'OrorMotorStill': Byte(1), 'OrorFortDepot': Byte(1)}}))
    c.guns = getattr(c, 'guns', 0) + 1


def embrasure(c, x, y, z, way, low=False):
    """(the forts' check: "砲台の前の壁消し切れてない") The parapet before a gun cut down to its foot, 35 degrees each side:
    what stands no more than five over it; a tower or a roof there stays. low: its sill too, for a tube that looks 40 down."""
    fx, fz = VEC[way]
    for r in range(2, 12):
        for s in range(-1 - r * 7 // 10, 2 + r * 7 // 10):
            u, w = x + fx * r - fz * s, z + fz * r + fx * s
            if c.get(u, y + 5, w) or c.get(u, y + 6, w):
                continue
            for k in range(-1 if low else 0, 5):
                if c.get(u, y + k, w):
                    c.b.pop((u, y + k, w), None)


def secret(c, x, y, z, a, n):
    """A hidden door, one wide and two high, in a wall three thick: (x, y, z) its foot in the face, a the way its machine
    lies along the wall, n into the wall. Sticky pistons held out by a torch keep two stones in it; the lever on the wall
    three steps along puts the torch out, and they draw the stones back."""
    (ax, az), (nx, nz) = VEC[a], VEC[n]
    at = lambda i, j, k: (x + ax * i + nx * j, y + k, z + az * i + nz * j)
    for k in range(-1, 4):
        for i in range(0, 5):
            for j in range(0, 3):
                p = at(i, j, k)
                if (j == 2 and k in (0, 1) and i == 0) or (j == 0 and i == 0 and k in (0, 1)):
                    c.cut(*p, *p)
                elif k >= 0 or not c.get(*p):
                    c.set(*p, c.stones[0])
    for k in (0, 1):
        c.set(*at(1, 1, k), f'piston_head[facing={OPP[a]},short=false,type=sticky]')
        c.set(*at(2, 1, k), f'sticky_piston[extended=true,facing={OPP[a]}]')
    c.set(*at(3, 1, 0), f'redstone_wall_torch[facing={n},lit=true]')
    c.set(*at(3, -1, 0), f'lever[face=wall,facing={OPP[n]},powered=false]')
    c.secrets = getattr(c, 'secrets', []) + [(at(0, 1, 0), at(3, -1, 0))]


def murder(c, x, y, z, what):
    """A dispenser in the roof of a passage, its mouth down, a lever on the floor over it."""
    c.set(x, y, z, 'dispenser[facing=down,triggered=false]', {'id': 'minecraft:dispenser', 'Items': L(10, [{'Slot': Byte(i), 'id': 'minecraft:' + what, 'count': Int(64)} for i in range(3)])})
    c.set(x, y + 1, z, c.stones[0])
    c.set(x, y + 2, z, 'lever[face=floor,facing=north,powered=false]')


def flamer(c, x, y, z):
    """A plate; the dispensers in the floor on either side of it throw fire up at whoever trod on it. y: the floor."""
    c.set(x, y, z, c.stones[0]); c.set(x, y + 1, z, 'stone_pressure_plate[powered=false]')
    for d in (-1, 1):
        c.set(x + d, y, z, 'dispenser[facing=up,triggered=false]', {'id': 'minecraft:dispenser', 'Items': L(10, [{'Slot': Byte(0), 'id': 'minecraft:fire_charge', 'count': Int(64)}])})


def dummy(c, x, z, facing):
    c.set(x, S, z, c.fence)
    c.set(x, S + 1, z, 'hay_block[axis=y]')
    c.set(x, S + 2, z, f'carved_pumpkin[facing={facing}]')


def brazier(c, x, z, y=None, h=2):
    y = S if y is None else y
    for k in range(h):
        c.set(x, y + k, z, f'{c.wallb}[up=true]')
    c.set(x, y + h, z, f'{c.fire}[lit=true]')


def crane(c, x, z, way):
    dx, dz = VEC[way]
    for k in range(7):
        c.set(x, S + k, z, f'{c.log}[axis=y]')
    for f in range(-1, 5):
        c.set(x + dx * f, S + 7, z + dz * f, f'{c.log}[axis={"z" if dz else "x"}]')
    for k in (6, 5, 4):
        c.set(x + dx * 4, S + k, z + dz * 4, 'chain[axis=y]')
    c.set(x + dx * 4, S + 3, z + dz * 4, 'barrel[facing=up]')


def drift(x, z, mix):
    """The earth of a yard: what lies there lies in patches that run into one another, not strewn block by block."""
    n = (math.sin(x * .31 + z * .11) + math.sin(z * .27 - x * .13 + 1.7) + math.sin((x + z) * .19 + .6)) / 6 + .5 + (((x * 7919 + z * 104729) % 97) / 97 - .5) * .22
    return mix[min(len(mix) - 1, max(0, int(n * len(mix))))]


def ground(c, m, patches):
    """The yard's floor over its footing, patches (x0, z0, x1, z1, mixture)."""
    for x in range(m, c.w - m):
        for z in range(m, c.d - m):
            for y in range(G - 3, G):
                c.set(x, y, z, c.stones[0])
            c.set(x, G, z, drift(x, z, c.yard))
    for x0, z0, x1, z1, mix in patches:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                c.set(x, G, z, drift(x, z, mix))


def worker(c, x, z, trade, level=3, y=None):
    y = S if y is None else y
    c.who(x, y, z, 'villager', {'Xp': Int(1), 'VillagerData': {'type': 'minecraft:plains', 'profession': 'minecraft:none', 'level': Int(1)},
          'NeoForgeData': {'OrorSettlement': 'fortress', 'RoyalDeferredProfession': 'minecraft:' + trade, 'RoyalDeferredLevel': Int(level)}})


# =============================================================================================== 村人の砦
def villager():
    c = Fort('villager_fortress', 128, 84, 128, 1130, ('stone_bricks', 'cracked_stone_bricks', 'andesite', 'mossy_stone_bricks'),
             ('cobblestone', 'stone_bricks', 'mossy_cobblestone'), 'polished_andesite', 'spruce_planks', 'spruce_log', 'spruce', 'stone_brick_stairs', 'stone_brick_slab',
             'stone_brick_wall', 'lantern', 'blue')
    c.kit = True
    c.roof, c.roof2, c.roofs, c.pane, c.fence, c.stripped, c.weight, c.fire = 'dark_oak_planks', 'spruce_planks', 'dark_oak', 'glass_pane', 'spruce_fence', 'stripped_spruce_log', 'cobblestone', 'campfire'
    c.yard = ['coarse_dirt'] * 4 + ['gravel'] * 3 + ['dirt_path'] * 0 + ['cobblestone'] * 2 + ['packed_mud'] * 2
    pave = ['cobblestone'] * 4 + ['stone_bricks'] * 4 + ['andesite'] * 2 + ['mossy_cobblestone']
    sand = ['sand'] * 5 + ['coarse_dirt']
    ground(c, 6, [(59, 28, 68, 121, pave), (44, 31, 83, 68, pave), (27, 69, 100, 73, pave), (42, 76, 57, 94, sand)])
    # the bank outside, then the moat
    for x, z in [(x, z) for x in range(6, 122) for z in range(6, 122)]:
        e = min(x - 6, z - 6, 121 - x, 121 - z)
        if e <= 1 or 8 <= e < 14:
            c.set(x, G, z, drift(x, z, ['grass_block'] * 5 + ['coarse_dirt']) if e <= 1 or e >= 9 else c.r.choice(pave))
            if 60 <= x <= 67 and z > 64:
                c.set(x, G, z, drift(x, z, pave))
        if 2 <= e <= 7:
            c.cut(x, G - 3, z, x, G, z)
            c.set(x, G - 5, z, 'stone_bricks'); c.set(x, G - 4, z, c.r.choice(['gravel', 'cobblestone', 'mossy_cobblestone', 'clay']))
            for y in range(G - 3, G):
                c.set(x, y, z, 'water')
        if e in (1, 8):
            for y in range(G - 5, G):
                c.set(x, y, z, c.stone(x, y, z))
            c.set(x, G, z, drift(x, z, pave))
    # stakes on the berm
    for i in range(18, 110):
        for x, z in ((i, 15), (15, i), (112, i), (i, 112)):
            if i % 3 == 0 and not (56 <= x <= 71 and z == 112):
                c.set(x, S, z, 'spruce_fence'); c.set(x, S + 1, z, 'spruce_fence') if i % 2 else None
    T = G + 13                                   # the walk's floor
    c.curtain(24, 22, 103, 26, 5, T, 'north')
    c.curtain(24, 101, 103, 105, 5, T, 'south')
    c.curtain(22, 24, 26, 103, 5, T, 'west')
    c.curtain(101, 24, 105, 103, 5, T, 'east')
    c.box(27, S, 27, 100, S, 27) if False else None
    # corner towers: two spired, two open platforms for the engines
    c.round_tower(24, 24, 8, G + 25, 1.5, None, doors2=[('east', T + 1), ('south', T + 1)])
    c.round_tower(103, 24, 8, G + 25, 1.5, None, doors2=[('west', T + 1), ('south', T + 1)])
    c.round_tower(24, 103, 8, G + 20, None, None, doors2=[('east', T + 1), ('north', T + 1)])
    c.round_tower(103, 103, 8, G + 20, None, None, doors2=[('west', T + 1), ('north', T + 1)])
    # half way along: smaller drums
    for cx, cz, a, b in ((22, 69, 'north', 'south'), (105, 69, 'north', 'south'), (63, 22, 'west', 'east')):     # (r115: between the long houses; they stood in the corners of two)
        c.round_tower(cx, cz, 6, G + 18, None, None, doors2=[(a, T + 1), (b, T + 1)])
    K = NS + ':kingdom_guard'
    gun(c, 24, G + 21, 103, 'mle_1934', 'south', K); gun(c, 103, G + 21, 103, 'mle_1934', 'south', K)
    gun(c, 22, G + 19, 69, 'bl_132', 'west', K); gun(c, 105, G + 19, 69, 'bl_132', 'east', K); gun(c, 63, G + 19, 22, 'mk_42', 'north', K)
    # the gate: two drums, the passage between them, two grates, the room over it
    c.box(56, G - 3, 99, 71, G + 17, 107)
    c.round_tower(54, 104, 6, G + 23, 1.4, None, doors2=[('north', S), ('west', T + 1), ('east', G + 9)])
    c.round_tower(73, 104, 6, G + 23, 1.4, None, doors2=[('north', S), ('east', T + 1), ('west', G + 9)])
    c.cut(61, S, 97, 66, S + 5, 111)
    for x in (61, 66):
        for z in range(99, 108):
            c.set(x, S + 5, z, f'{c.stair}[facing={"west" if x == 61 else "east"},half=top]')
    for z in (106, 100):                          # the grates, drawn up
        for x in range(61, 67):
            c.set(x, S + 5, z, 'iron_bars') if x not in (61, 66) else None
            c.set(x, S + 4, z, 'iron_bars')
    c.cut(58, G + 9, 101, 69, G + 13, 105)        # the gate room: winches, holes over the passage
    c.fill(58, G + 8, 101, 69, G + 8, 105, c.plank)
    for x in (62, 65):
        c.set(x, G + 8, 103, 'iron_trapdoor[facing=north,half=top,open=false]')
        c.cut(x, G + 6, 103, x, G + 7, 103)
        for z in (101, 105):
            c.set(x, G + 9, z, 'grindstone[face=floor,facing=east]')
    c.hang(63, G + 14, 103, 1); c.hang(60, G + 14, 103, 1); c.hang(67, G + 14, 103, 1)
    for x in (59, 63, 64, 68):
        c.cut(x, G + 11, 106, x, G + 12, 107)
    for x in range(57, 71):                       # its parapet, out over the gate
        c.set(x, G + 16, 108, f'{c.stair}[facing=north,half=top]'); c.set(x, G + 17, 108, c.stone(x, 0, 0)); c.set(x, G + 18, 108, c.stone(x, 0, 0))
        if x % 3:
            c.set(x, G + 19, 108, c.stone(x, 0, 0))
        c.set(x, G + 18, 99, c.stone(x, 0, 0)) if x % 2 else None
    for x in (58, 69):
        c.flag(x, G + 14, 108, 'south'); c.flag(x, G + 14, 98, 'north')
    c.flag(63, G + 13, 108, 'south', 'white'); c.flag(64, G + 13, 108, 'south', 'white')
    for x, f in ((60, 'west'), (67, 'east')):
        c.torch(x, S + 3, 108, 'south'); c.torch(x, S + 3, 98, 'north')
    for z in (102, 105):
        c.torch(61, S + 2, z, 'east'); c.torch(66, S + 2, z, 'west')
    # the bridge over the moat, its chains to the gate
    for z in range(108, 122):
        for x in range(60, 68):
            if z >= 112:
                c.set(x, G, z, 'spruce_planks' if x not in (60, 67) else 'spruce_log[axis=z]')
                if z in (114, 115) or z in (118,):
                    pass
    for k in range(9):
        for x in (60, 67):
            c.set(x, S + 8 - k, 109 + k // 1 if k < 9 else 0, 'chain[axis=y]') if k % 1 == 0 and not c.get(x, S + 8 - k, 109 + k) else None
    gun(c, 64, G + 18, 103, 'tow', 'south', K, 1)
    for x in (62, 65):
        murder(c, x, G + 7, 104, 'arrow')
        c.cut(x, S + 5, 104, x, G + 6, 104)
        murder(c, x, G + 7, 101, 'arrow')
        c.cut(x, S + 5, 101, x, G + 6, 101)
    # flights up to the walk
    c.steps(45, 100, 'west', 'north', T); c.steps(82, 100, 'east', 'north', T)
    c.steps(45, 27, 'west', 'south', T); c.steps(82, 27, 'east', 'south', T)
    # ---------------------------------------------------------------- the inner ward: a higher wall round the keep
    U = G + 9
    for x0, z0, x1, z1 in ((44, 31, 83, 33), (44, 66, 83, 68), (44, 31, 46, 68), (81, 31, 83, 68)):
        c.box(x0, G - 3, z0, x1, U, z1)
    c.merlons(frame(44, 31, 83, 68), U + 1, 4, 2)
    for x, z in ((44, 31), (81, 31), (44, 66), (81, 66)):    # its square turrets
        c.box(x - 1, G - 3, z - 1, x + 3, U + 5, z + 3)
        c.merlons(frame(x - 1, z - 1, x + 3, z + 3), U + 6, 2, 1)
        c.set(x + 1, U + 6, z + 1, 'lantern[hanging=false]')
        for sx, f in ((x + 4, 'east'), (x - 2, 'west')):
            if 48 <= sx <= 79 or True:
                c.flag(sx, U + 2, z + 1, f) if not c.get(sx, U + 2, z + 1) else None
    c.box(58, G - 3, 65, 69, U + 5, 69)             # its gate
    c.merlons(frame(58, 65, 69, 69), U + 6, 3, 1)
    c.cut(62, S, 65, 65, S + 4, 69)
    for x in range(62, 66):
        c.set(x, S + 4, 67, 'iron_bars')
    for x in (60, 67):
        c.flag(x, S + 9, 70, 'south'); c.torch(x, S + 3, 70, 'south'); c.torch(x, S + 3, 64, 'north')
    c.steps(47, 60, 'north', 'east', U)             # up its west side
    # ---------------------------------------------------------------- the keep
    kx0, kz0, kx1, kz1, K = 54, 36, 73, 55, G + 36
    c.box(kx0, G - 3, kz0, kx1, K, kz1)
    for k in range(3):
        for x, z in frame(kx0 - 1, kz0 - 1, kx1 + 1, kz1 + 1):
            c.set(x, S + k, z, c.stone(x, S + k, z))
    for x, z in frame(kx0 - 1, kz0 - 1, kx1 + 1, kz1 + 1):
        c.set(x, S + 3, z, c.trim)
        c.set(x, K - 1, z, c.trim); c.set(x, K, z, c.stone(x, K, z))
    c.merlons(frame(kx0 - 1, kz0 - 1, kx1 + 1, kz1 + 1), K + 1, 4, 2)
    levels = [G, G + 8, G + 15, G + 22, G + 29, K]
    for a, b in zip(levels, levels[1:]):
        c.cut(kx0 + 3, a + 1, kz0 + 3, kx1 - 3, b - 1, kz1 - 3)
        c.fill(kx0 + 3, a, kz0 + 3, kx1 - 3, a, kz1 - 3, c.plank if a > G else 'polished_andesite')
        for x in range(kx0 + 3, kx1 - 2, 4):         # beams
            for z in range(kz0 + 3, kz1 - 2):
                c.set(x, b - 1, z, f'{c.log}[axis=z]')
        for x in (kx0 + 7, kx1 - 5 + 0):
            for z in (kz0 + 6, kz1 - 6):
                c.hang(x, b - 1, z, 1)
        for x, z, f in ((kx0 + 3, kz0 + 10, 'east'), (kx1 - 3, kz0 + 10, 'west'), (kx0 + 10, kz0 + 3, 'south'), (kx0 + 10, kz1 - 3, 'north')):
            c.torch(x, a + 4, z, f)
        wide = a in (G + 8, G + 22)                  # windows: slits, the hall's wide and tall
        for k in (5, 9, 13, 16) if False else (6, 13):
            for q in range(3):
                for w in ((0, 1) if wide else (0,)):
                    for y in range(a + 3, a + (6 if wide else 5)):
                        for x, z in ((kx0 + k + w, kz0 + q), (kx0 + k + w, kz1 - q), (kx0 + q, kz0 + k + w), (kx1 - q, kz0 + k + w)):
                            if q == 1 and wide:
                                c.set(x, y, z, 'glass_pane')
                            else:
                                c.b.pop((x, y, z), None)
    for x, z in ((kx0 - 2, kz0 - 2), (kx1 - 2, kz0 - 2), (kx0 - 2, kz1 - 2), (kx1 - 2, kz1 - 2)):   # four turrets
        c.box(x, G - 3, z, x + 4, K + 6, z + 4)
        for k in range(0, 4):
            c.set(x + 2, K + 1 + k, z + 2, 'stone_bricks')
        c.merlons(frame(x, z, x + 4, z + 4), K + 7, 2, 1)
        for y in range(G + 6, K, 9):
            for xx, zz in ((x + 2, z), (x + 2, z + 4), (x, z + 2), (x + 4, z + 2)):
                if (xx, y, zz) in c.b and (xx < kx0 or xx > kx1 or zz < kz0 or zz > kz1):
                    c.b.pop((xx, y, zz), None); c.b.pop((xx, y + 1, zz), None)
        c.set(x + 2, K + 7, z + 2, 'campfire[lit=true]')
    for y in range(S, K + 1):                          # the way up
        c.set(kx0 + 3, y, kz0 + 3, 'ladder[facing=south]')
    c.set(kx0 + 3, K + 1, kz0 + 3, 'spruce_trapdoor[facing=north,half=bottom,open=false]')
    c.cut(63, S, kz1 - 2, 64, S + 2, kz1 + 1)          # its door
    for x, h in ((63, 'left'), (64, 'right')):
        c.set(x, S, kz1, f'spruce_door[facing=north,half=lower,hinge={h},open=false]'); c.set(x, S + 1, kz1, f'spruce_door[facing=north,half=upper,hinge={h},open=false]')
        c.set(x, S + 2, kz1, 'polished_andesite')
    for x in (61, 66):
        c.torch(x, S + 3, kz1 + 2, 'south'); c.flag(x, S + 12, kz1 + 1, 'south')
        c.flag(x, S + 26, kz1 + 1, 'south', 'white')
    for x in range(58, 70, 11):
        c.flag(x, S + 26, kz1 + 1, 'south')
    for x0 in (57, 68):
        hanging(c, x0, S + 32 - 1, kz1 + 1, 3, 10, 'blue', 'white')
    mx, mz = 63, 45                                     # the standard on the roof
    for y in range(K + 1, K + 13):
        c.set(mx, y, mz, f'{c.log}[axis=y]' if y < K + 4 else c.fence)
    for y in range(K + 8, K + 12):
        for x in range(mx + 1, mx + 7):
            c.set(x, y, mz, ('white' if y in (K + 9, K + 10) and x in (mx + 3, mx + 4) else 'blue') + '_wool')
    gun(c, 59, K + 1, 50, 'hpj_11', 'south', NS + ':kingdom_guard', 1); gun(c, 68, K + 1, 50, 'hpj_11', 'south', NS + ':kingdom_guard', 1)
    # rooms: the guard's hall, the war room, the general's floor, the armoury, the watch
    f = G + 1
    for x in range(60, 68):
        c.set(x, f, 44, f'{c.slab.replace("stone_brick", "spruce")}[type=top]')
    for x in range(60, 68, 2):
        c.set(x, f, 43, 'spruce_stairs[facing=north,half=bottom]'); c.set(x, f, 45, 'spruce_stairs[facing=south,half=bottom]')
    c.chest(69, f, 40, 'west', 'fort_armory'); c.set(70, f, 48, 'barrel[facing=up]'); c.set(70, f, 49, 'barrel[facing=up]'); c.set(70, f + 1, 48, 'barrel[facing=up]')
    f = G + 9
    c.fill(61, f, 43, 66, f, 47, 'spruce_slab[type=top]')
    c.fill(62, f + 1, 44, 65, f + 1, 46, 'white_carpet'); c.set(63, f + 1, 45, 'blue_carpet'); c.set(66, f + 1, 43, 'lantern[hanging=false]')
    c.set(70, f, 41, 'cartography_table'); c.set(70, f, 42, 'lectern[facing=west]')
    for x in range(58, 70, 3):
        c.flag(x, f + 4, 39, 'south', 'blue' if x % 2 else 'white')
    f = G + 16
    c.fill(60, f, 42, 67, f, 49, 'blue_carpet'); c.bed(69, f, 40, 'blue', 'north') if False else c.bed(68, f, 41, 'blue', 'north')
    c.chest(66, f, 39, 'south', 'royal_treasury'); c.set(62, f, 39, 'bookshelf'); c.set(63, f, 39, 'bookshelf'); c.set(62, f + 1, 39, 'bookshelf'); c.set(63, f + 1, 39, 'bookshelf')
    c.set(64, f, 40, 'spruce_stairs[facing=south,half=bottom]')
    f = G + 23
    for x in (59, 62, 65, 68):
        c.set(x, f, 39, 'smithing_table' if x == 59 else 'grindstone[face=floor,facing=south]' if x == 62 else 'anvil[facing=east]' if x == 65 else 'fletching_table')
    c.chest(70, f, 45, 'west', 'royal_armory'); c.chest(70, f, 47, 'west', 'fort_armory')
    for z in (44, 46, 48, 50):
        c.set(57, f, z, 'barrel[facing=up]'); c.set(57, f + 1, z, 'barrel[facing=up]') if z % 4 == 0 else None
    f = G + 30
    c.set(63, f, 46, 'bell[attachment=floor,facing=south]')
    for x, z in ((60, 50), (67, 50), (60, 41), (67, 41)):
        c.set(x, f, z, 'target')
    # hidden things: a turning wall in the guards' hall and one by the general's bed, each to a room in a turret; chests under carpets
    secret(c, 56, S, 50, 'north', 'west')
    c.cut(55, S, 51, 55, S + 1, 53); c.cut(53, S, 54, 55, S + 3, 56); c.set(54, S + 3, 55, 'lantern[hanging=true]')
    c.chest(53, S, 55, 'east', 'fort_hidden'); c.chest(54, S, 56, 'north', 'fort_armory'); c.set(53, S, 54, 'barrel[facing=up]')
    f = G + 16
    secret(c, 71, f, 42, 'south', 'east')
    c.cut(72, f, 41, 72, f + 1, 38); c.cut(72, f, 35, 74, f + 3, 37); c.set(73, f + 3, 36, 'lantern[hanging=true]')
    c.chest(74, f, 36, 'west', 'fort_hidden'); c.chest(73, f, 35, 'south', 'royal_treasury'); c.set(74, f, 35, 'gold_block')
    c.chest(64, f - 1, 47, 'north', 'fort_hidden'); c.set(64, f, 47, 'blue_carpet')
    c.chest(63, G + 8, 48, 'north', 'fort_armory'); c.set(63, G + 9, 48, 'gray_carpet')
    # ---------------------------------------------------------------- the outer ward: the camp
    hall(c, 28, 34, 39, 62, 2, 'z', [(39, 42, 'east'), (39, 54, 'east')], 'white_terracotta', chimney=(28, 47))
    hall(c, 88, 34, 99, 62, 2, 'z', [(88, 42, 'west'), (88, 54, 'west')], 'white_terracotta', chimney=(98, 47))
    n = 0
    for x0, w in ((29, 1), (89, 1)):                       # bunks, both storeys: forty-eight
        for y in (S, G + 6):
            for z in range(37, 61, 4):
                for x in (x0 + 1, x0 + 7):
                    if n < 48:
                        c.bed(x, y, z, 'blue' if y == S else 'gray', 'north') if not c.get(x, y, z) and not c.get(x, y, z - 1) else None
                        n += 1
                c.put(x0 + 4, y, z, 'barrel[facing=up]') if z % 8 == 5 else None
    c.chest(38, S, 60, 'west', 'royal_house'); c.chest(38, S, 36, 'west', 'royal_house'); c.chest(89, S, 60, 'east', 'royal_house'); c.chest(89, S, 36, 'east', 'royal_house')
    # the smithy, open to the yard, and the stores with their crane
    hall(c, 28, 76, 38, 92, 1, 'z', [], None, light=5, chimney=(29, 83))
    c.cut(38, S, 78, 38, S + 3, 82); c.cut(38, S, 86, 38, S + 3, 90)
    for z in (80, 88):
        c.set(38, S + 3, z, 'lantern[hanging=true]')
    for i, s in enumerate(('blast_furnace[facing=east]', 'blast_furnace[facing=east]', 'smithing_table', 'anvil[facing=north]', 'grindstone[face=floor,facing=east]', 'stonecutter[facing=east]')):
        c.set(31 if i < 2 else 34, S, (81, 86, 79, 82, 87, 90)[i], s)
    c.set(29, S, 82, 'lava_cauldron'); c.set(33, S, 84, 'water_cauldron[level=3]'); c.chest(29, S, 78, 'east', 'fort_armory'); c.chest(29, S, 90, 'east', 'royal_house')
    hall(c, 89, 76, 99, 92, 1, 'z', [(89, 83, 'west')], None, light=5)
    for x in (91, 92, 95, 96):
        for z in (78, 79, 81, 87, 88, 90):
            s = c.r.choice(('barrel[facing=up]', 'barrel[facing=up]', 'hay_block[axis=y]', 'composter'))
            c.put(x, S, z, s)
            if c.r.random() < .5:
                c.put(x, S + 1, z, 'barrel[facing=up]')
    c.chest(98, S, 84, 'west', 'royal_house'); c.chest(98, S, 85, 'west', 'royal_house') if False else None
    crane(c, 86, 88, 'west')
    # drill ground: posts, butts, a ring
    for x, z in frame(42, 76, 57, 94):
        if not (49 <= x <= 51 and z == 76):
            c.set(x, S, z, 'spruce_fence')
    for z in (79, 83, 87, 91):
        dummy(c, 45, z, 'east')
    for z in (80, 84, 88):
        c.set(55, S, z, 'hay_block[axis=x]'); c.set(55, S + 1, z, 'target'); c.set(56, S, z, 'hay_block[axis=x]'); c.set(55, S + 2, z, 'redstone_lamp[lit=false]')
    brazier(c, 43, 77); brazier(c, 56, 77); brazier(c, 43, 93); brazier(c, 56, 93)
    # the engines' park
    trebuchet(c, 74, 84, 'south'); trebuchet(c, 81, 84, 'south')
    balls(c, 70, 91, 'polished_andesite'); balls(c, 78, 92, 'cobblestone'); brazier(c, 70, 77); brazier(c, 85, 77)
    # a wooden watch tower, the well, the armourers' racks along the inner wall
    for x, z in ((33, 67), (37, 67), (33, 71), (37, 71)):
        c.fill(x, S, z, x, G + 19, z, 'spruce_log[axis=y]')            # up to the roof: it stood on nothing
    for y in (G + 6, G + 12):
        for x, z in frame(33, 67, 37, 71):
            c.put(x, y, z, 'spruce_fence')
    c.fill(32, G + 14, 66, 38, G + 14, 72, 'spruce_planks')
    for x, z in frame(32, 66, 38, 72):
        c.put(x, G + 15, z, 'spruce_fence')
    for k in range(5):
        for x, z in frame(31 + k, 65 + k, 39 - k, 73 - k):
            c.set(x, G + 18 + k, z, 'dark_oak_planks')
    c.set(35, G + 17, 69, 'chain[axis=y]') if False else c.hang(35, G + 21, 69, 3)
    for y in range(S, G + 15):
        c.set(35, y, 67, 'spruce_log[axis=y]'); c.set(35, y, 68, 'ladder[facing=south]')
    for x in range(86, 91):                                # the well
        for z in range(68, 73):
            e = max(abs(x - 88), abs(z - 70))
            for y in range(G - 3, G + 1):
                c.set(x, y, z, 'water' if e <= 1 and y > G - 3 else 'cobblestone')
            if e == 2:
                c.set(x, S, z, 'cobblestone_wall[up=true]' if (x, z) != (88, 72) else 'cobblestone_slab[type=bottom]')
    # and what is down it: a door in its side, a way up to a dry vault
    c.box(74, 8, 66, 91, 14, 74)
    c.box(86, 8, 68, 90, 14, 72)
    c.cut(87, 10, 69, 89, G, 71)
    c.fill(87, 10, 69, 89, G, 71, 'water')
    c.set(86, 10, 70, 'spruce_door[facing=west,half=lower,hinge=left,open=false]'); c.set(86, 11, 70, 'spruce_door[facing=west,half=upper,hinge=left,open=false]')
    c.cut(83, 10, 70, 85, 11, 70); c.cut(82, 11, 70, 82, 12, 70); c.set(82, 10, 70, 'stone_brick_stairs[facing=west,half=bottom]')
    c.cut(76, 11, 68, 81, 13, 72); c.set(78, 13, 70, 'lantern[hanging=true]'); c.set(81, 12, 71, 'wall_torch[facing=north]')
    c.chest(76, 11, 70, 'east', 'fort_hidden'); c.chest(76, 11, 68, 'east', 'royal_treasury'); c.chest(76, 11, 72, 'east', 'fort_armory')
    c.set(79, 11, 68, 'barrel[facing=up]'); c.set(80, 11, 72, 'cobweb'); c.set(77, 11, 72, 'cobweb')
    for x, z in ((86, 68), (90, 68), (86, 72), (90, 72)):
        c.fill(x, S + 1, z, x, S + 3, z, 'spruce_fence')
    c.fill(86, S + 4, 68, 90, S + 4, 72, 'spruce_slab[type=bottom]'); c.set(88, S + 3, 70, 'lantern[hanging=true]')
    for x in (49, 53, 74, 78):                              # racks in the keep's yard
        c.set(x, S, 63, 'spruce_fence'); c.set(x + 1, S, 63, 'spruce_fence'); c.set(x, S + 1, 63, 'spruce_fence'); c.set(x + 1, S + 1, 63, 'spruce_slab[type=bottom]')
    for x, z in ((57, 60), (70, 60), (50, 35), (77, 35), (57, 74), (70, 74), (57, 97), (70, 97), (42, 72), (85, 72), (30, 30), (97, 30), (42, 30), (85, 30), (30, 97), (97, 97)):
        if not c.get(x, S, z):
            brazier(c, x, z)
    def more(k):
        from grandkit import Mat, OPP
        g = k.g; T = Mat('trim'); W = Mat('wall')
        kx0, kz0, kx1, kz1, K = 54, 36, 73, 55, G + 36                   # the keep (after the White Tower and Rochester): flat buttresses up the middle of each side, a string at each floor, caps on the four turrets
        for f, n, at in k.sides(kx0, kz0, kx1, kz1):
            for q in range(3, n - 2):
                for y in range(S + 4, K - 2):
                    x, z = at(q, 1); mid = q in (n // 2, n // 2 + 1)
                    if y in (G + 8, G + 15, G + 22, G + 29): g.put(x, y, z, T.b if mid else T.up(OPP[f]))
                    elif mid: g.put(x, y, z, W.b)
        for x, z in ((kx0 - 2, kz0 - 2), (kx1 - 2, kz0 - 2), (kx0 - 2, kz1 - 2), (kx1 - 2, kz1 - 2)):
            for a in (0, 4):
                for b in (0, 4): [g.set(x + a, y, z + b, W.b if y < K + 10 else T.b) for y in range(K + 7, K + 11)]
            for a in range(5):
                for b in range(5):
                    if a in (0, 4) or b in (0, 4): g.set(x + a, K + 11, z + b, T.b)
            k.spire(x + 2, z + 2, 3, K + 12, 7, 'dark', shape='sq', lucarne=False)
        # the gatehouse: a moulded arch about the way in, a row of windows under hoods, a shelf on corbels, the arms between
        for y in range(S, S + 8):
            for u, x in ((3.5, 60), (3.5, 67)): g.set(x, y, 108, T.b) if y < S + 6 else None
        for x in range(60, 68):
            u = abs(x - 63.5); h = S + 6 + (2 if u < 1 else 2 if u < 2 else 1 if u < 3 else 0)
            for y in range(S + 6, h + 1): g.set(x, y, 108, T.b) if u > 3 or y >= S + 6 else None
        for x in range(57, 71): g.put(x, G + 9, 108, T.up('north') if x % 2 else T.sb('top'))
    finery(c, more, wall=('stone_bricks', dict()), base=('cobblestone', dict()), trim=('polished_andesite', dict()), dark=('dark_oak_planks spruce_planks', dict(course=4)))
    n = c.finish()
    # ---------------------------------------------------------------- the garrison
    O = NS + ':'
    c.who(63, S, 60, O + 'villager_general')
    for x, y, z in ((60, S, 72), (67, S, 72), (59, S, 95), (68, S, 95), (62, S, 100), (65, S, 100), (47, T + 1, 103), (80, T + 1, 103), (24, T + 1, 45), (103, T + 1, 45), (24, T + 1, 82), (103, T + 1, 82),
                    (45, T + 1, 24), (82, T + 1, 24), (48, S, 85), (50, S, 88)):
        c.who(x, y, z, O + 'kingdom_guard')
    for x, y, z in ((61, S, 63), (66, S, 63), (61, S, 57), (66, S, 57), (60, G + 9, 50), (67, G + 9, 50)):
        c.who(x, y, z, O + 'imperial_guard')
    for x, y, z in ((60, K + 1, 45), (67, K + 1, 45), (62, G + 9, 103), (51, S, 60)):
        c.who(x, y, z, O + 'royal_mage')
    for x, z in ((57, 71), (70, 71), (64, 92), (86, 74)):
        c.who(x, S, z, 'iron_golem')
    trades = {'weaponsmith': [(36, 84), (36, 80), (40, 80)], 'armorer': [(36, 88), (33, 86), (40, 88)], 'toolsmith': [(32, 89), (32, 79)], 'mason': [(84, 80), (71, 87)],
              'fletcher': [(48, 80), (53, 86), (53, 82)], 'butcher': [(93, 83), (94, 86)], 'cartographer': [(60, G + 9, 41)], 'cleric': [(68, G + 16, 46)], 'librarian': [(61, G + 9, 41)],
              'farmer': [(34, 46), (34, 53), (33, 41), (94, 46), (94, 53)], 'leatherworker': [(93, 41), (34, 57)], 'shepherd': [(93, 57), (86, 75)], 'fisherman': [(84, 70), (91, 74)]}
    m = 0
    for t, ps in trades.items():
        for p in ps:
            x, y, z = p if len(p) == 3 else (p[0], S, p[1])
            worker(c, x, z, t, 3, y); m += 1
    print(c.name, 'columns', n, 'workers', m, 'guns', c.guns, 'beds', sum('part=foot' in s for s, _ in c.b.values()), 'chests', sum('LootTable' in (q or {}) for _, q in c.b.values()), 'people', len(c.ents))
    return c



def finery(c, more=None, **roles):
    """(r114, the user: "既存の王国も含めて作り直していってね") The fort in the hands of the new castles' kit (royalty.py): its spires put up, lintels, brackets, blind windows in the bare walls, one colour to a face. Posts, guns, chests stay to the letter."""
    import royalty as Y
    k = Y.adopt(c, c.name, roof=lambda x, y, z: None, slate=lambda x, y, z: False, floor=lambda x, z: G, pale=(c.stones[0],), trims=(c.trim,), **roles)
    for j in c.jobs: j(k)
    if more: more(k)
    print('  finery', Y.release(k, c))


# =============================================================================================== 邪悪な要塞
TRAPS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fort_traps.json')))
POISON = {'id': 'minecraft:dispenser', 'Items': L(10, [{'Slot': Byte(0), 'id': 'minecraft:tipped_arrow', 'count': Int(64), 'components': {'minecraft:potion_contents': {
    'custom_effects': L(10, [{'id': 'minecraft:wither', 'amplifier': Byte(1), 'duration': Int(1600)}])}}}])}


def trap(c, kind, x0, z0, dy=0):
    for x, y, z, s in TRAPS[kind]:
        c.set(x0 + x, y + dy, z0 + z, s, dict(POISON) if s.startswith('dispenser') else None)


def cloud(c, x, y, z, radius):
    c.ents.append(((float(x), float(y), float(z)), (int(x), int(y), int(z)), {'id': 'minecraft:area_effect_cloud', 'PersistenceRequired': Byte(1), 'Radius': Float(radius),
        'Duration': Int(2000000000), 'WaitTime': Int(0), 'ReapplicationDelay': Int(10), 'RadiusPerTick': Float(0), 'RadiusOnUse': Float(0), 'DurationOnUse': Int(0),
        'potion_contents': {'custom_color': Int(2437956), 'custom_effects': L(10, [{'id': 'minecraft:slowness', 'amplifier': Byte(3), 'duration': Int(160)}])}}))


def illager():
    c = Fort('illager_fortress', 144, 94, 144, 1131, ('deepslate_bricks', 'cracked_deepslate_bricks', 'polished_blackstone_bricks', 'cobbled_deepslate'),
             ('cobbled_deepslate', 'blackstone', 'polished_blackstone_bricks'), 'polished_blackstone', 'dark_oak_planks', 'dark_oak_log', 'dark_oak', 'deepslate_brick_stairs', 'deepslate_brick_slab',
             'polished_blackstone_brick_wall', 'lantern', 'red')
    c.spiked = True; c.kit = True
    c.roof, c.roof2, c.roofs, c.pane, c.fence, c.stripped, c.weight, c.fire = 'deepslate_tiles', 'cracked_deepslate_tiles', 'deepslate_tile', 'iron_bars', 'dark_oak_fence', 'stripped_dark_oak_log', 'blackstone', 'campfire'
    c.yard = ['coarse_dirt'] * 3 + ['gravel'] * 3 + ['cobbled_deepslate'] * 3 + ['mud'] + ['soul_soil']
    pave = ['cobbled_deepslate'] * 3 + ['deepslate_tiles'] * 3 + ['polished_blackstone_bricks'] * 3 + ['cracked_deepslate_tiles']
    ground(c, 6, [(66, 86, 77, 137, pave), (44, 33, 99, 86, pave), (27, 91, 116, 94, pave)])
    lo, hi = 6, 137
    for x in range(6, 138):                          # the bank, the ditch of spikes, the berm
        for z in range(6, 138):
            e = min(x - 6, z - 6, 137 - x, 137 - z)
            if e <= 1 or e in (8, 9, 10, 11, 12, 13):
                c.set(x, G, z, drift(x, z, ['podzol'] * 2 + ['coarse_dirt'] * 3 + ['gravel'] * 2) if e <= 1 or e >= 9 else c.r.choice(pave))
            if 2 <= e <= 7:
                c.cut(x, G - 3, z, x, G, z)
                c.set(x, 11, z, 'blackstone'); c.set(x, 12, z, 'dripstone_block' if (x + z) % 2 else c.r.choice(['blackstone', 'gravel']))
                if (x + z) % 2:
                    c.set(x, 13, z, 'pointed_dripstone[thickness=tip,vertical_direction=up]')
            if e in (1, 8):
                for y in range(11, G + 1):
                    c.set(x, y, z, c.stone(x, y, z))
    for i in range(18, 126, 2):                      # stakes on the berm, a light on every sixth
        for x, z in ((i, 16), (16, i), (127, i), (i, 127)):
            if 62 <= x <= 81 and z == 127:
                continue
            c.set(x, S, z, 'dark_oak_fence')
            if i % 4 == 0:
                c.set(x, S + 1, z, 'dark_oak_fence')
            if i % 12 == 0:
                c.set(x, S + 2, z, 'soul_lantern[hanging=false]')
    T = G + 16
    c.curtain(26, 22, 117, 26, 5, T, 'north')
    c.curtain(26, 117, 117, 121, 5, T, 'south')
    c.curtain(22, 26, 26, 117, 5, T, 'west')
    c.curtain(117, 26, 121, 117, 5, T, 'east')
    c.round_tower(25, 25, 9, G + 30, 2.1, None, doors2=[('east', T + 1), ('south', T + 1)])
    c.round_tower(118, 25, 9, G + 30, 2.1, None, doors2=[('west', T + 1), ('south', T + 1)])
    c.round_tower(25, 118, 9, G + 26, 2.1, None, doors2=[('east', T + 1), ('north', T + 1)])
    c.round_tower(118, 118, 9, G + 26, 2.1, None, doors2=[('west', T + 1), ('north', T + 1)])
    for cx, cz, a, b in ((22, 72, 'north', 'south'), (121, 72, 'north', 'south'), (71, 22, 'west', 'east')):
        c.round_tower(cx, cz, 7, G + 23, None, None, doors2=[(a, T + 1), (b, T + 1)])
    P = 'minecraft:pillager'
    gun(c, 22, G + 24, 72, 'mk_42', 'west', P); gun(c, 121, G + 24, 72, 'mk_42', 'east', P); gun(c, 71, G + 24, 22, 'bl_132', 'north', P)
    # ---------------------------------------------------------------- the gatehouse between two towers
    c.box(62, G - 3, 114, 81, G + 24, 122)
    for x0, x1, y0, y1 in ((63, 80, G + 25, G + 26), (65, 78, G + 27, G + 27)):
        c.box(x0, y0, 115, x1, y1, 122)
    c.round_tower(58, 118, 7, G + 32, 2.1, None, doors2=[('north', S), ('west', T + 1), ('east', G + 13), ('east', G + 28)])
    c.round_tower(85, 118, 7, G + 32, 2.1, None, doors2=[('north', S), ('east', T + 1), ('west', G + 13), ('west', G + 28)])
    c.cut(69, S, 112, 74, S + 7, 124)
    c.cut(66, G + 13, 116, 77, G + 18, 120)          # the room behind the windows
    c.fill(66, G + 12, 116, 77, G + 12, 120, c.plank)
    for x in range(64, 80):                          # its face, a block proud of the wall: a deep pointed arch between buttresses, three lancets with fire behind them, a band under the battery
        u = abs(x - 71.5); f = 'east' if x < 72 else 'west'; o = OPP[f]
        for y in range(S, G + 27):
            hi = S + 6 + (3 if u < 1 else 2 if u < 2 else 1 if u < 3 else 0)        # the arch, open below this
            if u < 3 and y <= S + 6: continue
            if u > 7: c.set(x, y, 123, c.trim if y % 6 == 0 else c.stone(x, y, 123)); continue                                                            # the buttress at the corner
            if u < 5 and y <= hi + 2 and y >= S + 6 or 3 < u < 5 and y < S + 6:                                                                            # two orders of the arch
                inner = u < 4 and (y <= hi + 1); c.set(x, y, 123, c.trim if inner else c.stone(x, y, 123)); continue
            if y in (G + 12, G + 22): c.set(x, y, 123, c.trim); continue
            if y == G + 23: c.set(x, y, 123, f'{c.tst}[facing=north,half=top]') if x % 2 else None; continue
            if y > G + 23: c.set(x, y, 123, c.trim if y == G + 24 else c.stone(x, y, 123)) if y < G + 26 else None; continue
            if y < G + 12: c.set(x, y, 122, c.stone(x, y, 122)); continue
            w = u < 1 and y <= G + 20 or 2 < u < 4 and y <= G + 18 or 5 < u < 6 and y <= G + 17                                                            # the lancets: the middle one two wide
            if w and y >= G + 14:
                c.cut(x, y, 122, x, y, 123); c.set(x, y, 122, 'red_stained_glass'); c.set(x, y, 121, 'shroomlight' if y == G + 16 else 'red_nether_bricks')
                if y == (G + 20 if u < 1 else G + 18 if u < 4 else G + 17): c.set(x, y, 123, f'{c.tst}[facing={o if u < 1 else o},half=top]')
            else: c.set(x, y, 123, c.stone(x, y, 123))
    for x in range(69, 75):
        c.set(x, S + 7, 116, 'iron_bars'); c.set(x, S + 6, 116, 'iron_bars'); c.set(x, S + 5, 116, 'iron_bars') if x in (69, 74) else None
    for x, h in ((71, 5), (72, 5), (70, 3), (73, 3)): # a gable between the two guns, not in their way
        for y in range(G + 28, G + 28 + h): c.set(x, y, 122, c.stone(x, y, 122))
        c.set(x, G + 28 + h, 122, f'{c.tst}[facing={"east" if x < 72 else "west"},half=bottom]')
    for z in (114, 118, 121):
        c.torch(69, S + 3, z, 'east'); c.torch(74, S + 3, z, 'west')
    c.hang(68, G + 19, 118, 2); c.hang(75, G + 19, 118, 2); c.hang(72, G + 19, 118, 2)
    for x in range(64, 80):                          # the battery over it
        c.set(x, G + 28, 122, c.stone(x, G + 28, 0)) if x % 4 < 2 and not 69 < x < 74 else None
        c.set(x, G + 27, 115, c.stone(x, 0, 0)); c.set(x, G + 28, 115, c.stone(x, 0, 0)) if x % 2 else None
    gun(c, 67, G + 27, 118, 'mle_1934', 'south', P, 0) if False else None
    for x in (67, 76):
        c.box(x - 2, G + 27, 116, x + 2, G + 27, 120); gun(c, x, G + 28, 118, 'mle_1934', 'south', P, 0)
    for x in (66, 77):
        murder(c, x + (4 if x < 70 else -4), G + 11, 118, 'arrow') if False else None
    for x in (71, 72):
        for z in (117, 119):
            murder(c, x, G + 11, z, 'fire_charge'); c.cut(x, S + 7, z, x, G + 10, z)
    for x in (64, 79):
        c.flag(x, G + 7, 123, 'south'); c.torch(x + (1 if x < 70 else -1), S + 2, 123, 'south')
    for z in range(124, 138):                        # the bridge
        for x in range(68, 76):
            if z >= 129:
                c.set(x, G, z, 'dark_oak_planks' if x not in (68, 75) else 'dark_oak_log[axis=z]')
            else:
                c.set(x, G, z, drift(x, z, pave))
    for k in range(8):
        for x in (68, 75):
            c.put(x, S + 9 - k, 124 + k, 'chain[axis=y]')
    c.steps(47, 116, 'west', 'north', T); c.steps(96, 116, 'east', 'north', T)
    c.steps(100, 27, 'east', 'south', T) if False else None
    gun(c, 42, T + 1, 119, 'tow', 'south', P, 0); gun(c, 101, T + 1, 119, 'tow', 'south', P, 0)
    # ---------------------------------------------------------------- the burning ditch round the inner hold
    for x in range(39, 105):
        for z in range(28, 92):
            e = min(x - 39, z - 28, 104 - x, 91 - z)
            if 1 <= e <= 4:
                c.cut(x, G - 3, z, x, G, z)
                c.set(x, 8, z, 'blackstone'); c.set(x, 9, z, 'magma_block' if c.r.random() < .82 else 'blackstone')
            elif e in (0, 5):
                for y in range(8, G + 1):
                    c.set(x, y, z, c.stone(x, y, z) if y < G else c.r.choice(pave))
    for z in range(86, 92):
        for x in range(68, 76):
            c.set(x, G, z, drift(x, z, pave)); c.set(x, G - 1, z, c.trim)
        for x in (68, 75):
            c.set(x, S, z, f'{c.wallb}[up=true]')
    for x, z in ((68, 86), (75, 86), (68, 91), (75, 91)):
        c.set(x, S, z, c.trim); c.set(x, S + 1, z, 'soul_campfire[lit=true]')
    U = G + 13
    for x0, z0, x1, z1 in ((44, 33, 99, 35), (44, 84, 99, 86), (44, 33, 46, 86), (97, 33, 99, 86)):
        c.box(x0, G - 3, z0, x1, U, z1)
    c.merlons(frame(44, 33, 99, 86), U + 1, 4, 2)
    for x, z in frame(47, 36, 96, 83):               # its inner walk
        c.set(x, U - 1, z, f'{c.stair}[facing={"south" if z == 36 else "north" if z == 83 else "east" if x == 47 else "west"},half=top]') if (x + z) % 3 == 0 and False else None
    for x, z in ((45, 34), (98, 34), (45, 85), (98, 85)):
        c.round_tower(x, z, 4, G + 21, 2.3, None, floors=5)
    c.box(64, G - 3, 83, 79, U + 5, 87)
    c.merlons(frame(64, 83, 79, 87), U + 6, 3, 1)
    c.cut(69, S, 83, 74, S + 5, 87)
    for x in range(69, 75):
        c.set(x, S + 5, 85, 'iron_bars'); c.set(x, S + 4, 85, 'iron_bars') if x in (69, 71, 73) else None
    for x in (67, 76):
        hanging(c, x - (0 if x > 70 else 2), U + 3, 88, 3, 9, 'red', 'black'); c.torch(x + (1 if x < 70 else -1), S + 2, 88, 'south')
    c.steps(48, 70, 'north', 'east', U) if False else c.steps(47, 78, 'north', 'east', U)
    # ---------------------------------------------------------------- the black keep, in three stages
    x0, z0, x1, z1 = 56, 38, 87, 65
    K1, K2, K3 = G + 26, G + 42, G + 50
    c.box(x0, G - 3, z0, x1, K1, z1)
    for k in range(4):
        for x, z in frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
            c.set(x, S + k, z, c.stone(x, S + k, z))
    for x, z in frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
        c.set(x, S + 4, z, c.trim); c.set(x, K1 - 1, z, c.trim); c.set(x, K1, z, c.stone(x, K1, z))
        c.set(x, G + 13, z, c.trim) if (x, G + 13, z) not in c.b else None
    c.merlons(frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1), K1 + 1, 4, 2)
    for i, (x, z) in enumerate(frame(x0 - 1, z0 - 1, x1 + 1, z1 + 1)):    # ribs up its sides
        if (x - x0 + 1) % 6 == 3 and z in (z0 - 1, z1 + 1) and not (z == z1 + 1 and 67 <= x <= 76) or (z - z0 + 1) % 6 == 3 and x in (x0 - 1, x1 + 1):
            c.box(x, S, z, x, K1 + 3, z); c.set(x, K1 + 4, z, f'{c.wallb}[up=true]'); c.set(x, K1 + 5, z, f'{c.wallb}[up=true]')
    a0, b0, a1, b1 = 61, 42, 82, 61
    c.box(a0, K1, b0, a1, K2, b1)
    for x, z in frame(a0 - 1, b0 - 1, a1 + 1, b1 + 1):
        c.set(x, K2 - 1, z, c.trim); c.set(x, K2, z, c.stone(x, K2, z))
    c.merlons(frame(a0 - 1, b0 - 1, a1 + 1, b1 + 1), K2 + 1, 4, 2)
    for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
        c.round_tower(x, z, 4, G + 34, 2.4, None, floors=6)
    for x, z in ((a0, b0), (a1, b0), (a0, b1), (a1, b1)):
        c.box(x - 1, K1, z - 1, x + 1, K2 + 4, z + 1)
        for k in range(5):
            c.set(x, K2 + 5 + k, z, c.roof if k < 3 else f'{c.wallb}[up=true]')
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c.set(x + dx, K2 + 5, z + dz, c.roof)
    # the hall of the throne
    c.cut(x0 + 3, S, z0 + 3, x1 - 3, G + 12, z1 - 3)
    c.fill(x0 + 3, G, z0 + 3, x1 - 3, G, z1 - 3, lambda x, y, z: 'polished_blackstone' if (x + z) % 2 else 'deepslate_tiles')
    c.fill(x0 + 3, G + 13, z0 + 3, x1 - 3, G + 13, z1 - 3, 'deepslate_tiles')
    c.fill(x0 + 3, G + 14, z0 + 3, x1 - 3, G + 14, z1 - 3, c.plank)
    for z in range(z0 + 5, z1 - 3, 5):
        for x in (64, 79):
            c.fill(x, S, z, x, G + 12, z, 'polished_basalt[axis=y]')
            c.set(x, S, z, 'polished_blackstone'); c.set(x, G + 12, z, 'polished_blackstone')
            for q, f in ((-1, 'east'), (1, 'west')):
                c.set(x + q, G + 12, z, f'{c.stair}[facing={f},half=top]')
            c.torch(x + (1 if x < 70 else -1), S + 4, z, 'east' if x < 70 else 'west')
    for z in range(z0 + 8, z1 + 1):
        for x in range(70, 74):
            c.put(x, S, z, 'red_carpet' if x in (71, 72) or z % 3 else 'black_carpet')
    for x in range(67, 77):                          # the dais and the throne
        for z in range(z0 + 3, z0 + 8):
            c.set(x, S, z, 'polished_blackstone_bricks')
        c.set(x, S, z0 + 8, 'polished_blackstone_brick_stairs[facing=north,half=bottom]')
    for x in (71, 72):
        c.set(x, S + 1, z0 + 4, 'polished_blackstone_brick_stairs[facing=north,half=bottom]')
        c.fill(x, S + 1, z0 + 3, x, S + 5, z0 + 3, 'crying_obsidian')
    for x in (70, 73):
        c.fill(x, S + 1, z0 + 3, x, S + 4, z0 + 3, 'polished_blackstone_bricks'); c.set(x, S + 5, z0 + 3, 'soul_lantern[hanging=false]'); c.set(x, S + 1, z0 + 4, 'polished_blackstone_brick_wall[up=true]')
    for x in (67, 76):
        c.set(x, S + 1, z0 + 5, 'soul_campfire[lit=true]')
        hanging(c, x - 1, G + 12, z0 + 3, 3, 8, 'red', 'black')
    for x in (68, 75):
        for z in (z0 + 11, z0 + 17):
            c.hang(x, G + 13, z, 4)
    c.chest(60, S, 42, 'east', 'raider_vault'); c.chest(83, S, 42, 'west', 'raider_vault')
    # its doors and its long red windows
    c.cut(70, S, z1 - 2, 73, S + 4, z1 + 2)
    for x in (69, 74):
        c.fill(x, S, z1 + 1, x, S + 5, z1 + 1, c.trim); c.torch(x, S + 3, z1 + 2, 'south')
    for x in range(69, 75):
        c.set(x, S + 5, z1 + 1, c.trim)
    c.set(70, S + 4, z1 + 1, f'{c.stair}[facing=west,half=top]'); c.set(73, S + 4, z1 + 1, f'{c.stair}[facing=east,half=top]')
    for x in (60, 63, 80, 83):
        for y in range(S + 5, G + 12):
            for q in range(3):
                for z, o in ((z1 - q, 0), (z0 + q, 0)):
                    c.b.pop((x, y, z), None) if q != 1 else c.set(x, y, z, 'red_stained_glass_pane')
    for z in range(z0 + 6, z1 - 5, 5):
        for y in range(S + 5, G + 12):
            for q in range(3):
                for x in (x0 + q, x1 - q):
                    c.b.pop((x, y, z), None) if q != 1 else c.set(x, y, z, 'red_stained_glass_pane')
    for x in range(67, 77):                          # the great eye over the door
        for y in range(G + 15, G + 25):
            u, w = x - 71.5, y - (G + 19.5)
            q = math.hypot(u, w)
            if q < 4.2:
                c.cut(x, y, z1 - 2, x, y, z1 + 1)
                c.set(x, y, z1 - 1, 'black_stained_glass' if abs(u) < 1 and abs(w) < 3.2 else 'red_stained_glass' if q < 3.4 else c.trim)
                if q < 3.4 and abs(u) >= 1:
                    c.set(x, y, z1 - 2, 'shroomlight') if (x + y) % 2 == 0 else c.set(x, y, z1 - 2, 'magma_block')
            elif q < 5.2:
                c.set(x, y, z1 + 1, c.trim)
    # over the hall: the war room, and the treasury behind its corridor of wires
    F = G + 15
    c.cut(x0 + 3, F, z0 + 3, x1 - 3, K1 - 2, z1 - 3)
    for z in range(z1 - 2, z1 + 1):
        pass
    c.fill(x0 + 3, K1 - 1, z0 + 3, x1 - 3, K1 - 1, z1 - 3, c.plank)
    c.box(x0 + 3, F, z0 + 17, x1 - 3, K1 - 2, z0 + 17); c.box(67, F, z0 + 3, 67, K1 - 2, z0 + 17); c.box(76, F, z0 + 3, 76, K1 - 2, z0 + 17)
    c.cut(70, F, z0 + 17, 73, F + 2, z0 + 17)
    for z in (z0 + 7, z0 + 10, z0 + 13):
        trap(c, 'wire', 68, z, F - S)
    trap(c, 'wire', 68, z0 + 16, F - S)
    for x, z, t in ((69, z0 + 3, False), (74, z0 + 3, False), (71, z0 + 3, True), (72, z0 + 4, True)):
        c.chest(x, F, z, 'south', 'raider_vault', t)
        if t:
            c.set(x, F - 1, z, 'tnt[unstable=false]')
    for x, z in ((70, z0 + 5), (73, z0 + 5)):
        c.hang(x, K1 - 1, z, 2)
    for x, z in ((61, z0 + 6), (61, z0 + 13), (82, z0 + 6), (82, z0 + 13), (62, z0 + 21), (81, z0 + 21), (71, z0 + 21)):
        c.hang(x, K1 - 1, z, 3)
    c.fill(68, F, z0 + 20, 75, F, z0 + 22, 'dark_oak_slab[type=top]'); c.fill(69, F + 1, z0 + 21, 74, F + 1, z0 + 21, 'red_carpet'); c.set(68, F + 1, z0 + 20, 'lantern[hanging=false]')
    c.cut(67, F, z0 + 10, 67, F + 1, z0 + 10) if False else None
    c.cut(61, F, z0 + 17, 62, F + 2, z0 + 17); c.cut(81, F, z0 + 17, 82, F + 2, z0 + 17)
    # the rite chamber (west), the poisoners' (east)
    for x in range(60, 66):
        for z in range(z0 + 5, z0 + 11):
            q = max(abs(x - 62.5), abs(z - z0 - 7.5))
            c.set(x, F, z, 'crying_obsidian') if q == .5 and False else (c.set(x, F - 1, z, 'crying_obsidian') if q < 1 else c.set(x, F, z, 'red_candle[candles=3,lit=true]') if q > 2 and (x + z) % 2 else None)
    c.set(59, F, z0 + 14, 'enchanting_table'); c.set(60, F, z0 + 15, 'bookshelf'); c.set(61, F, z0 + 15, 'bookshelf') if False else None
    for z in (z0 + 4, z0 + 6, z0 + 8):
        c.set(84, F, z, 'brewing_stand'); c.set(84, F, z + 1, 'cauldron')
    c.set(80, F, z0 + 12, 'soul_campfire[lit=true]')
    # the second stage: the captains' floor, the arsenal; over it the lookout's tower
    M1, M2 = K1 + 8, K2
    c.cut(a0 + 3, K1 + 1, b0 + 3, a1 - 3, M1 - 1, b1 - 3); c.cut(a0 + 3, M1 + 1, b0 + 3, a1 - 3, K2 - 1, b1 - 3)
    c.fill(a0 + 3, K1, b0 + 3, a1 - 3, K1, b1 - 3, c.plank); c.fill(a0 + 3, M1, b0 + 3, a1 - 3, M1, b1 - 3, c.plank)
    for y in (K1 + 3, M1 + 3):
        for k in (6, 15):
            for q in range(3):
                for yy in range(y, y + 3):
                    for x, z in ((a0 + k, b0 + q), (a0 + k, b1 - q), (a0 + q, b0 + min(k, 13)), (a1 - q, b0 + min(k, 13))):
                        c.b.pop((x, yy, z), None) if q != 1 else c.set(x, yy, z, 'iron_bars')
    for y in (M1, K2):
        for x in (67, 76):
            for z in (48, 55):
                c.hang(x, y, z, 2)
    for x, z in ((66, 58), (69, 58), (74, 58), (77, 58)):
        c.bed(x, K1 + 1, z - 1, 'black', 'south')
    c.chest(79, K1 + 1, 46, 'west', 'fort_armory'); c.set(79, K1 + 1, 48, 'barrel[facing=up]')
    for x in (66, 68, 74, 76):
        c.set(x, M1 + 1, 45, 'smithing_table' if x == 66 else 'fletching_table' if x == 68 else 'anvil[facing=east]' if x == 74 else 'grindstone[face=floor,facing=south]')
    c.chest(64, M1 + 1, 52, 'east', 'raider_vault')
    c.round_tower(71, 51, 6, K3 + 2, 1.9, None, floors=60, base=K2)
    for a in range(4):
        dx, dz = ((1, 0), (-1, 0), (0, 1), (0, -1))[a]
        for q in range(4, 8):
            for y in (K2 + 4, K2 + 5):
                c.b.pop((71 + dx * q, y, 51 + dz * q), None)
    c.hang(71, K3 + 2, 51, 3)
    c.cut(71, K2 + 1, 56, 72, K2 + 3, 58)
    for y in range(S, G + 15):                       # the way up, stage by stage
        c.set(59, y, 61, 'ladder[facing=north]')
    for y in range(F, K1 + 1):
        c.set(64, y, z0 + 18, 'ladder[facing=south]') if True else None
    c.cut(64, F, z0 + 19, 64, F + 1, z0 + 19)
    for y in range(K1 + 1, K2 + 1):
        c.set(64, y, 45, 'ladder[facing=south]')
    # (the ladder in the war room comes up through the captains' floor)
    c.cut(64, K1 + 1, z0 + 18, 64, K1 + 2, z0 + 18)
    c.set(64, K2 + 1, 45, 'dark_oak_trapdoor[facing=north,half=bottom,open=false]')
    gun(c, 65, K2 + 1, 58, 'hpj_11', 'south', P, 1); gun(c, 78, K2 + 1, 58, 'hpj_11', 'south', P, 1)
    # hidden things: the wall that turns left of the throne, to the tower behind it; under the captains' carpet; fire before the treasure
    secret(c, 60, S, 40, 'east', 'north')
    c.cut(58, S, 39, 59, S + 1, 39); c.cut(57, S, 38, 58, S + 1, 39)
    c.chest(55, S, 38, 'east', 'fort_hidden'); c.chest(56, S, 40, 'north', 'fort_armory')
    c.chest(70, K1, 50, 'north', 'fort_hidden'); c.set(70, K1 + 1, 50, 'red_carpet'); c.set(71, K1 + 1, 50, 'red_carpet'); c.set(72, K1 + 1, 50, 'red_carpet'); c.set(71, K1 + 1, 51, 'red_carpet')
    flamer(c, 71, F - 1, z0 + 6)
    # ---------------------------------------------------------------- the outer ward
    # the prison: a low dark house with cells
    hall(c, 28, 34, 38, 62, 1, 'z', [(38, 47, 'east')], None, light=5)
    for z in range(36, 62, 4):
        if 46 <= z <= 49:
            continue
        for x in range(29, 33):
            c.set(x, S, z, c.trim) if False else c.fill(x, S, z, x, S + 3, z, 'polished_blackstone_bricks')
        c.fill(33, S, z + 1, 33, S + 3, z + 3, 'iron_bars') if z + 3 < 62 else None
        c.set(33, S, z, 'polished_blackstone_bricks'); c.fill(33, S, z, 33, S + 3, z, 'polished_blackstone_bricks')
        c.put(29, S, z + 1, 'cobweb'); c.put(30, S, z + 2, c.r.choice(['hay_block[axis=x]', 'cauldron', 'barrel[facing=up]']))
    c.chest(36, S, 36, 'south', 'raider_vault')
    trap(c, 'nest', 27, 65)                          # the pit where they throw them
    c.chest(30, 4, 68, 'south', 'fort_hidden')
    # and the way out the prisoners dug: from the ditch of spikes, under the wall, up into the guardroom
    c.box(14, 11, 46, 31, 16, 50)
    c.cut(14, 13, 48, 30, 14, 48); c.cut(22, 13, 47, 25, 15, 49)
    c.set(14, 13, 48, 'cobweb'); c.set(14, 14, 48, 'cobweb'); c.set(18, 13, 48, 'cobweb'); c.set(27, 13, 48, 'wall_torch[facing=west]') if False else None
    c.chest(23, 13, 47, 'south', 'fort_hidden'); c.set(25, 13, 49, 'candle[candles=2,lit=true]'); c.set(22, 13, 49, 'campfire[lit=false]'); c.set(24, 15, 48, 'lantern[hanging=true]')
    for y in range(13, G + 1):
        c.set(30, y, 48, 'ladder[facing=west]')
    c.set(30, S, 48, 'dark_oak_trapdoor[facing=east,half=bottom,open=false]')
    for x, z in ((27, 64), (39, 64), (27, 78), (39, 78)):
        for y in range(S, S + 4):
            c.set(x, y, z, 'dark_oak_fence')
        c.set(x, S + 4, z, 'soul_lantern[hanging=false]')
    crane(c, 37, 80, 'north')
    # barracks: two houses of two storeys
    hall(c, 105, 32, 115, 60, 2, 'z', [(105, 40, 'west'), (105, 52, 'west')], None, chimney=(113, 45))
    hall(c, 104, 92, 115, 113, 2, 'z', [(104, 101, 'west')], None, chimney=(113, 104))
    n = 0
    for bx, bz0, bz1 in ((106, 36, 58), (105, 96, 111)):
        for y in (S, G + 6):
            for z in range(bz0, bz1, 4):
                for x in (bx + 1, bx + 4, bx + 7):
                    if n < 40 and not c.get(x, y, z) and not c.get(x, y, z - 1):
                        c.bed(x, y, z, 'gray', 'north'); n += 1
    c.chest(114, S, 34, 'west', 'fort_armory'); c.chest(114, S, 94, 'west', 'raider_vault') if False else None
    # the beasts' pens
    for z in (66, 72, 78, 84):
        c.fill(105, S, z, 116, S + 2, z, 'polished_blackstone_brick_wall[up=true]')
    for z0_, z1_ in ((67, 71), (73, 77), (79, 83)):
        c.fill(105, S, z0_, 105, S + 2, z1_, 'dark_oak_fence')
        for z in range(z0_ - 1, z1_ + 2):
            c.set(105, S + 3, z, 'dark_oak_log[axis=z]')
        c.cut(105, S, z0_ + 1, 105, S + 2, z1_ - 1)
        c.fill(105, S + 4, z0_ + 1, 105, S + 5, z1_ - 1, 'iron_bars')
        for x in range(106, 117):
            for z in range(z0_, z1_ + 1):
                c.set(x, G, z, c.r.choice(['mud', 'coarse_dirt', 'podzol']))
        c.set(114, S, z0_, 'hay_block[axis=x]'); c.set(115, S, z0_, 'hay_block[axis=x]'); c.set(107, S, z1_, 'water_cauldron[level=3]')
        c.set(112, S, z1_, 'hay_block[axis=y]')
    # the forge, open, with its lava
    hall(c, 28, 96, 40, 112, 1, 'z', [], None, light=5, chimney=(29, 104))
    c.cut(40, S, 98, 40, S + 3, 102); c.cut(40, S, 106, 40, S + 3, 110)
    for x, z in ((33, 100), (33, 108)):
        for a in range(3):
            for b in range(2):
                c.set(x + a, G - 1, z + b, 'blackstone'); c.set(x + a, G, z + b, 'magma_block')
        c.set(x + 1, S, z, 'lava_cauldron'); c.set(x + 3, S, z, 'anvil[facing=north]'); c.set(x - 1, S, z, 'blast_furnace[facing=east]')
    c.chest(29, S, 98, 'east', 'raider_vault'); c.set(29, S, 110, 'smithing_table')
    # the engines and their shot, the powder under a roof
    trebuchet(c, 47, 104, 'south'); trebuchet(c, 55, 104, 'south'); trebuchet(c, 90, 104, 'south'); trebuchet(c, 97, 104, 'south')
    balls(c, 50, 111, 'polished_blackstone'); balls(c, 93, 111, 'polished_blackstone')
    for x, z in ((80, 97), (84, 97), (80, 100), (84, 100)):
        c.fill(x, S, z, x, S + 3, z, 'dark_oak_log[axis=y]')
    c.fill(79, S + 4, 96, 85, S + 4, 101, 'deepslate_tile_slab[type=bottom]')
    c.fill(81, S, 98, 83, S, 99, 'barrel[facing=up]'); c.fill(82, S + 1, 98, 83, S + 1, 99, 'barrel[facing=up]')
    # hanging cages along the road
    for x, z, w in ((62, 98, 'east'), (62, 108, 'east')):
        crane(c, x - 3, z, w)
        for y in (S + 2, S + 3, S + 4):
            c.set(x + 1, y, z, 'iron_bars')
        c.set(x + 1, S + 1, z, 'iron_trapdoor[facing=north,half=top,open=false]') if False else None
    for x, z in ((66, 95), (77, 95), (66, 104), (77, 104), (66, 111), (77, 111), (42, 93), (101, 93), (50, 80), (93, 80), (50, 40), (93, 40), (60, 70), (83, 70), (60, 80), (83, 80)):
        if not c.get(x, S, z) and not c.get(x, S + 1, z):
            brazier(c, x, z)
    # the old fortress' machines: pits beside the ways, the dripstones in two towers, mines
    trap(c, 'spikes', 44, 92); trap(c, 'spikes', 92, 92); trap(c, 'spikes', 52, 74); trap(c, 'spikes', 85, 74)
    for cx, cz in ((25, 118), (118, 25)):
        c.cut(cx - 4, S, cz - 4, cx + 4, G + 15, cz + 4)
        for x, z in ((cx - 5, cz), (cx + 5, cz)):
            c.torch(x, S + 2, z, 'east' if x < cx else 'west')
        trap(c, 'dropper', cx - 3, cz - 3)
    for x, z in ((66, 98), (77, 98), (66, 78), (77, 78)):
        c.set(x, G - 1, z, 'tnt[unstable=false]'); c.set(x, S, z, 'stone_pressure_plate[powered=false]')
    # the sky's middle kept open and level
    finery(c, None, wall=('deepslate_bricks', dict()), base=('cobbled_deepslate', dict()), trim=('polished_blackstone', dict()))
    n = c.finish()
    # ---------------------------------------------------------------- the horde
    m = 0
    for k, ps in {
        'pillager': [(35 + 9 * i, T + 1, 119) for i in range(3)] + [(90 + 9 * i, T + 1, 119) for i in range(3)] + [(37 + 8 * i, T + 1, 24) for i in range(4)] + [(81 + 9 * i, T + 1, 24) for i in range(4)]
                    + [(24, T + 1, z) for z in (40, 54, 90, 104)] + [(119, T + 1, z) for z in (40, 54, 90, 104)] + [(70, G + 13, 118), (73, G + 13, 118), (68, S, 110), (75, S, 110), (64, S, 93), (79, S, 93)]
                    + [(108, S, 47), (109, S, 53), (108, S, 98), (109, S, 106), (52, S, 96), (87, S, 107), (66, S, 72), (77, S, 72), (71, K2 + 1, 52), (69, M1 + 1, 50), (74, M1 + 1, 50), (45, S, 100)],
        'vindicator': [(70, S, 100), (73, S, 100), (68, S, 80), (75, S, 80), (62, S, 76), (81, S, 76), (66, S, 52), (77, S, 52), (66, S, 58), (77, S, 58), (36, S, 42), (36, S, 56), (36, S, 104), (38, S, 100),
                       (110, S, 100), (110, S, 38), (70, K1 + 1, 52), (73, K1 + 1, 52), (66, F, z0 + 19), (77, F, z0 + 19)],
        'evoker': [(71, S + 1, z0 + 6), (63, F, z0 + 13), (61, F, z0 + 12), (72, F, z0 + 19)], 'witch': [(81, F, z0 + 6), (82, F, z0 + 10), (79, F, z0 + 8), (58, S, 95)],
        'illusioner': [(70, M1 + 1, 54), (73, M1 + 1, 54)], 'ravager': [(110, S, 69), (110, S, 75), (110, S, 81)]}.items():
        for x, y, z in ps:
            b = len(c.ents)
            up = k == 'pillager' and y > G + 9     # the walls' own: every other one a machine gun, a launcher or a rifle
            c.who(x, y, z, k, {'NeoForgeData': {'OrorFortArm': ('machine', 'rocket', 'rifle')[m // 2 % 3]}} if up and m % 2 == 0 else None); m += len(c.ents) - b
    c.ents.append(((34.5, 4.0, 72.5), (34, 4, 72), {'id': 'minecraft:warden', 'PersistenceRequired': Byte(1), 'Tags': L(8, ['royal_nest_warden']),
                   'Brain': {'memories': {'minecraft:dig_cooldown': {'value': {}, 'ttl': __import__('structgen').Long(2000000000)}}}}))
    cloud(c, 33.5, 4, 71.5, 6); cloud(c, 71.5, S, 78.5, 4); cloud(c, 71.5, F, z0 + 11.5, 4)
    print(c.name, 'columns', n, 'garrison', m, 'guns', c.guns, 'chests', sum('LootTable' in (q or {}) for _, q in c.b.values()), 'people', len(c.ents), 'beds', sum('part=foot' in s for s, _ in c.b.values()))
    return c


def stack(c, n):
    """(r115, "宝箱は無くさないで") n barrels more, each on one that is there: what the towers moved apart cost in the rooms beside them."""
    free = lambda p: (c.b.get(p) or ('air',))[0] in ('air', None); k = 0
    for (x, y, z), (s, q) in sorted(c.b.items(), key=lambda e: (e[0][0] * 7 + e[0][2] * 13) % 101):
        if k >= n: break
        if (s or '').startswith('barrel') and all(free((x, y + v, z)) for v in (1, 2)) and not any('ladder' in ((c.b.get((x + a, y + v, z + b)) or ('',))[0] or '') for a in (-1, 0, 1) for b in (-1, 0, 1) for v in (0, 1)): c.b[(x, y + 1, z)] = (s, q); k += 1
    return k


if __name__ == '__main__':
    out = sys.argv[1]
    for make in (villager,) if len(sys.argv) > 2 and sys.argv[2] == 'v' else (villager, illager):
        c = make()
        if make is villager: print('barrels more', stack(c, 5))
        # structgen's canvas has no word for doubles' lists of nothing: its own writer
        print(c.save(os.path.join(out, 'data', NS, 'structure', 'royal033', c.name + '.nbt')))
