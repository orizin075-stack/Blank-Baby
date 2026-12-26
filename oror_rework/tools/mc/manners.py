"""manners.py (r114, the user: "デザインは統一しないでね　場所と国に合わせたデザインに"): how each country lives in its rooms. Till now every room of every country was made in one way with other colours: a rug of three rings, a shelf with
a flower and a candle, a lamp from each beam. Here each has its own way with the ceiling, the light, what lies on the floor, what is built in along the walls, what is on the walls and at the windows, and in what order things stand:

  the west     Alsace and Rothenburg: a tiled stove, a bench round the corner with its table, joists, shutters and flowers; or the open hearth of the coast, or black and white tiles as in Flanders. The castle: Neuschwanstein's arcades and crowns of light
  wa           the houses of Kyoto, the palace of Edo's castle: mats, an alcove, everything low and at the edge, lamps of paper on the floor; there gilded screens under a coffered ceiling
  heian        a hall without walls, its boards polished: pillars, curtains on stands, blinds rolled up, mats only where one sits, a curtained dais, light on tall stands
  kara         Peking: all on a middle line and in pairs: the long table at the back wall, the square one with two chairs before it, chairs in rows on either hand, red lanterns, a carved valance under the ceiling
  sand         Yazd and Agra: cushions round three walls, carpets to the edge, rows of niches, a cornice of small vaults, lamps in a cluster, a pool
  terra        Taos and Djenne: a bench of earth along the walls, the fireplace in the corner, round beams close together, jars, strings of peppers, striped blankets
  snow         Suzdal and the Terem: the great stove in one corner and the red corner across from it, benches and one long shelf round the walls, one great beam, long narrow runners
  jungle       the Mekong and Siam: no chairs: a floor in two heights, mats, trays, wedge cushions, blinds held out, lamps under straw hats, leaves
  dark         the Marienburg: a vault like a palm on one pillar, blind lancets, cages of light, black benches
  ash          foundries: lights of copper in the floor, trusses of iron, flues, stone benches, nothing soft
  ice          columns of ice with light in them, furs thrown on stone, icicles

(the user, on seeing them: "まだ差別化できてないね　現実のものと比較してみ") Compared with pictures of the real rooms it was not the furniture that was wrong but what stands about it: ninety-five in a hundred floors and most ceilings were the
same spruce boards in four countries, the walls whatever the house's outside is made of. In the real ones the shell says where one is: gold leaf with green pines between black frames over bare mats (Nijo), pale mats and clay (a machiya), dark boards
and cloth on every side (a shinden), flowers from floor to vault (the Terem), white walls and black beams in a house that is earth without (Taos), a ring of arched niches (Yazd), painted beams of blue and green (Peking), dark polished wood and light
through slats (Siam), nothing but ice and furs (Jukkasjarvi), rust and grating (a blast furnace), arcades on columns and floors of red and white (Neuschwanstein). So each country has a shell of its own first (shell): the floor laid anew, walls that
nobody sees from without painted, and where the outer wall is a single block a second one set before it, with deep places left at the windows.

A house is not a palace: cottages and rows have less and plainer things, manors and castles the fine ones; every plan has its own hand (a number) that chooses among its country's ways."""
import furniture as FU
from finery import Finery, NICHE

DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
ST = '[facing=%s,half=%s,shape=straight,waterlogged=false]'
TR = '[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]'
LOW, HIGH = '[type=bottom,waterlogged=false]', '[type=top,waterlogged=false]'
ROUGH = ('store', 'attic', 'granary', 'smithy', 'guard', 'tack', 'workshop', 'mason')
WORK = ROUGH + ('kitchen', 'kitchens', 'bakery', 'weave', 'shop', 'herbal', 'armoury')
FINE = ('banquet', 'council', 'library', 'royal', 'solar', 'chapel', 'study', 'bedroom', 'living', 'throne', 'treasury', 'school', 'tap', 'hall', 'pass')


def facing(d): return next(f for f, v in DIRS.items() if v == d)


class Manner(Finery):
    want = .24                                                              # how much of the walls stays free

    def __init__(self, h):
        self.h, self.g, self.T, self.rng = h, h.g, h.T, h.rng; k = h.kind; self.castle = k in ('castle', 'keep'); self.rich = self.castle or k.startswith(('manor', 'hall')); self.poor = k.startswith(('cot', 'row')); self.hand = getattr(h, 'hand', None)
        if self.hand is None: self.hand = sum(map(ord, k)) + getattr(h, 'skip', 0)

    def room(self, r, use):
        r.plain = use in ROUGH; r.lined = set(); cloth = self.h.n == 'dark' and self.h.kind == 'home_1'      # (a tent keeps its cloth)
        if not cloth: self.shell(r, use); self.bays(r, use); self.ceiling(r, use)
        if r.throne or len(r.S) >= 200 and any(len(t) == 3 and abs(t[1] - r.y) <= 5 and min(abs(x - t[0]) + abs(z - t[2]) for x, z in r.S) <= 6 for t in self.h.throne): self.audience(r)      # (or the hall at the foot of a throne on its steps)
        if not self.unfixed: self.fixed(r, use)
        self.h.furnish(r, use); self.beds(r, use); self.windows(r, use); self.upper(r, use); self.floor(r, use); self.light(r, use); self.finish(r, use); self.dim(r)

    # ---------------------------------------------------------------- what each does in its own way (here: the west's)
    def shell(self, r, use): pass
    def ceiling(self, r, use): self.h.beams(r)
    def fixed(self, r, use): pass
    def beds(self, r, use): self.h.dress(r)
    def windows(self, r, use): self.h.shutters(r, use)
    def upper(self, r, use): self.h.shelves(r, use)
    def floor(self, r, use): pass
    def light(self, r, use): self.h.lamp(r)

    # ---------------------------------------------------------------- the shell of a room
    def lay(self, r, pat):
        """The floor laid anew: pat(x, z, from the wall, along the long way, across it) -> state or nothing."""
        n = {}
        for x, z in r.S: q = self.g.get(x, r.y - 1, z); n[q] = n.get(q, 0) + 1
        main = max(n, key=lambda q: n[q]); by = {}
        fam = lambda q: 'bamboo' if 'bamboo_' in (q or '') else (q or '').split('[')[0]                   # (mats laid of two sorts are one floor)
        for q, k in n.items(): by[fam(q)] = by.get(fam(q), 0) + k
        old = self.castle or not getattr(self.h, 'paint', True)
        if max(by.values()) < .62 * len(r.S) and old: return            # (a floor that was designed stays)
        r.laid = True; one = max(by, key=lambda q: by[q]) if old else None; r.laying = (pat, set())
        keep = {q for q in n if q is None or any(k in q for k in ('slab', 'stairs', 'fence', '_wall', 'trapdoor', 'glass', 'pane', 'light', 'lamp', 'lantern', 'bulb', 'water', 'lava', 'magma', 'ladder', 'chest', 'barrel', 'chain', 'bars', 'door', 'slime', 'piston', 'observer', 'dispenser', 'tnt', 'sculk'))}
        x0, x1, z0, z1 = self.box(r); ax = self.axis(r); rim = self.rim(r)
        for x, z in r.S:
            p = (x, r.y - 1, z); q = self.g.get(*p)
            if r.y < 1 or q in keep or p in r.fixed or one and fam(q) != one: continue
            t = pat(x, z, 1 if (x, z) in rim else max(2, r.off.get((x, z), 2)), (x - x0) if ax == 0 else (z - z0), (z - z0) if ax == 0 else (x - x0))
            if t: r.laying[1].add((x, z))
            if t and t != q: self.set(*p, t)

    SEATS = {'folk': 'st', 'folk_wa': 'blue', 'folk_heian': 'purple', 'folk_kara': 'yellow', 'folk_sand': 'orange', 'folk_terra': 'red', 'folk_snow': 'st', 'folk_jungle': 'green', 'dark': 'st', 'dark_ash': 'st', 'dark_ice': 'st'}

    def audience(self, r):
        """Where those stand or sit who wait upon the throne: rows on either hand of the way to it, benches in the west and the north and with the dark folk, cushions where one sits on the floor; at the end of each row a light."""
        T = next(((t[0], t[-1]) for t in self.h.throne), None)
        if not T or len(r.S) < 80: return
        far = max(r.S, key=lambda c: abs(c[0] - T[0]) + abs(c[1] - T[1])); ax = 0 if abs(far[0] - T[0]) >= abs(far[1] - T[1]) else 1; way = 1 if far[ax] > T[ax] else -1; kind = self.SEATS[self.h.n]; row = 3 if kind == 'st' else 2
        to = facing((way, 0) if ax == 0 else (0, way))                      # (a stair one sits on looks away from its back: its back to the door)
        for c in sorted(r.S):
            a, b = (c[ax] - T[ax]) * way, c[1 - ax] - T[1 - ax]
            if a < 6 or a % row or not 3 <= abs(b) <= 9 or r.off[c] < 2 or c in r.busy or c in r.keep: continue
            if kind == 'st': self.put(r, [(c[0], 0, c[1], 'u')], to)
            elif b % 2: self.put(r, [(c[0], 0, c[1], kind + '_carpet')])

    def rim(self, r):
        """The places along the walls proper: not those about a pillar, a stair or a chest (round each of them lay a patch of the dark border, like a pit)."""
        x0, x1, z0, z1 = self.box(r); out = set(); Q = [(x, z) for x in range(x0 - 2, x1 + 3) for z in (z0 - 2, z1 + 2)] + [(x, z) for z in range(z0 - 2, z1 + 3) for x in (x0 - 2, x1 + 2)]
        while Q:
            c = Q.pop()
            if c in out or c in r.S or not (x0 - 2 <= c[0] <= x1 + 2 and z0 - 2 <= c[1] <= z1 + 2): continue
            out.add(c); Q += [(c[0] + dx, c[1] + dz) for dx, dz in DIRS.values()]
        return {c for c in r.S if any((c[0] + dx, c[1] + dz) in out and all(self.h.solid(c[0] + dx, r.y + v, c[1] + dz) for v in (1, 2)) for dx, dz in DIRS.values())}

    def relay(self, r):
        """The second wall has moved the room's edge: the border of the floor goes with it (it lay in broken pieces about the room, dark patches one took for holes)."""
        if not getattr(r, 'laying', None): return
        pat, C = r.laying; x0, x1, z0, z1 = self.box(r); ax = self.axis(r); rim = self.rim(r)
        for x, z in C & r.S:
            t = pat(x, z, 1 if (x, z) in rim else max(2, r.off.get((x, z), 2)), (x - x0) if ax == 0 else (z - z0), (z - z0) if ax == 0 else (x - x0))
            if t: self.set(x, r.y - 1, z, t)

    PLAIN = ('pane', 'glass', 'bars', 'door', 'stairs', 'slab', '_wall', 'fence', 'chest', 'barrel', 'bed', 'shelf', 'table', 'smoker', 'furnace', 'lamp', 'light', 'leaves', 'candle', 'lantern', 'lectern', 'loom', 'campfire', 'cauldron', 'dispenser', 'lever', 'button', 'chain', 'ladder', 'carpet', 'pot', 'sculk', 'iron_block', 'anvil', 'hay')

    def paint(self, r, pat):
        """Walls that are not seen from without (two thick, or another room behind): pat(along the wall, height, how high the room is there, whither the wall looks) -> state or nothing."""
        if not getattr(self.h, 'paint', True): return
        sp = self.spans(r, True); th = self.thick(r)                        # (one passes along it or not: paint takes no room)
        for c, f, b in self.edges(r):
            d = DIRS[f]; u = c[0] if d[0] == 0 else c[1]; self.at_wall(sp, c, f)
            for v in range(min(r.ceil[c], 12)):
                p = (b[0], r.y + v, b[1]); s = self.g.get(*p)
                if not s or p not in self.g.c or any(k in s for k in self.PLAIN) or self.h.b._low(p) or not self.h.solid(*p): continue
                q = (b[0] - d[0], r.y + v, b[1] - d[1]); t = self.g.get(*q)
                if not (t and q in self.g.c and self.h.solid(*q) and not any(k in t for k in ('pane', 'glass', 'bars', 'door', 'fence', '_wall', 'ladder', 'leaves')) or (q[0], r.y, q[2]) in self.h.R and self.roofed(q[0], r.y, q[2])): continue
                w = pat(u, v, r.ceil[c], f)
                if w == NICHE or w and ('trapdoor' in w or 'stairs' in w):
                    if th.get(f, 0) >= .6 and t and q in self.g.c and self.h.solid(*q) and not any(k in t for k in self.PLAIN): self.hollowed(p, w); continue
                    self.flat = True; w = pat(u, v, r.ceil[c], f); self.flat = False
                    if w == NICHE or w and ('trapdoor' in w or 'stairs' in w): continue
                if w: self.set(*p, w)

    def hollowed(self, p, w):
        """A hollow in a wall: open, or what lies in it (the shoulder of an arch, a panel)."""
        if w == NICHE: self.g.set(*p, 'air'); self.cut = getattr(self, 'cut', []); self.cut.append(p)
        else: self.set(*p, w)

    def covers(self, r, room=6):
        """How much of the walls (windows and doors apart) paint and lining together would reach: a wall of gold or flowers is whole or it is not at all."""
        if self.grand(r): return 1
        x0, x1, z0, z1 = self.box(r); w = {'x': x1 - x0 + 1, 'z': z1 - z0 + 1}; n = k = 0
        for c, f, b in self.edges(r):
            d = DIRS[f]
            for v in (1, 2):
                if self.h.b._low((b[0], r.y + v, b[1])) or not self.h.solid(b[0], r.y + v, b[1]) or any(q in (self.g.get(b[0], r.y + v, b[1]) or '') for q in ('pane', 'glass', 'fence', 'bars', 'door')): continue
                n += 1; o = (b[0] - d[0], r.y + v, b[1] - d[1])
                if self.h.solid(*o) or (o[0], r.y, o[2]) in self.h.R and self.roofed(o[0], r.y, o[2]): k += 1
                elif w['x' if d[0] else 'z'] >= room and r.high <= 9 and not r.throne and self.g.empty(c[0], r.y, c[1]) and c not in r.keep: k += .8
        return k / max(1, n)

    def roofed(self, x, y, z): return any(self.h.solid(x, v, z) for v in range(y + 2, min(self.h.size[1], y + 12))) and sum(any(self.h.solid(x + dx * q, y + 1, z + dz * q) for q in range(1, 14)) for dx, dz in DIRS.values()) == 4

    def line(self, r, pat, room=6, share=.3):
        """A second wall before an outer one that is a single block, where the room is wide enough: pat as for paint; the places before windows and doors stay open and become deep niches."""
        grand = self.grand(r)                                               # (a great room of a palace: on all four sides, whatever is behind them; a very high one to the height of an arcade, a ledge on it, the wall and its windows free over that)
        if not getattr(self.h, 'lining', True) or self.plainly or r.throne or r.high > 9 and not grand: return
        H = 7 if r.high > 9 else 99
        x0, x1, z0, z1 = self.box(r); w = {'x': x1 - x0 + 1, 'z': z1 - z0 + 1}; E = {}
        for c, f, b in self.edges(r): E.setdefault(f, []).append((c, b))
        sp = self.spans(r); r.lined = getattr(r, 'lined', set())
        for f, L in sorted(E.items(), key=lambda q: -len(q[1])):
            d = DIRS[f]; a = 'x' if d[0] else 'z'
            if w[a] < 4 or len(L) < 3: continue
            for c, b in L:                                                  # and behind the beds and tables that stand along the wall
                o = (b[0] - d[0], b[1] - d[1]); u = c[0] if d[0] == 0 else c[1]; top = r.ceil.get(c, 0)
                if top < 3: top = next((v for v in range(2, 12) if self.h.solid(b[0], r.y + v, b[1])), 0)
                if not any(k in (self.g.get(b[0], r.y, b[1]) or '') for k in ('_bed', 'chest', 'barrel', '_table', 'smoker', 'furnace', 'hay', 'loom')): continue
                if top < 3 or top > 9 or not all(self.g.empty(b[0], r.y + v, b[1]) and self.sound(o, r.y + v) for v in range(2, top)): continue
                self.at_wall(sp, c, f)
                for v in range(2, top):
                    s = pat(u, v, top, f)
                    if s == NICHE: self.hollowed((b[0], r.y + v, b[1]), s)
                    elif s: self.set(b[0], r.y + v, b[1], s)
            outer = [1 for c, b in L if self.h.solid(b[0], r.y + 1, b[1]) and not self.h.solid(b[0] - d[0], r.y + 1, b[1] - d[1]) and not ((b[0] - d[0], r.y, b[1] - d[1]) in self.h.R and self.roofed(b[0] - d[0], r.y, b[1] - d[1]))]        # (the ground before the house is walked on too: it is without all the same)
            if len(outer) < share * len(L) and not grand or grand and (w[a] < 8 or self.thick(r).get(f, 0) >= .6): continue
            got = 0; T = []
            for c, b in L if w[a] >= room and len(L) >= 4 else ():
                if c in r.keep or c in r.busy or c in r.block or not all(self.h.solid(b[0], r.y + v, b[1]) and not self.clear(b, r.y + v) and not any(k in (self.g.get(b[0], r.y + v, b[1]) or '') for k in ('fence', 'bars', '_wall', 'trapdoor', 'door')) for v in range(min(4, r.ceil[c]))) or not all(self.g.empty(c[0], r.y + v, c[1]) for v in range(min(H, r.ceil[c]))): continue
                if any('_bed' in (self.g.get(c[0] + dx, r.y, c[1] + dz) or '') or 'chest' in (self.g.get(c[0] + dx, r.y, c[1] + dz) or '') or 'barrel' in (self.g.get(c[0] + dx, r.y, c[1] + dz) or '') or '_door' in (self.g.get(c[0] + dx, r.y, c[1] + dz) or '') for dx, dz in DIRS.values()): continue
                T.append(c)
            for c, b in L:
                if c in T or r.ceil[c] < 3: continue
                u = c[0] if d[0] == 0 else c[1]; V = range(2, r.ceil[c])
                if any(self.clear(b, r.y + v) or any(k in (self.g.get(b[0], r.y + v, b[1]) or '') for k in ('fence', 'bars', '_wall', 'trapdoor')) for v in range(1, r.ceil[c])) or not all(self.h.solid(b[0], r.y + v, b[1]) and self.g.empty(c[0], r.y + v, c[1]) for v in V): continue
                if (c[0], r.y + r.ceil[c] + 1, c[1]) in self.h.marks or any('ladder' in (self.g.get(c[0], r.y + v, c[1]) or '') for v in (0, 1, 2)) or r.ceil[c] < 3: continue
                self.at_wall(sp, c, f)
                for v in V:
                    s = pat(u, v, r.ceil[c], f)
                    if s == NICHE: self.hollowed((c[0], r.y + v, c[1]), s)
                    elif s: self.set(c[0], r.y + v, c[1], s)
                r.ceil[c] = 2
            if len(T) < (.1 if grand else .25) * len(L): continue
            todo = [T]; done = set()
            while todo:
                q = todo.pop()
                if r.fine(set(q)): done |= set(q); r.block |= set(q); got += len(q)
                elif len(q) > 2: k = len(q) // 2; todo += [q[:k], q[k:]]
            for c in done:
                u = c[0] if d[0] == 0 else c[1]; top = min(H, r.ceil[c]); self.at_wall(sp, c, f); self.tall = min(H, self.tall); b = (c[0] - d[0], c[1] - d[1])
                for v in range(top):
                    if v > 3 and self.clear(b, r.y + v): continue            # (a window over it stays one, deep in the wall)
                    s = pat(u, v, top, f)
                    if s == NICHE: self.hollowed((c[0], r.y + v, c[1]), s)
                    elif s: self.set(c[0], r.y + v, c[1], s)
            r.lined |= done
            r.shrink(done); r.block -= {c for c in done if self.h.solid(c[0], r.y, c[1]) and self.h.solid(c[0], r.y + 1, c[1])}; self.relay(r) if done else None; w[a] -= 1 if got else 0      # (they are wall now: one may set things against them. As long as they counted as furniture every lined room stood empty along its walls)

    # ---------------------------------------------------------------- tools
    def set(self, x, y, z, s): self.g.set(x, y, z, s); self.h.put_n += 1

    def put(self, r, L, f='south'):
        """[(x, height over the floor, z, token or state, whither it looks)]: all of it or nothing, and never so that one is shut off."""
        import interiors as I
        g = self.g; blk, out = set(), []
        for e in L:
            x, h, z, t = e[:4]; ff = e[4] if len(e) > 4 else f; p = (x, r.y + h, z); c = (x, z)
            if h < 0:
                if c in r.S and p not in r.fixed: out.append((p, t, ff)); continue
                return False
            if c not in r.S or not g.empty(*p): return False
            walk = t in I.WALK or t not in I.TOK and t not in ('~', '^', "'") and I.is_open(t)
            if h <= 1:
                if c in r.block or h == 0 and c in r.busy: return False
                if not walk:
                    if c in r.keep: return False
                    blk.add(c)
            out.append((p, t, ff))
        if not out or blk and not r.fine(blk): return False
        for p, t, ff in out:
            s = self.h.token(t, ff) if t in I.TOK or t in ('~', '^', "'") else t
            if s: self.set(*p, s)
        r.block |= blk; r.busy |= {(p[0], p[2]) for p, _t, _f in out if p[1] in (r.y, r.y + 1)}; r.touched = True; return True

    def box(self, r): xs, zs = [c[0] for c in r.S], [c[1] for c in r.S]; return min(xs), max(xs), min(zs), max(zs)

    def level(self, r):
        """A ceiling that is level over all but a few places: its height, or nothing."""
        t = {}
        for v in r.ceil.values(): t[v] = t.get(v, 0) + 1
        v = max(t, key=lambda q: t[q]); return v if t[v] >= .8 * len(r.S) else 0

    def edges(self, r):
        """[(place, whither one looks with one's back to the wall, its wall)]: every place at a wall."""
        for f, (dx, dz) in DIRS.items():
            for c in sorted(c for c in r.S if (c[0] - dx, c[1] - dz) not in r.S): yield c, f, (c[0] - dx, c[1] - dz)

    def sound(self, b, y):
        """Is that piece of wall a whole, plain one."""
        s = self.g.get(b[0], y, b[1]); return bool(s) and self.h.solid(b[0], y, b[1]) and not any(k in s for k in ('pane', 'glass', 'stairs', 'slab', 'fence', '_wall', 'door', 'ladder', 'leaves', 'bars', 'chest', '_bed', 'barrel', 'lantern'))

    def clear(self, b, y): s = self.g.get(b[0], y, b[1]) or ''; return 'pane' in s or 'glass' in s

    def corners(self, r):
        """[(place, along one wall, along the other)]: the corners of the room, both ways lead into it."""
        out = []
        for x, z in sorted(r.S):
            for a in (1, -1):
                for b in (1, -1):
                    if (x - a, z) not in r.S and (x, z - b) not in r.S and self.h.solid(x - a, r.y, z) and self.h.solid(x, r.y, z - b) and (x + a, z) in r.S and (x, z + b) in r.S: out.append(((x, z), (a, 0), (0, b)))
        return out

    def door(self, r):
        """Where one comes in: a place at a door, or whatever has to stay free, nearest the front."""
        K = r.keep & r.S; return max(K, key=lambda c: (c[1], c[0])) if K else max(r.S, key=lambda c: (c[1], c[0]))

    def far(self, r, c): d = self.door(r); return abs(c[0] - d[0]) + abs(c[1] - d[1])

    def round(self, r, piece, share=1.0, least=2):
        """Along every wall, as long as nothing is in the way: piece(number, place, whither, is it the end of its run) -> [(height, token)]."""
        n = 0
        for f, run in r.walls():
            if len(run) < least or self.rng.random() > share: continue
            todo = [run]
            while todo:
                q = todo.pop(); L = [(c[0], h, c[1], t, f) for i, c in enumerate(q) for h, t in piece(i, c, f, i in (0, len(q) - 1))]
                if L and self.put(r, L): n += len(q)
                elif len(q) > least: k = len(q) // 2; todo += [q[:k], q[k:]]
        return n

    def ring(self, r, what, least=4, up=1, skip=None):
        """A line of something right under the ceiling, all along the walls: what(number, place, whither) -> state."""
        top = self.level(r)
        if top < least or r.sloped: return
        for i, (c, f, b) in enumerate(self.edges(r)):
            v = r.ceil[c] - up
            if v < 2 or r.ceil[c] != top or not self.g.empty(c[0], r.y + v, c[1]) or not self.sound(b, r.y + v): continue
            s = what(i, c, f)
            if s: self.set(c[0], r.y + v, c[1], s)

    def coffers(self, r, line, cell=None, step=3, least=4):
        """A grid under a level ceiling, sunk panels between."""
        top = self.level(r)
        if top < least or r.sloped or len(r.S) < 20: return False
        x0, x1, z0, z1 = self.box(r); a, b = x0 + ((x1 - x0) % step) // 2, z0 + ((z1 - z0) % step) // 2; v = top - 1
        for x, z in r.S:
            if r.ceil[(x, z)] != top or not self.g.empty(x, r.y + v, z): continue
            on = (x - a) % step == 0 or (z - b) % step == 0; s = line if on else cell
            if s: self.set(x, r.y + v, z, s)
        return True

    def field(self, r, pat, margin=1, most=99, only=None):
        """Something laid on the middle of the floor, wherever nothing stands: pat(from the left, from the top, how wide, how deep) -> colour of the carpet or nothing."""
        S = {c for c in r.S if r.off[c] > margin} if only is None else only
        if not S: return
        if only is None and most < 40:                                      # a hall much longer (or broader) than one carpet: as many as lie in it side by side, a way left between them
            for k in (0, 1):
                a, b = min(c[k] for c in S), max(c[k] for c in S); n = round((b - a + 1) / (most + 2.5))
                if n >= 2:
                    w = (b - a + 1) / n
                    for i in range(n): self.field(r, pat, margin, most, {c for c in S if a + i * w + (i > 0) <= c[k] < a + (i + 1) * w - (i < n - 1) * .5} or None) if any(a + i * w + (i > 0) <= c[k] < a + (i + 1) * w - (i < n - 1) * .5 for c in S) else None
                    return
        xs, zs = [c[0] for c in S], [c[1] for c in S]; x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs); mx, mz = (x0 + x1) // 2, (z0 + z1) // 2; x0, x1, z0, z1 = max(x0, mx - most // 2), min(x1, mx + most // 2), max(z0, mz - most // 2), min(z1, mz + most // 2)
        for x, z in S:
            if not (x0 <= x <= x1 and z0 <= z <= z1) or (x, z) in r.busy or not self.g.empty(x, r.y, z) or not self.h.solid(x, r.y - 1, z) or not self.whole_floor(x, r.y - 1, z): continue
            s = pat(x - x0, z - z0, x1 - x0 + 1, z1 - z0 + 1)
            if s: self.set(x, r.y, z, s if '_' in s and not s.endswith(('gray', 'blue')) else s + '_carpet'); r.busy.add((x, z))

    def whole_floor(self, x, y, z): s = self.g.get(x, y, z) or ''; return not any(k in s for k in ('trapdoor', 'type=bottom', 'half=bottom', 'fence', '_wall', 'chain', 'lantern', 'pane', 'bars'))

    def crown(self, r, x, z, v, arm, lamp, cand=None, reach=1):
        """A wheel of light on its chain."""
        g = self.g; P = [(x + dx * q, z + dz * q) for dx, dz in DIRS.values() for q in range(1, reach + 1)]; E = [(x + dx * reach, z + dz * reach) for dx, dz in DIRS.values()]
        if any(c not in r.S or r.ceil[c] <= v + 1 for c in P) or not all(g.empty(a, r.y + q, b) for a, b in P + [(x, z)] for q in (v - 1, v, v + 1)): return False
        for q in range(v + 1, r.ceil[(x, z)]): self.set(x, r.y + q, z, 'chain[axis=y,waterlogged=false]')
        self.set(x, r.y + v, z, self.T['log'] + '[axis=y]'); self.set(x, r.y + v - 1, z, lamp)
        for a, b in P: self.set(a, r.y + v, b, arm)
        for a, b in E:
            self.set(a, r.y + v - 1, b, lamp)
            if cand: self.set(a, r.y + v + 1, b, cand)
        self.h.crowns.add((x, z)); return True

    def spots(self, r, every, near=1):
        """Places for lights, each a good way from the next, the middle of the room first."""
        out = []
        for c in sorted(r.S, key=lambda c: (-r.off[c], (c[0] * 7 + c[1] * 3) % 5, c)):
            if r.off[c] <= near and len(r.S) > 16: break
            if all(abs(c[0] - a) + abs(c[1] - b) >= every for a, b in out): out.append(c)
        return out

    def hang(self, r, c, v, lamp=None, line='chain[axis=y,waterlogged=false]'):
        x, z = c; top = r.ceil[c]; v = min(top - 1, v)
        if v < 2 or not all(self.g.empty(x, r.y + q, z) for q in range(2, top)): return False
        for q in range(v + 1, top): self.set(x, r.y + q, z, line)
        self.set(x, r.y + v, z, lamp or self.T['lamp'] + '[hanging=true,waterlogged=false]'); return True

    def stand(self, r, L, n, near=None, wall=None):
        """n small things ([(height, token)]) in the corners and beside what stands there."""
        done = 0; C = sorted(r.S - r.keep - r.busy - r.block, key=lambda c: (-sum((c[0] + dx, c[1] + dz) not in r.S for dx, dz in DIRS.values()), self.rng.random())); had = []
        for c in C:
            if done >= n: break
            if any(abs(c[0] - a) + abs(c[1] - b) < 5 for a, b in had) or r.off[c] > 2: continue
            if self.put(r, [(c[0], h, c[1], t) for h, t in L]): done += 1; had.append(c)
        return done

    def dim(self, r):
        """Where the lamps of the country do not reach there is light all the same (no monster is to be born in a parlour): a light that is not seen."""
        import interiors as I
        g = self.g; y = r.y; lit = [(x, z) for x, z in r.S for v in range(y, y + 8) if any(q in (g.get(x, v, z) or '') for q in I.In.LIT + ('bulb', 'sea_lantern'))]; lit += [(x, z) for x, z in r.S if any(q in (g.get(x, y - 1, z) or '') for q in ('bulb', 'froglight', 'glowstone', 'shroomlight', 'sea_lantern'))]
        for c in sorted(r.S, key=lambda c: (-r.off[c], c)):
            if any(abs(c[0] - a) + abs(c[1] - b) < 6 for a, b in lit): continue
            for v in (2, 1, 3):
                if v < r.ceil[c] and g.c.get((c[0], y + v, c[1])) in (None, I.AIR, 'minecraft:air'): g.set(c[0], y + v, c[1], 'light[level=13,waterlogged=false]'); lit.append(c); break

    def axis(self, r):
        """The long way of the room: 0 along x, 1 along z."""
        x0, x1, z0, z1 = self.box(r); return 0 if x1 - x0 >= z1 - z0 else 1

    def runner(self, r, edge, mid, half=1, uses=FINE):
        """A long carpet down the middle of a long hall."""
        x0, x1, z0, z1 = self.box(r); w, d = x1 - x0 + 1, z1 - z0 + 1
        if self.use_ not in uses or max(w, d) < 10 or max(w, d) < 1.4 * min(w, d) or min(w, d) < 5: return False
        ax = 0 if w >= d else 1; m = (z0 + z1) // 2 if ax == 0 else (x0 + x1) // 2
        wide = half == 1 and min(w, d) >= 9; rim = {'dark': 'light_gray', 'dark_ash': 'gray'}.get(self.h.n, 'white')     # in a wide hall five across: a pale border, a band, the colour down the middle, that leads the eye to the far end
        for x, z in r.S:
            k = (z if ax == 0 else x) - m
            if abs(k) <= half + wide and (x, z) not in r.busy and self.g.empty(x, r.y, z) and r.off[(x, z)] > 1 and self.whole_floor(x, r.y - 1, z): self.set(x, r.y, z, (rim if abs(k) > half else edge if abs(k) == half and half else mid) + '_carpet'); r.busy.add((x, z))
        return True

    use_ = ''; unfixed = False


class West(Manner):
    """Three hands: the tiled stove and the bench round the corner (Alsace), the open hearth (the coast), black and white tiles, maps and brass (Flanders)."""
    def __init__(self, h): super().__init__(h); self.way = 3 if self.castle else self.hand % 3

    def hearth(self): return ('kachel3|kachel4', 'mantel4|hearth|hearth3', 'delft5|delft3', 'mantel4|hearth')[self.way]

    def fixed(self, r, use):
        if self.way == 2 and use in ('hall', 'kitchen', 'tap', 'living', 'pass', 'study') and r.y <= 9:        # a floor of black and white
            n = {}
            for x, z in r.S: q = self.g.get(x, r.y - 1, z); n[q] = n.get(q, 0) + 1
            m = max(n, key=lambda q: n[q])
            if n[m] >= .6 * len(r.S) and m and not any(k in m for k in ('slab', 'stairs', 'dirt', 'gravel')):
                for x, z in r.S:
                    if self.g.get(x, r.y - 1, z) == m and (x, r.y - 1, z) not in r.fixed: self.set(x, r.y - 1, z, 'polished_diorite' if (x + z) % 2 else 'polished_deepslate')
        if self.way == 0 and use in ('living', 'hall', 'tap', 'solar', 'mess') or self.way == 3 and use in ('solar', 'royal'):
            for c, a, b in sorted(self.corners(r), key=lambda q: -self.far(r, q[0])):      # the bench round the corner, its table, a shelf with a candle over it
                fa, fb = facing(a), facing(b); P = lambda u, v: (c[0] + a[0] * u + b[0] * v, c[1] + a[1] * u + b[1] * v); L = [(*P(0, 0), 0, 'pl', fa)]
                L += [(*P(u, 0), 0, 'u', fb) for u in (1, 2, 3)] + [(*P(0, v), 0, 'u', fa) for v in (1, 2, 3)] + [(*P(2, 2), 0, 'fe', fa), (*P(2, 2), 1, 'k1', fa), (*P(3, 2), 0, 'su', fa), (*P(3, 2), 1, '~', fa), (*P(0, 0), 1, 'c1', fa), (*P(0, 0), 3, 'sl', fa)]
                if self.put(r, [(x, h, z, t, f) for x, z, h, t, f in L]): break

    def shell(self, r, use):
        if use in ROUGH: return
        if self.castle:                                                     # Neuschwanstein: wood to the breast, over it fields of painted wall in frames, a floor of red and white
            C = ('green_wool', 'blue_wool', 'red_wool')[(r.y // 6 + self.hand) % 3]                    # (one colour to a storey: a wall between two halls has but one)
            ax = lambda f: 'x' if f in ('north', 'south') else 'z'
            def fields(u, v, t, f):                                         # bays of six: a pier of oak, a round arch with a hollow under it, painted wall between; wood to the breast, a rail over it
                dado = lambda v, d, k: ('stripped_oak_log[axis=y]' if d in (3, 2) else 'dark_oak_planks') if v == 0 else 'stripped_oak_log[axis=%s]' % ax(f) if d < 2 else 'stripped_oak_log[axis=y]'
                if t >= 7 and v >= 5 and v < t - 1: d = abs(self.bay(u, 6)[0]); return 'stripped_oak_log[axis=%s]' % ax(f) if v == 5 else 'stripped_oak_log[axis=y]' if d == 3 else 'yellow_terracotta' if d == 2 or v in (6, t - 2) else C
                return self.relief(u, v, t, f, 6, 3, dado, 'stripped_oak_log[axis=y]', C, 'oak_stairs', 'stripped_oak_log[axis=%s]' % ax(f), flank='yellow_terracotta')
            if self.shown(use) and self.covers(r, 7) > .45: self.paint(r, fields); self.line(r, fields, 7, .05)
            if use in ('banquet', 'council', 'chapel', 'library', 'mess', 'kitchens', 'tap', 'throne'): self.lay(r, lambda x, z, o, a, b: 'stripped_oak_log[axis=x]' if o == 1 else 'red_terracotta' if (x + z) % 2 else 'polished_diorite')
            elif use in FINE: self.lay(r, lambda x, z, o, a, b: 'spruce_planks' if o == 1 else 'stripped_oak_log[axis=%s]' % ('x' if ((x // 2 + z // 2) % 2) else 'z'))                       # parquet
        elif use in ('living', 'bedroom', 'study', 'pass', 'school', 'library'): self.lay(r, lambda x, z, o, a, b: 'stripped_oak_log[axis=%s]' % ('x' if self.axis(r) == 0 else 'z') if self.way != 1 else 'oak_planks')
        else: self.lay(r, lambda x, z, o, a, b: ('bricks', 'bricks', 'red_terracotta')[(x + 2 * z) % 3] if self.way == 0 else 'stone_bricks' if (x * 3 + z * 5) % 7 else 'polished_andesite') if self.way < 2 and r.y <= 3 else None
        if not self.castle and not self.poor and (use in FINE or use in ('dorm', 'shop')): self.paint(r, self.stube); self.line(r, self.stube, 7, .2)

    def stube(self, u, v, t, f):
        """The walls of a house, each of the three in its way: a parlour boarded in pine with cupboards let into the boards; plaster between posts, shelves let into it; tiles to the breast and white wall."""
        ax = 'x' if f in ('north', 'south') else 'z'
        if self.way == 0: return self.relief(u, v, t, f, 4, 1, lambda v, d, k: 'stripped_spruce_log[axis=y]' if d == 2 else 'spruce_planks', 'stripped_spruce_log[axis=y]', 'spruce_planks', 'spruce_stairs', 'stripped_spruce_log[axis=%s]' % ax)
        if self.way == 2: return self.relief(u, v, t, f, 4, 1, lambda v, d, k: ('light_blue' if (u + v) % 2 else 'white') + '_glazed_terracotta[facing=%s]' % ('north', 'east', 'south', 'west')[(u + 2 * v) % 4], 'dark_oak_log[axis=y]', 'white_concrete', 'dark_oak_stairs', 'dark_oak_log[axis=%s]' % ax)
        return self.relief(u, v, t, f, 5, 3, lambda v, d, k: 'stone_bricks' if v == 0 else 'white_concrete', 'dark_oak_log[axis=y]', 'white_concrete', 'dark_oak_stairs', 'dark_oak_log[axis=%s]' % ax)

    def arcade(self, r):
        """Round arches on engaged columns along the walls of a great room."""
        for c, f, b in self.edges(r):
            u = c[0] if f in ('north', 'south') else c[1]; top = r.ceil[c]
            if u % 5 or top < 6 or not self.sound(b, r.y + 2): continue
            m = min(top - 2, 6)
            if not all(self.g.empty(c[0], r.y + v, c[1]) for v in range(m + 1)): continue
            if not self.put(r, [(c[0], 0, c[1], 'polished_diorite')] + [(c[0], v, c[1], 'polished_granite') for v in range(1, m)] + [(c[0], m, c[1], 'chiseled_quartz_block')]): continue
            for sd in (1, -1):
                k = DIRS[CW[f]]
                for i, h in ((1, m), (2, m + 1)):
                    q = (c[0] + k[0] * i * sd, c[1] + k[1] * i * sd)
                    if q in r.S and h < r.ceil[q] and self.g.empty(q[0], r.y + h, q[1]): self.set(q[0], r.y + h, q[1], 'smooth_quartz_stairs' + ST % (facing((-k[0] * sd, -k[1] * sd)), 'top') if i == 1 else 'smooth_quartz_slab' + HIGH)

    def ceiling(self, r, use):
        if self.castle and use in FINE and r.high >= 6 and len(r.S) >= 60: self.arcade(r)
        self.h.beams(r)

    def light(self, r, use):
        if self.castle and r.high >= 7 and use in FINE:                     # crowns of light, wide as a wagon wheel, gilt
            for c in self.spots(r, 11, 3)[:3]: self.crown(r, *c, min(r.ceil[c] - 2, 6), 'oak_fence', 'lantern[hanging=true,waterlogged=false]', 'candle[candles=4,lit=true,waterlogged=false]', 2) and self.set(c[0], r.y + min(r.ceil[c] - 2, 6), c[1], 'gold_block')
        self.h.lamp(r)

    def floor(self, r, use):
        c1, c2 = self.T['c1'], self.T['c2']
        if self.runner(r, 'yellow' if self.castle and c1 != 'yellow' else c2, c1): return
        if use not in ('living', 'bedroom', 'royal', 'solar', 'study', 'library', 'pass'): return
        if self.way == 0: self.field(r, lambda u, v, w, d: (c1, c2, 'light_gray', c2)[v % 4], 1 if len(r.S) < 30 else 2, 5)                       # a rag rug, stripe by stripe
        elif self.way == 2 and use in ('bedroom', 'royal', 'solar', 'library'): self.field(r, lambda u, v, w, d: 'blue' if min(u, v, w - 1 - u, d - 1 - v) == 0 or (u + v) % 4 == 0 else 'white', 2, 6)
        elif self.way == 1: self.field(r, lambda u, v, w, d: c1 if min(u, v, w - 1 - u, d - 1 - v) in (0, 2) else c2, 1 if len(r.S) < 30 else 2, 5)     # one ring in another
        elif self.way == 3: self.field(r, lambda u, v, w, d: 'yellow' if min(u, v, w - 1 - u, d - 1 - v) == 1 else c1 if (u + v) % 4 or min(u, v, w - 1 - u, d - 1 - v) == 0 else c2, 2, 7)


class Wa(Manner):
    """Nothing stands in the middle but a low table and its cushions; all else is at the edge and low."""
    want = .3

    def __init__(self, h):
        super().__init__(h)
        if self.castle: self.T['screen'] = ('dark_oak_log', 'KINPEKI', 'dark_oak_planks')

    @staticmethod
    def gold(u, v, t, f):
        """Screens of gold leaf in black frames; across four of them a green pine."""
        x = 'x' if f in ('north', 'south') else 'z'
        if u % 4 == 0 or v == 3 and t > 4: return 'dark_oak_log[axis=%s]' % ('y' if u % 4 == 0 else x)
        if v == 0: return 'dark_oak_planks'
        gold = 'stripped_bamboo_block[axis=y]'
        if v == 4 and t > 5 and u % 4: return 'dark_oak_trapdoor' + TR % (f, 'bottom', 'true')      # carved boards over the rail, set back from it
        if v > 3: return 'white_concrete' if t > 6 and v > 5 else gold
        k = u % 16
        if v == 2 and k in (1, 2, 3, 5, 6, 9, 10) or v == 1 and k in (6, 7, 11): return 'green_terracotta'
        return 'stripped_dark_oak_log[axis=y]' if v == 1 and k in (2, 5) else gold

    def fusuma(self, r):
        """As at Nijo: white paper toward the light, gold between room and room."""
        for c, f, b in self.edges(r):
            d = DIRS[f]; o = (b[0] - d[0], r.y, b[1] - d[1]); u = c[0] if d[0] == 0 else c[1]
            if o not in self.h.R or not self.roofed(*o): continue
            for v in range(min(4, r.ceil[c])):
                if 'white_stained_glass_pane' in (self.g.get(b[0], r.y + v, b[1]) or ''): self.set(b[0], r.y + v, b[1], self.gold(u, v, r.ceil[c], f) if u % 4 else 'stripped_bamboo_block[axis=y]')

    def doma(self, use): return use in WORK

    def shell(self, r, use):
        if (use in ('kitchens', 'store', 'granary', 'tack') if self.castle else self.doma(use) or use == 'mess'): return self.lay(r, lambda x, z, o, a, b: 'packed_mud') if r.y <= 3 and use != 'smithy' else None       # the floor of beaten earth
        if use in ('pass',): return self.lay(r, lambda x, z, o, a, b: 'stripped_spruce_log[axis=%s]' % ('x' if self.axis(r) == 0 else 'z'))
        def mats(x, z, o, a, b):                                            # mats, two by one, this way and that, a rim of boards where the room is wide
            if o == 1 and len(r.S) >= 50: return 'spruce_planks'
            if self.castle and len(r.S) >= 90 and (x % 6 == 0 or z % 6 == 0): return 'bamboo_mosaic'                             # (the bound edges of the mats: they part a great hall into bays of five)
            k = (x + z) % 4; return 'stripped_birch_log[axis=x]' if k < 2 and (x - z) % 4 in (0, 1, 2, 3) and ((x - z) // 2) % 2 == 0 else 'stripped_birch_log[axis=z]'
        self.lay(r, mats)
        if self.castle and use in FINE: self.fusuma(r)
        if (self.castle and use in FINE or self.rich and use in ('living', 'royal', 'banquet')) and self.covers(r, 7) > .7:
            gold = self.gold
            self.paint(r, gold); self.line(r, gold, 7, .05)
        elif not self.castle and not self.poor and use in FINE:
            def clay(u, v, t, f):                                           # a house in Kyoto: clay the colour of straw between posts, a rail at the head, white above it; here and there a shelf let in
                ax = 'x' if f in ('north', 'south') else 'z'
                return self.relief(u, v, t, f, 4, 1, lambda v, d, k: 'dark_oak_log[axis=y]' if d == 2 else 'spruce_planks' if v == 0 else 'packed_mud', 'dark_oak_log[axis=y]', 'packed_mud' if v < 3 else 'white_concrete', 'dark_oak_stairs', 'dark_oak_log[axis=%s]' % ax)
            self.paint(r, clay); self.line(r, clay, 7, .2)

    def ceiling(self, r, use):
        if self.castle and use in FINE and self.coffers(r, 'dark_oak_slab' + HIGH, None if self.hand % 2 else 'spruce_trapdoor' + TR % ('south', 'top', 'false')): return
        if self.doma(use) or use in ('hall', 'tap', 'mess', 'dorm', 'banquet'): self.h.beams(r, bracket=False)              # the great smoked beams over the earth floor; over mats a plain ceiling of thin battens
        elif self.level(r) >= 4 and not r.sloped:
            x0, x1, z0, z1 = self.box(r); ax = self.axis(r); v = self.level(r) - 1
            for x, z in r.S:
                if ((z - z0) if ax == 0 else (x - x0)) % 3 == 1 and r.ceil[(x, z)] == v + 1 and self.g.empty(x, r.y + v, z): self.set(x, r.y + v, z, 'dark_oak_trapdoor' + TR % ('south', 'top', 'false'))

    def fixed(self, r, use):
        if use in ('living', 'royal', 'solar', 'council', 'banquet', 'study', 'bedroom') and len(r.S) >= 20: self.h.against(r, 'toko4|tokonoma') and self.rng.random() < .7 and self.h.against(r, 'chigai4')
        if self.castle and use in FINE and len(r.S) >= 90 and not r.throne: self.zashiki(r)

    def zashiki(self, r):
        """The great halls of Nijo: nothing in them but what is carried in for the day. In every other bay of mats that is free: a low table and four cushions; a folding screen of gold with a lamp and a seat before it; a brazier
        with cushions about it; blossoms on a stand between two paper lamps."""
        fold = lambda f: 'bamboo_trapdoor' + TR % (f, 'bottom', 'true'); slab = 'dark_oak_slab[type=bottom,waterlogged=false]'; C = ('blue', 'green', 'red')[(r.y // 6 + self.hand) % 3] + '_carpet'; lamp = 'ochre_froglight[axis=y]'; n = self.rng.randrange(4)
        for bx in sorted({(x - 3) // 6 for x, _z in r.S}):
            for bz in sorted({(z - 3) // 6 for _x, z in r.S}):
                if (bx + bz) % 2: continue
                x, z = bx * 6 + 3, bz * 6 + 3; n += 1
                for q in range(4):
                    k = (n + q) % 4
                    if k == 0: L = [(x, 0, z, slab), (x, 1, z, 'c3'), (x + 1, 0, z, slab), (x + 1, 1, z, 'f1'), (x - 1, 0, z, C), (x + 2, 0, z, C), (x, 0, z - 1, C), (x + 1, 0, z - 1, C), (x, 0, z + 1, C), (x + 1, 0, z + 1, C)]
                    elif k == 1: L = [(x + i, v, z - 1 + (i == 0), fold('south')) for i in (-1, 0, 1) for v in (0, 1)] + [(x + 2, 0, z + 1, lamp), (x, 0, z + 1, C), (x - 2, 0, z + 1, slab), (x - 2, 1, z + 1, 'f2')]
                    elif k == 2: L = [(x, 0, z, 'polished_andesite_slab[type=bottom,waterlogged=false]'), (x, 1, z, 'ck')] + [(x + dx * 2, 0, z + dz * 2, C) for dx, dz in DIRS.values()] + [(x + dx, 0, z + dz, C) for dx, dz in ((1, 1), (-1, -1))]
                    else: L = [(x, 0, z, 'dark_oak_planks'), (x, 1, z, 'f1'), (x - 1, 0, z, lamp), (x + 1, 0, z, lamp), (x, 0, z + 2, C), (x - 1, 0, z + 2, C), (x + 1, 0, z + 2, C)]
                    if self.put(r, L): break

    def windows(self, r, use):
        for c, f, b in self.edges(r):                                       # a blind of reeds over the window, half let down
            if self.clear(b, r.y + 2) and self.g.empty(c[0], r.y + 2, c[1]) and r.ceil[c] >= 4 and use not in ROUGH: self.set(c[0], r.y + 2, c[1], 'bamboo_trapdoor' + TR % (f, 'top', 'true')) if self.hand % 3 == 0 and not self.castle else None

    def upper(self, r, use):
        if use in ('hall', 'kitchen', 'living', 'tap') and not getattr(self, 'god', 0):                    # one shelf for the house's god, high up
            for c, f, b in self.edges(r):
                u = DIRS[CW[f]]; Q = [(c[0] + u[0] * i, c[1] + u[1] * i) for i in range(3)]
                if all(q in r.S and r.ceil[q] >= 4 and all(self.g.empty(q[0], r.y + v, q[1]) for v in (2, 3)) and self.sound((q[0] - DIRS[f][0], q[1] - DIRS[f][1]), r.y + 2) for q in Q):
                    for i, q in enumerate(Q): self.set(q[0], r.y + 2, q[1], self.h.token('su', f)); self.set(q[0], r.y + 3, q[1], self.h.token(('c1', 'f1', 'c1')[i], f))
                    self.god = 1; break
        if use in WORK: self.h.shelves(r, use)

    def beds(self, r, use): self.h.dress(r, stand=False)

    def light(self, r, use):
        if self.doma(use): return self.h.lamp(r)
        n = 1 + len(r.S) // 45
        if self.castle and len(r.S) >= 40: self.stand(r, [(0, 'fe'), (1, 'c3')], n)
        else: self.stand(r, [(0, 'ochre_froglight[axis=y]'), (1, 'dark_oak_trapdoor' + TR % ('south', 'bottom', 'false'))], n)
        if use in ('tap', 'hall', 'mess', 'banquet'):
            for c in self.spots(r, 8, 2)[:3]: self.hang(r, c, 3)


class Heian(Manner):
    """One great room under a bare roof."""
    want = .34

    def shell(self, r, use):
        ax = 'x' if self.axis(r) == 0 else 'z'
        if use in (('kitchens',) if self.castle else WORK): return self.lay(r, lambda x, z, o, a, b: 'packed_mud') if r.y <= 2 and use != 'smithy' else None
        self.lay(r, lambda x, z, o, a, b: 'spruce_planks' if o == 1 or b % 5 == 4 else 'stripped_spruce_log[axis=%s]' % ax)       # long dark boards, polished
        def cloth(u, v, t, f):                                              # curtains hung before the walls, pale, with bands of purple; a blind of reeds over them
            if u % 6 == 0 and v <= 4: return 'stripped_spruce_log[axis=y]'
            if v == 0: return 'birch_planks'
            if v >= t - 1 or v > 3: return None if v > 3 else 'bamboo_mosaic'
            return ('white_wool', 'white_wool', 'purple_wool', 'white_wool', 'white_wool', 'red_wool' if self.castle else 'light_gray_wool')[u % 6] if v < 3 else 'bamboo_mosaic'
        if use in FINE and self.covers(r, 8) > .55: self.paint(r, cloth); self.line(r, cloth, 8, .1 if self.castle else .3)

    def ceiling(self, r, use):
        x0, x1, z0, z1 = self.box(r)                                        # round pillars in rows, a beam laid on them
        if min(x1 - x0, z1 - z0) >= 7 and r.high >= 4 and use not in ROUGH:
            a, b = x0 + 2 + (x1 - x0 - 4) % 4 // 2, z0 + 2 + (z1 - z0 - 4) % 4 // 2
            for x in range(a, x1 - 1, 4):
                for z in range(b, z1 - 1, 4):
                    if (x, z) in r.S and r.off[(x, z)] >= 3 and r.off[(x, z)] <= 4 and all(self.g.empty(x, r.y + v, z) for v in range(r.ceil[(x, z)])): self.put(r, [(x, v, z, 'stripped_spruce_log[axis=y]') for v in range(r.ceil[(x, z)])])
        elif r.high >= 4: self.h.beams(r, bracket=False)

    def fixed(self, r, use):
        n = len(r.S)
        if use in ('royal', 'bedroom', 'living', 'solar', 'throne') and r.high >= 4 and n >= 40: self.h.middle(r, 'michoM4')
        if use in ('living', 'hall', 'study', 'council', 'solar', 'royal', 'banquet', 'pass', 'library') and n >= 24:
            for _ in range(1 + n // 60): self.h.middle(r, self.rng.choice(['okid4', 'okid3', 'okid4']))
            for _ in range(1 + n // 70): self.h.middle(r, self.rng.choice(['kichoM4', 'kichoM3', 'byobuM4']))

    def windows(self, r, use):
        for c, f, b in self.edges(r):                                       # the upper half of the lattice swung in and hooked to the ceiling
            if self.clear(b, r.y + 1) and r.ceil[c] >= 4 and self.g.empty(c[0], r.y + 2, c[1]): self.set(c[0], r.y + 2, c[1], 'dark_oak_trapdoor' + TR % (f, 'top', 'false'))

    def upper(self, r, use):
        if use in ROUGH: return self.h.shelves(r, use)
        self.ring(r, lambda i, c, f: 'bamboo_trapdoor' + TR % (f, 'top', 'true'), 3)                           # blinds, rolled up, all round

    def beds(self, r, use): self.h.dress(r, stand=False)

    def light(self, r, use):
        if use in WORK: return self.h.lamp(r)
        self.stand(r, [(0, 'fe'), (1, 'c1')], 2 + len(r.S) // 40)


class Kara(Manner):
    """A middle line, and all on either side of it alike."""
    want = .3
    BEAM = ('dark_prismarine', 'blue_concrete', 'blue_concrete', 'yellow_concrete', 'blue_concrete', 'blue_concrete', 'dark_prismarine', 'green_concrete')

    def shell(self, r, use):
        if self.castle and use in FINE: self.lay(r, lambda x, z, o, a, b: 'stone_bricks' if o == 1 else 'polished_andesite' if (x // 2 + z // 2) % 2 else 'smooth_stone')
        else: self.lay(r, lambda x, z, o, a, b: 'stone_bricks' if o == 1 else 'smooth_stone')
        ax = lambda f: 'x' if f in ('north', 'south') else 'z'
        if self.castle and self.shown(use):                                 # the palace: red wall in frames of gold, round windows let into it with a jar in each
            def red(u, v, t, f):
                d = abs(self.bay(u, 6)[0])
                if v >= 5 and v < t - 1: return self.BEAM[(u + v) % 8] if v == 5 else 'stripped_mangrove_log[axis=y]' if d == 3 else 'red_concrete'
                return self.relief(u, v, t, f, 6, 3, lambda v, d, k: 'smooth_stone' if v == 0 else 'stripped_mangrove_log[axis=y]' if d == 3 else 'yellow_terracotta' if d == 2 else 'red_concrete', 'stripped_mangrove_log[axis=y]', 'yellow_terracotta' if d == 2 else 'red_concrete', 'mangrove_stairs', 'yellow_terracotta', kind='moon', low=2 if t < 7 else 1)
            if self.covers(r, 7) > .4: self.paint(r, red); self.line(r, red, 7, .05)
        if use in WORK or self.castle: return
        # grey brick without, white paper and red posts within
        white = lambda u, v, t, f: self.relief(u, v, t, f, 5, 3 if t > 4 else 1, lambda v, d, k: 'mangrove_planks' if v == 0 else 'white_concrete', 'stripped_mangrove_log[axis=y]', 'white_concrete', 'mangrove_stairs', 'stripped_mangrove_log[axis=%s]' % ax(f), kind='moon')
        self.paint(r, white); self.line(r, white, 6)

    def painted(self, r):
        """The beams painted in blue and green with gold, as in the palace: every log laid under this ceiling."""
        ax = self.axis(r)
        for x, z in r.S:
            for v in range(2, r.ceil[(x, z)]):
                s = self.g.get(x, r.y + v, z) or ''
                if 'mangrove_log[axis=' in s and 'axis=y' not in s: self.set(x, r.y + v, z, self.BEAM[(z if ax == 0 else x) % 8])

    def ceiling(self, r, use):
        if self.castle and use in FINE and self.coffers(r, 'mangrove_slab' + HIGH, 'warped_trapdoor' + TR % ('south', 'top', 'false'), 3): return
        self.h.beams(r)
        if use in FINE and (self.rich or self.hand % 3 == 0): self.painted(r)

    def fixed(self, r, use):
        if use not in ('hall', 'living', 'council', 'banquet', 'solar', 'royal', 'study', 'school', 'chapel', 'throne', 'tap', 'library'): return
        d = self.door(r); best = []                                         # the wall across from the door, its middle
        for f, run in r.walls():
            if len(run) < 5: continue
            m = len(run) // 2; c = run[m]; v = DIRS[f]; dist = (d[0] - c[0]) * v[0] + (d[1] - c[1]) * v[1]; best.append((dist + len(run) * .3, f, run, m))
        for _s, f, run, m in sorted(best, key=lambda q: -q[0]):
            u, v = DIRS[CW[f]], DIRS[f]; c = run[m]; P = lambda a, b: (c[0] + u[0] * a + v[0] * b, c[1] + u[1] * a + v[1] * b); L = []
            for a in range(-2, 3): L += [(*P(a, 0), 0, 'fe' if abs(a) == 2 else 'su', f), (*P(a, 0), 1, {0: 'c3', 1: '^', 2: 'ls'}[abs(a)], f)]
            L += [(*P(s, 0), 2, 'b1', f) for s in (-1, 1)] + [(*P(0, 0), 2, 'b2', f)]
            L2 = [(*P(0, 1), 0, 'su', f), (*P(0, 1), 1, '~', f), (*P(-1, 1), 0, 'u', f), (*P(1, 1), 0, 'u', f)]
            if self.put(r, [(x, h, z, t, ff) for x, z, h, t, ff in L + L2]) or self.put(r, [(x, h, z, t, ff) for x, z, h, t, ff in L]):
                x0, x1, z0, z1 = self.box(r); wide = (x1 - x0 if v[0] == 0 else z1 - z0) // 2     # rows of chairs on either hand, a small table between each two
                k = min(wide, 6)
                while k >= 3 and (P(-k, 3) not in r.S or P(k, 3) not in r.S): k -= 1
                if k >= 3:
                    for b in range(3, 14, 3):
                        for s in (-1, 1):
                            fs = facing((-u[0] * s, -u[1] * s)); G = [(*P(s * k, b), 0, 'u', fs), (*P(s * k, b + 1), 0, 'fe', fs), (*P(s * k, b + 1), 1, 'c1' if b % 2 else 'k1', fs), (*P(s * k, b + 2), 0, 'u', fs)]
                            self.put(r, [(x, h, z, t, ff) for x, z, h, t, ff in G])
                if self.rich and v[0] is not None:                          # a long carpet from the door to the table, in the palace
                    for b in range(2, 26):
                        for a in (-1, 0, 1):
                            q = P(a, b)
                            if q in r.S and q not in r.busy and self.g.empty(q[0], r.y, q[1]) and self.whole_floor(q[0], r.y - 1, q[1]): self.set(q[0], r.y, q[1], ('yellow' if a else 'red') + '_carpet'); r.busy.add(q)
                return

    def windows(self, r, use): pass

    def upper(self, r, use):
        if use in WORK: return self.h.shelves(r, use)
        self.ring(r, lambda i, c, f: 'mangrove_trapdoor' + TR % (f, 'top', 'true'), 3)                         # a carved valance

    def light(self, r, use):
        if use in WORK: return self.h.lamp(r)
        x0, x1, z0, z1 = self.box(r); cx, cz = (x0 + x1) // 2, (z0 + z1) // 2; n = 0
        for k in range(0, 40, 6):
            for s in ((0, 0),) if k == 0 else ((k, 0), (-k, 0)) if self.axis(r) == 0 else ((0, k), (0, -k)):
                c = (cx + s[0], cz + s[1])
                if c not in r.S: continue
                v = min(r.ceil[c] - 2, 4); Q = [(c[0] + dx, c[1] + dz, f) for f, (dx, dz) in DIRS.items()]
                if v >= 3 and all((x, z) in r.S and self.g.empty(x, r.y + v, z) for x, z, _f in Q) and all(self.g.empty(c[0], r.y + q, c[1]) for q in range(v, r.ceil[c])):      # a palace lantern: light in a frame of red wood
                    for q in range(v + 1, r.ceil[c]): self.set(c[0], r.y + q, c[1], 'chain[axis=y,waterlogged=false]')
                    self.set(c[0], r.y + v, c[1], 'shroomlight')
                    for x, z, f in Q: self.set(x, r.y + v, z, 'mangrove_trapdoor' + TR % (f, 'bottom', 'true'))
                    n += 1
                else: n += self.hang(r, c, 3)


class Sand(Manner):
    """Shoes off at the door: the floor is all carpet, one sits along the walls."""
    want = .3
    GLASS = ('red', 'blue', 'yellow', 'green', 'white', 'blue', 'red', 'orange')

    def shell(self, r, use):
        if use in ROUGH: return
        self.lay(r, (lambda x, z, o, a, b: 'light_blue_glazed_terracotta[facing=%s]' % ('north', 'east', 'west', 'south')[x % 2 + 2 * (z % 2)] if o == 1 else 'smooth_quartz' if (x % 6) * (z % 6) else 'cut_sandstone') if self.castle else lambda x, z, o, a, b: 'smooth_sandstone' if o == 1 else 'terracotta' if (x + z) % 2 else 'white_terracotta')
        if use in FINE:                                                     # windows of coloured glass (orosi)
            for c, f, b in self.edges(r):
                for v in range(1, min(r.ceil[c], 8)):
                    s = self.g.get(b[0], r.y + v, b[1]) or ''
                    if 'stained_glass_pane' in s: self.g.c[(b[0], r.y + v, b[1])] = s.replace(s.split('_stained')[0].split(':')[-1], self.GLASS[(b[0] + b[1] + 3 * v) % 8], 1)
        def niches(u, v, t, f):                                             # a wall of arched niches: a pier, two places with a shelf and an arch over them
            k = u % 3; r_ = CW[f]; plus = facing((abs(DIRS[r_][0]), abs(DIRS[r_][1])))
            if v == 0: return 'cut_sandstone'
            if v == 5 and t >= 8 and k: return self.hollow('smooth_sandstone')                                   # a second, lower row over the first
            if v == 6 and t >= 8 and k and not self.flat: return 'smooth_sandstone_stairs' + ST % (OPP[plus] if k == 1 else plus, 'top')
            if v == t - 1 and t > 5: return 'chiseled_sandstone' if k == 0 else 'cut_sandstone'
            if k == 0: return 'chiseled_sandstone' if v == 3 else 'smooth_sandstone'
            if v in (1, 2): return None
            if v == 3 and t > 3: return 'smooth_sandstone_stairs' + ST % (OPP[plus] if k == 1 else plus, 'top')
            return 'smooth_sandstone'
        if self.shown(use):
            self.paint(r, niches); self.line(r, niches, 6, .0 if self.rich else .3)
            for x, z in list(r.niche): self.set(x, r.y + 1, z, self.h.token(self.rng.choice(['^', 'po', 'c1', 'f1', 'ls', 'plate2', 'c3', '^']), 'south')) if self.g.empty(x, r.y + 1, z) and self.rng.random() < .8 else None

    def ceiling(self, r, use):
        if use in ROUGH: return self.h.beams(r)
        st, sl = 'smooth_sandstone_stairs', 'smooth_sandstone_slab'
        self.ring(r, lambda i, c, f: st + ST % (OPP[f], 'top'), 5)                                   # little vaults that carry the ceiling over the wall: two courses where it is high enough
        if self.level(r) >= 6: self.ring(r, lambda i, c, f: sl + HIGH if (c[0] + c[1]) % 2 else st + ST % (OPP[f], 'top'), 6, 2)
        if self.castle and self.level(r) >= 6 and use in FINE:
            for c, a, b in self.corners(r):
                q = (c[0] + a[0], c[1] + b[1])
                if q in r.S and self.g.empty(q[0], r.y + r.ceil[q] - 1, q[1]): self.set(q[0], r.y + r.ceil[q] - 1, q[1], st + ST % (facing((-a[0], 0)), 'top'))

    def fixed(self, r, use):
        n = len(r.S)
        if use in ('banquet', 'solar', 'bath', 'council', 'tap') and n >= 60 and r.y <= 6: self.h.middle(r, 'pool5|pool3')
        if use in ('living', 'hall', 'tap', 'banquet', 'council', 'royal', 'solar', 'study', 'pass'):
            W = [w for w in (self.T['c1'], self.T['c2'], 'white')]; k = self.rng.randrange(3)
            def seat(i, c, f, end):
                if i % 5 == 4: return [(0, 'us'), (1, self.rng.choice(['^', 'f1', 'plate2', 'c1', '~']))]
                return [(0, 'jungle_stairs' + ST % (OPP[f], 'bottom'))] if i % 5 in (1, 2) else [(0, W[(i + k) % 3] + '_wool')]
            self.round(r, seat, .7 if use not in ('study', 'hall') else .5, 3)

    def windows(self, r, use):
        for c, f, b in self.edges(r):                                       # turned wood beside every window
            if not (self.clear(b, r.y + 1) or self.clear(b, r.y + 2)) or use in ROUGH: continue
            for s in (1, -1):
                q = (c[0] + DIRS[CW[f]][0] * s, c[1] + DIRS[CW[f]][1] * s); w = (q[0] - DIRS[f][0], q[1] - DIRS[f][1])
                if q in r.S and self.g.empty(q[0], r.y + 2, q[1]) and self.sound(w, r.y + 2) and r.ceil[q] >= 3: self.set(q[0], r.y + 2, q[1], self.h.token('tv', f))

    def upper(self, r, use):
        if use in ROUGH: return self.h.shelves(r, use)
        for f in DIRS:                                                      # a row of niches at the height of the head: a pier, a shelf with something on it, a pier
            E = [(c, b) for c, ff, b in self.edges(r) if ff == f]
            for c, b in E:
                k = (c[0] if f in ('north', 'south') else c[1]) % 3
                if r.ceil[c] < 4 or not all(self.g.empty(c[0], r.y + v, c[1]) and self.sound(b, r.y + v) for v in (2, 3)): continue
                if k == 0: self.set(c[0], r.y + 2, c[1], 'cut_sandstone_slab' + HIGH); self.set(c[0], r.y + 3, c[1], 'smooth_sandstone_stairs' + ST % (OPP[f], 'top'))
                else:
                    self.set(c[0], r.y + 2, c[1], 'smooth_sandstone_slab' + HIGH)
                    if k == 1: self.set(c[0], r.y + 3, c[1], self.h.token(self.rng.choice(['^', 'ls', 'c1', 'f1', 'c3']), f))

    def floor(self, r, use):
        if use in WORK or use == 'bath': return
        c1, c2 = self.T['c1'], self.T['c2']; w3 = 'white' if c2 != 'white' else 'yellow'; h = self.hand % 3
        def pat(u, v, w, d):
            e = min(u, v, w - 1 - u, d - 1 - v)
            if e == 0: return c1
            if e == 1 and min(w, d) >= 6: return c2 if (u + v) % 2 else w3
            m = abs(u - (w - 1) / 2) + abs(v - (d - 1) / 2)
            if h == 0: return w3 if m < 1.6 else c2 if m < 3.1 else c1                          # a medallion
            if h == 1: return c2 if (u // 2 + v // 2) % 2 else c1                                  # a garden in beds
            return w3 if (u - v) % 6 == 0 or (u + v) % 6 == 0 else c1                             # a net
        self.field(r, pat, 1, 13)

    def light(self, r, use):
        if use in ROUGH: return self.h.lamp(r)
        for c in self.spots(r, 11, 2)[:4]:                                   # lamps in a cluster, each on a chain of its own length
            top = r.ceil[c]
            for i, (dx, dz) in enumerate(((0, 0), (1, 0), (0, 1), (-1, -1))):
                q = (c[0] + dx, c[1] + dz)
                if q in r.S and (i == 0 or top >= 5): self.hang(r, q, (3, 4, 5, 3)[i] if top >= 5 else 3)
        self.stand(r, [(0, 'ls')], 1 + len(r.S) // 60)


class Terra(Manner):
    """All of one stuff: the bench, the hearth, the shelves grow out of the wall. Earth without, white within, black beams."""
    want = .3

    def shell(self, r, use):
        if self.castle and len(r.S) >= 40: self.lay(r, lambda x, z, o, a, b: 'smooth_red_sandstone' if o == 1 else 'terracotta' if x % 5 == 0 and z % 5 == 0 else 'mud_bricks' if x % 5 == 0 or z % 5 == 0 else 'packed_mud')      # (stamped earth in fields between courses of brick: a hundred places of bare earth were a brown nothing)
        else: self.lay(r, lambda x, z, o, a, b: 'packed_mud' if (x * 5 + z * 7) % 13 else 'mud_bricks')
        def white(u, v, t, f):                                              # hollows in the white wall for jars and candles, a lintel of wood over each; along the breast steps in red and ochre, as the Pueblos paint them
            k, whole = self.bay(u, 4); T = self.tall; low = 2 if T > 3 else 1; top_ = low + 1 if T >= 5 else low
            if k == 0 and whole and low <= v <= top_ and T >= 3: return self.hollow('white_terracotta')
            if whole and abs(k) <= 1 and v == top_ + 1 and v < T: return 'dark_oak_log[axis=%s]' % ('x' if f in ('north', 'south') else 'z')
            if v == 1 and T > 3 and self.castle: return ('red_terracotta', 'orange_terracotta', 'yellow_terracotta', 'orange_terracotta')[u % 4]
            return self.plaster(u, v)
        plain = lambda u, v, t, f: 'packed_mud' if v == 0 else 'light_blue_concrete' if v == 1 and self.hand % 3 == 1 else 'brown_terracotta' if v == 1 and self.hand % 3 == 2 else 'white_terracotta'
        self.plaster = lambda u, v: plain(u, v, 0, '')
        if use in ROUGH: return
        self.paint(r, white); self.line(r, white, 5, .1)

    def ceiling(self, r, use):
        ax = 1 - self.axis(r)
        for x, z in r.S:                                                    # beams, round, one beside another
            v = r.ceil[(x, z)] - 1
            if (z if ax == 0 else x) % 2 == 0 and v >= (3 if self.level(r) != 3 else 2) and self.g.empty(x, r.y + v, z): self.set(x, r.y + v, z, 'dark_oak_log[axis=%s]' % ('x' if ax == 0 else 'z'))

    def fixed(self, r, use):
        if use in ('living', 'hall', 'tap', 'banquet', 'council', 'royal', 'solar', 'bedroom', 'mess') and self.h.fires > 0:
            for c, a, b in sorted(self.corners(r), key=lambda q: -self.far(r, q[0])):      # the fireplace in the corner, round like a hive
                fa, fb = facing(a), facing(b); P = lambda u, v: (c[0] + a[0] * u + b[0] * v, c[1] + a[1] * u + b[1] * v); m = 'mud_bricks'; top = r.ceil[c]
                L = [(*P(0, 0), 0, 'packed_mud', fa), (*P(1, 0), 0, 'packed_mud', fa), (*P(0, 1), 0, 'packed_mud', fa), (*P(1, 1), 0, 'fi', fb), (*P(2, 0), 0, 'mud_brick_stairs' + ST % (facing((-a[0], 0)), 'bottom'), fa), (*P(0, 2), 0, 'mud_brick_stairs' + ST % (facing((0, -b[1])), 'bottom'), fa)]
                L += [(*P(1, 0), 1, 'packed_mud', fa), (*P(0, 1), 1, 'packed_mud', fa), (*P(0, 0), 1, 'packed_mud', fa), (*P(1, 1), 2, 'mud_brick_slab' + HIGH, fa), (*P(1, 0), 2, 'packed_mud', fa), (*P(0, 1), 2, 'packed_mud', fa)] + [(*P(0, 0), v, 'packed_mud', fa) for v in range(2, top)]
                if top >= 4 and self.put(r, [(x, h, z, t, f) for x, z, h, t, f in L if h < r.ceil.get((x, z), 0)]): self.h.fires -= 1; break
        if use in ('living', 'hall', 'tap', 'banquet', 'council', 'royal', 'solar', 'bedroom', 'pass', 'mess', 'school'):
            C = [q for q in ('yellow', 'orange', 'red', 'white', 'brown')]; k = self.rng.randrange(5)
            def seat(i, c, f, end):
                if i % 6 == 5: return [(0, 'mud_bricks'), (1, self.rng.choice(['^', 'c1', 'f1', 'c3', '~']))]
                return [(0, 'packed_mud')] + ([(1, C[(i // 6 + k) % 5] + '_carpet')] if i % 6 in (1, 2, 3) else [])
            self.round(r, seat, .75, 3)

    def beds(self, r, use): self.h.dress(r, stand=False)

    def windows(self, r, use): pass

    def upper(self, r, use):
        if use in ROUGH: return self.h.shelves(r, use)
        n = 0
        for c, f, b in self.edges(r):
            if r.ceil[c] < 4 or not all(self.g.empty(c[0], r.y + v, c[1]) and self.sound(b, r.y + v) for v in (2, 3)): continue
            k = (c[0] * 5 + c[1] * 3 + self.hand) % 9
            if k == 0: self.set(c[0], r.y + 2, c[1], 'mud_brick_slab' + HIGH); self.set(c[0], r.y + 3, c[1], self.h.token(self.rng.choice(['po', 'c1', 'f1', '^']), f))
            elif k == 4 and n < 5 and self.g.get(c[0], r.y + r.ceil[c], c[1]) and r.ceil[c] >= 4:                # a string of red peppers from the beam
                v = r.ceil[c] - 1
                while v > 2 and not self.g.empty(c[0], r.y + v, c[1]): v -= 1
                if v >= 2:
                    if v >= 3: self.set(c[0], r.y + v, c[1], 'weeping_vines_plant')
                    self.set(c[0], r.y + v - (1 if v >= 3 else 0), c[1], 'weeping_vines[age=25]'); n += 1

    def floor(self, r, use):
        if use not in ('living', 'bedroom', 'royal', 'solar', 'council', 'pass', 'study', 'banquet', 'tap'): return
        P = [('red', 'red', 'orange', 'yellow', 'orange'), ('brown', 'white', 'brown', 'orange', 'orange'), ('orange', 'yellow', 'red', 'yellow', 'orange')][self.hand % 3]
        if self.castle and len(r.S) >= 60:                                  # a great weaving as the Pueblos make them: diamonds in steps, one within another, a dark border with a broken line in it
            Q = [('red', 'brown', 'white', 'red', 'orange'), ('brown', 'white', 'red', 'orange', 'brown'), ('orange', 'brown', 'yellow', 'red', 'white')][(self.hand + r.y // 5 + len(r.S)) % 3]
            def dia(u, v, w, d):
                if min(u, v, w - 1 - u, d - 1 - v) == 0: return 'brown' if (u + v) % 4 else 'white'
                a, b = abs(2 * u - (w - 1)) // 2, abs(2 * v - (d - 1)) // 2; a, b = (a % 5, b) if w > d + 3 else (a, b % 5) if d > w + 3 else (a, b); return Q[(a + b // 2 * 2) % 5]
            return self.field(r, dia, 2, 11)
        self.field(r, lambda u, v, w, d: P[(v if w >= d else u) % 5], 2, 5)                          # a blanket in stripes

    def light(self, r, use):
        if use in ROUGH: return self.h.lamp(r)
        self.stand(r, [(0, 'ls')], 1 + len(r.S) // 40)
        if len(r.S) >= 60:
            for c in self.spots(r, 10, 2)[:3]: self.hang(r, c, 3)


class Snow(Manner):
    """The stove by the door, the table under the holy corner across the room, a bench and a shelf all the way round."""
    want = .3

    def shell(self, r, use):
        if use in ROUGH: return
        ax = 'x' if self.axis(r) == 0 else 'z'
        if not self.castle: return self.lay(r, lambda x, z, o, a, b: 'stripped_birch_log[axis=%s]' % ax)                 # broad pale boards between walls of log
        self.lay(r, lambda x, z, o, a, b: 'spruce_planks' if o == 1 else ('red_terracotta', 'yellow_terracotta')[(x // 2 + z // 2) % 2] if use in ('banquet', 'council', 'throne', 'chapel') else 'stripped_birch_log[axis=%s]' % ('x' if (x // 2 + z // 2) % 2 else 'z'))
        def flowers(u, v, t, f):                                            # the Terem: arches with a hollow under each, roundels of flowers from the bench to the vault, borders of red and gold
            d, whole = self.bay(u, 7); d = abs(d); a = 3 if self.tall <= 5 else 4
            if whole and self.tall >= 4 and d <= 2 and 2 <= v <= a + 1 and v < t - 1:
                if d <= 1 and v < a: return self.hollow('red_terracotta')
                if v == a and d <= 1: return self.hollow('red_terracotta') if d == 0 else 'red_terracotta' if self.flat else 'brick_stairs' + ST % (('east' if f in ('north', 'south') else 'south') if self.bay(u, 7)[0] > 0 else ('west' if f in ('north', 'south') else 'north'), 'top')
                if d == 2 or v == a + 1 and d <= 1: return 'red_terracotta' if (u + v) % 2 else 'yellow_terracotta'
            if v == 0: return 'red_terracotta'
            if v == 1 or v == t - 1: return 'yellow_terracotta' if u % 2 else 'red_terracotta'
            if u % 7 == 0: return 'red_terracotta'
            k = ('north', 'east', 'west', 'south')[(u % 2) + 2 * (v % 2)]; return ('orange' if (u // 7) % 2 else 'lime' if use in ('library', 'study') else 'red') + '_glazed_terracotta[facing=%s]' % k
        if self.shown(use) and self.covers(r, 7) > .45: self.paint(r, flowers); self.line(r, flowers, 7, .05)

    def ceiling(self, r, use):
        if self.castle and use in FINE:                                     # the Terem: low painted vaults: courses that close in from the walls
            self.ring(r, lambda i, c, f: 'birch_stairs' + ST % (OPP[f], 'top') if (c[0] + c[1]) % 3 else 'bricks', 4)
            if self.level(r) >= 5: self.ring(r, lambda i, c, f: 'brick_stairs' + ST % (OPP[f], 'top') if (c[0] + c[1]) % 3 == 0 else None, 5, 2)
        ax = self.axis(r); x0, x1, z0, z1 = self.box(r); m = (z0 + z1) // 2 if ax == 0 else (x0 + x1) // 2; L = (m,) if (z1 - z0 if ax == 0 else x1 - x0) < 11 else (m - 3, m + 3)
        for x, z in r.S:                                                    # one great beam down the middle carries the whole ceiling
            v = r.ceil[(x, z)] - 1
            if (z if ax == 0 else x) in L and v >= 2 and self.g.empty(x, r.y + v, z): self.set(x, r.y + v, z, 'spruce_log[axis=%s]' % ('x' if ax == 0 else 'z'))

    def fixed(self, r, use):
        if use not in ('living', 'hall', 'tap', 'mess', 'solar', 'banquet', 'council', 'royal', 'school', 'pass'): return
        C = sorted(self.corners(r), key=lambda q: self.far(r, q[0])); stove = None
        if self.h.fires > 0 and use != 'pass':
            for c, a, b in C:
                for a, b in ((a, b), (b, a)):
                    fb = facing(b); P = lambda u, v: (c[0] + a[0] * u + b[0] * v, c[1] + a[1] * u + b[1] * v); top = r.ceil[c]
                    if self.castle: L = [(*P(u, v), h, ('light_blue_glazed_terracotta' if (u + v + h) % 2 else 'white_glazed_terracotta') + '[facing=%s]' % fb, fb) for u in (0, 1) for v in (0,) for h in range(1, top)] + [(*P(0, 0), 0, 'white_terracotta', fb), (*P(1, 0), 0, 'fi', fb), (*P(2, 0), 0, 'us', fb), (*P(2, 0), 1, 'c3', fb)]
                    else:
                        L = [(*P(u, v), h, 'white_terracotta', fb) for u in range(3) for v in range(3) for h in (0, 1) if (u, v) not in ((1, 2),)] + [(*P(1, 2), 0, 'fi', fb), (*P(1, 2), 1, 'diorite_stairs' + ST % (OPP[fb], 'top'), fb)]
                        L += [(*P(u, v), 2, 'white_terracotta' if v == 2 and u != 1 else self.T['c1'] + '_carpet' if u + v else 'white_carpet', fb) for u in range(3) for v in range(3) if (u, v) not in ((0, 0),) and v < 2] + [(*P(0, 0), h, 'white_terracotta', fb) for h in range(2, top)] + [(*P(3, 0), 0, 'us', fb), (*P(3, 0), 1, 'po', fb)]
                    if top >= 3 and self.put(r, [(x, h, z, t, f) for x, z, h, t, f in L if h < r.ceil.get((x, z), 0)]): stove = c; self.h.fires -= 1; break
                if stove: break
        far = sorted((q for q in C if q[0] != stove), key=lambda q: -(abs(q[0][0] - (stove or self.door(r))[0]) + abs(q[0][1] - (stove or self.door(r))[1])))
        for c, a, b in far[:2]:                                             # the red corner
            fa, fb = facing(a), facing(b); P = lambda u, v: (c[0] + a[0] * u + b[0] * v, c[1] + a[1] * u + b[1] * v)
            L = [(*P(0, 0), 0, 'us', fa), (*P(0, 0), 1, 'c3', fa)] + [(*P(u, 0), 0, 'u', fb) for u in (1, 2, 3)] + [(*P(0, v), 0, 'u', fa) for v in (1, 2, 3)] + [(*P(u, v), 0, 'su', fa) for u in (2, 3) for v in (2, 3)] + [(*P(2, 2), 1, 'bw', fa), (*P(3, 2), 1, '~', fa), (*P(2, 3), 1, '~', fa)]
            if r.ceil[c] >= 4: L += [(*P(0, 0), 2, 'birch_slab' + HIGH, fa), (*P(0, 0), 3, 'c1', fa)]
            if self.put(r, [(x, h, z, t, f) for x, z, h, t, f in L]): break
        self.round(r, lambda i, c, f, end: [(0, 'us')] + ([(1, self.rng.choice(['^', '~', 'k1', 'c1']))] if i % 4 == 2 else []), .6, 3)

    def windows(self, r, use):
        for c, f, b in self.edges(r):                                       # a carved frame on either hand
            if not self.clear(b, r.y + 1) and not self.clear(b, r.y + 2) or use in ROUGH: continue
            for s in (1, -1):
                q = (c[0] + DIRS[CW[f]][0] * s, c[1] + DIRS[CW[f]][1] * s); w = (q[0] - DIRS[f][0], q[1] - DIRS[f][1])
                if q in r.S and self.g.empty(q[0], r.y + 2, q[1]) and self.sound(w, r.y + 2) and not self.clear(w, r.y + 2): self.set(q[0], r.y + 2, q[1], 'birch_trapdoor' + TR % (f, 'bottom', 'true'))

    def upper(self, r, use):
        if use in ROUGH: return self.h.shelves(r, use)
        v = 3 if r.high >= 5 else 2
        for i, (c, f, b) in enumerate(self.edges(r)):                       # one shelf round the whole room, plates and jugs on it
            if r.ceil[c] < v + 2 or not all(self.g.empty(c[0], r.y + q, c[1]) for q in (v, v + 1)) or not self.sound(b, r.y + v): continue
            self.set(c[0], r.y + v, c[1], 'birch_slab' + HIGH)
            if i % 3 != 1 and self.rng.random() < .55: self.set(c[0], r.y + v + 1, c[1], self.h.token(self.rng.choice(['plate1', 'f1', 'c1', '^', 'plate1', 'plate2', 'f2']), f))

    def floor(self, r, use):
        if use in WORK or use == 'bath': return
        ax = self.axis(r); c1 = self.T['c1']; P = (c1, 'white', c1) if self.hand % 2 else (c1, c1, 'light_gray', 'white', 'light_gray')
        def pat(u, v, w, d):                                                # runners, long and narrow, side by side with a board between
            a, k = (u, v) if ax == 0 else (v, u); s = k - ((d if ax == 0 else w) - 1) // 2
            return P[a % len(P)] if s in (0, -2, 2) and (abs(s) < 2 or (d if ax == 0 else w) >= 6) else None
        self.field(r, pat, 1, 21)

    def light(self, r, use):
        if use in ROUGH: return self.h.lamp(r)
        n = 0
        for c in self.spots(r, 9, 1)[:5]:
            if r.ceil[c] >= 6 and r.off[c] >= 3 and self.crown(r, *c, min(r.ceil[c] - 2, 5), 'birch_fence', 'lantern[hanging=true,waterlogged=false]', 'candle[candles=2,lit=true,waterlogged=false]'): n += 1
            elif self.g.get(c[0], r.y + r.ceil[c] - 1, c[1]) and not self.g.empty(c[0], r.y + r.ceil[c] - 1, c[1]) and r.ceil[c] >= 4 and self.g.empty(c[0], r.y + r.ceil[c] - 2, c[1]): self.set(c[0], r.y + r.ceil[c] - 2, c[1], 'lantern[hanging=true,waterlogged=false]')
            else: self.hang(r, c, 3)


class Jungle(Manner):
    """One sits on the higher floor and walks on the lower one. Dark wood with a shine on it, light through slats."""
    want = .3

    def shell(self, r, use):
        ax = 'x' if self.axis(r) == 0 else 'z'
        if use in ROUGH: return
        if self.castle:                                                     # the palace: red lacquer with gold on it, a floor of white stone
            self.lay(r, lambda x, z, o, a, b: 'polished_granite' if o == 1 else 'yellow_glazed_terracotta[facing=north]' if x % 5 == 0 and z % 5 == 0 else 'polished_granite' if x % 5 == 0 or z % 5 == 0 else 'smooth_quartz')
            def lacquer(u, v, t, f):                                        # red with gold on it, tall pointed hollows as the windows of a hall in Siam are
                w = self.relief(u, v, t, f, 6, 3, lambda v, d, k: 'polished_granite' if v == 0 else 'yellow_terracotta', 'dark_oak_log[axis=y]', None, 'mangrove_stairs', 'yellow_terracotta', kind='pointed')
                return w or red(u, v, t, f)
            red = lambda u, v, t, f: 'polished_granite' if v == 0 else 'dark_oak_log[axis=y]' if u % 6 == 0 else 'yellow_terracotta' if v == t - 1 or v == 1 or (abs(u % 6 - 3) + abs(v - 3)) == 1 else 'red_terracotta'
            if self.shown(use) and self.covers(r, 7) > .45: self.paint(r, lacquer); self.line(r, lacquer, 7, .05)
            return
        self.lay(r, lambda x, z, o, a, b: ('stripped_mangrove_log' if o == 1 else 'stripped_acacia_log' if b % 3 == 1 else 'stripped_jungle_log') + '[axis=%s]' % ax)
        def teak(u, v, t, f):                                               # panels: a frame of posts and rails, the boards in it set back and carved
            d = abs(self.bay(u, 4)[0])
            if d == 2: return 'dark_oak_log[axis=y]'
            if v >= 2 and v < t - 1 and v < 4 and not self.flat and t >= 4: return 'jungle_trapdoor' + TR % (f, 'bottom', 'true')
            return 'dark_oak_planks' if v in (0, t - 1) else 'stripped_dark_oak_log[axis=y]'
        self.paint(r, teak); self.line(r, teak, 6)

    def ceiling(self, r, use): self.h.beams(r, bracket=False, post=False)

    def fixed(self, r, use):
        if use in ROUGH or use in ('kitchens', 'kitchen', 'bath', 'bakery', 'shop'): return
        x0, x1, z0, z1 = self.box(r); ax = self.axis(r); d = self.door(r); half = []
        if len(r.S) >= 24:                                                  # the half that lies away from the door is a step higher, laid with mats, a rail of carved wood at its corners
            near = d[0] - x0 < x1 - d[0] if ax == 0 else d[1] - z0 < z1 - d[1]; n = (x1 - x0 + 1 if ax == 0 else z1 - z0 + 1); k = max(3, int(n * .45)); dep = lambda c: (x1 - c[0] if near else c[0] - x0) if ax == 0 else (z1 - c[1] if near else c[1] - z0)
            half = [c for c in r.S if dep(c) < k and c not in r.keep and c not in r.busy and c not in r.block and self.g.empty(c[0], r.y, c[1]) and r.ceil[c] >= 3]
        if len(half) >= 9:
            import interiors as I
            H = set(half); near_bed = {c for c in H if any('_bed' in (self.g.get(c[0] + dx, r.y, c[1] + dz) or '') or 'chest' in (self.g.get(c[0] + dx, r.y, c[1] + dz) or '') for dx, dz in DIRS.values())}; H -= near_bed
            for c in H: self.set(c[0], r.y, c[1], ('bamboo_mosaic_slab' if (c[0] // 2 + c[1]) % 3 else 'bamboo_slab') + LOW); r.busy.add(c)
            C = sorted(H, key=lambda c: (-r.off[c], c)); done = []                       # on it trays of food, each with cushions about it
            for c in C:
                Q = [(c[0] + dx, c[1] + dz) for dx, dz in DIRS.values()]
                if len(done) > len(H) // 14 or any(q not in H for q in Q) or any(abs(c[0] - a) + abs(c[1] - b) < 5 for a, b in done): continue
                if not r.fine({c}): continue
                self.set(c[0], r.y, c[1], 'jungle_slab' + HIGH); self.set(c[0], r.y + 1, c[1], self.h.token('~', 'south')); r.block.add(c); done.append(c)
            for c, f, b in self.edges(r):                                   # wedge-shaped cushions along its wall
                if c in H and self.rng.random() < .45 and self.g.empty(c[0], r.y + 1, c[1]) and r.fine({c}): self.set(c[0], r.y, c[1], 'bamboo_mosaic_stairs' + ST % (OPP[f], 'bottom')); r.block.add(c)
        self.h.against(r, 'ong3')

    def windows(self, r, use):
        for c, f, b in self.edges(r):                                       # a blind of straw held out over the window
            if self.clear(b, r.y + 2) or self.clear(b, r.y + 1):
                v = 2 if r.ceil[c] >= 4 else 0
                if v and self.g.empty(c[0], r.y + v, c[1]): self.set(c[0], r.y + v, c[1], 'bamboo_trapdoor' + TR % (f, 'top', 'false'))

    def upper(self, r, use):
        if use in WORK: self.h.shelves(r, use)
        n = 0
        for c, f, b in self.edges(r):
            v = r.ceil[c] - 1; k = (c[0] * 7 + c[1] * 5 + self.hand) % 11
            if v < 2 or not self.g.empty(c[0], r.y + v, c[1]) or not self.sound(b, r.y + v): continue
            if k == 0 and use not in ROUGH: self.set(c[0], r.y + v, c[1], 'flowering_azalea_leaves[distance=1,persistent=true,waterlogged=false]')
            elif k in (1, 10) and use not in ROUGH: self.set(c[0], r.y + v, c[1], 'azalea_leaves[distance=1,persistent=true,waterlogged=false]')
            elif k == 5 and v >= 3 and n < 2 and use in FINE and self.g.empty(c[0], r.y + v - 1, c[1]): self.set(c[0], r.y + v, c[1], 'spore_blossom'); n += 1

    def light(self, r, use):
        n = 0
        for c in self.spots(r, 7, 1)[:6]:                                   # a lamp under a hat of straw
            top = r.ceil[c]; v = min(top - 2, 3)
            if v >= 2 and all(self.g.empty(c[0], r.y + q, c[1]) for q in range(2, top)):
                for q in range(v + 2, top): self.set(c[0], r.y + q, c[1], 'jungle_fence')
                self.set(c[0], r.y + v + 1, c[1], 'bamboo_mosaic_slab' + LOW); self.set(c[0], r.y + v, c[1], 'lantern[hanging=true,waterlogged=false]'); n += 1
            else: self.hang(r, c, 3)


class Dark(Manner):
    """An order's house: stone, iron, one pillar that opens like a palm."""
    pil, st, sl = 'polished_deepslate', 'deepslate_tile_stairs', 'deepslate_tile_slab'

    def shell(self, r, use):
        if use in ROUGH: return
        if use in FINE and self.castle: self.lay(r, lambda x, z, o, a, b: 'polished_deepslate' if o == 1 else 'polished_diorite' if (x + z) % 2 else 'polished_blackstone')            # black and white under the vault
        else: self.lay(r, lambda x, z, o, a, b: 'polished_deepslate' if o == 1 or (x + z) % 2 else 'deepslate_tiles')
        ax = lambda f: 'x' if f in ('north', 'south') else 'z'              # stalls of black oak to the shoulder, over them pale plaster between black ribs
        def ribs(u, v, t, f):                                              # blind lancets between the ribs, a candle in each
            return self.relief(u, v, t, f, 5, 3, lambda v, d, k: 'dark_oak_planks' if d < 2 else 'stripped_dark_oak_log[axis=y]', 'polished_blackstone', 'smooth_quartz', 'polished_blackstone_brick_stairs', 'stripped_dark_oak_log[axis=%s]' % ax(f), kind='pointed')
        _old = lambda u, v, t, f: 'polished_blackstone' if u % 4 == 0 else 'dark_oak_planks' if v < 2 else 'stripped_dark_oak_log[axis=%s]' % ax(f) if v == 2 else 'smooth_quartz'
        if self.shown(use) and self.covers(r, 6) > .4: self.paint(r, ribs); self.line(r, ribs, 6, .1)

    RIB, WEB = 'nether_brick', 'smooth_quartz'          # (never calcite on a wall: its light and dark lie side by side in one block, and a wall of it crackles; the builders' own lesson)

    def ceiling(self, r, use):
        """The great refectory of the Marienburg: thin pillars that open like palms, dark ribs that run out from them over a pale vault, and come down between the windows."""
        x0, x1, z0, z1 = self.box(r); top = self.level(r); n = 0
        if top < 4 or min(x1 - x0, z1 - z0) < 5 or len(r.S) < 36 or use in ROUGH or r.sloped: return self.h.beams(r)
        for x, z in r.S:                                                    # the web between the ribs, where nobody walks on it
            p = (x, r.y + top, z)
            if r.ceil[(x, z)] == top and (x, r.y + top + 1, z) not in self.h.R and self.sound((x, z), r.y + top): self.set(*p, self.WEB)
        P = []
        if min(x1 - x0, z1 - z0) >= 7 and len(r.S) >= 60:
            for x in range(x0 + 4 + (x1 - x0 - 8) % 7 // 2, x1 - 2, 7):
                for z in range(z0 + 4 + (z1 - z0 - 8) % 7 // 2, z1 - 2, 7):
                    if (x, z) in r.S and r.off[(x, z)] >= 4 and r.ceil[(x, z)] == top and self.put(r, [(x, v, z, 'polished_tuff' if v in (0, top - 2, top - 1) else 'polished_blackstone') for v in range(top)]): P.append((x, z))
        for x, z in P:
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if not dx and not dz: continue
                    for k in range(1, 4):
                        q = (x + dx * k, z + dz * k)
                        if q not in r.S or r.ceil[q] != top: break
                        if k == 1 and top >= 5 and not (dx and dz) and self.g.empty(q[0], r.y + top - 2, q[1]): self.set(q[0], r.y + top - 2, q[1], self.RIB + '_stairs' + ST % (facing((-dx, -dz)), 'top'))
                        if self.g.empty(q[0], r.y + top - 1, q[1]): self.set(q[0], r.y + top - 1, q[1], self.RIB + 's' if k == 1 else self.RIB + '_slab' + HIGH)
        for c, f, b in self.edges(r):                                       # half palms on the walls
            u = c[0] if f in ('north', 'south') else c[1]; d = DIRS[f]; k = DIRS[CW[f]]
            if u % 6 != 1 or r.ceil[c] != top or not self.sound(b, r.y + top - 1): continue
            for q, v, t in [(c, top - 2, self.RIB + '_stairs' + ST % (OPP[f], 'top')), (c, top - 1, self.RIB + 's')] + [((c[0] + d[0] * i, c[1] + d[1] * i), top - 1, self.RIB + '_slab' + HIGH) for i in (1, 2)] + [((c[0] + d[0] * i + k[0] * i * m, c[1] + d[1] * i + k[1] * i * m), top - 1, self.RIB + '_slab' + HIGH) for i in (1, 2) for m in (1, -1)]:
                if q in r.S and v >= 2 and r.ceil[q] == top and self.g.empty(q[0], r.y + v, q[1]): self.set(q[0], r.y + v, q[1], t)

    def windows(self, r, use):
        if use in ROUGH: return
        for c, f, b in self.edges(r):                                       # heavy curtains to the floor
            if not (self.clear(b, r.y + 1) or self.clear(b, r.y + 2)): continue
            for s in (1, -1):
                q = (c[0] + DIRS[CW[f]][0] * s, c[1] + DIRS[CW[f]][1] * s); w = (q[0] - DIRS[f][0], q[1] - DIRS[f][1])
                if q in r.S and self.sound(w, r.y + 2) and self.rng.random() < .5: self.put(r, [(q[0], v, q[1], self.T['c1'] + '_wool' if v < 3 else 'dark_oak_slab' + LOW) for v in range(min(4, r.ceil[q]))])

    def upper(self, r, use):
        if use in ROUGH or r.high < 4: return self.h.shelves(r, use)
        for f in DIRS:                                                      # blind lancets along the wall: two brackets that lean together, a hanging or a light between
            for c, b in [(c, b) for c, ff, b in self.edges(r) if ff == f]:
                k = (c[0] if f in ('north', 'south') else c[1]) % 4; u = DIRS[CW[f]]; v = min(r.ceil[c] - 1, 4)
                if v < 3 or not self.g.empty(c[0], r.y + v, c[1]) or not self.sound(b, r.y + v): continue
                if k == 0:
                    for q in range(3, v + 1):
                        if self.g.empty(c[0], r.y + q, c[1]): self.set(c[0], r.y + q, c[1], self.sl + HIGH if q == 3 and v > 3 else self.pil)
                elif k in (1, 3): self.set(c[0], r.y + v, c[1], self.st + ST % (facing(u) if (k == 3) == (sum(u) > 0) else OPP[facing(u)], 'top'))
                elif self.g.empty(c[0], r.y + 2, c[1]) and self.sound(b, r.y + 2) and self.rng.random() < .5:
                    t = self.h.token('b1', f)
                    if t: self.set(c[0], r.y + 2 + (v > 3), c[1], t)

    def floor(self, r, use):
        if self.castle: self.runner(r, 'purple', 'gray') or use in ('royal', 'council', 'solar') and self.field(r, lambda u, v, w, d: 'purple' if min(u, v, w - 1 - u, d - 1 - v) != 1 else 'gray', 2, 9)
        elif use in ('living', 'bedroom', 'royal', 'study'): self.field(r, lambda u, v, w, d: ('purple', 'gray')[(u * 3 + v * 5) % 7 == 0] if (u, v) not in ((0, 0), (w - 1, d - 1)) else None, 2, 4)       # a worn cloth

    def light(self, r, use):
        lamp = self.T['lamp'] + '[hanging=true,waterlogged=false]'; n = 0
        for c in self.spots(r, 8, 1)[:6]:
            top = r.ceil[c]; v = min(top - 2, 5); Q = [(c[0] + a, c[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
            if top >= 6 and r.off[c] >= 3 and use not in ROUGH and all(q in r.S and self.g.empty(q[0], r.y + w, q[1]) for q in Q for w in (v, v + 1)) and all(self.g.empty(c[0], r.y + w, c[1]) for w in range(v, top)):     # a cage of iron with the light in it
                for w in range(v + 2, top): self.set(c[0], r.y + w, c[1], 'chain[axis=y,waterlogged=false]')
                self.set(c[0], r.y + v + 1, c[1], self.pil); self.set(c[0], r.y + v, c[1], lamp)
                for q in Q: self.set(q[0], r.y + v, q[1], 'iron_bars'); self.set(q[0], r.y + v + 1, q[1], self.sl + LOW)
                n += 1
            else: n += self.hang(r, c, 3 if top < 7 else 4)


class Ash(Dark):
    """No house but a works: light comes up from the floor, iron holds the roof, one sits on stone."""
    pil, st, sl = 'polished_blackstone', 'polished_blackstone_brick_stairs', 'polished_blackstone_brick_slab'

    def shell(self, r, use):                                                # plates of iron, rusted; a way of grating down the middle
        x0, x1, z0, z1 = self.box(r); n = (z1 - z0 if self.axis(r) == 0 else x1 - x0) // 2
        self.lay(r, lambda x, z, o, a, b: 'smooth_basalt' if o == 1 else ('waxed_exposed_chiseled_copper' if a % 4 else 'waxed_exposed_cut_copper') if b == n and r.y > 1 else 'waxed_exposed_cut_copper' if b == n else 'polished_basalt[axis=%s]' % ('x' if self.axis(r) == 0 else 'z') if (b - n) % 4 == 2 else 'smooth_basalt')
        def rust(u, v, t, f):                                               # between columns of basalt a plate let in, a lamp behind it, a grate over it
            k, whole = self.bay(u, 5); d = abs(k)
            if whole and d <= 1 and self.tall >= 4 and v == 2: return self.hollow('waxed_exposed_copper') if d == 0 else 'waxed_exposed_copper' if self.flat else 'waxed_exposed_copper_trapdoor' + TR % (f, 'bottom', 'true')
            if d == 2: return 'polished_basalt[axis=y]'
            if v == 3 and d <= 1 and self.tall >= 5: return 'waxed_exposed_copper_grate'
            return plates(u, v, t, f)
        plates = lambda u, v, t, f: 'polished_blackstone_bricks' if v == 0 else 'waxed_exposed_copper' if v == 2 and u % 4 else 'polished_basalt[axis=y]' if u % 4 == 0 else 'waxed_weathered_cut_copper' if v == 1 and (u // 4) % 3 == 0 else 'brown_terracotta' if v == 1 else 'blackstone'
        self.paint(r, rust); self.line(r, rust, 6, .1)

    def ceiling(self, r, use):
        x0, x1, z0, z1 = self.box(r); ax = self.axis(r); top = self.level(r)
        if top < 4 or r.sloped: return self.h.beams(r)
        a = 'z' if ax == 0 else 'x'; lo = (x0 if ax == 0 else z0); hi = (x1 if ax == 0 else z1)
        for x, z in r.S:                                                    # trusses: a chord of black stone, a web of iron under it, a post at either end
            k = (x if ax == 0 else z) - lo - ((hi - lo) % 5) // 2; v = top - 1
            if k % 5 or r.ceil[(x, z)] != top or not self.g.empty(x, r.y + v, z): continue
            self.set(x, r.y + v, z, 'polished_blackstone_brick_slab' + HIGH if top < 5 else 'polished_blackstone_bricks')
            if top >= 5 and self.g.empty(x, r.y + v - 1, z): self.set(x, r.y + v - 1, z, 'iron_bars' if r.off[(x, z)] > 1 else self.st + ST % ((facing((0, -1)) if (x, z - 1) not in r.S else 'south') if ax == 0 else (facing((-1, 0)) if (x - 1, z) not in r.S else 'east'), 'top'))

    def fixed(self, r, use):
        if use in WORK or use in ('hall', 'mess', 'banquet', 'council', 'chapel', 'tap', 'living', 'royal', 'solar'):
            x0, x1, z0, z1 = self.box(r)                                    # lights of copper let into the floor, a frame of darker stone about each
            for c in self.spots(r, 7, 1)[:9]:
                p = (c[0], r.y - 1, c[1])
                if p in r.fixed or r.y < 1 or not self.h.solid(*p) or any(k in (self.g.get(*p) or '') for k in ('slab', 'stairs', 'trapdoor')): continue
                self.set(*p, 'waxed_copper_bulb[lit=true,powered=false]')
                for dx, dz in DIRS.values():
                    q = (c[0] + dx, r.y - 1, c[1] + dz)
                    if (q[0], q[2]) in r.S and q not in r.fixed and self.h.solid(*q) and not any(k in (self.g.get(*q) or '') for k in ('slab', 'stairs', 'trapdoor', 'bulb')): self.set(*q, 'gilded_blackstone' if self.castle and use in FINE else 'waxed_cut_copper')
        if use in ('hall', 'living', 'tap', 'mess', 'banquet', 'council', 'solar', 'dorm', 'pass'):
            self.round(r, lambda i, c, f, end: [(0, self.sl + HIGH if i % 4 else 'polished_blackstone_bricks')] + ([(1, self.rng.choice(['c3', 'c1', 'plate1', '^']))] if i % 4 == 0 else []), .5, 3)

    def beds(self, r, use): self.h.dress(r, stand=False)

    def windows(self, r, use):
        for c, f, b in self.edges(r):                                       # plates of iron to shut before the fire
            if not (self.clear(b, r.y + 1) or self.clear(b, r.y + 2)): continue
            for s in (1, -1):
                q = (c[0] + DIRS[CW[f]][0] * s, c[1] + DIRS[CW[f]][1] * s); w = (q[0] - DIRS[f][0], q[1] - DIRS[f][1])
                if q in r.S and self.g.empty(q[0], r.y + 2, q[1]) and self.sound(w, r.y + 2): self.set(q[0], r.y + 2, q[1], 'waxed_exposed_copper_trapdoor' + TR % (f, 'bottom', 'true'))

    def upper(self, r, use):
        n = 0
        for c, f, b in self.edges(r):                                       # flues up the wall, plates of iron, chains
            k = (c[0] * 3 + c[1] * 7 + self.hand) % 10; top = r.ceil[c]
            if top < 3 or not all(self.g.empty(c[0], r.y + v, c[1]) for v in range(2, top)) or not all(self.sound(b, r.y + v) for v in range(2, top)): continue
            if k == 0 and use not in ('bedroom',):
                for v in range(2, top): self.set(c[0], r.y + v, c[1], 'waxed_cut_copper' if v == 2 else 'polished_blackstone_brick_wall')
            elif k in (4, 5): self.set(c[0], r.y + 2, c[1], 'waxed_exposed_copper_trapdoor' + TR % (f, 'bottom', 'true')); self.set(c[0], r.y + 3, c[1], 'waxed_weathered_copper_trapdoor' + TR % (f, 'bottom', 'true')) if top > 4 else None
            elif k == 7 and top > 3:
                for v in range(3, top): self.set(c[0], r.y + v, c[1], 'chain[axis=y,waterlogged=false]')
                if n < 3: self.set(c[0], r.y + 2, c[1], self.T['lamp'] + '[hanging=true,waterlogged=false]') if top > 3 else None; n += 1

    def floor(self, r, use): self.castle and self.runner(r, 'red', 'orange', uses=('throne', 'council', 'royal', 'banquet'))

    def light(self, r, use):
        for c in self.spots(r, 9, 2)[:4]:
            top = r.ceil[c]
            if top >= 4 and all(self.g.empty(c[0], r.y + q, c[1]) for q in range(3, top)):                  # a bulb of copper on its rod
                v = max(3, min(top - 2, 4))
                for q in range(v + 1, top): self.set(c[0], r.y + q, c[1], 'chain[axis=y,waterlogged=false]')
                self.set(c[0], r.y + v, c[1], 'waxed_copper_bulb[lit=true,powered=false]')
            elif not r.touched or len(r.S) < 30: self.hang(r, c, 3)


class Ice(Dark):
    """Light stands in columns of ice."""
    pil, st, sl = 'packed_ice', 'smooth_quartz_stairs', 'smooth_quartz_slab'

    def shell(self, r, use):                                                # snow underfoot, ice on every side, light in the wall
        self.lay(r, lambda x, z, o, a, b: 'polished_diorite' if o == 1 else 'snow_block' if (x * 3 + z * 7) % 17 else 'white_concrete')
        def ice(u, v, t, f):                                                # hollows cut into the ice, round at the head
            return self.relief(u, v, t, f, 6, 3, lambda v, d, k: 'blue_ice' if v == 0 else 'sea_lantern' if d == 3 else 'packed_ice', 'quartz_pillar[axis=y]', block(u, v, t, f), 'smooth_quartz_stairs', 'snow_block')
        block = lambda u, v, t, f: 'blue_ice' if v == 0 else 'sea_lantern' if v == 1 and u % 6 == 3 else 'snow_block' if v == t - 1 else 'packed_ice' if (u + v) % 5 else 'blue_ice'
        self.paint(r, ice); self.line(r, ice, 5, .05)

    def ceiling(self, r, use):
        x0, x1, z0, z1 = self.box(r); top = self.level(r); n = 0
        if top >= 4 and min(x1 - x0, z1 - z0) >= 7 and use not in ROUGH:
            for x in range(x0 + 3 + (x1 - x0 - 6) % 6 // 2, x1 - 1, 6):
                for z in range(z0 + 3 + (z1 - z0 - 6) % 6 // 2, z1 - 1, 6):
                    if (x, z) not in r.S or r.off[(x, z)] < 3 or r.ceil[(x, z)] != top: continue
                    L = [(x, v, z, 'quartz_block' if v in (0, top - 1) else 'sea_lantern' if v == 1 or v == top - 2 and top > 5 else 'packed_ice') for v in range(top)] + [(x + dx, top - 1, z + dz, self.st + ST % (OPP[f], 'top')) for f, (dx, dz) in DIRS.items()] + [(x + dx, 0, z + dz, self.st + ST % (OPP[f], 'bottom')) for f, (dx, dz) in DIRS.items()]
                    n += self.put(r, L) or self.put(r, [e for e in L if e[1] or (e[0], e[2]) == (x, z)])
        if not n and r.sloped or top == 4: self.h.beams(r)
        if top >= 4 and use not in ROUGH:                                   # icicles
            for c, f, b in self.edges(r):
                v = r.ceil[c] - 1; k = (c[0] * 5 + c[1] * 11) % 7
                if k > 2 or not self.g.empty(c[0], r.y + v, c[1]) or not self.sound(b, r.y + v): continue
                self.set(c[0], r.y + v, c[1], 'light_blue_stained_glass_pane' if k else 'end_rod[facing=down]')
                if k == 1 and v >= 5 and self.g.empty(c[0], r.y + v - 1, c[1]): self.set(c[0], r.y + v - 1, c[1], 'white_stained_glass_pane')

    def fixed(self, r, use):
        if use in ('hall', 'living', 'tap', 'mess', 'banquet', 'council', 'solar', 'royal', 'pass', 'chapel'):       # benches of ice with a fur on them
            self.round(r, lambda i, c, f, end: [(0, 'packed_ice')] + [(1, ('light_blue_candle[candles=3,lit=true,waterlogged=false]' if i % 2 else '^'))] if i % 5 == 0 else [(0, self.st + ST % (OPP[f], 'bottom'))] if i % 5 in (2, 3) else [(0, 'white_wool' if i % 2 else 'light_gray_wool')], .5, 3)

    def windows(self, r, use): pass

    def upper(self, r, use):
        if use in ROUGH or r.high < 4: return self.h.shelves(r, use)
        for c, f, b in self.edges(r):                                       # shelves of ice, here and there a light behind one
            k = (c[0] * 3 + c[1] * 5 + self.hand) % 8
            if r.ceil[c] < 4 or not all(self.g.empty(c[0], r.y + v, c[1]) for v in (2, 3)) or not self.sound(b, r.y + 2): continue
            if k in (0, 1): self.set(c[0], r.y + 2, c[1], self.sl + HIGH); self.set(c[0], r.y + 3, c[1], self.h.token(self.rng.choice(['^', 'c1', 'f1', 'f2']), f))
            elif k == 4 and r.ceil[c] >= 5: self.set(c[0], r.y + 2, c[1], self.st + ST % (OPP[f], 'top')); self.set(c[0], r.y + 3, c[1], 'sea_lantern'); self.set(c[0], r.y + 4, c[1], self.sl + LOW) if r.ceil[c] >= 6 else None

    def floor(self, r, use):
        if use in WORK or use == 'bath': return
        for x, z in self.spots(r, 6, 1)[:2 + len(r.S) // 40]:                 # furs, no two of a shape
            sh = self.rng.choice([((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1)), ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (1, -1)), ((0, 0), (0, 1), (0, 2), (1, 1), (-1, 1), (1, 0)), ((0, 0), (1, 0), (1, 1), (2, 1), (0, -1))]); k = self.rng.choice(['white', 'white', 'light_gray', 'brown'])
            for dx, dz in sh:
                q = (x + dx, z + dz)
                if q in r.S and q not in r.busy and self.g.empty(q[0], r.y, q[1]) and self.whole_floor(q[0], r.y - 1, q[1]): self.set(q[0], r.y, q[1], k + '_carpet'); r.busy.add(q)

    def light(self, r, use):
        for c in self.spots(r, 9, 2)[:4]:
            if any('sea_lantern' in (self.g.get(c[0] + a, r.y + 1, c[1] + b) or '') for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)): continue
            top = r.ceil[c]
            if top >= 5 and use not in ROUGH and all(self.g.empty(c[0], r.y + q, c[1]) for q in range(3, top)): self.set(c[0], r.y + top - 1, c[1], 'packed_ice'); self.set(c[0], r.y + top - 2, c[1], 'end_rod[facing=down]')
            elif use in WORK: self.hang(r, c, 3)
        if use not in WORK and r.high < 5: self.stand(r, [(0, 'packed_ice'), (1, 'sea_lantern')] + ([(2, 'quartz_slab' + LOW)] if r.high >= 4 else []), 1 + len(r.S) // 30)


OF = {'folk': West, 'folk_wa': Wa, 'folk_heian': Heian, 'folk_kara': Kara, 'folk_sand': Sand, 'folk_terra': Terra, 'folk_snow': Snow, 'folk_jungle': Jungle, 'dark': Dark, 'dark_ash': Ash, 'dark_ice': Ice}


def restyle(S):
    """What the countries' joiners work with inside, where it is not what the house is built of."""
    S['folk_wa'].update(screen=('dark_oak_log', 'white_stained_glass_pane', 'spruce_planks')); S['folk_terra'].update(screen=('dark_oak_log', 'white_terracotta', 'packed_mud')); S['folk_jungle'].update(screen=('dark_oak_log', 'bamboo_mosaic', 'dark_oak_planks'), log='dark_oak_log')
    S['dark_ice'].update(plank='packed_ice', p2='blue_ice', log='quartz_pillar', cask='quartz_pillar', slab='smooth_quartz_slab', st='smooth_quartz_stairs', fence='diorite_wall', trap='birch_trapdoor', screen=('quartz_pillar', 'packed_ice', 'blue_ice'), tile=('snow_block', 'polished_diorite'))
    S['dark_ash'].update(plank='waxed_exposed_cut_copper', slab='polished_blackstone_slab', st='polished_blackstone_stairs', fence='polished_blackstone_wall', trap='waxed_exposed_copper_trapdoor', log='polished_basalt', cask='polished_basalt', screen=('polished_basalt', 'iron_bars', 'polished_blackstone_bricks'))
    S['folk_sand'].update(screen=('dark_oak_log', 'OROSI', 'dark_oak_planks')); S['folk_heian'].update(screen=('stripped_spruce_log', 'SUDARE', 'spruce_planks'))
    S['dark'].update(screen=('dark_oak_log', 'deepslate_bricks', 'dark_oak_planks'))
