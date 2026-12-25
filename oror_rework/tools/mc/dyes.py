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
# (the user, of the first of these: "なんかごっちゃになってる　微妙に統一感が無い") A town has ONE roof, and one more for every fourth or fifth house; plasters of one family with one that stands out; its timber is the same wood all over; two
# or three colours of cloth. What gives a street its colour are the plasters of the west, the domes of the Sands, the vermilion of the court: not everything at once.
DYES = {
    # the half-timbered towns of Alsace: cream, golden yellow, rose, sky blue under red tiles; now and then slate
    'folk': [[N, fam('white_concrete', 'smooth_sandstone'), panel('yellow_terracotta', 'yellow'), N, panel('cherry_planks', 'pink'), panel('light_blue_terracotta', 'light_gray')],
             [N, N, N, many(('bricks', 'deepslate_tiles'), ('mangrove_planks', 'polished_deepslate'))],
             [N, *shutters('spruce', 'warped', 'mangrove')],
             [N, *cloth('green', 'red', 'blue')],
             [N, *pots('red_tulip', 'pink_tulip', 'white_tulip')]],
    # Edo: black tiles, white plaster; the clay of Juraku, the black plaster of Kawagoe's storehouses, dark boards; indigo, one persimmon
    'folk_wa': [[N, fam('white_concrete', 'smooth_sandstone'), N, {'white_concrete': 'gray_concrete', 'smooth_quartz': 'gray_concrete'}, N, fam('white_concrete', 'spruce_planks')],
                [N, N, *cloth('blue', 'brown')]],
    # the court's city: bark and shingles, white and vermilion; what differs is the wickerwork, the clay and the blinds
    'folk_heian': [[N, {'bamboo_mosaic': 'white_terracotta', 'white_concrete': 'white_terracotta'}, {'bamboo_mosaic': 'spruce_planks'}, fam('white_concrete', 'smooth_sandstone')],
                   [N, N, *cloth('purple', 'red', 'green')]],
    # Peking: grey brick, grey tiles, red posts; nothing differs from house to house but the cloth
    'folk_kara': [[N, N, *cloth('red', 'yellow')]],
    # Yazd: clay beside clay, some whitewashed; every tile blue
    'folk_sand': [[N, N, fam('smooth_sandstone', 'white_terracotta') | {'cut_sandstone': 'smooth_sandstone'}, N, fam('smooth_sandstone', 'smooth_quartz') | {'cut_sandstone': 'smooth_quartz'}],
                  [N, {'light_blue_glazed_terracotta': 'blue_glazed_terracotta'}, {'light_blue_glazed_terracotta': 'cyan_glazed_terracotta'}],
                  [N, *cloth('red', 'orange')], [N, *cloth('orange', 'light_blue')],
                  [N, *glass('orange', 'light_blue')]],
    # the pueblos: earth in its three shades, one house in white; turquoise at the doors
    'folk_terra': [[N, N, {'orange_terracotta': 'terracotta'}, N, {'orange_terracotta': 'red_terracotta'}, {'orange_terracotta': 'white_terracotta'}],
                   [N, *cloth('red', 'orange')], [N, *cloth('yellow', 'white')],
                   [N, {'orange_glazed_terracotta': 'light_blue_glazed_terracotta'}]],
    # Suzdal: dark logs with white lace; some painted green or red; roofs of dark boards, some of green tin
    'folk_snow': [[N, N, LOGS('warped_stem') | fam('spruce_planks', 'warped_planks'), N, LOGS('mangrove_log') | fam('spruce_planks', 'mangrove_planks')],
                  [N, N, many(('dark_oak_planks', 'dark_prismarine'))],
                  [N, *shutters('birch', 'warped')]],
    # Lan Na: tiles of burnt orange edged in green; thatch on the small ones
    'folk_jungle': [[N, *glass('lime', 'yellow')], [N, *cloth('green', 'orange')], [N, N, fam('bamboo_planks', 'birch_planks')]],
    'dark': [[N, N, {'tuff_bricks': 'gray_terracotta'}, {'tuff_bricks': 'purple_terracotta'}],
             [N, N, N, many(('deepslate_tiles', 'nether_bricks'))],
             [N, *glass('purple', 'magenta')]],
    'dark_ash': [[N, N, N, {'polished_blackstone_bricks': 'red_terracotta'}],
                 [N, N, N, many(('red_nether_bricks', 'deepslate_tiles'))],
                 [N, *glass('orange', 'red')]],
    'dark_ice': [[N, N, {'prismarine_bricks': 'light_blue_concrete'}, fam('prismarine_bricks', 'smooth_quartz')],
                 [N, N, N, many(('dark_prismarine', 'prismarine_bricks'), ('warped_planks', 'dark_prismarine'))],
                 [N, *glass('light_blue', 'cyan')]]}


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
