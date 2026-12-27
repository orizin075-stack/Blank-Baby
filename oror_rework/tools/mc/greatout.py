"""greatout.py <structure dir> [country...]: only the great castles (growth/<country>/castle.nbt and .json), walked as they are written."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import grandlook, grandmarks, great  # noqa: E402


def stores(k, n):
    """(the user: "宝箱は無くさないで") Never fewer than the release before had: what is wanting is stood on the barrels that are there, a second one on the first."""
    want = json.load(open(os.path.join(HERE, 'stores114.json'))).get(n, {}); g = k.g; name = lambda s: s.split('[')[0].replace('minecraft:', ''); have = lambda q: sum(name(s) == q for s in g.c.values())
    held = [(p, s) for p, s in g.c.items() if name(s) in ('chest', 'barrel')]; wanting = want.get('chest', 0) - have('chest')
    for (x, y, z), s in sorted(held, key=lambda p: (p[0][0] * 5 + p[0][2] * 3 + p[0][1]) % 89):       # (chests for chests: a barrel in the open becomes one)
        if wanting <= 0: break
        f = next((f for f, (a, b) in (('south', (0, 1)), ('north', (0, -1)), ('east', (1, 0)), ('west', (-1, 0))) if g.empty(x + a, y, z + b) and g.empty(x + a, y + 1, z + b)), None)
        if name(s) == 'barrel' and f and g.empty(x, y + 1, z) and not any(name(g.get(x + a, y, z + b) or 'air') == 'chest' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): g.set(x, y, z, 'chest[facing=%s,type=single,waterlogged=false]' % f, {'id': 'minecraft:chest'}); wanting -= 1
    short = want.get('chest', 0) + want.get('barrel', 0) - have('chest') - have('barrel'); add = 0
    held = [(p, s) for p, s in g.c.items() if name(s) in ('chest', 'barrel')]
    for (x, y, z), s in sorted(held, key=lambda p: (p[0][0] * 7 + p[0][2] * 13 + p[0][1]) % 101):
        if add >= short: break
        if name(s) == 'barrel' and g.empty(x, y + 1, z) and g.empty(x, y + 2, z) and not name(g.get(x, y - 1, z) or 'air').startswith('barrel') and not any('ladder' in (g.get(x + a, y + v, z + b) or '') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) for v in (0, 1)):
            g.set(x, y + 1, z, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); add += 1
    held = [(p, s) for p, s in g.c.items() if name(s) in ('chest', 'barrel')] if add < short else []
    for (x, y, z), s in sorted(held, key=lambda p: (p[0][0] * 11 + p[0][2] * 5 + p[0][1]) % 97):       # (then beside a chest, in the corner of a room)
        if add >= short: break
        if name(s) not in ('chest', 'barrel'): continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + a, y, z + b)
            if g.empty(*p) and g.empty(p[0], y + 1, p[2]) and not g.empty(p[0], y - 1, p[2]) and sum(not g.empty(p[0] + i, y, p[2] + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2 and not any('ladder' in (g.get(p[0] + i, y + v, p[2] + j) or '') or 'door' in (g.get(p[0] + i, y + v, p[2] + j) or '') for i in (-1, 0, 1) for j in (-1, 0, 1) for v in (0, 1)):
                g.set(*p, 'barrel[facing=up,open=false]', {'id': 'minecraft:barrel'}); add += 1; break
    return add, short


def one(a):
    out, n = a; P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); k = great.ALL[n](P); m, wrong, _ = grandmarks.marks(k); add, short = stores(k, n); wrong = wrong + (['%d stores too few' % (short - add)] if add < short else []); size = k.save(out); json.dump(m, open(os.path.join(out, 'growth', n, 'castle.json'), 'w'), separators=(',', ':'))
    return '%s %dx%dx%d %d blocks, %d bastions, close-in guns %s, %d launchers, %d mortars, %d men, %d chests: %s' % (n, *size, len(m['great']), '%s (%d on bastions, %d on towers)' % (getattr(k, 'watched', ''), sum(q['how'] != 'mast' for q in k.sky), sum(q['how'] == 'mast' for q in k.sky)), len(m['guns']), len(m.get('mortars', ())), len(m['posts']), sum('chest[' in s or 'barrel[' in s for s in k.g.c.values()), '; '.join(wrong) or 'ok'), len(wrong)


if __name__ == '__main__':
    import multiprocessing
    with multiprocessing.Pool(4) as p: bad = 0; [print(s, flush=True) or globals().__setitem__('bad_', b) for s, b in p.imap_unordered(one, [(sys.argv[1], n) for n in sys.argv[2:] or great.ALL])]
