"""wardgen.py <out.json> [<nbt to look at>]: (r114) the wall of the royal castle's ward, after the palace had been built anew twice behind a wall of black brick that hid it: a lower curtain of the palace's own stone with an arcade outside and
a walk behind battlements, four gatehouses (two round towers with copper spires, a house between them over the way), a tower at each corner and one midway. The middle is (0, 0), y = 0 the town's ground (64). One side is made and turned three times."""
import json, re, sys
import royalty as Y
from grandkit import *  # noqa: F401,F403

H, FACE, TH = 14, 118, 5                                                # the walk's height, the outer face, how thick
ROT = {'south': 'west', 'west': 'north', 'north': 'east', 'east': 'south'}


def turn(s):
    """A state a quarter round (south to west)."""
    s = re.sub(r'\|st\|(south|west|north|east)', lambda m: '|st|' + ROT[m[1]], s); s = re.sub(r'facing=(south|west|north|east)', lambda m: 'facing=' + ROT[m[1]], s)
    s = re.sub(r'axis=([xz])', lambda m: 'axis=' + {'x': 'z', 'z': 'x'}[m[1]], s); return re.sub(r'(?<=[\[,])(south|west|north|east)=', lambda m: ROT[m[1]] + '=', s)


def side(k):
    """The south side with its corner to the east."""
    g = k.g; W, T, B_ = Mat('wall'), Mat('trim'), Mat('base'); st = []
    k.curtain(-108, FACE, -20, FACE, 0, H, 'south', th=TH, bay=9, stairs=((52, 1),)); k.curtain(20, FACE, 108, FACE, 0, H, 'south', th=TH, bay=9, stairs=((36, -1),))
    for x in range(-108, 109, 12):
        if 24 < abs(x) < 104 and abs(abs(x) - 64) > 6: g.set(x, H + 1, FACE - TH + 1, T.b); g.set(x, H + 2, FACE - TH + 1, lantern('lantern'))
    # ---- the gatehouse: a house of two floors over the way through, a gable of stone to either side of it
    for x in range(-9, 10):
        for z in range(110, 119):
            for y in range(0, H + 1): g.set(x, y, z, '#pave' if y == 0 else '#floor' if y == H else B_.b if y < 3 else W.b)
    k.hall(-9, 110, 9, 118, H, (9,), bay=6, wide=1, plinth=0, pier=True, sides='ns', low=True); k.roof(-9, 110, 9, 118, H + 10, 'x', 1.75, 1, ends=(False, False), chim=())
    for z, f in ((118, 'south'), (110, 'north')): k.stonegable(0, H + 10, z, f, 2, 6)
    for z in range(107, 122):
        for q in range(-6, 7):
            top = 11 - (0 if abs(q) < 3 else 1 if abs(q) < 5 else 2 if abs(q) < 6 else 4); g.set(q, 0, z, '#pave'); [g.set(q, y, z, AIR) for y in range(1, top + 1)]
    k.arch(0, 0, 119, 'south', 6, 11, 2, orders=0); k.arch(0, 0, 109, 'north', 6, 11, 2, orders=0)
    for q in range(-6, 7):                                              # the grate, drawn up
        for y in (9, 10, 11):
            if g.empty(q, y, 116): g.set(q, y, 116, 'iron_bars')
    for z in (112, 115): g.set(0, 11, z, T.b); g.set(0, 10, z, 'chain[axis=y,waterlogged=false]'); g.set(0, 9, z, lantern('lantern', True))
    for s in (-1, 1): k.banner(s * 5, H - 1, 118, 'south', long=0, w=0) if False else None
    for s in (-1, 1):
        t = k.tower(s * 15, 115, 6, 0, 30, shape='round', belts=(H,), foot=1, footh=5, head=1, headh=5, n=6, a0=30, win=7, wh=3, floors=(7, H, 21), roof=None, crown=False, door='north'); k.lanterned(s * 15, 115, 7, t, 25, 'dome')
        for z in (114, 115):                                            # from the walk through the towers and over the way
            for x in list(range(8, 11)) + list(range(19, 24)): [g.set(s * x, H + v, z, AIR) for v in (1, 2, 3)]; g.set(s * x, H, z, '#floor')
        for y, z, f in ((1, 111, 'south'), (8, 119, 'north'), (H + 1, 119, 'north'), (22, 119, 'north')): x = s * 15 + s * 2; g.empty(x, y, z) and (k.chest(x, y, z, f), st.append((x, y, z)))
        for y in (1, 8, 22): g.set(s * 15, y, 115, 'light[level=12,waterlogged=false]') if False else None
    # ---- beside each gatehouse a bastion: below the casemate for the great gun (nine wide and five high its port, as the old wall had it: the crew and the gun stand where they stood), over it a guardroom, on top a platform one with the walk
    for s in (-1, 1):
        for x in range(22, 39):
            for z in range(106, 124):
                d = min(x - 22, 38 - x, z - 106, 123 - z)
                for y in range(0, H + 1): g.set(s * x, y, z, B_.b if y == 0 else '#pave' if y == 1 and d > 1 or y == H and d else T.b if y == H else B_.b if y < 3 and d < 2 else W.b if d < 2 else '#floor' if y == 7 else AIR)
                for y in range(H + 1, H + 5): g.set(s * x, y, z, AIR)
        for x in range(25, 36):                                         # the port, framed
            for y in range(1, 8):
                for z in (122, 123):
                    if x in (25, 35) or y in (1, 7): g.set(s * x, y, z, T.b)
                    else: g.set(s * x, y, z, AIR)
        for z in (122, 123):
            for x, f in ((26, 'west' if s > 0 else 'east'), (34, 'east' if s > 0 else 'west')): g.set(s * x, 6, z, T.up(f))
        for x in range(24, 37): g.put(s * x, 8, 124, T.sb())
        for x in (29, 30, 31):
            for z in (106, 107): [g.set(s * x, y, z, AIR) for y in (2, 3, 4)]; g.set(s * x, 1, z, '#pave')
            g.set(s * x, 1, 105, B_.st('south')); g.set(s * x, 5, 105, T.sb())
        for x in (27, 30, 33): [(g.set(s * x, y, 123, '#glass'), g.set(s * x, y, 122, AIR)) for y in (10, 11)]; g.put(s * x, 9, 124, T.up('north')); g.put(s * x, 12, 124, T.sb())
        for x in (25, 30, 35): [(g.set(s * x, y, 106, '#glass'), g.set(s * x, y, 107, AIR)) for y in (10, 11)]
        for x in range(18, 25): [g.set(s * x, y, 114, AIR) for y in (8, 9, 10)]; g.set(s * x, 7, 114, '#floor')                                    # out of the gate tower's first floor into the guardroom
        for x in range(21, 40):                                         # the parapet, one out, on its corbels
            for z, f in ((124, 'north'),):
                g.put(s * x, H - 1, z, T.up(f)) if x % 2 else g.put(s * x, H - 1, z, W.b); g.put(s * x, H - 2, z, T.up(f)) if x % 2 == 0 else None
                g.set(s * x, H, z, T.b); g.set(s * x, H + 1, z, W.b); g.set(s * x, H + 2, z, W.b) if x % 4 < 2 else None; g.set(s * x, H + 3, z, T.sb()) if x % 4 < 2 else None
            g.set(s * x, H + 1, 106, T.wl) if 22 <= x <= 38 else None
        for z in list(range(106, 114)) + list(range(119, 125)):
            f = 'west' if s > 0 else 'east'; x = 39
            if z >= 119: g.put(s * x, H - 1, z, T.up(f)); g.set(s * x, H, z, T.b); g.set(s * x, H + 1, z, W.b); g.set(s * x, H + 2, z, W.b) if z % 4 < 2 else None; g.set(s * x, H + 3, z, T.sb()) if z % 4 < 2 else None
            else: g.set(s * 38, H + 1, z, T.wl)
        for z in range(106, 125):                                       # strings along its sides and its back, long and short stones at its corners
            for x, f in ((39, 'west' if s > 0 else 'east'),):
                if z < 113 or z > 119: g.put(s * x, 7, z, T.up(f)); g.put(s * x, 1, z, B_.b); g.put(s * x, 2, z, B_.st(f))
        for x in range(22, 40): g.put(s * x, 7, 105, T.up('south')); g.put(s * x, 1, 105, B_.b) if abs(x - 30) > 2 else None; g.put(s * x, 2, 105, B_.st('south')) if abs(x - 30) > 2 else None; g.put(s * x, H, 105, T.up('south'))
        for y in range(3, H):
            for x, z in ((22, 106), (38, 106), (22, 123), (38, 123)): g.set(s * x, y, z, T.b)
        for x in (26, 34):                                              # two flat buttresses up its back
            for y in range(1, H - 1): g.set(s * x, y, 105, W.b if y > 2 else B_.b)
            g.set(s * x, H - 1, 105, T.st('south'))
        g.set(s * 30, 6, 114, lantern('lantern', True)); g.set(s * 26, 13, 114, lantern('lantern', True)); g.set(s * 34, 13, 114, lantern('lantern', True))
        for x, z, f in ((25, 121, 'north'), (35, 121, 'north'), (35, 108, 'south'), (25, 108, 'south')): k.chest(s * x, 8, z, f); st.append((s * x, 8, z))
    # ---- midway a slender tower that stands out from the wall
    for s in (-1, 1):
        k.tower(s * 64, 116, 4, 0, 23, shape='round', belts=(H,), foot=1, footh=5, head=1, headh=5, n=4, a0=90, win=6, wh=3, floors=(7, H), roof=None, crown=False, door='north'); k.spire(s * 64, 116, 5, 24, 17, 'dome')
        for z in (115, 116):
            for x in range(58, 71): [g.set(s * x, H + v, z, AIR) for v in (1, 2, 3)] if not (abs(x - 64) < 3 and False) else None; g.set(s * x, H, z, '#floor' if abs(x - 64) < 5 else '#pave')
        k.chest(s * 64 + 2, 8, 117, 'west'); st.append((s * 64 + 2, 8, 117))
    # ---- the corner
    t = k.tower(113, 113, 7, 0, 27, shape='round', belts=(H,), foot=1, footh=5, head=1, headh=5, n=8, a0=22.5, win=7, wh=3, floors=(7, H, 21), roof=None, crown=False, door='north'); k.lanterned(113, 113, 8, t, 26, 'dome')
    for q in (115, 116):
        for u in range(103, 109): [(g.set(u, H + v, q, AIR), g.set(q, H + v, u, AIR)) for v in (1, 2, 3)]; g.set(u, H, q, '#floor'); g.set(q, H, u, '#floor')
    for y in (1, 8, H + 1, 22):
        for x, z, f in ((117, 111, 'west'), (111, 117, 'north'), (109, 115, 'east')):
            if g.empty(x, y, z) and not g.empty(x, y - 1, z): k.chest(x, y, z, f); st.append((x, y, z))
    return st


def ward():
    one = Castle('one', dict(Y.P), 3, **Y.ROLES); st = side(one)
    k = Castle('ward', dict(Y.P), 3, **{**Y.ROLES, 'work': 'lintel bracket blind', 'fine': 'wall', 'niche': (None, None)}); k.mid = (0, 0); stock = []; q = {p: s for p, s in one.g.c.items()}; be = dict(one.g.be)
    for i in range(4):
        for (x, y, z), s in q.items():
            if k.g.c.get((x, y, z)) in (None, AIR) or s != AIR and i == 0: k.g.set(x, y, z, s, be.get((x, y, z)))
        stock += st
        q = {(-z, y, x): turn(s) for (x, y, z), s in q.items()}; be = {(-z, y, x): v for (x, y, z), v in be.items()}; st = [(-z, y, x) for x, y, z in st]
    for x in range(-125, 126):
        for z in range(-125, 126):
            if max(abs(x), abs(z)) > 98: k.floors[(x, z)] = 0
    k.paint(); k.turn_corners(); connect(k.g); return k, sorted(set(stock))


if __name__ == '__main__':
    k, stock = ward(); stock = [p for p in stock if 'chest' in (k.g.get(*p) or '')]
    json.dump(dict(cells=[[x, y, z, s if ':' in s.split('[')[0] else 'minecraft:' + s] for (x, y, z), s in sorted(k.g.c.items())], stock=stock), open(sys.argv[1], 'w')); print(len(k.g.c), 'cells', len(stock), 'chests')
    if len(sys.argv) > 2:
        import structgen
        c = structgen.Canvas('ward', 261, 80, 261, 1)
        for (x, y, z), s in k.g.c.items():
            if s != AIR and 0 <= y + 6 < 80: c.b[(x + 130, y + 6, z + 130)] = (s[10:] if s.startswith('minecraft:') else s, None)
        c.save(sys.argv[2])
