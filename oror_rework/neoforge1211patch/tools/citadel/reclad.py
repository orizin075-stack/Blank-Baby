"""reclad.py <template dir> [<inner> <outer>]: (r114) the capital's outermost wall (452 to 500 from the middle), the forts before it and the halls behind it in grey stone, their form and their hundred guns as they are: the black brick becomes stone brick, the buttresses andesite, and a
mason goes over it by the rules of the new castles (tools/mc/grandkit.py dress): lintels, brackets under what juts out, blind windows in the bare walls between the buttresses. Grey without, white within: the fortress, then the town."""
import os, re, sys, json, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', '..', 'tools', 'mc')]
import template_io

FULL = {'polished_blackstone_bricks': '#wall', 'cracked_polished_blackstone_bricks': '#wall', 'deepslate_bricks': '#wall', 'polished_blackstone': '#trim', 'polished_deepslate': '#trim', 'gilded_blackstone': '#trim', 'stone_bricks': '#trim', 'chiseled_polished_blackstone': '#trim'}
PART = {'polished_blackstone_brick': '#wall', 'deepslate_brick': '#wall', 'polished_blackstone': '#trim', 'polished_deepslate': '#trim', 'stone_brick': '#trim', 'blackstone': '#wall'}
AIR = ('minecraft:air', 'minecraft:cave_air')


def has(s, k, d):
    m = re.search(k + r'=(\w+)', s); return m[1] if m else d


def raw(s):
    n = s.split('[')[0].split(':')[1]
    if n in FULL: return FULL[n]
    for tail in ('_stairs', '_slab', '_wall'):
        r = PART.get(n[:-len(tail)]) if n.endswith(tail) else None
        if not r: continue
        if tail == '_stairs': f, h, q = (has(s, k, d) for k, d in (('facing', 'north'), ('half', 'bottom'), ('shape', 'straight'))); return '%s|st|%s|%s' % (r, f, h) if q == 'straight' else None
        if tail == '_slab': y = has(s, 'type', 'bottom'); return r if y == 'double' else '%s|sb|%s' % (r, y)
        return r + '|wl'
    return None


def side(a):
    folder, x0, x1, z0, z1 = a; from grandkit import Castle, AIR as A
    t = template_io.Template(folder); was = {}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(65, 125):
                s = t.get(x, y, z)
                if s and s not in AIR: was[(x, y, z)] = s
    # the corner forts stand on a hill of obsidian, eleven high and black: what one sees of it is masonry too, the core stays
    black = [p for p, s in was.items() if s in ('minecraft:obsidian', 'minecraft:crying_obsidian') and any((t.get(p[0] + dx, p[1] + dy, p[2] + dz) or AIR[0]) in AIR for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)))]
    k = Castle('outer', dict(dir='royal', lamp='lantern', wool='blue', dark=False, banner='blue_wool'), 7, work='lintel bracket blind', fine='wall', niche=(None, None), wall=('stone_bricks', dict()), trim=('polished_andesite', dict()), glass=('iron_bars', dict()))
    g = k.g
    for p, s in was.items(): g.c[p] = (None if max(abs(p[0]), abs(p[2])) < 452 and ':stone_brick' in s else raw(s)) or s      # (the farm belt's own buildings are of grey stone already)
    for p in black: g.c[p] = '#wall'
    for x in range(x0 - 3, x1 + 4):
        for z in range(z0 - 3, z1 + 4): k.floors[(x, z)] = 65
    k.dress_done = False; k.paint(); k.turn_corners(); out = []
    for p, s in g.c.items():
        s = 'minecraft:air' if s == A else s if ':' in s.split('[')[0] else 'minecraft:' + s; o = was.get(p, 'minecraft:air')
        if s.endswith('_wall') and o.split('[')[0].endswith('_wall'): s = s + ('[' + o.split('[')[1] if '[' in o else '')
        if s != o: out.append((p, s))
    return out


def main():
    f = sys.argv[1]; a, b = (int(q) for q in sys.argv[2:4]) if len(sys.argv) > 3 else (398, 640); J = []
    for s in (-1, 1):                                                   # in pieces, each to the wall's whole depth
        lo, hi = (a, b) if s > 0 else (-b, -a)
        J += [(f, x, min(b, x + 249), lo, hi) for x in range(-b, b + 1, 250)]; J += [(f, lo, hi, z, min(a - 1, z + 249)) for z in range(-a + 1, a, 250)]
    t = template_io.Template(f); be = {(x, y, z) for x, y, z, _ in t.block_entities_in(-b, b, 60, 130, -b, b) if max(abs(x), abs(z)) >= a}; n = 0; t0 = time.time()
    with Pool(4) as pool:
        for out in pool.imap_unordered(side, J):
            for p, s in out:
                if p not in be: t.set(*p, s); n += 1
    print(json.dumps({'changed': n, 'chunks saved': t.save(f), 'seconds': round(time.time() - t0)}))


if __name__ == '__main__':
    main()
