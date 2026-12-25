"""python3 chests.py <template dir> [<another>]: how many chests and barrels the capital has, ring by ring, and what lies in them (r114: "宝箱は無くさないで")."""
import collections, sys
import anvil, template_io

RINGS = ((100, 'castle'), (131, 'ward wall'), (285, 'town'), (322, 'town wall'), (398, 'belt'), (9999, 'fortress'))


def count(folder):
    t = template_io.Template(folder) if isinstance(folder, str) else folder
    n, s, items, what = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    for (cx, cz) in t.index:
        for be in t.chunk(cx, cz).get('block_entities') or []:
            k = str(anvil.val(be['id'])).split(':')[-1]
            if k not in ('chest', 'barrel', 'trapped_chest'):
                continue
            x, z, y = anvil.val(be['x']), anvil.val(be['z']), anvil.val(be['y'])
            r = next(w for m, w in RINGS if max(abs(x), abs(z)) < m) + (' below' if y < 62 else '')
            L = anvil.val(be['Items']) if 'Items' in be else []
            L = L[1] if isinstance(L, tuple) else L
            hop = (t.get(x, y - 1, z) or '').startswith('minecraft:hopper')
            n[(r, 'gun feed' if hop else 'empty' if not len(L) and 'LootTable' not in be else 'chest')] += 1
            for i in L:
                i = anvil.val(i)
                s[r] += 1
                items[str(anvil.val(i['id']))] += int(anvil.val(i.get('count', i.get('Count', 1))))
    return n, s, items


if __name__ == '__main__':
    A = [count(f) for f in sys.argv[1:3]]
    for k in sorted(set().union(*[a[0] for a in A])):
        print('%-16s %-9s' % k, *['%6d' % a[0][k] for a in A])
    for k in sorted(set().union(*[a[1] for a in A])):
        print('stacks %-19s' % k, *['%6d' % a[1][k] for a in A])
    if len(A) > 1:
        a, b = A[0][2], A[1][2]
        print('fewer than before:', sorted(((k, a[k], b[k]) for k in a if b[k] < a[k]), key=lambda q: q[2] - q[1])[:60])
        print('kinds', len(a), len(b), 'gone', [k for k in a if not b[k]])
