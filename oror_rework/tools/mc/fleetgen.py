"""fleetgen.py (r116, the user: "飛行戦艦とかも作って欲しいな"): the sky battleships, one for each country, of the game's own blocks only; no beasts, no bones, no clocks on them.
A ship is a hull reckoned from its lines (its half breadth and its keel along the length, the shape of its frames), and on it what the country builds at home: its roofs, its towers, its cloth. They are looked
at from below more than from anywhere else, so keel, bilge and the works under them are drawn as carefully as the decks. The stern lies at z 0, the bow toward +z: that is the way an entity looks at yaw 0.
What the ship's own code has to know is said in marks: where shot leaves it on either side, below and upward, where its people stand, where a wheel turns (sky/SkyShip.java reads fleet/<country>.json)."""
import json, math, os, sys
import grandkit
from shops import *  # noqa: F401,F403
import shops as SH


class Hull:
    """beam: half breadth; deep: from the main deck down to the keel; full: how full its frames are (1.6 sharp .. 4 boxy); home: how much the side falls in above the wale."""
    def __init__(self, k, L, beam, deep, deck=0, full=2.4, bow=.34, stern=.80, rise=(.55, .35), sheer=(3, 2), home=0., planks='#plank', wale='#beam', under='#plank', rail='#beam', rib=0):
        self.k, self.g, self.L, self.B, self.D, self.deck = k, k.g, L, beam, deep, deck; self.full, self.bow, self.stern, self.rise, self.sheer, self.home = full, bow, stern, rise, sheer, home; self.planks, self.wale, self.under, self.rail, self.rib = planks, wale, under, rail, rib

    def half(self, z):
        """Half breadth at the deck: broad aft, broadest a little before the middle, a full round bow."""
        t = z / self.L
        if t < .42: s = self.stern + (1 - self.stern) * math.sin(min(1, t / .42) * math.pi / 2)
        elif t > 1 - self.bow: u = (t - 1 + self.bow) / self.bow; s = math.sqrt(max(0., 1 - u ** 2.2))
        else: s = 1.
        return self.B * s

    def top(self, z):
        """The deck's line: higher at both ends."""
        t = z / self.L; return self.deck + round(self.sheer[0] * max(0, (.30 - t) / .30) ** 1.6) + round(self.sheer[1] * max(0, (t - .72) / .28) ** 1.6)

    def keel(self, z):
        t = z / self.L; a = max(0., (t - 1 + .30) / .30); b = max(0., (.22 - t) / .22); return self.deck - self.D + self.D * self.rise[0] * a ** 2.4 + self.D * self.rise[1] * b ** 2.

    def width(self, z, y):
        h, top, kl = self.half(z), self.top(z), self.keel(z)
        if y < kl - .5 or h <= 0: return -1.
        v = min(1., max(0., (y - kl) / max(1., top - kl))); n = self.full; w = h * (1 - (1 - v) ** n) ** (1 / n) if v < 1 else h
        if self.home and v > .62: w -= self.home * h * ((v - .62) / .38) ** 1.4
        return max(.35, w)

    def cells(self, z):
        return {(x, y) for y in range(math.floor(self.keel(z)), self.top(z) + 1) for x in range(-self.B - 1, self.B + 2) if abs(x) <= self.width(z, y) + .02}

    def shell(self, inside=False):
        """Its skin, one block thick; the wales, the planks below them darker, the keel, the ribs."""
        g = self.g; C_ = {z: self.cells(z) for z in range(-1, self.L + 2)}; C_[-1] = set(); C_[self.L + 1] = set(); self.C = C_
        for z in range(0, self.L + 1):
            top = self.top(z)
            for x, y in C_[z]:
                skin = any(q not in C_[z] for q in ((x + 1, y), (x - 1, y), (x, y - 1))) or (x, y) not in C_[z - 1] or (x, y) not in C_[z + 1]
                if y == top: g.set(x, y, z, self.rail if skin else '#floor'); continue
                if not skin: continue
                d = top - y; s = self.wale if d in (1, 4) else self.under if d > 5 else self.planks
                if self.rib and d > 5 and z % self.rib == 0: s = self.wale
                g.set(x, y, z, s)
            kl = math.floor(self.keel(z)); [g.set(0, kl - q, z, self.wale) for q in ((1, 2) if self.L * .1 < z < self.L * .86 else (1,))]
        return self

    def edge(self, z, y=None):
        y = self.top(z) if y is None else y; c = [x for x, v in self.C[z] if v == y]; return max(c) if c else 0

    def rails(self, z0, z1, s, gap=(), up=1):
        for z in range(z0, z1 + 1):
            if z in gap: continue
            e, t = self.edge(z), self.top(z)
            for x in range(-e, e + 1):
                n = [(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if any(not (0 <= q <= self.L) or abs(p) > self.edge(q) for p, q in n): [self.g.set(x, t + v, z, s) for v in range(1, up + 1)]

    def ports(self, zs, down, marks, muzzle='polished_blackstone_wall[east=%s,north=none,south=none,up=false,waterlogged=false,west=%s]', lid=None):
        """Gun ports on both sides: a frame of the wale's wood, the muzzle looking out, the lid turned up over it."""
        if lid and not lid.endswith('_trapdoor'): lid += '_trapdoor'                # (seen by the docks' check: 'spruce' is no block; three ships had holes over their guns)
        for z in zs:
            y = self.top(z) - down; e = self.edge(z, y)
            for s in (-1, 1):
                x = s * e; self.g.set(x, y, z, 'black_concrete'); self.g.set(x + s, y, z, 'polished_blackstone_button[face=wall,facing=%s,powered=false]' % ('east' if s > 0 else 'west')) if muzzle is None else self.g.set(x + s, y, z, 'end_rod[facing=%s]' % ('east' if s > 0 else 'west') if muzzle == 'rod' else muzzle % (('low', 'low')))
                if lid: self.g.set(x + s, y + 1, z, '%s[facing=%s,half=top,open=false,powered=false,waterlogged=false]' % (lid, 'east' if s > 0 else 'west'))
                marks['side'].append([x + s * 1.2, y + .5, z + .5, s])


def ball(g, cx, cy, cz, rx, ry, rz, f, shell=True):
    """An ellipsoid's skin: f(x, y, z, n) names the block; n: its outward normal."""
    inn = lambda x, y, z: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1.
    for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for z in range(math.floor(cz - rz), math.ceil(cz + rz) + 1):
                if inn(x, y, z) and not all(inn(x + a, y + b, z + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                    s = f(x, y, z)
                    if s: g.set(x, y, z, s)


def marks(): return dict(side=[], under=[], up=[], crew=[], helm=None, wheels=[], lamps=[])


def strut(g, a, b, s):
    """A straight line of blocks from a to b."""
    n = max(abs(q - p) for p, q in zip(a, b)) or 1
    for i in range(n + 1): g.set(*[round(p + (q - p) * i / n) for p, q in zip(a, b)], s)


def pod(k, M, s, z, x, y, r, body='#beam', cone='#copper', arm='#beam', back=True):
    """An engine at the end of an arm: a barrel of copper, its nose, the wheel behind (or before) it, which the game turns."""
    g = k.g; X = s * x
    for q in range(2, x - 1): g.set(s * q, y, z, arm); g.set(s * q, y, z + 1, arm)
    for dz in range(-3, 4):
        rr = 1.5 if abs(dz) < 3 else .8
        for a in range(-2, 3):
            for b in range(-2, 3):
                if math.hypot(a, b) <= rr: g.set(X + a, y + b, z + dz, cone if abs(dz) in (0, 3) else body)
    M['wheels'].append(dict(at=[X + .5, y + .5, z + (-3.4 if back else 4.4)], r=r, blades=4, axis='z', s=s))


def folk(A):
    """西: a ship of the line's hull with two decks of guns under a long gas-bag ribbed with green copper; a stern of windows, a bridge with its slate spire, engines on arms."""
    k = A.H('skyship', 611); g = k.g; k.roles.setdefault('beam', (['dark_oak_planks'], {})); k.roles['copper'] = (['waxed_oxidized_cut_copper'], {}); k.roles['bag'] = (['white_concrete'], {}); k.roles['band'] = (['blue_concrete'], {}); M = marks(); L = 54
    h = Hull(k, L, 7, 9, 12, 2.3, .34, .82, (.62, .42), (3, 2), .16, planks='spruce_planks', wale='dark_oak_planks', under='waxed_oxidized_cut_copper', rail='dark_oak_planks', rib=6).shell()
    h.rails(0, L - 1, 'dark_oak_fence'); h.ports(range(12, 43, 4), 3, M, lid='dark_oak_trapdoor'); h.ports(range(14, 41, 4), 6, M, lid='dark_oak_trapdoor')
    # the stern: a cabin over the deck's end, its windows in two rows, lanterns at its corners
    t = h.top(4); e = 6
    for z in range(0, 13):
        w = min(e, h.edge(z))
        for y in range(t + 1, t + 5):
            for x in range(-w, w + 1):
                if abs(x) == w or z in (0, 12): g.set(x, y, z, 'dark_oak_log[axis=y]' if (abs(x) == w and z in (0, 4, 8, 12)) or (z in (0, 12) and abs(x) in (2, w)) else '#wall' if y in (t + 1, t + 4) else 'light_blue_stained_glass' if z == 0 or z % 4 else 'dark_oak_log[axis=y]')
                else: g.set(x, y, z, AIR)
        for x in range(-w - 1, w + 2): g.set(x, t + 5, z, 'dark_oak_planks' if abs(x) > w or z in (0, 12) else '#floor')
        for x in (-w - 1, w + 1): g.set(x, t + 6, z, 'dark_oak_fence')
    for x in range(-e - 1, e + 2): g.set(x, t + 6, 0, 'dark_oak_fence'); g.set(x, t + 6, 12, 'dark_oak_fence') if abs(x) > 1 else None
    for v in (1, 2): [g.set(q, t + v, 12, AIR) for q in (0, 1)]
    for y in (t - 2, t - 3): [g.set(x, y, 0, 'light_blue_stained_glass') for x in range(-4, 5) if x % 3]
    for x in (-e, 0, e): g.set(x, t + 7, 0, 'dark_oak_fence'); g.set(x, t + 8, 0, 'lantern[hanging=false,waterlogged=false]')
    M['helm'] = [.5, t + 6, 7.5]; g.set(0, t + 6, 9, 'dark_oak_fence'); g.set(0, t + 7, 9, 'dark_oak_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]')
    # the bridge amidships, and before it the great turret
    d = h.top(27)
    for z in range(20, 27):
        for x in range(-3, 4):
            for y in range(d + 1, d + 5):
                if abs(x) == 3 or z in (20, 26): g.set(x, y, z, 'dark_oak_log[axis=y]' if abs(x) == 3 and z in (20, 26) else '#wall' if y != d + 3 else 'glass')
            g.set(x, d + 5, z, 'dark_oak_planks')
    for v in (1, 2): g.set(0, d + v, 26, AIR); g.set(0, d + v, 20, AIR)
    k.spire(0, 23, 3.4, d + 6, 6, 'slate', flare=1.2)
    for a in range(-3, 4):
        for b in range(-3, 4):
            if math.hypot(a, b) <= 3.3: g.set(a, d + 1, 36 + b, 'polished_andesite'); (g.set(a, d + 2, 36 + b, 'waxed_oxidized_cut_copper') if math.hypot(a, b) <= 2.6 else None)
    for x in (-1, 1): [g.set(x, d + 3, z, 'polished_blackstone' if z < 37 else 'polished_blackstone_wall[east=none,north=low,south=low,up=false,waterlogged=false,west=none]') for z in range(35, 42)]
    g.set(0, d + 3, 35, 'waxed_oxidized_cut_copper'); M['up'] += [[-.5, d + 4.5, 42], [1.5, d + 4.5, 42]]
    # the bow: a spar, a copper ram, a flag
    for i in range(1, 9): g.set(0, h.top(L - 1) + 1 + i // 3, L - 2 + i, 'dark_oak_log[axis=z]')
    for i in range(0, 5): [g.set(x, h.top(L) - 3 - (i > 2), L - 1 + i, '#copper') for x in ((-1, 0, 1) if i < 2 else (0,))]
    # the bag over all: ribs of copper, a blue band, fins at its tail
    cy, cz, ry, rx, rz = d + 21, 27, 8.4, 8.4, 33.
    ball(g, 0, cy, cz, rx, ry, rz, lambda x, y, z: '#copper' if (z - cz) % 8 == 0 or abs(z - cz) > 28 or x == 0 and abs(y - cy) > 4 else '#band' if y in (cy, cy - 1) else '#bag')
    for z in range(cz - 33, cz - 18):
        u = (z - cz + 33) / 14.
        for q in range(0, round(11 - 4 * u)):
            if q > 4 * u + 1:
                for x, y in ((0, cy + q), (0, cy - q), (q, cy), (-q, cy)): g.set(x, y, z, '#copper' if q > 9 - 4 * u or z == cz - 33 else '#band')
    for z in range(6, 50, 6):                                                    # hung on chains, and on two frames of timber
        for s in (-1, 1): strut(g, (s * min(5, h.edge(z)), h.top(z) + 2, z), (s * 6, cy - 6, z), 'chain[axis=y,waterlogged=false]')
    for z in (16, 40):
        for s in (-1, 1): strut(g, (s * 6, d + 1, z), (s * 5, cy - 7, z), 'dark_oak_log[axis=y]')
    for s in (-1, 1): pod(k, M, s, 12, 12, 9, 4.5); pod(k, M, s, 38, 12, 8, 4.5)
    # beneath: the bay the bombs fall from, lamps along the keel
    for z in (22, 26, 30): M['under'].append([.5, h.keel(z) - 2., z + .5]); [g.set(x, math.floor(h.keel(z)) - 1, z, 'iron_trapdoor[facing=north,half=top,open=false,powered=false,waterlogged=false]') for x in (-1, 1)]
    for z in range(8, 48, 8): g.set(0, math.floor(h.keel(z)) - 3, z, 'lantern[hanging=true,waterlogged=false]')
    for z in (14, 18, 30, 33, 44, 47): M['crew'] += [[-4.5, h.top(z) + 1, z + .5], [5.5, h.top(z) + 1, z + .5]]
    return k, M


SHIPS = dict(folk=folk)
ALL = ('folk', 'folk_wa', 'folk_heian', 'folk_kara', 'folk_sand', 'folk_terra', 'folk_snow', 'folk_jungle', 'dark', 'dark_ash', 'dark_ice', 'royal')


def free(self, x, y, z, s, be=None):
    """A ship has no ground under it: what hangs below the plan's own zero is kept (Big.set leaves it out)."""
    if s is None: return
    k = (int(round(x)), int(round(y)), int(round(z))); self.c[k] = grandkit.B(s); (self.be.__setitem__(k, be) if be is not None else self.be.pop(k, None))


def made(n):
    import fleetships, grandlook
    grandkit.Big.set = free
    SHIPS.update(fleetships.TEN); c_ = 'folk' if n == 'royal' else n; P = dict(grandlook.LAND[c_]); P['dir'] = c_; P.setdefault('dark', n.startswith('dark')); A = OF[c_](P); k, M = SHIPS[n](A); k.dir = n; k.start = None; k.gate = None
    k.paint(); k.turn_corners(); connect(k.g); k.done = True
    for c, s in list(k.g.c.items()):
        if s == AIR or s.replace('minecraft:', '').startswith('light['): k.g.c.pop(c)
    return k, M


def lengths(c, deck):
    """What a shot meets: a dozen square lengths of the hull and of what stands on it or holds it: [x, y, z, wide, high]."""
    out = []; zs = [q[2] for q in c]; z0, z1 = min(zs), max(zs)
    for low, n in ((True, 6), (False, 6)):
        band = [q for q in c if (q[1] <= deck + 5) == low]; step = (z1 - z0 + 1) / n
        for i in range(n):
            a = [q for q in band if z0 + i * step <= q[2] < z0 + (i + 1) * step]
            if len(a) < 12: out.append([0, deck, (z0 + z1) / 2, .2, .2]); continue
            xs = sorted(abs(q[0]) for q in a); ys = sorted(q[1] for q in a); w = min(16, 2 * xs[int(len(xs) * .86)] + 1); y0, y1 = ys[int(len(ys) * .03)], ys[-1 - int(len(ys) * .03)]
            out.append([.5, y0, round(z0 + (i + .5) * step, 1), w, y1 - y0 + 1])
    return out


# ---------------------------------------------------------------------------------------------------------------------- the dock
def dock(n, c, J, lo):
    """Where the ship is laid down, and where she lies when she is not on her watch: two quays, trestles under her keel, scaffold piers with a walk at the height of her deck, a crane, timber and casks. Nothing of it
    touches her: it stands only where she leaves room."""
    import grandlook
    P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); A = OF[n](P); k = A.H('skydock', 991); g = k.g; LIFT = 3
    ship = {(x - lo[0], y - lo[1] + LIFT, z - lo[2]) for x, y, z in c}; W, H_, D = J['size']; dk = J['mid'][1] + LIFT - 1; mid = int(J['mid'][0]); lgn = P.get('log') or P['post'].split('[')[0]; L_ = lambda a='y': lgn + '[axis=%s]' % a; PL, ST, FE = P['plank'], P['stone'], P['fence']; LA = P['lamp'] + '[hanging=false,waterlogged=false]'
    near = lambda x, y, z: any((x + a, y + b, z + e) in ship for a in (-1, 0, 1) for b in (-1, 0, 1) for e in (-1, 0, 1)); put = lambda x, y, z, s: (g.set(x, y, z, s), True)[1] if not near(x, y, z) else False
    hull = [abs(x - mid) for x, y, z in ship if y <= dk]; hw = sorted(hull)[int(len(hull) * .93)] + 2                                    # beside the hull, under wings and engines
    for z in range(0, D):
        for s in (-1, 1):
            for q in range(0, 6): g.set(mid + s * (hw + q), 0, z, ST if q in (0, 5) or z % 8 == 0 else '#pave')
        for x in range(mid - 1, mid + 2): g.set(x, 0, z, ST)
        if z % 8 in (3, 4): [g.set(x, 0, z, ST) for x in range(mid - hw, mid + hw + 1)]
    for z in range(3, D - 2, 6):                                                 # the trestles
        top = min([y for y in range(1, 40) if (mid, y, z) in ship] or [0])
        if 1 < top < 22:
            for y in range(1, top): g.set(mid, y, z, L_()); (g.set(mid - 1, y, z, L_()), g.set(mid + 1, y, z, L_())) if y < top - 2 or y == 1 else None
            for q in range(2, 5): (g.set(mid - q, q == 4 and 1 or max(1, top - 1 - q), z, PL), g.set(mid + q, q == 4 and 1 or max(1, top - 1 - q), z, PL)) if top - 1 - q > 0 and not near(mid + q, top - 1 - q, z) else None
    for s in (-1, 1):                                                            # the piers, the walk, its rail
        X = lambda q: mid + s * (hw + q)
        for z in range(2, D - 1, 7):
            for q in (1, 4):
                for y in range(1, dk + 4):
                    if not put(X(q), y, z, L_()): break
            for y in range(4, dk + 1, 5): [put(X(q), y, z, L_('x')) for q in (2, 3)]
            for i in range(0, 5): put(X(4), 4 + i, z + 1 + i, PL) if z + 1 + i < D else None
            put(X(4), dk + 4, z, LA) if (z // 7) % 2 == 0 and not near(X(4), dk + 3, z) else None
        for z in range(1, D - 1):
            for q in (1, 2, 3, 4):
                if put(X(q), dk, z, PL if q in (2, 3) else L_('z')) and q == 4 and z % 7 != 2: put(X(4), dk + 1, z, FE)
        for y in range(1, dk + 1):                                               # the way up
            if y <= dk and not near(X(2), y, 3): g.set(X(2), y, 3, 'ladder[facing=%s,waterlogged=false]' % 'south'); g.set(X(2), y, 2, PL) if not near(X(2), y, 2) else None
        for z0 in (D // 2, D // 2 - 9):                                          # planks across to her
            for z in (z0, z0 + 1):
                for q in range(0, -6, -1):
                    if (X(q), dk, z) in ship or (X(q), dk + 1, z) in ship: break
                    g.set(X(q), dk, z, P['slab'] + '[type=top,waterlogged=false]')
        for z in range(5, D - 3, 9):                                             # timber, casks, stones
            r_ = (z * 7 + (s > 0) * 3) % 4
            for a in range(0, 3):
                for b in range(0, 2 if r_ == 1 else 1):
                    if not g.empty(X(2 + b), 1, z + a): continue
                    put(X(2 + b), 1, z + a, L_('z') if r_ < 2 else 'barrel[facing=up,open=false]' if r_ == 2 and a < 2 else ST if a < 2 else AIR)
            put(X(2), 2, z, L_('z')) if r_ == 1 else None
    s = 1; z = D // 3; x = mid + (hw + 5)                                        # the crane
    if not any((x, y, z) in ship for y in range(1, dk + 14)):
        for y in range(1, dk + 14): g.set(x, y, z, L_())
        for q in range(-3, 8):
            if not near(x - q, dk + 13, z): g.set(x - q, dk + 13, z, L_('x'))
        for q in range(1, 4): put(x - q, dk + 9 + q, z, PL)
        [put(x + 3, dk + 12 - q, z, ST) for q in range(0, 2)]; [put(x - 6, dk + 12 - q, z, 'chain[axis=y,waterlogged=false]') for q in range(0, 3)]
    col = P['banner']
    for z in (0, D - 1):
        for s in (-1, 1):
            X = mid + s * (hw + 5); n_ = 7
            if not any(near(X, y, z) for y in range(1, n_ + 2)): [g.set(X, y, z, FE) for y in range(1, n_ + 1)]; [g.set(X, n_ - a, z + (1 if z == 0 else -1) * (b + 1), col) for a in range(0, 3) for b in range(0, 3 - a)]
    k.start = None; k.gate = None; k.paint(); connect(k.g); k.done = True
    for q, v in list(k.g.c.items()):
        if v == AIR or v.replace('minecraft:', '').startswith('light['): k.g.c.pop(q)
    d0, _ = k.bounds(); size = k.save(sys.argv[1]); J['dock'] = [-d0[0], LIFT - d0[1], -d0[2]]; return size


if __name__ == '__main__':
    out = sys.argv[1]
    for n in sys.argv[2:] or ALL:
        k, M = made(n); lo, hi = k.bounds(); s = k.save(out); mv = lambda p: [round(p[i] - lo[i], 2) for i in range(3)] + list(p[3:])
        J = {q: [mv(p) for p in v] if q in ('side', 'under', 'up', 'crew', 'smoke', 'jets', 'main') else mv(v) if q == 'helm' else [dict(w, at=mv(w['at'])) for w in v] if q == 'wheels' else v for q, v in M.items() if q != 'lengths'}; J['size'] = list(s[:3]); J['mid'] = [-lo[0] + .5, min(p[1] for p in J['crew']), round(sum(p[2] for p in k.g.c) / len(k.g.c) - lo[2], 1)]
        J['parts'] = [mv(p[:3]) + p[3:] for p in M.get('lengths') or lengths(k.g.c, J['mid'][1] + lo[1] - 1)]; J['dock'] = [0, 0, 0]
        if n == 'royal': J['mid'][2] = round(-lo[2] + .5, 1)
        else: print('   dock', dock(n, k.g.c, J, lo))
        json.dump(J, open(os.path.join(out, 'growth', n, 'skyship.json'), 'w'), separators=(',', ':')); print(n, s, 'guns', len(J['side']), len(J['up']), len(J['under']), 'crew', len(J['crew']))
