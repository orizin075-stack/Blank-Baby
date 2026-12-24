"""townlook.py <colors.json> <out dir> [names...]: a country's houses in two rows, saved to a scratch folder and pictured."""
import importlib, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from castlelook import LAND  # noqa: E402
TOWNS = {}
for m in ('houses_a', 'houses_b', 'houses_c'):
    try: TOWNS.update(importlib.import_module(m).TOWNS)
    except ModuleNotFoundError as e:
        if m not in str(e): raise
if __name__ == '__main__':
    col, out = sys.argv[1:3]; NB = os.path.join(HERE, '..', '..', 'neoforge1211patch', 'tools', 'worldshot', 'nbtshot.py'); ps = []
    for n in sys.argv[3:] or TOWNS:
        P = dict(LAND[n]); P['dir'] = n; sz = {}
        for b, left in TOWNS[n](P):
            s = b.p.save(out); sz[b.nm] = s; print(n, b.nm, s, ('NOT IN: ' + ', '.join(left)) if left else '')
        a = []; x = 0; zf = 0
        for row in (('tower', 'tavern', 'barracks', 'gate'), ('home_1', 'home_2', 'home_3', 'store', 'forge', 'bastion')):
            x = 0 if len(row) > 4 else 6; d = max(sz[q][2] for q in row if q in sz)
            for q in row:
                if q in sz:
                    a.append('%s/growth/%s/%s.nbt@%d,0,%d' % (out, n, q, x, zf + d - sz[q][2])); x += sz[q][0] + 5
            zf += d + 9
        for v in ('se:0.62', 'low:0.52'):
            ps.append(subprocess.Popen([sys.executable, NB, col, '%s/town_%s_%s.png' % (out, n, v.split(':')[0]), v] + a + ['--size=1500x860', '--ground=' + ('sand' if 'sand' in n else 'snow_block' if n in ('dark_ice',) else 'red_sand' if 'terra' in n else 'grass_block')]))
    [q.wait() for q in ps]
