"""interiors.py (r114, the user: "建物の内装ってどういう感じなん 結構凝っていてほしい 構造も", "建築って内装も重要だからね 内容が悪いとがっかりするから"): what is inside the houses.

Till now a floor was one bare hall with a chest, a table and four beds against its walls. This goes through a finished building storey by storey:
1. its rooms are found (where one walks under a roof between walls), what has to stay free in them: doors, the feet of stairs, the way to every bed and chest;
2. a floor too wide for one room is parted, with the country's own walls (timber and plaster, paper screens, lattice, logs) and a doorway, where neither a window nor a stair is in the way;
3. the structure is shown: posts at the walls, beams from post to post under the ceiling, ties and a hanging post where one looks up into the roof;
4. each room has a use, after the house's (a kitchen, a parlour, a study, a smithy, a schoolroom, a chapel ...), and is given groups of furniture that belong to it, each with its back to a wall or in the middle of the floor, in the country's manner:
   a hearth and chairs in the west, a sunken hearth, a picture alcove and cushions in the isles, a heated brick bench under lattice, divans and rugs in the desert, a white stove in the north.
Nothing is put where it would cut off a door, a stair, a bed or a chest (each group is tried and walked round before it stays), and in the end the whole house is walked once more. Beds and chests stay where they are.

run: interiors.py <structure dir with the bare plans> <structure dir to write> [country[:plan,plan]...]"""
import heapq, json, math, os, random, re, sys
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import structgen as SG  # noqa: E402
from housekit import Home, name  # noqa: E402  (it opens the way to the capital's tools)
from growthgen import AIR, DIRS, OPP, connect  # noqa: E402
import furniture as FU  # noqa: E402
import manners  # noqa: E402
import pits  # noqa: E402
import mend  # noqa: E402
import housekit  # noqa: E402


def is_open(s):
    """housekit's, and what else hangs on a wall or lies on the floor without being in the way."""
    return housekit.is_open(s) or s is not None and s.split('[')[0].endswith('_button')

CW = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}

# ------------------------------------------------------------------------------------------------ the countries' things
W = dict(plank='oak_planks', p2='birch_planks', log='dark_oak_log', cask='stripped_oak_log', slab='oak_slab', st='oak_stairs', fence='oak_fence', trap='oak_trapdoor', floor=(), bk='bricks', bkst='brick_stairs', bksl='brick_slab', so='smooth_stone', wl='stone_brick_wall', flame='campfire',
         c1='red', c2='white', cand='', lamp='lantern', f1='potted_poppy', f2='potted_azure_bluet', f3='potted_fern', glass='glass_pane', tile=('smooth_stone', 'andesite'), seat='chair', screen=('dark_oak_log', 'white_concrete', 'oak_planks'), door='oak_door', hearth='hearth', good='hay_block[axis=x]')
STYLE = {
    'folk': W,
    'folk_wa': dict(W, floor=('tatami', 'bamboo_planks', 'bamboo_mosaic'), plank='spruce_planks', p2='bamboo_planks', log='dark_oak_log', cask='stripped_dark_oak_log', slab='dark_oak_slab', st='dark_oak_stairs', fence='dark_oak_fence', trap='spruce_trapdoor', bk='polished_andesite', bkst='polished_andesite_stairs', bksl='polished_andesite_slab', so='polished_andesite', wl='andesite_wall',
                    c1='blue', c2='white', f1='potted_bamboo', f2='potted_azure_bluet', f3='potted_cherry_sapling', glass='white_stained_glass_pane', tile=('smooth_stone', 'polished_andesite'), seat='floor', screen=('dark_oak_log', 'white_stained_glass_pane', 'spruce_planks'), door='spruce_door', hearth='irori', good='dried_kelp_block'),
    'folk_heian': dict(W, plank='oak_planks', p2='birch_planks', log='stripped_spruce_log', cask='stripped_dark_oak_log', slab='dark_oak_slab', st='dark_oak_stairs', fence='dark_oak_fence', trap='dark_oak_trapdoor', bk='smooth_stone', bkst='stone_brick_stairs', bksl='smooth_stone_slab', so='smooth_stone', wl='stone_brick_wall', c1='purple', c2='white',
                       f1='potted_bamboo', f2='potted_lily_of_the_valley', f3='potted_cherry_sapling', glass='white_stained_glass_pane', tile=('birch_planks', 'oak_planks'), seat='floor', screen=('stripped_spruce_log', 'white_stained_glass_pane', 'birch_planks'), door='birch_door', hearth='hibachi', good='dried_kelp_block'),
    'folk_kara': dict(W, plank='mangrove_planks', p2='dark_oak_planks', log='stripped_mangrove_log', cask='stripped_dark_oak_log', slab='mangrove_slab', st='mangrove_stairs', fence='mangrove_fence', trap='mangrove_trapdoor', bk='stone_bricks', bkst='stone_brick_stairs', bksl='stone_brick_slab', so='polished_andesite', c1='red', c2='yellow',
                      f1='potted_bamboo', f2='potted_red_tulip', f3='potted_azalea_bush', glass='yellow_stained_glass_pane', tile=('polished_andesite', 'stone_bricks'), seat='chair', screen=('stripped_mangrove_log', 'mangrove_fence', 'mangrove_planks'), door='mangrove_door', hearth='kang', good='dried_kelp_block'),
    'folk_sand': dict(W, plank='jungle_planks', p2='acacia_planks', log='stripped_jungle_log', cask='stripped_jungle_log', slab='jungle_slab', st='jungle_stairs', fence='jungle_fence', trap='jungle_trapdoor', bk='cut_sandstone', bkst='smooth_sandstone_stairs', bksl='cut_sandstone_slab', so='smooth_sandstone', wl='sandstone_wall', c1='orange',
                      c2='red', f1='potted_cactus', f2='potted_orange_tulip', f3='potted_dead_bush', glass='orange_stained_glass_pane', tile=('smooth_sandstone', 'light_blue_glazed_terracotta'), seat='floor', screen=('chiseled_sandstone', 'smooth_sandstone', 'cut_sandstone'), door='jungle_door', hearth='brazier', good='orange_wool'),
    'folk_terra': dict(W, plank='acacia_planks', p2='mud_bricks', log='stripped_acacia_log', cask='stripped_acacia_log', slab='acacia_slab', st='acacia_stairs', fence='acacia_fence', trap='acacia_trapdoor', bk='mud_bricks', bkst='mud_brick_stairs', bksl='mud_brick_slab', so='cut_red_sandstone', wl='mud_brick_wall', c1='yellow', c2='brown',
                       f1='potted_cactus', f2='potted_orange_tulip', f3='potted_dead_bush', glass='yellow_stained_glass_pane', tile=('packed_mud', 'mud_bricks'), seat='floor', screen=('stripped_acacia_log', 'packed_mud', 'mud_bricks'), door='acacia_door', hearth='kiva', good='terracotta'),
    'folk_snow': dict(W, plank='spruce_planks', p2='birch_planks', log='spruce_log', cask='stripped_spruce_log', slab='birch_slab', st='birch_stairs', fence='birch_fence', trap='birch_trapdoor', bk='white_terracotta', bkst='diorite_stairs', bksl='diorite_slab', so='polished_diorite', wl='brick_wall', c1='red', c2='white', f1='potted_spruce_sapling',
                      f2='potted_blue_orchid', f3='potted_fern', glass='light_blue_stained_glass_pane', tile=('polished_diorite', 'polished_andesite'), screen=('spruce_log', 'stripped_spruce_log[axis=x]', 'spruce_planks'), door='spruce_door', hearth='stove', good='honeycomb_block'),
    'folk_jungle': dict(W, plank='bamboo_planks', p2='jungle_planks', log='jungle_log', cask='stripped_jungle_log', slab='bamboo_slab', st='bamboo_stairs', fence='jungle_fence', trap='bamboo_trapdoor', bk='mossy_stone_bricks', bkst='mossy_stone_brick_stairs', bksl='mossy_stone_brick_slab', so='smooth_stone', wl='mossy_stone_brick_wall', c1='green',
                        c2='yellow', f1='potted_blue_orchid', f2='potted_fern', f3='potted_bamboo', glass='lime_stained_glass_pane', tile=('bamboo_mosaic', 'jungle_planks'), seat='floor', screen=('jungle_log', 'bamboo_mosaic', 'jungle_planks'), door='bamboo_door', hearth='brazier', good='melon'),
    'dark': dict(W, hearth='soul', floor=('edge', 'polished_deepslate', 'deepslate_tiles'), plank='dark_oak_planks', p2='deepslate_tiles', log='dark_oak_log', cask='stripped_dark_oak_log', slab='dark_oak_slab', st='dark_oak_stairs', fence='dark_oak_fence', trap='dark_oak_trapdoor', bk='deepslate_bricks', bkst='deepslate_brick_stairs', bksl='deepslate_brick_slab', so='polished_deepslate', wl='deepslate_brick_wall',
                 flame='soul_campfire', c1='purple', c2='gray', cand='purple_', lamp='soul_lantern', f1='potted_dead_bush', f2='potted_wither_rose', f3='potted_fern', glass='purple_stained_glass_pane', tile=('polished_deepslate', 'deepslate_tiles'), screen=('dark_oak_log', 'deepslate_bricks', 'polished_deepslate'), door='dark_oak_door', good='coal_block'),
    'dark_ash': dict(W, hearth='soul', plank='mangrove_planks', p2='polished_blackstone_bricks', log='mangrove_log', cask='stripped_mangrove_log', slab='mangrove_slab', st='mangrove_stairs', fence='nether_brick_fence', trap='mangrove_trapdoor', bk='red_nether_bricks', bkst='red_nether_brick_stairs', bksl='red_nether_brick_slab', so='polished_blackstone',
                     wl='polished_blackstone_brick_wall', c1='red', c2='orange', cand='red_', f1='potted_crimson_fungus', f2='potted_crimson_roots', f3='potted_dead_bush', glass='red_stained_glass_pane', tile=('polished_blackstone', 'polished_blackstone_bricks'), screen=('mangrove_log', 'polished_blackstone_bricks', 'red_nether_bricks'),
                     door='mangrove_door', good='coal_block'),
    'dark_ice': dict(W, hearth='soul', floor=('edge', 'polished_diorite', 'polished_andesite'), plank='spruce_planks', p2='deepslate_tiles', log='stripped_spruce_log', cask='stripped_spruce_log', slab='spruce_slab', st='spruce_stairs', fence='spruce_fence', trap='spruce_trapdoor', bk='polished_diorite', bkst='polished_diorite_stairs', bksl='polished_diorite_slab', so='polished_diorite', wl='diorite_wall',
                     flame='soul_campfire', c1='light_blue', c2='white', cand='light_blue_', lamp='soul_lantern', f1='potted_blue_orchid', f2='potted_white_tulip', f3='potted_fern', glass='light_blue_stained_glass_pane', tile=('polished_diorite', 'polished_andesite'), screen=('stripped_spruce_log', 'light_blue_stained_glass_pane', 'polished_diorite'),
                     door='spruce_door', good='white_wool')}
manners.restyle(STYLE)

_ST = '[facing=%s,half=%s,shape=straight,waterlogged=false]'
_TR = '[facing=%s,half=%s,open=%s,powered=false,waterlogged=false]'
_CK = '[facing={f},slot_0_occupied=true,slot_1_occupied=%s,slot_2_occupied=true,slot_3_occupied=%s,slot_4_occupied=true,slot_5_occupied=%s]'
# f: into the room, b: to the wall, l, r: along it; ax, az: the axis along the wall and across. A chair is named by where its sitter looks: u into the room, n to the wall, cl, cr to either side.
TOK = {
    'pl': '{plank}', 'p2': '{p2}', 'lg': '{log}[axis=y]', 'lx': '{log}[axis={ax}]', 'lz': '{log}[axis={az}]', 'cs': '{cask}[axis={az}]', 'sl': '{slab}[type=bottom,waterlogged=false]', 'su': '{slab}[type=top,waterlogged=false]',
    'u': '{st}' + _ST % ('{b}', 'bottom'), 'n': '{st}' + _ST % ('{f}', 'bottom'), 'cl': '{st}' + _ST % ('{r}', 'bottom'), 'cr': '{st}' + _ST % ('{l}', 'bottom'), 'us': '{st}' + _ST % ('{b}', 'top'), 'un': '{st}' + _ST % ('{f}', 'top'), 'ul': '{st}' + _ST % ('{l}', 'top'), 'ur': '{st}' + _ST % ('{r}', 'top'),
    'fe': '{fence}', 'br': '{bk}', 'bu': '{bkst}' + _ST % ('{b}', 'top'), 'bl': '{bkst}' + _ST % ('{l}', 'top'), 'bR': '{bkst}' + _ST % ('{r}', 'top'), 'bs': '{bksl}[type=bottom,waterlogged=false]', 'bt': '{bksl}[type=top,waterlogged=false]', 'fi': '{flame}[facing={f},lit=true,signal_fire=false,waterlogged=false]',
    'sm': 'smoker[facing={f},lit=false]', 'ct': 'crafting_table', 'cg': 'cartography_table', 'fl': 'fletching_table', 'sg': 'smithing_table', 'lo': 'loom[facing={f}]', 'sc': 'stonecutter[facing={f}]', 'gr': 'grindstone[face=floor,facing={f}]', 'an': 'anvil[facing={l}]', 'bh': 'barrel[facing={f},open=false]', 'ba': 'barrel[facing=up,open=false]',
    'bo': 'bookshelf', 'ck': 'chiseled_bookshelf' + _CK % ('true', 'false', 'true'), 'cK': 'chiseled_bookshelf' + _CK % ('false', 'true', 'true'), 'le': 'lectern[facing={f},has_book=false,powered=false]', 'lE': 'lectern[facing={b},has_book=false,powered=false]', 'po': 'decorated_pot[cracked=false,facing={f},waterlogged=false]',
    'f1': '{f1}', 'f2': '{f2}', 'f3': '{f3}', 'c1': '{cand}candle[candles=1,lit=true,waterlogged=false]', 'c3': '{cand}candle[candles=3,lit=true,waterlogged=false]', 'ls': '{lamp}[hanging=false,waterlogged=false]', 'lh': '{lamp}[hanging=true,waterlogged=false]', 'cn': 'chain[axis=y,waterlogged=false]',
    'k1': '{c1}_carpet', 'k2': '{c2}_carpet', 'w1': '{c1}_wool', 'w2': '{c2}_wool', 'b1': '{c1}_wall_banner[facing={f}]', 'b2': '{c2}_wall_banner[facing={f}]', 'td': '{trap}' + _TR % ('{f}', 'bottom', 'false'), 'tt': '{trap}' + _TR % ('{f}', 'top', 'false'), 'tv': '{trap}' + _TR % ('{f}', 'bottom', 'true'), 'tf': '{trap}' + _TR % ('{b}', 'bottom', 'true'),
    'tl': '{trap}' + _TR % ('{r}', 'bottom', 'true'), 'tr': '{trap}' + _TR % ('{l}', 'bottom', 'true'), 'co': 'water_cauldron[level=3]', 'ca': 'cauldron', 'tp': 'tripwire_hook[attached=false,facing={f},powered=false]', 'hy': 'hay_block[axis={ax}]', 'kb': 'dried_kelp_block', 'gd': '{good}', 'pm': 'pumpkin', 'ml': 'melon', 'cb': 'composter[level=4]',
    'bw': 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]', 'jb': 'jukebox[has_record=false]', 'nb': 'note_block[instrument=harp,note=0,powered=false]', 'ib': 'iron_bars', 'gp': '{glass}', 'er': 'end_rod[facing=up]', 'lr': 'lightning_rod[facing=up,powered=false,waterlogged=false]', 'so': '{so}', 'wl': '{wl}', 'tg': 'target[power=0]',
    'ck_': 'cake[bites=0]', 'bb': 'bamboo_block[axis=y]', 'cw': 'cobweb', 'ti': '{t0}', 'tj': '{t1}', 'gb': 'gold_block', 'ir': 'raw_iron_block', 'cl_': 'clay', 'qs': 'quartz_slab[type=top,waterlogged=false]', 'wt': 'wall_torch[facing={f}]', 'ty': 'heavy_weighted_pressure_plate[power=0]'}
WALK = {'kr', 'ky', 'ko', 'kw', 'kn', 'k1', 'k2', 'b1', 'b2', 'wt', 'tp', '_', 'cw', 'li', 'wh', 'mc', 'bn'}                    # what one walks over or through

# ------------------------------------------------------------------------------------------------ groups of furniture: layers from the floor up (;), rows from the wall out (/), a '*' goes on up to the ceiling, @-1 the floor itself
V = {
    'hearth': '@-1 _ _ _ _/so so so so; br fi fi br; br _ _ br; bu br br bu; c1 br* br* f1', 'hearth3': '@-1 _ _ _/so so so; br fi br; br _ br; bu br bu; c1 br* f1',
    'stove': '@-1 _ _ _/_ _ _/so so so; br br br/br fi br; br br br/br _ br; br br br/br bt br; k1 br* k1', 'kang': 'br br br br/br br br br; k1 k1 k1 k1/k1 sl k2 k1; c1 _ _ _/_ f1 _ _; _ b1 b2 _',
    'kitchen5': '@-1 _ _ _ _ _/ti tj ti tj ti; su sm su co su; f1 _ po tp c1; tv tv _ tv tv', 'kitchen4': '@-1 _ _ _ _/ti tj ti tj; su sm co su; po _ tp c1; tv _ _ tv', 'counter4': 'su ct su su; f1 _ ck_ po; tv tv tv tv', 'larder3': 'po gd hy; su su su; f1 po gd', 'larder4': 'kb hy po gd; su su su su; po c1 _ po; su su su su',
    'cask3': 'cs cs cs; cs cs cs; sl sl sl', 'cask4': 'cs cs cs cs; _ cs cs _', 'sacks3': 'hy gd hy; _ hy _', 'books3': 'bo ck bo; cK bo ck; bo cK bo; sl sl sl', 'books4': 'lg bo ck lg; lg cK bo lg; lg bo cK lg; sl sl sl sl', 'books2': 'bo ck; cK bo; sl sl', 'desk3': 'su su bo/_ n _; c1 f2 ck; tv tv bo', 'desk2': 'su su/n _; f1 c1; b1 _',
    'dresser2': 'us us; f1 c3; b1 _', 'dresser3': 'us pl us; f2 _ c1; _ b2 _', 'wardrobe2': 'pl pl/tf tf; pl pl/tf tf; su su', 'wash2': 'co su; tp f2; _ tv', 'wash3': 'su co su; f1 tp c1; tv _ tv', 'sofa4': 'us u u us; c1 _ _ f1; _ b1 b2 _', 'sofa3': 'u u u; _ _ _; _ b1 _', 'bench3': 'us us us; _ f2 _',
    'work3': 'ct su su; _ c1 po; tv tv tv', 'work4': 'su ct su bo; po _ c1 _; tv tv _ _', 'loom3': 'lo w1 w2; _ w2 _; b1 _ b2', 'loom4': 'w1 lo su w2; w2 _ c1 w1; _ b1 b2 _', 'arms3': 'us su us; lr lr lr; tv _ tv', 'arms4': 'us us us us; lr _ _ lr; b1 tv tv b1', 'target2': 'hy; tg', 'altar3': 'so so so; c3 f1 c3; b1 b2 b1', 'altar5': 'wl so so so wl; ls c3 gb c3 ls; _ b1 b2 b1 _',
    'map3': 'su cg su; c1 _ f2; b2 _ b2', 'bar4': 'cs cs cs cs/_ _ _ _/pl su su _; cs cs cs cs/_ _ _ _/c1 po _ _; su su su su; po f1 po c1', 'bar5': 'cs cs cs cs cs/_ _ _ _ _/pl su su su _; cs cs cs cs cs/_ _ _ _ _/c1 _ po _ _; su su su su su; po f1 c1 po f2', 'plant1': 'po', 'plant2': 'us; f3', 'lampstand': 'fe; ls', 'crate2': 'gd hy; gd _', 'crate3': 'hy cs cs; _ gd _',
    'forge5': '@-1 _ _ _ _ _/so so so so so; br fi fi br co; br _ _ br tp; bu br br bu _; _ br* br* _ _', 'smith4': 'sg an gr su; _ _ _ ty; tv tv tv tv', 'ingots3': 'ir ir gd; su su su; ir _ ir', 'brew4': 'su su su co; bw f2 bw tp; su su su _; po f1 po _', 'herbs3': 'cb su su; _ f1 f2; su su su; f3 po f1', 'mason3': 'sc so so; _ bs _; tv tv _',
    'tokonoma': 'lg su lg; lg f3 lg; lg b1 lg; lx lx lx', 'tansu2': 'ck cK; us us; f1 c1', 'divan4': 'w1 u u w1; f2 _ _ c1; _ b1 b2 _', 'divan3': 'u u u; b2 _ b2', 'jars3': 'po po po; su su su; po f1 po', 'cushion3': 'k1 k2 k1; b2 b1 b2', 'mirror2': 'su su; c1 f2; mi mi', 'music2': 'nb jb; f1 _', 'tub3': '@-1 ti ti ti/ti ti ti; qs co co/_ _ _; c1 tp _; tv _ tv',
    'lattice2': 'fe fe; fe fe; su su', 'weapons_table': 'su su; lr c1', 'bunkshelf2': 'us us; c1 po', 'teller3': 'pl su pl/_ n _; ib ib ib; ib ib ib'}
C = {'dine3': 'u u u/su su su/n n n; _ _ _/c1 f1 c1/_ _ _', 'dine2': 'u u/su su/n n; _ _/c1 po/_ _', 'dine5': 'u u u u u/su su su su su/n n n n n; _ _ _ _ _/c1 po f1 _ c3/_ _ _ _ _', 'dine1': 'cr su cl; _ c1 _', 'low3': 'k1 k2 k1/k2 sl k2/k1 k2 k1; _ _ _/_ f2 _/_ _ _', 'low4': 'k1 k1 k1 k1/k2 sl sl k2/k1 k1 k1 k1; _ _ _ _/_ c1 f1 _/_ _ _ _',
     'rug4': 'k1 k1 k1 k1/k1 k2 k2 k1/k1 k1 k1 k1', 'rug5': 'k1 k1 k1 k1 k1/k1 k2 k2 k2 k1/k1 k2 k1 k2 k1/k1 k2 k2 k2 k1/k1 k1 k1 k1 k1', 'rug3': 'k1 k2 k1/k1 k2 k1/k1 k2 k1', 'island3': 'su ct su; po _ c1', 'counter5': 'pl su su su _; c1 ck_ _ po _', 'counterlong': 'pl su su pl su su pl _; c1 po _ _ f1 _ po _', 'desks3': 'su su su/n n n; c1 _ f2/_ _ _',
     'irori': '@-1 lz lx lz/lz fi lz/lz lx lz; k1 _ k1/_ ca _/k1 _ k1; _ _ _/_ cn* _/_ _ _', 'hibachi': 'k2 k1 k2/k1 bs k1/k2 k1 k2; _ _ _/_ c3 _/_ _ _', 'brazier': 'k1 k2 k1/k2 so k2/k1 k2 k1; _ _ _/_ fi _/_ _ _', 'pews3': 'n n n', 'crates4': 'hy gd/cs cs; gd _/_ _', 'anvil1': 'an', 'table1': 'su; c1', 'globe': 'fe; ls', 'warmap': 'su cg cg su/su cg cg su; c1 _ _ po/_ _ _ c1',
     'pillow2': 'k1 k2/k2 k1', 'tubs': 'co'}


def parse(s):
    """[(u, v, h, token, goes on up)], how broad, how deep"""
    out = []; h = 0; wide = deep = 1
    for layer in s.split(';'):
        layer = layer.strip()
        if layer.startswith('@-1'): rows, hh = layer[3:].strip(), -1
        else: rows, hh = layer, h; h += 1
        for v, row in enumerate(rows.split('/')):
            t = row.split(); wide = max(wide, len(t)); deep = max(deep, v + 1) if hh >= 0 else deep
            for u, q in enumerate(t):
                if q != '_': out.append((u, v, hh, q.rstrip('*'), q.endswith('*')))
    return out, wide, deep


V.update(FU.WALLS); C.update(FU.MIDDLE); TOK.update(FU.MORE_TOK)
PARSED = {}
for _k, _s in {**V, **C}.items():
    _p, _w, _d = parse(_s); _at = {(u, v, h) for u, v, h, t, up in _p}
    PARSED[_k] = ([(u, v, h, 'su' if t == 'sl' and (u, v, h + 1) in _at else t, up) for u, v, h, t, up in _p], _w, _d)         # (what stands on a shelf stands on its upper face)
    for u, v, h, t, up in _p: assert t in TOK or t in ('~', '^', "'"), (_k, t)
UP = {n: [parse(s) for s in FU.UPPER.get(n, FU.UPPER[''])] for n in STYLE}

# ------------------------------------------------------------------------------------------------ what a room is for: first (each once, in this order), in the middle, then to fill up with; the floor; how high the share of the walls that is taken
R_ = FU.ROOMS
CASTLE = ((['kitchens', 'mess', 'armoury', 'smithy', 'chapel', 'council', 'granary', 'school'], ['store', 'guard', 'armoury', 'workshop', 'dorm', 'store', 'weave', 'bath', 'tack', 'study', 'granary', 'mess', 'herbal']), (['banquet', 'council', 'library', 'royal', 'chapel', 'solar', 'treasury', 'bath', 'school', 'banquet', 'solar'], ['living', 'library', 'bedroom', 'study', 'council', 'dorm', 'living', 'armoury', 'chapel', 'bedroom', 'weave', 'solar', 'guard', 'study', 'treasury', 'store', 'bath']))
HOUSE = {  # ground floor, floors over it, right under the roof
    'home': (['hall', 'kitchen', 'workshop', 'store', 'study'], ['bedroom', 'study', 'bedroom', 'weave', 'bath'], ['attic', 'store', 'attic']), 'cot': (['hall', 'store'], ['bedroom'], ['attic']), 'tavern': (['tap', 'kitchen', 'store', 'store'], ['bedroom', 'pass', 'bedroom', 'bedroom', 'bedroom', 'study'], ['attic', 'store']),
    'forge': (['smithy', 'store', 'workshop'], ['living', 'bedroom', 'kitchen'], ['attic', 'store']), 'barracks': (['mess', 'armoury', 'kitchen', 'guard'], ['dorm', 'armoury', 'dorm', 'study'], ['dorm', 'store']), 'store': (['store', 'store', 'guard', 'store'], ['store', 'guard'], ['store']), 'tower': (['guard', 'armoury'], ['guard', 'store', 'study'], ['guard']),
    'shop_1': (['bakery', 'store', 'kitchen'], ['living', 'bedroom', 'kitchen'], ['attic']), 'shop_2': (['weave', 'shop', 'store'], ['weave', 'bedroom', 'living'], ['attic']), 'shop_3': (['herbal', 'store', 'study'], ['study', 'bedroom', 'living'], ['attic']), 'shop_4': (['mason', 'store', 'workshop'], ['living', 'bedroom'], ['attic']), 'shop_5': (['tack', 'store', 'workshop'], ['living', 'bedroom'], ['attic']),
    'hall_1': (['school', 'library', 'study'], ['library', 'study', 'school'], ['library', 'attic']), 'hall_2': (['chapel', 'study', 'store'], ['study', 'library'], ['attic']), 'hall_3': (['bath', 'bath', 'store'], ['bath', 'living'], ['attic']), 'hall_4': (['market'], ['store'], ['store']), 'hall_5': (['granary', 'granary', 'guard'], ['granary', 'store'], ['granary']),
    'row': (['hall', 'shop', 'kitchen', 'hall', 'workshop', 'hall', 'kitchen', 'weave'], ['bedroom', 'study', 'bedroom', 'weave', 'bedroom'], ['attic', 'store', 'attic']), 'manor': (['hall', 'kitchen', 'store', 'workshop', 'tack', 'hall', 'granary', 'weave'], ['living', 'bedroom', 'study', 'bedroom', 'weave', 'bedroom', 'library'], ['attic', 'store']),
    'long_1': (['market', 'store'], ['store'], ['store']), 'long_2': (['tap', 'kitchen', 'weave', 'store', 'workshop'], ['bedroom', 'weave', 'study', 'bedroom', 'pass'], ['attic', 'store']), 'gate': (['guard', 'armoury'], ['guard', 'store'], ['guard']), 'corner': (['guard'], ['guard'], ['guard']), 'shed': (['store'], ['store'], ['store']), 'mine': (['store', 'workshop'], ['store'], ['store']),
    'castle': (['store', 'kitchens', 'armoury', 'mess', 'guard', 'store', 'smithy', 'chapel'], ['banquet', 'council', 'library', 'royal', 'solar', 'bedroom', 'study', 'armoury', 'dorm', 'chapel', 'treasury'], ['study', 'attic', 'guard', 'library'])}
WOOL = {'folk': ('red', 'blue', 'yellow', 'green'), 'folk_wa': ('blue', 'brown'), 'folk_heian': ('purple', 'red', 'green'), 'folk_kara': ('red',), 'folk_sand': ('orange', 'blue', 'red'), 'folk_terra': ('yellow', 'orange', 'red'), 'folk_snow': ('red', 'blue'), 'folk_jungle': ('green', 'lime', 'yellow'), 'dark': ('purple', 'gray'), 'dark_ash': ('red', 'orange'), 'dark_ice': ('light_blue', 'cyan')}

# ------------------------------------------------------------------------------------------------ a building
OUTSIDE = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block', 'gravel', 'dirt_path', 'sand', 'red_sand', 'rooted_dirt', 'snow_block', 'mycelium', 'suspicious_gravel'}
KIND = {}


def kind_of(s):
    """What a block is to one who walks: 1 open, 2 a low step, 4 a ladder, 8 a floor to stand on."""
    n = name(s); o = is_open(s); k = (1 if o else 0) | (4 if n == 'ladder' else 0)
    if s and ('stairs' in s and 'half=bottom' in s or 'slab' in s and 'type=bottom' in s): k |= 2
    if n == 'ladder' or not o and not (n.endswith('_wall') or n.endswith('_fence') or 'trapdoor' in n) or n and n.endswith('carpet'): k |= 8
    KIND[s] = k; return k


class Walk(Home):
    """Home's own rules of walking (housekit), made quick: a castle is walked through hundreds of times."""
    def __init__(self, g, size): self.g, self.lim, self.start = g, (-2, max(size) + 2), None

    def _k(self, x, y, z):
        if (x, y, z) in self.g.hatch: return 13
        s = self.g.get(x, y, z); return KIND[s] if s in KIND else kind_of(s)

    def _stand(self, c):
        x, y, z = c; k = self._k; a, b = k(x, y, z), k(x, y + 1, z)
        if not (a & 1 and b & 1): return bool(a & 2 and b & 1 and k(x, y + 2, z) & 1)
        return bool(a & 4 or k(x, y - 1, z) & 8)

    def reach(self, block=(), known=None, frm=()):
        """All one can walk to; or, given what is known, only what is new from these places on."""
        g = self.g; C, w, d = g.c, g.w, g.d; lo, hi = self.lim; K = KIND; memo = {}
        def k(x, y, z):
            q = (x, y, z)
            if q in memo: return memo[q]
            if q in g.hatch: memo[q] = 13; return 13
            s = C.get(q)
            if s is None and y == 0 and 0 <= x < w and 0 <= z < d: s = 'minecraft:dirt'
            v = K[s] if s in K else kind_of(s); memo[q] = v; return v
        stood = {}
        def stand(x, y, z):
            q = (x, y, z)
            if q in stood: return stood[q]
            a, b = k(x, y, z), k(x, y + 1, z)
            v = (a & 2 and b & 1 and k(x, y + 2, z) & 1) if not (a & 1 and b & 1) else (a & 4 or k(x, y - 1, z) & 8); stood[q] = v; return v
        S0 = self.start if isinstance(self.start, frozenset) else (self.start,); seen = set(S0) if known is None else set(); Q = list(S0) if known is None else [c for c in frm if c in known]; known = known or ()
        while Q:
            n = []
            for x, y, z in Q:
                for dx, dz in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                    a, b = x + dx, z + dz
                    if not (lo <= a <= hi and lo <= b <= hi): continue
                    for v in (y, y + 1, y - 1):
                        c = (a, v, b)
                        if c in seen or c in block or not stand(a, v, b) or v > y and not k(x, y + 2, z) & 1: continue
                        if c not in known: seen.add(c); n.append(c)
                        break
                for v in (y + 1, y - 1):
                    c = (x, v, z)
                    if c not in seen and c not in known and c not in block and (k(x, y, z) & 4 or k(x, v, z) & 4) and stand(x, v, z): seen.add(c); n.append(c)
            Q = n
        return seen


class Grid:
    def __init__(self, w=0, d=0): self.c, self.be, self.w, self.d, self.hatch = {}, {}, w, d, set()                      # hatch: lids over ladders, one goes up and down through them
    def get(self, x, y, z):
        s = self.c.get((x, y, z)); return 'minecraft:dirt' if s is None and y == 0 and 0 <= x < self.w and 0 <= z < self.d else s          # (where the plan says nothing at its foot the land it is set on stays)
    def set(self, x, y, z, s, be=None):
        s = s if s.startswith('minecraft:') else 'minecraft:' + s; self.c[(x, y, z)] = s
        if be: self.be[(x, y, z)] = be
        else: self.be.pop((x, y, z), None)
    def empty(self, x, y, z): return self.c.get((x, y, z)) in (None, AIR, 'minecraft:air') or 'light[' in self.c.get((x, y, z), '')


def load(path):
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'neoforge1211patch', 'tools', 'worldshot')); import nbtshot
    t = nbtshot.rd(path); g = Grid(t['size'][0], t['size'][2]); P = [q['Name'] + ('[%s]' % ','.join('%s=%s' % kv for kv in sorted(q['Properties'].items())) if q.get('Properties') else '') for q in t['palette']]
    for b in t['blocks']: g.c[tuple(b['pos'])] = P[b['state']]
    for b in t.get('be', []): g.be[tuple(b['pos'])] = b['nbt']
    for b in t['blocks']:
        if 'nbt' in b: g.be[tuple(b['pos'])] = b['nbt']
    g.hatch = {p for p, s in g.c.items() if '_trapdoor[' in s and 'half=top' in s and 'open=false' in s and 'ladder[' in g.c.get((p[0], p[1] - 1, p[2]), '')}
    return g, tuple(t['size']), t.get('door'), 'cells' in t


def save(g, size, door, path):
    c = SG.Canvas('x', *size, 1); c.b = {p: (s.replace('minecraft:', '', 1), g.be.get(p)) for p, s in g.c.items()}; c.door = None if door is None else door - 1; c.save(path, dense=True)


AIRY = re.compile('air$|light$|carpet|torch|banner|button|candle|flower_pot|potted|tulip|rose|vine|ladder|tripwire|lantern$|chain$|pressure_plate|water$|cobweb|short_grass|fern$|rail')


def prop(s, k): m = re.search(k + r'=(\w+)', s or ''); return m and m[1]


def top_face(s):
    n = name(s) or 'air'
    if AIRY.search(n) or any(q in n for q in ('pane', 'bars', '_fence', '_wall', 'door', 'rod', 'bed', 'campfire', 'cauldron', 'brewing', 'lectern', 'grindstone', 'anvil', 'cake', 'stonecutter', 'hopper', 'pot')): return False
    return prop(s, 'type') != 'bottom' if 'slab' in n else prop(s, 'half') == 'top' if 'stairs' in n else True


def held(g, p):
    """Does what is at that place stand or hang on something? (None: it needs nothing)"""
    x, y, z = p; s = g.get(*p); n = name(s); b = g.get(x, y - 1, z); centre = lambda q: top_face(q) or (name(q) or '').endswith(('_fence', '_wall', 'hopper', 'chain')) or 'trapdoor' in (name(q) or '') and prop(q, 'half') == 'top' and prop(q, 'open') == 'false'
    if n.endswith('_carpet'): return name(b) not in (None, 'air', 'cave_air')
    if n.endswith('candle'): return centre(b)
    if n in ('lantern', 'soul_lantern'):
        a = g.get(x, y + 1, z); m = name(a) or ''
        return centre(a) or 'fence' in m or 'slab' in m or 'stairs' in m if prop(s, 'hanging') == 'true' else centre(b)
    if n.endswith('pressure_plate'): return top_face(b) or 'fence' in (name(b) or '')
    if n.endswith('_wall_banner') or n in ('wall_torch', 'soul_wall_torch', 'tripwire_hook', 'ladder'):
        d = DIRS[prop(s, 'facing')]; q = g.get(x - d[0], y, z - d[1]); m = name(q) or 'air'; return not AIRY.search(m) if 'banner' in n else top_face(q) or 'stairs' in m
    if n.endswith('_banner'): return not AIRY.search(name(b) or 'air')
    if n == 'rose_bush': return name(b) in ('moss_block', 'rose_bush', 'grass_block', 'dirt')
    if n in ('cake', 'flower_pot', 'decorated_pot') or n.startswith('potted_'): return name(b) not in (None, 'air', 'cave_air')
    if n.endswith('_door') and prop(s, 'half') == 'lower': return top_face(b)
    return None


class In:
    closing = True
    clear = frozenset()
    mended = None
    def __init__(self, g, size, door, n, kind, seed=0, start=None):
        self.g, self.size, self.door, self.n, self.kind = g, size, door, n, kind; self.rng = random.Random('%s %s %d' % (n, kind, seed)); self.T = dict(STYLE[n]); self.T['t0'], self.T['t1'] = self.T['tile']; w = [q for q in WOOL.get(n, ()) if q not in ('white', self.T['c1'], self.T['c2'])]; self.T['c1'] = self.rng.choice(w) if w and self.rng.random() < .45 else self.T['c1']; self.T['wood'] = self.T['door'][:-5]; self.T['gate'] = self.T['wood'] + '_fence_gate'; self.left = {'banner': 36, 'pot': 30} if kind in ('castle', 'keep') else {'banner': 4, 'pot': 4}; self.jobs = {}; self.put_n = 0; self.log = []; self.made = []; self.marks = set(); self.throne = set(); self.crowns = set(); self.done = set(); self.skip = 0; self.clear = (); self.fires = 6 if kind in ('castle', 'keep') else 2 if kind in ('tavern', 'manor_1', 'manor_2', 'barracks', 'long_2') else 1
        b = Walk(g, size); self.b = b; self.start = start or self._start(); b.start = self.start; self.R = b.reach() if self.start else set()

    def _start(self):
        """A place before the house from which most of it can be walked to."""
        w, h, d = self.size; x0 = (self.door - 1) if self.door else w // 2; best, seen, n = None, set(), 0
        for x in sorted(range(w), key=lambda x: abs(x - x0)):
            for z in range(d - 1, max(-1, d - 9), -1):
                for y in (1, 0, 2, 3):
                    if (x, y, z) in seen or not self.b._stand((x, y, z)): continue
                    self.b.start = (x, y, z); R = self.b.reach(); seen |= R; n += 1; k = len(R) * (1 if any(self.solid(x, v, z) for v in range(y + 2, h)) or z < d - 4 else 9)       # (a place under the sky at the front goes before one within)
                    if best is None or k > best[0]: best = (k, (x, y, z))
            if n and abs(x - x0) > 6 or n > 12: break
        return best and best[1]

    # -------------------------------------------------------------------------------------------- a way up to every storey
    def storeys(self):
        """(in 179 of the 404 houses a storey could not be got to at all) Every floor of a fair size within walls and under a roof: {height: places}."""
        w, h, d = self.size; out = {}; tops = {(x, 1, z) for x in range(w) for z in range(d)} | {(x, y + 1, z) for (x, y, z), s in self.g.c.items() if not is_open(s)}
        for x, y, z in tops:
            if 1 <= y < h - 2:
                if 1:
                    if self.b._stand((x, y, z)) and self.solid(x, y - 1, z) and any(self.solid(x, v, z) for v in range(y + 2, min(h, y + 14))) and all(any(self.solid(x + dx * q, y + 1, z + dz * q) for q in range(1, 22)) for dx, dz in DIRS.values()): out.setdefault(y, set()).add((x, z))
        return out

    def open_way(self):
        """(a door behind the posts of its own porch, a garden gate a tower stood in) Every outer door is come to from before the house: the least that stands between is taken away."""
        g = self.g
        for p in sorted(p for p, s in g.c.items() if '_door[' in s and 'half=lower' in s and p[1] <= 4):
            if p in self.R: continue
            Q = [(0, p, ())]; seen = {}
            while Q:
                k, c, cut = heapq.heappop(Q)
                if c in seen: continue
                seen[c] = 1
                if c in self.R:
                    if cut and k <= 7:
                        for q in cut: g.set(*q, AIR)
                        self.made.append(p[1]); self.b.start = self.start; self.R = self.b.reach()
                    break
                if k > 7 or len(seen) > 9000: break
                x, y, z = c
                for dx, dz in DIRS.values():
                    for dy in (0, 1, -1):
                        q = (x + dx, y + dy, z + dz)
                        if q in seen or not (0 <= q[0] < self.size[0] and 0 <= q[2] < self.size[2]) or q[1] < 1: continue
                        if self.b._stand(q): heapq.heappush(Q, (k + .05, q, cut)); continue
                        if not self.solid(q[0], q[1] - 1, q[2]): continue
                        w = [(q[0], q[1] + v, q[2]) for v in (0, 1) if self.solid(q[0], q[1] + v, q[2])]; n = [name(g.get(*v)) for v in w]
                        if not w or name(g.get(q[0], q[1] - 1, q[2])).endswith(('_fence', '_wall')) or any(any(t in m for t in ('_bed', 'chest', 'barrel', 'door', 'glass', 'pane')) for m in n): continue
                        cost = sum(1 if m.endswith(('_fence', '_wall', '_log', '_wood', 'leaves', 'slab', 'stairs')) else 2.5 for m in n); heapq.heappush(Q, (k + .05 + cost, q, cut + tuple(w)))

    def doorway(self, y, comp):
        """A chamber with no way in at all, beside a place one walks to: a doorway through the wall between, one or two thick."""
        g = self.g; op = []
        for x, z in comp:
            for f, (dx, dz) in DIRS.items():
                for n in (1, 2, 3, 4):
                    out = (x + dx * (n + 1), y, z + dz * (n + 1)); W_ = [(x + dx * i, z + dz * i) for i in range(1, n + 1)]
                    if out not in self.R or (out[0], out[2]) in comp: continue
                    if any(not (self.solid(a, y, b) and self.solid(a, y + 1, b)) or any(q in (g.get(a, y + v, b) or '') for q in ('pane', 'glass', 'chest', '_bed', 'barrel') for v in (0, 1)) or not self.solid(a, y + 2, b) for a, b in W_): continue
                    k = DIRS[CW[f]]; near = sum(self.solid(x + dx + k[0] * i, y, z + dz + k[1] * i) for i in (-2, -1, 1, 2))
                    op.append((n * 2 - near + self.rng.random(), W_, f)); break
        for _s, W_, f in sorted(op, key=lambda q: q[0])[:6]:
            old = {(a, y + v, b): g.c.get((a, y + v, b)) for a, b in W_ for v in (0, 1)}; hinge = 'left'
            for i, (a, b) in enumerate(W_):
                for v, h in ((0, 'lower'), (1, 'upper')): g.set(a, y + v, b, AIR if i else '%s[facing=%s,half=%s,hinge=%s,open=false,powered=false]' % (self.T['door'], f, h, hinge))
            if self.opens([(q[0], y, q[1]) for q in W_], y, comp, .6): return True
            for p, s in old.items():
                if s is None: g.c.pop(p, None)
                else: g.c[p] = s
        return False

    def ways_up(self):
        for _ in range(9):
            F = self.storeys(); todo = []
            for y, c in sorted(F.items()):
                left = {q for q in c if (q[0], y, q[1]) not in self.R}
                while left:
                    s = left.pop(); comp = {s}; Q = [s]
                    while Q:
                        x, z = Q.pop()
                        for dx, dz in DIRS.values():
                            q = (x + dx, z + dz)
                            if q in left: left.discard(q); comp.add(q); Q.append(q)
                    if len(comp) >= 15: todo.append((y, comp))
            done = False
            for y, comp in todo:
                if self.n == 'folk_heian' and y >= max(F) and self.kind != 'gate': continue      # (the court's halls: no lofts under their roofs)
                if y < min(q[1] for q in self.R): continue
                if sum((q[0], y, q[1]) in self.R for q in comp) > .7 * len(comp): continue
                if self.stair(y, comp) or self.climb(y, comp) or self.doorway(y, comp):
                    done = True; self.made.append(y)
            if not done: return

    def opens(self, cells, y, comp, share):
        """Does what has just been built at these places lead to that floor (looked at from there on), and is nothing lost by it (looked at as a whole)."""
        near = {(x + dx, v + dy, z + dz) for x, v, z in cells for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (-1, 0, 1)}; new = self.b.reach((), self.R, near)
        if sum((c[0], y, c[1]) in new or (c[0], y, c[1]) in self.R for c in comp) <= share * len(comp): return False
        self.b.start = self.start; R = self.b.reach()
        if all(q in R or not self.b._stand(q) for q in self.R): self.R = R; return True
        return False

    def _under(self, y, comp):
        """The places one can walk to below that floor: {height: places}."""
        out = {}
        for x, z in comp:
            for a in range(y - 3, max(-1, y - 9), -1):
                if (x, a, z) in self.R:
                    out.setdefault(a, set()).add((x, z)); break
                if a < y - 3 and self.solid(x, a, z): break
        return out

    def stair(self, y, comp):
        g = self.g; op = []
        for a, low in self._under(y, comp).items():
            n = y - a
            if len(low) < 34 or not 3 <= n <= 7: continue
            for x, z in low:
                for f, (dx, dz) in DIRS.items():
                    run = [(x + dx * i, z + dz * i) for i in range(n)]; foot, foot2, top, top2 = (x - dx, z - dz), (x - 2 * dx, z - 2 * dz), (x + dx * n, z + dz * n), (x + dx * (n + 1), z + dz * (n + 1))
                    if any(c not in low for c in run) or foot not in low or foot2 not in low or top not in comp or any(c not in comp for c in run[1:]): continue
                    if any(not g.empty(c[0], v, c[1]) for i, c in enumerate(run) for v in range(a, min(y - 1, a + i + 4)) if v < y - 1 and not ((v >= y - 2) and self.solid(c[0], v, c[1]))): continue
                    if any('_door' in (g.get(c[0] + q, a, c[1] + r) or '') for c in run + [foot] for q in (-1, 0, 1) for r in (-1, 0, 1)): continue
                    if any(not is_open(g.get(c[0], v, c[1])) for c in run[1:] for v in (y, y + 1)): continue
                    if any(any(t in (g.get(c[0], v, c[1]) or '') for t in ('_bed[', 'chest[', 'barrel[')) for c in run for v in range(a, y + 1)): continue
                    l = DIRS[CW[f]]; side = [sum(self.solid(c[0] + s * l[0], a + 1, c[1] + s * l[1]) for c in run) for s in (1, -1)]; glass = sum('pane' in (g.get(c[0] + s * l[0], v, c[1] + s * l[1]) or '') or 'glass' in (g.get(c[0] + s * l[0], v, c[1] + s * l[1]) or '') for c in run for s in (1, -1) for v in range(a, y))
                    if max(side) < n - 1: continue
                    op.append((glass * 1.5 - max(side) + self.rng.random(), a, run, f, 1 if side[0] >= side[1] else -1))
        for _s, a, run, f, side in sorted(op, key=lambda q: q[0])[:14]:
            old = dict(g.c); obe = dict(g.be); n = y - a; dx, dz = DIRS[f]; l = DIRS[CW[f]]
            for i, c in enumerate(run):
                for v in range(a + i + 1, a + i + 4):
                    if v < y and not g.empty(c[0], v, c[1]): g.set(c[0], v, c[1], AIR)
                g.set(c[0], a + i, c[1], self.T['st'] + _ST % (f, 'bottom'))
                if i: g.set(c[0], a + i - 1, c[1], self.T['st'] + _ST % (OPP[f], 'top'))
            hole = {c for c in run if g.empty(c[0], y - 1, c[1])}
            for c in hole:                                                  # a rail about the opening above
                q = (c[0] - side * l[0], c[1] - side * l[1])
                if q in comp and q not in hole and is_open(g.get(q[0], y, q[1])) and self.solid(q[0], y - 1, q[1]): g.set(q[0], y, q[1], self.T['fence'])
            if self.opens([(c[0], v, c[1]) for c in run for v in range(a, y + 1)], y, comp, .7): return True
            g.c.clear(); g.c.update(old); g.be.clear(); g.be.update(obe)
        return False

    def climb(self, y, comp):
        g = self.g; op = []
        for a, low in self._under(y, comp).items():
            for x, z in low:
                if any('_door' in (g.get(x + q, a, z + r) or '') for q in (-1, 0, 1) for r in (-1, 0, 1)) or not all(g.empty(x, v, z) or v >= y - 2 for v in range(a, y)): continue
                for f, (dx, dz) in DIRS.items():
                    bk = (x - dx, z - dz)
                    if (x + dx, z + dz) not in low or any(any(t in (g.get(c[0], v, c[1]) or '') for t in ('_bed[', 'chest[', 'barrel[')) for c in ((x, z), bk) for v in range(a, y)): continue
                    free = sum(self.solid(bk[0], v, bk[1]) and not any(q in g.get(bk[0], v, bk[1]) for q in ('pane', 'glass', 'fence', '_wall')) for v in range(a, y - 1)) < y - 1 - a
                    if free and (bk not in low or not all(g.empty(bk[0], v, bk[1]) for v in range(a, y - 2))): continue
                    op.append((9 * free + sum((x + ex, z + ez) not in low for ex in (-1, 0, 1) for ez in (-1, 0, 1)) * -1 + self.rng.random(), a, x, z, f))
        for _s, a, x, z, f in sorted(op)[:24]:
            old = dict(g.c); obe = dict(g.be); dx, dz = DIRS[f]
            for v in range(a, y):
                if not self.solid(x - dx, v, z - dz): g.set(x - dx, v, z - dz, self.T['log'] + '[axis=y]')
                g.set(x, v, z, 'ladder[facing=%s,waterlogged=false]' % f)
            if self.opens([(x, v, z) for v in range(a, y + 1)], y, comp, .7): return True
            g.c.clear(); g.c.update(old); g.be.clear(); g.be.update(obe)
        return False

    # -------------------------------------------------------------------------------------------- the rooms
    def solid(self, x, y, z): return not is_open(self.g.get(x, y, z))

    def walled(self, x, y, z, dx, dz):
        """There is a wall that way, or an opening in one: a doorway, an arch, not over four wide, with a roof on its far side too (the floor in line with an open door was no room, nor were halls longer than a house: in the castles a fifth to a third of all floors, no furniture, bare walls). Not across a yard."""
        roof = lambda a, b: any(self.solid(a, v, b) for v in range(y + 1, min(self.size[1], y + 25)))
        for q in range(1, 60):
            a, b = x + dx * q, z + dz * q
            if self.solid(a, y, b): return True
            if q > 25 and not roof(a, b): return False
            if q > 1 and any(self.solid(a + dz * u, y, b + dx * u) for u in (1, 2)) and any(self.solid(a - dz * u, y, b - dx * u) for u in (1, 2)) and not self.solid(a - dx + dz, y, b - dz + dx) and not self.solid(a - dx - dz, y, b - dz - dx) and all(self.solid(a + dx * u, y, b + dz * u) or roof(a + dx * u, b + dz * u) for u in (1, 2, 3)): return True
        return False

    def rooms(self):
        g, R = self.g, self.R; w, h, d = self.size; indoor = set(); far = range(1, 26)       # (the great halls of a palace are longer than any house)
        for x, y, z in R:
            if (x, y, z) in self.clear: continue
            if self.b._low((x, y, z)) or name(g.get(x, y, z)) in ('ladder',) or '_door' in (g.get(x, y, z) or '') or any(t in (g.get(x, y - 1, z) or '') for t in ('_bed[', 'chest', 'barrel', 'hay_', 'crafting', '_table', 'bookshelf', 'smoker', 'furnace', 'loom', '_wool', 'cauldron', 'composter', 'anvil', 'cutter')): continue
            top = next((v for v in range(y + 2, min(h, y + 26)) if self.solid(x, v, z)), None)
            tent = self.n == 'dark' and self.kind == 'home_1'                   # (tents: a floor of earth, the front open)
            under = name(g.get(x, y - 1, z))
            if top is None or 'leaves' in g.get(x, top, z) or under in OUTSIDE and self.kind not in ('forge', 'castle', 'keep') and not tent and not (under == 'snow_block' and self.n == 'dark_ice'): continue
            n4 = sum(any(self.solid(x + dx * q, y + 1, z + dz * q) for q in far) for dx, dz in DIRS.values())
            if n4 < 4 - tent and not (n4 >= 2 and self.kind in ('castle', 'keep') and all(self.walled(x, y + 1, z, dx, dz) for dx, dz in DIRS.values())): continue
            indoor.add((x, y, z))
        out = []; left = set(indoor)
        while left:
            s = left.pop(); comp = {s}; Q = [s]
            while Q:
                x, y, z = Q.pop()
                for dx, dz in DIRS.values():
                    q = (x + dx, y, z + dz)
                    if q in left: left.discard(q); comp.add(q); Q.append(q)
            if len(comp) >= 7 and not (self.kind in ('castle', 'keep') and sum('stairs' in (g.get(x, y - 1, z) or '') for x, y, z in comp) > .5 * len(comp)): out.append(Room(self, comp))      # (a flight of steps is no room)
        # a porch or a yard with walls about it is no room: more than a third of its edge open to the sky's side
        for r in out:                                                       # a gallery or a veranda: more than a sixth of its edge under the open sky
            e = [(x + dx, z + dz) for x, z in r.S for dx, dz in DIRS.values() if (x + dx, z + dz) not in r.S]
            r.gallery = self.n != 'folk_heian' and self.kind not in ('forge', 'hall_4', 'long_1') and sum(not self.solid(a, r.y, b) and not self.solid(a, r.y + 1, b) and not any(self.solid(a, v, b) for v in range(r.y + 2, min(h, r.y + 24))) for a, b in e) > .17 * len(e)
        return [r for r in out if r.closed > (.36 if self.kind == 'forge' else .54)]

    def hide(self, most):
        """Hidden stores, as the forts and the capital have them (the user, early on: "ギミックや隠し宝箱なんかも"): a chest let into the floor under a carpet of another colour, a cask in a hollow of the wall behind a shut panel.
        None of them shows from the room below, the one behind or from without, and there is always one as near as the next room to look in."""
        g = self.g; self.R = self.b.reach(); A = []; B = []; Z = []; T = self.T; done = []
        full = lambda *q: self.solid(*q) and not re.search('stairs|slab|pane|glass|door|fence|_wall|trapdoor|leaves|chest|barrel|carpet|ladder|bars|table|shelf|furnace|smoker|lantern', g.get(*q) or 'air')
        for r in self.rooms():
            if r.gallery or len(r.S) < 24 or r.closed < .7: continue
            for x, z in r.S:
                y = r.y; near = [(x + dx, z + dz) for dx, dz in DIRS.values()]
                if (x, y, z) in self.marks: continue
                if y >= 1 and full(x, y - 1, z) and (y < 2 or full(x, y - 2, z)) and all(full(a, y - 1, b) for a, b in near) and g.empty(x, y + 1, z): (A if '_carpet' in (g.get(x, y, z) or '') else Z if (x, y, z) not in g.c else []).append((r, (x, y, z)))
                for f, (dx, dz) in DIRS.items():
                    b = (x - dx, z - dz); o = (b[0] - dx, b[1] - dz); s = (dz, dx)
                    if b in r.S or not g.empty(x, y + 1, z) or (x, y + 1, z) in g.c and 'light' in (g.get(x, y + 1, z) or '') or not g.empty(x, y + 2, z) or not (g.empty(x, y, z) or 'carpet' in (g.get(x, y, z) or '')): continue
                    if all(full(b[0], y + v, b[1]) for v in (0, 1, 2)) and all(full(o[0], y + v, o[1]) for v in (0, 1, 2)) and all(full(b[0] + s[0] * k, y + 1, b[1] + s[1] * k) and full(x - dx + s[0] * k, y + 1, z - dz + s[1] * k) for k in (1, -1)) and (b[0], y + 1, b[1]) not in self.marks: B.append((r, (x, y + 1, z), b, f))
        self.rng.shuffle(A); self.rng.shuffle(B); self.rng.shuffle(Z); apart = 14 if self.kind == 'castle' else 7
        far = lambda p: all(abs(p[0] - q[0]) + abs(p[2] - q[2]) + 3 * abs(p[1] - q[1]) > apart for q in done)
        def sunk(L, n):
            for r, (x, y, z) in L:
                if len(done) >= n: break
                if not far((x, y, z)): continue
                c = re.search(r'(\w+)_carpet', g.get(x, y, z) or 'none_carpet')[1].replace('minecraft:', ''); g.set(x, y - 1, z, 'trapped_chest[facing=south,type=single,waterlogged=false]'); g.be[(x, y - 1, z)] = {'id': 'minecraft:trapped_chest'}
                g.set(x, y, z, next(q for q in (T['c2'], T['c1'], 'yellow', 'cyan') if q != c) + '_carpet'); done.append((x, y, z))
        sunk(A, (most + 1) // 2)
        tries = 14
        for r, (x, y, z), b, f in B:
            if len(done) >= most or not tries: break
            if not far((x, y, z)) or not r.fine({(x, z)}): continue
            g.set(x, y, z, T['trap'] + '[facing=%s,half=bottom,open=true,powered=false,waterlogged=false]' % f)
            tries -= 1
            if len(self.b.reach()) < len(self.R): g.c.pop((x, y, z), None); continue        # (in a passage one wide the panel would stand in the way: a chest beyond it was lost)
            g.set(b[0], y, b[1], 'barrel[facing=%s,open=true]' % f); g.be[(b[0], y, b[1])] = {'id': 'minecraft:barrel'}; done.append((x, y, z))
        sunk(A, most); sunk(Z, most)                                         # (where the walls are thin: under a mat laid by itself)
        self.hidden = done; return len(done)

    # -------------------------------------------------------------------------------------------- one group
    def token(self, t, f):
        l = CW[f]; T = self.T
        if t in ('~', '^', "'"): t = self.rng.choice((FU.TABLE if t == '~' else FU.SHELF).get(self.n, (FU.TABLE if t == '~' else FU.SHELF)['']) if t != "'" else ['f1', 'f2', 'c1', 'ck'])
        if t in ('fi',) and self.fires < 0: t = 'ls'                         # (a hearth without its fire: a lamp in it)
        if t == 'po':
            if self.left['pot'] <= 0: t = 'f1'
            self.left['pot'] -= 1
        if t in ('b1', 'b2', 'st1', 'st2'):                                  # (a banner and a jar are drawn one by one, each time: so many in a house and no more)
            if self.left['banner'] <= 0: return None
            self.left['banner'] -= 1
        e = dict(T, f=f, b=OPP[f], l=OPP[l], r=l, rot={'south': 0, 'west': 4, 'north': 8, 'east': 12}[f], ax='x' if l in ('east', 'west') else 'z', az='z' if l in ('east', 'west') else 'x')
        s = TOK[t].format(**e); return s

    def cells(self, nm, o, f):
        """Where each thing of a group comes: from the slot o (its first place at the wall) along the wall and out into the room."""
        parts, wide, deep = PARSED[nm]; ux, uz = DIRS[CW[f]]; vx, vz = DIRS[f]
        return [((o[0] + u * ux + v * vx, o[1] + h, o[2] + u * uz + v * vz), h, t, up, v) for u, v, h, t, up in parts]

    def try_(self, room, nm, o, f, wall=True, force=False):
        g = self.g; todo, block = [], set(); y = room.y
        for p, h, t, up, v in self.cells(nm, o, f):
            c = (p[0], p[2])
            if h == -1:
                if c in room.S and y > 0 and p not in room.fixed: todo.append((p, t))
                continue
            if h <= 1:
                if c not in room.S or c in room.busy or h == 0 and t not in WALK and (c in room.keep or c in room.block): return False
                if h == 1 and t not in WALK and c in room.keep: return False
            if p in g.c and not g.empty(*p):
                if h >= 2: continue
                return False
            if v == 0 and wall and h <= 2:
                bk = (p[0] + DIRS[OPP[f]][0], p[1], p[2] + DIRS[OPP[f]][1]); s = g.get(*bk)
                if is_open(s): return False if h == 0 or t in ('b1', 'b2', 'tp', 'wt') else False
                if h >= 1 and ('glass' in s or 'pane' in s or 'bars' in s) and t not in ('f1', 'f2', 'f3', 'c1', 'c3', 'ls', 'po', 'lr'):
                    if h == 1: return False
                    continue
                if t in ('b1', 'b2', 'tp', 'wt') and ('fence' in s or '_wall' in s or 'pane' in s): continue
            if t in ('b1', 'b2') and h < 1: continue
            if (h == 0 or h == 1) and t not in WALK: block.add(c)
            todo.append((p, t))
            if up:
                q = (p[0], p[1] + 1, p[2])
                while g.empty(*q) and q[1] < y + 24: todo.append((q, t)); q = (q[0], q[1] + 1, q[2])
        if not todo or not any(p[1] >= y for p, _ in todo): return False
        if not room.fine(block): return False
        for p, t in todo:
            s = self.token(t, f)
            if s is None: continue
            g.set(*p, s)
            if p[1] >= y: self.put_n += 1
        room.block |= block; room.busy |= {(p[0], p[2]) for p, t in todo if p[1] in (y, y + 1)}; room.touched = True; return True

    def against(self, room, nms, near=None):
        """A group with its back to a wall: the first of those named that finds a place."""
        for nm in nms.split('|'):
            if nm not in V: continue
            wide = PARSED[nm][1]; op = []
            for f, run in room.walls():
                for i in range(len(run) - wide + 1):
                    if all((run[i][0] + DIRS[CW[f]][0] * u, run[i][1] + DIRS[CW[f]][1] * u) == run[i + u] for u in range(wide)):
                        corner = min(i, len(run) - wide - i); mid = abs(i + wide / 2 - len(run) / 2)
                        op.append(((mid if nm.startswith(('hearth', 'altar', 'stove', 'kang', 'toko', 'forge', 'bar', 'map', 'mantel', 'pech', 'kiva', 'soulh', 'range', 'board', 'settle', 'michodai', 'niche', 'fount', 'lavka', 'diwan', 'xiang', 'chigai', 'chairs')) else corner) + self.rng.random() * .9, run[i], f))
            for _s, c, f in sorted(op)[:40]:
                if self.try_(room, nm, (c[0], room.y, c[1]), f): return nm
        return None

    def middle(self, room, nms):
        for nm in nms.split('|'):
            if nm not in C: continue
            wide, deep = PARSED[nm][1:]; op = []; soft = nm.startswith(('rug', 'pillow'))
            for x, z in room.S:
                for f in (('south', 'east') if wide != deep else ('south',)):
                    cs = [(x + DIRS[CW[f]][0] * u + DIRS[f][0] * v, z + DIRS[CW[f]][1] * u + DIRS[f][1] * v) for u in range(wide) for v in range(deep)]
                    if any(c not in room.S or c in room.busy or c in room.block for c in cs): continue
                    m = min(room.off[c] for c in cs)
                    if m < (1 if soft else 2): continue
                    op.append((-m * 2 - sum(room.off[c] for c in cs) / len(cs) + (0 if soft else .8 * min((max(0, 3 - abs(c[0] - b[0]) - abs(c[1] - b[1])) for c in cs for b in room.block), default=0)) + self.rng.random() * .3, (x, z), f))
            for _s, c, f in sorted(op)[:24]:
                if self.try_(room, nm, (c[0], room.y, c[1]), f, wall=False): return nm
        return None

    # -------------------------------------------------------------------------------------------- the whole house
    def run(self):
        if not self.start: return
        self.M = manners.OF[self.n](self); was_ = dict(self.g.c); self.open_way()
        if self.kind in ('castle', 'keep'): self.heighten()
        if self.kind not in ('hall_4', 'long_1'): self.ways_up()
        if self.closing: self.mended = mend.Mend(self).run()
        parted = []
        for r in self.rooms(): parted += self.part(r)
        ys = sorted({r.y for r in parted}); lots = HOUSE.get(self.kind) or HOUSE.get(re.sub(r'_?\d+$', '', self.kind)) or HOUSE['home']; low = ys[0] if ys else 0; used = {q: self.skip for q in (0, 1, 2)}
        parted.sort(key=lambda r: (r.y, -len(r.S))); g = self.g; self.kept = [p for p, s in g.c.items() if ('_bed[' in s or 'chest[' in s or 'barrel[' in s)]; self.b.start = self.start; self.R = self.b.reach(); self.kept = [p for p in self.kept if self.at(p, self.R)]; self.heads = [p for p, s in g.c.items() if '_bed[' in s and 'part=head' in s]
        big = self.kind in ('castle', 'keep'); step = 14 if big else 1; g = self.g; plan = []
        st_ = lambda r: 0 if r.y <= low + 1 else 2 if r.y == ys[-1] and len(ys) > 1 and r.high > 0 and r.sloped else 1; use = {}
        for r in sorted(parted, key=lambda r: (min(st_(r), 1), -len(r.S))) if big else parted: use[id(r)] = self.use(r, lots[st_(r)], used, st_(r))            # (in a castle the widest halls are the great ones: the banquet, the council, the library)
        plan = [(r, use[id(r)]) for r in parted]
        def do(some, more=3):
            old, obe, n = dict(g.c), dict(g.be), self.put_n
            for r, use in some:
                if use == 'gallery': r.plain = True; self.furnish(r, use); self.lamp(r); continue
                self.M.use_ = use; self.M.room(r, use)
            if self.whole(parted, [r for r, _ in some]) or len(some) == 1 and self.opened(some[0][0], old) and self.whole(parted, [some[0][0]]): self.log.extend((r.y, len(r.S), use) for r, use in some); return
            g.c.clear(); g.c.update(old); g.be.clear(); g.be.update(obe); self.put_n = n
            for r, _ in some: r.clear()
            if len(some) == 1 and more: do(some, more - 1); return              # (the dice fall otherwise the next time)
            if len(some) == 1 and not self.M.plainly:                       # (rather without a second wall than bare)
                self.M.plainly = True; do(some, 1); self.M.plainly = False; return
            if len(some) == 1 and not self.M.unfixed:                       # (rather without the great pieces built in, that shut a stair off, than bare)
                self.M.unfixed = True; do(some, 1); self.M.unfixed = False; return
            if len(some) == 1: self.log.append((some[0][0].y, len(some[0][0].S), some[0][1] + ' UNDONE')); return
            k = len(some) // 2; do(some[:k]); do(some[k:])
        for i in range(0, len(plan), step): do(plan[i:i + step])
        if self.closing: mend.Mend(self).run()                              # (what has become a room only now)
        connect(self.g); self.settle(was_)

    def heighten(self):
        """A hall under whose ceiling one can hardly stand, and over it a space nobody ever comes to: the floor between them goes (the towers of the jungle's palace had nine of them)."""
        g = self.g; self.R = self.R or self.b.reach(); L_ = [r for r in self.rooms() if not r.gallery]
        for y, c in sorted(self.storeys().items()):                         # (and the halls nobody comes to yet: they get their stairs afterwards)
            left = {q for q in c if (q[0], y, q[1]) not in self.R}
            while left:
                p = left.pop(); comp = {p}; Q = [p]
                while Q:
                    x, z = Q.pop()
                    for dx, dz in DIRS.values():
                        q = (x + dx, z + dz)
                        if q in left: left.discard(q); comp.add(q); Q.append(q)
                if len(comp) >= 24: L_.append(Room(self, {(x, y, z) for x, z in comp}))
        for r in sorted(L_, key=lambda r: r.y):
            if r.high > 2 or len(r.S) < 24 or r.throne: continue
            v = r.y + 2; L = [c for c in r.S if r.ceil[c] == 2]; out = []
            for x, z in L:
                t = next((q for q in (1, 2) if g.empty(x, v + q, z)), 0)
                if not t or (x, v + t, z) in self.R or any((x, v + q, z) in self.marks for q in range(-1, t + 2)) or not all(self.solid(x, v + q, z) for q in range(t)): continue
                top = next((q for q in range(t + 1, 16) if self.solid(x, v + q, z)), 0)
                if top - t >= 2: out += [(x, v + q, z) for q in range(t)]
            if len({(x, z) for x, _y, z in out}) < .7 * len(L):             # one does come there: then the middle is taken out and what is left of the upper floor is a gallery round it, with a rail
                off, i, mid = r.off, 0, set()
                C = {c for c in L if off[c] >= 4 and self.solid(c[0], v, c[1]) and all(g.empty(c[0], v + q, c[1]) for q in (1, 2, 3)) and g.empty(c[0], r.y, c[1]) and g.empty(c[0], r.y + 1, c[1]) and not any((c[0] + dx, v + q, c[1] + dz) in self.marks for q in (0, 1) for dx in (-1, 0, 1) for dz in (-1, 0, 1)) and c not in r.keep}
                C = {c for c in C if not any(k in (g.get(c[0] + dx, v + q, c[1] + dz) or '') for k in ('ladder', 'stairs', 'chest', '_bed', '_door', 'barrel') for q in (-2, -1, 0, 1, 2) for dx in (-1, 0, 1) for dz in (-1, 0, 1))}
                if len(C) < 9: continue
                rail = {(c[0] + dx, c[1] + dz) for c in C for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - C
                if any(not self.solid(a, v, b) for a, b in rail): continue
                old = dict(g.c)
                for x, z in C: g.set(x, v, z, AIR)
                for a, b in rail:
                    if g.empty(a, v + 1, b): g.set(a, v + 1, b, self.T['fence'])
                self.b.start = self.start; R = self.b.reach()
                if any(q not in R for q in self.R if (q[0], q[2]) not in C | rail and not g.c.get(q, '').count('fence')): g.c.clear(); g.c.update(old); continue
                self.R = R; self.log.append((r.y, len(C), 'GALLERY')); self.put_n += 1; continue
            for p in out: g.set(*p, AIR)
            self.log.append((r.y, len(r.S), 'HIGHER')); self.put_n += 1
        self.b.start = self.start; self.R = self.b.reach()

    def settle(self, was):
        """What nothing holds goes (it would fall when the house is built); behind a ladder comes a post, a door on a step is an open way."""
        g = self.g
        for _ in range(3):
            loose = [p for p, s in g.c.items() if was.get(p) != s and held(g, p) is False]
            for p in loose:
                s = g.c.get(p)
                if s is None: continue
                if name(s) == 'ladder':
                    d = DIRS[prop(s, 'facing')]; q = (p[0] - d[0], p[1], p[2] - d[1])
                    if not any(t in (g.get(*q) or '') for t in ('_bed', 'chest', 'barrel', '_door')): g.set(*q, self.T['log'] + '[axis=y]')
                    continue
                if name(s).endswith('_door'): g.set(p[0], p[1] + 1, p[2], AIR)
                g.set(*p, AIR)
            if not loose: return

    def at(self, p, R): return any((p[0] + dx, p[1] + dy, p[2] + dz) in R for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2) for dz in (-1, 0, 1))

    def opened(self, r, old):
        """What was set before a chest or a bed that was there already goes away again, and the rest of the room may stay. (A second wall ran across the chests of a throne hall, and for that the whole hall was left bare.)"""
        g = self.g; self.b.start = self.start; R = self.b.reach(); n = 0
        for p in self.kept:
            if abs(p[1] - r.y) > 2 or self.at(p, R): continue
            for x, z in (c for c in r.S if max(abs(c[0] - p[0]), abs(c[1] - p[2])) <= 2):
                for v in range(-1, 14):
                    q = (x, r.y + v, z)
                    if g.c.get(q) == old.get(q) or q == p: continue
                    n += 1
                    if q in old: g.c[q] = old[q]
                    else: g.c.pop(q, None)
                    g.be.pop(q, None) if q not in old else None
                r.lined.discard((x, z)) if getattr(r, 'lined', None) else None; r.block.discard((x, z))
        return n > 0

    def whole(self, rooms, r):
        """The house walked once more after a room is done: every other room, every bed and chest."""
        self.b.start = self.start; R = self.b.reach()
        for q in rooms:
            was = sum((x, q.y, z) in self.R for x, z in q.S); now = sum((x, q.y, z) in R for x, z in q.S)
            if was and now < was * (.2 if q in r else .75): return False
        if any(not self.at(p, R) for p in self.kept): return False
        self.R = R; return True

    def use(self, r, roles, used, st):
        if r.throne: return 'throne'
        if r.gallery: return 'gallery'
        if self.kind in ('castle', 'keep'): roles = CASTLE[min(st, 1)]; roles = [roles[0][used[st]]] if used[st] < len(roles[0]) else roles[1]
        beds = sum('_bed[' in (self.g.get(c[0] + dx, r.y, c[1] + dz) or '') for c in r.S for dx, dz in DIRS.values()); n = used[st]; used[st] += 1; k = roles[n % len(roles)]
        if beds and k not in ('dorm', 'bedroom', 'royal'):
            k = ('dorm' if self.kind in ('barracks',) else 'royal' if self.kind == 'castle' and len(r.S) > 60 else 'bedroom') if len(r.S) < 90 or st else k
        if self.kind in ('castle', 'keep') and len(r.S) >= 48 and k in manners.ROUGH:          # (a wide hall of a palace is no store: its walls were left as the masons left them, a white corner among painted halls)
            up = {'guard': ('armoury', 'mess', 'armoury', 'school'), 'workshop': ('weave', 'study', 'weave'), 'store': ('treasury', 'herbal', 'armoury') if st else ('store', 'mess', 'armoury'), 'tack': ('dorm', 'mess'), 'attic': ('study', 'library', 'weave'), 'mason': ('study',)}.get(k)
            k = up[n % len(up)] if up else k
        if len(r.S) < 14 and k not in ('store', 'attic', 'guard', 'bath'): k = 'store' if st == 0 else 'attic' if st == 2 else 'study'
        return k

    def swap(self, nm):
        out = []
        for v in nm.split('|'):
            o = FU.OWN.get(self.n, {}).get(v)
            if o: o = o.split('|'); self.rng.shuffle(o); out += o
            else: out.append(v)
        return '|'.join(q for v in out for q in ([v] if v != 'TABLE' else ['dine3x', 'cloth3', 'dine2x']) for q in ((self.M.hearth() if hasattr(self.M, 'hearth') else FU.HEARTH.get(self.T['hearth'], 'hearth3')).split('|') if q == 'HEARTH' else [q]))

    def furnish(self, r, use):
        first, mid, more, floor = FU.room(self.n, use); T = self.T; area = len(r.S); walls = max(1, sum(len(run) for _f, run in r.walls())); ground = r.y <= 2
        own_ = {}
        for x, z in r.S: q = name(self.g.get(x, r.y - 1, z)); own_[q] = own_.get(q, 0) + 1
        plain = max(own_.values()) >= .8 * area and not getattr(r, 'laid', False)                             # (a floor that has its pattern keeps it)
        if not plain: pass
        elif floor == 'tile' and ground:
            for x, z in r.S:
                if (x, r.y - 1, z) not in r.fixed and self.solid(x, r.y - 1, z) and 'light' not in (self.g.get(x, r.y - 1, z) or ''): self.g.set(x, r.y - 1, z, T['tile'][(x + z) % 2] if 'glazed' not in T['tile'][(x + z) % 2] else T['tile'][(x + z) % 2] + '[facing=north]')
        elif FU.FLOORS.get(self.n) and use not in ('gallery', 'store', 'attic', 'granary', 'smithy', 'kitchens') and (FU.FLOORS[self.n][0] != 'tatami' or use in ('hall', 'living', 'bedroom', 'study', 'solar', 'royal', 'council', 'dorm', 'tap', 'school', 'library')):
            how, a, b = FU.FLOORS[self.n]; own = {}; x0, z0 = min(c[0] for c in r.S), min(c[1] for c in r.S)
            for x, z in r.S: q = name(self.g.get(x, r.y - 1, z)); own[q] = own.get(q, 0) + 1
            main = max(own, key=lambda q: own[q])
            for x, z in r.S:
                if name(self.g.get(x, r.y - 1, z)) != main or main in ('dirt', 'gravel'): continue
                if how == 'edge': s = b if r.off[(x, z)] == 1 else a
                elif how == 'panel': s = b if r.off[(x, z)] == 1 or r.off[(x, z)] > 2 and ((x - x0) % 4 == 2 and (z - z0) % 4 == 2) else a      # a border, and an inlay at every fourth board
                else: s = b if ((x + z) // 2 + (x - z) // 2) % 2 else a                       # mats laid two by one, this way and that
                self.g.set(x, r.y - 1, z, s)
        if self.kind in ('castle', 'keep'):
            w = [q for q in WOOL.get(self.n, ()) if q != 'white']; T['c1'] = self.rng.choice(w) if self.rng.random() < .5 else STYLE[self.n]['c1']; T['c2'] = STYLE[self.n]['c2'] if STYLE[self.n]['c2'] != T['c1'] else 'white'
            if plain and use in ('banquet', 'council', 'chapel', 'library', 'treasury', 'mess', 'solar', 'school') and self.n not in ('folk_wa', 'folk_heian'):
                own = {}
                for x, z in r.S: q = name(self.g.get(x, r.y - 1, z)); own[q] = own.get(q, 0) + 1
                main = max(own, key=lambda q: own[q]); t = [q + ('[facing=north]' if 'glazed' in q else '') for q in T['tile']]
                for x, z in r.S:
                    if name(self.g.get(x, r.y - 1, z)) == main and main not in ('dirt', 'gravel'): self.g.set(x, r.y - 1, z, T['so'] if r.off[(x, z)] == 1 else T['p2'] if r.off[(x, z)] == 2 and len(r.S) > 50 else t[(x // 2 + z // 2) % 2] if use != 'chapel' else t[(x + z) % 2])
        if use == 'gallery':
            for _ in range(1 + area // 36): self.against(r, self.swap(self.rng.choice(['bench3', 'plant2', 'bench3', 'fern3'])))
            return
        done = 0; hearth = T['hearth'] in ('irori', 'hibachi', 'brazier')
        for q in first:
            if q == 'HEARTH':
                if self.fires <= 0: q = 'sofa4|sofa3'                            # (a fire smokes: so many in a house and no more)
                self.fires -= 1
            if q == 'HEARTH' and hearth:
                if T['hearth'] == 'irori' and not ground: continue
                if self.middle(r, T['hearth']): done += 1
                continue
            if done and sum(1 for _f, run in r.walls() for _ in run) < walls * .3: break
            got = self.against(r, self.swap(q))
            if not got and any(c in q for c in '345'): got = self.against(r, 'dresser2|plant2')
            done += bool(got)
        for q in (mid * 3 if self.kind in ('castle', 'keep') and area > 150 else mid)[:max(1, area // 26)]:
            self.middle(r, self.swap(q))
        want = self.M.want; k = 0; pool = [self.swap(q) for q in more]; miss = 0
        self.rng.shuffle(pool); most = {}
        while pool and miss < len(pool) * 2 and k < 40 + area // 4:
            free = sum(len(run) for _f, run in r.walls())
            if free <= walls * want: break
            q = pool[k % len(pool)]; got = self.against(r, q) if most.get(q, 0) < 1 + area // 60 else None; k += 1
            if got: most[q] = most.get(q, 0) + 1; miss = 0
            else: miss += 1

    def dress(self, r, stand=True):
        """The beds: a stand with a candle at the head where there is room, a mat before it, a hanging over it."""
        g = self.g
        for (x, y, z), s in [(p, g.c[p]) for p in self.heads if p[1] == r.y and p in g.c and '_bed[' in g.c[p]]:
            f = re.search(r'facing=(\w+)', s)[1]; dx, dz = DIRS[f]; bk = (x + dx, y + 2, z + dz); up = (x, y + 2, z)
            if self.solid(*bk) and 'glass' not in g.get(*bk) and g.empty(*up) and g.empty(x, y + 1, z): (lambda t: g.set(*up, t) if t else None)(self.token('b1' if (x + z) % 2 else 'b2', OPP[f]))
            if self.n in ('folk', 'folk_snow', 'folk_kara', 'folk_jungle', 'dark', 'dark_ice') and (self.kind in ('castle', 'keep', 'tavern') or self.kind.startswith(('home', 'manor'))):
                for q in ((x, z), (x - dx, z - dz)):
                    if g.empty(q[0], y + 3, q[1]) and g.empty(q[0], y + 2, q[1]) or q == (x, z) and g.empty(q[0], y + 3, q[1]):
                        if self.solid(q[0], y + 4, q[1]) or self.solid(bk[0], y + 3, bk[2]): g.set(q[0], y + 3, q[1], self.T['trap'] + _TR % (OPP[f], 'top', 'false')); self.put_n += 1
            for sd in (CW[f], OPP[CW[f]]) if stand else ():
                c = (x + DIRS[sd][0], z + DIRS[sd][1]); fr = (c[0] - dx, c[1] - dz)
                if c in r.S and c not in r.busy and c not in r.block and c not in r.keep and r.fine({c}) and g.empty(c[0], y, c[1]) and g.empty(c[0], y + 1, c[1]):
                    self.g.set(c[0], y, c[1], self.token('us', OPP[f])); self.g.set(c[0], y + 1, c[1], self.token('c1', OPP[f])); r.block.add(c); r.busy.add(c); self.put_n += 2
                    if fr in r.S and fr not in r.busy and g.empty(fr[0], y, fr[1]): g.set(fr[0], y, fr[1], self.T['c1'] + '_carpet'); r.busy.add(fr)
                    break

    LIT = ('lantern', 'candle', 'campfire', 'torch', 'glowstone', 'shroomlight', 'froglight', 'end_rod', 'light[')

    def panel(self, r, use):
        """(the room with the bookcase in the user's video: wood below, a rail, plain plaster above) The walls of a castle's fine rooms, where they are thick enough for it not to be seen from without."""
        if use not in FU.FINE or r.high < 3: return
        g = self.g; P = FU.PANEL[self.n]
        for x, z in r.S:
            for d, (dx, dz) in DIRS.items():
                b = (x + dx, z + dz)
                if b in r.S: continue
                along = 'x' if dz else 'z'
                for v in range(min(r.ceil[(x, z)], 7)):
                    p = (b[0], r.y + v, b[1]); q = (b[0] + dx, r.y + v, b[1] + dz); s, t = g.get(*p) or '', g.get(*q) or ''
                    if not s or p not in g.c or q not in g.c or is_open(s) or is_open(t) or any(k in s or k in t for k in ('glass', 'pane', 'bars', 'door', 'stairs', 'slab', '_wall', 'fence', 'chest', 'barrel', 'bed', 'shelf', '_log', 'table', 'smoker', 'furnace', 'lamp', 'light', 'leaves', 'candle')) or p in self.done: continue
                    m = P[0] if v == 0 else P[1] if v == 1 else P[2] if v == 2 and r.high >= 4 else P[3]
                    g.set(*p, m + ('[axis=%s]' % along if '_log' in m else '[facing=%s]' % OPP[d] if 'glazed' in m else '')); self.done.add(p); self.put_n += 1

    def shutters(self, r, use):
        """Shutters or hangings beside the windows, sills with green on them."""
        g, T = self.g, self.T; y = r.y; plain = r.plain = use in ('store', 'attic', 'granary', 'smithy', 'guard'); east = self.n in ('folk_wa', 'folk_heian'); clear = lambda s: 'pane' in (s or '') or 'glass' in (s or '')
        for f, (dx, dz) in DIRS.items():
            bx, bz = -dx, -dz; ux, uz = DIRS[CW[f]]; edge = {c for c in r.S if (c[0] + bx, c[1] + bz) not in r.S and r.ceil[c] >= 3}
            back = lambda c, v: g.get(c[0] + bx, y + v, c[1] + bz)
            for c in sorted(edge):                                          # beside a window
                if not (clear(back(c, 1)) or clear(back(c, 2))) or plain: continue
                for s in (1, -1):
                    n = (c[0] + ux * s, c[1] + uz * s)
                    if n not in edge or is_open(back(n, 2)) or clear(back(n, 2)) or not g.empty(n[0], y + 2, n[1]) or any(k in back(n, 2) for k in ('stairs', 'slab', 'fence', '_wall', 'door')): continue
                    t = self.token('b1' if self.rng.random() < .6 and not east else 'tv', f) or self.token('tv', f)
                    if 'banner' in t and not g.empty(n[0], y + 1, n[1]): t = self.token('tv', f)
                    g.set(n[0], y + 2, n[1], t); self.put_n += 1
                    if 'banner' not in t and g.empty(n[0], y, n[1]) and g.empty(n[0], y + 1, n[1]) and n not in r.keep and n not in r.busy and n not in r.block and not is_open(back(n, 1)) and not clear(back(n, 1)) and r.fine({n}): g.set(n[0], y + 1, n[1], t); r.block.add(n); r.busy.add(n); self.put_n += 1      # (a tall shutter)
                if c not in r.keep and c not in r.busy and c not in r.block and g.empty(c[0], y, c[1]) and g.empty(c[0], y + 1, c[1]) and self.rng.random() < .6 and r.fine({c}):      # a sill, and green on it
                    g.set(c[0], y, c[1], self.token('us', f)); g.set(c[0], y + 1, c[1], self.token(self.rng.choice(['f1', 'f2', 'f3', 'lv', 'f1', '^']), f)); r.block.add(c); r.busy.add(c); self.put_n += 2
    def shelves(self, r, use):
        """A moulding under the ceiling, shelves and lamps on the wall over the furniture."""
        g, T = self.g, self.T; y = r.y; plain = r.plain = use in ('store', 'attic', 'granary', 'smithy', 'guard'); east = self.n in ('folk_wa', 'folk_heian'); clear = lambda s: 'pane' in (s or '') or 'glass' in (s or '')
        for f, (dx, dz) in DIRS.items():
            bx, bz = -dx, -dz; ux, uz = DIRS[CW[f]]; edge = {c for c in r.S if (c[0] + bx, c[1] + bz) not in r.S and r.ceil[c] >= 3}
            back = lambda c, v: g.get(c[0] + bx, y + v, c[1] + bz)
            if not plain and not east and 4 <= r.high <= 8 and len(r.S) >= 20 and not r.sloped:     # the moulding
                for c in edge:
                    v = r.ceil[c] - 1
                    if v >= 3 and g.empty(c[0], y + v, c[1]) and not is_open(back(c, v)) and not clear(back(c, v)) and not any(k in back(c, v) for k in ('stairs', 'slab', 'fence', '_wall')): g.set(c[0], y + v, c[1], (T['bkst'] if self.kind in ('castle', 'keep') and use != 'royal' else T['st']) + _ST % (OPP[f], 'top') if (c[0] + c[1]) % 2 else (T['bksl'] if self.kind in ('castle', 'keep') else T['slab']) + '[type=top,waterlogged=false]'); self.put_n += 1
            ok = {c for c in edge if r.ceil[c] >= 4 and g.empty(c[0], y + 2, c[1]) and g.empty(c[0], y + 3, c[1]) and all(not is_open(back(c, v)) and not clear(back(c, v)) and not any(k in back(c, v) for k in ('stairs', 'slab', 'fence', '_wall', 'door', 'ladder')) for v in (2, 3))}
            for c in sorted(ok):
                if (c[0] - ux, c[1] - uz) in ok: continue
                run = [c]
                while (run[-1][0] + ux, run[-1][1] + uz) in ok: run.append((run[-1][0] + ux, run[-1][1] + uz))
                i = self.rng.randrange(0, 2)
                while i < len(run):
                    parts, wide, _d = self.rng.choice(UP[self.n]); room_ = i + wide <= len(run)
                    if room_ and self.rng.random() < (.35 if plain else .75):
                        for u, _v, h, t, _up in parts:
                            if t == 'sl' and any(q[0] == u and q[2] == h + 1 for q in parts): t = 'su'
                            s = self.token(t, f)
                            if s: g.set(run[i + u][0], y + 2 + h, run[i + u][1], s); self.put_n += 1
                        i += wide
                    i += self.rng.randrange(1, 4)

    def lamp(self, r):
        """Light: a crown of lamps on chains where the room is high and wide, lamps from the beams elsewhere, a torch on the wall where nothing can hang."""
        g, T = self.g, self.T; y = r.y; lit = [(x, z) for x, z in r.S for v in range(y, y + 9) if any(q in (g.get(x, v, z) or '') for q in self.LIT)]; n = 0
        def hang(x, z, low):
            top = r.ceil[(x, z)]; v = min(top - 1, low)
            if v < 2 or not all(g.empty(x, y + q, z) for q in range(2, top)): return False
            for q in range(v + 1, top): g.set(x, y + q, z, 'chain[axis=y,waterlogged=false]')
            g.set(x, y + v, z, T['lamp'] + '[hanging=true,waterlogged=false]'); self.put_n += 1; return True
        far = 5 if 'soul' in T['lamp'] else 6
        if r.high >= 6 and len(r.S) >= 45 and self.n not in ('folk_wa', 'folk_heian'):                                  # a crown: a hub on its chain, four arms, a lamp under each, candles on them
            for x, z in sorted(r.S, key=lambda c: (-r.off[c], c)):
                if r.off[(x, z)] < 3 or n >= max(1, len(r.S) // 90): break
                if any(abs(x - a) + abs(z - b) < 9 for a, b in lit if (a, b) in self.crowns) or min(r.ceil.get((x + dx, z + dz), 0) for dx in (-1, 0, 1) for dz in (-1, 0, 1)) < 6: continue
                top = r.ceil[(x, z)]; v = min(top - 2, 5); P = [(x + dx, z + dz) for dx, dz in DIRS.values()]
                if not all(g.empty(a, y + q, b) for a, b in P + [(x, z)] for q in (v - 1, v, v + 1)) or not all(g.empty(x, y + q, z) for q in range(v, top)): continue
                for q in range(v + 1, top): g.set(x, y + q, z, 'chain[axis=y,waterlogged=false]')
                g.set(x, y + v, z, T['log'] + '[axis=y]'); g.set(x, y + v - 1, z, T['lamp'] + '[hanging=true,waterlogged=false]')
                for a, b in P: g.set(a, y + v, b, T['fence']); g.set(a, y + v - 1, b, T['lamp'] + '[hanging=true,waterlogged=false]'); g.set(a, y + v + 1, b, T['cand'] + 'candle[candles=3,lit=true,waterlogged=false]') if self.n != 'folk_kara' else None
                self.crowns.add((x, z)); lit.append((x, z)); n += 1; self.put_n += 14
        for x, z in sorted(r.S, key=lambda c: (-r.off[c], c)):
            if n >= 1 + len(r.S) // (34 if far == 6 else 24) or r.off[(x, z)] < 2 and len(r.S) > 16: break
            if any(abs(x - a) + abs(z - b) < far for a, b in lit) or r.ceil[(x, z)] < 3: continue
            if hang(x, z, 3): lit.append((x, z)); n += 1
        for f, run in r.walls():                                            # where it is still dark
            for c in run[len(run) // 2:] + run[:len(run) // 2]:
                if any(abs(c[0] - a) + abs(c[1] - b) < 7 for a, b in lit): continue
                bk = (c[0] + DIRS[OPP[f]][0], y + 2, c[1] + DIRS[OPP[f]][1]); s = g.get(*bk) or ''
                if g.empty(c[0], y + 2, c[1]) and not is_open(s) and not any(q in s for q in ('pane', 'glass', 'fence', '_wall', 'stairs', 'slab', 'trapdoor', 'leaves')): g.set(c[0], y + 2, c[1], ('soul_' if 'soul' in T['lamp'] else '') + 'wall_torch[facing=%s]' % f if r.plain else 'light[level=13,waterlogged=false]'); lit.append(c); self.put_n += 1          # (as in the ship's cabins: no torch to be seen)

    # -------------------------------------------------------------------------------------------- the walls between rooms
    def part(self, r, deep=0):
        """Parted in two as long as it is too wide for one use: across its longer way, wall to wall, not at a window, not over a stair."""
        hallish = {'tavern': 150, 'barracks': 130, 'store': 170, 'forge': 120, 'castle': 190, 'hall_1': 120, 'hall_2': 400, 'hall_3': 400, 'hall_4': 999, 'long_1': 999, 'hall_5': 200}.get(self.kind, 62)
        if len(r.S) <= hallish or deep > 5 or r.throne or r.gallery or r.high >= 9 and len(r.S) > 120: return [r]
        xs = [c[0] for c in r.S]; zs = [c[1] for c in r.S]; op = []
        for ax in (0, 1):
            lo, hi = (min(xs), max(xs)) if ax == 0 else (min(zs), max(zs)); wide = hi - lo + 1; other = (max(zs) - min(zs) if ax == 0 else max(xs) - min(xs)) + 1
            if wide < 8 or wide < other * .62: continue
            for k in range(lo + 3, hi - 2):
                line = sorted(c for c in r.S if c[ax] == k)
                if not line or len(line) < 3: continue
                # one run, with a wall at either end
                if any(b[1 - ax] - a[1 - ax] != 1 for a, b in zip(line, line[1:])): continue
                if any(c in r.keep or c in r.block for c in line): continue
                e = [(line[0][0] - (ax == 1), line[0][1] - (ax == 0)), (line[-1][0] + (ax == 1), line[-1][1] + (ax == 0))]; s = [self.g.get(q[0], r.y + v, q[1]) for q in e for v in (0, 1, 2)]
                if any(is_open(q) for q in s[:2] + s[3:5]) or any('glass' in (q or '') or 'pane' in (q or '') for q in s): continue
                a = sum(c[ax] < k for c in r.S); b = sum(c[ax] > k for c in r.S)
                if min(a, b) < 15: continue
                # a doorway: free on either hand
                D = [(1, 0), (-1, 0)] if ax == 0 else [(0, 1), (0, -1)]
                dr = [c for c in line[1:-1] if all((c[0] + dx * q, c[1] + dz * q) in r.S and (c[0] + dx * q, c[1] + dz * q) not in r.block for dx, dz in D for q in (1, 2))]
                if not dr: continue
                share = a / (a + b); op.append((abs(share - (.5 if len(r.S) < 2.2 * hallish else .36)) * 10 + self.rng.random(), ax, k, line, dr))
        for _s, ax, k, line, dr in sorted(op, key=lambda q: q[0])[:6]:
            gap = [sorted(dr, key=lambda c: abs(c[1 - ax] - (line[0][1 - ax] + line[-1][1 - ax]) / 2 - 1.2))[0]]
            if len(line) >= 7 and (n2 := (gap[0][0] + (ax == 1), gap[0][1] + (ax == 0))) in dr: gap.append(n2)
            if self.n == 'folk_kara' and len(line) >= 9 and len(gap) == 2 and (n3 := (gap[0][0] - (ax == 1), gap[0][1] - (ax == 0))) in dr: gap.insert(0, n3)
            if not r.fine({c for c in line if c not in gap}): continue
            self.screen(r, ax, line, gap); a, b = {c for c in r.S if c[ax] < k}, {c for c in r.S if c[ax] > k}
            out = []
            for s in (a, b):
                q = Room(self, {(x, r.y, z) for x, z in s}); near = {(c[0] + (o if ax == 0 else 0), c[1] + (o if ax == 1 else 0)) for c in gap for o in (-1, 1)}; q.keep |= near & q.S; out += self.part(q, deep + 1)
            return out
        return [r]

    def screen(self, r, ax, line, gap):
        g, T = self.g, self.T; post, fill, foot = T['screen']; along = 'x' if ax == 1 else 'z'; jamb = {(c[0] + (o if ax == 1 else 0), c[1] + (o if ax == 0 else 0)) for c in gap for o in (-1, 1)} - set(gap)
        for i, c in enumerate(line):
            top = min(r.ceil[c], 7); hi = min(top, 5) if top > 5 else top
            for v in range(hi):
                y = r.y + v
                if not g.empty(c[0], y, c[1]): continue
                if c in gap:
                    if v < 3 and hi > 3 or v < 2: continue
                    s = post + ('[axis=%s]' % along if 'log' in post else '')
                elif c in jamb or i in (0, len(line) - 1) or i % 4 == 0 and len(line) > 6: s = post + ('[axis=y]' if 'log' in post else '')
                elif v == hi - 1 and hi > 3 or v == 3 and hi > 4: s = post + ('[axis=%s]' % along if 'log' in post else '')
                elif fill == 'OROSI': s = foot if v == 0 else manners.Sand.GLASS[(i * 3 + v * 5) % 8] + '_stained_glass_pane'         # coloured glass in a frame of dark wood
                elif fill == 'KINPEKI': s = manners.Wa.gold(i if i % 4 else i + 1, v, 5, 'north' if ax == 1 else 'east')                      # gold leaf, a pine across it
                elif fill == 'SUDARE': s = 'green_wool' if v == hi - 1 else 'brown_stained_glass_pane' if v else foot                    # a blind of split bamboo, a band of green silk at its head
                else: s = foot if v == 0 else fill.replace('axis=x', 'axis=' + along)
                g.set(c[0], y, c[1], s)
            self.put_n += hi
        if len(gap) >= 2 and self.n not in ('folk_wa', 'folk_heian'):        # an arch; of three, a round gate
            for c, sd in ((gap[0], -1), (gap[-1], 1)):
                fc = ('east' if sd > 0 else 'west') if ax == 1 else ('south' if sd > 0 else 'north')
                if g.empty(c[0], r.y + 2, c[1]) and r.ceil[c] >= 4: g.set(c[0], r.y + 2, c[1], T['st'] + _ST % (fc, 'top')); self.put_n += 1
                if len(gap) == 3 and g.empty(c[0], r.y, c[1]): g.set(c[0], r.y, c[1], T['st'] + _ST % (fc, 'bottom')); self.put_n += 1

    # -------------------------------------------------------------------------------------------- posts and beams
    def beams(self, r, bracket=True, post=True):
        g, T = self.g, self.T; xs = [c[0] for c in r.S]; zs = [c[1] for c in r.S]; w, d = max(xs) - min(xs) + 1, max(zs) - min(zs) + 1
        if len(r.S) < 16 or r.high < 3: return
        ax = 0 if w >= d else 1; lo, hi = (min(xs), max(xs)) if ax == 0 else (min(zs), max(zs)); a = 'z' if ax == 0 else 'x'; step = 4 if r.high >= 4 else 3; first = lo + (hi - lo) % step // 2
        for k in range(first, hi + 1, step):
            line = sorted(c for c in r.S if c[ax] == k)
            if len(line) < 3: continue
            tops = {r.ceil[c] for c in line}
            if max(tops) == min(tops):                                      # a level ceiling: a beam under it, wall to wall
                v = min(tops) - 1
                if v < 2: continue
                for c in line:
                    p = (c[0], r.y + v, c[1])
                    if g.empty(*p) and not any(q in (g.get(c[0], r.y + v - 1, c[1]) or '') for q in ('lantern', 'chain')): g.set(*p, T['log'] + '[axis=%s]' % a if v >= 3 else T['slab'] + '[type=top,waterlogged=false]'); self.put_n += 1
                if v >= 3:
                    for e in (line[0], line[-1]):                           # brackets where it meets the wall, and in a room of some size a post under them
                        if post and len(line) >= 6 and len(r.S) >= 40 and e not in r.busy and e not in r.keep and e not in r.block and all(g.empty(e[0], r.y + q, e[1]) for q in range(v)) and any(self.solid(e[0] + dx, r.y + 1, e[1] + dz) and not any(t in (g.get(e[0] + dx, r.y + q, e[1] + dz) or '') for q in (0, 1, 2) for t in ('pane', 'glass', 'chest', 'bed', 'barrel')) and (e[0] + dx, e[1] + dz) not in r.S for dx, dz in DIRS.values()) and r.fine({e}):
                            for q in range(v): g.set(e[0], r.y + q, e[1], (T['so'] if q == 0 and self.kind in ('castle', 'keep') else T['log'] + '[axis=y]'))
                            r.block.add(e); r.busy.add(e); self.put_n += v
                            for sd in (1, -1) if bracket else ():           # and the post's own brackets along the wall
                                q = (e[0] + (sd if ax == 0 else 0), r.y + v - 1, e[1] + (sd if ax == 1 else 0)); f = ('west' if sd > 0 else 'east') if ax == 0 else ('north' if sd > 0 else 'south')
                                if (q[0], q[2]) in r.S and g.empty(*q): g.set(*q, T['st'] + _ST % (f, 'top')); self.put_n += 1
                            continue
                        if not bracket: continue
                        q = (e[0], r.y + v - 1, e[1]); s = 1 if e == line[-1] else -1; f = ('south' if s > 0 else 'north') if ax == 0 else ('east' if s > 0 else 'west')
                        if g.empty(*q) and self.solid(e[0] + (s if ax == 1 else 0), q[1], e[1] + (s if ax == 0 else 0)) and 'pane' not in (g.get(e[0] + (s if ax == 1 else 0), q[1], e[1] + (s if ax == 0 else 0)) or ''): g.set(*q, T['st'] + _ST % (f, 'top')); self.put_n += 1
            elif max(tops) >= 5:                                            # one looks up into the roof: a tie from slope to slope and a post that hangs from the ridge
                v = 4 if max(tops) >= 6 else 3; run = [c for c in line if r.ceil[c] > v]
                if len(run) < 3: continue
                for c in run:
                    if g.empty(c[0], r.y + v, c[1]): g.set(c[0], r.y + v, c[1], T['log'] + '[axis=%s]' % a); self.put_n += 1
                m = max(run, key=lambda c: (r.ceil[c], -abs(c[1 - ax] - (run[0][1 - ax] + run[-1][1 - ax]) / 2)))
                for q in range(v + 1, r.ceil[m]):
                    if g.empty(m[0], r.y + q, m[1]): g.set(m[0], r.y + q, m[1], T['log'] + '[axis=y]'); self.put_n += 1


class Room:
    def __init__(self, h, cells):
        g = h.g; self.h, self.y = h, next(iter(cells))[1]; self.S = {(x, z) for x, _y, z in cells}; y = self.y; self.block, self.busy, self.keep, self.fixed = set(), set(), set(), set(); self.touched = False; self.plain = False; self.gallery = False; self.throne = any((x, self.y + v, z) in h.throne for x, z in self.S for v in (0, 1, 2))
        self.ceil = {}
        for x, z in self.S: self.ceil[(x, z)] = next((v for v in range(2, 27) if h.solid(x, y + v, z) and 'chain' not in (g.get(x, y + v, z) or '')), 2)
        t = sorted(self.ceil.values()); self.high = t[len(t) // 2]; self.sloped = t[-1] - t[0] >= 3
        edge = [(x + dx, z + dz) for x, z in self.S for dx, dz in DIRS.values() if (x + dx, z + dz) not in self.S]; self.closed = sum(h.solid(a, y, b) or h.solid(a, y + 1, b) or '_door' in (g.get(a, y, b) or '') or (a, y, b) in h.R and h.b._low((a, y, b)) for a, b in edge) / max(1, len(edge))
        # what stays free: before doors, at the foot and head of stairs and ladders, under what falls; one place beside every bed, chest and work block
        self.near = []
        for x, z in self.S:
            for dx, dz in DIRS.values():
                q = (x + dx, z + dz); s = g.get(q[0], y, q[1]) or ''
                if '_door[' in s: self.keep |= {(x, z), (x - dx, z - dz)} & self.S
                for v in (1, -1):
                    if (q[0], y + v, q[1]) in h.R and (q not in self.S): self.keep.add((x, z))
                if q not in self.S and (q[0], y, q[1]) in h.R and '_door' not in s: self.keep.add((x, z))
                if any(k in s for k in ('_bed[', 'chest[', 'barrel[', 'smoker', 'loom', 'crafting', 'lectern', 'cauldron', 'brewing', 'stonecutter', 'grindstone', 'anvil', '_table', 'composter', 'furnace')): self.near.append((q, (x, z)))
            if name(g.get(x, y - 1, z)) == 'ladder' or (x, y - 1, z) in g.hatch or name(g.get(x, y + 2, z)) == 'ladder': self.keep.add((x, z))
            if not g.empty(x, y, z) and 'light' not in (g.get(x, y, z) or ''): self.busy.add((x, z))
            if (x, y, z) in h.marks: self.keep.add((x, z))
        E = {c for c in self.S if any((c[0] + dx, c[1] + dz) not in self.S for dx, dz in DIRS.values())}; self.first = (set(self.block), set(self.busy)); self.off = {c: 1 for c in E}; Q = deque(E)
        while Q:
            c = Q.popleft()
            for dx, dz in DIRS.values():
                q = (c[0] + dx, c[1] + dz)
                if q in self.S and q not in self.off: self.off[q] = self.off[c] + 1; Q.append(q)
        self.all, self.off0, self.niche = set(self.S), dict(self.off), set()

    def clear(self):
        self.block, self.busy = set(self.first[0]), set(self.first[1]); self.S = set(self.all); self.off = dict(self.off0); self.niche = set(); self.lined = set(); self.laying = None; self.sides = None
        self.ceil = {(x, z): next((v for v in range(2, 27) if self.h.solid(x, self.y + v, z) and 'chain' not in (self.h.g.get(x, self.y + v, z) or '')), 2) for x, z in self.all}

    def shrink(self, C):
        """These places have become wall."""
        g = self.h.g; self.niche |= {c for c in C if g.empty(c[0], self.y + 1, c[1])}; self.S -= C; E = {c for c in self.S if any((c[0] + dx, c[1] + dz) not in self.S for dx, dz in DIRS.values())}; self.off = {c: 1 for c in E}; Q = deque(E)
        while Q:
            c = Q.popleft()
            for dx, dz in DIRS.values():
                q = (c[0] + dx, c[1] + dz)
                if q in self.S and q not in self.off: self.off[q] = self.off[c] + 1; Q.append(q)

    def fine(self, more):
        """Still one room to walk in with these places taken: every door and stair, every bed and chest, and no corner shut off."""
        B = self.block | more; F = self.S - B
        if not F or self.keep & B: return False
        s = next(iter(self.keep & F), None) or next(iter(F)); seen = {s}; Q = [s]
        while Q:
            x, z = Q.pop()
            for dx, dz in DIRS.values():
                q = (x + dx, z + dz)
                if q in F and q not in seen: seen.add(q); Q.append(q)
        if self.keep - seen or len(F) - len(seen) > 0: return False
        by = {}
        for q, c in self.near: by.setdefault(q, []).append(c in seen)
        beds = {}
        for q, ok in by.items():
            if not any(ok):
                s = self.h.g.get(q[0], self.y, q[1]) or ''
                if '_bed[' in s:
                    m = re.search(r'facing=(\w+)', s)[1]; o = DIRS[m] if 'part=foot' in s else DIRS[OPP[m]]; p = (q[0] + o[0], q[1] + o[1])
                    if any(by.get(p, [])): continue
                return False
        return True

    def walls(self):
        """The runs of free places along each wall: [(whither one looks with one's back to it, [places])]."""
        h, y, out = self.h, self.y, []
        for f, (dx, dz) in DIRS.items():
            bx, bz = -dx, -dz; ux, uz = DIRS[CW[f]]
            ok = {c for c in self.S if c not in self.busy and c not in self.block and c not in self.keep and h.solid(c[0] + bx, y, c[1] + bz) and h.solid(c[0] + bx, y + 1, c[1] + bz) and '_bed' not in (h.g.get(c[0] + bx, y, c[1] + bz) or '') and (c[0] + bx, c[1] + bz) not in self.block}
            for c in ok:
                if (c[0] - ux, c[1] - uz) in ok: continue
                run = [c]
                while (run[-1][0] + ux, run[-1][1] + uz) in ok: run.append((run[-1][0] + ux, run[-1][1] + uz))
                out.append((f, run))
        return out


def one(a):
    try: return one_(a)
    except StopIteration as ex: raise RuntimeError('%s %s' % (a[2:], ex)) from ex          # (to whoever gathers the results it said that all was done)


def one_(a):
    src, dst, n, p = a; g, size, door, dense = load(os.path.join(src, 'growth', n, p + '.nbt')); had = {q: s for q, s in g.c.items() if '_bed[' in s or 'chest[' in s or 'barrel[' in s}; h = In(g, size, door, n, p)
    j = os.path.join(src, 'growth', n, p + '.json')
    if os.path.exists(j):                                                   # a castle: where its men stand, its throne, its gate stay as they are
        J_ = json.load(open(j)); t = J_.get('throne'); h.throne = {tuple(t)} if t else set()
        for v in J_.values():
            for q in v if isinstance(v, list) and v and isinstance(v[0], list) else [v] if isinstance(v, list) and len(v) >= 3 else []:
                if len(q) >= 3 and all(isinstance(t, (int, float)) for t in q[:3]): h.marks |= {(int(q[0]) + dx, int(q[1]) + dy, int(q[2]) + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) for dy in (0, 1)}
    # (r116) a hall of machines is no parlour: nothing is set, hung or walled off there (seen: a partition through the smaller hall had taken the saw, a cogwheel and a press from eight of eleven workshops)
    mach = {q: s for q, s in g.c.items() if s.startswith('create:')}; was = {}
    if mach:
        lo_, hi_ = [min(q[i] for q in mach) - 1 for i in range(3)], [max(q[i] for q in mach) + 1 for i in range(3)]
        cells_ = [(x, y, z) for x in range(lo_[0], hi_[0] + 1) for y in range(0, size[1]) for z in range(lo_[2] - 3, hi_[2] + 4)]; h.marks |= set(cells_); was = {q: g.c.get(q) for q in cells_}
    R0 = set(h.R); h.run(); h.b.start = h.start; pit = pits.fill(h, size) if h.start else (0, 0); n_ = h.hide({'castle': 8, 'keep': 3}[p]) if p in ('castle', 'keep') and h.start else 0; bad = ['hidden %d' % n_] if p in ('castle', 'keep') and n_ < 3 else []; h.log += [(y, 0, 'STAIR') for y in h.made]
    if h.start:
        Q = h.b.reach(); lost = [c for c in had if not any((c[0] + dx, c[1] + dy, c[2] + dz) in Q for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2) for dz in (-1, 0, 1)) and any((c[0] + dx, c[1] + dy, c[2] + dz) in R0 for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2) for dz in (-1, 0, 1))]
        if lost: bad.append('out of reach %s' % lost[:3])
        ys0 = {y for _x, y, _z in R0}; ys1 = {y for _x, y, _z in Q}
        if ys0 - ys1: bad.append('floors lost %s' % sorted(ys0 - ys1)[:5])
    for q, s in was.items():
        if g.c.get(q) != s: g.c.pop(q, None) if s is None else g.c.__setitem__(q, s); bad.append('machine hall mended') if 'machine hall mended' not in bad else None
    if any(g.c.get(q) != s for q, s in mach.items()): bad.append('MACHINES LOST')
    gone = [(q, s.split('[')[0][10:], g.c.get(q, 'none').split('[')[0]) for q, s in had.items() if g.c.get(q, '').split('[')[0] != s.split('[')[0]]
    if gone: bad.append('gone: %s' % gone[:3])
    if pit != (0, 0): h.log.append((0, pit[0], 'PITS%s' % ('' if not pit[1] else '_LEFT%d' % pit[1])))
    save(g, size, door, os.path.join(dst, 'growth', n, p + '.nbt')); return n, p, h.put_n, h.log, bad


SKIP = ('garden', 'nook', 'mini', 'span', 'field', 'battery', 'square', 'bastion', 'castle', 'keep')

if __name__ == '__main__':
    import glob, multiprocessing
    src, dst = sys.argv[1:3]; J = []
    for a in sys.argv[3:] or sorted(STYLE):
        n, _, ps = a.partition(':'); J += [(src, dst, n, p) for p in (ps.split(',') if ps else sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(src, 'growth', n, '*.nbt')))) if ps or not p.startswith(SKIP)]
    with multiprocessing.Pool(4) as pool:
        for n, p, k, log, bad in pool.imap_unordered(one, list(J)): J.remove((src, dst, n, p)) or print(n, p, k, 'things;', ' '.join('y%d:%s(%d)' % (y, u, s) for y, s, u in log), 'BAD ' + '; '.join(bad) if bad else '', flush=True)
    if J: sys.exit('NOT DONE: %s' % [j[2:] for j in J])
