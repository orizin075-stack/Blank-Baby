"""python3 mend_castle.py <citadel template dir>: (r113) the ways the royal castle lacked (walk_back.py's walk, on the capital's own coordinates).
The spiral down to the three floors under the keep had no way in or out of its own: its door gave on the throne hall's back wall, and one came
down it only by a fall. A stair now goes down behind the curtain of the throne, through the dais, to that door. The roofs and leads one could step
down to and not leave get a step at the parapet."""
import sys
import template_io

OPEN = [(0, y, -37) for y in (75, 76, 77)] + [(0, y, -36) for y in (76, 77)] + [(0, 77, -35)]          # through the wall, then up through the dais
STAIR = [((0, 75, -36), 'minecraft:quartz_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'), ((0, 76, -35), 'minecraft:quartz_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'),
         ((0, 77, -34), 'minecraft:quartz_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]')]
UP = 'minecraft:%s_stairs[facing=%s,half=bottom,shape=straight,waterlogged=false]'
# two floors one dropped into: the old vault from its north door, the drowned empire from the seal's hall
STAIR += [((x, 54, -34), 'minecraft:polished_blackstone') for x in (-1, 0, 1)] + [((x, 55, -34), UP % ('polished_blackstone', 'north')) for x in (-1, 0, 1)] + [((x, 54, -33), UP % ('polished_blackstone', 'north')) for x in (-1, 0, 1)]
STAIR += [((x, 18, 26), 'minecraft:polished_blackstone') for x in range(-2, 3)] + [((x, 19, 26), UP % ('polished_blackstone', 'north')) for x in range(-2, 3)] + [((x, 18, 27), UP % ('polished_blackstone', 'north')) for x in range(-2, 3)]
STEPS = [(-48, 91, 14), (44, 91, -2), (46, 91, 40), (-58, 91, 41), (-19, 123, -70), (-7, 123, -44), (19, 123, -70), (-7, 123, -82), (44, 91, 65), (-44, 91, 65), (46, 91, 16)]
STEPS += [(-x, y, z) for x, y, z in STEPS if (-x, y, z) not in STEPS]


def edits(get):
    """[(place, state)]: get(x, y, z) -> the state there or None."""
    out = [(p, 'minecraft:air') for p in OPEN] + STAIR
    for x, y, z in STEPS:
        here, under, over = get(x, y, z), get(x, y - 1, z), get(x, y + 1, z)
        if (here or 'minecraft:air').split('[')[0] in ('minecraft:air', 'minecraft:light', 'minecraft:cave_air') and under and 'air' not in under.split('[')[0].split(':')[1].split('_') and (over or 'minecraft:air').split('[')[0] in ('minecraft:air', 'minecraft:light'):
            out.append(((x, y, z), 'minecraft:smooth_quartz'))
    return out


if __name__ == '__main__':
    t = template_io.Template(sys.argv[1]); E = edits(t.get)
    for p, s in E: t.set(*p, s)
    t.save(sys.argv[1]); print(len(E), 'cells')
