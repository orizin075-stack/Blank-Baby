"""dyes.py (r114, the user: "建物はもっと細かく作りこんで色彩豊かにすべきところは豊かにしてほしいな 美しく"): no two houses of a street in the same colours. A plan is drawn once, in the first colour of each of its parts; as it is built (realm/Dyes.java)
each house takes others for its plaster, its roof, its shutters, its timber, its cloth and its flowers. growth/<country>/dyes.json: for which plans, and by groups what goes for what. A part keeps its shape: stairs for stairs,
and where a stone has none of its own the ones they are laid with stay."""
import json, os
from grandkit import STAIRS, SLABS, WALLS, stem, ODD  # noqa: F401

HOUSES = ['shop_1', 'shop_2', 'shop_3', 'shop_4', 'shop_5', 'hall_1', 'hall_3', 'hall_4', 'hall_5', 'cot_1', 'cot_2', 'cot_3', 'home_1', 'home_2', 'home_3', 'tavern', 'store', 'forge', 'barracks', 'garden_4', 'garden_5', 'garden_6']
WOODS = 'oak spruce birch jungle acacia dark_oak mangrove cherry crimson warped'.split()
CLOTH = 'white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black'.split()


def fam(a, b):
    """Stone or boards a for b, with all that is made of them."""
    m = {a: b}
    for have, tail in ((STAIRS, '_stairs'), (SLABS, '_slab'), (WALLS, '_wall')):
        if a in have and b in have: m[stem(a) + tail] = stem(b) + tail
    return m


def wood(a, b, log=True, trap=True):
    """One tree's timber for another's: posts, boards, stairs, fences, doors."""
    end = 'stem' if b in ('crimson', 'warped') else 'log'; full = 'hyphae' if b in ('crimson', 'warped') else 'wood'
    m = {a + t: b + t for t in ('_planks', '_stairs', '_slab', '_fence', '_fence_gate', '_door')}
    if trap: m[a + '_trapdoor'] = b + '_trapdoor'
    if log: m |= {a + '_log': b + '_' + end, 'stripped_%s_log' % a: 'stripped_%s_%s' % (b, end), a + '_wood': b + '_' + full}
    return m


def many(*ps):
    m = {}
    for a, b in ps: m |= fam(a, b)
    return m


def cloth(a, *bs):
    """Wool, carpet, banners and beds."""
    return [{a + t: b + t for t in ('_wool', '_carpet', '_wall_banner', '_banner')} for b in bs]


def shutters(a, *bs): return [{a + '_trapdoor': b + '_trapdoor'} for b in bs]


def pots(a, *bs): return [{a: b, 'potted_' + a: 'potted_' + b} for b in bs]


def glass(a, *bs): return [{a + t: b + t for t in ('_stained_glass_pane', '_stained_glass')} for b in bs]


N = {}
panel = lambda s, c: fam('white_concrete', s) | {'white_wall_banner': c + '_wall_banner'}                 # (the braces of a timber front are cloth in the colour of its plaster)
LOGS = lambda b: {'stripped_spruce_log': 'stripped_' + b}                                   # (the laid logs of a painted house; its corners stay as they grew)
DYES = {
    # the Alsace of the half-timbered towns: sky blue, golden yellow, ochre, rose; red tiles, slate, green glaze
    'folk': [[N, fam('white_concrete', 'smooth_sandstone'), panel('yellow_terracotta', 'yellow'), panel('cherry_planks', 'pink'), panel('light_blue_terracotta', 'light_gray'), panel('pink_terracotta', 'red')],
             [N, N, many(('bricks', 'deepslate_tiles'), ('mangrove_planks', 'polished_deepslate')), many(('bricks', 'dark_prismarine'), ('mangrove_planks', 'warped_planks')), many(('bricks', 'polished_granite'), ('mangrove_planks', 'bricks'))],
             [N, *shutters('spruce', 'warped', 'crimson', 'birch', 'mangrove', 'jungle')],
             [N, *cloth('green', 'red', 'blue', 'yellow', 'cyan', 'orange', 'magenta')],
             [N, N, wood('dark_oak', 'spruce'), wood('dark_oak', 'mangrove')],
             [N, *pots('red_tulip', 'allium', 'orange_tulip', 'pink_tulip', 'cornflower', 'white_tulip')]],
    # white plaster, the ochre of Juraku clay, benigara red; grey tiles, green copper, the red tiles of the San'in coast; dyed curtains
    'folk_wa': [[N, N, fam('white_concrete', 'smooth_sandstone'), fam('white_concrete', 'red_terracotta'), fam('white_concrete', 'yellow_terracotta')],
                [N, N, many(('deepslate_tiles', 'waxed_oxidized_cut_copper'), ('polished_deepslate', 'dark_prismarine')), many(('deepslate_tiles', 'bricks'), ('polished_deepslate', 'granite'))],
                [N, *cloth('blue', 'red', 'purple', 'green', 'orange', 'cyan')],
                [N, N, wood('dark_oak', 'mangrove'), wood('dark_oak', 'spruce')]],
    'folk_kara': [[N, N, fam('white_concrete', 'light_gray_terracotta'), fam('white_concrete', 'smooth_sandstone'), fam('white_concrete', 'red_terracotta')],
                  [N, many(('deepslate_tiles', 'dark_prismarine'), ('polished_deepslate', 'warped_planks')), many(('deepslate_tiles', 'prismarine_bricks'), ('polished_deepslate', 'dark_prismarine'))],
                  [N, *cloth('red', 'yellow', 'magenta', 'light_blue')],
                  [N, N, N, wood('mangrove', 'dark_oak', trap=False)]],
    'folk_sand': [[N, fam('smooth_sandstone', 'white_terracotta') | {'cut_sandstone': 'smooth_sandstone'}, {'smooth_sandstone': 'terracotta'}, fam('smooth_sandstone', 'smooth_quartz') | {'cut_sandstone': 'smooth_quartz'}, {'smooth_sandstone': 'yellow_terracotta'}],
                  [N, {'light_blue_glazed_terracotta': 'blue_glazed_terracotta'}, {'light_blue_glazed_terracotta': 'green_glazed_terracotta'}, {'light_blue_glazed_terracotta': 'orange_glazed_terracotta'}, {'light_blue_glazed_terracotta': 'cyan_glazed_terracotta'}],
                  [N, *cloth('red', 'orange', 'cyan', 'magenta', 'lime', 'blue')], [N, *cloth('orange', 'purple', 'green', 'yellow', 'light_blue')],
                  [N, *glass('orange', 'cyan', 'red', 'lime', 'magenta')]],
    'folk_terra': [[N, {'orange_terracotta': 'terracotta'}, {'orange_terracotta': 'yellow_terracotta'}, {'orange_terracotta': 'pink_terracotta'}, {'orange_terracotta': 'red_terracotta'}, {'orange_terracotta': 'white_terracotta'}],
                   [N, *cloth('red', 'blue', 'green', 'purple')], [N, *cloth('yellow', 'cyan', 'orange', 'lime')],
                   [N, *({'orange_glazed_terracotta': c + '_glazed_terracotta'} for c in ('yellow', 'red', 'light_blue', 'lime', 'white', 'cyan'))]],
    'folk_snow': [[N, LOGS('warped_stem') | fam('spruce_planks', 'warped_planks'), LOGS('mangrove_log') | fam('spruce_planks', 'mangrove_planks'), LOGS('bamboo_block') | fam('spruce_planks', 'bamboo_planks'), LOGS('birch_log') | fam('spruce_planks', 'birch_planks'), LOGS('crimson_stem') | fam('spruce_planks', 'crimson_planks')],
                  [N, many(('dark_oak_planks', 'dark_prismarine')), many(('dark_oak_planks', 'crimson_planks')), many(('dark_oak_planks', 'deepslate_tiles')), many(('dark_oak_planks', 'mangrove_planks'))],
                  [N, *shutters('birch', 'warped', 'mangrove', 'crimson')]],
    'folk_jungle': [[N, N, many(('acacia_planks', 'dark_prismarine'), ('mangrove_planks', 'warped_planks'), ('dark_prismarine', 'mangrove_planks')), many(('acacia_planks', 'mangrove_planks'), ('mangrove_planks', 'crimson_planks')), many(('acacia_planks', 'bamboo_mosaic'), ('mangrove_planks', 'acacia_planks'))],
                    [N, *glass('lime', 'yellow', 'orange', 'light_blue', 'pink')], [N, *cloth('green', 'orange', 'red', 'purple', 'blue')], [N, N, fam('bamboo_planks', 'cherry_planks'), fam('bamboo_planks', 'birch_planks')]],
    'dark': [[N, N, {'tuff_bricks': 'purple_terracotta'}, {'tuff_bricks': 'gray_terracotta'}, {'tuff_bricks': 'red_terracotta'}, {'tuff_bricks': 'cyan_terracotta'}],
             [N, many(('deepslate_tiles', 'crimson_planks')), many(('deepslate_tiles', 'nether_bricks')), many(('deepslate_tiles', 'warped_planks'))],
             [N, *glass('purple', 'magenta', 'red', 'cyan', 'lime')]],
    'dark_ash': [[N, N, {'polished_blackstone_bricks': 'red_terracotta'}, {'polished_blackstone_bricks': 'black_terracotta'}, {'polished_blackstone_bricks': 'orange_terracotta'}],
                 [N, many(('red_nether_bricks', 'waxed_cut_copper'), ('nether_bricks', 'red_nether_bricks')), many(('red_nether_bricks', 'deepslate_tiles')), many(('red_nether_bricks', 'crimson_planks'))],
                 [N, *glass('orange', 'red', 'yellow')]],
    'dark_ice': [[N, fam('prismarine_bricks', 'purpur_block'), fam('prismarine_bricks', 'smooth_quartz'), {'prismarine_bricks': 'light_blue_concrete'}, {'prismarine_bricks': 'cyan_terracotta'}],
                 [N, many(('dark_prismarine', 'purpur_block'), ('warped_planks', 'crimson_planks')), many(('dark_prismarine', 'waxed_oxidized_cut_copper'), ('warped_planks', 'prismarine_bricks')), many(('dark_prismarine', 'prismarine_bricks'), ('warped_planks', 'dark_prismarine'))],
                 [N, *glass('light_blue', 'magenta', 'purple', 'cyan', 'pink', 'blue')]]}


def pick(c, n):
    """What the n-th house of a town takes: each group in its own step, so that neighbours differ in all of them."""
    m = {}
    for j, g in enumerate(DYES[c]): m |= g[(n * (j + 1) + j * 2 + n // len(g) * j) % len(g)]
    return m


def dye(s, m):
    """A block's state in those colours."""
    a, _, p = s.partition('['); pre, _, n = a.rpartition(':')
    return s if n not in m else (pre + ':' if pre else '') + m[n] + ('[' + p if p else '')


def save(out, c):
    f = os.path.join(out, 'growth', c, 'dyes.json'); json.dump({'for': HOUSES, 'groups': DYES[c]}, open(f, 'w'), separators=(',', ':')); return f
