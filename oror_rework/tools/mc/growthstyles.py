"""growthstyles.py: the countries (r113; the user: "城や建物は国や地域ごとにレパートリーを"): the wood, stone and roofs of each land. What is built of them: grand_*.py, houses_*.py, squares.py; growthall.py writes them all; realm/Style.java says whose land is which."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import growthgen as G  # noqa: E402
from growthgen import Plan, M, K, cells, stair, slab, lantern, AIR, OPP, S  # noqa: E402




# ================================================================================================ the lands
def land(first, /, **k):
    d = dict(first); d.update(k); return d


beam = lambda w: (lambda a: w + '[axis=%s]' % a)
WA = land(G.FOLK, dir='folk_wa', base=('stone', 'andesite', 'cobblestone', 'polished_andesite'), wall='white_concrete', post='dark_oak_log[axis=y]', log='dark_oak_log', beam=beam('stripped_dark_oak_log'), plank='spruce_planks',
          floor='bamboo_planks', trim='polished_andesite', roof='deepslate_tiles', roofst='deepslate_tile_stairs', roofslab='deepslate_tile_slab', glass='white_stained_glass_pane', fence='dark_oak_fence', door='spruce_door',
          slab='dark_oak_slab', st='dark_oak_stairs', trap='spruce_trapdoor', wool=('blue', 'white', 'blue', 'brown'), bed='white', stone='polished_andesite', stonest='andesite_stairs', stoneslab='andesite_slab',
          stonewall='andesite_wall', path='gravel', banner='blue_wool')
# the court of Heian: pale cypress as it is, white plaster, bark on the roofs; vermilion for what is the emperor's
HEIAN = land(G.FOLK, dir='folk_heian', base=('polished_andesite', 'smooth_stone', 'stone', 'polished_andesite'), wall='white_concrete', post='stripped_oak_log[axis=y]', log='stripped_oak_log', beam=beam('stripped_oak_log'), plank='oak_planks',
             floor='birch_planks', trim='smooth_stone', roof='spruce_planks', roofst='spruce_stairs', roofslab='spruce_slab', glass='white_stained_glass_pane', fence='oak_fence', door='birch_door',
             slab='oak_slab', st='oak_stairs', trap='dark_oak_trapdoor', wool=('purple', 'white', 'red', 'green'), bed='purple', stone='polished_andesite', stonest='polished_andesite_stairs', stoneslab='polished_andesite_slab',
             stonewall='andesite_wall', path='gravel', banner='purple_wool', finial='gold_block')
KARA = land(G.FOLK, dir='folk_kara', base=('stone_bricks', 'polished_andesite', 'stone_bricks', 'stone'), wall='red_concrete', post='stripped_mangrove_log[axis=y]', log='stripped_mangrove_log', beam=beam('green_glazed_terracotta') if False else (lambda a: 'cyan_terracotta'),
            plank='mangrove_planks', floor='polished_granite', trim='stone_bricks', roof='bamboo_mosaic', roofst='bamboo_mosaic_stairs', roofslab='bamboo_mosaic_slab', glass='yellow_stained_glass_pane', fence='mangrove_fence', door='mangrove_door',
            slab='mangrove_slab', st='mangrove_stairs', trap='mangrove_trapdoor', wool=('red', 'yellow', 'orange', 'white'), bed='red', stone='polished_diorite', stonest='polished_diorite_stairs', stoneslab='polished_diorite_slab',
            stonewall='diorite_wall', path='stone_bricks', banner='yellow_wool', finial='gold_block')
SAND = land(G.FOLK, dir='folk_sand', base=('sandstone', 'smooth_sandstone', 'cut_sandstone', 'sandstone'), wall='smooth_sandstone', post='chiseled_sandstone', log='stripped_jungle_log', beam=beam('stripped_jungle_log'),
            plank='jungle_planks', floor='terracotta', trim='cut_sandstone', roof='smooth_sandstone', roofst='smooth_sandstone_stairs', roofslab='smooth_sandstone_slab', glass='orange_stained_glass_pane', fence='jungle_fence',
            door='jungle_door', slab='jungle_slab', st='jungle_stairs', trap='jungle_trapdoor', wool=('orange', 'red', 'yellow', 'cyan'), bed='orange', stone='cut_sandstone', stonest='sandstone_stairs', stoneslab='sandstone_slab',
            stonewall='sandstone_wall', path='smooth_sandstone', banner='orange_wool', dome=('prismarine_bricks', 'dark_prismarine'))
TERRA = land(G.FOLK, dir='folk_terra', base=('packed_mud', 'packed_mud', 'mud_bricks', 'packed_mud'), wall='orange_terracotta', post='stripped_acacia_log[axis=y]', log='stripped_acacia_log', beam=beam('stripped_acacia_log'),
             plank='acacia_planks', floor='acacia_planks', trim='cut_red_sandstone', roof='red_terracotta', roofst='red_sandstone_stairs', roofslab='red_sandstone_slab', glass='yellow_stained_glass_pane', fence='acacia_fence',
             door='acacia_door', slab='acacia_slab', st='acacia_stairs', trap='acacia_trapdoor', wool=('yellow', 'red', 'orange', 'brown'), bed='yellow', stone='cut_red_sandstone', stonest='red_sandstone_stairs',
             stoneslab='red_sandstone_slab', stonewall='red_sandstone_wall', path='packed_mud', banner='yellow_wool')
SNOW = land(G.FOLK, dir='folk_snow', base=('stone_bricks', 'cobblestone', 'stone', 'stone_bricks'), wall='spruce_planks', post='spruce_log[axis=y]', log='spruce_log', beam=beam('stripped_spruce_log'), plank='spruce_planks',
            floor='spruce_planks', trim='stone_bricks', roof='polished_diorite', roofst='polished_diorite_stairs', roofslab='polished_diorite_slab', glass='light_blue_stained_glass_pane', fence='spruce_fence', door='spruce_door',
            slab='spruce_slab', st='spruce_stairs', trap='spruce_trapdoor', wool=('blue', 'white', 'light_blue', 'gray'), bed='blue', path='cobblestone', banner='blue_wool')
JUNGLE = land(G.FOLK, dir='folk_jungle', base=('mossy_cobblestone', 'mossy_stone_bricks', 'cobblestone', 'mud_bricks'), wall='bamboo_planks', post='jungle_log[axis=y]', log='jungle_log', beam=beam('stripped_jungle_log'),
              plank='bamboo_planks', floor='jungle_planks', trim='mossy_stone_bricks', roof='mangrove_planks', roofst='mangrove_stairs', roofslab='mangrove_slab', glass='lime_stained_glass_pane', fence='jungle_fence',
              door='bamboo_door', slab='bamboo_slab', st='bamboo_stairs', trap='bamboo_trapdoor', wool=('green', 'lime', 'yellow', 'brown'), bed='green', stone='mossy_stone_bricks', stonest='mossy_stone_brick_stairs',
              stoneslab='mossy_stone_brick_slab', stonewall='mossy_cobblestone_wall', path='packed_mud', banner='green_wool')
ASH = land(G.DARK, dir='dark_ash', dark=True, base=('blackstone', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks', 'basalt[axis=y]'), wall='mangrove_planks', post='mangrove_log[axis=y]', log='mangrove_log',
           beam=beam('stripped_mangrove_log'), plank='mangrove_planks', floor='mangrove_planks', trim='polished_blackstone_bricks', roof='red_nether_bricks', roofst='red_nether_brick_stairs', roofslab='red_nether_brick_slab',
           fence='mangrove_fence', door='mangrove_door', slab='mangrove_slab', st='mangrove_stairs', trap='mangrove_trapdoor', wool=('red', 'black', 'orange', 'gray'), bed='red', lamp='lantern', stone='polished_blackstone_bricks',
           stonest='polished_blackstone_brick_stairs', stoneslab='polished_blackstone_brick_slab', stonewall='polished_blackstone_brick_wall', path='blackstone', banner='red_wool', cones=('red_nether_bricks', 'polished_blackstone'))
ICE = land(G.DARK, dir='dark_ice', dark=True, base=('deepslate_bricks', 'cracked_deepslate_bricks', 'cobbled_deepslate', 'deepslate_tiles'), wall='spruce_planks', post='stripped_spruce_log[axis=y]', log='spruce_log', beam=beam('stripped_spruce_log'),
           plank='spruce_planks', floor='spruce_planks', trim='deepslate_tiles', roof='dark_prismarine', roofst='dark_prismarine_stairs', roofslab='dark_prismarine_slab', fence='spruce_fence', door='spruce_door', slab='spruce_slab',
           st='spruce_stairs', trap='spruce_trapdoor', wool=('light_blue', 'cyan', 'gray', 'black'), bed='cyan', path='snow_block', banner='cyan_wool', cones=('blue_ice', 'packed_ice'))




LANDS = (WA, HEIAN, KARA, SAND, TERRA, SNOW, JUNGLE, ASH, ICE)
