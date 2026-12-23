"""trials.py: what lies between the front of a god's holy ground and its gate (r113; the user: "たどり着くまでの試練が欲しい").

Two halls in the terrace, west and east of the stair, each with a trial; done, each opens its way to the chamber behind,
whose hatch opens when both are done; down a winding stair to the great hall, the third trial, its guardian; then the gate
at the head of the great stair opens, and a short way up to its foot. The marks (command blocks, never powered) are read
by worldgen/DungeonGates.java."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools', 'mc'))
import shrine as Q  # noqa: E402
import statue  # noqa: E402
from kingdomgen import arms, foe, suit  # noqa: E402
from shrine import AIR, AZ, C, G, P, S, Z1, fbm, lantern, slab, stair, tone  # noqa: E402
from structgen import Byte, Double, Float, Int, IntArray, L, item  # noqa: E402

D0 = 14                                                             # the great hall's floor
DARK_ORDER = ('gold_block', 'lapis_block', 'emerald_block', 'redstone_block', 'quartz_block')
PLACES = ('Levers', 'Door', 'Doors', 'Room', 'Spots', 'Strips', 'Start', 'End', 'Fires', 'Marks', 'Lamps', 'Crumble')


def mark(g, x, y, z, **k):
    d = {}
    for n, v in k.items():
        if n in PLACES:
            v = IntArray([int(q) - (x, y, z)[i % 3] for i, q in enumerate(v)])
        elif isinstance(v, bool):
            v = Byte(int(v))
        elif isinstance(v, int):
            v = Int(v)
        d[n] = v
    g.set(x, y, z, 'command_block[conditional=false,facing=north]', {'id': 'minecraft:command_block', 'Command': '', 'auto': Byte(0), 'powered': Byte(0), 'NeoForgeData': {'OrorGate': d}})
    g.marks.append((x, y, z))
    return x, y, z


class Hall:
    """A hall of the terrace: u across (0 at the outer wall, 15 at the inner), w along from its door in the south, h up."""

    def __init__(self, g, V, east):
        self.g, self.V, self.east = g, V, east
        self.r = g.rng

    def at(self, u, h, w):
        return (65 - u if self.east else 13 + u), G + h, 53 - w

    def put(self, u, h, w, st, be=None):
        self.g.set(*self.at(u, h, w), st, be)

    def way(self, f):
        return {'on': 'north', 'back': 'south', 'in': 'west' if self.east else 'east', 'out': 'east' if self.east else 'west'}[f]

    def cut(self, u0, h0, w0, u1, h1, w1):
        self.g.cut(*self.at(u0, h0, w0), *self.at(u1, h1, w1))

    def box(self, u0, h0, w0, u1, h1, w1):
        return [*self.at(u0, h0, w0), *self.at(u1, h1, w1)]

    def tone(self, u, h, w, t):
        return tone(self.g, self.V['T'], *self.at(u, h, w), t)

    def shell(self):
        T, T3, g = self.V['T'], self.V['T3'], self.g
        self.cut(0, 1, 0, 15, 12, 39)
        for w in range(-1, 41):
            for u in range(-1, 17):
                for h in range(0, 14):
                    side = u in (-1, 16) or w in (-1, 40)
                    if h in (0, 13) or side:
                        self.put(u, h, w, T['t'] if h == 0 and (u in (0, 15) or w % 6 == 3) else self.tone(u, h, w, .3 + h / 20) if h else self.tone(u, h, w, .55))
        for w in range(3, 40, 6):                                     # piers and the ribs they carry
            for s, q in ((0, 1), (15, 14)):
                for h in range(1, 11):
                    self.put(s, h, w, T['pil'])
                for h, o in ((9, 0), (10, 1), (11, 2)):
                    for e in range(o + 1):
                        self.put(s + (e + 1 if s == 0 else -e - 1), h + 1, w, T['t'])
            for u in range(3, 13):
                self.put(u, 12, w, T['t'])
            for u in (4, 11):
                self.put(u, 11, w, S('chain', axis='y', waterlogged='false')); self.put(u, 10, w, lantern('soul_lantern' if self.V.get('fire') == 'soul' else 'lantern', True))
        for w in range(6, 40, 6):                                     # blind arches between them, a band of the god's stone
            for u in (-1, 16):
                for h in range(2, 8):
                    for e in (-1, 0, 1):
                        self.put(u, h, w + e, T['deep'] if h < 7 or e == 0 else self.tone(u, h, w + e, .6))
                self.put(u, 4, w, T3['t'])
        # the way in from the front, framed; the way on to the chamber behind
        g = self.g
        x, _, z = self.at(7, 0, 0)
        zz = 54
        while zz < 58 or any(g.solid(x + a, G + b, zz) for a in (-1, 0, 1) for b in (1, 2, 3)):
            for dx in (-2, -1, 0, 1, 2):
                for h in range(0, 6):
                    if abs(dx) == 2 or h in (0, 5):
                        g.set(x + dx, G + h, zz, T['t'])
                    else:
                        g.set(x + dx, G + h, zz, AIR)
            zz += 1
            if zz > 72:
                break
        for dx in (-3, 3):
            for h in range(1, 7):
                g.set(x + dx, G + h, zz - 1, T['pil'] if h < 6 else T3['t'])
            g.set(x + dx, G + 3, zz, S('soul_wall_torch' if self.V.get('fire') == 'soul' else 'wall_torch', facing='south'))
        for dx in range(-3, 4):
            g.set(x + dx, G + 6, zz - 1, T3['t'] if dx % 2 == 0 else T['t'])
        self.front = (x, zz)
        self.cut(16, 1, 33, 19, 4, 35)
        for u in range(16, 19):
            for w in range(32, 37):
                for h in (0, 5):
                    self.put(u, h, w, T['t'])
            for h in range(1, 5):
                self.put(u, h, 32, T['t']); self.put(u, h, 36, T['t'])
        self.door = self.box(17, 1, 33, 17, 4, 35)
        for w in (33, 34, 35):
            for h in range(1, 5):
                self.put(17, h, w, self.V['seal'] if (w + h) % 2 else self.V['seal2'])

    def pit(self, w0, w1, deep, floor='water[level=0]'):
        T = self.V['T']
        for u in range(-1, 17):
            for w in range(w0 - 1, w1 + 2):
                for h in range(-deep - 1, 1):
                    e = u in (-1, 16) or w in (w0 - 1, w1 + 1)
                    if e or h == -deep - 1:
                        if h < 0: self.put(u, h, w, self.tone(u, h, w, .15 + (h + deep) / deep * .3))
                    else:
                        self.put(u, h, w, floor if h <= -deep + 1 else AIR)


# ------------------------------------------------------------------------------------------------ the trials of the halls
EL = {  # what a hall of traps throws: floor of its strips, what the wall mouths are, its name
    'flame': ('magma_block', 'nether_bricks', '炎'), 'frost': ('packed_ice', 'blue_ice', '氷嵐'), 'thunder': ('waxed_copper_grate', 'waxed_chiseled_copper', '雷'), 'blade': ('iron_block', 'smithing_table', '刃'),
    'poison': ('slime_block' and 'moss_block', 'mossy_cobblestone', '毒霧'), 'light': ('ochre_froglight[axis=y]', 'gold_block', '光柱'), 'void': ('crying_obsidian', 'obsidian', '虚無'), 'water': ('prismarine_bricks', 'dark_prismarine', '水流'),
    'sound': ('sculk', 'sculk_catalyst[bloom=false]', '響き'), 'steam': ('waxed_exposed_copper_grate', 'waxed_cut_copper', '蒸気'), 'curse': ('soul_soil', 'polished_blackstone', '呪い'), 'petal': ('cherry_planks', 'pink_glazed_terracotta[facing=north]', '花吹雪'),
}


def flames(H, n, el):
    fl, mouth, name = EL[el]
    strips = []
    for i, w in enumerate((6, 11, 16, 21, 26)):
        for u in range(16):
            for k in range(3):
                H.put(u, 0, w + k, fl if (u + k) % 2 else H.V['T']['deep'])
        for k in range(3):
            for u in (-1, 16):
                for h in (1, 2, 3):
                    H.put(u, h, w + k, mouth)
        strips += H.box(0, 1, w, 15, 4, w + 2)
    for i, w in enumerate((9, 14, 19, 24, 29)):                        # cover between, and what became of others
        for u in ((3, 11), (6, 13), (2, 9), (5, 12), (7,))[i]:
            H.put(u, 1, w, H.V['T']['wa']); H.put(u, 2, w, H.V['T']['wa'])
        if i % 2:
            H.put(1, 1, w + 1, 'skeleton_skull[powered=false,rotation=%d]' % (i * 3))
    return dict(Kind='hazard', Strips=strips, Period=90, On=32, Damage=6, Element=el, End=H.box(0, 0, 31, 15, 5, 39), Title='%sの回廊' % name, Hint='床が震えたら、次に吹き上がる。間を見て駆け抜けろ')


def leap(H, n, el):
    H.pit(5, 30, 8)
    r = H.r; u, h = 7, 0; crumble = []
    for i, w in enumerate(range(8, 30, 4)):
        u = min(13, max(1, u + r.choice((-4, -3, -2, 2, 3, 4)))); h = max(-1, min(2, h + r.choice((-1, 0, 1))))
        soft = i % 2 == 1
        for a in (0, 1):
            for b in (0, 1):
                H.put(u + a, h, w + b, H.V['T3']['t'] if soft else H.V['T']['t'])
                if not soft:
                    for y in range(-8, h):
                        if a == b == 0 or y > h - 3:
                            H.put(u + a, y, w + b, H.V['T']['pil'] if y < h - 2 else H.tone(u, y, w, .5))
        if soft:
            crumble += H.box(u, h, w, u + 1, h, w + 1)
        if i == 2:                                                     # a side stone for the bold: a chest
            q = u + 4 if u < 8 else u - 3
            H.put(q, h, w + 1, H.V['T']['t']); H.side = (q, h + 1, w + 1)
    for y in range(-7, 1):
        H.put(2, y, 5, S('ladder', facing=H.way('on'), waterlogged='false'))
    return dict(Kind='leap', Crumble=crumble, End=H.box(0, 0, 31, 15, 5, 39), Title='跳躍の深淵', Hint='色の違う足場は長くもたない。落ちても、入口の梯子で戻れる')


def order(H, n, el):
    five = list(DARK_ORDER); H.r.shuffle(five)
    bays = [(0, 6), (15, 12), (0, 18), (15, 24), (0, 24)]
    for k, (u, w) in enumerate(bays):                                  # the signs, one in a bay: as many candles as its turn
        q = 1 if u == 0 else 14
        for e in (-1, 0, 1):
            H.put(u, 1, w + e, H.V['T']['t'])
        for h in (3, 4, 5):
            for e in (-1, 0, 1):
                H.put(-1 if u == 0 else 16, h, w + e, five[k] if h == 4 and e == 0 else H.V['T']['t'])
        for e in range(k + 1):
            c = e % 3 - 1
            H.put(u, 2, w + c, 'candle[candles=%d,lit=true,waterlogged=false]' % (1 + (k + 1 > 3 and e >= 3) + 0) if False else 'candle[candles=%d,lit=true,waterlogged=false]' % len([z for z in range(k + 1) if z % 3 - 1 == c]))
    show = list(range(5)); H.r.shuffle(show); lev = {}
    for i, k in enumerate(show):
        u = 1 + i * 3 + (i > 2)
        for h in (1, 2):
            H.put(u, h, 29, H.V['T']['pil'])
        H.put(u, 3, 29, five[k]); H.put(u, 2, 28, S('lever', face='wall', facing=H.way('back'), powered='false'))
        lev[k] = H.at(u, 2, 28)
    for u, w in ((5, 9), (10, 9), (5, 16), (10, 16), (7, 21)):
        for h in range(1, 5):
            H.put(u, h, w, H.V['T']['pil'])
        H.put(u, 5, w, H.V['light'])
    return dict(Kind='order', Levers=[q for k in range(5) for q in lev[k]], Foe=el, Title='刻印の順序', Hint='壁の刻印に灯る蝋燭の数が、鍵の順番を語っている', Door=H.door)


def fires(H, n, el):
    out = []
    spots = [(2, 1, 8), (13, 1, 13), (2, 5, 17), (13, 6, 21), (7, 4, 25), (2, 1, 29)]
    for i, (u, h, w) in enumerate(spots):
        for y in range(1, h):
            for a in (0, 1):
                H.put(u, y, w, H.V['T']['pil'])
        if h > 1:                                                      # stones up to it
            for y in range(1, h):
                v = u + (3 if u < 7 else -3) * (1 if (h - y) % 2 else 0) + (2 if u < 7 else -2)
                H.put(v, y, w - (h - y) * 2 + 1, H.V['T']['t'])
                for q in range(1, y):
                    H.put(v, q, w - (h - y) * 2 + 1, H.V['T']['wa'])
        H.put(u, h, w, S('soul_campfire' if H.V.get('fire') == 'soul' else 'campfire', facing='north', lit='false', signal_fire='false', waterlogged='false'))
        out += H.at(u, h, w)
    H.put(13, 1, 2, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel', 'Items': L(10, [{'Slot': Byte(13), 'id': 'minecraft:flint_and_steel', 'count': Int(1)}, {'Slot': Byte(12), 'id': 'minecraft:flint_and_steel', 'count': Int(1)}])})
    H.put(13, 1, 3, 'torch')
    return dict(Kind='fires', Fires=out, Window=1100, Title='六つの篝火', Hint='篝火を六つ灯せ。長くは燃え続けない（火打ち石は入口の樽に）', Door=H.door)


def race(H, n, el):
    for i, w in enumerate((8, 12, 16, 20, 24, 28)):
        for u in range(16):
            if (1 <= u <= 3) if i % 2 else (12 <= u <= 14):
                continue
            for h in range(1, 5):
                H.put(u, h, w, H.V['T']['t'] if h == 4 else H.tone(u, h, w, .5))
        q = 7 if i % 2 else 8
        H.put(q, 1, w + 2, H.V['T']['wa']) if i < 5 else None
        H.put(q - 3, 1, w + 1, H.V['T']['sl'] + '[type=bottom,waterlogged=false]') if i < 5 else None
    for u in range(5, 11):
        H.put(u, 0, 4, H.V['T3']['t'])
    return dict(Kind='race', Start=H.box(0, 0, 4, 15, 4, 6), End=H.box(0, 0, 30, 15, 5, 39), Time=460, Title='砂時計の走路', Hint='金の線を越えた瞬間から砂が落ちる。落ちきる前に奥へ')


def maze(H, n, el):
    r = H.r; W_, L_ = 5, 8
    seen = {(2, 0)}; stack = [(2, 0)]; open_ = set(); depth = {(2, 0): 0}
    while stack:
        a, b = stack[-1]
        near = [(a + i, b + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= a + i < W_ and 0 <= b + j < L_ and (a + i, b + j) not in seen]
        if not near:
            stack.pop(); continue
        c = r.choice(near); seen.add(c); open_.add(((a, b), c)); depth[c] = depth[(a, b)] + 1; stack.append(c)
    link = lambda p, q: (p, q) in open_ or (q, p) in open_
    cu, cw = lambda a: 1 + a * 3, lambda b: 7 + b * 3                 # cells two by two, walls one
    for u in range(0, 16):
        for w in range(6, 31):
            a, b = (u - 1) // 3, (w - 7) // 3
            iu, iw = (u - 1) % 3 < 2 and 0 <= a < W_, (w - 7) % 3 < 2 and 0 <= b < L_
            ok = iu and iw or iu and not iw and link((a, (w - 9) // 3), (a, (w - 9) // 3 + 1)) or iw and not iu and link(((u - 3) // 3, b), ((u - 3) // 3 + 1, b))
            if iu and (w == 6 and a == 2 or w == 30 and a == 2):
                ok = True
            if not ok:
                for h in range(1, 6):
                    H.put(u, h, w, H.V['T']['t'] if h == 5 else H.tone(u, h, w, .2 + h / 9))
    ends = sorted((c for c in seen if sum(link(c, q) for q in seen) == 1 and c not in ((2, 0), (2, L_ - 1))), key=lambda c: -depth[c]) or [(0, 0)]
    a, b = ends[0]
    H.put(cu(a), 1, cw(b), H.V['T']['pil']); H.put(cu(a), 2, cw(b), S('lever', face='floor', facing='north', powered='false'))
    H.put(cu(a), 1, cw(b) + 1, H.V['light']) if False else None
    if len(ends) > 1:
        a2, b2 = ends[1]; H.side = (cu(a2), 1, cw(b2))
    if len(ends) > 2:
        a3, b3 = ends[2]; H.lair = (cu(a3), 1, cw(b3))
    for a4 in range(W_):
        for b4 in range(L_):
            if (a4 + b4) % 3 == 0:
                H.put(cu(a4) + 1, 6, cw(b4) + 1, AIR)
    return dict(Kind='seals', Levers=list(H.at(cu(a), 2, cw(b))), Door=H.door, Say='迷宮の奥の封印が解けた', Title='迷いの石室', Hint='行き止まりのどこかに、扉を開く鍵がある')


FOES = {
    'undead': (('zombie', 'skeleton'), ('husk', 'stray')), 'illager': (('vindicator', 'pillager'), ('vindicator', 'witch')), 'nether': (('zombified_piglin', 'magma_cube'), ('wither_skeleton', 'blaze')), 'spider': (('spider', 'cave_spider'), ('cave_spider', 'witch')),
    'sea': (('drowned', 'drowned'), ('drowned', 'guardian' and 'stray')), 'ice': (('stray', 'zombie'), ('stray', 'breeze')), 'end': (('endermite', 'enderman' and 'silverfish'), ('shulker', 'endermite')), 'wild': (('spider', 'bogged'), ('bogged', 'slime')), 'machine': (('silverfish', 'vindicator'), ('breeze', 'silverfish')), 'spirit': (('vex', 'skeleton'), ('vex', 'witch')),
}


def hunt(H, n, el):
    one, two = FOES[el]
    for u, w in ((4, 9), (11, 9), (4, 17), (11, 17), (4, 25), (11, 25)):
        for h in range(1, 7 if (u + w) % 3 else 4):
            H.put(u, h, w, H.V['T']['pil'])
    x, z = H.front
    sp = [q for u, w in ((3, 12), (12, 12), (3, 21), (12, 21), (7, 28)) for q in H.at(u, 1, w)]
    kit = lambda e: arms(item('iron_sword', 1, {'sharpness': 2}) if e not in ('skeleton', 'stray', 'bogged', 'pillager') else item('crossbow' if e == 'pillager' else 'bow', 1, {'power': 2} if e != 'pillager' else {'quick_charge': 2}), **suit('chainmail', 1)) if e in ('zombie', 'husk', 'skeleton', 'stray', 'bogged', 'vindicator', 'pillager', 'drowned', 'zombified_piglin', 'wither_skeleton') else None
    x0, _, _ = H.at(7, 0, 0)
    return dict(Kind='fight', Room=H.box(0, 1, 5, 15, 11, 39), Doors=[x0 - 1, G + 1, 54, x0 + 1, G + 4, 54] + H.door, Spots=sp, Begin='扉が閉ざされた。数の試練が始まる', Say='静けさが戻った。道が開いている',
                Waves=L(9, [L(10, [foe(one[0], 4, None, kit(one[0])), foe(one[1], 2, None, kit(one[1]))]), L(10, [foe(two[0], 4, None, kit(two[0])), foe(two[1], 2, None, kit(two[1]))]), L(10, [foe(one[0], 3, None, kit(one[0])), foe(two[0], 3, None, kit(two[0])), foe(two[1], 2, None, kit(two[1]))])]),
                Title='数の試練', Hint='三つの波を退けよ')


def hush(H, n, el):
    for u in range(16):
        for w in range(5, 31):
            if fbm(u / 3.0, n, w / 3.0, H.g.seed) > .52:
                H.put(u, 0, w, 'sculk')
    for i, (u, w) in enumerate(((3, 9), (10, 11), (6, 16), (12, 19), (3, 22), (9, 26))):   # those who sleep here
        for h in range(1, 4):
            H.put(u, h, w, H.V['T']['pil'] if h < 3 else 'carved_pumpkin[facing=south]' if i % 2 else 'skeleton_skull[powered=false,rotation=8]')
        H.put(u, 1, w + 1, 'candle[candles=2,lit=true,waterlogged=false]')
    return dict(Kind='hush', Room=H.box(0, 1, 5, 15, 8, 30), End=H.box(0, 0, 31, 15, 5, 39), Foe=el, Title='眠れる者の間', Hint='走るな、跳ぶな。音を立てれば目を覚ます（しゃがんで進め）')


KINDS = dict(flames=flames, leap=leap, order=order, fires=fires, race=race, maze=maze, hunt=hunt, hush=hush)


# ------------------------------------------------------------------------------------------------ the chamber, the stairs, the great hall
def winding(g, V, cx, cz, top, low, first):
    """A winding stair in a shaft seven wide: sixteen steps a turn round a pier; the first step at first (0: its south west)."""
    T = V['T']
    ring = [(-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (2, -1), (2, -2), (1, -2), (0, -2), (-1, -2), (-2, -2), (-2, -1), (-2, 0), (-2, 1)]
    for y in range(low, top + 1):
        for x in range(-3, 4):
            for z in range(-3, 4):
                m = max(abs(x), abs(z))
                g.set(cx + x, y, cz + z, tone(g, T, cx + x, y, cz + z, .3) if m == 3 else AIR if m == 2 and y > low else T['pil'] if m == 1 and abs(x) == abs(z) else V['light'] if m == 1 and y % 6 == 3 else T['t'])
    n = top - low
    for i in range(n + 1):
        a, b = ring[(first + i) % 16]; a2, b2 = ring[(first + i + 1) % 16]
        f = 'west' if a2 > a else 'east' if a2 < a else 'south' if b2 < b else 'north'
        y = top - i
        g.set(cx + a, y, cz + b, stair(T['st'], f) if i else T['t'])
        if y - 1 > low:
            g.set(cx + a, y - 1, cz + b, stair(T['st'], {'west': 'east', 'east': 'west', 'south': 'north', 'north': 'south'}[f], 'top') if False else T['t'])
    return ring[(first + n) % 16]


def chamber(g, V):
    T, T3 = V['T'], V['T3']
    x0, x1, z0, z1 = 31, 47, 13, 28
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            for y in range(0, 12):
                e = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
                if y in (0, 11) or e:
                    if e and 1 <= y <= 4 and z in (18, 19, 20):
                        continue
                    g.set(x, G + y, z, T3['t'] if y == 0 and (abs(x - C) == abs(z - 20) or not e and max(abs(x - C), abs(z - 20)) == 6) else tone(g, T, x, G + y, z, .35 + y / 20))
                else:
                    g.set(x, G + y, z, AIR)
    for x in (x0, x1):
        for z in (z0, 24, z1):
            for y in range(1, 11):
                g.set(x, G + y, z, T['pil'])
    for x in (33, 45):
        for z in (15, 26):
            g.set(x, G + 10, z, lantern('lantern', True))
    winding(g, V, C, 20, G, D0, 0)
    # the shaft's head: a drum of stone with its hatch, and over it a small image of the god
    for y in range(1, 5):
        for x in range(-3, 4):
            for z in range(-3, 4):
                if max(abs(x), abs(z)) == 3:
                    g.set(C + x, G + y, 20 + z, T['t'] if y == 4 or abs(x) == abs(z) else tone(g, T, x, y, z, .6))
                elif y == 4:
                    g.set(C + x, G + y, 20 + z, T['t'])
                elif max(abs(x), abs(z)) == 2:
                    g.set(C + x, G + y, 20 + z, AIR)
    hatch = [C - 2, G + 1, 23, C, G + 3, 23]
    for x in range(C - 2, C + 1):
        for y in (1, 2, 3):
            g.set(x, G + y, 23, V['seal'] if (x + y) % 2 else V['seal2'])
    statue.carve(g, C, G + 5, 20, V['key'], 6, V.get('statue', {}).get('ramp', 'marble'), eyes=None, clip=lambda x, y, z: y < G + 11 and 14 < z < 27 and 33 < x < 45)
    return hatch


def great_hall(g, V, name):
    T, T3 = V['T'], V['T3']
    cx, cz, R = C, 42, 17
    for x in range(cx - R - 2, cx + R + 3):
        for z in range(cz - R - 2, cz + R + 3):
            d, a = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx)) % 360
            if d > R + 1.6:
                continue
            for y in range(D0 - 1, D0 + 25):
                h = y - D0
                q = 22 * math.sqrt(max(0, 1 - (d / (R + .5)) ** 2 * .72))
                if h <= 0:
                    g.set(x, y, z, V['floor'](g, V, x - cx, z - cz, d * 1.06, a) or T['t'])
                elif d > R or h > q:
                    if h <= q + 1.6 or d <= R + 1.6 and h < 14:
                        rib = abs((a + 11.25) % 22.5 - 11.25) * d * .01745 < .8
                        g.set(x, y, z, T['t'] if rib else tone(g, T, x, y, z, .15 + h / 40))
                else:
                    g.set(x, y, z, AIR)
    for i in range(12):                                                # columns, fires between them
        a = math.radians(i * 30 + 15)
        x, z = round(cx + math.cos(a) * 13), round(cz + math.sin(a) * 13)
        for h in range(1, 15):
            for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                if (dx, dz) == (0, 0) or h in (1, 2, 13, 14):
                    g.set(x + dx, D0 + h, z + dz, T3['t'] if h == 13 else T['pil'] if (dx, dz) == (0, 0) else T['t'])
        b = math.radians(i * 30)
        if i % 3 == 0:
            Q.fire(g, round(cx + math.cos(b) * 14.5), D0 + 1, round(cz + math.sin(b) * 14.5), V)
    for k, (dx, dz) in enumerate(((0, 0), (5, 0), (-5, 0), (0, 5), (0, -5))):
        top = D0 + 21 if k == 0 else D0 + 20
        for y in range(top - 5, top + 2):
            if not g.solid(cx + dx, y, cz + dz):
                g.set(cx + dx, y, cz + dz, S('chain', axis='y', waterlogged='false'))
        g.set(cx + dx, top - 6, cz + dz, V['light'])
    # the way in from the winding stair, and out by the south east to the foot of the great stair
    ways = []
    for x in range(C - 3, C + 2):
        for z in range(23, 28):
            for h in range(0, 6):
                if x in (C - 3, C + 1) or h in (0, 5):
                    if not (z > 25 and h): g.set(x, D0 + h, z, T['t'])
                else:
                    g.set(x, D0 + h, z, AIR)
    door = [C - 2, D0 + 1, 24, C, D0 + 4, 24]
    for z in range(53, 68):
        for x in range(49, 54):
            for h in range(0, 6):
                inside = math.hypot(x - cx, z - cz) <= R
                if inside and h: continue
                if x in (49, 53) or h in (0, 5) or z == 67:
                    g.set(x, D0 + h, z, T['t'])
                else:
                    g.set(x, D0 + h, z, AIR)
    end = winding(g, V, 65, 65, G, D0, 2)
    for x in range(53, 63):                                            # along to it
        for z in range(63, 68):
            for h in range(0, 6):
                if z in (63, 67) or h in (0, 5):
                    if x < 62: g.set(x, D0 + h, z, T['t'])
                else:
                    g.set(x, D0 + h, z, AIR)
    out = kiosk(g, V, 65, 65)
    return door, out


def kiosk(g, V, cx, cz):
    """Over the way up, by the great stair's foot: a little house, shut until the guardian has fallen."""
    T, T3 = V['T'], V['T3']
    for x in range(-3, 4):
        for z in range(-3, 4):
            m = max(abs(x), abs(z))
            for y in range(1, 6):
                if m == 3:
                    g.set(cx + x, G + y, cz + z, T['pil'] if abs(x) == abs(z) else T['t'] if y == 5 else tone(g, T, cx + x, G + y, cz + z, .6))
                elif m == 2:
                    g.set(cx + x, G + y, cz + z, AIR if y < 5 else T['t'])
                else:
                    g.set(cx + x, G + y, cz + z, T['t'])
    for i in range(4):
        for x in range(-4 + i, 5 - i):
            for z in range(-4 + i, 5 - i):
                if max(abs(x), abs(z)) == 4 - i:
                    f = 'west' if x == 4 - i else 'east' if x == i - 4 else 'north' if z > 0 else 'south'
                    g.set(cx + x, G + 6 + i, cz + z, stair(V['roof'][1], f) if i < 3 else V['roof'][0])
    g.set(cx, G + 10, cz, T3['t'])
    door = [cx, G + 1, cz + 3, cx + 2, G + 3, cz + 3]
    for x in range(cx, cx + 3):
        for y in (1, 2, 3):
            g.set(x, G + y, cz + 3, V['seal'] if (x + y) % 2 else V['seal2'])
    return door


# ------------------------------------------------------------------------------------------------ who waits below
def guardian(i, name, hp, dmg, scale, main=None, off=None, suit_=None, head=None, speed=.28, with_=None):
    a = arms(item(main, 1, {'sharpness': 4} if 'sword' in main or 'axe' in main else None) if main else None, item(off) if off else None, **(suit(suit_, 3) if suit_ else {}))
    if head:
        a['ArmorItems'] = L(10, [*a['ArmorItems'].items[:3], item(head)])
    a['attributes'] = L(10, [{'id': 'minecraft:generic.' + k, 'base': Double(v)} for k, v in (('max_health', hp), ('attack_damage', dmg), ('scale', scale), ('knockback_resistance', 1), ('movement_speed', speed), ('follow_range', 48))])
    a['Health'] = Float(hp)
    return i, name, a, with_


BOSS = {}


def build(g, V, tale, chests, spawners):
    """Everything inside. tale: ((trial, element), (trial, element), guardian, opening words). Returns what was laid."""
    T, T3 = V['T'], V['T3']
    for x in range(Q.X0, Q.X1 + 1):                                    # the terrace is solid
        for z in range(Q.Z0, Q.Z1 + 1):
            for y in range(G - 1, P - 1):
                if (x, y, z) not in g.c:
                    g.set(x, y, z, T['deep'] if g.rng.random() < .3 else tone(g, T, x, y, z, .1))
    halls, marks, seats, lairs = [], [], [], []
    for n, (east, (kind, el)) in enumerate(((False, tale[0]), (True, tale[1]))):
        H = Hall(g, V, east); H.side = H.lair = None
        H.shell()
        d = KINDS[kind](H, n, el)
        d['Title'] = ('第一の試練　' if n == 0 else '第二の試練　') + d['Title']
        d.setdefault('Room', H.box(0, -8 if kind == 'leap' else 1, 0, 15, 11, 39))
        d.setdefault('Door', H.door)
        marks.append(mark(g, *H.at(15, -1, 38), **d))
        halls.append((H, kind))
        seats += [H.at(2, 1, 37), H.at(13, 1, 37)]
        if H.side:
            u, h, w = H.side; seats.insert(0, H.at(u, h, w))
        lairs += [H.at(2, 1, 1), H.at(13, 1, 1)] if kind in ('hunt', 'race', 'flames') else [H.at(*H.lair)] if H.lair else []
    hatch = chamber(g, V)
    for H, kind in halls:                                              # the ways into the chamber
        H.cut(18, 1, 33, 18, 4, 35)
    door, out = great_hall(g, V, tale[2][1])
    first = mark(g, C, G - 2, 27, Kind='marks', Marks=[q for m in marks for q in m], Doors=hatch, Say='二つの試練を越えた。地の底への道が開く', Title='', Hint='')
    i, name, nbt, with_ = tale[2]
    waves = [L(10, [foe(w[0], w[1], None, None) for w in with_])] if with_ else []
    boss = mark(g, C, D0 - 2, 42, Kind='fight', Boss=True, Room=[C - 16, D0 + 1, 27, C + 16, D0 + 18, 58], Doors=door, Spots=[C, D0 + 1, 50, C + 6, D0 + 1, 46, C - 6, D0 + 1, 46, C, D0 + 1, 38],
                Begin='最後の試練――%s が目を覚ました' % name, Say='%s は倒れた。大階段の門が開いていく' % name, Waves=L(9, waves + [L(10, [foe(i, 1, name, nbt)])]), Title='最後の試練　' + name, Hint=tale[3])
    lamps = []
    for k, dx in enumerate((-2, 0, 2)):
        q = (C + dx, P + 7, Z1 - 3); g.set(*q, 'waxed_copper_bulb[lit=false,powered=false]'); lamps += q
    gate = [C - 3, P + 1, Z1 - 3, C + 3, P + 8, Z1 - 3]
    mark(g, C, P - 2, Z1 - 3, Kind='marks', Master=True, Marks=[q for m in (*marks, boss) for q in m], Lamps=lamps, Doors=gate + out, Say='三つの試練を越えし者よ――門は開かれた', Title='', Hint='')
    # the seal, the open space over it, the chests and the lairs
    for x in range(C - 5, C + 6):
        for z in range(AZ - 5, AZ + 6):
            for y in range(1, 15):
                g.set(x, P + y, z, AIR)
    seats = seats + [(33, G + 1, 27), (45, G + 1, 27), (C - 12, D0 + 1, 51), (C + 12, D0 + 1, 33), (C - 12, D0 + 1, 33)]
    backs = [(C - 6, P + 1, 18), (C + 6, P + 1, 18), (C - 22, P + 1, 26), (C + 22, P + 1, 26), (47, G + 1, 14), (31, G + 1, 14), (C + 12, D0 + 1, 52)]
    lairs += [(C + 27, P + 1, 54), (C - 27, P + 1, 54), (C - 15, D0 + 1, 42), (C + 15, D0 + 1, 40), (C + 27, P + 1, 27), (C - 27, P + 1, 27), (32, G + 1, 22), (46, G + 1, 22), (C + 15, P + 1, 50), (C - 15, P + 1, 50), (C + 21, P + 1, 44), (C - 21, P + 1, 44), (C + 20, P + 1, 24), (C - 20, P + 1, 24), (C + 14, P + 1, 47), (C - 14, P + 1, 47)]
    return marks, seats, backs, lairs
