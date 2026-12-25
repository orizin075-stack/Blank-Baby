"""spans.py (r114, the user: "実際の街並みとかも調べてみ"): what stands over the streets of a real town, for each country two: over the avenue (span_5: five clear between its posts, seven high under it) and over a lane (span_3).
Kyoto's quarters had a wooden gate at both their ends, shut at night (木戸門); over the lanes of Yazd lie rooms, so that one walks in the shade (sabat); at the head of Xidi's street stands an arch of honour (牌坊); the houses of a
walled town of the west lean on arches from wall to wall (Schwibbogen), and its older inner gates were left standing over the street. The first course lies a block over the paving; realm/Infill sets them."""
import importlib, os
from townkit import *  # noqa: F401,F403
from squares import MOD

Z = 24


class Span:
    def __init__(self, P, nm, half, deep):
        self.k = importlib.import_module(MOD[P['dir']]).H(nm, P, 700 + half); self.g, self.P, self.h, self.d = self.k.g, self.k.P, half, deep; self.nm = nm

    def at(self, a, y, b, s, be=None): self.g.set(C + a, y, Z + b, s, be) if be else self.g.set(C + a, y, Z + b, s)

    def piers(self, top, s='#base', deep=None):
        for a in (-self.h, self.h):
            for b in range(-(self.d if deep is None else deep), (self.d if deep is None else deep) + 1):
                for y in range(1, top + 1): self.at(a, y, b, s)

    def arch(self, spring, s, point=False, deep=None):
        """The ring over the way: round, or drawn to a point."""
        n = self.h; dd = self.d if deep is None else deep
        for a in range(-n, n + 1):
            r = abs(a) / n; rise = (1 - r) * n * 1.15 if point else math.sqrt(max(0, 1 - r * r)) * (n - .6)
            for b in range(-dd, dd + 1):
                for y in range(spring + 1 + int(round(rise)), spring + n + 2): self.at(a, y, b, s)
        return spring + n + 1

    def lamp(self, a, y, b=0): self.at(a, y, b, lantern(self.P['lamp'], True))

    def done(self):
        g, k = self.g, self.k
        for q in [q for q in g.c if abs(q[0] - C) > self.h or q[1] < 1]: g.c.pop(q)
        k.paint(); k.turn_corners(); connect(g); k.done = True; k.start = None; return k


def room(s, y, h, wall, win, roof, post=None, edge=None):
    """A room over the street, its windows up and down it."""
    n, d = s.h, s.d
    for a in range(-n, n + 1):
        for b in range(-d, d + 1):
            e = abs(a) == n or abs(b) == d
            for v in range(h + 1): s.at(a, y + v, b, '#floor' if v == 0 and not e else (post or wall) if e and abs(a) == n and abs(b) == d else wall if e else AIR)
    for a in range(-n + 1, n):
        if a % 2 == 0 or n < 3:
            for b in (-d, d): [s.at(a, y + v, b, win) for v in range(2, h)]
    if roof: s.k.saddle(C - n, Z - d, C + n, Z + d, y + h, 'x', 1.0, 1, 0, roof, flare=1, frame=False, window=False, **({'edge': edge} if edge else {}))


def west(P):
    s = Span(P, 'span_5', 3, 2); s.piers(5); t = s.arch(4, '#stonew'); room(s, t, 4, '#wall', '#glass', 'slate', s.k.log())
    for a in (-3, 3): s.at(a, 5, 3, '#trim|st|north|top'); s.at(a, 5, -3, '#trim|st|south|top')
    s.lamp(0, 7); [s.at(q, t + 1, 3, '%s_wall_banner[facing=south]' % c, {'id': 'minecraft:banner'}) for q, c in ((-1, 'red'), (1, 'white'))]
    u = Span(P, 'span_3', 2, 1); u.piers(3, deep=1); t = u.arch(3, '#base', deep=1); room(u, t, 3, '#wall', '#glass', 'roof', u.k.log()); u.lamp(0, 5); return s, u


def wa(P):
    s = Span(P, 'span_5', 3, 1); L = s.k.log
    for a in (-3, 3): [s.at(a, y, 0, L()) for y in range(1, 8)]; s.at(a, 1, 1, '#base'); s.at(a, 1, -1, '#base'); [s.at(a, y, b, 'dark_oak_fence') for y in (2, 3) for b in (-1, 1)]
    for a in range(-3, 4): s.at(a, 7, 0, L('x')); s.at(a, 5, 0, L('x')) if abs(a) == 3 else None; s.at(a, 8, 0, '#wood')
    for a in range(-3, 4): s.at(a, 9, 0, '#roof'); s.at(a, 8, 1, '#roof|st|north|bottom'); s.at(a, 8, -1, '#roof|st|south|bottom'); s.at(a, 10, 0, '#roof|sb|bottom')
    s.at(0, 6, 0, 'spruce_planks'); s.lamp(-2, 6); s.lamp(2, 6)
    u = Span(P, 'span_3', 2, 1)
    for a in (-2, 2): [u.at(a, y, 0, L()) for y in range(1, 6)]; u.at(a, 1, 1, 'dark_oak_fence'); u.at(a, 1, -1, 'dark_oak_fence')
    for a in range(-2, 3): u.at(a, 5, 0, L('x')); u.at(a, 7, 0, '#roof'); u.at(a, 6, 0, '#wood'); u.at(a, 6, 1, '#roof|st|north|bottom'); u.at(a, 6, -1, '#roof|st|south|bottom'); u.at(a, 8, 0, '#roof|sb|bottom')
    u.lamp(0, 4); return s, u


def heian(P):
    s = Span(P, 'span_5', 3, 1); RD = 'stripped_acacia_log[axis=%s]'                     # a gate of the city's wards: vermilion posts, white between the beams, bark over it
    for a in (-3, 3): [s.at(a, y, 0, RD % 'y') for y in range(1, 8)]; [s.at(a, y, b, RD % 'y') for y in range(1, 5) for b in (-1, 1)]
    for a in range(-3, 4): s.at(a, 6, 0, RD % 'x'); s.at(a, 7, 0, '#wall' if abs(a) % 2 == 0 and abs(a) < 3 else RD % 'x'); s.at(a, 8, 0, RD % 'x'); s.at(a, 9, 0, '#roof'); s.at(a, 8, 1, '#roof|st|north|bottom'); s.at(a, 8, -1, '#roof|st|south|bottom'); s.at(a, 10, 0, '#ridge|sb|bottom')
    s.lamp(0, 5)
    u = Span(P, 'span_3', 2, 1)                                         # over a lane a plain one, as between two walls of earth
    for a in (-2, 2): [u.at(a, y, 0, s.k.log()) for y in range(1, 6)]
    for a in range(-2, 3): u.at(a, 5, 0, s.k.log('x')); u.at(a, 7, 0, '#roof'); u.at(a, 6, 0, '#wood'); u.at(a, 6, 1, '#roof|st|north|bottom'); u.at(a, 6, -1, '#roof|st|south|bottom'); u.at(a, 8, 0, '#ridge|sb|bottom')
    u.lamp(0, 4); return s, u


def kara(P):
    s = Span(P, 'span_5', 3, 1); RD = 'stripped_mangrove_log[axis=y]'
    for a in (-3, 3): [s.at(a, y, 0, RD if y > 1 else '#base') for y in range(1, 9)]; [s.at(a, y, b, '#base' if y < 2 else '#base|sb|bottom') for y in (1, 2) for b in (-1, 1)]
    for a in range(-2, 3): s.at(a, 7, 0, '#beam'); s.at(a, 8, 0, '#red' if a else 'gold_block'); s.at(a, 9, 0, '#beam')
    for a in range(-3, 4):
        s.at(a, 9 if abs(a) == 3 else 10, 0, '#gold'); y = 9 if abs(a) == 3 else 10
        s.at(a, y, 1, '#gold|st|north|bottom'); s.at(a, y, -1, '#gold|st|south|bottom'); s.at(a, y + 1, 0, '#gold|sb|bottom') if abs(a) > 1 else None
    for a in (-1, 0, 1): s.at(a, 11, 0, '#red'); s.at(a, 12, 0, '#gold'); s.at(a, 12, 1, '#gold|st|north|bottom'); s.at(a, 12, -1, '#gold|st|south|bottom'); s.at(a, 13, 0, '#gold|sb|bottom')
    s.lamp(-2, 6); s.lamp(2, 6)
    u = Span(P, 'span_3', 2, 0)                                         # a white wall over the lane, a round way through it
    for a in range(-2, 3):
        for y in range(1, 7):
            if abs(a) == 2 or math.hypot(a, y - 2.4) > 2.1: u.at(a, y, 0, '#wall' if y > 1 else '#base')
        u.at(a, 7, 0, '#roof'); u.at(a, 7, 1, '#roof|st|north|bottom'); u.at(a, 7, -1, '#roof|st|south|bottom'); u.at(a, 8, 0, '#roof|sb|bottom')
    return s, u


def sand(P):
    out = []
    for nm, n, d, sp in (('span_5', 3, 3, 4), ('span_3', 2, 3, 3)):
        s = Span(P, nm, n, d); s.piers(sp + 1, '#wall'); t = s.arch(sp, '#wall', True); room(s, t, 4, '#wall', 'jungle_fence', None)
        for a in range(-n, n + 1):
            for b in range(-d, d + 1):
                s.at(a, t + 4, b, '#wall'); e = abs(a) == n or abs(b) == d
                if e: s.at(a, t + 5, b, '#wall' if (a + b) % 2 else '#wall|sb|bottom')
        for b in (-d, d): [s.at(a, y, b, '#tile' if (a + y) % 3 else '#blue') for a in range(-n, n + 1) for y in (t, t + 4)]
        for b in (-2, 2): s.lamp(0, sp + n + 1 - (0 if n > 2 else 0), b)
        out.append(s)
    return out


def terra(P):
    s = Span(P, 'span_5', 3, 1); s.piers(5, '#wall'); t = s.arch(4, '#wall')
    for a in range(-3, 4): [s.at(a, t + 1, b, '#pale' if a % 2 else '#wall') for b in (-1, 0, 1)]; s.at(a, t + 2, 0, '#wall' if a % 2 else '#wall|sb|bottom') if a % 2 or abs(a) == 3 else None
    for a in (-3, 3): s.at(a, t + 3, 0, '#wall'); s.at(a, 6, 2, s.k.log('z')); s.at(a, 6, -2, s.k.log('z')); s.at(a, 4, 2, s.k.log('z')); s.at(a, 4, -2, s.k.log('z'))
    s.lamp(0, 7)
    u = Span(P, 'span_3', 2, 2)
    for b in (-2, 2): [u.at(a, y, b, '#wall') for a in (-2, 2) for y in range(1, 5)]; [u.at(a, 5, b, u.k.log('x')) for a in range(-2, 3)]
    for a in range(-1, 2):
        for b in range(-1, 2): u.at(a, 5, b, ('red_wool', 'yellow_wool', 'cyan_wool')[(a + b) % 3])
    for b in (-1, 0, 1): u.at(-2, 5, b, u.k.log('z')); u.at(2, 5, b, u.k.log('z'))
    return s, u


def snow(P):
    s = Span(P, 'span_5', 3, 1)
    for a in (-3, 3): [s.at(a, y, b, '#base' if y < 2 else 'spruce_log[axis=%s]' % ('y' if b == 0 else 'z')) for y in range(1, 8) for b in (-1, 0, 1)]
    for a in range(-3, 4): [s.at(a, 7, b, 'spruce_log[axis=x]') for b in (-1, 1)]; s.at(a, 7, 0, '#floor')
    s.k.saddle(C - 3, Z - 1, C + 3, Z + 1, 8, 'z', 1.25, 0, 1, 'tile', flare=0, edge='smooth_quartz_stairs', frame=False, window=False, fill='#wall'); s.at(0, 9, 2, '#gold'); [s.at(a, 6, 0, 'smooth_quartz_stairs[facing=%s,half=top,shape=straight,waterlogged=false]' % f) for a, f in ((-2, 'west'), (2, 'east'))]; s.lamp(0, 6)
    u = Span(P, 'span_3', 2, 0)
    for a in (-2, 2): [u.at(a, y, 0, 'spruce_log[axis=y]') for y in range(1, 6)]
    for a in range(-2, 3): u.at(a, 5, 0, 'stripped_spruce_log[axis=x]'); u.at(a, 6, 0, '#blue' if a % 2 == 0 else '#trim'); u.at(a, 7, 0, '#trim|sb|bottom')
    u.at(0, 7, 0, '#trim'); u.at(0, 8, 0, '#gold'); u.lamp(0, 4); return s, u


def jungle(P):
    s = Span(P, 'span_5', 3, 1); SJ = 'stripped_jungle_log[axis=%s]'
    for a in (-3, 3): [s.at(a, y, b, '#base' if y < 2 else SJ % 'y') for y in range(1, 8) for b in (-1, 1)]; [s.at(a, y, 0, 'jungle_fence') for y in (2, 5)]
    for a in range(-3, 4): [s.at(a, 7, b, SJ % 'x') for b in (-1, 1)]; s.at(a, 7, 0, '#floor')
    s.k.saddle(C - 3, Z - 1, C + 3, Z + 1, 8, 'z', 1.5, 0, 1, 'roof', flare=0, edge='dark_prismarine_stairs', frame=False, window=False, fill='#gold')
    t = max(y for x, y, z in s.g.c if x == C); s.at(0, t + 1, 0, '#gold'); s.at(0, t + 2, 0, 'lightning_rod[facing=up,powered=false,waterlogged=false]'); s.lamp(-2, 6, 1); s.lamp(2, 6, 1)
    u = Span(P, 'span_3', 2, 0)
    for a in (-2, 2): [u.at(a, y, 0, 'bamboo_block[axis=y]') for y in range(1, 6)]
    for a in range(-2, 3): u.at(a, 6, 0, 'stripped_bamboo_block[axis=x]')
    for a in (-1, 1): u.lamp(a, 5); 
    u.at(0, 7, 0, '#gold'); return s, u


def dark(P):
    s = Span(P, 'span_5', 3, 1); s.piers(5, '#base'); t = s.arch(3, '#stonew', True)
    for a in (-3, 3): [s.at(a, y, 0, '#trim') for y in range(t + 1, t + 4)]; s.at(a, t + 4, 0, '#trim|wl'); s.at(a, 4, 2, 'purple_wall_banner[facing=south]', {'id': 'minecraft:banner'}); s.at(a, 4, -2, 'purple_wall_banner[facing=north]', {'id': 'minecraft:banner'})
    for a in range(-2, 3): s.at(a, t + 1, 0, '#trim' if a % 2 else '#trim|sb|bottom')
    s.at(0, t - 1, 0, 'chain[axis=y,waterlogged=false]') if s.g.empty(C, t - 1, Z) else None; s.lamp(0, 5)
    u = Span(P, 'span_3', 2, 0)
    for a in (-2, 2): [u.at(a, y, 0, '#base' if y < 3 else u.k.log()) for y in range(1, 6)]
    for a in range(-2, 3): u.at(a, 6, 0, u.k.log('x'))
    for a in (-1, 1): u.at(a, 5, 0, 'chain[axis=y,waterlogged=false]')
    u.lamp(-1, 4); u.lamp(1, 4); return s, u


def ash(P):
    s = Span(P, 'span_5', 3, 1); s.piers(6, '#wall'); t = s.arch(4, '#trim')
    for a in (-3, 3): s.at(a, t + 1, 0, '#base'); s.at(a, t + 2, 0, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for a in range(-2, 3): s.at(a, t + 1, 0, 'red_nether_brick_wall[east=low,north=none,south=none,up=true,waterlogged=false,west=low]')
    s.lamp(0, 7)
    u = Span(P, 'span_3', 2, 0)
    for a in (-2, 2): [u.at(a, y, 0, '#wall' if y < 5 else '#trim') for y in range(1, 7)]; u.at(a, 7, 0, 'shroomlight')
    for a in range(-1, 2): u.at(a, 6, 0, 'nether_brick_fence[east=true,north=false,south=false,waterlogged=false,west=true]')
    u.lamp(0, 5); return s, u


def ice(P):
    s = Span(P, 'span_5', 3, 1); s.piers(5, '#trim', 1); t = s.arch(4, '#crys', True)
    for a in (-3, 3): [s.at(a, y, 0, '#crys' if y < t + 5 else 'light_blue_stained_glass') for y in range(t + 1, t + 6)]; s.at(a, 5, 0, 'sea_lantern')
    [s.at(0, t + v, 0, '#trim' if v < 3 else '#crys') for v in (1, 2, 3, 4)]; s.lamp(0, 6)
    u = Span(P, 'span_3', 2, 0)
    for a in (-2, 2): [u.at(a, y, 0, '#trim') for y in range(1, 6)]; u.at(a, 6, 0, '#crys'); u.at(a, 7, 0, 'light_blue_stained_glass')
    for a in range(-1, 2): u.at(a, 5, 0, '#crys'); u.at(a, 6, 0, '#trim|sb|bottom')
    u.lamp(0, 4); return s, u


OF = {'folk': west, 'folk_wa': wa, 'folk_heian': heian, 'folk_kara': kara, 'folk_sand': sand, 'folk_terra': terra, 'folk_snow': snow, 'folk_jungle': jungle, 'dark': dark, 'dark_ash': ash, 'dark_ice': ice}


def spans(P): return [s.done() for s in OF[P['dir']](P)]


if __name__ == '__main__':
    import subprocess, sys
    import grandlook
    col, out = sys.argv[1:3]; a = []
    for i, n in enumerate(sys.argv[3:] or grandlook.LAND):
        P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark'))
        for j, k in enumerate(spans(P)): s = k.save(out); print(n, k.nm, s); a.append('%s/growth/%s/%s.nbt@%d,0,%d' % (out, n, k.nm, i % 5 * 20 + j * 10, i // 5 * 20))
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'), col, out + '/spans.png', 'se'] + a + ['--fov=46', '--eye=48,30,74', '--at=48,4,10', '--size=1700x850', '--ground=stone_bricks'], stdout=subprocess.DEVNULL)
