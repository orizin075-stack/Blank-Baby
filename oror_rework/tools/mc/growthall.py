"""growthall.py <structure dir> [country...]: every plan of the ten countries (r113), checked on foot as it is written: structure/growth/<country>/<plan>.nbt."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import growthgen as G  # noqa: E402
import battery, dyes, gardens, grandlook, great, rows as blocks, grandmarks, townlook, squares, mineplan, nooks, shops, spans  # noqa: E402

def country(a):
    """All of one country's plans; what is said about them."""
    out, n = a; say, bad = [], 0; P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); rows = []
    for b, left in list(townlook.TOWNS[n](P)) + shops.shops(P):
        note = []
        if left and b.nm != 'bastion': note.append('not in: ' + ', '.join(left))
        if b.start and b.nm not in ('gate',):
            R = b.reach(); top = max(y for _x, y, _z in R)
            if b.nm in ('tower', 'bastion', 'corner') and top < {'tower': 13, 'bastion': 10, 'corner': 8}[b.nm]: note.append('its top is not reached (%d)' % top)
            for (x, y, z), s in b.g.c.items():
                if s.startswith(('minecraft:chest', 'minecraft:barrel')) and not any((x + dx, y + dy, z + dz) in R for dx in (-1, 0, 1) for dy in (-1, 0, 1, 2) for dz in (-1, 0, 1)) and b.nm not in ('tower', 'bastion'): note.append('a chest out of reach at %d,%d,%d' % (x, y, z))
            m = max(z for (x, y, z), s in b.g.c.items() if y == 0 and x == b.start[0] and s != 'minecraft:air')
            if b.nm != 'bastion' and not any(x == b.start[0] and z in (m, m + 1) and y < 3 for x, y, z in R): note.append('no way from within to the front of its ground')
            beds = {(x, y, z) for (x, y, z), s in b.g.c.items() if '_bed[' in s}
            if any(not any((x + dx, y + dy, z + dz) in R for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)) for x, y, z in beds): note.append('a bed out of reach')
        rows.append((b.nm, b.p.save(out), note))
    for k in blocks.rows(P): lost = blocks.look(k)[1]; rows.append((k.n, k.save(out), ['out of reach: %s' % lost[:3]] if lost else []))
    for k in gardens.gardens(P) + nooks.nooks(P) + spans.spans(P): rows.append((k.nm, k.save(out), []))
    dyes.save(out, n); k = battery.battery(P); rows.append((k.nm, k.save(out), battery.check(k))); json.dump(battery.marks(k), open(os.path.join(out, 'growth', n, 'battery.json'), 'w'), separators=(',', ':'))
    for p in (squares.square(P), (G.pen if P['dark'] else G.field)(P), grandlook.ALL[n](P)) + ((great.ALL[n](P),) if n in great.ALL else ()) + (() if P['dark'] else (mineplan.mine(P),)):
        m, wrong, _ = grandmarks.marks(p) if p.n in ('keep', 'castle') else (None, (), None)                             # (it puts the chests into the castle: before it is written)
        rows.append((p.n, p.save(out), []))
        if p.n in ('keep', 'castle'):
            rows[-1][2].extend(wrong); json.dump(m, open(os.path.join(out, 'growth', n, p.n + '.json'), 'w'), separators=(',', ':'))
            if len(m['posts']) < 4 or not m['gate'] or not m['throne']: rows[-1][2].append('marks: %s' % {k: len(v or ()) for k, v in m.items()})
    say.append(n + ' ' + ' '.join('%s %dx%dx%d' % (q[0], *q[1][:3]) for q in rows)); say += ['    %s %s' % (q[0], '; '.join(q[2])) for q in rows if q[2]]
    return say, sum(1 for q in rows if q[2])


if __name__ == '__main__':
    import multiprocessing
    out = sys.argv[1]; bad = 0
    with multiprocessing.Pool(min(4, os.cpu_count() or 1)) as pool:
        for say, b in pool.imap(country, [(out, n) for n in sys.argv[2:] or grandlook.LAND]): print('\n'.join(say), flush=True); bad += b
    print('to look at:', bad)
