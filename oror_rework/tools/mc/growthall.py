"""growthall.py <structure dir> [country...]: every plan of the ten countries (r113), checked on foot as it is written: structure/growth/<country>/<plan>.nbt."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import growthgen as G  # noqa: E402
import grandlook, grandmarks, townlook, squares, mineplan  # noqa: E402

if __name__ == '__main__':
    out = sys.argv[1]; bad = 0
    for n in sys.argv[2:] or grandlook.LAND:
        P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); rows = []
        for b, left in townlook.TOWNS[n](P):
            note = []
            if left and b.nm != 'bastion':
                note.append('not in: ' + ', '.join(left))
            if b.start and b.nm not in ('gate',):
                R = b.reach(); top = max(y for _x, y, _z in R)
                if b.nm in ('tower', 'bastion') and top < {'tower': 15, 'bastion': 10}[b.nm]:
                    note.append('its top is not reached (%d)' % top)
                for (x, y, z), s in b.g.c.items():
                    if s.startswith(('minecraft:chest', 'minecraft:barrel')) and not any((x + dx, y + dy, z + dz) in R for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)) and b.nm != 'tower':
                        note.append('a chest out of reach at %d,%d,%d' % (x, y, z))
            rows.append((b.nm, b.p.save(out), note))
        for p in (squares.square(P), (G.pen if P['dark'] else G.field)(P), grandlook.ALL[n](P)) + (() if P['dark'] else (mineplan.mine(P),)):
            rows.append((p.n, p.save(out), []))
            if p.n == 'keep':
                import json
                m, wrong, _ = grandmarks.marks(p); rows[-1][2].extend(wrong); json.dump(m, open(os.path.join(out, 'growth', n, 'keep.json'), 'w'), separators=(',', ':'))
                if len(m['posts']) < 4 or not m['gate'] or not m['throne']:
                    rows[-1][2].append('marks: %s' % {k: len(v or ()) for k, v in m.items()})
        print(n, ' '.join('%s %dx%dx%d' % (q[0], *q[1][:3]) for q in rows)); [print('   ', q[0], '; '.join(q[2])) for q in rows if q[2]]; bad += sum(1 for q in rows if q[2])
    print('to look at:', bad)
