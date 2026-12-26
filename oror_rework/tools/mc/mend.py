"""mend.py (r114, the user, on the first pictures of the new rooms: "なんか部屋に穴開いてるように見えるんだけど"): it was so. In the twenty-two castles eight thousand places of wall stood open to the air, eighteen hundred doorways had no door, two thousand
edges of a floor no rail and two hundred and seventy ladders came up through a bare hole; in the houses the same on a smaller scale. Before a room is furnished it is closed now:

  hatches    the last rung of a ladder is a lid level with the floor (a trap door that looks the way the ladder does: one climbs through it when it is open)
  rails      where the floor ends over a hall or a stair: a nosing and a balustrade in the void, or where there is no headroom for that thin boards along the edge
  doors      where one walks out into the open: a door, or two, in the middle of the opening, a light over it
  windows    whatever else is open to the sky: the country's window (coloured glass in Kashan's frames, paper in the isles, blinds at the old court, lattice in Peking); a gap of a block or two is walled up with what is beside it

Nothing one could walk to is cut off by it: every step is walked round, and taken back if so. Where men stand on guard the loophole stays open."""
DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
TR = '[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]'
DO = '[facing=%s,half=%s,hinge=%s,open=false,powered=false]'
STALLS = ('hall_4', 'long_1', 'forge', 'gate', 'shed', 'mine', 'garden', 'battery', 'square')                    # open by their nature
# the window of each country: sill, glass, what stands between two lights, what lies across them
WINDOW = {
    'folk': ('polished_andesite', 'glass_pane', 'stripped_oak_log[axis=y]', 'stripped_oak_log'), 'folk_wa': ('dark_oak_planks', 'white_stained_glass_pane', 'dark_oak_log[axis=y]', 'dark_oak_log'), 'folk_heian': ('birch_planks', 'BLIND', 'stripped_spruce_log[axis=y]', 'stripped_spruce_log'),
    'folk_kara': ('stone_bricks', 'yellow_stained_glass_pane', 'stripped_mangrove_log[axis=y]', 'stripped_mangrove_log'), 'folk_sand': ('chiseled_sandstone', 'OROSI', 'dark_oak_log[axis=y]', 'dark_oak_log'), 'folk_terra': ('packed_mud', 'orange_stained_glass_pane', 'packed_mud', 'stripped_acacia_log'),
    'folk_snow': ('red_terracotta', 'STAINED', 'white_terracotta', 'stripped_birch_log'), 'folk_jungle': ('polished_granite', 'lime_stained_glass_pane', 'jungle_log[axis=y]', 'jungle_log'), 'dark': ('polished_deepslate', 'purple_stained_glass_pane', 'polished_blackstone', 'dark_oak_log'),
    'dark_ash': ('polished_blackstone_bricks', 'orange_stained_glass_pane', 'basalt[axis=y]', 'polished_basalt'), 'dark_ice': ('snow_block', 'light_blue_stained_glass_pane', 'packed_ice', 'stripped_birch_log')}


def air(g, p): s = g.c.get(p); return s in (None, 'minecraft:air', 'minecraft:cave_air') or 'light[' in s


class Mend:
    def __init__(self, h): self.h, self.g, self.T = h, h.g, h.T; self.n = {'hatch': 0, 'rail': 0, 'door': 0, 'window': 0, 'wall': 0, 'back': 0, 'foot': 0, 'dip': 0}

    # ---------------------------------------------------------------- tools
    def walk(self): h = self.h; h.b.start = h.start; return h.b.reach()

    def trial(self, put, gone=()):
        """[(place, state)] stays if all one could walk to, those places apart, can still be walked to."""
        g, h = self.g, self.h; old = {p: g.c.get(p) for p, _s in put}; cells = {p for p, _s in put} | set(gone)
        for p, s in put: g.set(*p, s)
        R = self.walk()
        lost = [q for q in h.R if q not in R and q not in cells and (q[0], q[1] + 1, q[2]) not in cells]
        if len(lost) <= .6 * len(put) and not any(q in self.within or q in h.marks or self.near(q) for q in lost): h.R = R; return True       # (the corner of a ledge behind a window is no loss; a room, a post, a chest is)
        for p, s in old.items():
            if s is None: g.c.pop(p, None)
            else: g.c[p] = s
        self.n['back'] += 1; return False

    def near(self, q): return any(any(k in (self.g.get(q[0] + dx, q[1] + dy, q[2] + dz) or '') for k in ('_bed[', 'chest[', 'barrel[')) for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (0, 1))

    def batch(self, L, kind, least=1, fail=None):
        """Many trials at once, halved where they fail."""
        todo = [L]
        while todo:
            q = todo.pop()
            if not q: continue
            if self.trial([x for t in q for x in t]): self.n[kind] += len(q)
            elif len(q) > least: k = len(q) // 2; todo += [q[:k], q[k:]]
            elif fail is not None: fail += q

    def roof(self, x, y, z): return any(self.h.solid(x, v, z) for v in range(y + 1, min(self.h.size[1], y + 30)))

    def outside(self, p, dx, dz):
        x, y, z = p; w, _h, d = self.h.size
        for q in range(9):
            a = (x + dx * q, y, z + dz * q)
            if not (0 <= a[0] < w and 0 <= a[2] < d): return True
            if not air(self.g, a): return False
            if q and not self.roof(*a): return True
        return False

    def guarded(self, x, y, z): return any((x + dx, y + dy, z + dz) in self.h.marks for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (-1, 0, 1)) or (x, y, z) in self.h.clear

    # ---------------------------------------------------------------- the five works
    def feet(self, rooms):
        """Walls that begin a block over the floor (nearly every round tower was built so: a dark slot ran along the foot of its walls, and no wall counted as one): they come down to it. And slots a block high further up."""
        g, h = self.g, self.h; n = 0
        for r in rooms:
            y = r.y
            for x, z in r.S:
                for f, (dx, dz) in DIRS.items():
                    b = (x + dx, z + dz)
                    if b in r.S: continue
                    for v in range(4):
                        p = (b[0], y + v, b[1])
                        if not air(g, p) or p in h.R or p in h.clear or (p[0], p[1] - 1, p[2]) in h.R or self.guarded(*p): continue
                        up, dn = g.get(b[0], y + v + 1, b[1]), g.get(b[0], y + v - 1, b[1])
                        if not (up and self.full(up) and h.solid(b[0], y + v + 1, b[1])) or v and not (dn and h.solid(b[0], y + v - 1, b[1])): continue
                        if v == 0 and air(g, (b[0], y - 1, b[1])): continue
                        k = (g.get(b[0] + dx, y + v, b[1] + dz) or '')
                        if any(q in k for q in ('chest', 'barrel', '_bed', 'button', 'lever', 'door', 'dispenser', 'ladder', 'torch')): continue
                        g.set(*p, up); n += 1
        self.n['foot'] = n
        if n: h.R = self.walk()

    def dips(self):
        """Grooves a block deep in a floor, that end blind (left where round floors were cut out of square ones; in a bright floor they look like holes): filled level, from the blind end on."""
        g, h = self.g, self.h; full = {}; G = []; seen = set()
        def high(x, y, z):                                                  # the floor beside, a block higher
            if (x, y, z) in full: return True
            s = g.get(x, y, z); return bool(s) and self.full(s) and h.solid(x, y, z) and (x, y + 1, z) in h.R
        def free(x, y, z):
            return (x, y, z) in h.R and (x, y, z) not in full and air(g, (x, y, z)) and air(g, (x, y + 1, z)) and air(g, (x, y + 2, z)) and (x, y, z) not in h.clear and h.solid(x, y - 1, z) and not self.guarded(x, y, z) and not self.near((x, y, z)) and self.roof(x, y + 1, z) \
                and not any('_door[' in (g.get(x + dx, y, z + dz) or '') or 'stairs' in (g.get(x + dx, y, z + dz) or '') or 'ladder' in (g.get(x + dx, y, z + dz) or '') for dx, dz in DIRS.values())
        for p in sorted(h.R):
            if p in seen or not free(*p): continue
            Q = [p]; L = []
            while Q and len(L) < 60:
                x, y, z = Q.pop()
                if (x, y, z) in full or not free(x, y, z): continue
                N = [(x + dx, y, z + dz) for dx, dz in DIRS.values()]; H = [q for q in N if high(*q)]
                if len(H) < 3: continue
                full[(x, y, z)] = s = full.get(H[0]) or g.get(*H[0]); L.append(((x, y, z), s)); seen.add((x, y, z)); Q += [q for q in N if q not in H]
            if L: G.append(L)
        self.batch(G, 'dip')

    def hatches(self):
        g, h = self.g, self.h; L = []
        for p, s in sorted(g.c.items()):
            if 'ladder[' not in s: continue
            x, y, z = p
            if not air(g, (x, y + 1, z)) or 'ladder' not in (g.get(x, y - 1, z) or '') or p in h.marks or (x, y + 1, z) not in h.R: continue
            if not any(h.solid(x + dx, y, z + dz) and (x + dx, y + 1, z + dz) in h.R for dx, dz in DIRS.values()): continue
            f = next(q for q in DIRS if 'facing=' + q in s); g.set(x, y, z, self.T['trap'] + TR % (f, 'top', 'false')); g.hatch.add(p); self.n['hatch'] += 1
        h.R = self.walk()

    def rails(self, rooms):
        g, h = self.g, self.h; deep, low = {}, {}
        for r in rooms:
            y = r.y
            for x, z in r.S:
                for f, (dx, dz) in DIRS.items():
                    b = (x + dx, z + dz)
                    if b in r.S or not air(g, (b[0], y, b[1])) or not air(g, (b[0], y - 1, b[1])) or (b[0], y - 1, b[1]) in h.R or (b[0], y, b[1]) in h.R or (b[0], y, b[1]) in h.clear: continue
                    dep = next((q for q in range(2, 40) if not air(g, (b[0], y - q, b[1]))), 40)
                    if dep < 3: continue
                    if dep >= 5 and not self.guarded(b[0], y, b[1]): deep[(b[0], y, b[1])] = 1
                    else: low.setdefault((x, y, z), []).append(f)
        fe = self.T['fence']; nose = self.T['slab'] + '[type=top,waterlogged=false]'
        self.batch([[((x, y - 1, z), nose), ((x, y, z), fe)] for x, y, z in sorted(deep)], 'rail')
        P = []
        for (x, y, z), F in low.items():
            if not air(g, (x, y, z)) or (x, y, z) in h.marks: continue
            if len(F) > 1: P.append([((x, y, z), fe)]); continue            # (a corner of the floor: a post on it)
            P.append([((x, y, z), self.T['trap'] + TR % (OPP[F[0]], 'bottom', 'true'))])
        self.batch(P, 'rail')

    def openings(self, rooms):
        """The bays of every wall that are open to the air: {(storey, whither, line): [(place along it, place, how high, which heights are open, does one walk out there)]}"""
        g, h = self.g, self.h; out = {}; seen = set()
        for r in rooms:
            y = r.y
            for x, z in sorted(r.S):
                top = next((v for v in range(2, 30) if h.solid(x, y + v, z)), 2)
                for f, (dx, dz) in DIRS.items():
                    b = (x + dx, z + dz)
                    if b in r.S or (b, y, f) in seen: continue
                    V = [v for v in range(min(top, 22)) if air(g, (b[0], y + v, b[1])) and (b[0], y + v, b[1]) not in h.clear and self.outside((b[0], y + v, b[1]), dx, dz)]
                    if not V: continue
                    seen.add((b, y, f)); u, w = (b[0], b[1]) if dx == 0 else (b[1], b[0]); out.setdefault((y, f, w), []).append((u, b, top, V, 1 if (b[0], y, b[1]) in h.R and 0 in V and 1 in V else 2 if (b[0], y - 1, b[1]) in h.R or (b[0], y, b[1]) in h.R or (b[0], y + 1, b[1]) in h.R and any(k in (g.get(b[0], y, b[1]) or '') for k in ('stairs', 'slab')) else 0, (x, z)))
        return out

    def glass(self, u, v, top):
        g = WINDOW[self.h.n][1]
        if g == 'OROSI': return ('blue', 'red', 'yellow', 'green')[(u + v) % 4] + '_stained_glass_pane' if v >= 3 else ('blue' if (u + v) % 2 else 'light_blue') + '_stained_glass_pane'
        if g == 'STAINED': return ('red', 'yellow', 'light_blue', 'lime')[(u * 2 + v) % 4] + '_stained_glass_pane'
        return g

    def close(self, rooms):
        g, h = self.g, self.h; sill, _gl, post, bar = WINDOW[h.n]; castle = h.kind in ('castle', 'keep'); D, W_ = [], []
        for (y, f, w), L in sorted(self.openings(rooms).items()):
            L.sort(); d = DIRS[f]; bays = []
            for e in L:
                if bays and e[0] == bays[-1][-1][0] + 1: bays[-1].append(e)
                else: bays.append([e])
            ax = 'x' if d[0] == 0 else 'z'
            for B in bays:
                if any(self.guarded(b[0], y, b[1]) for _u, b, _t, _V, _p, _c in B): continue
                # ways out: the middle of each stretch one can walk through
                go = []; run = []
                for e in B + [None]:
                    if e and e[4] == 1 and h.solid(e[1][0], y - 1, e[1][1]): run.append(e); continue
                    if run: m = len(run) // 2; go += [run[m]] if len(run) in (1, 3) else run[max(0, m - 1):m + 1]
                    run = []
                step = set(); run = []                                      # (a step up or down there: no door can stand on it; the middle stays open to the head)
                for e in B + [None]:
                    if e and (e[4] == 2 or e[4] == 1 and not h.solid(e[1][0], y - 1, e[1][1])): run.append(e[0]); continue
                    if run and not go: m = len(run) // 2; step |= {run[m]} if len(run) in (1, 3) else set(run[max(0, m - 1):m + 1])
                    run = []
                n_ = sum(len(e[3]) for e in B); door = []
                for e in go:
                    b = e[1]; k = [q for q in go if abs(q[0] - e[0]) == 1]; hinge = 'left'
                    if k: right = (k[0][0] > e[0]) == (DIRS[CW[f]][0] + DIRS[CW[f]][1] > 0); hinge = 'left' if right else 'right'
                    door.append([((b[0], y, b[1]), self.T['door'] + DO % (f, 'lower', hinge)), ((b[0], y + 1, b[1]), self.T['door'] + DO % (f, 'upper', hinge))])
                D += door; G = {e[0] for e in go}; q = []
                small = n_ <= 2 and not go
                for u, b, top, V, walk, c in B:
                    for v in V:
                        p = (b[0], y + v, b[1])
                        if u in G and v < 2 or u in step and v < 3: continue
                        if v == 0 and air(g, (b[0], y - 1, b[1])) and not air(g, (b[0], y - 2, b[1])): q.append(((b[0], y - 1, b[1]), sill))
                        if small:
                            s = self.beside(b, y + v, f) or sill
                            q.append((p, s)); continue
                        wide = len(B) >= 4 and (u - B[0][0]) % 3 == 2 and u not in G and u - 1 not in G and u + 1 not in G and u != B[-1][0]
                        if v == 0: s = sill
                        elif wide: s = post
                        elif v % 5 == 4 and v < top - 1 and top > 6: s = bar + '[axis=%s]' % ax if '_log' in bar or 'basalt' in bar else bar
                        elif _gl == 'BLIND': s = 'bamboo_mosaic' if v == top - 1 and top > 3 else self.T['trap'].replace('dark_oak', 'bamboo') + TR % (f, 'bottom', 'true')
                        else: s = self.glass(u, v, top)
                        q.append((p, s))
                if q: W_.append((small, q))
        self.batch(D, 'door'); bad = []; self.batch([q for _s, q in W_], 'window', fail=bad)
        up = []                                                             # (one walked through there after all: then above the head only)
        for q in bad:
            low = {}
            for p, _s in q: low[(p[0], p[2])] = min(p[1], low.get((p[0], p[2]), 99))
            y0 = min(low.values()); u = [(p, s) for p, s in q if p[1] >= y0 + 2]
            if u: up.append(u)
        self.batch(up, 'window')

    def beside(self, b, y, f):
        """What the wall is made of next to a gap."""
        for q in (CW[f], CW[OPP[f]]):
            for k in (1, 2):
                t = self.g.get(b[0] + DIRS[q][0] * k, y, b[1] + DIRS[q][1] * k)
                if t and self.full(t): return t
        return None

    def full(self, s): return not any(k in s for k in ('pane', 'glass', 'stairs', 'slab', 'door', 'fence', '_wall', 'chest', 'barrel', 'lantern', 'candle', 'carpet', 'ladder', 'banner', 'pot', 'leaves', 'chain', 'bars', 'light', 'air', 'vine', 'bed'))

    def run(self):
        h = self.h
        if not h.start: return self.n
        h.R = self.walk(); h.rooms_ = None; rooms = h.rooms(); self.within = {(x, r.y, z) for r in rooms if not r.gallery for x, z in r.S}; self.feet(rooms); self.dips(); self.hatches()
        self.rails(rooms)
        if not h.kind.startswith(STALLS) and (h.n, h.kind) != ('dark', 'home_1'): self.close([r for r in rooms if not r.gallery])
        h.R = self.walk(); return self.n
