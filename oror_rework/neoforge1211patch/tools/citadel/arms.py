"""python3 arms.py <template dir> <the capital as it was before> : (r114) the user: "都市であると同時に戦略拠点兼防衛拠点だからだいぶ軍隊の砲台やら兵器やらあるよ 対空対地両方ね", "宝箱は無くさないで".
On the roofs of the sixteen bastions of the two white walls a great gun against what comes on the ground and a close-in gun against what flies, launchers on the town's wall between them, each with its
depot (and the close-in guns with their power plant); every gun that has lost its depot has one again. And no chest fewer than before, ring by ring: the ward's wall had 259 of them and its goods had been put
into 88 - they lie in as many as they did, in the towers, guardrooms and casemates. Run after openways.py."""
import collections, copy, json, os, random, sys, time
os.environ.setdefault('R', '656')
import numpy as np
import castle, chests, military
from anvil import Typed, val
from openways import Ways, at, face, R, Y0

YAW = {'north': 180.0, 'east': -90.0, 'south': 0.0, 'west': 90.0}
GREAT = ('mk_42', 'mle_1934', 'bl_132')
OUT = ('torch', 'lantern', 'chest', 'barrel', 'ladder', 'door', 'bed', 'station', 'hopper')
SOLDIER = [('minecraft:arrow', 16, 48), ('minecraft:bread', 6, 16), ('minecraft:cooked_beef', 4, 12), ('minecraft:iron_ingot', 3, 10), ('minecraft:gunpowder', 6, 18), ('minecraft:gold_ingot', 1, 5), ('minecraft:emerald', 2, 7),
           ('minecraft:torch', 12, 32), ('minecraft:cooked_porkchop', 3, 9), ('minecraft:coal', 6, 20), ('minecraft:spectral_arrow', 4, 12), ('minecraft:golden_carrot', 2, 6), ('minecraft:leather', 2, 8)]
HOUSE = [('minecraft:bread', 3, 10), ('minecraft:apple', 2, 8), ('minecraft:wheat', 6, 20), ('minecraft:emerald', 1, 4), ('minecraft:string', 2, 9), ('minecraft:paper', 3, 12), ('minecraft:cooked_chicken', 2, 7), ('minecraft:candle', 1, 4),
         ('minecraft:white_wool', 2, 9), ('minecraft:book', 1, 4), ('minecraft:honey_bottle', 1, 3), ('minecraft:iron_nugget', 5, 18)]
RARE = [('minecraft:golden_apple', 1, 1), ('minecraft:diamond', 1, 2), ('minecraft:experience_bottle', 2, 6), ('minecraft:ender_pearl', 1, 3)]


def stack(i, n):
    return {'id': i, 'count': Typed(3, n)}


def slots(items):
    return [dict(i, Slot=Typed(1, n)) for n, i in enumerate(items)]


class Arms(Ways):
    def __init__(self, folder):
        super().__init__(folder)
        self.gp = os.path.join(folder, 'garrison.json')
        self.G = json.load(open(self.gp))
        self.rnd = random.Random(114)

    def clear(self, x, y, z, r, h=3):
        """Room for a gun: an even floor, nothing on it."""
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                a, b, c = x + i + R, y - Y0, z + j + R
                if self.V[a, b - 1, c] not in (1, .5) or self.V[a, b:b + h, c].any() or any(k in self.name(x + i, y + v, z + j) for v in range(h) for k in OUT):
                    return False
        return True

    def spot(self, x, y, z, h, lo, hi, keep=()):
        """The nearest floor to a gun for its depot (h 1) or its power plant (h 3)."""
        best = None
        for dy in (0, 1, -1):
            for i in range(-hi, hi + 1):
                for j in range(-hi, hi + 1):
                    p = x + i, y + dy, z + j
                    if max(abs(i), abs(j)) < lo or any(abs(p[0] - q[0]) <= 1 and abs(p[2] - q[2]) <= 1 and abs(p[1] - q[1]) < 3 for q in keep):
                        continue
                    a, b, c = p[0] + R, p[1] - Y0, p[2] + R
                    if self.V[a, b - 1, c] != 1 or self.V[a, b:b + h + 1, c].any() or any(k in self.name(p[0], p[1] + v, p[2]) for v in range(h) for k in OUT):
                        continue
                    if any(max(abs(e['x'] - p[0]), abs(e['z'] - p[2])) < 3 and abs(e['y'] - p[1]) < 3 for e in self.guns):
                        continue
                    wall = sum(self.V[a + u, b, c + v] == 1 for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    d = i * i + j * j + 6 * abs(dy) - 6 * min(wall, 2)
                    if best is None or d < best[0]:
                        best = d, p
        return best and best[1]

    def box(self, x, y, z, items, name=None, f='north'):
        self.put(x, y, z, 'chest[facing=%s,type=single,waterlogged=false]' % f)
        be = {'id': 'minecraft:chest', 'Items': slots(items), 'keepPacked': Typed(1, 0)}
        if name:
            be['CustomName'] = '{"text":"%s"}' % name
        self.t.set_be(x, y, z, be)
        self.V[x + R, y - Y0, z + R] = 1

    def supply(self, e, depots, plants):
        """What the gun loads from, and what it runs on."""
        p = (e['x'], e['y'], e['z'])
        near = lambda L, r: any((p[0] - a) ** 2 + (p[1] - b) ** 2 + (p[2] - c) ** 2 <= r * r for a, b, c in L)
        if not near(depots, 9):
            q = self.spot(*p, 1, 3, 6) or self.spot(*p, 1, 2, 8)
            if q:
                its = [stack('superbwarfare:' + n, c) for n, c in military.LOAD[e['vehicle']] for _ in (0, 1)][:27]
                self.box(*q, its, '王国軍の弾薬庫')
                depots.append(q)
                self.done['depots'] += 1
            else:
                print('no place for the depot of', e)
        if e['vehicle'] in military.POWERED and not near(plants, 8):
            q = self.spot(*p, 3, 3, 6, keep=depots[-1:])
            if q:
                x, y, z = q
                self.put(x, y, z, 'superbwarfare:charging_station[facing=north,show_range=false]')
                self.t.set_be(x, y, z, {'id': 'superbwarfare:charging_station', 'Energy': Typed(3, 2000000), 'FuelTick': Typed(3, 0), 'MaxFuelTick': Typed(3, 1600), 'ShowRange': Typed(1, 0),
                                        'Items': [dict(stack('minecraft:coal_block', 64), Slot=Typed(1, 0))], 'keepPacked': Typed(1, 0)})
                self.put(x, y + 1, z, 'hopper[enabled=true,facing=down]')
                self.t.set_be(x, y + 1, z, {'id': 'minecraft:hopper', 'TransferCooldown': Typed(3, 0), 'keepPacked': Typed(1, 0)})
                self.box(x, y + 2, z, [stack('minecraft:coal_block', 64) for _ in range(8)], '発電所の石炭庫')
                for v in range(3):
                    self.V[x + R, y + v - Y0, z + R] = 1
                plants.append(q)
                self.done['power plants'] += 1
            else:
                print('no place for the plant of', e)

    def arm(self):
        self.guns = [e for e in self.G['entries'] if e['role'] == 'TANK']
        depots, plants = [], []
        for (cx, cz) in self.t.index:
            for be in self.t.chunk(cx, cz).get('block_entities') or []:
                p = tuple(int(val(be[k])) for k in 'xyz')
                if '弾薬庫' in str(val(be.get('CustomName', ''))) + str(be.get('components', '')):
                    depots.append(p)
                if 'charging_station' in str(be['id']):
                    plants.append(p)
        new, n = [], 0

        def post(x, y, z, k, kind):
            e = {'role': 'TANK', 'x': x, 'y': y, 'z': z, 'yaw': YAW[face(k, 'out')], 'post': 'bastion' if kind != 'tow' else 'launcher', 'vehicle': kind, 'seats': 1, 'still': True}
            self.guns.append(e)
            new.append(e)
            self.done[kind] += 1
        for axis in (115, 303):
            for k in range(4):
                for s in (-1, 1):
                    for v, kind in ((axis + 5, GREAT[n % 3]), (axis - 6, 'hpj_11')):
                        x, z = at(k, s * 30, v)
                        if self.clear(x, 79, z, 2):
                            post(x, 79, z, k, kind)
                        else:
                            print('no room on the bastion', (x, 79, z), kind)
                    n += 1
                    if axis == 303:                                                     # a launcher half-way along
                        for u in sorted(range(120, 230), key=lambda u: abs(u - 172)):
                            x, z = at(k, s * u, axis + 2)
                            if self.clear(x, 79, z, 1) and self.reached(x, 79, z):
                                post(x, 79, z, k, 'tow')
                                break
                        else:
                            print('no room for a launcher', k, s)
        for e in self.guns:
            if e.get('still'):
                self.supply(e, depots, plants)
        self.G['entries'] += new
        json.dump(self.G, open(self.gp, 'w'), indent=0)

    # ------------------------------------------------------------------------------------------------- the chests
    def shelf(self, lo, hi, n, near=None):
        """n places for a chest indoors, against a wall, with room to pass before it."""
        V, seen, g = self.V, self.seen, self.g
        air = np.array([b in ('air', 'light') for b in self.base])
        X, Y, Z = np.nonzero(seen)
        m = np.maximum(abs(X - R), abs(Z - R))
        ok = (m >= lo) & (m < hi) & (Y > 2) & (Y < V.shape[1] - 12)
        P = np.stack([X, Y, Z], 1)[ok]
        self.rnd.shuffle(P_ := [tuple(int(v) for v in p) for p in P])
        got = []
        for x, y, z in P_:
            if len(got) >= n:
                break
            if not air[g[x, y, z]] or V[x, y, z] > 0 or V[x, y - 1, z] != 1 or V[x, y + 1, z] > 0 or not (V[x, y + 2:y + 11, z] > 0).any():
                continue
            if any(abs(a - x) + abs(b - y) + abs(c - z) < 3 for a, b, c, _ in got[-400:]):
                continue
            for d, (dx, dz) in (('north', (0, -1)), ('east', (1, 0)), ('south', (0, 1)), ('west', (-1, 0))):
                if V[x - dx, y, z - dz] != 1:
                    continue
                front = [(x + dx + dz * q, z + dz + dx * q) for q in (-1, 0, 1)] + [(x + 2 * dx, z + 2 * dz)]
                if not all(seen[a, y, c] and V[a, y, c] == 0 and V[a, y + 1, c] == 0 for a, c in front):
                    continue
                around = [self.base[g[x + i, y + v, z + j]] for i in (-1, 0, 1) for j in (-1, 0, 1) for v in (0, 1)]
                if any(k in b for b in around for k in ('door', 'ladder', 'torch', 'gate', 'rail')) or any(max(abs(e['x'] + R - x), abs(e['z'] + R - z)) < 3 and abs(e['y'] - Y0 - y) < 3 for e in self.G['entries']):
                    continue
                got.append((x, y, z, d))
                break
        return [(x - R, y + Y0, z - R, d) for x, y, z, d in got]

    def goods(self, of, n):
        its = [stack(i, self.rnd.randint(a, b)) for i, a, b in self.rnd.sample(of, min(n, len(of)))]
        if self.rnd.random() < .22:
            i, a, b = self.rnd.choice(RARE)
            its.append(stack(i, self.rnd.randint(a, b)))
        return its

    def refill(self, was):
        """As many chests as there were, ring by ring, and more stacks; what is there of goods stays there."""
        self.look()
        rings = dict((w, (a, b)) for a, b, w in ((0, 100, 'castle'), (100, 131, 'ward wall'), (131, 285, 'town'), (285, 322, 'town wall')))
        now = chests.count(self.t)[0]
        for ring, (lo, hi) in rings.items():
            old = sum(v for (r, k), v in was.items() if r == ring and k != 'gun feed')
            have = sum(v for (r, k), v in now.items() if r == ring and k != 'gun feed')
            more = max(0, old - have) + (24 if ring == 'ward wall' else 0)
            here = [(x, y, z, be) for x, y, z, be in self.t.block_entities_in(-hi, hi, 62, 159, -hi, hi) if lo <= max(abs(x), abs(z)) < hi and str(val(be['id'])).endswith(('chest', 'barrel'))
                    and not (self.t.get(x, y - 1, z) or '').startswith('minecraft:hopper') and 'CustomName' not in be]
            spots = self.shelf(lo, hi, more) if more else []
            if len(spots) < more:
                print(ring, 'only', len(spots), 'places for', more)
            for x, y, z, d in spots:
                self.put(x, y, z, 'chest[facing=%s,type=single,waterlogged=false]' % d)
                self.V[x + R, y - Y0, z + R] = 1
            if ring == 'ward wall':                                                    # the goods of the wall's old chests, which had been laid together: over all of them again
                stock = []
                for x, y, z, be in here:
                    for i in be.get('Items') or []:
                        if val(i['count']) > 0:
                            stock.append({k: v for k, v in i.items() if k != 'Slot'})
                boxes = [(x, y, z) for x, y, z, _ in here] + [s[:3] for s in spots]
                want = collections.Counter()
                for i in stock:
                    want[i['id']] += val(i['count'])
                while len(stock) < 1180:                                               # (and in as many stacks)
                    i = max(range(len(stock)), key=lambda q: val(stock[q]['count']))
                    c = val(stock[i]['count'])
                    if c < 2:
                        break
                    b = copy.deepcopy(stock[i])
                    stock[i]['count'], b['count'] = Typed(3, c - c // 2), Typed(3, c // 2)
                    stock.append(b)
                stock.sort(key=lambda i: (castle.theme(i['id']), i['id']))
                per = len(stock) / len(boxes)
                got = collections.Counter()
                for n, p in enumerate(boxes):
                    its = stock[int(n * per):int((n + 1) * per)] if n < len(boxes) - 1 else stock[int(n * per):]
                    assert len(its) <= 27
                    for i in its:
                        got[i['id']] += val(i['count'])
                    self.t.set_be(*p, {'id': self.t.get(*p).split('[')[0], 'Items': slots(its), 'keepPacked': Typed(1, 0)})
                assert got == want
                print(ring, 'chests', len(boxes), 'stacks', len(stock))
            else:
                of = SOLDIER if ring == 'town wall' else HOUSE
                bare = [(x, y, z) for x, y, z, be in here if not len(be.get('Items') or [])] if ring == 'town wall' else []
                for p in bare + [s[:3] for s in spots]:
                    self.t.set_be(*p, {'id': self.t.get(*p).split('[')[0], 'Items': slots(self.goods(of, self.rnd.randint(3, 6))), 'keepPacked': Typed(1, 0)})
                print(ring, 'new chests', len(spots), 'filled', len(bare) + len(spots))
            self.done['chests'] += len(spots)


if __name__ == '__main__':
    T = time.time()
    w = Arms(sys.argv[1])
    w.look()
    w.arm()
    w.refill(chests.count(sys.argv[2])[0])
    w.t.save(sys.argv[1])
    print(json.dumps(w.done), round(time.time() - T, 1), 's')
