"""finery.py (r114, the user: "建築技法活用してもっと細かく凝って"): what a joiner and a mason do to a wall that a painter cannot. The rooms had their countries' colours, but the walls were flat sheets of them. Looked at beside the real rooms
(Kashan, Neuschwanstein, the Terem, Malbork, Nijo) what is missing is depth: hollows with an arch over them, piers between, a cornice that steps out, a post with a foot and a head, a seat in the window, a rose where the lamp hangs, a figure in the
middle of the floor. All of it ordinary blocks, each country its own shapes:

  relief     a wall in bays: a dado to the breast, piers, between them a hollow a block deep with an arch (round, pointed, or cut at all four corners as in China); something stands in it
  trim       the cornice under the ceiling, brackets under it where the room is high; heads and feet to free posts; a rose about each lamp's chain
  seats      a place before a window that the second wall has made deep: a bench with a cushion, closed over the head
  medal      the figure in the middle of a great floor"""
DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
ST = '[facing=%s,half=%s,shape=straight,waterlogged=false]'
TR = '[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]'
NICHE = '~niche'
FINE = ('banquet', 'council', 'library', 'royal', 'solar', 'chapel', 'study', 'bedroom', 'living', 'throne', 'treasury', 'school', 'tap', 'hall', 'pass')
ROUGH = ('store', 'attic', 'granary', 'smithy', 'guard', 'tack', 'workshop', 'mason')
# the cornice, the head of a post, what lies about a lamp's chain
CORNICE = {'folk': 'oak_stairs', 'folk_wa': None, 'folk_heian': None, 'folk_kara': 'mangrove_stairs', 'folk_sand': 'smooth_sandstone_stairs', 'folk_terra': None, 'folk_snow': 'birch_stairs', 'folk_jungle': 'dark_oak_stairs', 'dark': 'deepslate_tile_stairs', 'dark_ash': 'polished_blackstone_brick_stairs', 'dark_ice': 'smooth_quartz_stairs'}
HEAD = dict(CORNICE, folk_wa='dark_oak_stairs', folk_heian='spruce_stairs', folk_terra='mud_brick_stairs')
ROSE = {'folk': 'oak_trapdoor', 'folk_wa': 'spruce_trapdoor', 'folk_heian': 'spruce_trapdoor', 'folk_kara': 'mangrove_trapdoor', 'folk_sand': 'acacia_trapdoor', 'folk_terra': 'dark_oak_trapdoor', 'folk_snow': 'birch_trapdoor', 'folk_jungle': 'jungle_trapdoor', 'dark': 'dark_oak_trapdoor', 'dark_ash': 'waxed_exposed_copper_trapdoor', 'dark_ice': 'birch_trapdoor'}
# a pilaster beside a window, the shoulders of the arch over it
PIER = {'folk': ('stripped_oak_log[axis=y]', 'oak_stairs', 'oak_slab'), 'folk_wa': ('dark_oak_log[axis=y]', None, 'dark_oak_slab'), 'folk_heian': ('stripped_spruce_log[axis=y]', None, 'spruce_slab'), 'folk_kara': ('stripped_mangrove_log[axis=y]', 'mangrove_stairs', 'mangrove_slab'), 'folk_sand': ('smooth_sandstone', 'smooth_sandstone_stairs', 'smooth_sandstone_slab'),
        'folk_terra': ('packed_mud', 'mud_brick_stairs', 'mud_brick_slab'), 'folk_snow': ('stripped_birch_log[axis=y]', 'birch_stairs', 'birch_slab'), 'folk_jungle': ('dark_oak_log[axis=y]', 'dark_oak_stairs', 'dark_oak_slab'), 'dark': ('polished_blackstone', 'polished_blackstone_brick_stairs', 'polished_blackstone_brick_slab'),
        'dark_ash': ('polished_basalt[axis=y]', 'polished_blackstone_brick_stairs', 'polished_blackstone_brick_slab'), 'dark_ice': ('quartz_pillar[axis=y]', 'smooth_quartz_stairs', 'smooth_quartz_slab')}
# what stands in a hollow
NOOK = {'': ['^', 'c1', 'f1', 'c3', 'po', 'f2'], 'folk': ['f1', 'c1', '^', 'plate1', 'f2', 'c3'], 'folk_kara': ['po', 'f1', 'c1', 'f3', 'po'], 'folk_sand': ['^', 'po', 'c1', 'ls', 'plate2', 'f1'], 'folk_terra': ['po', 'c1', 'f1', 'po', 'c3'], 'folk_snow': ['c1', 'plate1', 'f2', 'c3', 'f1'], 'folk_jungle': ['f1', 'c1', 'po', 'f2'],
        'dark': ['c3', 'c1', 'c1', 'f1', 'ls'], 'dark_ash': ['c3', 'c1', 'ls', 'f1'], 'dark_ice': ['ls', 'c3', 'c1', 'f1']}


class Finery:
    flat = False
    plainly = False
    lo = hi = 0
    tall = 5

    # ---------------------------------------------------------------- where in its wall a place is
    def spans(self, r):
        """{(place, whither the wall looks): (first, last, how high it is all along)} of the plain stretch of wall it belongs to: from window to window, from door to corner."""
        L = {}; h = self.h
        for c, f, b in self.edges(r):
            u, w = (c[0], b[1]) if DIRS[f][0] == 0 else (c[1], b[0]); n = min(4, r.ceil.get(c, 3))
            if c in r.keep or any(not h.solid(b[0], r.y + v, b[1]) or self.clear(b, r.y + v) or 'door' in (self.g.get(b[0], r.y + v, b[1]) or '') for v in range(n)): continue
            L.setdefault((f, w), []).append((u, c))
        out = {}
        for (f, _w), P in L.items():
            P.sort(); run = [P[0]]
            for p in P[1:] + [None]:
                if p and p[0] == run[-1][0] + 1: run.append(p); continue
                t = sorted(r.ceil.get(c, 3) for _u, c in run)[len(run) // 2]
                for _u, c in run: out[(c, f)] = (run[0][0], run[-1][0], t)
                run = [p]
        return out

    def at_wall(self, spans, c, f): self.lo, self.hi, self.tall = spans.get((c, f), (0, 0, 3))

    def centres(self, n, h):
        """Where the bays of this stretch have their middles: as many as find room, a pier's breadth free at either end."""
        lo, hi = self.lo, self.hi; m = (lo + hi) // 2; ok = lambda c: lo <= c - h - 1 and c + h + 1 <= hi
        A = [c for c in range(m - 40 * n, m + 40 * n + 1, n) if ok(c)] if hi - lo < 200 else []; B = [c for c in range(m - 40 * n - n // 2, m + 40 * n + 1, n) if ok(c)] if hi - lo < 200 else []
        return B if len(B) > len(A) else A

    def bay(self, u, n, h=1):
        """How far it is from the middle of its bay, and whether there is one."""
        C = self.centres(n, h)
        if not C: return u - (self.lo + self.hi) // 2, False
        c = min(C, key=lambda c: abs(u - c)); return u - c, abs(u - c) <= n // 2

    def thick(self, r):
        """How much of each side is wall two deep: there the hollows are cut into the wall itself, elsewhere a second wall is set before it."""
        if getattr(r, 'sides', None) is None:
            n = {}
            for c, f, b in self.edges(r):
                q = (b[0] - DIRS[f][0], b[1] - DIRS[f][1]); k = all(self.whole(b[0], r.y + v, b[1]) and self.whole(q[0], r.y + v, q[1]) for v in (1, 2)); a = n.setdefault(f, [0, 0]); a[0] += 1; a[1] += k
            r.sides = {f: a[1] / a[0] for f, a in n.items()}
        return r.sides

    def mostly(self, r):
        """The height most of a ceiling has, if two thirds of it have that or more (an arch or a beam at its edge makes no loft of a hall)."""
        t = sorted(r.ceil.values()); return t[len(t) // 3] if t else 0

    def shown(self, use):
        """Rooms whose walls are worked: the good ones, and in a palace those too where many come."""
        return use in FINE or self.castle and use in ('mess', 'dorm', 'bath', 'kitchens', 'armoury', 'weave', 'herbal')

    def grand(self, r):
        """A great room of a palace, or the best one of a great house: wide enough to give up a course all round."""
        x0, x1, z0, z1 = self.box(r); return self.shown(self.use_) and not r.throne and (not r.sloped or self.mostly(r) >= 4) and min(x1 - x0, z1 - z0) >= 7 and len(r.all) >= (64 if self.castle else 70) and (self.castle or self.rich)

    def hollow(self, else_): return else_ if self.flat else NICHE

    def relief(self, u, v, t, f, n, w, dado, pier, field, stair, band=None, low=2, kind='round', over=None, flank=None):
        L = self.hi - self.lo + 1; low = min(low, max(1, self.tall - 2))
        if L < w + 2: w, n = 1, 3 if L < 5 else 4
        h = w // 2; k, whole = self.bay(u, n, h); d = abs(k); T = self.tall; a = min(T - 1, low + 1 if T <= 5 else low + 2); plus = 'east' if f in ('north', 'south') else 'south'; end = u in (self.lo, self.hi) and L >= 5
        if v < low: return dado(v, d, k)
        if v >= t - 1 and T > a + 1: return band or field
        if d > h or not whole or T < low + 2: return pier if end or whole and d == n // 2 or not whole and L >= 7 and d == n // 2 else flank if flank and d == h + 1 else field
        way = plus if k > 0 else OPP[plus]
        if v == low and kind == 'moon' and h and d == h and T >= low + 4: return field if self.flat else stair + ST % (way, 'bottom')
        if v < a: return self.hollow(field)
        if v == a: return self.hollow(field) if d < h or not h else field if self.flat else stair + ST % (way, 'top')
        if v == a + 1 and kind == 'pointed' and d == 0 and h and v < T - 1: return self.hollow(field)
        return over or field

    # ---------------------------------------------------------------- a wall that can neither be cut nor doubled
    def bays(self, r, use):
        """Between and beside its windows stand pilasters with a foot and a head, over each window an arch from one to the other."""
        if not self.shown(use) or r.throne or len(r.S) < 36 or self.h.n == 'folk_heian' and self.castle: return
        x0, x1, z0, z1 = self.box(r); th = self.thick(r); pier, st, sl = PIER[self.h.n]
        if min(x1 - x0, z1 - z0) < 5: return
        E = {}
        for c, f, b in self.edges(r):
            u, w = (c[0], b[1]) if DIRS[f][0] == 0 else (c[1], b[0]); E.setdefault((f, w), []).append((u, c, b))
        for (f, _w), L in sorted(E.items()):
            if th.get(f, 0) >= .6 or len(L) < 4 or any(c in r.lined for _u, c, _b in L): continue
            L.sort(); at = {u: (c, b) for u, c, b in L}; win = {u for u, c, b in L if any(self.clear(b, r.y + v) for v in (1, 2, 3))}; plus = 'east' if f in ('north', 'south') else 'south'
            P = {u + s for u in win for s in (1, -1)} - win; blank = sorted(set(at) - win - P)
            for u in blank:
                if all(abs(u - q) >= 4 for q in P): P.add(u)
            done = set()
            for u in sorted(P):
                if u not in at: continue
                c, b = at[u]; t = r.ceil[c]; H = min(t, 7) if t > 9 else t
                if c in r.keep or c in r.busy or c in r.block or t < 3 or not all(self.h.solid(b[0], r.y + v, b[1]) for v in range(min(3, H))) or 'door' in (self.g.get(b[0], r.y, b[1]) or ''): continue
                if self.put(r, [(c[0], v, c[1], pier) for v in range(H)], f):
                    done.add(u)
                    if st and H >= 5:                                       # its head, to either hand
                        for s in (1, -1):
                            q = at.get(u + s)
                            if q and u + s not in win and u + s not in done and self.g.empty(q[0][0], r.y + H - 1, q[0][1]) and r.ceil[q[0]] >= H: self.set(q[0][0], r.y + H - 1, q[0][1], st + ST % (OPP[plus] if s > 0 else plus, 'top'))
            run = []
            for u in sorted(win) + [None]:                                  # over each window, from pilaster to pilaster
                if u is not None and (not run or u == run[-1] + 1): run.append(u); continue
                if run and (run[0] - 1 in done or run[-1] + 1 in done):
                    v = max((q for w in run for q in range(1, 9) if self.clear(at[w][1], r.y + q)), default=0) + 1
                    for w in run:
                        c = at[w][0]
                        if v >= 9 or v >= r.ceil[c] or v < 3 or not self.g.empty(c[0], r.y + v, c[1]): continue
                        s = st + ST % (OPP[plus], 'top') if st and w == run[0] and w - 1 in done and len(run) > 1 else st + ST % (plus, 'top') if st and w == run[-1] and w + 1 in done and len(run) > 1 else sl + '[type=top,waterlogged=false]'
                        self.set(c[0], r.y + v, c[1], s)
                run = [u] if u is not None else []

    STRIP = {'folk': 'spruce_trapdoor', 'folk_kara': 'mangrove_trapdoor', 'folk_sand': 'jungle_trapdoor', 'folk_snow': 'birch_trapdoor', 'folk_jungle': 'jungle_trapdoor', 'dark': 'dark_oak_trapdoor', 'dark_ash': 'waxed_exposed_copper_trapdoor'}

    def strips(self, r, use):
        """On walls that stayed flat: laths from the breast to the ceiling, a head on each, a rail between at the height of the breast; the field framed by them. They stand out a hand's breadth and take nothing of the floor."""
        t_ = self.STRIP.get(self.h.n); st = PIER[self.h.n][1]
        if not t_ or not self.shown(use) or r.throne or len(r.S) < 24 or not getattr(self.h, 'lining', True): return
        E = {}; g = self.g
        for c, f, b in self.edges(r):
            u, w = (c[0], b[1]) if DIRS[f][0] == 0 else (c[1], b[0]); E.setdefault((f, w), []).append((u, c, b))
        for (f, _w), L in sorted(E.items()):
            L = sorted((u, c, b) for u, c, b in L if c not in r.lined); run = []
            for e in L + [None]:
                if e and (not run or e[0] == run[-1][0] + 1) and r.ceil[e[1]] >= 4 and all(self.sound(e[2], r.y + v) for v in (2, 3)): run.append(e); continue
                if len(run) >= 4:
                    m = (run[0][0] + run[-1][0]) // 2; P = [e2 for e2 in run if (e2[0] - m + 2) % 4 == 0 or e2 in (run[0], run[-1]) and len(run) >= 6 and (e2[0] - m + 2) % 4 in (0, 2)]
                    for u, c, b in P:
                        H = min(r.ceil[c], 7 if r.high > 9 else 9)
                        if not all(g.empty(c[0], r.y + v, c[1]) for v in range(2, H)): continue
                        for v in range(2, H - 1):
                            if self.sound(b, r.y + v): self.set(c[0], r.y + v, c[1], t_ + TR % (f, 'bottom', 'true'))
                        if st and self.sound(b, r.y + H - 1): self.set(c[0], r.y + H - 1, c[1], st + ST % (OPP[f], 'top'))
                run = [e] if e and r.ceil[e[1]] >= 4 and all(self.sound(e[2], r.y + v) for v in (2, 3)) else []

    # ---------------------------------------------------------------- what comes into the hollows
    def nooks(self, r, use):
        if not getattr(self, 'cut', None): return
        S = set(self.cut); self.cut = []
        for x, y, z in sorted(S):
            g = self.g
            if not g.empty(x, y, z): continue
            if (x, y - 1, z) in S or not self.h.solid(x, y - 1, z):
                if (x, y + 1, z) not in S and self.h.solid(x, y + 1, z) and (x + z + y) % 7 == 0 and self.h.n not in ('folk_heian',) and (x, y - 1, z) in S: self.set(x, y, z, self.T['lamp'] + '[hanging=true,waterlogged=false]')
                continue
            f = next((q for q, (dx, dz) in DIRS.items() if (x + dx, z + dz) in r.S or (x + dx, z + dz) in r.all), 'south')
            if use in ('library', 'study', 'school') and (x + z) % 3: self.set(x, y, z, 'bookshelf'); continue
            if self.rng.random() < (.62 if self.poor else .8):
                s = self.h.token(self.rng.choice(NOOK.get(self.h.n, NOOK[''])), f)
                if s: self.set(x, y, z, s)

    # ---------------------------------------------------------------- the seat in the window
    def seats(self, r, use):
        if use in ROUGH or self.plainly: return
        W = getattr(r, 'lined', set())
        for c, f, b in self.edges(r):
            s = (DIRS[f][1], DIRS[f][0]); side = [any((c[0] + s[0] * k * q, c[1] + s[1] * k * q) in W for k in (1, 2)) for q in (1, -1)]
            if not all(side) or c in r.busy or c in r.keep or not (self.clear(b, r.y + 1) or self.clear(b, r.y + 2)): continue
            top = r.ceil[c]
            for v in range(3, top):                                         # closed over the head where the window ends
                if self.clear(b, r.y + v) or not self.g.empty(c[0], r.y + v, c[1]): continue
                n = next((self.g.get(c[0] + s[0] * q, r.y + v, c[1] + s[1] * q) for q in (1, -1, 2, -2) if (c[0] + s[0] * q, c[1] + s[1] * q) in W), None)
                if n and 'stairs' not in n and 'air' not in n: self.set(c[0], r.y + v, c[1], n)
            if r.off[c] == 1 and r.fine({c}) and self.g.empty(c[0], r.y, c[1]) and self.g.empty(c[0], r.y + 1, c[1]):
                self.set(c[0], r.y, c[1], self.h.token('us', f)); self.set(c[0], r.y + 1, c[1], self.T['c1' if (c[0] + c[1]) % 2 else 'c2'] + '_carpet'); r.block.add(c); r.busy.add(c)

    # ---------------------------------------------------------------- cornice, posts, roses
    def trim(self, r, use):
        if use in ROUGH or r.sloped and not self.grand(r): return
        n = self.h.n; g = self.g; top = self.level(r); co = CORNICE.get(n)
        if co and top >= 5 and len(r.S) >= 20:
            self.ring(r, lambda i, c, f: co + ST % (OPP[f], 'top'), 5)
            if top >= 7: self.ring(r, lambda i, c, f: self.T['trap'] + TR % (f, 'top', 'true') if (c[0] + c[1]) % 2 else None, 7, 2)      # and little brackets under it
        hd = HEAD[n]; posts = 0
        for x, z in sorted(r.all | {q for q in getattr(r, 'posts', ())}):
            t = r.ceil.get((x, z), 0) if (x, z) in r.S and not self.h.solid(x, r.y, z) else top
            if not self.h.solid(x, r.y, z) or not self.h.solid(x, r.y + 1, z) or t < 5 or not all(self.whole(x, r.y + v, z) for v in range(t - 1)): continue
            Q = [(x + dx, z + dz, f) for f, (dx, dz) in DIRS.items() if (x + dx, z + dz) in r.all and not self.h.solid(x + dx, r.y + 1, z + dz)]
            if len(Q) < 3: continue
            v = t - 2 if self.h.solid(x, r.y + t - 1, z) and any(self.h.solid(a, r.y + t - 1, b) for a, b, _f in Q) else t - 1
            for a, b, f in Q:
                if g.empty(a, r.y + v, b) and v >= 3: self.set(a, r.y + v, b, hd + ST % (OPP[f], 'top'))
            if self.castle and len(r.S) >= 90 and all((a, b) in r.S and (a, b) not in r.keep and (a, b) not in r.busy and (a, b) not in r.block and g.empty(a, r.y, b) for a, b, _f in Q) and r.fine({(a, b) for a, b, _f in Q}):
                for a, b, f in Q: self.set(a, r.y, b, hd + ST % (OPP[f], 'bottom')); r.block.add((a, b))
            posts += 1
        for x, z in r.S:                                                    # a rose about every chain
            v = r.ceil[(x, z)] - 1; s = g.get(x, r.y + v, z) or ''
            if v < 3 or not ('chain' in s or 'hanging=true' in s): continue
            for f, (dx, dz) in DIRS.items():
                q = (x + dx, z + dz)
                if q in r.S and r.ceil[q] == v + 1 and g.empty(q[0], r.y + v, q[1]): self.set(q[0], r.y + v, q[1], ROSE[n] + TR % (f, 'top', 'false'))

    def whole(self, x, y, z): s = self.g.get(x, y, z) or ''; return self.h.solid(x, y, z) and not any(k in s for k in ('stairs', 'slab', 'pane', 'fence', 'door', 'chest', 'bed', 'shelf', 'barrel', 'pot', 'table'))

    # ---------------------------------------------------------------- the figure in the middle of the floor
    def medal(self, r, use):
        if not self.rich or use in ROUGH or use in ('kitchens', 'bath', 'weave', 'mess', 'armoury') or not getattr(self.h, 'paint', True) or self.h.n in ('folk_wa', 'folk_heian'): return
        x0, x1, z0, z1 = self.box(r); w = min(x1 - x0, z1 - z0) + 1
        if w < 8: return
        R = 3 if w >= 11 else 2; cx, cz = (x0 + x1) // 2, (z0 + z1) // 2; Q = [(cx + a, cz + b) for a in range(-R, R + 1) for b in range(-R, R + 1)]
        bare = [q for q in Q if q in r.S and self.g.empty(q[0], r.y, q[1]) and self.h.solid(q[0], r.y - 1, q[1]) and self.whole_floor(q[0], r.y - 1, q[1]) and (q[0], r.y - 1, q[1]) not in r.fixed]
        if len(bare) < .8 * len(Q): return
        for x, z in bare:
            s = self.figure(x - cx, z - cz, R)
            if s: self.set(x, r.y - 1, z, s)

    def figure(self, a, b, R):
        d, e = abs(a), abs(b); m = max(d, e); n = self.h.n; far = (a * a + b * b) ** .5; ring = abs(far - R) < .5; GL = '_glazed_terracotta[facing=%s]' % ('north' if a < 0 and b < 0 else 'east' if b < 0 else 'south' if a >= 0 else 'west')
        if n == 'folk': return 'polished_deepslate' if ring else 'chiseled_quartz_block' if m == 0 else 'yellow_terracotta' if d == e else 'red_terracotta' if a * b == 0 else 'polished_diorite' if far < R else None
        if n == 'folk_kara': return 'polished_deepslate' if ring else 'yellow_terracotta' if m == 0 or d == e == 1 else 'red_terracotta' if abs(far - R + 1.4) < .6 else 'smooth_quartz' if far < R else None
        if n == 'folk_sand': return 'blue' + GL if m <= 1 else 'white_terracotta' if d == e or a * b == 0 else 'light_blue' + GL if m <= 2 else 'cut_sandstone' if m == R else None
        if n == 'folk_terra': return 'yellow_terracotta' if m == 0 or d + e == 1 else 'red_terracotta' if ring else 'orange_terracotta' if (d == e or a * b == 0) and far < R else 'white_terracotta' if far < R else None
        if n == 'folk_snow': return 'orange' + GL if m <= 1 else 'red_terracotta' if ring else 'lime' + GL if far < R and d == e else 'yellow_terracotta' if far < R else None
        if n == 'folk_jungle': return 'gold_block' if m == 0 else 'dark_prismarine' if d == e else 'yellow_terracotta' if ring else 'smooth_quartz' if far < R else None
        if n == 'dark': return 'gilded_blackstone' if m == 0 else 'polished_diorite' if a * b == 0 and far <= R else 'polished_blackstone' if ring else 'purple_terracotta' if far < R else None
        if n == 'dark_ash': return 'waxed_copper_bulb[lit=true,powered=false]' if m == 0 else 'waxed_exposed_copper_grate' if a * b == 0 and far < R else 'waxed_cut_copper' if ring else 'polished_blackstone' if far < R else None
        if n == 'dark_ice': return 'sea_lantern' if m == 0 else 'blue_ice' if a * b == 0 or d == e else 'packed_ice' if ring else None
        return None

    def finish(self, r, use):
        """After all else: the last touches."""
        self.seats(r, use); self.nooks(r, use); self.strips(r, use); self.trim(r, use); self.medal(r, use)
