"""blocks.py: the sets of the films (r117; the user: "マイクラらしさが無い"): real blocks, read and written in the dense form the ships and castles have (tools/mc/structgen.py),
and laid as meshes for the previewer (stage.js) much as the game lays them (movie/client/stage/Blocks.java): faces nobody sees left out, corners darkened, lamps' light spread."""
import gzip, io, json, os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../..'); sys.path.insert(0, os.path.join(ROOT, 'tools/mc'))
OVER = os.path.join(ROOT, 'neoforge1211patch/overlay')
GROW = os.path.join(OVER, 'data/oror_supreme_bosses/structure/growth'); FLEET = os.path.join(OVER, 'assets/oror_supreme_bosses/fleet'); FILMS = os.path.join(OVER, 'assets/oror_supreme_bosses/films')


def nbt(b):
    f = io.BytesIO(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
    def s(): return f.read(struct.unpack('>H', f.read(2))[0]).decode('utf8')
    n4 = lambda: struct.unpack('>i', f.read(4))[0]
    def v(t):
        if t in (1, 2, 3, 4, 5, 6): c, n = {1: ('b', 1), 2: ('h', 2), 3: ('i', 4), 4: ('q', 8), 5: ('f', 4), 6: ('d', 8)}[t]; return struct.unpack('>' + c, f.read(n))[0]
        if t == 7: return f.read(n4())
        if t == 8: return s()
        if t == 9: k = f.read(1)[0]; return [v(k) for _ in range(n4())]
        if t == 10:
            o = {}
            while True:
                k = f.read(1)[0]
                if not k: return o
                q = s(); o[q] = v(k)
        n = n4(); return np.frombuffer(f.read((4 if t == 11 else 8) * n), '>i4' if t == 11 else '>i8').astype(np.int64)
    t = f.read(1)[0]; s(); return v(t)


class Set:
    """A place made of blocks. at[y, z, x]: which of the palette (0: nothing)."""
    def __init__(self, w, h, d): self.w, self.h, self.d = w, h, d; self.at = np.zeros((h, d, w), np.int32); self.pal = [None]; self.idx = {}
    def s(self, name):
        """'oak_stairs[facing=north]' -> its number."""
        if name in (None, 'air', ''): return 0
        if ':' not in name.split('[')[0]: name = 'minecraft:' + name
        if name not in self.idx: self.idx[name] = len(self.pal); self.pal.append(name)
        return self.idx[name]
    def put(self, x, y, z, name):
        if 0 <= x < self.w and 0 <= y < self.h and 0 <= z < self.d: self.at[int(y), int(z), int(x)] = self.s(name)
    def fill(self, x0, y0, z0, x1, y1, z1, name):
        x0, y0, z0 = max(0, int(x0)), max(0, int(y0)), max(0, int(z0)); self.at[y0:max(y0, int(y1) + 1), z0:max(z0, int(z1) + 1), x0:max(x0, int(x1) + 1)] = self.s(name)
    def where(self, mask, name): self.at[mask] = self.s(name)
    def grid(self): return np.meshgrid(np.arange(self.h), np.arange(self.d), np.arange(self.w), indexing='ij')
    def lay(self, o, x, y, z):
        """Another set into this one (its nothing leaves what is there)."""
        m = np.array([0] + [self.s(n) for n in o.pal[1:]], np.int32)[o.at]
        for yy in range(o.h):
            Y = y + yy
            if not 0 <= Y < self.h: continue
            x0, z0 = max(0, x), max(0, z); x1, z1 = min(self.w, x + o.w), min(self.d, z + o.d)
            if x1 <= x0 or z1 <= z0: return self
            a = m[yy, z0 - z:z1 - z, x0 - x:x1 - x]; b = self.at[Y, z0:z1, x0:x1]; b[a > 0] = a[a > 0]
        return self
    def cut(self, y0=0, y1=None): self.at = self.at[y0:y1].copy(); self.h = self.at.shape[0]; return self
    def save(self, name):
        import structgen as G
        used = np.unique(self.at); used = used[used > 0]; m = np.zeros(len(self.pal), np.int64); m[used] = np.arange(1, len(used) + 1); a = m[self.at].ravel()
        n = np.flatnonzero(np.diff(a)); st = np.r_[0, n + 1]; ln = np.diff(np.r_[st, len(a)]); run = []
        for v, k in zip(a[st], ln):
            while k > 0: q = min(int(k), 500000); run.append(q << 12 | int(v)); k -= q
        if run and run[-1] & 4095 == 0: run.pop()
        pal = []
        for i in used:
            nm, pr = G.state(self.pal[i]); e = {'Name': nm}
            if pr: e['Properties'] = dict(sorted(pr.items()))
            pal.append(e)
        os.makedirs(FILMS, exist_ok=True); p = os.path.join(FILMS, name + '.nbt'); open(p, 'wb').write(G.nbt_bytes({'size': G.L(3, [G.Int(self.w), G.Int(self.h), G.Int(self.d)]), 'palette': G.L(10, pal), 'cells': G.IntArray(run)})); return os.path.getsize(p)


def load(src):
    """'growth/folk/keep', 'fleet/folk' or 'films/x'."""
    k, n = src.split('/', 1); p = os.path.join({'growth': GROW, 'fleet': FLEET, 'films': FILMS}[k], n + '.nbt'); t = nbt(open(p, 'rb').read()); w, h, d = t['size']; o = Set(w, h, d)
    names = [0] + [o.s(e['Name'] + ('[' + ','.join(f'{a}={b}' for a, b in e['Properties'].items()) + ']' if e.get('Properties') else '')) for e in t['palette']]; c = np.asarray(t['cells']); flat = np.repeat(np.array(names, np.int32)[c & 4095], c >> 12); q = np.zeros(w * h * d, np.int32); q[:len(flat)] = flat[:len(q)]; o.at = q.reshape(h, d, w)
    air = [i for i, n in enumerate(o.pal) if n and n.split('[')[0] in ('minecraft:air', 'minecraft:structure_void', 'minecraft:cave_air', 'minecraft:barrier', 'minecraft:light')]; o.at[np.isin(o.at, air)] = 0; return o


# ------------------------------------------------------------------------------------------------ the picture of a block, for the previewer only (the game has its own)
COL = json.load(open(os.path.join(ROOT, 'neoforge1211patch/out/lane_tc/colors.json')))
COL['minecraft:grass_block'] = [[104, 150, 66, 1], [127, 107, 66, 1]]; COL['minecraft:water'] = [[52, 88, 196, .72]] * 2
for t in 'oak jungle acacia dark_oak mangrove'.split(): COL[f'minecraft:{t}_leaves'] = [[62, 108, 40, .8]] * 2
COL['minecraft:spruce_leaves'] = [[52, 84, 52, .8]] * 2; COL['minecraft:birch_leaves'] = [[92, 118, 58, .8]] * 2
for t in 'short_grass fern tall_grass vine'.split(): COL['minecraft:' + t] = [[96, 146, 62, .4]] * 2
LAMP = {'torch': 14, 'wall_torch': 14, 'lantern': 15, 'soul_lantern': 10, 'soul_torch': 10, 'glowstone': 15, 'sea_lantern': 15, 'shroomlight': 15, 'end_rod': 14, 'lava': 15, 'fire': 15, 'magma_block': 3, 'jack_o_lantern': 15, 'beacon': 15, 'crying_obsidian': 10, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15, 'amethyst_cluster': 5, 'glow_lichen': 7, 'campfire': 15, 'soul_campfire': 10, 'redstone_block': 0, 'nether_portal': 11, 'end_portal_frame': 1, 'respawn_anchor': 12, 'enchanting_table': 7, 'candle': 6, 'soul_fire': 10}


def props(n): i = n.find('['); return (n, {}) if i < 0 else (n[:i], dict(q.split('=') for q in n[i + 1:-1].split(',')))
def lamp(n):
    b, p = props(n); k = b.split(':')[1]
    if p.get('lit') == 'false': return 0
    if k in ('redstone_lamp', 'furnace', 'blast_furnace', 'smoker') or k.endswith('copper_bulb'): return 15 if p.get('lit') == 'true' else 0
    if k.endswith('candle') and p.get('lit') != 'true': return 0
    return LAMP.get(k, 15 if k == 'light' else 0)


def shape(n):
    """Its boxes (sixteenths), or None: a whole cube; whether light goes by."""
    b, p = props(n); k = b.split(':')[1]; f = p.get('facing', 'north')
    side = {'north': (0, 0, 8, 16, 16, 16), 'south': (0, 0, 0, 16, 16, 8), 'west': (8, 0, 0, 16, 16, 16), 'east': (0, 0, 0, 8, 16, 16)}
    if k.endswith('_slab'): t = p.get('type', 'bottom'); return None if t == 'double' else [(0, 8, 0, 16, 16, 16)] if t == 'top' else [(0, 0, 0, 16, 8, 16)]
    if k.endswith('_stairs'):
        up = p.get('half') == 'top'; back = {'north': (0, 0, 16, 8), 'south': (0, 8, 16, 16), 'west': (0, 0, 8, 16), 'east': (8, 0, 16, 16)}[f]; return [(0, 8 if up else 0, 0, 16, 16 if up else 8, 16), (back[0], 0 if up else 8, back[1], back[2], 8 if up else 16, back[3])]
    if k.endswith('_wall') or k.endswith('_fence') or k.endswith('_pane') or k == 'iron_bars':
        th, hi = (4, 14) if k.endswith('_wall') else (1, 15) if k.endswith('_fence') else (1, 16); o = [(8 - th if k.endswith('_wall') else 6 if k.endswith('_fence') else 7, 0, 8 - th if k.endswith('_wall') else 6 if k.endswith('_fence') else 7, 8 + th if k.endswith('_wall') else 10 if k.endswith('_fence') else 9, 16, 8 + th if k.endswith('_wall') else 10 if k.endswith('_fence') else 9)]
        for q, bx in (('north', (8 - th, 0, 0, 8 + th, hi, 8)), ('south', (8 - th, 0, 8, 8 + th, hi, 16)), ('west', (0, 0, 8 - th, 8, hi, 8 + th)), ('east', (8, 0, 8 - th, 16, hi, 8 + th))):
            if p.get(q) in ('true', 'low', 'tall'): o.append(bx)
        return o
    if k.endswith('_carpet') or k in ('snow', 'moss_carpet', 'lily_pad', 'heavy_weighted_pressure_plate', 'light_weighted_pressure_plate') or k.endswith('pressure_plate'): h = 2 * int(p.get('layers', 1)) if k == 'snow' else 1; return [(0, 0, 0, 16, h, 16)]
    if k.endswith('_trapdoor'):
        if p.get('open') == 'true': return [{'north': (0, 0, 13, 16, 16, 16), 'south': (0, 0, 0, 16, 16, 3), 'west': (13, 0, 0, 16, 16, 16), 'east': (0, 0, 0, 3, 16, 16)}[f]]
        return [(0, 13, 0, 16, 16, 16)] if p.get('half') == 'top' else [(0, 0, 0, 16, 3, 16)]
    if k.endswith('_door'): return [{'north': (0, 0, 13, 16, 16, 16), 'south': (0, 0, 0, 16, 16, 3), 'west': (13, 0, 0, 16, 16, 16), 'east': (0, 0, 0, 3, 16, 16)}[f]]
    if k.endswith('lantern') and k not in ('sea_lantern', 'jack_o_lantern'): return [(5, 1, 5, 11, 8, 11)] if p.get('hanging') == 'true' else [(5, 0, 5, 11, 7, 11), (6, 7, 6, 10, 9, 10)]
    if k == 'end_rod' or k == 'chain' or k == 'lightning_rod': a = p.get('axis') or {'east': 'x', 'west': 'x', 'north': 'z', 'south': 'z'}.get(p.get('facing', 'up'), 'y'); return [{'y': (7, 0, 7, 9, 16, 9), 'x': (0, 7, 7, 16, 9, 9), 'z': (7, 7, 0, 9, 9, 16)}[a]]
    if 'torch' in k: return [(7, 0, 7, 9, 10, 9)]
    if k.endswith('candle'): return [(7, 0, 7, 9, 6, 9)]
    if k.endswith('_banner') or k.endswith('_sign') or k.endswith('_button') or k in ('ladder', 'vine', 'lever', 'tripwire_hook', 'glow_lichen'): return [{'north': (1, 0, 14, 15, 16, 15), 'south': (1, 0, 1, 15, 16, 2), 'west': (14, 0, 1, 15, 16, 15), 'east': (1, 0, 1, 2, 16, 15)}.get(f, (1, 0, 7, 15, 16, 8))] if not k.endswith('_button') else [(6, 6, 14, 10, 10, 16)]
    if k in ('short_grass', 'fern', 'tall_grass', 'poppy', 'dandelion', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy', 'blue_orchid', 'lily_of_the_valley', 'wheat', 'dead_bush', 'pink_petals', 'large_fern', 'peony', 'rose_bush', 'lilac', 'sunflower', 'wither_rose', 'cobweb', 'amethyst_cluster', 'sugar_cane', 'bamboo', 'seagrass', 'kelp', 'kelp_plant', 'fire', 'soul_fire', 'crimson_roots', 'warped_roots', 'nether_sprouts') or k.endswith('_tulip') or k.endswith('_sapling'): return 'cross'
    if k in ('flower_pot',) or k.startswith('potted_'): return [(5, 0, 5, 11, 6, 11)]
    if k.endswith('_bed'): return [(0, 3, 0, 16, 9, 16)]
    if k in ('chest', 'barrel_', 'ender_chest', 'trapped_chest'): return [(1, 0, 1, 15, 14, 15)]
    if k in ('anvil', 'hopper', 'brewing_stand', 'lectern', 'grindstone', 'bell', 'cauldron', 'water_cauldron', 'conduit', 'campfire', 'soul_campfire', 'decorated_pot'): return [(3, 0, 3, 13, 14, 13)]
    if k == 'dirt_path' or k == 'farmland': return [(0, 0, 0, 16, 15, 16)]
    if k == 'water': return 'water'
    if b.startswith('create:') and COL.get(b, [[0, 0, 0, 1]])[0][3] < .8: return [(3, 0, 3, 13, 13, 13)]
    return None


def clear(n): k = props(n)[0]; return 'glass' in k or k.endswith('_leaves') or k.endswith('water') or k.endswith(':ice') or 'slime' in k or k.endswith('portal') or 'grate' in k


ATLAS = 32                                                                                       # tiles of sixteen by sixteen, 32 by 32 of them, two (top, side) to a block
class Pictures:
    def __init__(self): self.im = np.zeros((ATLAS * 16, ATLAS * 16, 4), np.uint8); self.at = {}; self.n = 0
    def of(self, name, side):
        b = props(name)[0]; a = 'y' if not name.count('axis=') else props(name)[1]['axis']; key = (b, side)
        if key in self.at: return self.at[key]
        c = COL.get(b)
        if c is None:
            base = b
            for q in ('_stairs', '_slab', '_wall', '_fence', '_button', '_trapdoor', '_door', '_fence_gate', '_pressure_plate'):
                if b.endswith(q): base = b[:-len(q)]; c = next((COL[x] for x in (base, base + 's', base + '_planks', base + '_block') if x in COL), None); break
        c = np.array((c or [[150, 140, 140, 1]] * 2)[1 if side else 0], float); g = np.random.default_rng(zlib.crc32((b + str(side)).encode())); k = b.split(':')[1]; q = np.ones((16, 16)) + g.normal(0, .045, (16, 16)); big = g.normal(0, .05, (4, 4)).repeat(4, 0).repeat(4, 1); q += big; al = np.full((16, 16), 255.)
        yy, xx = np.mgrid[0:16, 0:16]
        if 'planks' in k or any(k.endswith(s) for s in ('_stairs', '_slab', '_fence', '_trapdoor', '_door')) and any(w in k for w in 'oak spruce birch jungle acacia mangrove cherry bamboo crimson warped'.split()): q = 1 + g.normal(0, .03, (16, 16)) + g.normal(0, .05, (4, 1)).repeat(4, 0); q[3::4] *= .72; q[:4, 7] *= .78; q[4:8, 13] *= .78; q[8:12, 4] *= .78; q[12:, 10] *= .78
        elif 'bricks' in k or 'brick_' in k or k.endswith('tiles') or 'tile_' in k: hh = 8 if 'stone_brick' in k and 'end' not in k else 4; q = 1 + g.normal(0, .035, (16, 16)); r = yy // hh; off = (r % 2) * 4; m = (yy % hh == hh - 1) | ((xx + off) % 8 == 7); q[m] *= .74; q[(yy % hh == 0) & ~m] *= 1.10
        elif k.endswith('_log') or k.endswith('_wood') or k.endswith('stem') or 'pillar' in k or 'basalt' in k: q = 1 + g.normal(0, .02, (16, 16)) + g.normal(0, .09, (1, 16)).repeat(16, 0)
        elif 'leaves' in k: q = 1 + g.normal(0, .17, (16, 16)); al = np.where(g.random((16, 16)) < .20, 0, 255.)
        elif k == 'grass_block' and side: q = 1 + g.normal(0, .07, (16, 16)); cc = np.where((yy < 3 + g.integers(0, 2, 16)[None])[..., None], np.array([104, 150, 66.]), np.array([134, 96, 67.])); px = cc * q[..., None]; return self._add(key, px, al)
        elif 'polished' in k or k in ('gold_block', 'iron_block', 'diamond_block', 'quartz_block', 'copper_block', 'netherite_block', 'emerald_block', 'lapis_block') or k.startswith('smooth') or k.startswith('chiseled'): q = 1 + g.normal(0, .015, (16, 16)); q[0] *= 1.10; q[:, 0] *= 1.08; q[15] *= .82; q[:, 15] *= .86
        elif 'glass' in k: al = np.where((yy % 15 == 0) | (xx % 15 == 0), 255., 90)
        elif 'concrete' in k and 'powder' not in k: q = 1 + g.normal(0, .008, (16, 16))
        elif 'wool' in k: q = 1 + .05 * (((xx + yy) % 4 < 2) - .5) + g.normal(0, .025, (16, 16))
        elif shape(name) == 'cross': al = np.where((np.abs(xx - 7.5 + g.normal(0, 1.2, (16, 1))) < 1.0 + (yy < 6) * 2.2) & (yy > 1), 255., 0); q[yy > 7] *= .7
        elif lamp(name) > 12: q = .92 + .16 * (np.maximum(np.abs(xx - 7.5), np.abs(yy - 7.5)) < 5) + g.normal(0, .05, (16, 16))
        if 'water' in k: al[:] = 190
        if lamp(name) > 9: c[:3] = np.minimum(255, c[:3] * 1.25 + 30)
        return self._add(key, c[:3] * q[..., None], al)
    def _add(self, key, px, al): n = self.n; self.n += 1; assert n < ATLAS * ATLAS, 'too many pictures'; x, y = n % ATLAS * 16, n // ATLAS * 16; self.im[y:y + 16, x:x + 16, :3] = np.clip(px, 0, 255); self.im[y:y + 16, x:x + 16, 3] = al; self.at[key] = n; return n


FACE = [((0, -1, 0), .5), ((0, 1, 0), 1.0), ((0, 0, -1), .8), ((0, 0, 1), .8), ((-1, 0, 0), .6), ((1, 0, 0), .6)]
def corners(f, b):
    """The four corners of a face of a box, and its uv (sixteenths), seen from without, anticlockwise."""
    x0, y0, z0, x1, y1, z1 = b
    return {0: ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]), 1: ([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]),
            2: ([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], [(16 - x1, 16 - y0), (16 - x0, 16 - y0), (16 - x0, 16 - y1), (16 - x1, 16 - y1)]), 3: ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x0, 16 - y0), (x1, 16 - y0), (x1, 16 - y1), (x0, 16 - y1)]),
            4: ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], [(z0, 16 - y0), (z1, 16 - y0), (z1, 16 - y1), (z0, 16 - y1)]), 5: ([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], [(16 - z1, 16 - y0), (16 - z0, 16 - y0), (16 - z0, 16 - y1), (16 - z1, 16 - y1)])}[f]


def bake(o, pics, amb=(1, 1, 1), glow=(1.0, .72, .38), piece=None, out=False, eyes=None):
    """-> positions (n, 3), uv (n, 2), colour (n, 4 bytes): four to a face. piece: only where this is true."""
    a = o.at; H, D, W = a.shape; full = np.zeros(len(o.pal), bool); lit = np.zeros(len(o.pal), int); shp = [None] * len(o.pal); see = np.zeros(len(o.pal), bool)
    for i, n in enumerate(o.pal):
        if n: shp[i] = shape(n); see[i] = clear(n); full[i] = shp[i] is None and not see[i]; lit[i] = lamp(n)
    if piece is not None: a = np.where(piece, a, 0)
    P = np.pad(a, 1); F = full[P];
    if out:                                                                                      # seen from without only: the air that hangs together with the open sky
        from scipy import ndimage
        shut = np.array([bool(n) and (full[i] or see[i] and 'leaves' not in n and 'water' not in n or any(q in n for q in ('_pane', '_door', '_trapdoor', '_banner', '_bars'))) for i, n in enumerate(o.pal)]); lab, _ = ndimage.label(~shut[P]); O = lab == lab[-1, 0, 0]; O |= ndimage.binary_dilation(O) & ~F & (P > 0)
    else: O = None
    L = lit[P].astype(np.float32); open_ = ~F
    for _ in range(14 if L.any() else 0):                                                       # the lamps' light through the open air
        m = L.copy()
        for ax in range(3):
            for sh in (1, -1): m = np.maximum(m, np.roll(L, sh, ax) - 1)
        m = np.where(open_ | (lit[P] > 0), m, 0); 
        if (m == L).all(): break
        L = m
    pos, uv, col, own_ = [], [], [], []; amb = np.array(amb, float); glow = np.array(glow, float)
    E = None if eyes is None else np.array(eyes, float).reshape(-1, 3)
    def add(ys, zs, xs, f, box, tile, ao=True, own=0):
        """A face for each of these places."""
        if E is not None and len(ys): ax = (1, 1, 2, 2, 0, 0)[f]; pl = (ys, ys, zs, zs, xs, xs)[f] + (box[1], box[4], box[2], box[5], box[0], box[3])[f] / 16; q_ = E[:, ax].max() > pl - .1 if f % 2 else E[:, ax].min() < pl + .1; ys, zs, xs = ys[q_], zs[q_], xs[q_]
        if not len(ys): return
        (dx, dy, dz), sh = FACE[f]; cs, uvs = corners(f, box); n = len(ys); q = np.zeros((n, 4, 3), np.float32); t = np.zeros((n, 4, 2), np.float32); c = np.ones((n, 4, 3))
        base = np.stack([xs, ys, zs], 1).astype(np.float32); nx, ny, nz = xs + dx + 1, ys + dy + 1, zs + dz + 1; lm = L[ny, nz, nx]; tx, ty = tile % ATLAS, tile // ATLAS
        for k in range(4):
            p = cs[k]; q[:, k] = base + np.array(p, np.float32) / 16; t[:, k, 0] = (tx * 16 + np.clip(uvs[k][0], .02, 15.98)) / (ATLAS * 16); t[:, k, 1] = (ty * 16 + np.clip(uvs[k][1], .02, 15.98)) / (ATLAS * 16); dark = np.zeros(n); ll = lm.copy()
            if ao:
                s = [1 if v > 8 else -1 for v in p]
                if f < 2: u, w, uw = (0, 0, s[0]), (0, s[2], 0), (0, s[2], s[0])
                elif f < 4: u, w, uw = (0, 0, s[0]), (s[1], 0, 0), (s[1], 0, s[0])
                else: u, w, uw = (0, s[2], 0), (s[1], 0, 0), (s[1], s[2], 0)
                fa, fb, fc = (F[ny + o_[0], nz + o_[1], nx + o_[2]] for o_ in (u, w, uw)); dark = np.where(fa & fb, 3, fa * 1 + fb * 1 + fc * 1); ll = (lm + sum(L[ny + o_[0], nz + o_[1], nx + o_[2]] for o_ in (u, w, uw))) / np.maximum(1, 4 - (fa * 1 + fb * 1 + fc * 1)); ll = np.maximum(ll, lm * .8)
            g = (np.maximum(ll, own) / 15) ** 1.6; c[:, k] = sh * (1 - .17 * dark)[:, None] * amb + g[:, None] * glow * (.55 + .45 * sh)
        pos.append(q); uv.append(t); col.append(c); own_.append(np.stack([xs, ys, zs], 1))
    for i in np.unique(a):
        if not i or o.pal[i] == FILL: continue
        n = o.pal[i]; ys, zs, xs = np.nonzero(a == i); s = shp[i]; tt, ts = pics.of(n, 0), pics.of(n, 1); own = lit[i]
        if s == 'cross':
            for (x0, z0, x1, z1) in ((1, 1, 15, 15), (1, 15, 15, 1)):
                m = len(ys); q = np.zeros((m, 4, 3), np.float32); t = np.zeros((m, 4, 2), np.float32); tx, ty = ts % ATLAS, ts // ATLAS; lm = L[ys + 1, zs + 1, xs + 1]; g = (np.maximum(lm, own) / 15) ** 1.6
                for k, (x, y, z, u, v) in enumerate(((x0, 0, z0, .02, 15.98), (x1, 0, z1, 15.98, 15.98), (x1, 16, z1, 15.98, .02), (x0, 16, z0, .02, .02))): q[:, k] = np.stack([xs, ys, zs], 1) + np.array([x, y, z], np.float32) / 16; t[:, k] = ((tx * 16 + u) / (ATLAS * 16), (ty * 16 + v) / (ATLAS * 16))
                pos.append(q); uv.append(t); col.append(np.repeat((amb + g[:, None] * glow)[:, None], 4, 1)); own_.append(np.stack([xs, ys, zs], 1))
            continue
        boxes = [(0, 0, 0, 16, 14 if s == 'water' else 16, 16)] if s is None or s == 'water' else s
        for bx in boxes:
            whole = s is None or s == 'water'
            for f, ((dx, dy, dz), _) in enumerate(FACE):
                y, z, x = ys, zs, xs
                if O is not None: ok = (O[y + dy + 1, z + dz + 1, x + dx + 1] | O[y + 1, z + 1, x + 1]); y, z, x = y[ok], z[ok], x[ok]
                edge = (bx[1] == 0, bx[4] == 16, bx[2] == 0, bx[5] == 16, bx[0] == 0, bx[3] == 16)[f]
                if edge or s == 'water':
                    nb = P[y + dy + 1, z + dz + 1, x + dx + 1]; ok = ~full[nb]
                    if s == 'water' or see[i]: ok &= nb != i
                    y, z, x = y[ok], z[ok], x[ok]
                if s == 'water' and f != 1: continue
                add(y, z, x, f, bx, tt if f < 2 else ts, whole, own)
    bake.own = np.zeros((0, 3), np.int32)
    if not pos: return np.zeros((0, 3), np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 4), np.uint8)
    bake.own = np.concatenate(own_).astype(np.int32)                                              # whose each face is
    p, t, c = np.concatenate(pos).reshape(-1, 3), np.concatenate(uv).reshape(-1, 2), np.concatenate(col).reshape(-1, 3); return p, t, np.concatenate([np.clip(c * 255, 0, 255).astype(np.uint8), np.full((len(c), 1), 255, np.uint8)], 1)


FILL = 'minecraft:barrier'                                                                        # stands where a block hides what is behind it and is never seen itself (Place.Look: whole, without a face)
def trimmed(o, own, seen, spread=1):
    """Of that set only what the film's eye ever sees. -> the set, where its corner was."""
    from scipy import ndimage
    has = np.zeros(o.at.shape, bool); has[own[:, 1], own[:, 2], own[:, 0]] = True; v = np.zeros(o.at.shape, bool); q = own[seen]; v[q[:, 1], q[:, 2], q[:, 0]] = True
    c = ndimage.convolve(v.astype(np.int16), np.ones((3, 3, 3), np.int16), mode='constant'); v |= has & (c >= 5)                                                     # (what is seen all about it was only missed between two looks)
    if spread: v = ndimage.binary_dilation(v, np.ones((3, 3, 3), bool), iterations=spread) & has
    full = np.array([bool(n) and shape(n) is None and not clear(n) for n in o.pal]); lit = np.array([bool(n) and lamp(n) > 0 for n in o.pal]); near = ndimage.binary_dilation(v, np.ones((3, 3, 3), bool)); fill = near & ~v & full[o.at]; lamps = lit[o.at] & ~v & ndimage.binary_dilation(v, np.ones((3, 3, 3), bool), iterations=6)
    a = np.where(v | lamps, o.at, 0); a[fill & ~lamps] = o.s(FILL); w = np.argwhere(a > 0); lo, hi = w.min(0), w.max(0) + 1; n = Set(hi[2] - lo[2], hi[0] - lo[0], hi[1] - lo[1]); n.pal, n.idx = list(o.pal), dict(o.idx); n.at = a[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]].copy(); return n, (int(lo[2]), int(lo[0]), int(lo[1]))


def small(o, k=2):
    """The same at a k-th of its size: for what is seen as a toy."""
    H, D, W = [(x + k - 1) // k for x in o.at.shape]; p = np.zeros((H * k, D * k, W * k), np.int32); p[:o.h, :o.d, :o.w] = o.at; full = np.array([bool(n) and shape(n) is None for n in o.pal]); c = p.reshape(H, k, D, k, W, k).transpose(0, 2, 4, 1, 3, 5).reshape(H, D, W, k ** 3); f = np.where(full[c], c, 0); best = np.zeros((H, D, W), np.int32); most = np.zeros((H, D, W), np.int32)
    for j in range(k ** 3): m = (f == f[..., j:j + 1]).sum(-1) * (f[..., j] > 0); b = m > most; best[b] = f[..., j][b]; most[b] = m[b]
    n = Set(W, H, D); n.pal, n.idx = list(o.pal), dict(o.idx); n.at = np.where((c > 0).sum(-1) >= k ** 3 // 2, best, 0); return n
