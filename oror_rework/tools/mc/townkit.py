"""townkit.py (r114, the user: "もっと城とかの構造学とかマイクラ建築を勉強して あと街も同じ感じで作っていって デザインをもっとよくして KUNさんの建築企画とか調べてみ"): the hands for the towns' houses, on top of grandkit.py.

What was read, and where it is in here:
- the frame stands out, the wall between lies back a block; braces in the corners of every bay, sills, shutters, boxes: no wall is one flat sheet (timber, casement).
- each floor juts out over the one below, on brackets, and the brackets are to be seen (jetty); a foot of stone keeps the wood off the grass (plinth).
- a steep roof that eases off at its eaves and comes out well over the wall, edged in another stuff, its gable framed like the wall (saddle).
- the ground before a house belongs to the house: paving, a fence, a tree, what they work with (yard and the little things).
- a street is narrow, its houses close to one another and turned to it, and at its end something high is seen (realm/Land.java, street).
A house is painted first (Castle.paint) and furnished after (furnish), for what stands in it leans on real blocks."""
import canopy
import math
from grandkit import *  # noqa: F401,F403
from grandkit import ODD, Castle, Mat, AIR, OPP, DIRS, CW, CCW, stair, lantern, S, connect  # noqa: F401
from housekit import Home, SETS, is_open  # noqa: F401
from growthgen import Plan

C = 30                                                                  # the middle of a house's grid
FULL = {'home_1': [('bed', 'high', 2), ('chest', 'low', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('barrel', 'low', 1), ('shelf', 'high', 1), ('pot', 'low', 1)],
        'home_2': [('bed', 'high', 3), ('chest', 'low', 1), ('chest', 'high', 1), ('craft', 'low', 1), ('smoker', 'low', 1), ('shelf', 'high', 2), ('barrel', 'low', 2), ('pot', 'high', 1), ('loom', 'low', 1)],
        'home_3': [('bed', 'high', 4), ('chest', 'low', 1), ('barrel', 'low', 2), ('craft', 'low', 1), ('smoker', 'low', 1), ('loom', 'low', 1), ('shelf', 'high', 3), ('pot', 'low', 2), ('chest', 'high', 1)],
        'store': [('chest', 'low', 5), ('barrel', 'low', 7), ('hay', 'low', 6), ('pot', 'low', 2)],
        'forge': [('blast', 'low', 2), ('smith', 'low', 2), ('anvil', 'low', 2), ('craft', 'low', 1), ('stonecutter', 'low', 1), ('grindstone', 'low', 1), ('chest', 'low', 2), ('barrel', 'low', 2), ('cauldron', 'low', 1), ('rack', 'low', 3)],
        'tavern': [('bed', 'high', 6), ('smoker', 'low', 2), ('chest', 'low', 1), ('barrel', 'low', 5), ('shelf', 'high', 2), ('pot', 'low', 2)],
        'barracks': [('bed', 'high', 8), ('chest', 'low', 2), ('fletch', 'low', 1), ('smith', 'low', 1), ('rack', 'low', 4), ('barrel', 'low', 2), ('chest', 'high', 1)],
        'tower': [('chest', 'low', 1), ('barrel', 'low', 1)]}


def whole(st):
    """The full block a stair is cut from."""
    n = st[:-7]; return {v: k for k, v in ODD.items()}.get(n) or (n + '_planks' if n in ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'bamboo', 'crimson', 'warped') else n)


class House(Castle, Home):
    mid = (30, 30)

    def __init__(self, nm, P, seed=0, **roles):
        Castle.__init__(self, nm, P, seed, **roles); self.nm = nm; self.keepoff = set(); self.lim = (-20, 90); self.W = P.get('log') or P['post'].split('[')[0]; self.gate = None
        p = self.p = Plan.__new__(Plan); p.g, p.P, p.n, p.dark, p.dir, p.save = self.g, P, nm, self.dark, self.dir, self.save

    def log(self, a='y', w=None): return (w or self.W) + '[axis=%s]' % a
    def tr(self, f, half='bottom', open_=True, w=None): return '%s[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]' % (w or self.P['trap'], f, half, str(open_).lower())
    def wst(self, f, half='bottom', w=None): return stair(w or self.P['st'], f, half)
    def wsb(self, t='bottom', w=None): return (w or self.P['slab']) + '[type=%s,waterlogged=false]' % t
    def leaf(self, n): return S(n, distance='1', persistent='true', waterlogged='false')

    # ================================================================================================ the walls
    def plinth(self, x0, z0, x1, z1, h=1, floor='#floor', batter=True, role='base'):
        """The floor, a foot of stone h high about it, its lowest course spreading."""
        g, B_ = self.g, Mat(role)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                e = x in (x0, x1) or z in (z0, z1); g.set(x, 0, z, B_.b if e else floor); self.floors[(x, z)] = 0
                for y in range(1, h + 1): g.set(x, y, z, B_.b if e else AIR)
        if batter:
            for f, n, at in self.sides(x0, z0, x1, z1):
                for q in range(-1, n + 2):
                    x, z = at(q, 1); g.put(x, 1, z, B_.st(OPP[f])); g.put(x, 0, z, B_.b)

    def posts(self, n, bay):
        m = max(1, round(n / bay)); return sorted({round(n * i / m) for i in range(m + 1)})

    def timber(self, x0, z0, x1, z1, y0, h, bay=4, fill='#wall', win='*', brace=True, floor='#floor', low=None, w=None, tall=2, box=True, shut=True, glass='#glass', skip=(), sides='nsew', head=True, pw=None, sunk=False, deep=0, stud=True):
        """One storey: posts and beams in the outer plane, the wall a block behind them. win: which bays have windows: '*', or {(side letter, bay)}; skip: bays left without. sunk: it stands on a foot of stone, and its floor lies below. deep: how far the wall lies behind its frame (0: flush, as real timber frames are, what stands out being the sills, the shutters and the floors over it)."""
        g = self.g; w = w or self.W; pw = pw or w
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                d = min(x - x0, x1 - x, z - z0, z1 - z)
                for y in range(y0, y0 + h + 1):
                    s = (floor if d else None) if y in (y0, y0 + h) else fill if d == deep else AIR
                    if y == y0 and d and sunk: s = '#base' if d == deep else AIR
                    if s: g.set(x, y, z, s)
        for f, n, at in self.sides(x0, z0, x1, z1, sides):
            inn = OPP[f]; ax = 'x' if f in ('north', 'south') else 'z'; P_ = self.posts(n, bay)
            for q in range(n + 1):
                x, z = at(q, 0)
                if y0 > 0: g.set(x, y0, z, self.log(ax, w))
                if head: g.set(x, y0 + h, z, self.log(ax, w))
            for q in P_:
                x, z = at(q, 0)
                for y in range(y0 + 1, y0 + h): g.set(x, y, z, self.log('y', pw))
            for i in range(len(P_) - 1):
                lo, hi = P_[i] + 1, P_[i + 1] - 1; m = hi - lo + 1
                if m < 1: continue
                if brace and m >= 2 and h >= 4:
                    for q, s in ((lo, CCW[inn]), (hi, CW[inn])):
                        if deep: x, z = at(q, 0); g.set(x, y0 + h - 1, z, self.wst(s, 'top'))
                fach = self.P.get('fach') and fill == '#wall'
                if not deep and stud and h >= 4 and m >= 2 and not fach:             # a rail under the windows in the end bays: the frame's own drawing
                    if i in (0, len(P_) - 2):
                        for q in range(lo, hi + 1): x, z = at(q, 0); g.set(x, y0 + 1, z, self.log(ax, w))
                if low:
                    for q in range(lo, hi + 1): x, z = at(q, -deep); g.set(x, y0 + 1, z, low)
                if (f[0], i) in skip or win != '*' and (f[0], i) not in win: continue
                self.casement(at, lo, hi, y0, h, f, tall, box, shut, glass, -deep, y0 in self.brace_at and f == 'south' if fach else False)

    def climb(self, share=.42):
        """Ivy and roses up a wall: from the ground between the windows of the sides and the back, broad below, thin above, flowers in it; a bed at its foot."""
        g, R = self.g, self.g.rng; roles = ['#' + r for r in ('wall', 'stonew', 'base') if r in self.roles]; bloom = self.P.get('climb')
        for f, (dx, dz) in DIRS.items():
            sx, sz = abs(dz), abs(dx); col = {}
            for (x, y, z), s in g.c.items():
                if y and s.split('|')[0] in roles + ['minecraft:' + self.W, self.W] or y and s.startswith(self.W): 
                    if g.empty(x + dx, y, z + dz): col.setdefault((x * abs(dx) + z * abs(dz), x * sx + z * sz), set()).add(y)
            for (c, u), Y in sorted(col.items()):
                if R.random() > share * .22 or not {2, 3, 4} <= Y: continue
                for w, q in ((0, 4 + R.randrange(5)), (1, 2 + R.randrange(3)), (-1, 1 + R.randrange(3))):
                    for y in range(1, q + 1):
                        x, z = (u + w) * sx + (c + dx) * abs(dx), (u + w) * sz + (c + dz) * abs(dz)
                        if not g.empty(x, y, z) or y not in col.get((c, u + w), ()) or f == 'south' and y < 3 and abs(x - self.start[0]) < 4: break
                        g.set(x, y, z, self.leaf(bloom) if y <= q - 2 and w == 0 or y == 1 else 'vine[east=%s,north=%s,south=%s,up=false,west=%s]' % tuple(str(OPP[f] == e).lower() for e in ('east', 'north', 'south', 'west')))

    def mural(self, role='wall', line='pale', low=12):
        """A painted band along each wall, where the wall is least broken by its windows and doors: two courses of glazed tile, whose figures are finer than a block, between two lines."""
        g = self.g; W0 = '#' + role; do = {}
        for f, (dx, dz) in DIRS.items():
            sx, sz = abs(dz), abs(dx); planes = {}
            for (x, y, z), s in g.c.items():
                if s == W0 and 0 < y <= low and g.empty(x + dx, y, z + dz): planes.setdefault(x * abs(dx) + z * abs(dz), {}).setdefault(y, set()).add(x * sx + z * sz)
            for c, M in planes.items():
                us = set().union(*M.values())
                if len(us) < 5: continue
                for pat, need in (((line, 'mural', 'mural', line), .62), ((line, 'mural', line), .5), (('mural',), .45)):      # what the wall has room for
                    H_ = len(pat); rows = [v for v in M if all(v + i in M for i in range(H_)) and v > 1]
                    if not rows: continue
                    v0 = max(rows, key=lambda v: (min(len(M[v + i]) for i in range(H_)), v))
                    if min(len(M[v0 + i]) for i in range(H_)) < need * len(us): continue
                    for i, r in enumerate(pat):
                        for u in M[v0 + i]: do[(u * sx + c * abs(dx), v0 + i, u * sz + c * abs(dz))] = '#' + r
                    break
        for p, s in do.items(): g.set(*p, s)

    brace_at = ()                                                       # on which floors the street front has its braces drawn (banners: they are few, for they cost)
    FACH = ('brown', dict(l=('border', 'stripe_downright'), r=('border', 'stripe_downleft'), x=('border', 'cross')))

    def brace(self, x, y, z, f, how):
        """A panel of timber framing two high: white cloth, a frame and a brace across it in brown (the third video: "木骨を旗で")."""
        col, W_ = self.FACH; self.g.set(x, y, z, 'white_wall_banner[facing=%s]' % f, {'id': 'minecraft:banner', 'patterns': [{'pattern': 'minecraft:' + q, 'color': col} for q in W_[how]]})

    def casement(self, at, lo, hi, y0, h, f, tall=2, box=True, shut=True, glass='#glass', back=-1, brace=False):
        """A window: the glass back in the wall, a sill on which flowers stand, shutters laid open against the wall."""
        g, R = self.g, self.g.rng; m = hi - lo + 1; wd = 1 if m in (1, 3) else 2 if m in (2, 4) else 3; a = lo + (m - wd) // 2; tall = min(tall, h - 3); green = box and self.P.get('bush') and self.P.get('flowers') and R.random() < .35; y1 = y0 + (2 if h > 3 else 1)
        for q in range(a, a + wd):
            for y in range(y1, y1 + max(1, tall)):
                x, z = at(q, back); g.set(x, y, z, glass)
            if box:
                x, z = at(q, back + 1)
                if g.empty(x, y1 - 1, z): g.set(x, y1 - 1, z, self.leaf(self.P['bush']) if green else self.tr(f, 'top', False))
        if box and not green and self.P.get('flowers') and R.random() < self.P.get('bloomy', .5):
            for q in range(a, a + wd): x, z = at(q, back + 1); g.put(x, y1, z, 'potted_' + R.choice(self.P['flowers']))
        if self.P.get('fach') and tall >= 1:                            # the cross of mullion and transom before the glass: a trapdoor of pale wood laid flat against it
            for q in range(a, a + wd):
                for y in range(y1, y1 + max(1, tall)):
                    x, z = at(q, back + 1)
                    if g.empty(x, y, z) or 'potted' in (g.get(x, y, z) or '') and tall < 2: g.set(x, y, z, self.tr(f, w='oak_trapdoor'))      # (where flowers stand on the sill, they stand before the lower panes)
        if brace and m >= 3 and wd < 3 and tall == 2:
            for q, how in ((a - 1, 'l'), (a + wd, 'r')): x, z = at(q, back + 1); self.brace(x, y1 + 1, z, f, how) if g.empty(x, y1, z) and g.empty(x, y1 + 1, z) else None
        elif shut and m >= 3 and wd < 3:
            for q in (a - 1, a + wd):
                for y in range(y1, y1 + max(1, tall)): x, z = at(q, back + 1); g.put(x, y, z, self.tr(f))

    def jetty(self, x0, z0, x1, z1, y, bay=4, out=1, sides='s', w=None):
        """Under the floor that juts out: a bracket at each post, the ends of its joists between."""
        g = self.g
        for f, n, at in self.sides(x0, z0, x1, z1, sides):
            P_ = set(self.posts(n, bay)); ax = 'z' if f in ('north', 'south') else 'x'
            for q in range(n + 1):
                x, z = at(q, 1)
                if q in P_: g.set(x, y - 1, z, self.wst(OPP[f], 'top'))
                elif q % 2 and out: g.put(x, y - 1, z, self.wsb('top'))

    def entry(self, x, z, face='south', y=1, two=False, hood=True, arch=True, lamp=True, path=3, deep=1):
        """The door, set back in its wall, a step of stone, a little roof over it, lamps. x, z: where the door hangs."""
        g, B_ = self.g, Mat('base'); dx, dz = DIRS[face]; sx, sz = abs(dz), abs(dx); inn = OPP[face]; qs = (0, 1) if two else (0,)
        for q in range(-1, 3 if two else 2):                            # the frame
            for v in range(0, 3):
                a, b = x + sx * q, z + sz * q
                if q not in qs or v == 2: g.set(a, y + v, b, self.log('y') if q not in qs else self.log('x' if sx else 'z'))
        self.door(x, y, z, face, False, two)
        for q in qs:
            for k_ in range(1, deep + 1):
                for v in (0, 1): g.set(x + sx * q + dx * k_, y + v, z + sz * q + dz * k_, AIR)
                g.set(x + sx * q + dx * k_, y - 1, z + sz * q + dz * k_, B_.b)
                g.put(x + sx * q + dx * k_, y + 2, z + sz * q + dz * k_, self.log('x' if sx else 'z')) if k_ < deep else None
            for v in (0, 1): g.set(x + sx * q - dx, y + v, z + sz * q - dz, AIR)
        if hood:
            for q in range(-1, 3 if two else 2):
                for k_ in range(deep, deep + 2):
                    s = Mat('roof').st(inn) if k_ == deep + 1 else Mat('roof').sb('bottom')
                    a, b = x + sx * q + dx * k_, z + sz * q + dz * k_; g.set(a, y + 2 + (1 if k_ == deep else 0), b, s)
        if lamp:
            for q in (-1, 2 if two else 1):
                a, b = x + sx * q + dx * (deep + (1 if hood else 0)), z + sz * q + dz * (deep + (1 if hood else 0)); g.put(a, y + 1, b, lantern(self.P['lamp'], True)) if hood else g.put(a, y + 1, b, '%s[facing=%s]' % ('soul_wall_torch' if self.dark else 'wall_torch', face))
        for k_ in range(1, deep + 3):                                   # the spreading foot of the wall stops before the door
            for q in range(-1, 3 if two else 2) if k_ > deep else qs:
                a, b = x + sx * q + dx * k_, z + sz * q + dz * k_
                if y == 1 and '|st|' in (g.get(a, 1, b) or ''): g.set(a, 1, b, AIR)
        for k_ in range(deep, deep + path + 1):
            for q in range(-1 if path > 2 else 0, (3 if two else 2) if path > 2 else (2 if two else 1)):
                a, b = x + sx * q + dx * k_, z + sz * q + dz * k_
                if g.empty(a, 0, b) and g.empty(a, 1, b) or k_ > deep: g.put(a, 0, b, '#pave')

    # ================================================================================================ the roofs
    def saddle(self, x0, z0, x1, z1, y, axis='x', pitch=1.0, over=2, end=1, role='roof', flare=2, fill='#wall', edge=None, frame=True, ridge='ridge', ends=(True, True), window=True, w=None, back=0, ball=None, hip=0, cap=True):
        """Two steep sides that ease off at the eaves; a board of wood along each edge; the gable a block back, framed. y: the wall's head. Returns how high its ridge is."""
        g, R, T = self.g, Mat(role), Mat(ridge); u0, u1, v0, v1 = (x0, x1, z0, z1) if axis == 'x' else (z0, z1, x0, x1); m = (v0 + v1) / 2; P = (lambda u, v: (u, v)) if axis == 'x' else (lambda u, v: (v, u))
        rise = lambda d: d * .5 if d <= flare else flare * .5 + (d - flare) * pitch
        base = over - rise(over); H = {}; e0, e1 = u0 - (end if ends[0] else 0), u1 + (end if ends[1] else 0); yy0 = y - 1 - 0
        lift = 1 - rise(over)                                           # the sheet lies on the wall's head
        for u in range(e0, e1 + 1):
            for v in range(v0 - over, v1 + over + 1):
                d = min(v - (v0 - over), (v1 + over) - v)
                if hip: d = min(d, min(u - e0, e1 - u) * hip + (0 if hip >= 1 else hip * 2))
                H[P(u, v)] = 1 + math.floor((rise(d) + lift) * 2) / 2
        T_ = self.field(H, role, y); hh = lambda v: max(0, int(math.ceil(H[P((u0 + u1) // 2, v)])) - 1)
        top = y + int(math.ceil(max(H.values()))); wx, wz = ('west', 'east') if axis == 'x' else ('north', 'south'); ew = edge or self.P['st']; pl = self.P['plank'] if edge is None else whole(edge)
        if not hip:
            for u, f, on in ((u0, wx, ends[0]), (u1, wz, ends[1])):
                if not on: continue
                du = -1 if u == u0 else 1; peak = max(hh(v) for v in range(v0, v1 + 1))
                for v in range(v0, v1 + 1):
                    n = hh(v)
                    for q in range(1, n + 0):
                        a = (*self._p(P, u - du * back, v, y + q),)
                        if g.empty(*a): g.set(*a, fill)
                        b = (*self._p(P, u, v, y + q),)
                        if not g.empty(*b) and back: continue
                        if frame:
                            post = v in (math.floor(m) - 2, math.ceil(m) + 2) or peak < 5 and v in (math.floor(m), math.ceil(m)) or abs(v - m) > 5 and (v - v0) % 4 == 0; bar = q == peak // 2 + 1 or q >= n - 1
                            if post or bar: g.set(*b, self.log('y', w) if post and not bar else self.log('z' if axis == 'x' else 'x', w)) if (post or q == peak // 2 + 1 or back) and '#roof' not in (g.get(*b) or '') else None
                            elif back: g.set(*b, AIR)
                        elif back: g.set(*b, AIR)
                if window and peak >= 5:
                    for v in {math.floor(m), math.ceil(m)}:
                        for q in range(2, min(peak // 2 + 1, 5) if frame else min(peak - 2, 6)): g.set(*self._p(P, u - du * back, v, y + q), '#glass'); g.set(*self._p(P, u, v, y + q), AIR) if back else None
                        g.put(*self._p(P, u + (0 if back else du), v, y + 1), self.tr(f, 'top', False))
                for v in range(v0 - over, v1 + over + 1):               # the board along the edge
                    t = H[P(u, v)]; uu = u + du * end; q = math.ceil(t) - 1; nx = H.get(P(u, v + (1 if v < m else -1)), t)
                    nf = {('x', True): 'south', ('x', False): 'north', ('z', True): 'east', ('z', False): 'west'}[(axis, v < m)]
                    if end:
                        if t != int(t): g.set(*self._p(P, uu, v, y + q), ew.replace('_stairs', '_slab') + '[type=bottom,waterlogged=false]')
                        else: g.set(*self._p(P, uu, v, y + q), stair(ew, nf) if nx > t and v != m else pl)
                        for w_ in (1, 2):
                            c = self._p(P, uu, v, y + q - w_)
                            if '#' + role == (g.get(*c) or '').split('|')[0]: g.set(*c, pl)
                        if nx > t or v in (math.floor(m), math.ceil(m)): g.put(*self._p(P, uu, v, y + q - 1), stair(ew, OPP[nf], 'top') if v != m else pl)
        if cap:
            for u in range(e0, e1 + 1):
                if hip and (min(u - e0, e1 - u) * hip) < (v1 - v0) / 2 + over: continue
                for v in {math.floor(m), math.ceil(m)}:
                    q = max((q for q in range(top - 3, top + 2) if not g.empty(*self._p(P, u, v, q))), default=top); c = self._p(P, u, v, q); g.set(*c, R.b) if '|sb|bottom' in (g.get(*c) or '') else pl and '_slab[type=bottom' in (g.get(*c) or '') and g.set(*c, pl); g.set(*self._p(P, u, v, q + 1), T.sb())
            for u in (e0, e1):
                if hip: continue
                q = max((q for q in range(top - 3, top + 3) if not g.empty(*self._p(P, u, math.floor(m), q))), default=top)
                if ball: g.set(*self._p(P, u, math.floor(m), q), ball) if isinstance(ball, str) else ball(self, *self._p(P, u, math.floor(m), q), wx if u == e0 else wz)
        self.last = dict(H=H, y=y, P=P, m=m, top=top, v0=v0, v1=v1, over=over)
        return top

    def roofat(self, x, z):
        """How high the last roof's top is there."""
        h = self.last['H'].get((x, z)); return None if h is None else self.last['y'] + math.ceil(h) - 1

    def gablet(self, x, z, f, wd=1, high=3, deep=6, role='roof', edge=None, fill='#wall', y=None):
        """A dormer with a gable of its own: x, z the middle of its front, on the last roof."""
        g, R = self.g, Mat(role); dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); y0 = y if y is not None else self.roofat(x, z); inn = OPP[f]; ew = edge or self.P['st']; a_, b_ = ('east', 'west') if sx else ('south', 'north')
        for back in range(-1, deep):
            for q in range(-wd - 2, wd + 3):
                a, b = x + sx * q - dx * back, z + sz * q - dz * back; r = self.last['H'].get((a, b)); r = -99 if r is None else self.last['y'] + math.ceil(r) - 1
                if back >= 0 and abs(q) <= wd + 1:
                    for h in range(0, high + 1 + (wd + 1 - abs(q))):
                        if y0 + h > r or back == 0 and h >= 0:
                            wall = abs(q) == wd + 1 or back == 0
                            s = self.log() if abs(q) == wd + 1 and back == 0 and h <= high else ('#glass' if 1 <= h <= high - 1 else fill) if back == 0 else fill if wall else AIR
                            if back == 0 or y0 + h > r: g.set(a, y0 + h, b, s)
                h = y0 + high + (wd + 2 - abs(q))
                if h > r or back <= 0:
                    side = a_ if q < 0 else b_; end = back == -1
                    g.set(a, h, b, (stair(ew, side) if q else self.P['plank']) if end else R.st(side) if q else R.b)
                    if abs(q) < wd + 2 and not end and h - 1 > r: g.put(a, h - 1, b, R.b if back else fill)
                    if end and q: g.put(a, h - 1, b, stair(ew, OPP[side], 'top')) if abs(q) < wd + 2 else None
        for back in range(-1, deep):
            a, b = x - dx * back, z - dz * back; h = y0 + high + wd + 3; r = self.last['H'].get((a, b)); r = -99 if r is None else self.last['y'] + math.ceil(r) - 1
            if h > r + 1 or back < 1: g.put(a, h, b, Mat('ridge').sb())
        for q in range(-wd, wd + 1): g.put(x + sx * q + dx, y0, z + sz * q + dz, self.tr(f, 'top', False))

    def stack(self, x, z, y0, y1, r=(1, 2), role='flue', taper=None, cap=False):
        """A chimney: broad below, drawn in at a shoulder, a cap, and smoke."""
        g, B_ = self.g, Mat(role); t = taper if taper is not None else 999
        for y in range(y0, y1 + 1):
            for a in range(r[0]):
                for b in range(r[1]):
                    g.set(x + a, y, z + b, B_.b)
        for f, n, at in self.sides(x, z, x + r[0] - 1, z + r[1] - 1):
            for q in range(-1, n + 2):
                a, b = at(q, 1); g.set(a, y1 - 1, b, B_.st(OPP[f], 'top')) if cap and g.empty(a, y1 - 1, b) else None
                if taper:
                    for y in range(y0, t): g.put(a, y, b, B_.b)
                    g.put(a, t, b, B_.st(OPP[f]))
        for a in range(r[0]):
            for b in range(r[1]): g.set(x + a, y1 + 1, z + b, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]' if (a, b) == (0, 0) else B_.sb())

    def spire(self, cx, cz, r, y, h, role='roof', **k):
        k.setdefault('tip', (self.ball, 'lightning_rod[facing=up,powered=false,waterlogged=false]')); k.setdefault('lucarne', False); return Castle.spire(self, cx, cz, r, y, h, role, **k)

    # ================================================================================================ what stands about
    def yard(self, x0, z0, x1, z1, ground=None, fence=None, gap=(), dens=.2, flowers=None):
        """A plot of their own: grass, or what the country has for it, a fence about it."""
        g, R = self.g, self.g.rng; gr = ground or self.P.get('yard', 'grass_block[snowy=false]'); fl = flowers or self.P.get('bloom', ('poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower'))
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not g.empty(x, 0, z) or not g.empty(x, 1, z): continue
                g.set(x, 0, z, gr if isinstance(gr, str) else R.choice(gr)); self.floors.setdefault((x, z), 0); e = x in (x0, x1) or z in (z0, z1)
                if fence and e and (x, z) not in gap: g.set(x, 1, z, fence)
                elif not e and R.random() < dens and fl: g.set(x, 1, z, R.choice(fl) if R.random() < .6 else self.P.get('weed', 'short_grass'))

    def pavement(self, x0, z0, x1, z1, s='#pave', y=0):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if self.g.empty(x, y, z): self.g.set(x, y, z, s); self.floors.setdefault((x, z), y)

    def woodpile(self, x, z, n=3, ax='x', h=2, y=1):
        for i in range(n):
            for q in range(h - (1 if i in (0, n - 1) and h > 1 else 0)): self.g.put(x + (i if ax == 'x' else 0), y + q, z + (i if ax == 'z' else 0), self.log('z' if ax == 'x' else 'x', self.P.get('pile')))

    def barrels(self, x, z, y=1, n=2):
        for i, (a, b, q) in enumerate(((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))[:n]):
            if self.g.empty(x + a, y + q, z + b): self.g.set(x + a, y + q, z + b, 'barrel[facing=%s,open=false]' % ('up' if q == 0 and i % 2 == 0 else 'south'), {'id': 'minecraft:barrel'})

    def bench(self, x, z, f, n=2, y=1):
        dx, dz = DIRS[CW[f]]
        for i in range(n): self.g.put(x + dx * i, y, z + dz * i, self.wst(OPP[f]))

    def bush(self, x, z, y=1, r=1, leaf=None):
        L = leaf or self.P.get('bush', 'azalea_leaves'); R = self.g.rng
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                for q in range(0, r + 1):
                    if a * a + b * b + q * q * 1.3 <= r * r + .6 and self.g.empty(x + a, y + q, z + b) and (q == 0 or R.random() < .7): self.g.set(x + a, y + q, z + b, self.leaf(L))

    def awning(self, x0, x1, z, y, out=2, cols=('red_wool', 'white_wool'), posts=True, f='south'):
        """What shades a shop's front, on two poles: along a wall that looks south (or north). Of what: canopy.py."""
        g = self.g; s = 1 if f == 'south' else -1; n = x1 - x0 + 1; flat = canopy.plain(self)
        for x in range(x0, x1 + 1):
            for k_ in range(out + 1): g.put(x, y - (1 if k_ == out else 0), z + s * k_, canopy.cover(self, x - x0, n, k_ == out, cols))
            if flat: g.put(x, y, z + s * out, canopy.cover(self, x - x0, n, False))
        if posts:
            for x in (x0, x1):
                for q in range(1, y - 1): g.put(x, q, z + s * out, self.P['fence'])

    def stall(self, x, z, n=4, cols=None, goods=None):
        """A market stall: a counter, goods, the country's cover."""
        g, R = self.g, self.g.rng; c = cols or tuple(q + '_wool' for q in self.P['wool'][:2]); flat = canopy.plain(self)
        for a in range(n + 1):
            for b in (0, 1, 2):
                g.put(x + a, 0, z + b, '#pave'); g.put(x + a, 4 if b < 2 else 3, z + b, canopy.cover(self, a, n + 1, b == 2, c))
            if flat: g.put(x + a, 4, z + 2, canopy.cover(self, a, n + 1, False))
            g.put(x + a, 1, z + 1, self.wsb('top') if a % 2 else R.choice(goods or canopy.sell(self)[1])) if 0 < a < n else None
        for a in (0, n):
            for y in (1, 2, 3): g.put(x + a, y, z, self.P['fence']); g.put(x + a, min(y, 2), z + 2, self.P['fence'])

    def well(self, x, z, role='base'):
        g, B_ = self.g, Mat(role)
        for a in range(-1, 2):
            for b in range(-1, 2):
                g.set(x + a, 0, z + b, B_.b); g.set(x + a, 1, z + b, B_.b if a or b else 'water[level=0]')
        for a in (-1, 1):
            for y in (2, 3): g.set(x + a, y, z, self.P['fence'])
        for a in range(-2, 3):
            for b in (-1, 0, 1): g.set(x + a, 4 + (1 if b == 0 else 0), z + b, Mat('roof').st('south' if b < 0 else 'north') if b else Mat('roof').sb())
        g.set(x, 4, z, self.log('x')); g.set(x, 3, z, 'chain[axis=y,waterlogged=false]')

    def laundry(self, x0, x1, z, y=4, cols=('white', 'light_blue', 'yellow')):
        g = self.g
        for x in (x0, x1):
            for q in range(1, y + 1): g.put(x, q, z, self.P['fence'])
        for x in range(x0 + 1, x1):
            g.put(x, y, z, 'tripwire[attached=true,disarmed=false,east=true,north=false,powered=false,south=false,west=true]') if False else g.put(x, y, z, 'chain[axis=x,waterlogged=false]')
            if (x - x0) % 3: g.put(x, y - 1, z, '%s_wall_banner[facing=south]' % cols[x % len(cols)], {'id': 'minecraft:banner'})

    def arcade(self, x0, x1, z, y0, h, bay=4, role='trim', deep=1, f='south', y1=None):
        """Round arches on piers along a side that looks south."""
        T = Mat(role); g = self.g; s = 1 if f == 'south' else -1; P_ = [x0 + q for q in self.posts(x1 - x0, bay)]
        for x in range(x0, x1 + 1):
            for k_ in range(deep):
                zz = z - s * k_
                if x in P_:
                    for y in range(y0, y0 + h + 1): g.set(x, y, zz, T.b)
                else:
                    a, b = max(p for p in P_ if p < x), min(p for p in P_ if p > x)
                    for y in range(y0, y0 + h): g.set(x, y, zz, AIR)
                    g.set(x, y0 + h, zz, T.b)
                    if x - a == 1: g.set(x, y0 + h - 1, zz, T.up('west'))
                    elif b - x == 1: g.set(x, y0 + h - 1, zz, T.up('east'))

    # ================================================================================================ within
    def stairs(self, x, z, y0, y1, f, w=1, st=None, under=True):
        """A flight of wooden stairs from a floor to the next, the floor over it opened. x, z: its first step; it goes up towards f."""
        g = self.g; dx, dz = DIRS[f]; sx, sz = abs(dz), abs(dx); s = st or self.P['st']; n = y1 - y0
        for i in range(n):
            for q in range(w):
                a, b = x + dx * i + sx * q, z + dz * i + sz * q; g.set(a, y0 + 1 + i, b, stair(s, f))
                if under and i: g.set(a, y0 + i, b, stair(s, OPP[f], 'top'))
                for v in range(i + 2, i + 5): g.set(a, y0 + v, b, AIR) if y0 + v <= y1 + 3 else None
                self.keepoff |= {(a, y0 + 1 + i, b), (a, y0 + 2 + i, b)}
        for q in range(w):
            for e, yy in ((-1, y0 + 1), (n, y1 + 1)):
                a, b = x + dx * e + sx * q, z + dz * e + sz * q; self.keepoff |= {(a, yy, b), (a, yy, b)}
                for v in (0, 1): g.set(a, yy + v, b, AIR)

    def save(self, out):
        """The plan says itself in which column its way in is; a gate stands with its passage in the middle."""
        if self.nm in ('gate', 'corner'): self.gate = dict(x=30)
        if self.start: self.way_in = self.start[0]
        return Castle.save(self, out)

    def furnish(self, items=None, lights=True):
        """Paint, then what stands in it. Says what found no room."""
        if self.P.get('mural') and self.nm not in ('bastion', 'battery'): self.mural()
        if self.P.get('climb'): self.climb()
        self.paint(); self.turn_corners(); self.fitting = True; left = self.fit(items if items is not None else FULL.get(self.nm, []), lights); self.fitting = False; connect(self.g); self.done = True
        if not self.dark: self.lit()
        return left

    def _stand(self, c):
        x, y, z = c; g = self.g
        if y == 1 and g.get(x, 0, z) is None: return is_open(g.get(x, 1, z)) and is_open(g.get(x, 2, z))        # the ground as it is
        return Home._stand(self, c)

    def reach(self, block=()):
        """Where one comes to on foot from the start, on its own ground and a step beyond. Whether a place can be stood on is asked once, not for each thing that is to be put somewhere (it took a minute)."""
        g = self.g.c; n = len(g)
        if getattr(self, '_n', None) != n or not self.fitting: self._n, self._ok, self._box = n, {}, (min(k[0] for k in g) - 1, max(k[0] for k in g) + 1, min(k[2] for k in g) - 1, max(k[2] for k in g) + 1)
        ok, (x0, x1, z0, z1) = self._ok, self._box; lad = lambda c: not self.feet and (g.get(c) or '').startswith('minecraft:ladder'); a = self.start; seen = {a}; Q = [a]
        def stand(c):
            v = ok.get(c)
            if v is None: v = ok[c] = self._stand(c)
            return v
        while Q:
            nx = []
            for (x, y, z) in Q:
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not (x0 <= x + dx <= x1 and z0 <= z + dz <= z1): continue
                    for dy in (0, 1, -1):
                        c = (x + dx, y + dy, z + dz)
                        if c in seen or c in block or not stand(c) or dy == 1 and not is_open(g.get((x, y + 2, z))): continue
                        seen.add(c); nx.append(c); break
                for dy in (1, -1):
                    c = (x, y + dy, z)
                    if c not in seen and c not in block and (lad((x, y, z)) or lad(c)) and stand(c): seen.add(c); nx.append(c)
            Q = nx
        return seen

    fitting = False


def bastion(k, shape='round', role='stonew', trim='trim', base='base', extra=None, crown='merlons'):
    """A gun's tower: the deck nine up and thirteen across, open to the front; one comes in from the town's side and climbs within. A rack of shells, the country's cloth."""
    g = k.g; W, T, B_ = Mat(role), Mat(trim), Mat(base); D = metric(shape); cx, cz = 30, 24
    for y in range(0, 10):
        r = 6 + (1.9 * max(0, 1 - y / 6) ** 1.6 if y < 8 else .9)
        for dx in range(-9, 10):
            for dz in range(-9, 10):
                d = D(dx, dz)
                if d > r + .3: continue
                k.floors[(cx + dx, cz + dz)] = 0; f = OPP[outward(dx, dz)]; nx = 6 + 1.9 * max(0, 1 - (y + 1) / 6) ** 1.6
                if d < 3.2 and y < 9: g.set(cx + dx, y, cz + dz, '#floor' if y == 0 else AIR)
                elif y == 9: g.set(cx + dx, y, cz + dz, T.b if d > r - .8 else '#floor')
                elif y == 8 and d > 6.3: g.set(cx + dx, y, cz + dz, T.up(f))
                elif y < 7 and d > nx + .3: g.set(cx + dx, y, cz + dz, B_.st(f))
                else: g.set(cx + dx, y, cz + dz, B_.b if y < 3 else T.b if y == 5 and d > 5.2 else W.b)
    ring = sorted(((dx, dz) for dx in range(-7, 8) for dz in range(-7, 8) if 5.95 < D(dx, dz) <= 6.95 and not (dz > 2 and abs(dx) <= 4)), key=lambda q: math.atan2(q[1], q[0]))
    for i, (dx, dz) in enumerate(ring):
        if crown == 'wall': g.set(cx + dx, 10, cz + dz, '#wall' if i % 5 else AIR if False else '#wall'); g.set(cx + dx, 11, cz + dz, '#roof|sb|bottom')                       # (in the east no teeth: a low plastered wall under tiles)
        else: g.set(cx + dx, 10, cz + dz, T.b if i % 4 < 2 else T.sb()); g.set(cx + dx, 11, cz + dz, T.sb()) if i % 4 < 2 else None
    for z in range(cz - 9, cz - 2):                                     # the way in, from behind
        for q in (-1, 0, 1): [g.set(cx + q, y, z, AIR if y < 3 and q == 0 else None) for y in (1, 2, 3)]
        g.set(cx, 0, z, '#floor') if D(0, z - cz) < 8.2 else None
    k.door(cx, 1, cz - 6, 'north', False); g.set(cx, 3, cz - 7, T.b) if False else None; k.start = (cx, 1, cz)
    for y in range(1, 10): g.set(cx - 2, y, cz - 2, S('ladder', facing='south', waterlogged='false')); g.set(cx - 2, y, cz - 3, W.b)
    for y in (10, 11): g.set(cx - 2, y, cz - 2, AIR)
    k.keepoff |= {(cx - 2, 1, cz - 1), (cx, 1, cz - 1), (cx, 1, cz - 2)}
    for dx, dz in ((-4, -3), (4, -3), (5, -1)): g.set(cx + dx, 10, cz + dz, 'barrel[facing=up,open=false]' if dz == -3 else 'tnt[unstable=false]' if False else 'barrel[facing=south,open=false]', {'id': 'minecraft:barrel'}) if D(dx, dz) < 5.6 else None
    if extra: extra(k)
    k.way_in = cx; return k, k.furnish([('barrel', 'low', 2)], False)
