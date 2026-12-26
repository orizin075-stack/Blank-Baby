"""greatout.py <structure dir> [country...]: only the great castles (growth/<country>/castle.nbt and .json), walked as they are written."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import grandlook, grandmarks, great  # noqa: E402


def one(a):
    out, n = a; P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); k = great.ALL[n](P); m, wrong, _ = grandmarks.marks(k); size = k.save(out); json.dump(m, open(os.path.join(out, 'growth', n, 'castle.json'), 'w'), separators=(',', ':'))
    return '%s %dx%dx%d %d blocks, %d bastions, close-in guns %s, %d launchers, %d mortars, %d men, %d chests: %s' % (n, *size, len(m['great']), '%s (%d on bastions, %d on towers)' % (getattr(k, 'watched', ''), sum(q['how'] != 'mast' for q in k.sky), sum(q['how'] == 'mast' for q in k.sky)), len(m['guns']), len(m.get('mortars', ())), len(m['posts']), sum('chest[' in s or 'barrel[' in s for s in k.g.c.values()), '; '.join(wrong) or 'ok'), len(wrong)


if __name__ == '__main__':
    import multiprocessing
    with multiprocessing.Pool(4) as p: bad = 0; [print(s, flush=True) or globals().__setitem__('bad_', b) for s, b in p.imap_unordered(one, [(sys.argv[1], n) for n in sys.argv[2:] or great.ALL])]
