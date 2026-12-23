"""shrines.py: how each god's holy ground is made (shrine.py)."""
import shrine as Q
from shrine import STONES as Z

TILE = ('deepslate_tiles', 'deepslate_tile_stairs', 'deepslate_tile_slab')
GODS = {}


def god(key, **v):
    v['key'] = key
    for k in ('T', 'T2', 'T3', 'T4', 'rock'):
        if k in v:
            v[k] = Z[v[k]]
    v.setdefault('T2', v['T']); v.setdefault('T3', Z['gold'])
    v.setdefault('light', 'sea_lantern'); v.setdefault('glass', 'light_blue_stained_glass'); v.setdefault('roof', TILE)
    v.setdefault('seal', 'light_blue_stained_glass'); v.setdefault('seal2', 'white_stained_glass'); v.setdefault('floor', Q.floor_rings); v.setdefault('style', 'classic'); v.setdefault('gate', 'pylon'); v.setdefault('back', ('halo',))
    GODS[key] = v


GREEN = ('waxed_oxidized_cut_copper', 'waxed_oxidized_cut_copper_stairs', 'waxed_oxidized_cut_copper_slab')
BLACK = ('polished_blackstone', 'polished_blackstone_stairs', 'polished_blackstone_slab')
DARKW = ('dark_oak_planks', 'dark_oak_stairs', 'dark_oak_slab')
BLUE = ('dark_prismarine', 'dark_prismarine_stairs', 'dark_prismarine_slab')
RED = ('red_nether_bricks', 'red_nether_brick_stairs', 'red_nether_brick_slab')
PURPLE = ('purpur_block', 'purpur_stairs', 'purpur_slab')
COPPER = ('waxed_cut_copper', 'waxed_cut_copper_stairs', 'waxed_cut_copper_slab')
CHERRY = ('cherry_log[axis=y]', 'cherry_leaves')
OCHRE, GLOW, SEA, VERD = 'ochre_froglight[axis=y]', 'shroomlight', 'sea_lantern', 'verdant_froglight[axis=y]'
PEARL = 'pearlescent_froglight[axis=y]'
g_ = '_stained_glass'
MARB, NIGHT, STONE, BRONZE, PATINA, SAND = (dict(ramp=r) for r in ('marble', 'night', 'stone', 'bronze', 'patina', 'sand'))
ASH = ('podzol[snowy=false]', 'coarse_dirt')

god('kokuhaku', T='slate', T2='plaster', T3='marble', style='ishi', gate='torii', back=('swords',), rim='lamps', floor=Q.floor_grid, statue=MARB, tree=CHERRY, light=GLOW, sides='arms')
god('riha', T='marble', T3='gold', style='gothic', gate='gothic', back=('castle', ('halo', 12)), statue=MARB, roof=BLUE, seal='light_blue' + g_, light=SEA, sides='garden')
god('tenki', T='marble', T3='gold', style='classic', gate='arch', back=('sun', 'pillars'), floor=Q.floor_star, statue=MARB, seal='yellow' + g_, light=OCHRE, ruin=.1, sides='stelae')
god('chaos', T='night', T2='purple', T3='purple', style='shard', gate='ring', back=('eye', 'crystals'), rim='shards', floor=Q.floor_spiral, statue=STONE, seal='purple' + g_, seal2='magenta' + g_, light=PEARL, fire='end', crystal=('crying_obsidian', 'amethyst_block', 'purple' + g_, 'magenta' + g_), sides='shards', soil=('mycelium[snowy=false]', 'dirt'))
god('berit', T='sand', T2='copper', T3='copper', style='classic', gate='arch', back=('gears', ('halo', 13)), rim='obelisks', floor=Q.floor_star, statue=BRONZE, seal='orange' + g_, seal2='yellow' + g_, light=OCHRE, sides='works', metal=('waxed_cut_copper', 'waxed_exposed_cut_copper', 'waxed_copper_block'))
god('elseria', T='slate', T3='marble', style='classic', gate='ring', back=('moon', 'spires'), floor=Q.floor_star, statue=MARB, roof=BLUE, seal='blue' + g_, seal2='light_blue' + g_, light=SEA, fire='end', sides='stelae')
god('valeria', T='copper', T3='gold', style='works', gate='works', back=('gears', 'stacks'), rim='pipes', floor=Q.floor_grid, statue=BRONZE, seal='orange' + g_, light=OCHRE, fire='lamp', sides='works', glass='orange' + g_, metal=('waxed_cut_copper', 'waxed_exposed_cut_copper', 'waxed_copper_block'))
god('huang_linghua', T='marble', T2='blood', T3='gold', style='temple', gate='paifang', back=('pagoda', 'serpent'), rim='lamps', statue=SAND, roof=GREEN, seal='yellow' + g_, seal2='red' + g_, light=OCHRE, scale=('raw_gold_block', 'gold_block', 'yellow_terracotta'), belly='cut_sandstone', T4='blood', sides='pond')
god('ferdinand', T='brick', T3='copper', style='works', gate='works', back=('stacks', 'gears'), rim='pipes', floor=Q.floor_grid, statue=BRONZE, seal='orange' + g_, light=GLOW, fire='lamp', sides='works', glass='orange' + g_, metal=('waxed_exposed_cut_copper', 'waxed_cut_copper', 'waxed_exposed_copper'))
god('mels', T='stone', T3='sand', style='crag', gate='crag', back=('crags', 'swords'), rim='obelisks', floor=Q.floor_grid, tall=17, statue=dict(ramp='patina', skip=('pseudopod_r', 'pseudopod_l')), seal='white' + g_, light=SEA, cap='grass_block[snowy=false]', sides='garden', green='grass_block[snowy=false]', tree=('spruce_log[axis=y]', 'spruce_leaves'))
god('hephaistos', T='slate', T3='patina', style='works', gate='works', back=('stacks', ('halo', 14)), rim='pipes', floor=Q.floor_grid, statue=dict(ramp='patina'), seal='cyan' + g_, seal2='orange' + g_, light=GLOW, sides='works', glass='orange' + g_, metal=('waxed_oxidized_cut_copper', 'waxed_weathered_cut_copper', 'waxed_oxidized_copper'))
god('nortia', T='pink', T2='marble', T3='purple', style='classic', gate='ring', back=(('halo', 16), 'spires'), rim='lamps', floor=Q.floor_star, statue=MARB, roof=('pink_concrete', 'cherry_stairs', 'cherry_slab'), seal='pink' + g_, seal2='yellow' + g_, light=PEARL, fire='lamp', sides='candles', wax='pink_', ruin=0)
god('lucifara', T='night', T3='blood', style='gothic', gate='gothic', back=('facade',), statue=STONE, seal='red' + g_, seal2='black' + g_, glass='red' + g_, light=GLOW, soil=ASH, roof=BLACK, sides='graves')
god('taika', T='red', T3='gold', style='fort', gate='pylon', back=('pillars', 'sun'), rim='obelisks', floor=Q.floor_rings, statue=BRONZE, seal='orange' + g_, seal2='red' + g_, light=OCHRE, sides='arms', soil=('red_sand', 'red_sandstone'), plants=('dead_bush',))
god('mary_sue', T='plaster', T2='sand', T3='gold', style='classic', gate='arch', back=('books', ('halo', 12)), rim='lamps', floor=Q.floor_grid, statue=MARB, roof=DARKW, seal='white' + g_, seal2='yellow' + g_, light=OCHRE, sides='candles', shelf=('bookshelf', 'bookshelf', 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_2_occupied=false,slot_3_occupied=true,slot_4_occupied=true,slot_5_occupied=true]', 'bookshelf'), ruin=0)
god('savior', T='marble', T3='gold', style='gothic', gate='gothic', back=(('halo', 13), 'wings'), statue=SAND, roof=('gold_block', 'smooth_sandstone_stairs', 'smooth_sandstone_slab'), seal='yellow' + g_, seal2='white' + g_, glass='yellow' + g_, light=OCHRE, ruin=0, sides='stelae')
god('gokuka', T='blood', T3='patina', style='roots', gate='torii', torii='black_concrete', back=('trees', 'crystals'), rim='trees', floor=Q.floor_wild, statue=STONE, seal='red' + g_, seal2='magenta' + g_, light=GLOW, fire='soul', soil=('crimson_nylium', 'netherrack'), plants=('crimson_roots', 'crimson_fungus', 'warped_roots'), green='crimson_nylium', tree=('crimson_stem[axis=y]', 'nether_wart_block'), crystal=('red_nether_bricks', 'nether_wart_block', 'redstone_block', 'red' + g_), sides='graves')
god('merlinus', T='slate', T2='purple', T3='purple', style='gothic', gate='arch', back=('moon', 'spires', 'crystals'), floor=Q.floor_star, statue=STONE, roof=PURPLE, seal='purple' + g_, seal2='magenta' + g_, glass='purple' + g_, light=PEARL, fire='soul', sides='candles', wax='purple_')
god('enkou', T='sea', T3='bone', style='ribs', gate='ring', back=('waves', 'bones'), rim='ribs', floor=Q.floor_spiral, tall=26, statue=dict(ramp='patina', turn=1), seal='cyan' + g_, seal2='red' + g_, light=SEA, fire='lamp', soil=('gravel', 'stone'), plants=('dead_bush',), sides='pond', green='prismarine')
god('kurma', T='moss', T3='gold', style='crag', gate='crag', back=('crags', 'trees'), rim='trees', floor=Q.floor_wild, tall=26, statue=dict(ramp='stone', turn=1), seal='lime' + g_, seal2='yellow' + g_, light=VERD, cap='moss_block', sides='garden', rock='stone')
god('teia', T='ice', T3='gold', style='shard', gate='ring', back=('wings', ('halo', 13)), rim='shards', floor=Q.floor_star, statue=MARB, seal='light_blue' + g_, seal2='white' + g_, light=SEA, fire='end', crystal=('blue_ice', 'packed_ice', 'light_blue' + g_, 'white' + g_), feather=('white_concrete', 'light_blue_concrete', 'light_blue' + g_, 'white' + g_), sides='shards', soil=('snow_block', 'dirt'), plants=('snow[layers=2]',))
god('bahamut', T='sea', T2='marble', T3='marble', style='temple', gate='arch', back=('waves', 'pillars'), rim='columns', floor=Q.floor_spiral, statue=dict(ramp='stone', up=8, turn=3), tall=20, seal='blue' + g_, seal2='light_blue' + g_, light=SEA, fire='lamp', soil=('sand', 'sandstone'), plants=('dead_bush',), sides='pond', green='prismarine')
god('nun', T='ice', T2='sea', T3='patina', style='ribs', gate='ring', back=('waves', 'moon'), rim='shards', floor=Q.floor_spiral, statue=MARB, seal='light_blue' + g_, seal2='cyan' + g_, light=SEA, fire='lamp', crystal=('packed_ice', 'light_blue' + g_, 'cyan' + g_), sides='pond', soil=('sand', 'sandstone'), plants=('dead_bush',), green='prismarine')
god('arcana', T='purple', T2='night', T3='gold', style='classic', gate='arch', back=('curtain', ('halo', 14)), rim='obelisks', floor=Q.floor_star, statue=SAND, seal='purple' + g_, seal2='yellow' + g_, light=OCHRE, cloth=('purple_wool', 'magenta_wool', 'purple_concrete'), sides='stelae', fire='soul')
god('eomaia', T='moss', T3='bone', style='roots', gate='crag', back=('worldtree', 'crags'), rim='trees', floor=Q.floor_wild, statue=STONE, seal='lime' + g_, seal2='white' + g_, light=VERD, tree=('jungle_log[axis=y]', 'jungle_leaves'), cap='moss_block', sides='garden', soil=('podzol[snowy=false]', 'dirt'))
god('demiurgos', T='slate', T2='ice', T3='purple', style='shard', gate='ring', back=('wings', 'crystals'), rim='shards', floor=Q.floor_star, statue=STONE, seal='magenta' + g_, seal2='light_blue' + g_, light=PEARL, fire='end', crystal=('deepslate_tiles', 'amethyst_block', 'magenta' + g_, 'light_blue' + g_), feather=('deepslate_tiles', 'purpur_block', 'magenta_terracotta', 'purple' + g_), sides='shards')
god('hakyoku', T='night', T3='gold', style='fort', gate='pylon', back=('sun', 'pillars'), rim='columns', floor=Q.floor_rings, statue=dict(ramp='bronze'), seal='black' + g_, seal2='yellow' + g_, light=OCHRE, soil=ASH, sides='arms', ruin=.15)
god('shinra', T='moss', T2='stone', T3='blood', style='maya', gate='pylon', back=('trees', 'bones'), rim='obelisks', floor=Q.floor_wild, statue=STONE, seal='green' + g_, seal2='red' + g_, light=GLOW, tree=('mangrove_log[axis=y]', 'mangrove_leaves'), sides='garden', soil=('podzol[snowy=false]', 'dirt'))
god('ain_sof_aur', T='sand', T2='marble', T3='gold', style='batter', gate='pylon', back=(('halo', 17), 'sun'), rim='obelisks', floor=Q.floor_star, statue=MARB, seal='yellow' + g_, seal2='white' + g_, light=OCHRE, ruin=0, sides='stelae', soil=('sand', 'sandstone'), plants=('dead_bush',))
god('angra_mainyu', T='blood', T2='night', T3='bone', style='ribs', gate='crag', back=('eye', 'bones'), rim='ribs', floor=Q.floor_spiral, statue=dict(ramp='night'), seal='red' + g_, seal2='black' + g_, light=GLOW, soil=('soul_soil', 'soul_sand'), plants=('crimson_roots',), sides='graves', fire='soul')
god('magna_mater', T='mud', T2='coral', T3='pink', style='roots', gate='crag', back=('worldtree', ('halo', 12)), rim='trees', floor=Q.floor_wild, statue=SAND, seal='pink' + g_, seal2='orange' + g_, light=OCHRE, tree=('mangrove_log[axis=y]', ('flowering_azalea_leaves', 'azalea_leaves')), sides='pond', green='moss_block')
god('ouroboros', T='patina', T2='sand', T3='gold', style='maya', gate='ring', back=('serpent', ('halo', 17)), rim='columns', floor=Q.floor_spiral, statue=MARB, seal='green' + g_, seal2='yellow' + g_, light=VERD, sides='stelae')
god('yggdrasil', T='moss', T2='wood', T3='gold', style='roots', gate='crag', back=('worldtree', 'trees'), rim='trees', floor=Q.floor_wild, statue=dict(ramp='sand'), seal='lime' + g_, seal2='yellow' + g_, light=OCHRE, sides='garden')
god('miyohime', T='plaster', T2='blood', T3='gold', style='temple', gate='torii', back=('pagoda', 'trees'), rim='lamps', floor=Q.floor_rings, statue=MARB, tree=CHERRY, seal='white' + g_, seal2='pink' + g_, light=PEARL, sides='pond', green='grass_block[snowy=false]', plants=('pink_petals[facing=north,flower_amount=4]', 'pink_tulip', 'short_grass'), T4='plaster')
god('innocence', T='ice', T3='marble', style='classic', gate='arch', back=(('halo', 15), 'pillars'), rim='columns', floor=Q.floor_rings, statue=MARB, seal='white' + g_, seal2='white' + g_, light=PEARL, ruin=0, fire='end', sides='candles', wax='white_', soil=('snow_block', 'calcite'), plants=('snow[layers=1]',))
god('brutality', T='red', T2='blood', T3='night', style='batter', gate='pylon', back=('swords', 'bones'), rim='obelisks', floor=Q.floor_grid, statue=dict(ramp='night'), seal='red' + g_, seal2='orange' + g_, light=GLOW, sides='arms', blade=('netherite_block', 'polished_blackstone', 'gray_concrete', 'light_gray_concrete'), hilt=('red_wool', 'polished_blackstone'), soil=('red_sand', 'red_sandstone'), plants=('dead_bush',))
god('cursed_love', T='purple', T2='night', T3='pink', style='gothic', gate='gothic', back=('curtain', 'crystals'), floor=Q.floor_star, statue=STONE, roof=PURPLE, seal='magenta' + g_, seal2='pink' + g_, glass='magenta' + g_, light=PEARL, fire='soul', cloth=('magenta_wool', 'pink_wool', 'purple_wool'), crystal=('crying_obsidian', 'magenta_concrete', 'pink' + g_), sides='graves', soil=ASH)
god('relentless_research', T='stone', T2='copper', T3='patina', style='works', gate='works', back=('books', 'stacks'), rim='pipes', floor=Q.floor_grid, statue=PATINA, seal='light_blue' + g_, seal2='lime' + g_, light=SEA, fire='lamp', glass='light_blue' + g_, sides='works', shelf=('bookshelf', 'iron_block', 'bookshelf', 'waxed_oxidized_copper'), metal=('waxed_weathered_cut_copper', 'waxed_oxidized_cut_copper', 'waxed_weathered_copper'))
god('forbidden_arcana', T='night', T2='purple', T3='purple', style='shard', gate='ring', back=('eye', 'moon', 'crystals'), rim='shards', floor=Q.floor_star, statue=dict(ramp='stone'), seal='purple' + g_, seal2='black' + g_, light=PEARL, fire='soul', crystal=('obsidian', 'crying_obsidian', 'amethyst_block', 'purple' + g_), sides='candles', wax='purple_', soil=ASH)
god('fallen_savior', T='stone', T2='night', T3='blood', style='gothic', gate='gothic', back=('facade', 'swords'), rim='columns', ruin=.65, statue=dict(ramp='marble'), seal='gray' + g_, seal2='red' + g_, glass='gray' + g_, light=GLOW, fire='soul', soil=ASH, sides='graves')
god('sweet_pact', T='pink', T2='marble', T3='gold', style='classic', gate='arch', back=('curtain', 'trees'), rim='lamps', floor=Q.floor_star, statue=MARB, roof=('cherry_planks', 'cherry_stairs', 'cherry_slab'), tree=CHERRY, seal='pink' + g_, seal2='white' + g_, light=PEARL, cloth=('pink_wool', 'white_wool', 'magenta_wool'), ruin=0, sides='garden', plants=('pink_petals[facing=north,flower_amount=4]', 'pink_tulip', 'allium'), green='grass_block[snowy=false]')
