"""rowsout.py <structure dir> [country...]: only what is broader than a house (rows.py), walked as it is written."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import grandlook, rows  # noqa: E402


def one(a):
    out, n = a; P = dict(grandlook.LAND[n]); P['dir'] = n; P.setdefault('dark', n.startswith('dark')); say = []
    for k in rows.rows(P): lost = rows.look(k)[1]; s = k.save(out); say.append('%s %dx%dx%d%s' % (k.n, *s[:3], ' LOST %s' % lost[:3] if lost else ''))
    return n + ': ' + ', '.join(say)


if __name__ == '__main__':
    import multiprocessing
    with multiprocessing.Pool(3) as p: [print(s, flush=True) for s in p.imap_unordered(one, [(sys.argv[1], n) for n in sys.argv[2:] or grandlook.LAND])]
