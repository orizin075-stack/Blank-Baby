"""hang.py <template dir> [report.json]: stonework of the capital hanging one block over the ground set down on it (r85, the
user: "いや城の残骸とかも残ってる 色々おかしい修正").

The capital as first generated has pillars and buttresses standing out from its walls and gatehouses (polished deepslate,
stone bricks, three to nine wide, up to thirty-three high) that stop one block short of the grass: touching the wall only
at a corner, or not at all, they hang in the air over a slot a block high. Looked at from the field they read as the
broken-off pieces of something.

A piece is the stone touching its own faces (not corners) that does not reach the ground; one whose lowest blocks are one
above the ground (the ground at the capital's level, the block under it open) and that is a real piece of masonry (twenty
blocks or more, not a lamp, a banner, a pot or a fence) gets the slot under it filled with its own lowest block; a tree
hanging so gets its trunk set down the same way; a lone iron bar or cobweb hanging in the air (the outer belt's rubble,
rubble.py) goes.
"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import template_io

HALF = 640
GROUND = template_io.GROUND
NONSOLID = ('air', 'cave_air', 'water', 'lava', 'light', 'short_grass', 'grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'vine',
            'bubble_column', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant')
SOIL = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'dirt_path', 'stone', 'gravel', 'sand', 'rooted_dirt', 'mud')
LIGHT = ('lantern', 'torch', 'wool', 'banner', 'potted', 'flower_pot', 'fence', 'chain', 'leaves', 'carpet', 'button', 'sign', 'bars')
MIN, LIMIT = 20, 4000


def name(st):
    return None if st is None else st.split('[')[0].split(':')[-1]


def main():
    folder = sys.argv[1]
    t = template_io.Template(folder)
    solid_cache = {}

    def solid(x, y, z):
        s = t.get(x, y, z)
        r = solid_cache.get(s)
        if r is None:
            n = name(s)
            r = solid_cache[s] = n is not None and n not in NONSOLID
        return r

    seen = set()
    stats = collections.Counter()
    for x in range(-HALF, HALF):
        for z in range(-HALF, HALF):
            if (x, GROUND + 2, z) in seen or name(t.get(x, GROUND + 1, z)) not in ('air', 'cave_air') \
                    or name(t.get(x, GROUND, z)) not in SOIL or not solid(x, GROUND + 2, z):
                continue
            # the piece over the slot, its own faces touching
            piece, todo, grounded = {(x, GROUND + 2, z)}, [(x, GROUND + 2, z)], False
            while todo and not grounded and len(piece) < LIMIT:
                px, py, pz = todo.pop()
                for q in ((px + 1, py, pz), (px - 1, py, pz), (px, py + 1, pz), (px, py - 1, pz), (px, py, pz + 1), (px, py, pz - 1)):
                    if q in piece or not (-HALF <= q[0] < HALF and -HALF <= q[2] < HALF) or not solid(*q):
                        continue
                    if q[1] <= GROUND + 1:
                        grounded = True
                        break
                    piece.add(q)
                    todo.append(q)
            seen |= piece
            if grounded or len(piece) >= LIMIT:
                continue
            kinds = collections.Counter(name(t.get(*p)) for p in piece)
            if set(kinds) <= {'iron_bars', 'cobweb'}:
                for p in piece:
                    t.set(*p, 'minecraft:air')
                    stats['rubble'] += 1
                continue
            if any(k.endswith('_log') for k in kinds) and min(p[1] for p in piece) == GROUND + 2:
                stats['trees'] += 1
                for px, py, pz in piece:
                    st = t.get(px, py, pz)
                    if py == GROUND + 2 and name(st).endswith('_log') and name(t.get(px, GROUND + 1, pz)) in ('air', 'cave_air'):
                        t.set(px, GROUND + 1, pz, st)
                        stats['trunk'] += 1
                continue
            masonry = sum(v for k, v in kinds.items() if not any(w in k for w in LIGHT))
            if masonry < MIN or min(p[1] for p in piece) != GROUND + 2:
                stats['left'] += 1
                continue
            stats['pieces'] += 1
            for px, py, pz in piece:
                if py == GROUND + 2 and name(t.get(px, GROUND + 1, pz)) in ('air', 'cave_air') and name(t.get(px, GROUND, pz)) in SOIL:
                    st = t.get(px, py, pz)
                    if any(w in name(st) for w in LIGHT):
                        continue
                    t.set(px, GROUND + 1, pz, st)
                    stats['blocks'] += 1
                    stats[name(st)] += 1
    t.save()
    print(json.dumps(stats))
    if len(sys.argv) > 2:
        json.dump(stats, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
