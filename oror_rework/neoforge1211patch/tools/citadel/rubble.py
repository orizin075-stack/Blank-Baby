"""rubble.py <template dir> [report.json]: the castle rubble strewn over the capital's outer belt taken away (r85, the user:
"いや城の残骸とかも残ってる 色々おかしい修正", seen in and round the capital, in new worlds and old ones).

The template (from the original map) has some two thousand little heaps of the castle's stone lying in the fields and
meadows of its outer belt (480 blocks and more from the castle, on every side): a stub of deepslate bricks, obsidian or
crying obsidian sunk up to five blocks into the ground with polished deepslate, iron bars or pointed dripstone on top,
honey blocks, polished blackstone bricks, tuff and cobblestone mounds up to eleven across, cobwebs; with them, gravel
strewn on the grass in ones, twos and threes, and some two hundred open trenches a block wide, six long and three deep.
None of them belongs to anything; from the ground they read as a building torn down and left.

A heap is a group of touching blocks (corners too) that are not ground, plant or water, under 400 blocks, made of nothing
but those materials, lying wholly in the belt; anything of the kingdom's own (the belt's towers, forts, walls, its
windmills, farms, wells, lamps, camps) is a bigger group or has other materials and stays as it is. A heap's blocks above
the ground go (air), at the ground's level they become grass, below it dirt. Gravel lying on the grass (a group of up to
six) goes; a trench (open from the ground's level down to dirt, a group of up to twelve columns with grass round it) is
filled with dirt under grass.
"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage
import template_io

HALF = 640
BELT = 470                   # look from here outward (heaps lie from 480)
Y0, Y1 = 56, 75
GROUND = template_io.GROUND
MAX = 400
RUBBLE = {'deepslate_bricks', 'cracked_deepslate_bricks', 'obsidian', 'crying_obsidian', 'polished_deepslate', 'tuff', 'cobweb',
          'honey_block', 'iron_bars', 'pointed_dripstone', 'polished_blackstone_bricks', 'cracked_polished_blackstone_bricks',
          'cobblestone', 'stone_bricks'}
OPEN = {'air', 'cave_air', 'light', 'stone', 'dirt', 'grass_block', 'gravel', 'sand', 'water', 'coarse_dirt', 'podzol', 'short_grass',
        'tall_grass', 'grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy',
        'blue_orchid', 'lily_of_the_valley', 'bedrock', 'clay', 'rooted_dirt', 'moss_carpet'}


def name(st):
    return None if st is None else st.split('[')[0].split(':')[-1]


def main():
    folder = sys.argv[1]
    t = template_io.Template(folder)
    W = 2 * HALF
    keys, kid = [], {}
    arr = np.zeros((W, Y1 - Y0 + 1, W), np.uint16)
    xs = np.arange(-HALF, HALF)
    cheb = np.maximum(np.abs(xs)[:, None], np.abs(xs)[None, :])
    for x in range(-HALF, HALF):
        for z in range(-HALF, HALF):
            if cheb[x + HALF, z + HALF] < BELT:
                continue
            for y in range(Y0, Y1 + 1):
                s = t.get(x, y, z)
                i = kid.get(s)
                if i is None:
                    i = kid[s] = len(keys)
                    keys.append(s)
                arr[x + HALF, y - Y0, z + HALF] = i
    nm = [name(s) for s in keys]
    built = np.array([n is not None and not (n in OPEN or n.endswith(('_leaves', '_log', '_tulip', '_sapling'))) for n in nm])
    rub = np.array([n in RUBBLE for n in nm])
    b = built[arr]
    lab, n = ndimage.label(b, structure=np.ones((3, 3, 3)))
    size = np.bincount(lab.ravel(), minlength=n + 1)
    other = np.bincount(lab.ravel(), weights=(b & ~rub[arr]).ravel(), minlength=n + 1)
    inner = np.bincount(lab.ravel(), weights=np.broadcast_to((cheb < 480)[:, None, :], b.shape).ravel(), minlength=n + 1)
    pick = (size < MAX) & (other == 0) & (inner == 0)
    pick[0] = False
    X, Y, Z = np.nonzero(pick[lab])
    stats = collections.Counter()
    heaps = set()
    for x, y, z in zip(X, Y, Z):
        wx, wy, wz = int(x) - HALF, int(y) + Y0, int(z) - HALF
        new = 'minecraft:air' if wy > GROUND else 'minecraft:grass_block[snowy=false]' if wy == GROUND else 'minecraft:dirt'
        stats[nm[arr[x, y, z]]] += 1
        heaps.add(int(lab[x, y, z]))
        t.set(wx, wy, wz, new)
    # gravel on the grass and open trenches, column by column
    gravel = np.zeros((W, W), bool)
    pit = np.zeros((W, W), bool)
    for x in range(-HALF, HALF):
        for z in range(-HALF, HALF):
            if cheb[x + HALF, z + HALF] < 480:
                continue
            g, a = name(t.get(x, GROUND, z)), name(t.get(x, GROUND + 1, z))
            if a == 'gravel' and g == 'grass_block' and name(t.get(x, GROUND + 2, z)) == 'air':
                gravel[x + HALF, z + HALF] = True
            elif g == 'air' and name(t.get(x, GROUND - 1, z)) == 'air' and name(t.get(x, GROUND - 2, z)) == 'air' \
                    and name(t.get(x, GROUND - 3, z)) == 'dirt':
                pit[x + HALF, z + HALF] = True
    eight = np.ones((3, 3))
    pl, pn = ndimage.label(pit, structure=eight)
    psize = np.bincount(pl.ravel(), minlength=pn + 1)
    ring = ndimage.binary_dilation(pit, structure=eight) & ~pit
    pits = 0
    filled = np.zeros((W, W), bool)
    for i, sl in enumerate(ndimage.find_objects(pl), 1):
        if psize[i] > 12:
            continue
        x0, x1 = max(sl[0].start - 1, 0), min(sl[0].stop + 1, W)
        z0, z1 = max(sl[1].start - 1, 0), min(sl[1].stop + 1, W)
        edge = [(x, z) for x in range(x0, x1) for z in range(z0, z1) if ring[x, z] and
                ndimage.binary_dilation(pl[x0:x1, z0:z1] == i, structure=eight)[x - x0, z - z0]]
        if not all(name(t.get(x - HALF, GROUND, z - HALF)) == 'grass_block' for x, z in edge):
            continue
        pits += 1
        for x in range(sl[0].start, sl[0].stop):
            for z in range(sl[1].start, sl[1].stop):
                if pl[x, z] == i:
                    for y in (GROUND - 2, GROUND - 1):
                        t.set(x - HALF, y, z - HALF, 'minecraft:dirt')
                    t.set(x - HALF, GROUND, z - HALF, 'minecraft:grass_block[snowy=false]')
                    filled[x, z] = name(t.get(x - HALF, GROUND + 1, z - HALF)) == 'gravel'
                    stats['trench column'] += 1
    gravel |= filled
    gl, gn = ndimage.label(gravel, structure=eight)
    gsize = np.bincount(gl.ravel(), minlength=gn + 1)
    for x, z in zip(*np.nonzero((gsize[gl] <= 6) & gravel)):
        t.set(int(x) - HALF, GROUND + 1, int(z) - HALF, 'minecraft:air')
        stats['gravel'] += 1
    t.save()
    report = {'heaps': len(heaps), 'blocks': int(len(X)), 'trenches': pits, 'by_block': dict(stats.most_common())}
    print(json.dumps(report, ensure_ascii=False))
    if len(sys.argv) > 2:
        json.dump(report, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
