"""dress.py (r114, the user: "チープすぎるんよ もっと美しく"): the last hand on every house of the ten countries before it is written down. What was one stone all over goes from light to dark as grandkit's castles do - at the foot, under the eaves, in
slow clouds; the plaster and the roofs too; and about its foot things grow and stand: bushes, flowers, pots, barrels, never before a door."""
import grandkit as K
from grandkit import AIR, DIRS, S, STAIRS, stem

W3 = 'calcite calcite smooth_quartz white_concrete polished_diorite'; SLATE = 'cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles'; TEAL = 'warped_planks warped_planks dark_prismarine'
# role: (what is repainted, its stones light to dark, options)
BASE = 'cobblestone stone_bricks mossy_cobblestone stone andesite polished_andesite mossy_stone_bricks'
PAINT = {
    'folk': dict(base=(BASE, 'smooth_stone polished_andesite stone_bricks stone cobblestone mossy_cobblestone', dict(foot=5, base=.25, cloud=.7, scale=3)), plaster=('white_terracotta', W3, dict(foot=0, base=.15, cloud=.5, eave=.5)),
                 roof=('deepslate_tiles deepslate_bricks', SLATE, dict(foot=0, base=.42, cloud=.8, scale=4)), wood=('spruce_planks', 'spruce_planks spruce_planks dark_oak_planks', dict(foot=0, base=.2, cloud=.6))),
    'folk_wa': dict(base=(BASE, 'smooth_stone polished_andesite andesite stone cobblestone mossy_cobblestone', dict(foot=4, base=.25, cloud=.8, scale=3)), plaster=('white_concrete white_terracotta', W3, dict(foot=0, base=.15, cloud=.5, eave=.5)),
                    roof=('deepslate_tiles deepslate_bricks', SLATE, dict(foot=0, base=.3, cloud=.8, scale=4))),
    'folk_kara': dict(base=(BASE, 'polished_andesite stone_bricks stone_bricks stone cobblestone', dict(foot=4, base=.2, cloud=.7, scale=3)), plaster=('polished_diorite diorite', 'smooth_quartz polished_diorite polished_diorite smooth_stone', dict(foot=3, base=.2, cloud=.6)),
                      roof=('bamboo_mosaic', 'bamboo_mosaic bamboo_mosaic bamboo_planks', dict(foot=0, base=.25, cloud=.7, scale=4))),
    'folk_sand': dict(base=('sandstone smooth_sandstone cut_sandstone', 'smooth_sandstone smooth_sandstone cut_sandstone sandstone', dict(foot=5, base=.15, cloud=.7, scale=3.5)), dome=('prismarine_bricks dark_prismarine prismarine', 'prismarine_bricks prismarine_bricks prismarine dark_prismarine', dict(foot=0, base=.25, cloud=.7, scale=3))),
    'folk_terra': dict(base=('packed_mud mud_bricks terracotta', 'jungle_planks polished_granite terracotta packed_mud mud_bricks', dict(foot=6, base=.25, cloud=.6, scale=4)), plaster=('orange_terracotta', 'smooth_red_sandstone orange_terracotta orange_terracotta terracotta', dict(foot=5, base=.25, cloud=.6, scale=4))),
    'folk_snow': dict(base=(BASE, 'smooth_stone polished_andesite stone_bricks stone cobblestone', dict(foot=4, base=.25, cloud=.7, scale=3)), roof=('polished_diorite diorite', 'smooth_quartz polished_diorite polished_diorite', dict(foot=0, base=.35, cloud=.8, scale=4)),
                      wood=('spruce_planks', 'spruce_planks spruce_planks dark_oak_planks', dict(foot=3, base=.2, cloud=.6))),
    'folk_jungle': dict(base=(BASE, 'polished_andesite stone_bricks mossy_stone_bricks tuff_bricks mossy_cobblestone', dict(foot=4, base=.3, cloud=.9, scale=3)), roof=('mangrove_planks', 'mangrove_planks mangrove_planks crimson_planks', dict(foot=0, base=.3, cloud=.6, scale=4))),
    'dark': dict(base=('cobbled_deepslate deepslate_bricks tuff polished_deepslate', 'tuff_bricks cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles', dict(foot=5, base=.25, cloud=.8, scale=3)),
                 roof=('deepslate_tiles polished_blackstone_bricks', 'polished_deepslate deepslate_bricks deepslate_tiles polished_blackstone_bricks', dict(foot=0, base=.5, cloud=.8, scale=4))),
    'dark_ash': dict(base=('blackstone polished_blackstone_bricks cracked_polished_blackstone_bricks cobbled_deepslate deepslate_bricks tuff', 'smooth_basalt cobbled_deepslate blackstone polished_blackstone_bricks', dict(foot=5, base=.35, cloud=.8, scale=3)),
                     roof=('red_nether_bricks', 'red_nether_bricks red_nether_bricks nether_bricks', dict(foot=0, base=.35, cloud=.8, scale=4))),
    'dark_ice': dict(base=('deepslate_bricks cracked_deepslate_bricks cobbled_deepslate deepslate_tiles tuff', 'tuff_bricks cobbled_deepslate polished_deepslate deepslate_bricks deepslate_tiles', dict(foot=5, base=.25, cloud=.8, scale=3)),
                     roof=('dark_prismarine prismarine_bricks', 'prismarine_bricks dark_prismarine dark_prismarine', dict(foot=0, base=.4, cloud=.8, scale=4)), ice=('packed_ice blue_ice', 'snow_block packed_ice packed_ice blue_ice', dict(foot=0, base=.35, cloud=.9, scale=3))),
}
CIVIC = ('tower', 'gate', 'tavern', 'barracks')                         # under the castle's own roof, in the West
lv = lambda n: S(n, distance='1', persistent='true', waterlogged='false')
GROW = {'folk': ((lv('oak_leaves'), 3), (lv('flowering_azalea_leaves'), 2), ('poppy', 2), ('cornflower', 2), ('oxeye_daisy', 2), ('short_grass', 3), ('barrel[facing=up,open=false]', 1)), 'folk_wa': ((lv('azalea_leaves'), 3), ('fern', 3), ('pink_petals[facing=north,flower_amount=3]', 3), ('moss_carpet', 2), ('andesite_wall', 1)),
        'folk_kara': ((lv('flowering_azalea_leaves'), 2), ('bamboo[age=1,leaves=large,stage=0]', 3), ('peony', 0), ('red_tulip', 2), ('short_grass', 2)), 'folk_sand': (('dead_bush', 2), ('decorated_pot[cracked=false,facing=north,waterlogged=false]', 2), ('orange_tulip', 1)),
        'folk_terra': (('dead_bush', 3), ('decorated_pot[cracked=false,facing=north,waterlogged=false]', 2), ('hay_block[axis=y]', 1)), 'folk_snow': ((lv('spruce_leaves'), 4), ('snow[layers=2]', 5), ('sweet_berry_bush[age=1]', 0), ('barrel[facing=up,open=false]', 1)),
        'folk_jungle': (('fern', 4), (lv('jungle_leaves'), 3), ('moss_carpet', 3), ('flowering_azalea', 1)), 'dark': (('dead_bush', 0), ('cobbled_deepslate_wall', 1), ('fern', 3), (lv('dark_oak_leaves'), 3)), 'dark_ash': (('blackstone_wall', 1), ('polished_blackstone_brick_wall', 1)), 'dark_ice': (('snow[layers=2]', 5), (lv('spruce_leaves'), 2), ('snow[layers=4]', 2))}
SOIL = {'folk_sand': 'sand', 'folk_terra': 'coarse_dirt', 'folk_wa': 'moss_block', 'dark_ash': 'blackstone', 'dark': 'podzol[snowy=false]', 'folk_kara': 'grass_block[snowy=false]'}


def dress(p):
    g, d = p.g, p.dir; spec = PAINT.get(d)
    if not spec or p.n in ('field', 'keep'): return
    spec = dict(spec)
    if d == 'folk' and p.n in CIVIC: spec['roof'] = (spec['roof'][0], TEAL, dict(foot=0, base=.5, cloud=.9, scale=4))
    # stand-ins for what is to be repainted
    names = {}
    for role, (what, pal, opt) in spec.items():
        for n in what.split():
            names[n] = '#' + role
            if n in STAIRS: names[stem(n) + '_stairs'] = '#%s|st' % role
            if n in K.SLABS: names[stem(n) + '_slab'] = '#%s|sb' % role
    c = K.Castle(p.n, dict(p.P, dir=d), sum(map(ord, p.n + d)), **{r: (v[1], v[2]) for r, v in spec.items()}); c.g.c, c.g.be = g.c, g.be; hold = {}
    for k, s in list(g.c.items()):
        n, _, pr = s.replace('minecraft:', '', 1).partition('['); t = names.get(n)
        if not t: continue
        if t.endswith('|st'):
            q = dict(v.split('=') for v in pr[:-1].split(',')); g.c[k] = '%s|%s|%s' % (t, q['facing'], q['half'])
        elif t.endswith('|sb'): g.c[k] = '%s|%s' % (t, dict(v.split('=') for v in pr[:-1].split(','))['type'])
        else: g.c[k] = t
    c.floors = {(x, z): 0 for (x, y, z) in g.c}; c.paint(); c.turn_corners()
    if p.n in ('square', 'gate', 'corner', 'mine', 'tower', 'bastion') and d != 'folk_jungle' and p.n != 'tower': return
    # what grows and stands about its foot
    foot = {(x, z) for (x, y, z), s in g.c.items() if y == 0 and s != AIR}; R = g.rng; way = set()
    for (x, y, z), s in g.c.items():
        if y <= 2 and ('_door[' in s or s == AIR and (x, z) in foot and any((x + a, z + b) not in foot for a, b in DIRS.values())):
            way |= {(x + a, z + b) for a in range(-2, 3) for b in range(-2, 3)}
    zs = max(z for x, z in foot); mid = [x for x, z in foot if z == zs]; grow = [q for q, n in GROW[d] for _ in range(n)]
    for x, z in sorted(foot):
        for a, b in DIRS.values():
            q = (x + a, z + b)
            if q in foot or q in way or z + b > zs or R.random() > .42 or g.get(q[0], 1, q[1]) or g.get(x, 1, z) in (None, AIR): continue
            if any(g.get(q[0], h, q[1]) for h in (2,)): continue
            g.set(q[0], 0, q[1], SOIL.get(d, 'grass_block[snowy=false]')); s = R.choice(grow); g.set(q[0], 1, q[1], s, {'id': 'minecraft:barrel'} if s.startswith('barrel') else {'id': 'minecraft:decorated_pot'} if s.startswith('decorated_pot') else None)
